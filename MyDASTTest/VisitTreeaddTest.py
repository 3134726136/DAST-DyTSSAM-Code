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

def baseTrees(DAST_TREES):
    global values
    baseTrees=DAST_TREES["basetrees"]
    DAST_TREES["baseTrees_data"]=[]
    #复制根节点
    nodes=baseTrees.nodes
    nodesdic={}
    nodesdic["type"]=nodes.type
    nodesdic['time']=baseTrees.time
    try:
        nodesdic['CodeContext']=nodes.CodeContext
    except:
        nodesdic['CodeContext']='NULL'
    try:
        nodesdic['signal']=nodes.signal
    except:
        nodesdic['signal']=0
    nodesdic[' Source']=baseTrees.codeSource

    if nodes.Name != '':
        nodesdic["value"] = nodes.Name
        values.append(nodesdic["type"])
    elif nodes.NumValue != '':
        nodesdic["value"] = nodes.NumValue
        values.append(nodesdic["type"])
    elif nodes.StrValue != '':
        nodesdic["value"] = nodes.StrValue
        values.append(nodesdic["type"])
    else:
        nodesdic["value"]='NULL'
    ################################判断value###############################################################################
    nodesdata=nodesdic
    lineNumber=baseTrees.lineNumber
    codesource=baseTrees.codeSource
    time=baseTrees.time
    operation = baseTrees.operation
    childrenBlock = baseTrees.childrenBlock
    #又复制了一遍根节点
    baseDic={}
    baseDic["type"] = nodesdata["type"]

    if not isinstance(time, list):
        baseDic["time"] = time
    else:
        for t in time:
            baseDic["time"] = t
    baseDic["signal"]=nodesdic['signal']
    baseDic["source"] = codesource
    baseDic["operation"]=operation
    baseDic["value"]=nodesdic['value']
    baseDic["CodeContext"]=nodesdic['CodeContext']
    baseDic["lineNumber"]=lineNumber
    m=copy.deepcopy(baseDic)
    #节点类型去重
    if baseDic in setall and baseDic['value'] not in repeat:baseDic['type']=str(baseDic['type'])+str(1)
    setall.append(m)
    baseDic["children"]=[]
    recchildrenblock(childrenBlock,baseDic["children"],codesource)
    DAST_TREES["baseTrees_data"].append(baseDic)
    return DAST_TREES

def recchildList(childList,baseDicchList,op,cs):
    global values
    for j in childList:
        print("j:",j)
        try:
            if j:
                childNodes = j
                nodesdic_child = {}
                nodesdic_child["type"] = childNodes.type

                name = childNodes.Name
                print("name:", name)
                if not isinstance(childNodes.time, list):
                    nodesdic_child["time"] = childNodes.time
                else:
                    for t in childNodes.time:
                        nodesdic_child["time"] = t

                try:
                    nodesdic_child['signal'] = childNodes.signal
                except:
                    nodesdic_child['signal'] = 0

                if childNodes.Name != '':
                    nodesdic_child["value"] = childNodes.Name
                    values.append(nodesdic_child["type"])
                elif childNodes.NumValue != '':
                    nodesdic_child["value"] = childNodes.NumValue
                    values.append(nodesdic_child["type"])
                elif childNodes.StrValue != '':
                    nodesdic_child["value"] = childNodes.StrValue
                    values.append(nodesdic_child["type"])
                else:
                    nodesdic_child["value"] = 'NULL'
                nodesdic_child['CodeContext'] = childNodes.CodeContext
                try:
                    nodesdic_child['lineNumber'] = childNodes.lineNumber
                except:
                    nodesdic_child['lineNumber'] = 1
