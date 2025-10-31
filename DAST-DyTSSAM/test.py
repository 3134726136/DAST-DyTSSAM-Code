import os
import json
class ASTAnalyzer:
    def __init__(self, nodes):
        """
        :param nodes: 原始节点列表
        """
        self.nodes = {node['id']: node for node in nodes}  # 构建ID到节点的映射
        self.root = self._find_root()  # 自动查找根节点

    def _find_root(self):
        """查找根节点（没有父节点的节点）"""
        child_ids = set()
        for node in self.nodes.values():
            child_ids.update(node['children'])
        root_candidates = set(self.nodes.keys()) - child_ids
        return self.nodes[root_candidates.pop()] if root_candidates else None

    def get_node_depth(self, node_id):
        """获取节点在树中的深度（根节点为0）"""
        depth = 0
        current_id = node_id
        while current_id != self.root['id']:
            current_id = self._find_parent(current_id)
            if current_id is None:  # 处理孤立节点
                return -1
            depth += 1
        return depth

    def _find_parent(self, node_id):
        """查找节点的父节点ID"""
        for parent_id, node in self.nodes.items():
            if node_id in node['children']:
                return parent_id
        return None

    def get_path_to_root(self, node_id):
        """获取节点到根的路径"""
        path = []
        current_id = node_id
        while current_id is not None:
            path.append(self.nodes[current_id])
            current_id = self._find_parent(current_id)
        return path[::-1]  # 反转为从根到节点

    def get_subtree_size(self, node_id):
        """获取以该节点为根的子树大小（包含自身）"""
        count = 1  # 包含自己
        for child_id in self.nodes[node_id]['children']:
            count += self.get_subtree_size(child_id)
        return count

    def visualize_position(self, node_id):
        """可视化节点在树中的位置"""
        path = self.get_path_to_root(node_id)
        indent = ""
        for node in path:
            print(f"{indent}└─ {node['type']}(id={node['id']}, time={node['time']})")
            indent += "  "

graph_dir = r'D:\CodeTest\Python\DAST-GNN\DATA4\graph_nodes89.json'
if os.path.exists(graph_dir):
    with open(graph_dir) as f:
        nodes = json.load(f)
analyzer = ASTAnalyzer(nodes)
node_id=13
print(f"节点 {node_id} 的深度: {analyzer.get_node_depth(node_id)}")
print(f"到根的路径:")
for node in analyzer.get_path_to_root(node_id):
    print(f"  → {node['type']}(id={node['id']})")