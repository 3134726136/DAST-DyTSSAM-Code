from codefinal2.MyDASTTest import BuildBlockTreeTest, LineParseSubTreeTest
import copy


def addSubTree(newBaseTree, subTree, blockBelong):
    index = blockBelong.split('/')
    deepCount = len(index)
    i = 0
    treeList = [newBaseTree]
    while i < deepCount:
        for treeCombineListType in treeList:
            if not isinstance(treeCombineListType, list):
                if treeCombineListType.nodes.type == index[i]:
                # if index[i].startswith(treeCombineListType.nodes.type):
                    treeList = treeCombineListType.childrenBlock
                    i = i + 1
                    break
            else:
                for treeBlock in treeCombineListType:
                    if treeBlock.nodes.type == index[i]:
                    # if index[i].startswith(treeBlock.nodes.type):
                        treeList = treeBlock.childrenBlock
                        i = i + 1
                        break
                # break
    if i == 1:
        tree = treeCombineListType
    else:
        tree = treeBlock
    tree.childrenBlock.append(subTree)
    subTree[0].operation = 'addition'
    return newBaseTree


def modifySubTree(newBaseTree, subTree, blockBelong):
    index = blockBelong.split('/')
    deepCount = len(index)
    i = 0
    treeList = [newBaseTree]
    while i < deepCount:
        found = False
        for treeCombineListType in treeList:
            if not isinstance(treeCombineListType, list):
                if treeCombineListType.nodes.type == index[i]:
                    treeList = treeCombineListType.childrenBlock
                    i = i + 1
                    break
            else:
                for treeBlock in treeCombineListType:
                    if treeBlock.nodes.type == index[i]:
                        treeList1 = treeList
                        treeList = treeBlock.childrenBlock
                        i = i + 1
                        found = True
                        continue
            if found:
                break

    if i == 1:
        tree = treeCombineListType
    else:
        tree = treeBlock
    loopFlag = False
    for childTreeBlockList in tree.childrenBlock:
        for childTreeBlock in childTreeBlockList:
            if childTreeBlock.lineNumber == subTree[0].lineNumber:
                childTreeBlockList.append(subTree[0])
                subTree[0].operation = 'modification'
                loopFlag = True
                break
        if loopFlag:
            break
    return newBaseTree


def newSubTreeBlock(newBaseTree, subTree, operation, blockBelong):
    if operation == 'addition':
        newTree = addSubTree(newBaseTree, subTree, blockBelong)
    if operation == 'modification':
        newTree = modifySubTree(newBaseTree, subTree, blockBelong)
    return newTree


baseTree = BuildBlockTreeTest.baseTree
lineSubTrees = LineParseSubTreeTest.subTrees  # 下面的子树
baseTreeRectify = copy.deepcopy(baseTree)  # 基准树
count = 0
for lineTree, operation, blockBelong in lineSubTrees:
    newTree = newSubTreeBlock(baseTreeRectify, lineTree, operation, blockBelong)
    baseTreeRectify = newTree
    print(count)
    count += 1

forestTree = newTree
print(forestTree)
print(1)