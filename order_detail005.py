import re
from collections import deque
import sys
import ast
sys.path.append('E:\Code\Python\MyDASTTest')
sys.path.append('E:\Code\Python')
# print(sys.path)
from codefinal2.MyDASTTest import VisitTreeaddTest as VTT
from codefinal2.MyDASTTest.analyseTest import select_programmer_data as pdl
import TraverseTree.utils as utils
Tree=VTT.m

#遍历语法树，切分成语句块
statement_list=['Assign','AugAssign','Call','Return','Global','Expr']
block_list=['FunctionDef','ClassDef','If','For','While','Module']

class Node:
    def __init__(self, type, time=None, id=None, operation=None, source=None,
                 codecontext=None, children=None, edges=None, dependency=None, value=None, path=None, lineNumber=None):
        self.type = type
        self.time = time
        self.id = id
        self.operation = operation
        self.source = source
        self.codecontext = codecontext
        self.children = children or []
        self.edges = edges or {}
        self.dependency = dependency if dependency is not None else {}
        self.value = value
        self.path = path
        self.block_info = {}
        self.lineNumber = lineNumber  # 添加 lineNumber 属性
        self.info = {}
        self.status_info='addition'
        self.block_data_info={}
        self.locality_weight=0
#边的数据类型以及添加边的函数
class Edge:
    def __init__(self, target, labels=None):
        self.target = target
        self.labels = labels or []
def add_edge(node, target, labels=None):
    """为当前节点添加一条指向目标节点的边，并附带标签"""
    if node==target:
        return
    edge = Edge(target, labels)
    # if edge in node.edges[target]:
    #     return
    node.edges[target] = edge
def add_dependency(node, target, labels=None):
    """为当前节点添加一条指向目标节点的边，并附带标签"""
    edge = Edge(target, labels)
    node.dependency[target] = edge

def ast_to_node(ast):
    """将AST字典转换为Node对象"""
    possible_sources = ['codeSource', 'source', ' Source']
    source_info = next((ast.get(source_key) for source_key in possible_sources if source_key in ast), 'Unknown')
    possible_operation = ['operation', ' operation']
    operation_info = next((ast.get(operation_key) for operation_key in possible_operation if operation_key in ast),
                          None)
    type = ast['type']
    time = ast.get('time')
    operation = operation_info
    source = source_info
    codecontext = ast.get('CodeContext')
    id = ast.get('id')
    children = [ast_to_node(child) for child in ast.get('children', [])]
    edges = {}
    value = ast.get('value', None)
    lineNumber = ast.get('lineNumber')  # 提取 lineNumber 信息
    return Node(type, time, id, operation, source, codecontext, children, edges, value=value, path=None,
                lineNumber=lineNumber)

# 将AST字典转换为Node对象并添加id属性
root_node = ast_to_node(Tree[0])
def dfs_traversal_simplify2(node, depth=1):
    node_count = 0
    stack = [(node, depth, [])]  # 初始化栈，包含根节点、其初始深度和空路径列表

    while stack:
        current_node, depth, path = stack.pop()  # 弹出栈顶的节点、其深度和路径列表

        # 为节点添加唯一标识
        node_count += 1
        current_node.id = node_count

        # 为节点添加路径属性
        current_node.path = path + [current_node]

        # process_node(current_node, depth)  # 处理节点

        # 添加子节点到栈
        for child in reversed(current_node.children):
            stack.append((child, depth + 1, path + [current_node]))  # 将当前节点添加到路径列表中

dfs_traversal_simplify2(root_node)

#输出节点内容的函数
def process_node(node, depth):
    print(
        f"Depth: {depth}, Type: {node.type},Id:{node.id}, Value:{node.value},Source: {node.source}, Operation: {node.operation}")

#打印边
def print_edges_info(node, depth=0):
    # print('  ' * depth + f"Edges from {node.type}:")
    for target, edge in node.edges.items():
        print("from: "+node.type+f" To {target.type} with labels: {edge.labels}")

    # 遍历子节点并打印边
    for child in node.children:
        print_edges_info(child, depth + 1)

