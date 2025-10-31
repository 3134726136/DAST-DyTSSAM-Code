import copy
import re
import codefinal2.MyDASTTest.programmer_data as programmer_data
from datetime import datetime
from codefinal2.MyDASTTest import find_module
# import find_module
import ast
# 从数据库中选取部分数据
def select_data(programmer_data):
    select_programmer_data = []
    for item in programmer_data:
        select_data = {}
        # - startPosition
        select_data['startPosition'] = item['StartPosition']
        # - startPosition
        select_data['endPosition'] = item['EndPosition']
        # - codeContext
        select_data['codeContext'] = item['CodeData']
        # - startTime
        start_date_str = item['TypeTime']
        start_dt_obj = datetime.strptime(start_date_str, "%Y-%m-%d %H:%M:%S")
        select_data['startTime'] = start_dt_obj.strftime("%Y-%m-%d %H:%M:%S")
        # - endTime
        # end_date_str = item['EndTime']
        # end_dt_obj = datetime.strptime(end_date_str, "%Y-%m-%d %H:%M:%S")
        # select_data['endTime'] = end_dt_obj.strftime("%Y-%m-%d %H:%M:%S")
        # - usageTime待定
        # select_data['usageTime'] = item['usageTime']
        # - action
        select_data['action'] = item['Action']
        # - codeSource
        select_data['codeSource'] = item['BehaviorResultFrom']
        # - behaviorDescription
        select_data['behaviorDescription'] = item['BehaviorDescription']
        # - behaviorResult
        select_data['behaviorResult'] = item['BehaviorResult']
        # - behaviorCategory
        select_data['behaviorCategory'] = item['BehaviorCategory']

        select_programmer_data.append(select_data)
    # print(select_programmer_data)
    return select_programmer_data

# 分析操作 ：时间 操作 结果
def analysis(line_all_data):
    analyse_operate = []
    line_operate = {}
    # for line_item in line_all_data:
    if line_all_data:
        for operate in line_all_data:
            line_operate['time'] = operate['startTime']
            line_operate['startPosition'] = operate['startPosition']
            line_operate['behavior'] = operate['behaviorCategory']
            line_operate['behaviorDescription'] = operate['behaviorDescription']
            line_operate['result'] = operate['behaviorResult']
            analyse_operate.append(line_operate)
            line_operate = {}
    return analyse_operate

# 判断代码来源
def judge_code_source(all_data,generation_list):
    code_source1 = 'Programer'
    code_source2 = 'IDEA'
    code_source3 = 'CodeGeeX'
    for line in all_data:
        # print("line: ",line)
        if line['line_programmer_data']!=[]:
            # 将 codeContext, time 添加入 all_data
            line['codeContext'] = line['line_programmer_data'][-1]['codeContext']
            line['time'] = line['line_programmer_data'][-1]['startTime']
            for line_detail in line['line_programmer_data']:
                # print("line_detail_code_source: ",line_detail['codeSource'])
                if line_detail['codeSource'] == 'CodeGeeX':
                    line['codeSource'] = code_source3
                    break
                elif line_detail['codeSource'] == 'IDE':
                    line['codeSource'] = code_source2
                    break
            # 将 codeContext 添加进入, 取该行的最后一次操作来 判断 codeContext
            # 如果上面都不是则判定当前修改行是否应该判定为生成
            if 'codeSource' not in line:
                line_number = int(line['lineNumber'])
                if line_number in generation_list:
                    for i in generation_list:
                        # 当前行存在生成代码
                        if int(i['linenumber']) == line_number:
                            sp = int(i['startPosition'].split(',')[1])
                            ep = int(i['endPosition'].split(',')[1])
                            # print("sp: ",sp,"ep: ",ep)
                            for line_detail in line['line_programmer_data']:
                                # 判断是否把生成的代码删除完或者没有修改生成的代码
                                if line_detail['action'] == 'delete':
                                    sp_ = int(line_detail['startPosition'].split(',')[1])
                                    ep_ = int(line_detail['endPosition'].split(',')[1])

                                    # 删除发生在修改的代码中
                                    if sp_ >= sp and ep_ <= ep:
                                        # 单字符删除
                                        if sp_ == ep_:
                                            ep = ep - (sp_ - ep_ + 1)
                                    # 生成的代码被删完
                            if sp > ep:
                                line['codeSource'] = code_source1
                            else:
                                line['codeSource'] = i['codeSource']
                                break

                else:
                    line['codeSource'] = code_source1

        # print("linecodesource: ",line['codeSource'])
    # 用于只跳出内循环，继续外循环
    else:
        pass


