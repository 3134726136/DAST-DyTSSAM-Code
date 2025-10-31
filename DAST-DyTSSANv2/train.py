import os

from sklearn.metrics import roc_auc_score, accuracy_score, f1_score
import numpy as np
from sklearn.model_selection import train_test_split
from torch.utils.data import Dataset  # 添加这行导入
import numpy as np
from torch.utils.data import Subset
from collections import defaultdict
from dataset import DynamicGraphDataset
# from Model import GCNGRU
from model import GCNGRU_NoTemporal
import torch
from torch_geometric.data import Data, Batch
from torch_geometric.loader import DataLoader
from torch import nn
import random
from sklearn.metrics import f1_score
from sklearn.metrics import roc_auc_score, recall_score
import math
import json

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
    test_sequences = valid_sequences[num_train:num_train + num_val]
    val_sequences = valid_sequences[num_train + num_val:]
    return train_sequences, val_sequences, test_sequences

def temporal_collate_fn(batch):
    assert len(batch) == 1, "本实现仅支持batch_size=1"
    temporal_sequence = batch[0]
    # 验证数据类型
    if not isinstance(temporal_sequence, list) or not all(isinstance(d, Data) for d in temporal_sequence):
        raise TypeError("输入应为List[Data]")
    # 返回序列本身(已经是列表形式)
    return temporal_sequence

def negative_sampling(edge_index, num_nodes, graph_id,node_types,num_neg_samples=None, time_window=None):
    """考虑时间约束的负采样"""
    if num_neg_samples is None:
        num_neg_samples = edge_index.size(1)
    pos_edges = edge_index.t().tolist()
    pos_set = set([(u, v) for u, v in pos_edges])
    neg_edges = []
    max_attempts = num_neg_samples * 10  # 防止无限循环
    attempts = 0
    node_type=['Assign', 'AugAssign', 'Call', 'Return', 'Global', 'Expr', 'target', 'iter','FunctionDef', 'ClassDef', 'If', 'For', 'While', 'Module']
    while len(neg_edges) < num_neg_samples and attempts < max_attempts:
        u = random.randint(0, num_nodes - 1)
        v = random.randint(0, num_nodes - 1)
        attempts += 1
        # 基础过滤
        if (u == v or (u, v) in pos_set or (v, u) in pos_set):
            continue
        neg_edges.append([u, v])
    if len(neg_edges) < num_neg_samples:
        print(f"Warning: Only got {len(neg_edges)}/{num_neg_samples} negative samples")
    return torch.tensor(neg_edges).t().to(edge_index.device)

def negative_sampling2(edge_index, num_nodes, graph_id, node_types, num_neg_samples=None):
    if num_neg_samples is None:
        num_neg_samples = edge_index.size(1)

    pos_edges = edge_index.t().tolist()
    pos_set = set((u, v) for u, v in pos_edges)
    neg_edges = []

    # 获取当前图中的节点类型映射
    current_node_types = {
        nid: node_types[(graph_id, nid)]
        for nid in range(num_nodes)
        if (graph_id, nid) in node_types
    }

    # 阶段1：优先采样类型匹配的负边
    valid_node_pairs = []
    node_list = list(current_node_types.keys())

    # 预计算所有可能的有效节点对（排除自环和正边）
    for i in range(len(node_list)):
        for j in range(len(node_list)):
            u, v = node_list[i], node_list[j]
            if u != v and (u, v) not in pos_set and (v, u) not in pos_set:
                # 添加类型约束规则（示例：语句节点不能连接块节点）
                u_type = current_node_types[u]
                v_type = current_node_types[v]
                if (u_type in ['Assign', 'Call'] and v_type in ['If', 'For']):
                    continue  # 跳过不符合语义的边
                valid_node_pairs.append((u, v))

    # 如果存在有效节点对，优先从中采样
    if valid_node_pairs:
        # 计算需要采样的数量（不超过有效对数量）
        phase1_samples = min(num_neg_samples, len(valid_node_pairs))
        sampled_indices = random.sample(range(len(valid_node_pairs)), phase1_samples)
        neg_edges.extend([valid_node_pairs[i] for i in sampled_indices])

    # 阶段2：如果有效负边不足，补充随机负边
    remaining_samples = num_neg_samples - len(neg_edges)
    # print("如果有效负边不足，补充随机负边")
    if remaining_samples > 0:
        attempts = 0
        max_attempts = remaining_samples * 10

        while len(neg_edges) < num_neg_samples and attempts < max_attempts:
            u = random.randint(0, num_nodes - 1)
            v = random.randint(0, num_nodes - 1)
            attempts += 1

            # 基础过滤条件
            if u == v or (u, v) in pos_set or (v, u) in pos_set:
                continue

            # 如果节点类型信息可用，尽量避开明显不合理的组合
            if (graph_id, u) in node_types and (graph_id, v) in node_types:
                u_type = node_types[(graph_id, u)]
                v_type = node_types[(graph_id, v)]
                if u_type in ['Module'] and v_type in ['Return']:
                    continue  # 示例：跳过明显不合理的组合

            neg_edges.append([u, v])

    # 最终检查
    if len(neg_edges) < num_neg_samples:
        print(f"警告：仅生成 {len(neg_edges)}/{num_neg_samples} 个负样本")

    return torch.tensor(neg_edges).t().to(edge_index.device)