#处理Module节点
def process_module_subtree(module_node, depth):
    process_node(module_node, depth)
    subtree_info={}
    subtree_info['body']=[]
    for child in module_node.children:
        add_edge(child, module_node, labels=['body'])
        subtree_info['body'].append(child)
    return subtree_info

#先尝试修改处理While循环的代码
def process_while_subtree(while_node, depth):
    # process_node(while_node, depth)
    try:
        CodeContext = while_node.codecontext
        # print(CodeContext)
    except:
        return 'Null Value Error'
    tree_parse = ast.dump(ast.parse(CodeContext))
    #解析while循环的条件
    test_attr_pattern = r'test=(\w+)\('
    match = re.search(test_attr_pattern, tree_parse)
    try:
        test_node_type = match.group(1)
    except:
        print("No Test Find")
    subtree_info = {}
    subtree_info['body']=[]

    found_test = False
    for child in while_node.children:
        if re.match(r'^' + test_node_type + r'\d*$', child.type) and not found_test:
            add_edge(child, while_node, labels=['test'])
            subtree_info['test'] = child
            found_test = True
        else:
            add_edge(child, while_node, labels=['body'])
            subtree_info['body'].append(child)
    print_edges_info(while_node, depth)
    return subtree_info

# 处理特定For类型的子树
def process_for_subtree(for_node, depth):
    process_node(for_node, depth)
    try:
        CodeContext = for_node.codecontext
        # print(CodeContext)
    except:
        return 'Null Value Error'
    tree_parse = ast.dump(ast.parse(CodeContext))
    print(tree_parse)
    #提取target和iter信息
    target_attr_pattern = r'target=(\w+)\('
    iter_attr_pattern = r'iter=(\w+)\('
    match1 = re.search(target_attr_pattern, tree_parse)
    match2 = re.search(iter_attr_pattern, tree_parse)
    try:
        target_node_type = match1.group(1)
    except:
        print("No Test Find")
    try:
        iter_node_type = match2.group(1)
    except:
        print("No Test Find")
    # print(target_node_type,iter_node_type)
    #提取target和iter的值，防止两个类型一样导致无法区分
    subtree_info={}
    subtree_info['body']=[]
    subtree_info['target']=[]
    subtree_info['iter']=[]
    if target_node_type == iter_node_type:
        target_id_pattern = fr"target={target_node_type}\(id=\'(\w+)\'"
        iter_id_pattern = fr"iter={iter_node_type}\(id=\'(\w+)\'"
        match3 = re.search(target_id_pattern, tree_parse)
        match4 = re.search(iter_id_pattern, tree_parse)
        try:
            target_node_value = match3.group(1)
        except:
            return "No Test Find"
        try:
            iter_node_value = match4.group(1)
        except:
            return "No Test Find"
        for i in for_node.children:
            if re.match(r'^' + target_node_type + r'\d*$', i.type) and i.value == target_node_value:
                add_edge(i, for_node, labels=['target'])
                subtree_info['target'].append(i)
            elif re.match(r'^' + iter_node_type + r'\d*$', i.type) and i.value == iter_node_value:
                add_edge(i, for_node, labels=['iter'])
                subtree_info['iter'].append(i)
            else:
                add_edge(i, for_node, labels=['body'])
                subtree_info['body'].append(i)
    else:
        for i in for_node.children:
            if re.match(r'^' + target_node_type + r'\d*$', i.type):
                add_edge(i, for_node, labels=['target'])
                subtree_info['target'].append(i)
            elif re.match(r'^' + iter_node_type + r'\d*$', i.type):
                add_edge(i, for_node, labels=['iter'])
                subtree_info['iter'].append(i)
            else:
                add_edge(i, for_node, labels=['body'])
                subtree_info['body'].append(i)
    #处理未找到的特殊情况
    if subtree_info['target'] == []:
        subtree_info['target'] = [for_node.children[-2]]
    if subtree_info['iter'] == []:
        subtree_info['iter'] = [for_node.children[-1]]
    print_edges_info(for_node, depth)
    return subtree_info

