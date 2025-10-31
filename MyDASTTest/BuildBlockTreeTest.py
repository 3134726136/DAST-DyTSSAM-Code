import pickle
import copy
from codefinal2.MyDASTTest  import dict2TreeTest


class Node(object):
    def __init__(self, type, Name, NumValue, StrValue):
        # 值，维度
        self.type = type
        self.Name = Name
        self.NumValue = NumValue
        self.StrValue = StrValue
        self.codeSource = ''
        self.time = []
        self.ChildrenList = []
        self.parent=[]
        self.make=[]
        self.signal=0
        self.children=[]

class treeBlock(object):
    def __init__(self, Nodes, lineNumber, time, codeSource):
        self.nodes = Nodes
        self.lineNumber = lineNumber
        self.codeSource = codeSource
        self.time = time
        # self.operation = None
        self.childrenBlock = []
        self.parent = []
        self.make=[]
        self.signal=0
        self.children=[]

BlockName = ["Module", "Assign", "FunctionDef", "For", "Call", "If", "Expr", "ClassDef", "BoolOp", "While", 'Import',
             'Return', 'AugAssign', 'Delete','Break','Continue','Try','Global']

def recur(currentNodeObject, lineNumber, time, codeSource):
    currentNodeObjectChildrenList = currentNodeObject.ChildrenList
    if any(currentNodeObject.type.startswith(k) for k in BlockName):
        nodeObjectTypeNotInBlockName = []
        nodeObjectTypeInBlockName = []
        inDict = {}
        notInDict = {}
        for item in currentNodeObjectChildrenList:
            # any(currentNodeObject.type.startswith(k) for k in BlockName):
            # if item.type in BlockName:
            if any(item.type.startswith(k) for k in BlockName):
                nodeObjectTypeInBlockName.append(item)
                inDict[str(item)] = item
            else:
                nodeObjectTypeNotInBlockName.append(item)
                notInDict[str(item)] = item
        if nodeObjectTypeInBlockName:
            for itemInBlockName in nodeObjectTypeInBlockName:
                currentNodeObject.ChildrenList.remove(inDict[str(itemInBlockName)])
            currentBlock = treeBlock(currentNodeObject, lineNumber, time, codeSource)
        else:
            # currentBlock.operation = 'remove'
            treeBlock1 = treeBlock(currentNodeObject, lineNumber, time, codeSource)
            treeBlock1.operation = 'addition'
            # return treeBlock(currentNodeObject, lineNumber, time, codeSource)
            return treeBlock1

        while nodeObjectTypeInBlockName:
            currentNodeObjectChild = nodeObjectTypeInBlockName.pop(0)
            currentBlock.childrenBlock.append([recur(currentNodeObjectChild, lineNumber, time, codeSource)])
        currentBlock.operation = 'addition'
        return currentBlock


def buildFirstTreeblock(treeOri):
    lineNumber = treeOri.lineNumber
    time = treeOri.time
    codeSource = treeOri.codeSource
    rootNodeObject = treeOri.root
    blockTree = recur(rootNodeObject, lineNumber, time, codeSource)
    return blockTree


treeOri = dict2TreeTest.Trees[0]
baseTree = buildFirstTreeblock(treeOri)
print("basetree: ",baseTree.childrenBlock[0][0].nodes)
pass