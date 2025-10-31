import pickle
import ast
import copy
import re
import codefinal2.MyDASTTest.dict2TreeTest as dict2TreeTest
import codefinal2.MyDASTTest.setup_trees_Test as setup_trees_Test
import codefinal2.MyDASTTest.BuildBlockTreeTest as BuildBlockTreeTest

class Node(object):
    def __init__(self, type, Name, NumValue, StrValue, codeSource,lineNumber):
        self.type = type
        self.Name = Name
        self.NumValue = NumValue
        self.StrValue = StrValue
        self.codeSource = codeSource
        self.lineNumber = lineNumber
        self.time = []
        self.ChildrenList = []
        self.children=[]

class dictBulidTree(object):
    def __init__(self, TreeDict,time,lineNumber,codeSource):
        self.root = Node(TreeDict['Type'], TreeDict['Name'], TreeDict['NumValue'], TreeDict['StrValue'],codeSource,lineNumber)
        self.root.time.append(time)
        AstOriginal = TreeDict
        self.time = time
        self.lineNumber = lineNumber
        self.codeSource = codeSource
        NodeCurrent = self.root
        ChildListCurrent = AstOriginal['Children']
        self.RecursiveBuildTree(NodeCurrent,ChildListCurrent,self.time,codeSource,lineNumber)

    def RecursiveBuildTree(self,NodeCurrent, ChildListCurrent, time, codeSource,lineNumber):
        if NodeCurrent == None:
            print("hi")
        else:
            NodeChildren = []
            ChildListNext = {}
            while ChildListCurrent:
                ChildCurrent = ChildListCurrent.pop(0)
                node1 = Node(ChildCurrent['Type'], ChildCurrent['Name'], ChildCurrent['NumValue'],ChildCurrent['StrValue'], codeSource,lineNumber)
                node1.time.append(time)
                ChildListNext[str(node1)] = ChildCurrent['Children']
                NodeChildren.append(node1)
            while NodeChildren:
                node = NodeChildren.pop(0)
                NodeCurrent.ChildrenList.append(node)
                self.RecursiveBuildTree(node,ChildListNext[str(node)],time,codeSource,lineNumber)


#单行树建立
def parseSubTreeSingleLine(codeLineContext,time,lineNumber,codeSource):
    try:
        root = ast.parse(codeLineContext)
    except:
        pass
    node = setup_trees_Test._traverse_tree(root)
    Tree = dictBulidTree(node, time, lineNumber, codeSource)
    TreeOri = Tree
    subTree = BuildBlockTreeTest.buildFirstTreeblock(TreeOri)
    subTreeCutRoot = subTree.childrenBlock[0]
    return subTreeCutRoot


#多行树建立
def parseSubTreeLines(codeLineContext,timeList,lineNumberList,codeSourceList):
    try:
        root = ast.parse(codeLineContext)
    except:
        pass
    node = setup_trees_Test._traverse_tree(root)
    Tree = dictBulidTree(node,timeList[1],lineNumberList[1],codeSourceList[0][1])
    TreeOri = Tree
    # todo:还未解决
    subTree = BuildBlockTreeTest.buildFirstTreeblock(TreeOri)
    subTreeCutRoot = subTree.childrenBlock[0]

    codeSourceList = setCodeSourceList(codeSourceList)  # 判断代码来源
    dictNodeCode = correctSource(codeSourceList)   # 纠正代码来源
    timeList = timeList[len(timeList)-2:]
    lineNumberList = lineNumberList[len(lineNumberList)-2:]
    subTreeRectify = rectifyTimeLineNumber(subTreeCutRoot,timeList,lineNumberList)  # 纠正时间来源
    new = rectifyCodeSource(subTreeRectify,dictNodeCode)
    return new


tree=[]
#修正树中的代码来源
def rectifyCodeSource(subTreeRectify,dictNodeCode):
    for treeBlock in subTreeRectify:
        tree.append(treeBlock)
        if treeBlock.nodes.type in firstLine:
            # treeBlock.time = timeList[0]
            # treeBlock.lineNumber = lineNumberList[0]
            treeBlock.codeSource = dictNodeCode[treeBlock.lineNumber]
            childrenBlockList = treeBlock.childrenBlock
            print("treeBlock.codeSource: ",treeBlock.codeSource)
            for childrenBlock in childrenBlockList:
                rectifyCodeSource(childrenBlock,dictNodeCode)
        else:
            # # treeBlock.time = timeList[1]
            # treeBlock.lineNumber = lineNumberList[1]
            treeBlock.codeSource = dictNodeCode[treeBlock.lineNumber]
            childrenBlockList = treeBlock.childrenBlock
            if len(childrenBlockList) == 0:
                return
            for childrenBlock in childrenBlockList:
                rectifyCodeSource(childrenBlock,dictNodeCode)
    return subTreeRectify


def setCodeSourceList(codeSourceList):
    length = len(codeSourceList)
    print('length:',length)
    for i in range(0,length-1):
        for j in range(i+1,length):
            #同一行代码不同来源的合并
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
    #更新每行代码与其对应的代码来源
    for item in codeSourceList:
        dictNoCode[item[0]] = item[1]
    print("dictNoCode: ",dictNoCode)
    return dictNoCode