# 处理特定If类型的子树
def process_if_subtree(if_node, depth):
    # process_node(if_node, depth)
    try:
        CodeContext = if_node.codecontext
        # print(CodeContext)
    except:
        print("None CodeContext")
    tree_parse = ast.dump(ast.parse(CodeContext))
    pos1=tree_parse.find('If(')
    tree_parse = tree_parse[pos1:]
    # print(tree_parse)
    test_attr_pattern = r'test=(\w+)\('
    match = re.search(test_attr_pattern, tree_parse)
    try:
        test_node_type = match.group(1)
    except:
        print("No Test Find")
    # print("test_node_type: ",test_node_type)
    subtree_info={}
    subtree_info['body']=[]
    subtree_info['test']=[]
    found_test = False
    for i in if_node.children:
        if re.match(r'^' + test_node_type + r'\d*$', i.type) and not found_test:
            add_edge(i, if_node, labels=['test'])
            subtree_info['test']=i
            found_test = True
        else:
            add_edge(i, if_node, labels=['body'])
            subtree_info['body'].append(i)
    #仍没有找到将第一棵子树设为test
    if subtree_info['test'] == []:
        subtree_info['test'] = if_node.children[0]
        add_edge(subtree_info['test'], if_node, labels=['test'])
    print_edges_info(if_node, depth)
    return subtree_info

# 处理特定Assign
def process_assign_subtree(assign_node, depth):
    # process_node(assign_node,depth)
    try:
        CodeContext = assign_node.codecontext
        # print(CodeContext)
    except:
        print("None CodeContext")
        return 0
    tree_parse = ast.dump(ast.parse(CodeContext))
    subtree_info = {}
    subtree_info['target'] = []
    subtree_info['value'] = []
    found_target = False
    # 寻找Assign的位置
    pos1 = tree_parse.find('Assign(')
    # 寻找targets的位置
    pos2 = tree_parse.find('targets=[', pos1)
    pos3 = tree_parse.find('(', pos2)
    targets_node_type = tree_parse[pos2 + len('targets=['):pos3].strip()
    for i in assign_node.children:
        if re.match(r'^' + targets_node_type + r'\d*$', i.type) and not found_target:
            add_edge(i, assign_node, labels=['target'])
            subtree_info['target'].append(i)
            found_target = True
        else:
            add_edge(i, assign_node, labels=['value'])
            subtree_info['value'].append(i)
    print_edges_info(assign_node, depth)
    return subtree_info

# 处理特定FunctionDef
def process_functiondef_subtree(functiondef_node, depth):
    # process_node(functiondef_node,depth)
    try:
        CodeContext = functiondef_node.codecontext
        # print(CodeContext)
    except:
        print("None CodeContext")
        return 0
    tree_parse = ast.dump(ast.parse(CodeContext))
    # print(tree_parse)
    name_attr_pattern = r"name=\'(.*?)\'"
    args_attr_pattern = r'args=(\w+)\('
    match1 = re.search(name_attr_pattern, tree_parse)
    match2 = re.search(args_attr_pattern, tree_parse)
    try:
        name_node_type = match1.group(1)
    except:
        return "No Target Find"
    try:
        args_node_type = match2.group(1)
    except:
        args_node_type="arguments"
    # print(name_node_type, args_node_type)
    functiondef_node.info['name']=name_node_type
    subtree_info={}
    subtree_info['name']=name_node_type
    subtree_info['args']=[]
    subtree_info['return']=[]
    subtree_info['body']=[]
    for i in functiondef_node.children:
        if re.match(r'^' + args_node_type + r'\d*$', i.type):
            add_edge(i, functiondef_node, labels=['args'])
            subtree_info['args'].append(i)
        elif i.type=='Return':
            add_edge(i, functiondef_node, labels=['return'])
            subtree_info['return'].append(i)
            subtree_info['body'].append(i)
        else:
            add_edge(i, functiondef_node, labels=['body'])
            subtree_info['body'].append(i)
    print_edges_info(functiondef_node, depth)
    return subtree_info

