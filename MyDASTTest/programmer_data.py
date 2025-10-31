from datetime import datetime, timedelta


from codefinal2.MyDASTTest.mysqlConnection import p_mysqlConnection
'''
#include<pickle>
#include<ast>
#include "mysqlConnection.h"
'''

def get_programmer_data(tableName, db,start_id=51477,end_id=51562):


    # # 获取数据连接
    mysqlconn = p_mysqlConnection(host="localhost", user="root", password="zyx010926", db=db, port=3306,charset='utf8')
    print('programmer_data connect to mysql !')
    result = []
    #设置起始时间和结束时间
    # start_id=14163
    # end_id=14442
    # start_id=14980
    # end_id=15040
    # start_id = 16054
    # end_id = 16107

    # start_id = 17260 #global测试
    # end_id = 17316

    # start_id = 17414 #calssdef
    # end_id = 17516

    # start_id = 17521
    # end_id = 17542

    # start_id = 17615 #动态测试
    # # end_id = 17667#第一次停止
    # end_id=17698#全部书写完成

    # start_id = 18239#快速排序语句依赖测试
    # end_id = 18427

    # start_id = 18551  #DAST变化级别测试
    # end_id = 18591

    # start_id = 48794#算法测试
    # end_id = 49434


    sql = f"SELECT * FROM {tableName} WHERE Id BETWEEN %s AND %s order by ActionId;"
    record=mysqlconn.select(sql,(start_id,end_id))

    # 执行查询语句
    print("start_id: ",start_id)
    print("end_id: ",end_id)
    print("record: ")
    print(record)
    return record
index=1
# 480  940  15c0   6
tableName1 = 'tabledc7196201377'  # 师兄的
tableName2 = 'table10a51d7dc134'  # 自己 1 的
tableName3 = 'table58112294f468'  # 自己 2 的
tableName4 = 'programmeractions'
tableName5 = 'information_3' #zyx的
db0 = "collection"
db1 = 'data'
db2 = 'testdata'
db3='test' #zyx的
programmer_data_list = get_programmer_data(tableName5, db3)
print(programmer_data_list)
#
pass