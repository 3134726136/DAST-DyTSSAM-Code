import pymysql


class p_mysqlConnection:
    def __init__(self, host, user, password, db, port,charset):
        self.host = host
        self.user = user
        self.password = password
        self.port = port
        self.db = db
        self.mysql = pymysql.connect(host=host, user=user, password=password, port=port, db=db,charset=charset)
        self.cursor = self.mysql.cursor(cursor=pymysql.cursors.DictCursor)

    def select(self, sql, context=None):
        self.cursor.execute(sql, context)
        return self.cursor.fetchall()

    def execute(self, sql, context=None):
        self.res = self.cursor.execute(sql, context)
        self.mysql.commit()
        # print(sql, context)
        return self.res

    def close(self):
        self.cursor.close()
        self.mysql.close()