#初步修改代码适配范围
no_actions=["annotation Type in",'OpenIDE','Settings...','switchfile','CloseIDE','Enter','CaretMove','Save All','Browse Lookup ListDown','Run','Copy','Paste']
def judge_result_no_2(all_data):
    all_data_copy = copy.deepcopy(all_data)
    flag=True
    for line in all_data_copy:
        for line_detail in line['line_programmer_data']:
            if line_detail['action'] not in no_actions:
                flag=False
                break
        if flag:
            all_data.remove(line)
        flag = True
    # print(all_data)
    pass
# 判断操作是  addition or modification
def judge_operation(all_data):
    complete_ln = []  # 一个完整的代码上下文行号，第一次输入的代码
    complete_code = []  # 一个完整的代码
    complete_code_index = []
    all_code = []
    # 这里开始提取完整的代码，用于去找模块
    for index, line in enumerate(all_data):
        code_context = line['line_programmer_data'][-1]['codeContext'].split('\n')  # 按 '\n' 来进行分割
        line_number = int(line['lineNumber'])  # 提取的行号
        line_code = code_context[line_number - 1]  # 按行号-1进行提取代码, 因为需要去索引 list
        line['codeLineContext'] = line_code
        all_code.append(line_code)
        # print("line_code: ",line_code)
        # print(line_code)
        # 一个完整的代码用于解析所在模块，默认第一次就是 addiction
        if line_number not in complete_ln and line_code != '' and not line_code.startswith('#'):
            # print("addition")
            line['operation'] = 'addition'  # 第一次的代码输入
            complete_code_index.append(index)  # 对文件的索引
            complete_ln.append(line_number)  # 文件的行号
            complete_code.append(line_code)
        # 没有在complete_ln,就是 modification
        else:
            for pre in all_data[:index]:
                if int(pre['lineNumber']) == line_number and pre['codeLineContext'] != line['codeLineContext']:
                    # print("modification")
                    line['operation'] = 'modification'  # 第二次的代码输入
                # if int(pre['lineNumber']) == line_number+1 and pre['codeLineContext'] == line['codeLineContext']:
                # line['operation'] = 'delete'  # 第二次的代码输入
    # 将 代码 list To 代码 str
    complete_code_str = ""
    for single_line in complete_code:
        complete_code_str += single_line + "\n"
    module_data = find_module.FindStatement(complete_code_str).main()
    print("module_data: ",module_data)
    # codeLineBelongBlock 添加进 all_data
    for i, single_index in enumerate(complete_code_index, start=1):
        print(i)
        all_data[single_index]['codeLineBelongBlock'] = '/'.join(module_data[i])  # 将数据添加进去
        # print("add",all_data[single_index]['codeLineBelongBlock'])
    # 将修改的代码的模块加入进去
    i = 1
    for line_data1 in all_data:
        # print(i)
        # print("line_data1:",line_data1)
        i += 1
        if 'codeLineBelongBlock' not in line_data1:
            for line_data2 in all_data:
                # print("line_data2:", line_data2)
                # if 'codeLineBelongBlock' in line_data2 and line_data1['lineNumber'] == line_data2['lineNumber']:
                if 'codeLineBelongBlock' in line_data2 and int(line_data1['lineNumber']) == int(
                        line_data2['lineNumber']):
                    line_data1['codeLineBelongBlock'] = line_data2['codeLineBelongBlock']

        pass
        # module_data = find_module.FindStatement(complete_code_str).main()


#获取每一次生成的位置与内容
def get_generation_list(all_data):
    generation_list=[]
    generation_dic={}
    for i in all_data:
        for data in i['line_programmer_data']:
            if data['codeSource']!='programmer':
                generation_dic['linenumber']=i['lineNumber']
                generation_dic['startPosition']=data['startPosition']
                generation_dic['endPosition']=data['endPosition']
                generation_dic['generationContext']=data['behaviorResult']
                generation_dic['codeSource']=data['codeSource']
                generation_list.append(generation_dic)
                generation_dic={}
    return generation_list