################################判断value###############################################################################
                #if nodesdic_child["value"] != '' and nodesdic_child["value"] not in values:
                    #values.append(nodesdic_child["type"])
                nodesdic_child[' operation'] = op
                nodesdic_child[' Source']=cs
                m = copy.deepcopy(nodesdic_child)
                if nodesdic_child in setall and nodesdic_child['value'] not in repeat: nodesdic_child['type'] = str(nodesdic_child['type']) + str(1)
                setall.append(m)
                #cs=nodesdic_child[' Source']
                nodesdic_child["ChildList"] = []
                cl=childNodes.ChildrenList
                print("nodesdic_child[ChildList] ",nodesdic_child)
                print("\033[91mnodesdic_child:\33[0m", nodesdic_child)
                if cl :
                    print("\033[91mnodesdic_childChildList] :\33[0m", nodesdic_child["ChildList"] )
                    recchildList(cl , nodesdic_child["ChildList"] ,op,cs)
                nodesdic_child["children"]=nodesdic_child["ChildList"]
                del nodesdic_child["ChildList"]
                baseDicchList.append(nodesdic_child)
        except:
            i=j
            if i:
                print("i=j:",i)
                childNodes = i
                nodesdic_child = {}
                nodesdic_child["type"] = childNodes['type']
                if not isinstance(i.time, list):
                    nodesdic_child["time"] = i.time
                else:
                    for t in i.time:
                        nodesdic_child["time"] = t
                nodesdic_child[' time']=childNodes['time']
                try:
                    nodesdic_child['signal'] = childNodes.signal
                except:
                    nodesdic_child['signal'] = 0

                if childNodes.name != '':
                    nodesdic_child["value"] = childNodes.Name
                elif childNodes.NumValue != '':
                    nodesdic_child["value"] = childNodes.NumValue
                elif childNodes.StrValue != '':
                    nodesdic_child["value"] = childNodes.StrValue
                    ################################判断value###############################################################################
                    if nodesdic_child["value"] != '' and nodesdic_child["value"] not in values:
                        values.append(nodesdic_child["type"])
                else:
                    nodesdic_child["value"] = 'NULL'
                nodesdic_child['CodeContext'] = childNodes.CodeContext
                # nodesdic_child['lineNumber'] = childNodes.lineNumber
                nodesdic_child[' operation']=childNodes['operation']
                op=childNodes['operation']
                nodesdic_child[' Source'] = cs
                m = copy.deepcopy(nodesdic_child)
                if nodesdic_child in setall and nodesdic_child['value'] not in repeat: nodesdic_child['type'] = str(nodesdic_child['type']) + str(1)
                setall.append(m)
                #cs=nodesdic_child[' Source']
                nodesdic_child["Children"] = []
                cl=childNodes['ChildList']
                print("\033[91mnodesdic_child:\33[0m", nodesdic_child)
                print("\033[91mnodesdic_child[ChildList]:\33[0m", nodesdic_child["Children"])
                if cl :
                    print("\033[91mchildchildernBlock:\33[0m", nodesdic_child["ChildList"])
                    recchildList(cl, nodesdic_child["ChildList"],op,cs)
                nodesdic_child["children"]=nodesdic_child["ChildList"]
                del nodesdic_child["ChildList"]
                baseDicchList.append(nodesdic_child)

def recchildrenblock(childrenBlock,baseDicch,codesource):
    global values
    for j in childrenBlock:
        print("j in childrenBlock:",j)
        for i in j:
            child={}
            childNodes=i.nodes
            nodesdic = {}
            nodesdic["type"] = childNodes.type
            if not isinstance(i.time,list):nodesdic["time"]=i.time
            else:
                for t in i.time:
                    nodesdic["time"] = t
            try:
                nodesdic['signal'] = childNodes.signal
            except:
                nodesdic['signal'] = 0

            if childNodes.Name!='':
                nodesdic["value"]=childNodes.Name
                values.append(nodesdic["type"])
            elif childNodes.NumValue!='':
                nodesdic["value"] = childNodes.NumValue
                values.append(nodesdic["type"])
            elif childNodes.StrValue!='':
                nodesdic["value"] = childNodes.StrValue
                values.append(nodesdic["type"])
################################判断value###############################################################################
            nodesdic["operation"]=i.operation
            nodesdic["codeSource"]=i.codeSource
            nodesdic["CodeContext"]=i.nodes.CodeContext
            nodesdic['lineNumber']=i.lineNumber
            cs=nodesdic["codeSource"]
            m = copy.deepcopy(nodesdic)
            try:
                if nodesdic in setall and nodesdic['value'] not in repeat: nodesdic['type'] = str(nodesdic['type']) + str(1)
            except:pass
            setall.append(m)
            nodesdic["children"] = []
            childrenBlock = i.childrenBlock
            print("nodesdic:",nodesdic)
            if childrenBlock:
                print("childList in recchildrenblock:", childrenBlock)
                recchildrenblock(childrenBlock, nodesdic["children"],cs)
            try:
                childList=childNodes.ChildrenList
                if childList:
                    recchildList(childList,nodesdic["children"],nodesdic["operation"],codesource)
            except:
                pass
            baseDicch.append(nodesdic)
    return baseDicch

DAST_TREES=search_basetrees(forestTree )
DAST_TREES=baseTrees(DAST_TREES)
# del DAST_TREES['basetrees']
# del DAST_TREES['subTrees']
m=DAST_TREES['baseTrees_data']

print(m)
#print(values)


#################################################################################################
#以下代码可以找出有value的节点类型
value=[]
for i in values:
    if i not in value:
        value.append(i)
print(value)
print("set:",setall)
#################################################################################################