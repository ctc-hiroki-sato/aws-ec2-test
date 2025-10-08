import mysql.connector

class MySQL:
    def __init__(self, **dns):
        self.dns = dns
        self.dbh = None

    def _open(self):
        self.dbh = mysql.connector.MySQLConnection(**self.dns)

    def _close(self):
        self.dbh.close()

    def query(self, stmt, *args, **kwargs):
        self._open()
        if kwargs.get('prepared', False):
            cursor = self.dbh.cursor(prepared=True)
            # 引数が1つだけで、それがタプルなら展開する
            if len(args) == 1 and isinstance(args[0], (tuple, list)):
                cursor.execute(stmt, args[0])
            else:
                cursor.execute(stmt, args)

        else:
            cursor = self.dbh.cursor()
            cursor.execute(stmt)
        
        # SELECT文以外ならコミットする
        if stmt.strip().lower().startswith("insert") or stmt.strip().lower().startswith("update") or stmt.strip().lower().startswith("delete"):
            self.dbh.commit()

        data = cursor.fetchall() if stmt.strip().lower().startswith("select") else []
        cursor.close()
        self._close()
        return data

