from sqlite3 import connect, Row
from os import path

class Database:
    "database"
    def __init__(self, db_path: str ='main.db'):
        self.db_path = path.join('database', db_path)

    def get_connection(self):
        conn = connect(self.db_path)
        conn.row_factory = Row
        cursor = conn.cursor()
        return conn, cursor

    def connection_done(self, conn):
        conn.commit()
        conn.close()

    def init_db(self):
        conn = connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,

                user_mail TEXT UNIQUE NOT NULL,
                user_password TEXT NOT NULL,

                user_name TEXT NOT NULL,
                user_family TEXT NOT NULL,
                user_avatar TEXT,
                user_config TEXT,

                user_create_date TEXT,
                user_last_visit TEXT
            )
        ''')
        self.connection_done(conn)
