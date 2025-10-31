import math
from collections import defaultdict
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch_geometric.nn import GCNConv
from torch_scatter import scatter
from torch_geometric.utils import softmax
from torch_scatter import scatter_max, scatter_sum,scatter_mean


class TimeEncode(nn.Module):
    def __init__(self, expand_dim, factor=5):
        super().__init__()
        time_dim = expand_dim
        self.factor = factor
        self.basis_freq = nn.Parameter(
            (torch.from_numpy(1 / 10 ** np.linspace(0, 9, time_dim))).float()
        )
        self.phase = nn.Parameter(torch.zeros(time_dim).float())

    def forward(self, ts):
        # ts: [N] or [N, L]
        if ts.dim() == 1:
            ts = ts.unsqueeze(-1)  # [N, 1]
        map_ts = ts * self.basis_freq.view(1, -1)  # [N, time_dim]
        map_ts += self.phase.view(1, -1)
        return torch.cos(map_ts)  # [N, time_dim]

class ASTHierarchicalAttention(nn.Module):
    def __init__(self, input_dim, edge_feat_dim, output_dim, n_heads=4, dropout=0.1):
        super().__init__()
        self.n_heads = n_heads
        self.head_dim = output_dim // n_heads
        # Q/K/V的线性变换
        self.Q = nn.Linear(input_dim, output_dim)
        self.K = nn.Linear(input_dim + edge_feat_dim, output_dim)
        self.V = nn.Linear(input_dim + edge_feat_dim, output_dim)
        # 输出层
        self.out_proj = nn.Linear(output_dim, output_dim)
        self.dropout = nn.Dropout(dropout)

    def forward(self, x, edge_index, edge_attr, node_time,node_children):
        """
        Args:
            x: [N, input_dim] 节点特征
            edge_index: [2, E] 边索引 (parent -> child)
            edge_attr: [E, edge_feat_dim] 边特征
            node_time: [N] 节点时间戳
        """
        N = x.size(0)
        # 1. 筛选有效的子节点边 (child_time <= parent_time and child in node_children[parent])
        parent_nodes = edge_index[0]  # [E]
        child_nodes = edge_index[1]  # [E]
        # 时间条件：子节点时间≥父节点
        time_mask = node_time[child_nodes] >= node_time[parent_nodes]

        # 结构条件：子节点必须在父节点的children列表中
        # 先提取最内层的节点子列表
        actual_children = node_children[0]  # 去掉最外层括号
        # 转换为张量列表
        children_tensor = [torch.tensor(children, device=edge_index.device)
                           for children in actual_children]
        # 批量处理
        parent_indices = edge_index[0]
        child_indices = edge_index[1]
        struct_mask = torch.stack([
            torch.any(child_indices[i] == children_tensor[parent_idx])
            for i, parent_idx in enumerate(parent_indices.tolist())
        ])

        valid_mask = time_mask | struct_mask  # 结合时间和结构条件
        valid_edge_index = edge_index[:, valid_mask]  # [2, E_valid]
        valid_edge_attr = edge_attr[valid_mask]  # [E_valid, edge_feat_dim]

        if valid_edge_index.size(1) == 0:
            return torch.zeros_like(x)

        # 2. 计算Q/K/V
        Q = self.Q(x)  # [N, output_dim]
        # 拼接子节点特征和边特征作为K
        child_feat = x[valid_edge_index[1]]  # [E_valid, input_dim]
        K_input = torch.cat([child_feat, valid_edge_attr], dim=-1)  # [E_valid, input_dim + edge_feat_dim]
        K = self.K(K_input)  # [E_valid, output_dim]
        # 拼接父节点特征和边特征作为V
        parent_feat = x[valid_edge_index[0]]  # [E_valid, input_dim]
        V_input = torch.cat([parent_feat, valid_edge_attr], dim=-1)
        V = self.V(V_input)  # [E_valid, output_dim]

        # 3. 多头注意力计算
        Q = Q.view(N, self.n_heads, self.head_dim)[valid_edge_index[0]]  # [E_valid, heads, head_dim]
        K = K.view(-1, self.n_heads, self.head_dim)  # [E_valid, heads, head_dim]
        V = V.view(-1, self.n_heads, self.head_dim)

        # 缩放点积注意力
        attn_scores = (Q * K).sum(dim=-1) / math.sqrt(self.head_dim)  # [E_valid, heads]
        # 按父节点分组softmax
        parent_nodes = valid_edge_index[0]
        attn_scores = attn_scores - scatter_max(attn_scores, parent_nodes, dim=0)[0][parent_nodes]
        attn_weights = torch.exp(attn_scores)
        attn_weights = attn_weights / (scatter_sum(attn_weights, parent_nodes, dim=0)[parent_nodes] + 1e-8)
        attn_weights = self.dropout(attn_weights)

        # 4. 信息聚合
        out = scatter_sum(V * attn_weights.unsqueeze(-1),
                          parent_nodes,
                          dim=0,
                          dim_size=N)  # [N, heads, head_dim]
        out = out.view(N, -1)  # [N, output_dim]
        out = self.out_proj(out)
        return out

