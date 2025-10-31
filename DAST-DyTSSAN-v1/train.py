import math
from itertools import islice

from sklearn.model_selection import train_test_split
from torch.utils.data import Dataset  # 添加这行导入
import numpy as np
from torch.utils.data import Subset
from collections import defaultdict
from dataset2 import DynamicGraphDataset
from Model import GCNGRU
import torch
from torch_geometric.data import Data, Batch
from torch_geometric.loader import DataLoader
from torch import nn
import random
from collections import defaultdict
from torch.utils.data.sampler import Sampler
from sklearn.metrics import f1_score
import torch.nn.functional as F
from sklearn.metrics import roc_auc_score, recall_score
import math

def split_temporal_dataset(dataset, train_ratio=0.8, val_ratio=0.1, test_ratio=0.1, seed=42):
    # 获取所有有效的图数据序列
    valid_sequences = [seq for seq in dataset.sequences if len(seq) > 0]
    if not valid_sequences:
        raise ValueError("数据集中没有有效的时序序列")
    # 设置随机种子
    rng = np.random.RandomState(seed)
    # 随机打乱所有序列
    rng.shuffle(valid_sequences)
    # 计算各集合大小
    num_total = len(valid_sequences)
    num_train = int(num_total * train_ratio)
    num_val = int(num_total * val_ratio)
    num_test = num_total - num_train - num_val
    # 直接划分序列
    train_sequences = valid_sequences[:num_train]
    val_sequences = valid_sequences[num_train:num_train + num_val]
    test_sequences = valid_sequences[num_train + num_val:]
    return train_sequences, val_sequences, test_sequences


def temporal_collate_fn(batch):
    assert len(batch) == 1, "本实现仅支持batch_size=1"
    temporal_sequence = batch[0]

    # 验证数据类型
    if not isinstance(temporal_sequence, list) or not all(isinstance(d, Data) for d in temporal_sequence):
        raise TypeError("输入应为List[Data]")

    # 返回序列本身(已经是列表形式)
    return temporal_sequence

def _validate_split(dataset, train_set, val_set, test_set):
    """验证划分结果的正确性"""

    # 获取各集合中的graph_id
    def extract_graph_ids(indices):
        ids = set()
        for idx in indices:
            data = dataset.graphs[idx]  # 直接访问原始graphs列表
            ids.add(data.graph_id)
        return ids

    train_graphs = extract_graph_ids(train_set.indices)
    val_graphs = extract_graph_ids(val_set.indices)
    test_graphs = extract_graph_ids(test_set.indices)

    # 检查无交集
    assert train_graphs & val_graphs == set(), "训练集和验证集存在图ID重叠"
    assert train_graphs & test_graphs == set(), "训练集和测试集存在图ID重叠"
    assert val_graphs & test_graphs == set(), "验证集和测试集存在图ID重叠"

    print(f"划分验证通过！训练图:{len(train_graphs)}, 验证图:{len(val_graphs)}, 测试图:{len(test_graphs)}")

def negative_sampling(edge_index, num_nodes, num_neg_samples=None, time_window=None):
    """考虑时间约束的负采样"""
    if num_neg_samples is None:
        num_neg_samples = edge_index.size(1)
    pos_edges = edge_index.t().tolist()
    pos_set = set([(u, v) for u, v in pos_edges])
    neg_edges = []
    max_attempts = num_neg_samples * 10  # 防止无限循环
    attempts = 0
    while len(neg_edges) < num_neg_samples and attempts < max_attempts:
        u = random.randint(0, num_nodes - 1)
        v = random.randint(0, num_nodes - 1)
        attempts += 1
        # 基础过滤
        if u == v or (u, v) in pos_set or (v, u) in pos_set:
            continue
        # 时间约束（如果提供time_window）
        if time_window is not None:
            # 这里可以添加您的时间约束逻辑
            # 例如：确保负样本的时间差大于某个阈值
            pass
        neg_edges.append([u, v])
    if len(neg_edges) < num_neg_samples:
        print(f"Warning: Only got {len(neg_edges)}/{num_neg_samples} negative samples")
    return torch.tensor(neg_edges).t().to(edge_index.device)