firstLine = ['FunctionDef','For','If','Call','Expr', "While"]
def rectifyTimeLineNumber(subTreeCutRoot,timeList,lineNumberList):
    print("timeList,linenumberlist: ",timeList,lineNumberList)
    #修正子树的时间和行号
    for treeBlock in subTreeCutRoot:
        if treeBlock.nodes.type in firstLine:
            print("treeblocktype in: ", treeBlock.nodes.type)
            treeBlock.time = timeList[0]
            print("pre treeblock linenumber: ",treeBlock.lineNumber)
            treeBlock.lineNumber = lineNumberList[0]
            print("after treeblock linenumber: ", treeBlock.lineNumber)
            childrenBlockList = treeBlock.childrenBlock
            for childrenBlock in childrenBlockList:
                rectifyTimeLineNumber(childrenBlock,timeList,lineNumberList)
        else:
            print("treeblocktype not in: ", treeBlock.nodes.type)
            treeBlock.time = timeList[1]
            treeBlock.lineNumber = lineNumberList[1]
            childrenBlockList = treeBlock.childrenBlock
            if len(childrenBlockList) == 0:
                return
            for childrenBlock in childrenBlockList:
                rectifyTimeLineNumber(childrenBlock,timeList,lineNumberList)
    return subTreeCutRoot

def trimSpace(code):
    #格式化代码添加空格等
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

#获取源数据
DataSource = setup_trees_Test.samples
subTrees = []
codeLineContextPareseFail = ''
flag = True
flagSingleLine = True
codeSourceList = []
lineNumberList = []
timeParseList = []
codeLineBelongBlockFail = []
setup_trees_Test.all_block_names = []
# 判断基准树从哪开始
start_index = 1
for index, value in enumerate(DataSource, start=1):
    if value['tree'] != '-1':
        start_index = index
        break
i = 1
# 将所有节点送进去遍历，以便获取for1 for2 的节点
#遍历所有行
for item in DataSource[0:]:
    # print("itemlen: ",len(item))
    print("itme: ",item)
    # print(i)
    i += 1
    #当前行可以建树
    if len(item) == 8:
        codeLineContext = item['codeLineContext']
        codeLineContext = codeLineContextPareseFail + codeLineContext
        codeLineContext = trimSpace(codeLineContext)
        timeSucceed = item['time']
        operationSucceed = item['operation']
        lineNumberSucceed = item['lineNumber']
        codeSourceSucceed = item['codeSource']
        codeLineBelongBlockSucced = item['codeLineBelongBlock']
        # 解决当前elif 无法解析的问题
        if codeLineContext.startswith('elif'):
            codeLineContext = codeLineContext.replace('elif', 'if')
        try:
            root = ast.parse(codeLineContext)
        except SyntaxError:
            codeLineContextPareseFail += copy.copy(codeLineContext)
            print("codeLineContextPareseFail:", codeLineContextPareseFail)
            timeFail = item['time']
            operationFail = item['operation']
            lineNumberFail = item['lineNumber']
            codeSourceFail = item['codeSource']
            print("codeSourceFail: ",codeSourceFail)
            codeSourceList.append([lineNumberFail, codeSourceFail])
            lineNumberList.append(lineNumberFail)
            timeParseList.append(timeFail)
            flag = False
            codeLineBelongBlockFail.append(item['codeLineBelongBlock'])
            flagSingleLine = False
            continue
        sourceCount = 0
        codeSourceList.append([lineNumberSucceed, codeSourceSucceed])
        print("codesourcelist: ", codeSourceList)
        lineNumberList.append(lineNumberSucceed)
        timeParseList.append(timeSucceed)
        print("当前行号: ",lineNumberSucceed)
        print("当前语句建树: ", codeLineContext)
        if flagSingleLine:
            print('flagSingleLine: ',flagSingleLine)
            subTreeCutRoot = parseSubTreeSingleLine(codeLineContext, timeSucceed, lineNumberSucceed,codeSourceSucceed)
        else:
            subTreeCutRoot = parseSubTreeLines(codeLineContext, timeParseList, lineNumberList,codeSourceList)
            flagSingleLine = True
        codeSourceList = []
        lineNumberSucceed = []
        timeParseList = []
        codeLineContextPareseFail = copy.copy("")
        if flag:
            print("build tree success")
            subTrees.append([subTreeCutRoot, operationSucceed, codeLineBelongBlockSucced])
        else:
            subTrees.append([subTreeCutRoot, operationFail, codeLineBelongBlockFail[0]])
            flag = True
        codeLineBelongBlockFail = []
    if len(item) == 2:
        codeLineContextPareseFail += copy.copy(item['metadata']['record'][0]['codeLineContext'] + '\n')
        timeFail = item['metadata']['record'][0]['time']
        operationFail = item['metadata']['record'][0]['operation']
        lineNumberFail = item['metadata']['record'][0]['lineNumber']
        codeSourceFail = item['metadata']['record'][0]['codeSource']
        codeSourceList.append([lineNumberFail,codeSourceFail])
        lineNumberList.append(lineNumberFail)
        timeParseList.append(timeFail)
        flag = False
        codeLineBelongBlockFail.append(item['metadata']['record'][0]['codeLineBelongBlock'])
        flagSingleLine = False
        print("当前行号: ", lineNumberFail)
        print("当前语句不可建树")
        continue
subTrees = subTrees[1:]
print(DataSource)
for i in subTrees:
    print(i)
pass