class DepLocalityAnalyzer(nn.Module):
    def __init__(self, dep_idx_to_label, device='cpu'):  # 修改1：添加device参数
        super().__init__()
        self.dep_idx_to_label = dep_idx_to_label
        self.device = device

    def input_anlysis(self,hist_scope_pairs,hist_edge_types,curr_nodes_scope,tree_struct):
        # 1. 构建父节点映射表（子节点->父节点）
        parent_map = {}
        for parent_idx, children in enumerate(tree_struct):
            for child_idx in children:
                parent_map[child_idx] = parent_idx
        # 2. 预计算所有节点的深度（优化性能）
        depth_cache = {}
        def get_depth(node_id):
            if node_id not in depth_cache:
                if node_id not in parent_map:  # 根节点
                    depth_cache[node_id] = 0
                else:
                    depth_cache[node_id] = get_depth(parent_map[node_id]) + 1
            return depth_cache[node_id]
        # 3. 初始化权重矩阵
        num_curr_nodes = len(curr_nodes_scope)
        num_deps = len(hist_scope_pairs)
        weight_matrix = torch.zeros((num_curr_nodes, num_deps),
                                    device=self.device)
        # 4. 为每个(当前节点, 历史依赖)对计算权重
        for curr_idx, curr_scope in enumerate(curr_nodes_scope):
            for dep_idx, ((src_scope, tgt_scope), edge_type) in enumerate(
                    zip(hist_scope_pairs, hist_edge_types)):
                # 情况1: 当前节点与依赖目标同作用域
                if tgt_scope == curr_scope:
                    weight = 1.0
                else:
                    # 情况2: 计算作用域节点之间的树形距离
                    distance = self._tree_distance(tgt_scope, curr_scope, parent_map, get_depth)
                    weight = 1.0 / (distance + 1.0)  # 距离+1的倒数
                    # 根据依赖类型调整权重（示例规则）
                    dep_type = self.dep_idx_to_label[edge_type]
                    if dep_type == "RETURN":
                        weight *= 0.8  # 返回值依赖权重降低
                    elif dep_type == "CALL":
                        weight *= 1.2  # 调用依赖权重增加

                weight_matrix[curr_idx, dep_idx] = weight # [num_curr_nodes, num_deps]
                # 调试打印（可选）
                # if curr_idx == 0:  # 只打印第一个当前节点的信息作为示例
                #     print(f"依赖类型{self.dep_idx_to_label[edge_type]}, "
                #           f"目标作用域:{tgt_scope}, 当前作用域:{curr_scope}, "
                #           f"树形距离:{distance if tgt_scope != curr_scope else 0}, "
                #           f"权重:{weight:.4f}")
        return weight_matrix # [num_curr_nodes, num_deps]

    def _tree_distance(self, node1, node2, parent_map, get_depth_func):
        """
        计算两个节点在树结构中的距离
        参数:
            node1: 第一个节点ID
            node2: 第二个节点ID
            parent_map: 子节点->父节点映射
            get_depth_func: 深度计算函数
        返回:
            两个节点的最短路径长度
        """
        # 获取到根节点的路径
        def get_path(node):
            path = []
            while node in parent_map:
                path.append(node)
                node = parent_map[node]
            path.append(node)  # 添加根节点
            return path
        path1 = get_path(node1)
        path2 = get_path(node2)
        # 寻找最近的共同祖先
        common_ancestor = None
        for n in path1:
            if n in path2:
                common_ancestor = n
                break
        if common_ancestor is None:
            return float('inf')  # 没有共同祖先（理论上不应发生）
        # 计算距离 = (node1到祖先的深度) + (node2到祖先的深度)
        distance = (get_depth_func(node1) - get_depth_func(common_ancestor)) + \
                   (get_depth_func(node2) - get_depth_func(common_ancestor))
        return distance

