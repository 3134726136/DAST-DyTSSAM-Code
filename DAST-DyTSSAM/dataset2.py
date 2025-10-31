import os
import json
import numpy as np
import torch
from torch_geometric.data import Data
from torch.utils.data import Dataset
from collections import defaultdict

class SemanticChangeDetector:
    def __init__(self, min_subtree_size=3, dep_impact_threshold=0.5):
        self.min_size = min_subtree_size
        self.dep_thresh = dep_impact_threshold

    def detect_change_units(self, ast_nodes, edges):
        """识别语义变更单元"""
        change_units = []
        current_unit = {
            'nodes': set(),
            'edges': set(),
            'dep_impact': 0
        }

        for node in sorted(ast_nodes, key=lambda x: x['time']):
            # 判断是否触发新变更单元
            if (self._is_structural_change(node) or
                    current_unit['dep_impact'] > self.dep_thresh):
                if current_unit['nodes']:
                    change_units.append(current_unit)
                current_unit = {'nodes': {node['id']}, 'edges': set(), 'dep_impact': 0}

            # 更新当前单元
            current_unit['nodes'].add(node['id'])
            related_edges = [e for e in edges if e['source_id'] == node['id']]
            current_unit['edges'].update(related_edges)
            current_unit['dep_impact'] += sum(e['weight'] for e in related_edges)

        return change_units