def average_rank_hits_at_k(ranks, k):
    """计算基于平均排名的 Hits@K"""
    ranks = torch.tensor(ranks, dtype=torch.float32)
    clipped_ranks = torch.min(ranks, torch.tensor(k))
    return clipped_ranks.mean().item()

def train(model, train_loader, optimizer, device):
    model.train()
    total_loss = 0
    total_samples = 0
    for count, temporal_sequence in enumerate(islice(train_loader, 80), 1):
        optimizer.zero_grad()
        # 类型检查（确保是Data对象列表）
        if not isinstance(temporal_sequence[0], Data):
            raise TypeError(f"预期List[Data]，实际得到 {type(temporal_sequence[0])}")
        # 正向传播（模型自动处理时序）
        representations = model(temporal_sequence)  # 返回各时间步的节点表示
        # 仅用最后一个时间步计算损失（或自定义其他逻辑）
        last_snapshot = temporal_sequence[-1]
        z = representations[-1]  # 最终时间步的节点嵌入
        # 获取依赖边
        dep_mask = (last_snapshot.edge_source == 0)
        pos_edges = last_snapshot.edge_index[:, dep_mask]
        if pos_edges.size(1) == 0:  # 无依赖边则跳过
            continue
        # 正负样本预测
        pos_scores = model.predict_links(z[pos_edges[0]], z[pos_edges[1]])
        neg_edges = negative_sampling(pos_edges, last_snapshot.num_nodes)
        neg_scores = model.predict_links(z[neg_edges[0]], z[neg_edges[1]])
        # 计算损失
        loss = F.binary_cross_entropy_with_logits(
            torch.cat([pos_scores, neg_scores]),
            torch.cat([torch.ones_like(pos_scores), torch.zeros_like(neg_scores)]))
        loss.backward()
        optimizer.step()
        total_loss += loss.item() * pos_edges.size(1)
        total_samples += pos_edges.size(1)

    # 如果没有任何有效样本，返回 NaN
    return total_loss / total_samples if total_samples > 0 else float('nan')


@torch.no_grad()
def test(model, loader, device, k=10):
    model.eval()
    preds, labels = [], []
    reciprocal_ranks = []
    true_positives = 0
    actual_positives = 0
    average_ranks = []  # 新增：用于存储正样本的排名
    for temporal_sequence in loader:
        try:
            sequence = [data.to(device) for data in temporal_sequence]
            representations = model(sequence)
            last_snapshot = sequence[-1]
            z = representations[-1]
            dep_mask = (last_snapshot.edge_source == 0)
            pos_edges = last_snapshot.edge_index[:, dep_mask]
            if pos_edges.size(1) == 0:  # 无依赖边则跳过
                continue
            # 更新实际正样本计数
            actual_positives += pos_edges.size(1)
            # 正负样本预测
            pos_scores = model.predict_links(z[pos_edges[0]], z[pos_edges[1]]).sigmoid().cpu()
            neg_edges = negative_sampling(pos_edges, last_snapshot.num_nodes)
            neg_scores = model.predict_links(z[neg_edges[0]], z[neg_edges[1]]).sigmoid().cpu()
            # 合并正负样本得分
            all_scores = torch.cat([pos_scores, neg_scores])
            all_labels = torch.cat([torch.ones_like(pos_scores), torch.zeros_like(neg_scores)])
            # 计算AUC
            preds.extend(all_scores.numpy())
            labels.extend(all_labels.numpy())
            # 计算MRR和平均排名
            sorted_indices = torch.argsort(all_scores, descending=True)  # 按分数排序
            for i in range(pos_scores.size(0)):  # 遍历每个正样本
                rank = torch.nonzero(sorted_indices == i)[0].item() + 1  # 找到当前正样本的排名
                reciprocal_rank = 1.0 / rank
                reciprocal_ranks.append(reciprocal_rank)
                # 收集正样本的排名（限制在 K 范围内）
                clipped_rank = min(rank, k)
                average_ranks.append(clipped_rank)
            # 计算Recall @ K
            top_k_indices = sorted_indices[:k]
            recall_at_k = (top_k_indices < pos_scores.size(0)).sum().item() / pos_scores.size(0)
            true_positives += recall_at_k * pos_scores.size(0)
        except Exception as e:
            print(f"验证出错: {str(e)}")
            continue
    # 如果没有有效预测，返回 NaN
    if not preds:
        print("警告: 没有产生任何有效预测")
        return float('nan'), float('nan'), float('nan'), float('nan')
    try:
        auc = roc_auc_score(np.array(labels), np.array(preds))
    except Exception as e:
        print(f"AUC计算失败: {str(e)}")
        auc = float('nan')
    mrr = np.mean(reciprocal_ranks) if reciprocal_ranks else float('nan')
    recall = true_positives / actual_positives if actual_positives > 0 else float('nan')
    hits_at_k = np.mean(average_ranks) if average_ranks else float('nan')  # 计算平均排名 Hits@K
    return auc, mrr, recall, hits_at_k