class GCNGRU_NoTemporal(nn.Module):
    def __init__(self, node_dim, hidden_dim, edge_feat_dim, time_dim, device, dep_idx_to_label, num_layers=2,
                 dropout=0.2, use_attention=True, num_dep_classes=7,
                 dep_type_constraints=None, num_hist=3):
        super().__init__()
        self.device = device
        self.hidden_dim = hidden_dim
        self.use_attention = use_attention
        self.num_hist = num_hist
        self.decayer = Decayer(device=device, w=0.1, decay_method='log')
        self.scope_types = {'ClassDef', 'FunctionDef', 'Module'}
        self.deplocalityanalyzer = DepLocalityAnalyzer(dep_idx_to_label, device=device)

        # 结构编码层
        if self.use_attention:
            self.struct_attn = ASTHierarchicalAttention(
                input_dim=node_dim,
                edge_feat_dim=edge_feat_dim,
                output_dim=hidden_dim,
                n_heads=4,
                dropout=dropout
            )
        else:
            self.gcn_convs = nn.ModuleList([
                GCNConv(node_dim, hidden_dim),
                GCNConv(hidden_dim, hidden_dim)
            ])

        # 移除 TemporalDependencyAttention 层
        # 时间编码层（保留但不使用）
        self.time_encoder = TimeEncode(
            expand_dim=time_dim,
        )

        # 记忆库系统（保留）
        self.memory_bank = MemoryBank3(hidden_dim, device)

        # 边特征投影层（用于存储）
        self.edge_proj = nn.Linear(edge_feat_dim, edge_feat_dim)
        self.dropout = nn.Dropout(dropout)

        # 链路预测头（是否出现边）
        self.link_predictor = nn.Sequential(
            nn.Linear(2 * hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, 1)
        )

        # 依赖类型预测系统
        self.num_dep_classes = num_dep_classes
        self.dep_type_predictor = nn.Sequential(
            nn.Linear(2 * hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, num_dep_classes)
        )
        self.dep_type_rules = {
            ('Return', 'FunctionDef'): [4],  # 源节点是Return指向FunctionDef时只能是RET类型
            ('Call', 'FunctionDef'): [5],
            ('*', 'FunctionDef'): [3, 5],
            ('*', 'For'): [1, 2],  # 目标节点是For时只能是VC或For_VD类型
            ('*', 'While'): [1],
            ('*', 'If'): [1],
            ('*', 'Assign'): [0],
            ('*', 'AugAssign'): [0],
            ('Global', '*'): [6],
            ('Assign', 'Assign'): [0],
        }

    def _filter_syntax_edges(self, snapshot):
        """筛选语法边（edge_source=1）"""
        mask = snapshot.edge_source == 1
        return (
            snapshot.edge_index[:, mask],
            snapshot.edge_attr[mask] if hasattr(snapshot, 'edge_attr') else None,
            snapshot.node_time if hasattr(snapshot, 'node_time') else torch.zeros(snapshot.num_nodes)
        )

    def _filter_dependency_edges(self, snapshot):
        """筛选依赖边（edge_source=0）"""
        mask = snapshot.edge_source == 0
        return (
            snapshot.edge_index[:, mask],
            snapshot.edge_attr[mask] if hasattr(snapshot, 'edge_attr') else None,
            getattr(snapshot, 'edge_time', None)
        )

    def forward(self, temporal_sequence):
        all_representations = []
        processed_sequence = temporal_sequence[:-1]
        graph_id = str(temporal_sequence[0].graph_id.item())
        all_node_scope = temporal_sequence[-1]['node_scope'][0]
        tree_struct = temporal_sequence[-1].node_children[0]

        for t, snapshot in enumerate(processed_sequence):
            snapshot = snapshot.to(self.device)
            x = snapshot.x  # 所有节点的特征 [N_all, feature_dim]
            node_ids = snapshot.node_id.tolist()
            node_children = snapshot.node_children
            node_times = snapshot.node_time  # 获取节点时间张量

            # 1. 筛选语法边并计算结构注意力
            edge_index, edge_attr, node_time = self._filter_syntax_edges(snapshot)
            activate_node_ids = list(set(edge_index.view(-1).tolist()))  # 获取涉及的节点 ID 列表
            valid_activate_ids = sorted(set(snapshot.node_id.tolist()) & set(activate_node_ids))

            indices = torch.tensor([snapshot.node_id.tolist().index(nid) for nid in valid_activate_ids],
                                   dtype=torch.long,
                                   device=x.device)

            z = self.struct_attn(x, edge_index, edge_attr, node_time, node_children)
            activate_z = z[indices]
            activate_times = node_times[indices]  # 获取激活节点的时间戳

            # 记忆库更新逻辑（保留）
            if graph_id in self.memory_bank.bank.keys():
                for i, id in enumerate(node_ids):
                    if id in self.memory_bank.bank_nodes[graph_id]:
                        stored_feat, last_time = self.memory_bank.get_with_time(graph_id, id)
                        current_time = node_times[i].item()
                        if stored_feat is not None and last_time is not None:
                            delta_t = current_time - last_time
                            delta_t = torch.tensor([delta_t], device=self.device)
                            decay_weight = self.decayer(delta_t).squeeze()
                            if id not in activate_node_ids:
                                z[i] = stored_feat
                            else:
                                z[i] = (1 - decay_weight) * z[i] + decay_weight * stored_feat.detach()

            # 更新记忆库（带时间戳）
            self.memory_bank.update(
                graph_id=graph_id,
                node_ids=valid_activate_ids,
                node_z=activate_z.detach(),
                node_timestamps=activate_times.tolist()
            )

            # 2. 移除时序注意力计算部分
            # 直接使用当前的结构编码结果
            all_representations.append(z)

        return all_representations

    # 保留原有的预测方法
    def predict_links(self, z_src, z_tgt, src_types=None, tgt_types=None):
        """联合预测链路存在性和依赖类型"""
        link_score = self.link_predictor(torch.cat([z_src, z_tgt], dim=-1)).squeeze(-1)

        dep_logits = None
        if src_types is not None and tgt_types is not None:
            dep_logits = self.predict_dep_types2(z_src, z_tgt, src_types, tgt_types)

        return link_score, dep_logits

    def predict_dep_types2(self, z_src, z_tgt, node_types_src, node_types_tgt):
        dep_logits = self.dep_type_predictor(torch.cat([z_src, z_tgt], dim=-1))
        batch_masks = torch.ones_like(dep_logits)
        for i in range(len(node_types_src)):
            src_type = '*'
            tgt_type = '*'
            if node_types_src[i] == 'Global':
                src_type = 'Global'
                tgt_type = '*'
            else:
                tgt_type = node_types_tgt[i]
                if tgt_type in ['While', 'If', 'Assign', 'AugAssign', 'For']:
                    src_type = '*'
                elif tgt_type == 'FunctionDef':
                    src_type = node_types_src[i]
                    if src_type not in ['Return', 'Call']:
                        src_type = '*'
            if (src_type, tgt_type) != ('*', '*') and (src_type, tgt_type) in self.dep_type_rules.keys():
                allow_dep_type = self.dep_type_rules[(src_type, tgt_type)]
                batch_masks[i] = 0
                batch_masks[i, allow_dep_type] = 1
        dep_logits = dep_logits.masked_fill(batch_masks == 0, -1e9)
        return dep_logits

