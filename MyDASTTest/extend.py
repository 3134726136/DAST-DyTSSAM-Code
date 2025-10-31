from codefinal2.MyDASTTest.addsubtree5test import forestTree


def cB( cNode):
    operation=cNode.operation
    codesource=cNode.codeSource
    if cNode.childrenBlock!=[]:
        for i in range(len(cNode.childrenBlock)):
            cB( cNode.childrenBlock[i][0])
    cNode.nodes.operation=operation
    cNode.nodes.codeSource=codesource
    if cNode.nodes.ChildrenList!=[]:
        for i in range(len(cNode.nodes.ChildrenList)):
            cC( cNode.nodes.ChildrenList[i],operation,codesource)

def cC( cNode,operation,codesource):
    cNode.operation=operation
    cNode.codeSource=codesource
    if cNode.ChildrenList!=[]:
        for i in range(len(cNode.ChildrenList)):
            cC(cNode.ChildrenList[i],operation,codesource)

for i in range(len(forestTree.childrenBlock)):
    cB(forestTree.childrenBlock[i][0])

p=1

