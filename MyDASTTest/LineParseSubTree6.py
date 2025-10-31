import pickle
import ast
import copy
import re
from codefinal2.MyDASTTest import setup_trees_Test as setup_trees
from codefinal2.MyDASTTest import BuildBlockTreeTest
from TraverseTree import build_block_tree
class Node_root(object):
    def __init__(self, type, Name, NumValue, StrValue, codeSource, lineNumber, CodeLineContext, signal):
        self.type = type
        self.Name = Name
        self.NumValue = NumValue
        self.StrValue = StrValue
        self.codeSource = codeSource
        self.lineNumber = lineNumber
        self.CodeContext = CodeLineContext
        self.signal = signal
        self.time = []
        self.ChildrenList = []
        self.parent = []
        self.children = []


class dictBulidTree(object):
    def __init__(self, TreeDict, time, lineNumber, codeSource, CodeLineContext,signal):
        self.root = Node_root(TreeDict['Type'], TreeDict['Name'], TreeDict['NumValue'], TreeDict['StrValue'], codeSource,
                         lineNumber, CodeLineContext,signal)
        self.root.time.append(time)
        AstOriginal = TreeDict
        self.time = time
        self.lineNumber = lineNumber
        self.codeSource = codeSource
        NodeCurrent = self.root
        ChildListCurrent = AstOriginal['Children']
        self.signal = 1
        self.RecursiveBuildTree(NodeCurrent, ChildListCurrent, self.time, codeSource, lineNumber,CodeLineContext, signal)

    def RecursiveBuildTree(self, NodeCurrent, ChildListCurrent, time, codeSource, lineNumber, CodeLineContext,signal):
        if NodeCurrent == None:
            print("hi")
        else:
            NodeChildren = []
            ChildListNext = {}
            while ChildListCurrent:
                ChildCurrent = ChildListCurrent.pop(0)
                node1 = Node_root(ChildCurrent['Type'], ChildCurrent['Name'], ChildCurrent['NumValue'],
                             ChildCurrent['StrValue'], codeSource, lineNumber,CodeLineContext,signal)
                # print('signal:',signal)
                node1.time.append(time)
                ChildListNext[str(node1)] = ChildCurrent['Children']
                NodeChildren.append(node1)
            while NodeChildren:
                node = NodeChildren.pop(0)
                NodeCurrent.ChildrenList.append(node)
                self.RecursiveBuildTree(node, ChildListNext[str(node)], time, codeSource, lineNumber, CodeLineContext,signal)


def parseSubTreeSingleLine(codeLineContext, time, lineNumber, codeSource, index):
    try:
        root = ast.parse(codeLineContext)
    except:
        pass
    node = setup_trees._traverse_tree(root)
    Tree = dictBulidTree(node, time, lineNumber, codeSource,codeLineContext,index)
    TreeOri = Tree
    subTree = BuildBlockTreeTest.buildFirstTreeblock(TreeOri)
    subTreeCutRoot = subTree.childrenBlock[0]
    ##print(subTree.childrenBlock)
    return subTreeCutRoot


a = []
b = []


def parseSubTreeLines(codeLineContext, timeList, lineNumberList, codeSourceList, index):
    try:
        root = ast.parse(codeLineContext)
    except:
        pass
    node = setup_trees._traverse_tree(root)
    Tree = dictBulidTree(node, timeList[1], lineNumberList[1], codeSourceList[0][1],codeLineContext, index)
    TreeOri = Tree

    subTree = BuildBlockTreeTest.buildFirstTreeblock(TreeOri)
    b.append(subTree)
    subTreeCutRoot = subTree.childrenBlock[0]
    a.append(subTreeCutRoot)
    codeSourceList = setCodeSourceList(codeSourceList)
    dictNodeCode = correctSource(codeSourceList)
    timeList = timeList[len(timeList) - 2:]
    lineNumberList = lineNumberList[len(lineNumberList) - 2:]
    subTreeRectify = rectifyTimeLineNumber(subTreeCutRoot, timeList, lineNumberList)  # 绾犳鏃堕棿鏉ユ簮
    new = rectifyCodeSource(subTreeRectify, dictNodeCode)
    return new