def average_rank_hits_at_k(ranks, k):
    """计算基于平均排名的 Hits@K"""
    ranks = torch.tensor(ranks, dtype=torch.float32)
    clipped_ranks = torch.min(ranks, torch.tensor(k))
    return clipped_ranks.mean().item()

def train(model, train_loader, optimizer, device):
    model.train()
    total_loss = 0
    criterion_link = nn.BCEWithLogitsLoss()
    criterion_dep = nn.CrossEntropyLoss(ignore_index=-1)

    for batch_idx, temporal_sequence in enumerate(train_loader):
        if batch_idx > 80:
            break

        graph_id=temporal_sequence[0].graph_id.item()
        # print(batch_idx,graph_id)
        optimizer.zero_grad()
        sequence = [data.to(device) for data in temporal_sequence]
        last_snapshot = sequence[-2]

        # 直接从Data对象获取节点类型列表
        node_types = last_snapshot.node_type[0]  # 现在是一个字符串列表

        # 前向传播
        representations = model(sequence)
        z = representations[-1]

        # 准备边数据
        dep_mask = (last_snapshot.edge_source == 0)
        pos_edges = last_snapshot.edge_index[:, dep_mask]

        if pos_edges.size(1) == 0:
            continue

        # 获取边对应的节点类型（直接使用节点索引）
        src_types = [node_types[i] for i in pos_edges[0].tolist()]
        tgt_types = [node_types[i] for i in pos_edges[1].tolist()]

        # 链路预测（带类型约束）
        pos_scores, dep_logits = model.predict_links(
            z[pos_edges[0]],
            z[pos_edges[1]],
            src_types,
            tgt_types
        )

        # 负采样（简化版，实际使用时需调整）
        neg_edges = negative_sampling2(pos_edges, last_snapshot.num_nodes, graph_id, dataset.node_types)

        # 负样本预测
        neg_src_types = [node_types[i] for i in neg_edges[0].tolist()]
        neg_tgt_types = [node_types[i] for i in neg_edges[1].tolist()]
        neg_scores, _ = model.predict_links(
            z[neg_edges[0]],
            z[neg_edges[1]],
            neg_src_types,
            neg_tgt_types
        )
        # 计算链路损失
        link_labels = torch.cat([
            torch.ones_like(pos_scores),
            torch.zeros_like(neg_scores)
        ])
        loss_link = criterion_link(torch.cat([pos_scores, neg_scores]), link_labels)

        # 计算依赖类型损失（仅正样本）
        dep_labels = last_snapshot.edge_label[dep_mask]
        valid_dep_mask = (dep_labels != -1)  # 忽略无效标签
        if valid_dep_mask.any():
            loss_dep = criterion_dep(dep_logits[valid_dep_mask],
                                     dep_labels[valid_dep_mask])
        else:
            loss_dep = 0.0

        # 总损失
        loss = loss_link + 0.5 * loss_dep  # 可调整权重
        loss.backward()
        optimizer.step()

        total_loss += loss.item()

    return total_loss / (batch_idx + 1)