# 处理Expr类型的节点
def process_expr_subtree(expr_node, depth):
    # process_node(expr_node,depth)
    try:
        CodeContext = expr_node.codecontext
        # print(CodeContext)
    except:
        print("None CodeContext")
        return 0
    tree_parse = ast.dump(ast.parse(CodeContext))
    # print(tree_parse)
    value_attr_pattern = r'value=(\w+)\('
    match1 = re.search(value_attr_pattern, tree_parse)
    try:
        value_node_type = match1.group(1)
    except:
        print("No Target Find")
    # print(value_node_type)
    subtree_info={}
    subtree_info['value']=[]
    for i in expr_node.children:
        if re.match(r'^' + value_node_type + r'\d*$', i.type):
            add_edge(i, expr_node, labels=['value'])
            subtree_info['value'].append(i)
    print_edges_info(expr_node, depth)
    return subtree_info

# 处理AugAssign类型
def process_augassign_subtree(augassign_node, depth):
    print('AugAssign')
    # process_node(augassign_node,depth)
    try:
        CodeContext = augassign_node.codecontext
        # print(CodeContext)
    except:
        print("None CodeContext")
        return 0
    tree_parse = ast.dump(ast.parse(CodeContext))
    # print(tree_parse)
    inpu_str = tree_parse
    pos1 = inpu_str.find('AugAssign(')
    pos2 = inpu_str.find('target=', pos1)  # 先找target
    pos3 = inpu_str.find('(', pos2)
    target_ = inpu_str[pos2 + len("target="):pos3]
    pos4 = inpu_str.find('op=', pos1)  # 再找op
    pos5 = inpu_str.find('(', pos4)
    op_ = inpu_str[pos4 + len("op="):pos5]
    pos6 = inpu_str.find('value=', pos4)  # 最后找value
    pos7 = inpu_str.find('(', pos6)
    value_ = inpu_str[pos6 + len("value="):pos7]
    print(target_, op_, value_)
    traget_node_type = target_
    value_node_type = value_
    op_node_type = op_
    print(traget_node_type,value_node_type,op_node_type)
    subtree_info={}
    subtree_info['target']=[]
    subtree_info['value']=[]
    subtree_info['op']=[]
    found_target = False
    found_value = False
    found_op = False

    for i in augassign_node.children:
        print(i.type)
        if traget_node_type and not found_target and re.match(r'^' + traget_node_type + r'\d*$', i.type):
            add_edge(i, augassign_node, labels=['target'])
            subtree_info['target'].append(i)
            found_target = True
        elif value_node_type and not found_value and re.match(r'^' + value_node_type + r'\d*$', i.type):
            add_edge(i, augassign_node, labels=['value'])
            subtree_info['value'].append(i)
            found_value = True
        elif op_node_type and not found_op and re.match(r'^' + op_node_type + r'\d*$', i.type):
            add_edge(i, augassign_node, labels=['op'])
            subtree_info['op'].append(i)
            found_op = True

        if found_target and found_value and found_op:
            break  # 一旦所有需要的节点都被找到，就跳出循环
    print_edges_info(augassign_node, depth)
    return subtree_info

# 处理特定Return类型
def process_return_subtree(return_node, depth):
    if not any('return' in edge.labels for edge in return_node.edges.values()):
        for node in reversed(return_node.path):
            if node.type == 'FunctionDef':
                add_edge(return_node, node, labels=['return'])
                break
    # process_node(return_node,depth)
    else:
        for i in return_node.path:
            print(i.type)
    try:
        CodeContext = return_node.codecontext
        # print(CodeContext)
    except:
        print("None CodeContext")
        return 0
    tree_parse = ast.dump(ast.parse(CodeContext))
    value_attr_pattern = r'value=(\w+)\('
    match1=re.search(value_attr_pattern, tree_parse)
    value_node_type=match1.group(1) if match1 else None
    found_value=False
    subtree_info={}
    subtree_info['value']=[]
    for i in return_node.children:
        if value_node_type and not found_value and re.match(r'^' + value_node_type + r'\d*$', i.type):
            add_edge(i, return_node, labels=['value'])
            subtree_info['value'].append(i)
        if found_value:
            break
    print_edges_info(return_node, depth)
    return subtree_info

