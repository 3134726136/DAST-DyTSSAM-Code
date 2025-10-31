from codefinal2.MyDASTTest import BuildBlockTreeTest, LineParseSubTree6,setup_trees_Test
from TraverseTree import build_block_tree
import copy

m=[]
n=[]
def addSubTree(newBaseTree, subTree, blockBelong,operation):
    index = blockBelong.split('/')
    deepCount = len(index)
    i = 0
    treeList = [newBaseTree]
    print('deepCount:',deepCount)
    print(index)
    while i < deepCount:
        for treeCombineListType in treeList:
            if not isinstance(treeCombineListType, list):
                print('------------1------------')
                print(treeCombineListType.nodes.type)
                print(index[i])
                if treeCombineListType.nodes.type == index[i]:
                # if index[i].startswith(treeCombineListType.nodes.type):
                    treeList = treeCombineListType.childrenBlock
                    i = i + 1
                    break
            else:
                ###############################黄培凤修改，跳出两个循环#################################
                found=0
                ###############################黄培凤修改，跳出两个循环#################################
                for treeBlock in treeCombineListType:
                    print('--------------2------------')
                    print(treeBlock.nodes.type)
                    print(index[i])
                    if treeBlock.nodes.type == index[i] and i<deepCount:
                        # if index[i].startswith(treeBlock.nodes.type):
                        treeList = treeBlock.childrenBlock
                        i = i + 1
                        found=1
                        break
                if found:
                    break

    if i == 1:
        tree = treeCombineListType
    else:
        tree = treeBlock
    tree.childrenBlock.append(subTree)
    '''
    tree.childrenBlock.append(subTree)
    subTree[0].operation = 'addition'
    '''
    #将以上代码修改为以下代码，因为用链接添加子树的方法进行链接之后，这里需要为子树添加操作，如果是修改的子树，则将operation设置
    # 为modification;如果是添加的子树，就将operation设置为addition#
    if operation=='addition':subTree[0].operation ='addition'
    elif operation=='modification':subTree[0].operation = 'modifiction'
    elif operation=='delete':subTree[0].operation = 'delete'
    return newBaseTree


def newSubTreeBlock(newBaseTree, subTree, operation, blockBelong):
    #将以上代码修改为以下代码，因为原本的链接修改子树并不完善，因此用链接添加子树的方法进行链接#
    if operation == 'addition' or operation == 'modification' or operation == 'delete':
        print(operation)
        newTree = addSubTree(newBaseTree, subTree, blockBelong,operation)
    return newTree


baseTree = BuildBlockTreeTest.baseTree
lineSubTrees = LineParseSubTree6.subTrees  # 下面的子树
baseTreeRectify = copy.deepcopy(baseTree)  # 基准树
count = 0
for lineTree, operation, blockBelong in lineSubTrees:
    newTree = newSubTreeBlock(baseTreeRectify, lineTree, operation, blockBelong)
    baseTreeRectify = newTree
    print(count)
    count += 1

forestTree = newTree
Tree=copy.deepcopy(forestTree)
print(1)