@torch.no_grad()
def test(model, loader, device, k=10):
    model.eval()

    # 初始化所有原始指标容器
    all_preds = []
    all_labels = []
    hits_at_k_count_total = 0
    precision_at_k_total = 0
    actual_positives_total = 0
    average_precisions = []
    reciprocal_ranks = []
    average_ranks = []
    all_dep_preds = []
    all_dep_labels = []

    for temporal_sequence in loader:
        try:
            sequence = [data.to(device) for data in temporal_sequence]
            last_snapshot = sequence[-2]

            # 与训练代码一致的节点类型获取方式
            node_types = last_snapshot.node_type[0]  # 字符串列表

            # 前向传播
            representations = model(sequence)
            z = representations[-1]


            # 边数据处理（保持与训练一致）
            dep_mask = (last_snapshot.edge_source == 0)
            pos_edges = last_snapshot.edge_index[:, dep_mask]

            if pos_edges.size(1) == 0:
                continue

            # 获取边类型信息（与训练代码完全一致）
            src_types = [node_types[i] for i in pos_edges[0].tolist()]
            tgt_types = [node_types[i] for i in pos_edges[1].tolist()]

            # 带类型约束的预测（与训练一致）
            pos_scores, pos_dep_logits = model.predict_links(
                z[pos_edges[0]],
                z[pos_edges[1]],
                src_types,
                tgt_types
            )

            # 使用相同的负采样函数
            neg_edges = negative_sampling2(
                pos_edges,
                last_snapshot.num_nodes,
                last_snapshot.graph_id.item(),
                dataset.node_types
            )

            # 负样本预测（带类型约束）
            neg_src_types = [node_types[i] for i in neg_edges[0].tolist()]
            neg_tgt_types = [node_types[i] for i in neg_edges[1].tolist()]
            neg_scores, neg_dep_logits = model.predict_links(
                z[neg_edges[0]],
                z[neg_edges[1]],
                neg_src_types,
                neg_tgt_types
            )

            # === 完全保留原始指标计算逻辑 ===
            # 1. 链路预测结果收集
            all_scores = torch.cat([pos_scores, neg_scores]).view(-1).cpu()
            all_labels_tensor = torch.cat([
                torch.ones_like(pos_scores),
                torch.zeros_like(neg_scores)
            ]).long().cpu()

            all_preds.extend(all_scores.numpy())
            all_labels.extend(all_labels_tensor.numpy())

            # 2. 排序指标计算
            sorted_indices = torch.argsort(all_scores, descending=True)
            sorted_labels = all_labels_tensor[sorted_indices]

            # MAP计算
            precisions_at_k = []
            relevant_count = 0
            cumulative_precision = 0.0
            for i in range(len(sorted_labels)):
                if sorted_labels[i] == 1:
                    relevant_count += 1
                    precision_at_i = relevant_count / (i + 1)
                    cumulative_precision += precision_at_i
            if relevant_count > 0:
                average_precisions.append(cumulative_precision / relevant_count)

            # MRR和Rank计算
            for i in range(pos_scores.size(0)):
                rank = torch.nonzero(sorted_indices == i)[0].item() + 1
                reciprocal_ranks.append(1.0 / rank)
                average_ranks.append(min(rank, k))

            # Hits@K/Precision@K
            top_k_indices = sorted_indices[:k]
            num_true_in_top_k = (all_labels_tensor[top_k_indices] == 1).sum().item()
            hits_at_k_count_total += num_true_in_top_k
            precision_at_k_total += num_true_in_top_k
            actual_positives_total += pos_edges.size(1)

            # 3. 边类型分类评估（仅正样本）
            if pos_dep_logits is not None:
                all_dep_preds.append(torch.argmax(pos_dep_logits.cpu(), dim=-1))
                all_dep_labels.append(last_snapshot.edge_label[dep_mask].cpu())

            # # 负样本的依赖类型处理（保持原始假设）
            # if neg_dep_logits is not None:
            #     neg_dep_labels = torch.zeros_like(neg_dep_logits[:, 0], dtype=torch.long).cpu()
            #     all_dep_preds.append(torch.argmax(neg_dep_logits.cpu(), dim=-1))
            #     all_dep_labels.append(neg_dep_labels)

        except Exception as e:
            print(f"验证出错: {str(e)}")
            continue

    # === 最终指标汇总（完全保留原始格式）===
    # AUC
    auc = roc_auc_score(all_labels, all_preds) if len(all_preds) > 0 and len(set(all_labels)) >= 2 else float('nan')

    # Recall@K / Hits@K
    recall_at_k = hits_at_k_count_total / actual_positives_total if actual_positives_total > 0 else float('nan')
    hits_at_k = recall_at_k

    # Precision@K
    precision_at_k = precision_at_k_total / (len(loader) * k) if k > 0 else float('nan')

    # MAP
    map_score = np.mean(average_precisions) if average_precisions else float('nan')

    # MRR
    mrr = np.mean(reciprocal_ranks) if reciprocal_ranks else float('nan')

    # 平均排名
    avg_rank = np.mean(average_ranks) if average_ranks else float('nan')

    # 边类型分类指标
    if all_dep_preds and all_dep_labels:
        all_dep_preds = torch.cat(all_dep_preds).numpy()
        all_dep_labels = torch.cat(all_dep_labels).numpy()
        dep_accuracy = accuracy_score(all_dep_labels, all_dep_preds)
        dep_f1_macro = f1_score(all_dep_labels, all_dep_preds, average='macro')
    else:
        dep_accuracy = float('nan')
        dep_f1_macro = float('nan')

    return (
        auc,
        recall_at_k,
        hits_at_k,
        precision_at_k,
        map_score,
        mrr,
        avg_rank,
        dep_accuracy,
        dep_f1_macro
    )

