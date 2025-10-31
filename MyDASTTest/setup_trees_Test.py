import ast
import pickle
import sys
from codefinal2.MyDASTTest.analyseTest import resultList

def _id(node):
    if type(node).__name__ == 'arg':
        return node.arg
    if type(node).__name__ == 'Div':
        return '/'
    if type(node).__name__ == 'Sub':
        return '-'
    if type(node).__name__ == 'Mult':
        return '*'
    if type(node).__name__ == 'Add':
        return '+'
    if type(node).__name__ == 'Attribute':
        return node.attr
    if type(node).__name__ == 'Global':
        name=node.names[0]
        return name
    try:
        return node.id
    except:
        return ''


def _node_name(node):
    if type(node).__name__ == 'arg':
        return node.arg
    if type(node).__name__ == 'Add':
        return '+'
    if type(node).__name__ == 'Div':
        return '/'
    if type(node).__name__ == 'Sub':
        return '-'
    if type(node).__name__ == 'Mult':
        return '*'
    if type(node).__name__ == 'Global':
        name=node.names[0]
        return name
    try:
        return node.name
    except:
        return ''


all_block_names = []
BlockName = ["FunctionDef", "For", "If", "ClassDef", "While"]
#找出控制节点
def _type(node):
    # if any(type(node).__name__.startswith(k) for k in BlockName):
    global all_block_names
    index = 1
    temp_type_name = []
    type_name = type(node).__name__
    result = type_name
    temp_type_name.append(result)
    if type_name in BlockName and type_name != "Module":
        while result in all_block_names:
            result = "%s%d" % (type_name, index)
            temp_type_name.append(result)
            # print("result: ",result)
            index += 1
        all_block_names.append(temp_type_name[-1])
        return temp_type_name[-1]
    else:
        # all_block_names.append(result)
        return result

def NodeValueNum(node):
    try:
        return node.__dict__['n']
    except:
        return ''


def NodeValueStr(node):
    try:
        return node.__dict__['s']
    except:
        return ''

class allnames(ast.NodeVisitor):
    def visit_Module(self, node):
        self.names = set()
        self.generic_visit(node)
        # print(sorted(self.names))
        return sorted(self.names)

    def visit_Name(self, node):
        self.names.add(node.id)

def parse(resultList):
    # """Parse trees with the given arguments."""
    # # 设置递归循环限制
    sys.setrecursionlimit(1000000)
    data_source = resultList
    samples = []
    for i, item in enumerate(data_source):
        # print("count:", i)
        root = item['tree']
        # print("item: ",item,"root: ",root)
        if root == str(-1):
            samples.append(item)
            continue
        else:
            codeContext = item['metadata']['record'][0]['codeContext']
            # print("codeContext: ",codeContext)
            time = item['metadata']['record'][0]['time']
            codeLineContext = item['metadata']['record'][0]['codeLineContext']
            try:operation = item['metadata']['record'][0]['operation']
            except:operation='delete'
            # print("operation: ",operation)
            lineNumber = item['metadata']['record'][0]['lineNumber']
            codeLineBelongBlock = item['metadata']['record'][0]['codeLineBelongBlock']
            codeSource = item['metadata']['record'][0]['codeSource']
            # print("codeSource: ",codeSource)
            sample = _traverse_tree(root)
            # sample = None
            datum = {'tree': sample,
                     'time': time,
                     'codeContext': codeContext,
                     'codeLineContext': codeLineContext,
                     'operation': operation,
                     'lineNumber': lineNumber,
                     'codeLineBelongBlock': codeLineBelongBlock,
                     'codeSource': codeSource}
            samples.append(datum)
    return samples

#遍历子树与其中的节点信息
def _traverse_tree(root):
    num_nodes = 1
    queue = [root]
    root_json = {
        "Type": _type(root),
        "Name": _id(root) + _node_name(root),
        "NumValue": NodeValueNum(root),
        "StrValue": NodeValueStr(root),
        "Children": [],

    }
    # print("root_json: ",root_json)
    queue_json = [root_json]
    i = 0
    while queue:
        current_node = queue.pop(0)
        num_nodes += 1
        current_node_json = queue_json.pop(0)
        children = list(ast.iter_child_nodes(current_node))
        queue.extend(children)
        for child in children:
            if _id(child)!='' and _node_name(child)!='':
                child_json = {
                    "Type": _type(child),
                    "Name": _id(child),
                    "NumValue": NodeValueNum(child),
                    "StrValue": NodeValueStr(child),
                    "Children": [],
                }
            elif _node_name(child)==None:
                child_json = {
                    "Type": _type(child),
                    "Name": '',
                    "NumValue": NodeValueNum(child),
                    "StrValue": NodeValueStr(child),
                    "Children": [],
                }
            else:
                child_json = {
                    "Type": _type(child),
                    "Name": _id(child)+_node_name(child),
                    "NumValue": NodeValueNum(child),
                    "StrValue": NodeValueStr(child),
                    "Children": [],
                }
            current_node_json['Children'].append(child_json)
            # 将 child_json 添加入 queue_json
            queue_json.append(child_json)
    return root_json


samples=parse(resultList)
for i in samples:
    if len(i)==8:
        print(i['codeSource'])
    else:
        print(i['metadata']['record'][0]['codeSource'])
pass