# 处理Global节点
def process_global_subtree(global_node,depth):
    # process_node(global_node,depth)
    try:
        CodeContext = global_node.codecontext
        # print(CodeContext)
    except:
        print("None CodeContext")
        return 0
    tree_parse = ast.dump(ast.parse(CodeContext))
    # 正则表达式匹配
    input_str = tree_parse
    pos1 = input_str.find('Global(')
    pos2 = input_str.find('names=[', pos1)
    pos3 = input_str.find(']', pos2)
    content_between = input_str[pos2 + len('names=['):pos3].strip()
    variable_names = [name.strip().strip("' ") for name in content_between.split(',')]
    global_node.info['variable_names']=variable_names
    subtree_info={}
    subtree_info['variable_names']=variable_names
    print_edges_info(global_node, depth)
    return subtree_info

# 处理Call节点
def process_call_subtree(call_node, depth):
   # process_node(call_node,depth)
    try:
        CodeContext = call_node.codecontext
        # print(CodeContext)
    except:
        print("None CodeContext")
        return 0
    tree_parse = ast.dump(ast.parse(CodeContext))
    # print(tree_parse)
    # 提取func信息
    func_attr_pattern = r'func=(\w+)\('
    match1 = re.search(func_attr_pattern, tree_parse)
    func_node_type = match1.group(1) if match1 else None
    #提取func的id信息
    func_id_pattern = fr"func={func_node_type}\(id=\'(\w+)\'"
    match2 = re.search(func_id_pattern, tree_parse)
    func_id = match2.group(1) if match2 else None
    print("funcid: ",func_id)
    subtree_info={}
    subtree_info['func']=[]
    subtree_info['args']=[]
    for i in call_node.children:
        if func_node_type and re.match(r'^' + func_node_type + r'\d*$', i.type) and func_id==i.value:
            add_edge(i, call_node, labels=['func'])
            subtree_info['func'].append(i)
        else:
            add_edge(i, call_node, labels=['args'])
            subtree_info['args'].append(i)
    print_edges_info(call_node, depth)
    return subtree_info

# 处理ClassDef节点
def process_calssdef_subtree(classdef_node,depth):
    # process_node(classdef_node,depth)
    try:
        CodeContext = classdef_node.codecontext
        # print(CodeContext)
    except:
        print("None CodeContext")
        return 0
    tree_parse = ast.dump(ast.parse(CodeContext))
    # print(tree_parse)
    name_attr_pattern = r"name=\'(.*?)\'"
    match1 = re.search(name_attr_pattern, tree_parse)
    try:
        name_node_type = match1.group(1)
    except:
        name_node_type="no match"
    classdef_node.info['name']=name_node_type
    subtree_info={}
    subtree_info['name']=name_node_type
    subtree_info['args']=[]
    subtree_info['keywords']=[]
    subtree_info['body']=[]
    for i in classdef_node.children:
        if i.type=='Name':
            add_edge(i, classdef_node, labels=['args'])
            subtree_info['args'].append(i)
        elif i.type=='keywords':
            add_edge(i, classdef_node, labels=['keywords'])
            subtree_info['keywords'].append(i)
        else:
            add_edge(i, classdef_node, labels=['body'])
            subtree_info['body'].append(i)
    print_edges_info(classdef_node, depth)
    return subtree_info

#处理Modification边
def process_modification_edge(modification_node, depth=0):
    lineNumber = modification_node.lineNumber  # 获取修改节点的行号
    block_node = modification_node.path[-2]  # 获取修改节点所属的父块节点
    stack = [block_node]  # 初始化栈，将父块节点加入栈中

    while stack:  # 深度优先搜索
        node = stack.pop()  # 弹出栈顶节点

        # 如果当前节点的行号与修改节点的行号相同，并且节点类型在语句列表中
        if node.lineNumber == lineNumber and node.type in statement_list:
            add_edge(modification_node, node, labels=['Modification'])  # 添加依赖边
            return  # 结束函数

        # 将当前节点的所有子节点按逆序加入栈中
        for i in list(reversed(node.children)):
            stack.append(i)

