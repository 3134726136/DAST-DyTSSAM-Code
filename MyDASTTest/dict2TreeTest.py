from copy import copy
import pickle
from codefinal2.MyDASTTest.setup_trees_Test import samples

class Node(object):
    def __init__(self, type, Name, NumValue,  StrValue,CodeContext):
        self.type = type
        self.Name = Name
        self.NumValue = NumValue
        self.StrValue = StrValue
        self.CodeContext = CodeContext
        self.codeSource = ''
        self.time = []
        self.ChildrenList = []
        self.parent=[]
        self.make=[]
        self.children=[]

class dictBulidTree(object):
    def __init__(self, TreeDict):
        self.root = Node(TreeDict['tree']['Type'], TreeDict['tree']['Name'], TreeDict['tree']['NumValue'],TreeDict['tree']['StrValue'], TreeDict['codeContext'])
        self.root.time.append(TreeDict['time'])
        AstOriginal = TreeDict['tree']
        self.time = TreeDict['time']
        self.lineNumber = TreeDict['lineNumber']
        self.codeSource = TreeDict['codeSource']
        NodeCurrent = self.root
        ChildListCurrent = AstOriginal['Children']
        print("root: ",self.root," time: ",self.time," lineNumber: ",self.lineNumber," codeSource: ",self.codeSource)
        print("NodeCurrnet: ",NodeCurrent," ChildListCurrent: ",ChildListCurrent)
        self.RecursiveBuildTree(NodeCurrent, ChildListCurrent, self.time,TreeDict['codeContext'])

    def RecursiveBuildTree(self,NodeCurrent, ChildListCurrent, time,codeContext):
        if NodeCurrent == None:
            print("hi")
        else:
            NodeChildren = []
            ChildListNext = {}  # 用于存储dict中的children
            # 存储在 dict中的 children
            while ChildListCurrent:
                ChildCurrent = ChildListCurrent.pop(0)
                node1 = Node(ChildCurrent['Type'], ChildCurrent['Name'], ChildCurrent['NumValue'],ChildCurrent['StrValue'],codeContext)
                node1.time.append(time)
                # print("node1.type: ",node1.type)
                ChildListNext[str(node1)] = ChildCurrent['Children']
                NodeChildren.append(node1)
            while NodeChildren:
                node = NodeChildren.pop(0)
                NodeCurrent.ChildrenList.append(node)
                # print("ChildListNext: ",ChildListNext[str(node)])
                self.RecursiveBuildTree(node,ChildListNext[str(node)],time,codeContext)

DataSource = samples
# 用于判断当前第一个不是 -1
for i in DataSource:
    if i['tree'] != '-1':
        item = i
        break

# print(item['tree']['Children'])
Trees = []
# item = DataSource[0]
# print("item: ",item)
# print(item['codeLineContext'])
Tree = dictBulidTree(item)
print(Tree.root)
Trees.append(Tree)
pass