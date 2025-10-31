import os
import json
import numpy as np
import torch
from torch.utils.data import Dataset
from torch_geometric.data import Data


class TemporalGraphDataset(Dataset):
    def __init__(self, graph_dir, node_dir, graph_ids=None, time_window=3):
        """
        Args:
            graph_dir: 图数据目录
            node_dir: 节点数据目录
            graph_ids: 指定加载的图ID列表
            time_window: 时序窗口大小（用于构建时间序列）
        """
        self.edges = []  # 存储所有边数据 (graph_id, src, tgt, time, edge_feat, label_idx, source_flag)
        self.node_features = {}  # 节点特征字典 {(graph_id, node_id): features}
        self.node_timestamps = {}  # 新增：节点时间戳 {(graph_id, node_id): timestamp}
        self.graph_indices = {}  # 记录每张图的边索引范围 {graph_id: (start_idx, end_idx)}
        self.graph_nodes = {}  # 记录每张图的节点数量 {graph_id: node_count}
        self.time_window = time_window  # 时序窗口大小
        # 标签映射体系
        self.dep_label_to_idx = {}  # dependencies标签映射
        self.edge_label_to_idx = {}  # edges标签映射
        self.dep_idx_to_label = {}  # 反向映射
        self.edge_idx_to_label = {}  # 反向映射
        # 排除无效图ID
        no_list = [5, 23, 28, 51, 60, 65, 75, 105, 106, 107, 108, 109, 113]
        graph_ids = [i for i in range(115) if i not in no_list] if graph_ids is None else [i for i in graph_ids if
                                                                                           i not in no_list]
        # 第一遍扫描：建立标签映射
        self._scan_labels(graph_dir, graph_ids)
        # 加载节点数据（含时间戳）
        self._load_nodes(node_dir, graph_ids)
        # 加载边数据（合并dependencies和edges）
        self._load_edges(graph_dir, graph_ids)
        # 统计信息
        self.num_dep_classes = len(self.dep_label_to_idx)
        self.num_edge_classes = len(self.edge_label_to_idx)

    def _scan_labels(self, graph_dir, graph_ids):
        """第一遍扫描：建立标签映射体系"""
        for i in graph_ids:
            # 处理dependencies标签
            dep_file = os.path.join(graph_dir, f"graph_dependencies{i}.json")
            if os.path.exists(dep_file):
                with open(dep_file) as f:
                    for edge in json.load(f):
                        if edge["label"] not in self.dep_label_to_idx:
                            idx = len(self.dep_label_to_idx)
                            self.dep_label_to_idx[edge["label"]] = idx
                            self.dep_idx_to_label[idx] = edge["label"]

            # 处理edges标签
            edge_file = os.path.join(graph_dir, f"graph_edges{i}.json")
            if os.path.exists(edge_file):
                with open(edge_file) as f:
                    for edge in json.load(f):
                        if edge["label"] not in self.edge_label_to_idx:
                            idx = len(self.edge_label_to_idx)
                            self.edge_label_to_idx[edge["label"]] = idx
                            self.edge_idx_to_label[idx] = edge["label"]

    def _load_nodes(self, node_dir, graph_ids):
        """加载节点数据（含时间戳）"""
        for i in graph_ids:
            node_file = os.path.join(node_dir, f"graph_nodes{i}.json")
            with open(node_file) as f:
                nodes = json.load(f)
                self.graph_nodes[i] = len(nodes)
                for node in nodes:
                    # 存储节点特征和时间戳
                    self.node_features[(i, node["id"])] = torch.tensor(node["features"], dtype=torch.float32)
                    self.node_timestamps[(i, node["id"])] = node.get("time", 0.0)  # 默认时间戳为0

    def _load_edges(self, graph_dir, graph_ids):
        """加载边数据并建立时序关联"""
        current_idx = 0
        for i in graph_ids:
            start_idx = current_idx
            # 加载dependencies边
            dep_file = os.path.join(graph_dir, f"graph_dependencies{i}.json")
            if os.path.exists(dep_file):
                with open(dep_file) as f:
                    for edge in json.load(f):
                        self._add_edge(i, edge, source_flag=0)
                        current_idx += 1
            # 加载edges边
            edge_file = os.path.join(graph_dir, f"graph_edges{i}.json")
            if os.path.exists(edge_file):
                with open(edge_file) as f:
                    for edge in json.load(f):
                        self._add_edge(i, edge, source_flag=1)
                        current_idx += 1
            if current_idx > start_idx:
                self.graph_indices[i] = (start_idx, current_idx)
        self.edges = np.array(self.edges, dtype=object)

    def _add_edge(self, graph_id, edge, source_flag):
        """添加边数据（含时间戳处理）"""
        label_mapping = self.dep_label_to_idx if source_flag == 0 else self.edge_label_to_idx
        reverse_mapping = self.dep_idx_to_label if source_flag == 0 else self.edge_idx_to_label
        # 处理新标签
        if edge["label"] not in label_mapping:
            idx = len(label_mapping)
            label_mapping[edge["label"]] = idx
            reverse_mapping[idx] = edge["label"]
        # 获取源节点和目标节点时间戳（用于时序分析）
        src_time = self.node_timestamps.get((graph_id, edge["source_id"]), 0.0)
        tgt_time = self.node_timestamps.get((graph_id, edge["target_id"]), 0.0)
        edge_time = max(src_time, tgt_time)  # 边时间戳取两端节点最大值
        self.edges.append((
            graph_id,
            edge["source_id"],
            edge["target_id"],
            edge_time,  # 边时间戳
            torch.tensor(edge["edge_features"], dtype=torch.float32),
            label_mapping[edge["label"]],
            source_flag
        ))

    def __len__(self):
        return len(self.edges)

    def __getitem__(self, idx):
        """返回单条边数据（含时序上下文）"""
        graph_id, src, tgt, time, edge_feat, label_idx, source_flag = self.edges[idx]

        # 获取时序邻居（当前图前time_window个时间步的边）
        time_context_edges = self._get_time_context(graph_id, time)

        return {
            "graph_id": graph_id,
            "source": src,
            "target": tgt,
            "time": time,
            "edge_features": edge_feat,
            "label": label_idx,
            "source_flag": source_flag,
            "source_features": self.node_features[(graph_id, src)],
            "target_features": self.node_features[(graph_id, tgt)],
            "time_context": time_context_edges  # 新增：时序上下文
        }

    def _get_time_context(self, graph_id, current_time):
        """获取当前时间步的时序上下文边"""
        start, end = self.graph_indices[graph_id]
        graph_edges = self.edges[start:end]

        # 筛选时间窗口内的边
        context_edges = []
        for edge in graph_edges:
            if 0 < current_time - edge[3] <= self.time_window:  # 时间差在窗口内
                context_edges.append({
                    "source": edge[1],
                    "target": edge[2],
                    "time": edge[3],
                    "features": edge[4]
                })
        return context_edges

    def convert_to_pyg_data(self, graph_id):
        """转换为PyG格式（含时间戳）"""
        edges = self.edges[self.graph_indices[graph_id][0]:self.graph_indices[graph_id][1]]
        num_nodes = self.graph_nodes[graph_id]

        # 提取边信息
        edge_indices = []
        edge_attrs = []
        edge_sources = []
        edge_times = []
        for e in edges:
            edge_indices.append([e[1], e[2]])
            edge_attrs.append(e[4])
            edge_sources.append(e[6])
            edge_times.append(e[3])

        # 节点时间戳（用于GRU输入）
        node_time = torch.tensor([
            self.node_timestamps[(graph_id, i)] for i in range(num_nodes)
        ], dtype=torch.float32)

        return Data(
            x=torch.stack([self.node_features[(graph_id, i)] for i in range(num_nodes)]),
            edge_index=torch.tensor(edge_indices, dtype=torch.long).t(),
            edge_attr=torch.stack(edge_attrs) if edge_attrs else torch.zeros(0, 16),
            edge_source=torch.tensor(edge_sources, dtype=torch.long),
            time=node_time,  # 关键：节点时间戳 [num_nodes]
            edge_time=torch.tensor(edge_times, dtype=torch.float32),  # 边时间戳 [num_edges]
            num_nodes=num_nodes,
            graph_id=graph_id
        )