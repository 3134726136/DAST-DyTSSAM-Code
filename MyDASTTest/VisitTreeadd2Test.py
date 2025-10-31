from codefinal2.MyDASTTest.addsubtree5test import forestTree
import copy
repeat=[]
values=[]
setall=[]
#获取第一棵子树
def search_basetrees(dasttree):
    print(dasttree)
    DAST_TREES={}
    DAST_TREES["basetrees"]=dasttree
    subTrees=[]
    for i in (dasttree.childrenBlock):
        subTree=i
        subTrees.append(subTree)
    DAST_TREES["subTrees"]=subTrees
    print(DAST_TREES)
    return DAST_TREES

def process_node(node, parent_children, codesource):
    """处理单个节点，并递归处理其子节点"""
    nodesdic = {
        "type": node.type,
        "time": node.time if not isinstance(node.time, list) else node.time[0],
        "signal": getattr(node, 'signal', 0),
        "value": node.Name or node.NumValue or node.StrValue or 'NULL',
        "operation": node.operation,
        "codeSource": codesource,
        "CodeContext": getattr(node, 'CodeContext', 'NULL'),
        "lineNumber": node.lineNumber  # 添加 lineNumber
    }

    # 构建子节点字典
    m = copy.deepcopy(nodesdic)
    if nodesdic in setall and nodesdic['value'] not in repeat:
        nodesdic['type'] = str(nodesdic['type']) + str(1)
    setall.append(m)

    # 初始化子节点列表
    nodesdic["children"] = []

    # 递归处理 childrenBlock
    if hasattr(node, 'childrenBlock') and node.childrenBlock:
        for child_block in node.childrenBlock:
            for child in child_block:
                process_node(child.nodes, nodesdic["children"], codesource)

    # 递归处理 ChildrenList
    if hasattr(node, 'ChildrenList') and node.ChildrenList:
        for child in node.ChildrenList:
            process_node(child, nodesdic["children"], codesource)

    # 将当前节点添加到父节点的 children 列表中
    parent_children.append(nodesdic)

def baseTrees(DAST_TREES):
    global values, setall, repeat
    baseTrees = DAST_TREES["basetrees"]
    DAST_TREES["baseTrees_data"] = []

    # 处理根节点
    root_node = baseTrees.nodes
    baseDic = {
        "type": root_node.type,
        "time": baseTrees.time,
        "signal": getattr(root_node, 'signal', 0),
        "source": baseTrees.codeSource,
        "operation": baseTrees.operation,
        "value": root_node.Name or root_node.NumValue or root_node.StrValue or 'NULL',
        "CodeContext": getattr(root_node, 'CodeContext', 'NULL'),
        "lineNumber": baseTrees.lineNumber,  # 添加 lineNumber
        "children": []  # 初始化子节点列表
    }

    # 检查并处理重复节点
    m = copy.deepcopy(baseDic)
    if baseDic in setall and baseDic['value'] not in repeat:
        baseDic['type'] = str(baseDic['type']) + str(1)
    setall.append(m)

    # 递归处理根节点的子节点
    if hasattr(baseTrees, 'childrenBlock') and baseTrees.childrenBlock:
        for child_block in baseTrees.childrenBlock:
            for child in child_block:
                process_node(child.nodes, baseDic["children"], baseTrees.codeSource)

    DAST_TREES["baseTrees_data"].append(baseDic)
    return DAST_TREES

def recchildrenblock(childrenBlock, baseDicch, codesource):
    global values, setall, repeat
    for j in childrenBlock:
        for i in j:
            childNodes = i.nodes
            print(f"Processing node: {childNodes.type}, lineNumber: {i.lineNumber}")  # 调试输出

            nodesdic = {
                "type": childNodes.type,
                "time": i.time if not isinstance(i.time, list) else i.time[0],
                "signal": getattr(childNodes, 'signal', 0),
                "value": childNodes.Name or childNodes.NumValue or childNodes.StrValue or 'NULL',
                "operation": i.operation,
                "codeSource": i.codeSource,
                "CodeContext": getattr(childNodes, 'CodeContext', 'NULL'),
                "lineNumber": i.lineNumber  # 添加 lineNumber
            }

            # 构建子节点字典
            m = copy.deepcopy(nodesdic)
            if nodesdic in setall and nodesdic['value'] not in repeat:
                nodesdic['type'] = str(nodesdic['type']) + str(1)
            setall.append(m)

            # 初始化子节点列表
            nodesdic["children"] = []

            # 检查并递归处理 childrenBlock
            childrenBlock = i.childrenBlock
            if childrenBlock:
                print(f"Found childrenBlock for node: {childNodes.type}, lineNumber: {i.lineNumber}")  # 调试输出
                nodesdic["children"] = recchildrenblock(childrenBlock, nodesdic["children"], codesource)

            # 检查并递归处理 ChildList
            try:
                childList = childNodes.ChildrenList
                if childList:
                    print(f"Found ChildrenList for node: {childNodes.type}, lineNumber: {i.lineNumber}")  # 调试输出
                    nodesdic["children"].extend(recchildList(childList, nodesdic["children"], i.operation, codesource))
            except AttributeError:
                pass

            # 将当前子节点添加到父节点的 children 列表中
            baseDicch.append(nodesdic)

    return baseDicch  # 返回处理后的子节点列表

def recchildList(childList, baseDicchList, op, cs):
    global values, setall, repeat
    for j in childList:
        if j:
            childNodes = j
            print(f"Processing child node: {childNodes.type}, lineNumber: {childNodes.lineNumber}")  # 调试输出

            nodesdic_child = {
                "type": childNodes.type,
                "time": childNodes.time if not isinstance(childNodes.time, list) else childNodes.time[0],
                "signal": getattr(childNodes, 'signal', 0),
                "value": childNodes.Name or childNodes.NumValue or childNodes.StrValue or 'NULL',
                "operation": op,
                "source": cs,
                "CodeContext": getattr(childNodes, 'CodeContext', 'NULL'),
                "lineNumber": childNodes.lineNumber  # 添加 lineNumber
            }

            # 构建子节点字典
            m = copy.deepcopy(nodesdic_child)
            if nodesdic_child in setall and nodesdic_child['value'] not in repeat:
                nodesdic_child['type'] = str(nodesdic_child['type']) + str(1)
            setall.append(m)

            # 初始化子节点列表
            nodesdic_child["children"] = []

            # 检查并递归处理 ChildList
            try:
                cl = childNodes.ChildrenList
                if cl:
                    print(f"Found ChildrenList for child node: {childNodes.type}, lineNumber: {childNodes.lineNumber}")  # 调试输出
                    nodesdic_child["children"].extend(recchildList(cl, nodesdic_child["children"], op, cs))
            except AttributeError:
                pass

            # 将当前子节点添加到父节点的 children 列表中
            baseDicchList.append(nodesdic_child)

    return baseDicchList  # 返回处理后的子节点列表

DAST_TREES=search_basetrees(forestTree)
DAST_TREES=baseTrees(DAST_TREES)
m=DAST_TREES['baseTrees_data']

print(m)