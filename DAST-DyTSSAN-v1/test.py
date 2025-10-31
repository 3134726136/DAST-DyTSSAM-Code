import os
import json
import numpy as np
import torch
from torch_geometric.data import Data
from torch.utils.data import Dataset
from collections import defaultdict

# 创建数据集
graph_dir = 'E:\Code\Python\DAST-GNN\DATA3'
node_dir = 'E:\Code\Python\DAST-GNN\DATA3'
no_list = [5, 23, 28, 51, 60, 65, 75, 105, 106, 107, 108, 109, 113]
graph_ids = [64]
graphs = []  # 存储所有子图快照
node_features = {}
graph_indices = {}
graph_nodes = {}
# 加载节点数据
for graph_id in graph_ids:
    node_file = os.path.join(node_dir, f"graph_nodes{graph_id}.json")
    if os.path.exists(node_file):
        with open(node_file) as f:
            nodes = json.load(f)
            graph_nodes[graph_id] = {'total': len(nodes)}
            for node in nodes:
                node_features[(graph_id, node["id"])] = torch.tensor(
                    node["features"], dtype=torch.float32)
edges = []
# 加载dependencies边
dep_file = os.path.join(graph_dir, f"graph_dependencies{graph_id}.json")
if os.path.exists(dep_file):
    with open(dep_file) as f:
        for edge in json.load(f):
            edge["source_flag"] = 0
            edges.append(edge)
# 加载edges边
edge_file = os.path.join(graph_dir, f"graph_edges{graph_id}.json")
if os.path.exists(edge_file):
    with open(edge_file) as f:
        for edge in json.load(f):
            edge["source_flag"] = 1
            edges.append(edge)

edges.sort(key=lambda x: x["time"][0] if isinstance(x["time"], list) else x["time"])

times = [e["time"][0] if isinstance(e["time"], list) else e["time"] for e in edges]
min_time, max_time = min(times), max(times)
time_bins = np.arange(min_time, max_time + 3, 3)
time_bins[-1] = max_time + 1e-6
graph_sequence = []
node_set = set()
current_start_idx = len(graphs)
graph_nodes[graph_id]['time_windows'] = {}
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
    edge_index = []
    edge_attr = []
    edge_source = []
    edge_label = []
    for e in window_edges:
        edge_index.append([e["source_id"], e["target_id"]])
        edge_attr.append(e["edge_features"])
        edge_source.append(e["source_flag"])

    node_ids = sorted(node_set)
    x = torch.stack([node_features[(graph_id, nid)] for nid in node_ids])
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

pass