def rectifyCodeSource(subTreeRectify, dictNodeCode):
    for treeBlock in subTreeRectify:
        if treeBlock.nodes.type in firstLine:
            treeBlock.codeSource = dictNodeCode[treeBlock.lineNumber]
            childrenBlockList = treeBlock.childrenBlock
            for childrenBlock in childrenBlockList:
                rectifyCodeSource(childrenBlock, dictNodeCode)
        else:
            treeBlock.codeSource = dictNodeCode[treeBlock.lineNumber]
            childrenBlockList = treeBlock.childrenBlock
            if len(childrenBlockList) == 0:
                return
            for childrenBlock in childrenBlockList:
                rectifyCodeSource(childrenBlock, dictNodeCode)
    return subTreeRectify


def setCodeSourceList(codeSourceList):
    length = len(codeSourceList)
    for i in range(0, length - 1):
        for j in range(i + 1, length):
            if codeSourceList[i][0] == codeSourceList[j][0]:
                if codeSourceList[i][1] == "Programer" and codeSourceList[j][1] == "Programer":
                    pass
                elif codeSourceList[i][1] == "Programer" and codeSourceList[j][1] == "IDEA#":
                    codeSourceList[i] = codeSourceList[j]
                elif codeSourceList[i][1] == "Programer" and codeSourceList[j][1] == "CodeGeeX":
                    codeSourceList[i] = codeSourceList[j]
                elif codeSourceList[i][1] == "IDEA#" and codeSourceList[j][1] == "Programer":
                    codeSourceList[j] = codeSourceList[i]
                elif codeSourceList[i][1] == "IDEA#" and codeSourceList[j][1] == "IDEA#":
                    pass
                # elif codeSourceList[i][1] == "IDEA#" and codeSourceList[j][1] == "CodeGeeX":
                #     codeSourceList[i] = codeSourceList[j]
                elif codeSourceList[i][1] == "CodeGeeX" and codeSourceList[j][1] == "Programer":
                    codeSourceList[j] = codeSourceList[i]
                # elif codeSourceList[i][1] == "CodeGeeX" and codeSourceList[j][1] == "IDEA#":
                #     codeSourceList[j] = codeSourceList[i]
                elif codeSourceList[i][1] == "CodeGeeX" and codeSourceList[j][1] == "CodeGeeX":
                    pass
    newCodeSourceList = []
    for item in codeSourceList:
        if item not in newCodeSourceList:
            newCodeSourceList.append(item)
    return newCodeSourceList


def correctSource(codeSourceList):
    dictNoCode = {}
    for item in codeSourceList:
        dictNoCode[item[0]] = item[1]
    return dictNoCode


m = []
firstLine1 = ['Call', 'Expr']
firstLine = ['FunctionDef', 'For', 'If', 'Call', 'Expr', "While", 'While1','For1']
flagLine = 0


def rectifyTimeLineNumber(subTreeCutRoot, timeList, lineNumberList):
    global flagLine
    ##print("lineNumberList:",lineNumberList)
    m.append(subTreeCutRoot)
    ##print("timeList:",timeList)
    for treeBlock in subTreeCutRoot:
        if treeBlock.nodes.type in firstLine:
            if treeBlock.nodes.type in firstLine1:
                if flagLine == 1:
                    treeBlock.time = timeList[0]
                    treeBlock.lineNumber = lineNumberList[0]
                else:
                    treeBlock.time = timeList[1]
                    treeBlock.lineNumber = lineNumberList[1]
            else:
                treeBlock.time = timeList[0]
                treeBlock.lineNumber = lineNumberList[0]
                flagLine = 1
            childrenBlockList = treeBlock.childrenBlock
            for childrenBlock in childrenBlockList:
                rectifyTimeLineNumber(childrenBlock, timeList, lineNumberList)
        else:
            treeBlock.time = timeList[1]
            treeBlock.lineNumber = lineNumberList[1]
            childrenBlockList = treeBlock.childrenBlock
            if len(childrenBlockList) == 0:
                return
            for childrenBlock in childrenBlockList:
                rectifyTimeLineNumber(childrenBlock, timeList, lineNumberList)
    return subTreeCutRoot


