import os
import json
import numpy as np
import torch
from torch_geometric.data import Data
from torch.utils.data import Dataset
from collections import defaultdict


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
        # 新增：时序序列组织
        self.sequences = []  # 按图组织的时序序列 [ [图1_t1, 图1_t2,...], ... ]
        # 重新映射的图ID (0-101)
        self.original_to_remapped = {}  # 原始ID到新ID的映射
        self.remapped_to_original = {}  # 新ID到原始ID的映射
        # 排除列表
        no_list = [5, 23, 28, 51, 60,65, 75, 105, 106, 107, 108, 109, 113]
        graph_ids = [i for i in (graph_ids if graph_ids else range(115)) if i not in no_list]
        # 加载数据
        self._load_data(graph_dir, node_dir, graph_ids)
        self._organize_sequences()
        # 正确的方式：两层循环
        for new_graph_id, sequence in enumerate(self.sequences):
            for graph_data in sequence:
                graph_data.graph_id = new_graph_id  # 重赋值为0开始的连续ID

    def _load_data(self, graph_dir, node_dir, graph_ids):
        """加载原始数据（保持您的原始实现）"""
        # 加载节点数据
        for graph_id in graph_ids:
            node_file = os.path.join(node_dir, f"graph_nodes{graph_id}.json")
            if os.path.exists(node_file):
                with open(node_file) as f:
                    nodes = json.load(f)
                    self.graph_nodes[graph_id] = {'total': len(nodes)}
                    for node in nodes:
                        self.node_features[(graph_id, node["id"])] = torch.tensor(
                            node["features"], dtype=torch.float32)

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
            self.sequences.append(
                sorted(graph_dict[graph_id], key=lambda x: x.time_window[0])
            )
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
        """构建时序子图（保持原始实现）"""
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

            window_edges = [
                e for e in edges
                if start <= (e["time"][0] if isinstance(e["time"], list) else e["time"]) < end
            ]
            if not window_edges:
                continue

            for e in window_edges:
                node_set.add(e["source_id"])
                node_set.add(e["target_id"])

            self.graph_nodes[graph_id]['time_windows'][time_key] = len(node_set)

            edge_index = []
            edge_attr = []
            edge_source = []
            edge_label = []
            for e in window_edges:
                edge_index.append([e["source_id"], e["target_id"]])
                edge_attr.append(e["edge_features"])
                edge_source.append(e["source_flag"])
                edge_label.append(
                    self.dep_label_to_idx[e["label"]] if e["source_flag"] == 0
                    else self.edge_label_to_idx[e["label"]]
                )

            node_ids = sorted(node_set)
            x = torch.stack([self.node_features[(graph_id, nid)] for nid in node_ids])
            node_mapping = {nid: idx for idx, nid in enumerate(node_ids)}

            edge_index = torch.tensor(
                [[node_mapping[s], node_mapping[t]] for s, t in edge_index],
                dtype=torch.long
            ).t().contiguous()

            data = Data(
                x=x,
                edge_index=edge_index,
                edge_attr=torch.tensor(edge_attr, dtype=torch.float),
                edge_source=torch.tensor(edge_source, dtype=torch.long),
                edge_label=torch.tensor(edge_label, dtype=torch.long),
                graph_id=graph_id,
                time_window=(start, end),
                num_nodes=len(node_ids)
            )
            graph_sequence.append(data)

        if graph_sequence:
            self.graph_indices[graph_id].append((
                current_start_idx,
                current_start_idx + len(graph_sequence)
            ))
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