class MemoryBank3:
    def __init__(self, hidden_dim, device):
        self.bank = {}  # 存取节点特征 {graph_id: {node_id: feature}}
        self.node_bank = defaultdict(dict)  # 完整节点信息 {graph_id: {node_id: (feature, timestamp)}}
        self.edge_bank = defaultdict(list)  # 边信息 {graph_id: [(edges, edge_attr, timestep)]}
        self.bank_nodes = {}  # 存储当前子图已保存的节点id {graph_id: set(node_ids)}
        self.device = device
        self.hidden_dim = hidden_dim

    def update(self, graph_id, node_ids, node_z, node_timestamps=None):
        """
        更新记忆库
        Args:
            graph_id: 图ID
            node_ids: 节点ID列表
            node_z: 节点特征列表
            node_timestamps: 节点时间戳列表（可选）
        """
        if graph_id not in self.bank:
            self.bank[graph_id] = {}
            self.node_bank[graph_id] = {}
            self.bank_nodes[graph_id] = set()

        if node_timestamps is None:
            node_timestamps = [None] * len(node_ids)  # 默认为None

        for i, (node_id, z, ts) in enumerate(zip(node_ids, node_z, node_timestamps)):
            # 更新特征库
            self.bank[graph_id][node_id] = z
            # 更新完整节点信息（特征+时间戳）
            self.node_bank[graph_id][node_id] = (z, ts)
            # 更新节点集合
            self.bank_nodes[graph_id].add(node_id)
    def get(self, graph_id, node_id):
        """获取节点特征（兼容旧代码）"""
        return self.bank.get(graph_id, {}).get(node_id, None)

    def get_with_time(self, graph_id, node_id):
        """获取节点特征和时间戳"""
        if graph_id in self.node_bank and node_id in self.node_bank[graph_id]:
            return self.node_bank[graph_id][node_id]  # 返回(feature, timestamp)
        return None, None

    def get_last_update_time(self, graph_id, node_id):
        """获取节点最后更新时间"""
        _, timestamp = self.get_with_time(graph_id, node_id)
        return timestamp

    def get_nodes_by_time_range(self, graph_id, start_time, end_time):
        """获取时间范围内的所有节点"""
        if graph_id not in self.node_bank:
            return []

        return [
            (node_id, feat)
            for node_id, (feat, ts) in self.node_bank[graph_id].items()
            if ts is not None and start_time <= ts <= end_time
        ]

class Decayer(nn.Module):
    def __init__(self, device, w, decay_method='rev'):
        super(Decayer,self).__init__()
        self.decay_method = decay_method
        self.linear = nn.Linear(1,1,False).to(device)
        self.w = w

    def exponetial_decay(self, delta_t):
        return torch.exp(-self.w*delta_t)
    def log_decay(self, delta_t):
        return 1/torch.log(2.7183 + self.w*delta_t)
    def rev_decay(self, delta_t):
        return 1/(1 + self.w*delta_t)

    def forward(self,delta_t):
        if self.decay_method == 'exp':
            return self.exponetial_decay(delta_t)
        elif self.decay_method == 'log':
            return self.log_decay(delta_t)
        elif self.decay_method == 'rev':
            return self.rev_decay(delta_t)
        else:
            return self.exponetial_decay(delta_t)