#创建一个字典来对应节点类型和对应的处理函数
handlers = {
    r'While\d*$': process_while_subtree,
    r'For\d*$': process_for_subtree,
    r'If\d*$': process_if_subtree,
    r'Assign\d*$': process_assign_subtree,
    r'FunctionDef\d*$': process_functiondef_subtree,
    r'Expr\d*$': process_expr_subtree,
    r'AugAssign\d*$': process_augassign_subtree,
    r'Return\d*$': process_return_subtree,
    r'Global\d*$': process_global_subtree,
    r'Call\d*$': process_call_subtree,
    r'ClassDef\d*$': process_calssdef_subtree,
    r'Module\d*$': process_module_subtree,
}

#遍历DAST划分子树
def dfs_traversal_type(node, depth=1):
    path = []  # 创建一个列表来存储从根节点到当前节点的路径
    stack = [(node, depth, path.copy())]  # 添加路径作为第三个元素
    block_count = 1  # 初始化块计数器

    while stack:
        current_node, current_depth, current_path = stack.pop()
        #取出节点类型后的数字
        clean_type = re.sub(r'\d+$', '', current_node.type)
        current_node.type= clean_type
        # 更新路径
        current_path.append(current_node)
        process_node(current_node, current_depth)
        # 根据节点类型调用处理函数
        for pattern, handler in handlers.items():
            if re.match(pattern, current_node.type):
                # process_node(current_node, current_depth)
                subtree_info=handler(current_node, depth)
                 # 为当前节点创建一个字典
                node_info = {
                    'block_node_id': current_node.id,  # 添加节点的 ID
                    'block_type': current_node.type,
                    'depth': current_depth,
                    'data': current_node,
                    'path': current_path.copy(),
                    'subtree_info':subtree_info
                }
                current_node.block_info= node_info

                break
        for child in reversed(current_node.children):
            new_path = current_path.copy()  # 创建一个新的路径列表副本
            stack.append((child, current_depth + 1, new_path))  # 将新的路径副本与子节点一起压入栈中
    return node
def build_modifiction_edges(root_node):
    stack=[root_node]
    #先增加单行修改的边
    while stack:
        current_node=stack.pop()
        if current_node.operation=='modifiction':
            process_modification_edge(current_node)
            for child in reversed(current_node.children):
                if child.type in statement_list or child.type in block_list:
                    stack.append(child)
        else:
            for child in reversed(current_node.children):
                stack.append(child)
    #再增加多行修改的边
    delete_lines=[]
    for i in pdl:
        if i['action']=='delete' and i['startPosition']==i['endPosition']:
            line_count=i['behaviorResult'].count('\n')+1
            start_line = int(i['startPosition'].split(',')[0])
            delete_line = [start_line + l for l in range(line_count)]
            delete_lines.append(delete_line)
    for lines in delete_lines:
        print(lines)
        stack2=[root_node]
        delete_node=[]
        modifiction_node=[]
        while stack2:
            current_node = stack2.pop()
            if int(current_node.lineNumber) in lines and current_node.operation=='addition' and len(delete_node)<len(lines):
                delete_node.append(current_node)
                print("delete_node:")
                utils.process_node2(current_node)
            elif int(current_node.lineNumber) in lines and current_node.operation=='modifiction':
                modifiction_node.append(current_node)
            if current_node.type in block_list:
                for child in reversed(current_node.children):
                    stack2.append(child)
        if len(modifiction_node)==1 :#如果只有一个modifiction_node,则将modifiction_node的边全部指向delete_node
            for d_node in delete_node:
                add_edge(modifiction_node[0], d_node,'Modification')
        else:#否则全部加到第一个节点上，然后将剩余节点的Modi边删除
            for d_node in delete_node:
                add_edge(modifiction_node[0], d_node,'Modification')
            for m_node in modifiction_node[1:]:
                for target,edge in m_node.edges.items():
                    if edge.labels[0]=='Modification':
                        d_target=target
                try:
                    m_node.edges.pop(d_target)
                except:
                    pass



    return root_node

root_node=dfs_traversal_type(root_node)
root_node=build_modifiction_edges(root_node)
pass


