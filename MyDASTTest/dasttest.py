from codefinal2.MyDASTTest.VisitTreeaddTest import DAST_TREES
from graphviz import Digraph

# 创建一个Digraph对象
dot = Digraph(comment='N-ary Tree')
number=0
nodeall=[]
exit=[]
m1=[]
def create_tree_visualization(node,set):
    for child in node.children:
        m=str(child.value)
        exit1 = [str(node.value), m]
        if m!=str(m1) and exit1 not in exit:
            dot.edge( str(node.value),m) # 创建边
            create_tree_visualization(child,m)  # 递归创建子树
            exit.append(exit1)
class TreeNode:
    def __init__(self, value):
        self.value = value
        self.children = []  # 四叉树，每个节点有四个子节点

# 创建一个简单的多层四叉树

for i in DAST_TREES['baseTrees_data']:
    tree1=i

def printTT(tree):
    global number
    number=number+1
    values = list(tree.values())
    string=str(values[1])
    values[1]=string.replace(":","-")
    if values[6]!=[] and values[5]!=[]:
        root=TreeNode(str(values[0])+'\n'+str(values[1])+'\n'+str(values[4])+'\n'+str(values[3]))
    else:root=TreeNode(str(values[0])+'\n'+str(values[1])+'\n'+str(values[4])+'\n'+str(values[3]))
    return root
root=printTT(tree1)
tree2=tree1["children"]


def printT2(tree,data):
    global number1
    global number
    number=number+1
    values = list(tree.values())
    string=str(values[1])
    values[1]=string.replace(":","-")
    values[1] = values[1]
    print(values[5])
    if not isinstance(values[5],list):
        data.children.append(TreeNode(str(values[0])+'\n'+str(values[1])+'\n'+str(values[4])+'\n'+str(values[5])))
    else:
        data.children.append(TreeNode(str(values[0]) + '\n' + str(values[1]) + '\n' + str(values[4]) + '\n' + str(values[3])))


    try:
        if tree['children'] != []:
            k = 0
            j = number1
            for item5 in tree['children']:
                if item5 != []:
                    j = len(data.children)
                    printT2(item5, data.children[j - 1])
                    k = k + 1
    except:
        pass

j=0
number1=0
for item in tree2:
    number1=number1+1
    printT2(item,root)
    j=j+1

# 创建可视化表示
m=''
create_tree_visualization(root,m)

dot.render('原图',format='jpg', view=True)