if __name__ == "__main__":
    # 设备设置
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    # 创建数据集
    graph_dir = 'D:\CodeTest\Python\DAST-GNN\DATA4'
    node_dir = 'D:\CodeTest\Python\DAST-GNN\DATA4'
    dataset = DynamicGraphDataset(graph_dir, node_dir)
    print("数据集大小：", len(dataset))
    # 划分数据集（保持时序连续性）
    train_set, val_set, test_set = split_temporal_dataset(
        dataset,
        train_ratio=0.8,
        val_ratio=0.1,
        test_ratio=0.1,
        seed=42
    )
    # 创建数据加载器
    train_loader = DataLoader(train_set, batch_size=1, shuffle=True,collate_fn=temporal_collate_fn,)
    val_loader = DataLoader(val_set, batch_size=1)
    test_loader = DataLoader(test_set, batch_size=1)
    print("训练集大小：", len(train_loader))
    # 初始化模型
    model = GCNGRU(
        node_dim=32,  # 需与数据集实际维度匹配
        hidden_dim=64,
        device=device,
        num_layers=2,
        dropout=0.2

    ).to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=0.001, weight_decay=1e-4)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(optimizer, 'max', patience=5)
    # 训练循环
    best_auc = 0
    # 设置 MRR 和 Recall 的最低阈值
    MRR_THRESHOLD = 0.6
    RECALL_THRESHOLD = 0.8
    K=10
    for epoch in range(1, 51):
        loss = train(model, train_loader, optimizer, device)
        val_auc, val_mrr, val_recall, val_hits_at_k = test(model, val_loader, device, k=K)

        # 处理 NaN 值
        loss_str = f"{loss:.4f}" if not math.isnan(loss) else "NaN"
        auc_str = f"{val_auc:.4f}" if not math.isnan(val_auc) else "NaN"
        mrr_str = f"{val_mrr:.4f}" if not math.isnan(val_mrr) else "NaN"
        recall_str = f"{val_recall:.4f}" if not math.isnan(val_recall) else "NaN"
        hits_at_k_str = f"{val_hits_at_k:.4f}" if not math.isnan(val_hits_at_k) else "NaN"

        print(
            f'Epoch {epoch:03d} | Loss: {loss_str} | Val AUC: {auc_str} | Val MRR: {mrr_str} | Val Recall: {recall_str} | Val Hits@{K}: {hits_at_k_str}')

        # 更新学习率（跳过 NaN）
        if not math.isnan(val_auc):
            scheduler.step(val_auc)

        # 保存模型（根据 AUC 决定是否保存）
        if not math.isnan(val_auc) and (epoch == 1 or val_auc > best_auc):
            best_auc = val_auc
            torch.save(model.state_dict(), 'best_model.pth')
            print(f"保存最佳模型，AUC: {best_auc:.4f}")

    # 最终测试
    model.load_state_dict(torch.load('best_model.pth'))
    test_auc, test_mrr, test_recall,hits_at_k = test(model, test_loader, device)
    # 打印最终测试结果
    print(f'\nFinal Test Results:')
    print(f' - AUC: {test_auc:.4f}')
    print(f' - MRR: {test_mrr:.4f}')
    print(f' - Recall: {test_recall:.4f}')
    print(f' - Hits@k: {hits_at_k:.4f}')

    pass
