import ast
import copy

class FindStatement:
    def __init__(self, source_code):
        print(source_code)
        self.nodes = ast.parse(source_code)
        self.current_line = None
        self.stack = []
        self.line_number = []
        self.result_dic = {}
        self.block_name = []
        #可能作为父节点的节点类型
        self.parent_tuple = (ast.If, ast.While, ast.For, ast.Try, ast.ExceptHandler, ast.FunctionDef, ast.ClassDef, ast.Module)

    # 通过递归不断找控制语句
    def get_control_statement(self, node, depth=1):
        #层次遍历树中所有节点
        for father in ast.walk(node):
            # 判断是否是添加到过 result_dict 中
            for child in ast.iter_child_nodes(father):
                # if self.current_line not in self.line_number:
                try:
                    self.current_line = child.lineno
                except AttributeError:
                    pass
                if self.current_line not in self.line_number:
                    self.line_number.append(self.current_line)
                    # 判断当前节点的子节点是否是控制语句
                    if isinstance(child, self.parent_tuple):
                        current_stack = copy.deepcopy(self.stack)
                        # self.result_list.append([self.current_line, current_stack])
                        self.result_dic[self.current_line] = current_stack

                        # 为 控制语句添加编号，以此区别
                        type_name = type(child).__name__
                        # 当存在多个for时，加上数字以此来区别
                        temp_type_name = []
                        index = 1
                        result = type_name
                        temp_type_name.append(result)
                        while result in self.block_name:
                            # type_name = ''.join([type_name, f'{index}'])
                            result = "%s%d" % (type_name, index)
                            temp_type_name.append(result)
                            index += 1
                        self.block_name.append(temp_type_name[-1])
                        self.stack.append(temp_type_name[-1])

                        self.get_control_statement(child, depth + 1)
                        self.stack.pop(-1)
                    # 若不是则直接添加到 result_list
                    else:
                        current_stack = copy.deepcopy(self.stack)
                        # self.result_list.append([self.current_line, current_stack])
                        self.result_dic[self.current_line] = current_stack

    def main(self):
        for node in ast.walk(self.nodes):
            # 先获取行号
            try:
                self.current_line = node.lineno
            except AttributeError:
                pass
            # 如果当前行号已经获取过在什么控制语句中，则直接 pass
            if self.current_line not in self.line_number:
                self.line_number.append(self.current_line)
                # 判断是否是 Module 节点
                if isinstance(node, ast.Module):
                    self.stack.append(type(node).__name__)
                # 判断是否是 控制语句中的节点
                elif isinstance(node, self.parent_tuple):
                    current_stack = copy.deepcopy(self.stack)
                    # self.result_list.append([self.current_line, current_stack])
                    # 为 控制语句添加编号，以此区别
                    type_name = type(node).__name__
                    # 当存在多个for时，加上数字以此来区别
                    index = 1
                    temp_type_name = []
                    result = type_name
                    temp_type_name.append(result)
                    while result in self.block_name:
                        result = ''.join([type_name, f'{index}'])
                        temp_type_name.append(result)
                        index += 1
                    self.block_name.append(temp_type_name[-1])
                    self.stack.append(temp_type_name[-1])

                    self.result_dic[self.current_line] = current_stack
                    self.get_control_statement(node)
                    self.stack.pop(-1)
                # 否则就是普通语句
                else:
                    current_stack = copy.deepcopy(self.stack)
                    # self.result_list.append([self.current_line, current_stack])
                    self.result_dic[self.current_line] = current_stack
                    pass
        return self.result_dic