def trimSpace(code):
    # return code.lstrip()
    enterCount = code.count('\n')
    if enterCount != 0:
        lines = code.split('\n')
        indent_level = 0
        formatted_code = ''
        for line in lines:
            formatted_line = '    ' * indent_level + line.strip() + '\n'
            formatted_code += formatted_line
            indent_level += 1
        return formatted_code
    else:
        return code.lstrip()


# print('----------------------------------------------------------------------------------------------------------------------------------------------------')
DataSource = setup_trees.samples
subTrees = []
codeLineContextPareseFail = ''
flag = True
flagSingleLine = True
codeSourceList = []
lineNumberList = []
timeParseList = []
codeLineBelongBlockFail = []
setup_trees.all_block_names = []

start_index = 1
for index, value in enumerate(DataSource, start=1):
    if value['tree'] != '-1':
        start_index = index
        break
i = 0

indexSignal = 0

for item in DataSource[0:]:
    ##print(i)
    if len(item) == 8:
        codeLineContext = item['codeLineContext']
        ##print("codeLineContext:", codeLineContext)
        codeLineContext = codeLineContextPareseFail + codeLineContext
        codeLineContext = trimSpace(codeLineContext)
        timeSucceed = item['time']
        operationSucceed = item['operation']
        lineNumberSucceed = item['lineNumber']
        codeSourceSucceed = item['codeSource']
        codeLineBelongBlockSucced = item['codeLineBelongBlock']

        if codeLineContext.startswith('elif'):
            codeLineContext = codeLineContext.replace('elif', 'if')
        ##print("codeLineContext:",codeLineContext)

        try:
            root = ast.parse(codeLineContext)
            ##print(ast.dump(root))

        except SyntaxError:
            codeLineContextPareseFail += copy.copy(codeLineContext)
            ##print("codeLineContextPareseFail:", codeLineContextPareseFail)
            timeFail = item['time']
            operationFail = item['operation']
            lineNumberFail = item['lineNumber']
            codeSourceFail = item['codeSource']
            codeSourceList.append([lineNumberFail, codeSourceFail])
            lineNumberList.append(lineNumberFail)
            timeParseList.append(timeFail)
            flag = False
            codeLineBelongBlockFail.append(item['codeLineBelongBlock'])
            flagSingleLine = False
            continue

        sourceCount = 0
        codeSourceList.append([lineNumberSucceed, codeSourceSucceed])
        lineNumberList.append(lineNumberSucceed)
        timeParseList.append(timeSucceed)
        ##print("flgSingleLine:",flagSingleLine)
        if flagSingleLine:
            subTreeCutRoot = parseSubTreeSingleLine(codeLineContext, timeSucceed, lineNumberSucceed, codeSourceSucceed,i)
            i += 1
        else:
            subTreeCutRoot = parseSubTreeLines(codeLineContext, timeParseList, lineNumberList, codeSourceList, i)
            i += 1
            flagSingleLine = True
        codeSourceList = []
        lineNumberSucceed = []
        timeParseList = []
        codeLineContextPareseFail = copy.copy("")
        if flag:
            subTrees.append([subTreeCutRoot, operationSucceed, codeLineBelongBlockSucced])
        else:
            subTrees.append([subTreeCutRoot, operationFail, codeLineBelongBlockFail[0]])
            flag = True
        codeLineBelongBlockFail = []
    if len(item) == 2:
        codeLineContextPareseFail += copy.copy(item['metadata']['record'][0]['codeLineContext'] + '\n')
        ##print("codeLineContextPareseFail:", codeLineContextPareseFail)
        timeFail = item['metadata']['record'][0]['time']
        operationFail = item['metadata']['record'][0]['operation']
        lineNumberFail = item['metadata']['record'][0]['lineNumber']
        codeSourceFail = item['metadata']['record'][0]['codeSource']
        codeSourceList.append([lineNumberFail, codeSourceFail])
        lineNumberList.append(lineNumberFail)
        timeParseList.append(timeFail)
        flag = False
        codeLineBelongBlockFail.append(item['metadata']['record'][0]['codeLineBelongBlock'])
        flagSingleLine = False
        continue

print("subTrees:", subTrees)
n = subTrees
print("n:",n[0][2])
subTrees = subTrees[1:]
# print(subTrees)
i = 1
pass