current_line = '1'
# 将选取的数据 按照行号 放入一个 list 中
def line_operate_data(select_programmer_data):
    global current_line
    all_data = []  # 根据行号归类后插件采集的数据
    line_programmer_data = []
    for item in select_programmer_data:
        print("item: ",item)
        # 利用行号对插件数据进行归类
        s = item['startPosition']
        # 防止没有行号出现的数据
        try:
            match = re.search(r'\d+', s).group()
            #新的一行
            if match != current_line:
                # 利用时间对采集的数据排序
                line_programmer_data = sorted(line_programmer_data, key=lambda x: x['startTime'])
                analyse_operate = analysis(line_programmer_data)
                # 创建一个字典
                my_dict = {"lineNumber": current_line, "line_programmer_data": line_programmer_data, "analyse_operate": analyse_operate}
                all_data.append(my_dict)
                current_line = match
                line_programmer_data = []
                line_programmer_data.append(item)
            # 同一行的数据
            else:
                line_programmer_data.append(item)
        except AttributeError:
            pass
    # 利用时间对采集的数据排序
    line_programmer_data = sorted(line_programmer_data, key=lambda x: x['startTime'])
    analyse_operate = analysis(line_programmer_data)
    my_dict = {"lineNumber": current_line, "line_programmer_data": line_programmer_data, "analyse_operate": analyse_operate}
    all_data.append(my_dict)
    print("all_data: ",all_data)
    # print("ori_all_data_len； ",len(all_data))

    all_data_copy = copy.deepcopy(all_data)
    # for i in all_data:
    #     print(i)
    #     print(i['line_programmer_data'][-1]['codeContext'].split('\n'))
    for index, line in enumerate(all_data_copy):
        if line['line_programmer_data']!=[]:
            code_context = line['line_programmer_data'][-1]['codeContext'].split('\n')  # 按 '\n' 来进行分割
            line_number = int(line['lineNumber'])   # 提取的行号
            # print(line_number)
            #try:line_code = code_context[line_number -1]  # 按行号-1进行提取代码, 因为需要去索引 list
            #except:all_data.remove(line)
            # 判断当前行为空，或者为注释的时候,不进行处理
            line_code = code_context[line_number - 1]  # 按行号-1进行提取代码, 因为需要去索引 list
            if line_code.strip() == '' or line_code.strip().startswith('#') or line_code.strip().startswith('else:'):
                print('-----------------------------------------------')
                print(line)
                try:all_data.remove(line)
                except:continue

    # 判断 codeSource
    generation_list=get_generation_list(all_data)
    judge_code_source(all_data,generation_list)
    # 判断 操作为 no的数据，将其去除
    judge_result_no_2(all_data)
    # 判断操作是  addition or modification
    judge_operation(all_data)
    return all_data



programmer_data_list = programmer_data.get_programmer_data('information_3', 'test',55078,55214)
# print(programmer_data)
select_programmer_data=select_data(programmer_data_list)
# print(select_programmer_data)
analyse_operate=analysis(select_programmer_data)
# print("analyse_operate: ",analyse_operate)
# print("all_data: ")
record=line_operate_data(select_programmer_data)
print("reeccord: ",record)


#将行内数据拆开重组
def getGenerationRecord(record):
    generationRecord = []
    for line in record:
        generationRecord.append(line)
        # print len(record_travel(line))
    return generationRecord


def build_pythonAST(python_code):
    return ast.parse(python_code)


def getcodeData(record):
    # # 获取数据连接
    result = []
    len_record = len(record)
    ast_parse_fail = 0
    ast_parse_succeed = 0
    for line in record:
        Line = [line]
        codeContext = line['codeContext']
        # print("codeContext: ", codeContext)
        # if not last_line_flag:
        try:
            information = {'tree': build_pythonAST(codeContext),'metadata': {'record': getGenerationRecord(Line)}}
            # print("information: ", information)
            result.append(information)
            ast_parse_succeed += 1
        except:
            ast_parse_fail += 1
            informationParseFail = {'tree': '-1', 'metadata': {'record': getGenerationRecord(Line)}}
            # print("informationParseFail: ", informationParseFail)
            result.append(informationParseFail)
        continue

    print("ast parse succeed count: ", ast_parse_succeed)
    print("ast parse fail count: ", ast_parse_fail)
    print("ast parse total count: ", ast_parse_succeed+ast_parse_fail)
    return result

resultList = getcodeData(record)
print(resultList)

pass