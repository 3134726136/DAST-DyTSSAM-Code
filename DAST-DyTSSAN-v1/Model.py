import torch
import torch.nn as nn
import torch.nn.functional as F
from torch_geometric.nn import GCNConv


class GCNGRU(nn.Module):
    def __init__(self, node_dim, hidden_dim,device, num_layers=2, dropout=0.2):
        """
        GCN-GRU动态图神经网络
        Args:
            node_dim: 节点特征维度
            hidden_dim: 隐藏层维度
            num_layers: GRU层数
            dropout: Dropout概率
        """
        super().__init__()
        self.device=device
        self.hidden_dim = hidden_dim
        self.memory_bank = MemoryBank(hidden_dim, device)
        # GCN部分（共享权重）
        self.gcn_convs = nn.ModuleList([
            GCNConv(node_dim, hidden_dim),
            GCNConv(hidden_dim, hidden_dim)
        ])
        # GRU部分（处理时序）
        self.gru = nn.GRU(hidden_dim, hidden_dim, num_layers=num_layers,
                          dropout=dropout if num_layers > 1 else 0)
        # 动态节点记忆库
        self.node_memory = nn.ParameterDict()
        # 预测头
        self.link_predictor = nn.Sequential(
            nn.Linear(2 * hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, 1)
        )
        self.dropout = nn.Dropout(dropout)

    def init_node_memory(self, graph_id, num_nodes):
        """初始化节点记忆"""
        mem_key = f"graph_{graph_id}"
        if mem_key not in self.node_memory:
            self.node_memory[mem_key] = nn.Parameter(
                torch.zeros(num_nodes, self.hidden_dim),
                requires_grad=False
            )
        return self.node_memory[mem_key]

    def forward(self, temporal_sequence):
        """
        处理动态图序列
        Args:
            temporal_sequence: List[Data] 按时间排序的图序列
        Returns:
            List[torch.Tensor] 每个时间步的节点表示
        """
        graph_id = temporal_sequence[0].graph_id.item()
        all_representations = []
        # 设备一致性检查
        try:
            temporal_sequence = [
                data.to(self.device)
                for data in temporal_sequence
            ]
        except:
            print(graph_id,"设备不一致")
        # 初始化记忆和隐藏状态
        h = None
        for snapshot in temporal_sequence:
            current_nodes = snapshot.num_nodes
            # ========== 1. 记忆处理 ==========
            # 获取当前记忆（自动处理初始化/扩容）
            memory = self._get_memory(graph_id, current_nodes)
            # ========== 2. GCN编码 ==========
            x = snapshot.x
            for conv in self.gcn_convs[:-1]:
                x = conv(x, snapshot.edge_index).relu()
                x = self.dropout(x)
            x = self.gcn_convs[-1](x, snapshot.edge_index)
            # ========== 3. 残差连接 ==========
            # 维度对齐：截取或填充记忆
            if memory.size(0) < current_nodes:
                padding = torch.zeros(current_nodes - memory.size(0),
                                      self.hidden_dim).to(self.device)
                memory = torch.cat([memory, padding], dim=0)
            else:
                memory = memory[:current_nodes]
            x = x + memory  # 残差连接
            # ========== 4. GRU时序处理 ==========
            gru_input = x.unsqueeze(0)  # (1, N, D)
            # 调整隐藏状态维度（如果节点数变化）
            if h is not None and h.size(1) != gru_input.size(1):
                new_h = torch.zeros_like(gru_input.expand(h.size(0), -1, -1))
                min_nodes = min(h.size(1), gru_input.size(1))
                new_h[:, :min_nodes] = h[:, :min_nodes]
                h = new_h
            # GRU更新
            _, h = self.gru(gru_input, h) if h is not None else self.gru(gru_input)
            node_rep = h[-1]  # (N, D)
            # ========== 5. 更新记忆库 ==========
            self._update_memory(graph_id, node_rep.detach(), current_nodes)
            # 保存当前时间步结果
            all_representations.append(node_rep)
        return all_representations

    def predict_links(self, z_src, z_tgt):
        """链接预测"""
        return self.link_predictor(torch.cat([z_src, z_tgt], dim=-1)).squeeze(-1)

    def _get_memory(self, graph_id, required_nodes):
        """安全获取记忆（自动处理初始化/扩容）"""
        mem_key = f"graph_{graph_id}"
        # 初始化或扩容
        if mem_key not in self.node_memory or \
                self.node_memory[mem_key].size(0) < required_nodes:
            new_size = max(required_nodes * 2, 1024)  # 2倍扩容，最小1024
            new_mem = torch.zeros(new_size, self.hidden_dim).to(self.device)
            # 保留旧数据
            if mem_key in self.node_memory:
                old_mem = self.node_memory[mem_key]
                new_mem[:old_mem.size(0)] = old_mem
            self.node_memory[mem_key] = nn.Parameter(new_mem, requires_grad=False)
        return self.node_memory[mem_key][:required_nodes]

    def _update_memory(self, graph_id, new_memory, current_nodes):
        """安全更新记忆库"""
        mem_key = f"graph_{graph_id}"
        assert mem_key in self.node_memory, "记忆库未初始化"
        assert self.node_memory[mem_key].size(0) >= current_nodes, "记忆库容量不足"
        self.node_memory[mem_key].data[:current_nodes] = new_memory[:current_nodes]


class MemoryBank:
    def __init__(self, hidden_dim, device):
        self.bank = nn.ParameterDict()
        self.hidden_dim = hidden_dim
        self.device = device
    def update(self, graph_id, new_mem, current_nodes):
        mem_key = f"graph_{graph_id}"
        # 扩展逻辑
        if mem_key not in self.bank or self.bank[mem_key].size(0) < current_nodes:
            new_size = max(current_nodes * 2, self.bank.get(mem_key, torch.zeros(0)).size(0))
            new_tensor = torch.zeros(new_size, self.hidden_dim).to(self.device)
            if mem_key in self.bank:
                old = self.bank[mem_key]
                new_tensor[:old.size(0)] = old
            self.bank[mem_key] = nn.Parameter(new_tensor, requires_grad=False)
        # 安全写入
        self.bank[mem_key].data[:current_nodes] = new_mem[:current_nodes]
    def get(self, graph_id, num_nodes):
        mem_key = f"graph_{graph_id}"
        if mem_key not in self.bank:
            self.update(mem_key, torch.zeros(num_nodes, self.hidden_dim), num_nodes)
        return self.bank[mem_key][:num_nodes]