if __name__ == "__main__":
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    graph_dir = r'D:\CodeTest\Python\DAST-GNN\DATA4'
    node_dir = r'D:\CodeTest\Python\DAST-GNN\DATA4'
    dataset = DynamicGraphDataset(graph_dir, node_dir)

    print("数据集大小：", len(dataset))

    train_set, val_set, test_set = split_temporal_dataset(
        dataset,
        train_ratio=0.8,
        val_ratio=0.1,
        test_ratio=0.1,
        seed=42
    )

    train_loader = DataLoader(train_set, batch_size=1, shuffle=True, collate_fn=temporal_collate_fn)
    val_loader = DataLoader(val_set, batch_size=1, collate_fn=temporal_collate_fn)
    test_loader = DataLoader(test_set, batch_size=1, collate_fn=temporal_collate_fn)

    print("训练集大小：", len(train_loader))
    num_dep_classes = len(dataset.dep_label_to_idx)
    model = GCNGRU_NoTemporal(
        node_dim=32,
        hidden_dim=64,
        edge_feat_dim=16,
        time_dim=16,
        device=device,
        dep_idx_to_label=dataset.dep_idx_to_label,
        num_layers=2,
        dropout=0.2,
        use_attention=True,
        num_dep_classes=num_dep_classes,
    ).to(device)

    optimizer = torch.optim.Adam(model.parameters(), lr=0.0001, weight_decay=1e-4)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(optimizer, 'max', patience=5)
    best_auc = 0
    K = 10
    # 初始化历史记录结构
    history = {
        'epochs': [],  # 改为列表存储每个epoch的完整记录
        'best_epoch': -1,
        'best_auc': 0.0
    }

    for epoch in range(1, 51):
        loss = train(model, train_loader, optimizer, device)
        val_auc, val_recall, val_hits, val_precision, val_map, val_mrr, val_avg_rank, val_dep_acc, val_dep_f1 = test(
            model, val_loader, device, k=K)

        # 构建当前epoch记录
        epoch_record = {
            'epoch': epoch,
            'train_loss': float(loss),  # 确保是Python原生float
            'val_auc': float(val_auc),
            'val_recall': float(val_recall),
            'val_hits': float(val_hits),
            'val_precision': float(val_precision),
            'val_map': float(val_map),
            'val_mrr': float(val_mrr),
            'val_avg_rank': float(val_avg_rank),
            'val_dep_acc': float(val_dep_acc),
            'val_dep_f1': float(val_dep_f1)
        }
        # 添加到历史记录
        history['epochs'].append(epoch_record)

        print(f"Epoch {epoch:03d}")
        print(f"- Loss: {loss:.4f}")
        print(
            f" - AUC: {val_auc:.4f} | Recall@{K}: {val_recall:.4f} | Hits@{K}: {val_hits:.4f} | Precision@{K}: {val_precision:.4f}")
        print(f" - MAP: {val_map:.4f} | Avg Rank: {val_avg_rank:.2f}")
        print(f" - Dependency Accuracy: {val_dep_acc:.4f} | F1-Macro: {val_dep_f1:.4f}")

        if not math.isnan(val_auc):
            scheduler.step(val_auc)

        if not math.isnan(val_auc) and val_auc > best_auc:
            best_auc = val_auc
            best_result = {
                'AUC': val_auc,
                'Recall@10': val_recall,
                'Hits@10': val_hits,
                'Precision@10': val_precision,
                'MAP': val_map,
                'MRR': val_mrr,
                'Avg Rank': val_avg_rank,
                'Dependency Accuracy': val_dep_acc,
                'F1-Macro': val_dep_f1,
            }
            torch.save(model.state_dict(), 'best_model.pth')
            print(f"保存最佳模型，AUC: {best_auc:.4f}")
    # 训练结束后保存完整历史
    def convert_tensors(obj):
        if isinstance(obj, torch.Tensor):
            return obj.cpu().tolist()
        return obj

    with open('D:\CodeTest\Python\DAST-GNN\DAST-DyTSSANv2\history.json', 'w') as f:
        json.dump({k: convert_tensors(v) for k, v in history.items()}, f, indent=2)
    # 输出训练过程中的最优验证集结果
    print("\n训练过程中的最优验证集结果：")
    print(
        f" - AUC: {best_result['AUC']:.4f} | Recall@10: {best_result['Recall@10']:.4f} | Hits@10: {best_result['Hits@10']:.4f} | Precision@10: {best_result['Precision@10']:.4f}")
    print(f" - MAP: {best_result['MAP']:.4f} | MRR: {best_result['MRR']:.4f} | Avg Rank: {best_result['Avg Rank']:.2f}")
    print(f" - Dependency Accuracy: {best_result['Dependency Accuracy']:.4f} | F1-Macro: {best_result['F1-Macro']:.4f}")

    # 使用最佳模型进行测试集评估
    model.load_state_dict(torch.load('best_model.pth'))
    test_auc, test_recall, test_hits, test_precision, test_map, test_mrr, test_avg_rank, test_dep_acc, test_dep_f1 = test(
        model, test_loader, device, k=K)

    print("\nFinal Test Results:")
    print(
        f" - AUC: {test_auc:.4f} | Recall@{K}: {test_recall:.4f} | Hits@{K}: {test_hits:.4f} | Precision@{K}: {test_precision:.4f}")
    print(f" - MAP: {test_map:.4f} | MRR: {test_mrr:.4f} | Avg Rank: {test_avg_rank:.2f}")
    print(f" - Dependency Accuracy: {test_dep_acc:.4f} | F1-Macro: {test_dep_f1:.4f}")