class DynamicGraphDataset(Dataset):
    def __init__(self, graph_dir, node_dir, graph_ids=None, time_window=3):
        self.time_window = time_window
        # 原始数据结构
        self.graphs = []  # 存储所有子图快照
        self.node_features = {}
        self.graph_indices = {}
        self.graph_nodes = {}
        self.dep_label_to_idx = {}
        self.edge_label_to_idx = {}
        self.dep_idx_to_label = {}
        self.edge_idx_to_label = {}
        self.node_types = {}  # 存储节点类型 {(graph_id, node_id): type}
        #时序序列组织
        self.sequences = []  # 按图组织的时序序列 [ [图1_t1, 图1_t2,...], ... ]
        # 重新映射的图ID (0-101)
        self.original_to_remapped = {}  # 原始ID到新ID的映射
        self.remapped_to_original = {}  # 新ID到原始ID的映射
        self.node_times = {}  # 存储节点出现时间 {(graph_id, node_id): time}
        # 定义节点类型规则
        self.statement_list = ['Assign', 'AugAssign', 'Call', 'Return', 'Global', 'Expr', 'target', 'iter']
        self.block_list = ['FunctionDef', 'ClassDef', 'If', 'For', 'While', 'Module']
        # 排除列表
        no_list = [5, 23, 28, 51, 60, 65, 75, 105, 106, 107, 108, 109, 113]
        graph_ids = [i for i in (graph_ids if graph_ids else range(115)) if i not in no_list]
        self.node_children = {}  # 新增：存储节点子节点关系 {(graph_id, node_id): children_list}
        # 加载数据
        self._load_data(graph_dir, node_dir, graph_ids)
        self._organize_sequences()
        #两层循环
        for new_graph_id, sequence in enumerate(self.sequences):
            for graph_data in sequence:
                graph_data.graph_id = new_graph_id  # 重赋值为0开始的连续ID
        # 默认允许所有类型
        self.default_allowed_types = list(self.dep_label_to_idx.keys())

    def _load_data(self, graph_dir, node_dir, graph_ids):
        """加载原始数据（保持您的原始实现）"""
        # 加载节点数据
        self.scope_parents = {}  # {(graph_id, node_id): scope_node_id}
        for graph_id in graph_ids:
            node_file = os.path.join(node_dir, f"graph_nodes{graph_id}.json")
            if os.path.exists(node_file):
                with open(node_file) as f:
                    nodes = json.load(f)
                    self.graph_nodes[graph_id] = {'total': len(nodes)}
                    # 先构建完整的节点映射
                    id_to_node = {node['id']: node for node in nodes}
                    scope_nodes = {
                        node['id'] for node in nodes
                        if node['type'] in self.block_list
                    }
                    for node in nodes:
                        node_id = node['id']
                        self.node_features[(graph_id, node["id"])] = torch.tensor(
                            node["features"], dtype=torch.float32)
                        self.node_types[(graph_id, node["id"])] = node.get("type", "Unknown")
                        self.node_times[(graph_id, node["id"])] = node.get("time", 0)
                        # 新增：存储子节点信息
                        self.node_children[(graph_id, node["id"])] = node.get("children", [])
                        # 作用域查找逻辑
                        if node['type'] in self.block_list:
                            # 当前节点本身就是作用域节点
                            self.scope_parents[(graph_id, node_id)] = node_id
                        else:
                            # 向上查找最近的作用域节点
                            current_id = node_id
                            while current_id is not None:
                                parent = next(
                                    (nid for nid, nd in id_to_node.items()
                                     if current_id in nd.get('children', [])),
                                    None
                                )
                                if parent is None:
                                    break
                                if id_to_node[parent]['type'] in self.block_list:
                                    self.scope_parents[(graph_id, node_id)] = parent
                                    break
                                current_id = parent

        # 加载边数据并构建子图
        for graph_id in graph_ids:
            self.graph_indices[graph_id] = []
            edges = self._load_edges(graph_dir, graph_id)
            if not edges:
                continue

            graph_sequence = self._build_temporal_graphs(graph_id, edges)
            self.graphs.extend(graph_sequence)

    def _organize_sequences(self):
        """将子图组织为时序序列"""
        graph_dict = defaultdict(list)
        for data in self.graphs:
            graph_dict[data.graph_id].append(data)
        # 按时间排序并存储
        for graph_id in graph_dict:
            # 分离常规子图和完整图
            regular_graphs = []
            complete_graph = None
            for data in graph_dict[graph_id]:
                if isinstance(data.time_window[0], str) and data.time_window[0] == "complete":
                    complete_graph = data
                else:
                    regular_graphs.append(data)
            # 只对常规子图按时间排序
            sorted_regular = sorted(regular_graphs, key=lambda x: x.time_window[0])
            # 如果有完整图，添加到序列末尾
            if complete_graph:
                sorted_regular.append(complete_graph)
            self.sequences.append(sorted_regular)
    def _load_edges(self, graph_dir, graph_id):
        """加载边数据（保持原始实现）"""
        edges = []
        # 加载dependencies边
        dep_file = os.path.join(graph_dir, f"graph_dependencies{graph_id}.json")
        if os.path.exists(dep_file):
            with open(dep_file) as f:
                for edge in json.load(f):
                    edge["source_flag"] = 0
                    edges.append(edge)
                    if edge["label"] not in self.dep_label_to_idx:
                        idx = len(self.dep_label_to_idx)
                        self.dep_label_to_idx[edge["label"]] = idx
                        self.dep_idx_to_label[idx] = edge["label"]
        # 加载edges边
        edge_file = os.path.join(graph_dir, f"graph_edges{graph_id}.json")
        if os.path.exists(edge_file):
            with open(edge_file) as f:
                for edge in json.load(f):
                    edge["source_flag"] = 1
                    edges.append(edge)
                    if edge["label"] not in self.edge_label_to_idx:
                        idx = len(self.edge_label_to_idx)
                        self.edge_label_to_idx[edge["label"]] = idx
                        self.edge_idx_to_label[idx] = edge["label"]

        edges.sort(key=lambda x: x["time"][0] if isinstance(x["time"], list) else x["time"])
        return edges

    def _build_temporal_graphs(self, graph_id, edges):
        """构建时序子图（包含children字段支持）"""
        if not edges:
            return []
        times = [e["time"][0] if isinstance(e["time"], list) else e["time"] for e in edges]
        min_time, max_time = min(times), max(times)
        time_bins = np.arange(min_time, max_time + self.time_window, self.time_window)
        time_bins[-1] = max_time + 1e-6
        graph_sequence = []
        node_set = set()
        current_start_idx = len(self.graphs)
        self.graph_nodes[graph_id]['time_windows'] = {}
        for i in range(len(time_bins) - 1):
            start, end = time_bins[i], time_bins[i + 1]
            time_key = f"{start:.2f}-{end:.2f}"

            # 筛选当前时间窗口内的边
            window_edges = [
                e for e in edges
                if start <= (e["time"][0] if isinstance(e["time"], list) else e["time"]) < end
            ]
            if not window_edges:
                continue

            # 收集当前窗口涉及的节点
            for e in window_edges:
                node_set.add(e["source_id"])
                node_set.add(e["target_id"])
            self.graph_nodes[graph_id]['time_windows'][time_key] = len(node_set)

            # 准备图数据
            node_ids = sorted(node_set)
            node_mapping = {nid: idx for idx, nid in enumerate(node_ids)}

            # 构建边索引和属性
            edge_index = []
            edge_attr = []
            edge_source = []
            edge_label = []

            for e in window_edges:
                edge_index.append([e["source_id"], e["target_id"]])
                edge_attr.append(e["edge_features"])
                edge_source.append(e["source_flag"])
                edge_label.append(
                    self.dep_label_to_idx[e["label"]] if e["source_flag"] == 0  # 依赖边
                    else self.edge_label_to_idx[e["label"]]
                )

            # 获取节点特征、时间和子节点
            x = torch.stack([self.node_features[(graph_id, nid)] for nid in node_ids])
            node_times = torch.tensor(
                [self.node_times[(graph_id, nid)] for nid in node_ids],
                dtype=torch.float32
            )
            node_children = [self.node_children.get((graph_id, nid), []) for nid in node_ids]  # 安全获取子节点

            # 转换为PyG的Data对象
            data = Data(
                x=x,
                edge_index=torch.tensor(
                    [[node_mapping[s], node_mapping[t]] for s, t in edge_index],
                    dtype=torch.long
                ).t().contiguous(),
                edge_attr=torch.tensor(edge_attr, dtype=torch.float),
                node_id=torch.tensor(node_ids, dtype=torch.long),
                node_type=[self.node_types[(graph_id, nid)] for nid in node_ids],
                node_time=node_times,
                node_children=node_children,  # 添加子节点信息
                node_scope=[self.scope_parents.get((graph_id, nid), -1) for nid in node_ids],
                edge_source=torch.tensor(edge_source, dtype=torch.long),
                edge_label=torch.tensor(edge_label, dtype=torch.long),
                graph_id=graph_id,
                time_window=(start, end),
                num_nodes=len(node_ids)
            )

            graph_sequence.append(data)

            # 更新图索引
            if graph_sequence:
                self.graph_indices[graph_id].append((
                    current_start_idx,
                    current_start_idx + len(graph_sequence)
                ))
        # 在原有时间窗口处理完成后，追加完整图
        complete_data = self._build_complete_graph(edges,graph_id)
        if complete_data:
            graph_sequence.append(complete_data)
        return graph_sequence

    def __len__(self):
        """返回图的数量（非子图数量）"""
        return len(self.sequences)

    def __getitem__(self, id):
        """返回一个图的完整时序序列"""
        return self.sequences[id]

    # 保持原始工具方法
    def get_num_dep_classes(self):
        return len(self.dep_label_to_idx)

    def get_num_edge_classes(self):
        return len(self.edge_label_to_idx)

    def get_graph_info(self, graph_id):
        return {
            'edge_indices': self.graph_indices.get(graph_id, []),
            'node_counts': self.graph_nodes.get(graph_id, {})
        }

    def _build_complete_graph(self, edges,graph_id):
        """构建包含所有节点和边的完整图"""
        # 收集所有节点
        node_ids = sorted([
            nid for (gid, nid) in self.node_features.keys()
            if gid == graph_id
        ])
        if not node_ids:
            return None

        # 构建完整边集合（包括所有时间出现的边）
        all_edges = edges
        # 节点映射
        node_mapping = {nid: idx for idx, nid in enumerate(node_ids)}
        # 准备图数据（保持与原有逻辑一致）
        edge_index = []
        edge_attr = []
        edge_source = []
        is_global=True
        edge_label = []
        for e in all_edges:
            edge_index.append([e["source_id"], e["target_id"]])
            edge_attr.append(e["edge_features"])
            edge_source.append(e["source_flag"])
            edge_label.append(
                self.dep_label_to_idx[e["label"]] if e["source_flag"] == 0
                else self.edge_label_to_idx[e["label"]]
            )
        # 获取所有属性（保持与时间窗口相同的处理逻辑）
        x = torch.stack([self.node_features[(graph_id, nid)] for nid in node_ids])
        node_times = torch.tensor(
            [self.node_times[(graph_id, nid)] for nid in node_ids],
            dtype=torch.float32
        )
        data = Data(
            x=x,
            edge_index=torch.tensor(
                [[node_mapping[s], node_mapping[t]] for s, t in edge_index],
                dtype=torch.long
            ).t().contiguous(),
            edge_attr=torch.tensor(edge_attr, dtype=torch.float),
            node_id=torch.tensor(node_ids, dtype=torch.long),
            node_type=[self.node_types[(graph_id, nid)] for nid in node_ids],
            node_time=node_times,
            node_children=[self.node_children.get((graph_id, nid), []) for nid in node_ids],
            node_scope=[self.scope_parents.get((graph_id, nid), -1) for nid in node_ids],
            is_global=is_global,  # 新增：全局/局部标记
            edge_source=torch.tensor(edge_source, dtype=torch.long),
            edge_label=torch.tensor(edge_label, dtype=torch.long),
            graph_id=graph_id,
            time_window=("complete", "complete"),  # 特殊标记
            num_nodes=len(node_ids)
        )
        return data
