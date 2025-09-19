import sqlite3
import typing as t

from const import ROOT_PATH
from schema import History, Thread, Comment


class DataManager():
    def __init__(self):
        db_path = ROOT_PATH / "data.db"
        if not db_path.exists():
            self.conn = sqlite3.connect(db_path)
            self.conn.execute("PRAGMA encoding = 'UTF-8'")
            self.cursor = self.conn.cursor()
            self.init()
        else:
            self.conn = sqlite3.connect(db_path)
            self.conn.execute("PRAGMA encoding = 'UTF-8'")
            self.cursor = self.conn.cursor()

    def init(self):
        sql = """
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_on DATETIME DEFAULT CURRENT_TIMESTAMP,
            url TEXT,
            keyword VARCHAR(255)
        );
        """
        self.cursor.execute(sql)
        self.cursor.execute("CREATE INDEX IF NOT EXISTS idx_keyword ON history(keyword);")

        sql = """
        CREATE TABLE IF NOT EXISTS thread (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_on DATETIME DEFAULT CURRENT_TIMESTAMP,
            user_name VARCHAR(255),
            user_home TEXT,
            url TEXT,
            content TEXT,
            keyword VARCHAR(255),
            has_video BOOLEAN,
            has_image BOOLEAN
        );
        """
        self.cursor.execute(sql)

        sql = """
        CREATE TABLE IF NOT EXISTS comment (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_on DATETIME DEFAULT CURRENT_TIMESTAMP,
            user_name VARCHAR(255),
            user_home TEXT,
            content TEXT,
            keyword VARCHAR(255),
            has_video BOOLEAN,
            has_image BOOLEAN,
            thread_id INTEGER,
            parent_comment_id INTEGER,
            comment_level INTEGER DEFAULT 1,
            FOREIGN KEY (thread_id) REFERENCES thread(id),
            FOREIGN KEY (parent_comment_id) REFERENCES comment(id)
        );
        """
        self.cursor.execute(sql)

        self.conn.commit()

    def insert_history(self, data: History):
        sql = """
        INSERT INTO history (url, keyword) VALUES (?, ?)
        """
        self.cursor.execute(sql, (data.url, data.keyword))
        self.conn.commit()

    def insert_thread(self, data: Thread):
        sql = """
        INSERT INTO thread (url, content, user_name, user_home, has_video, has_image, keyword) VALUES (?, ?, ?, ?, ?, ?, ?)
        """
        self.cursor.execute(sql, (data.url, data.content, data.user_name, data.user_home, data.has_video, data.has_image, data.keyword))
        self.conn.commit()
        return self.cursor.lastrowid

    def insert_comment(self, data: Comment):
        sql = """
        INSERT INTO comment (content, user_name, user_home, has_video, has_image, thread_id, keyword, parent_comment_id, comment_level) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        self.cursor.execute(sql, (
            data.content, data.user_name, data.user_home, data.has_video, data.has_image, data.thread_id, data.keyword, data.parent_comment_id, data.comment_level
        ))
        self.conn.commit()
        return self.cursor.lastrowid

    def get_history_urls(self, keyword: str) -> t.List[str]:
        sql = """
        SELECT url FROM history WHERE keyword = ?
        """
        self.cursor.execute(sql, (keyword,))
        return [row[0] for row in self.cursor.fetchall()]

    def get_output_data(self) -> t.List[str]:
        sql = """
        select keyword from thread group by keyword;
        """
        self.cursor.execute(sql)
        keywords = [row[0] for row in self.cursor.fetchall()]
        thread_keys = [f"{v.alias or k}" for k, v in Thread.model_fields.items()]
        comment_keys = [f"{v.alias or k}" for k, v in Comment.model_fields.items()]
        result_keys = ["关键词", "推文", "评论内容", "评论层级", "推文地址", "是否包含媒体"]
        results = {}
        for keyword in keywords:
            results[keyword] = []
            sql = f"""
            select {", ".join(thread_keys)} from thread where keyword='{keyword}';
            """
            self.cursor.execute(sql)
            threads = [{field_name: value for value, (field_name) in zip(row, thread_keys)} for row in self.cursor.fetchall()]
            for thread in threads:
                sql = f"""
                select {", ".join(comment_keys)} from comment where thread_id='{thread.get("id")}' order by comment_level, id
                """
                self.cursor.execute(sql)
                comments = [{field_name: value for value, (field_name) in zip(row, comment_keys)} for row in self.cursor.fetchall()]
                for comment in comments:
                    has_media = thread.get("has_video") or thread.get("has_image") or comment.get("has_video") or comment.get("has_image")
                    # 扁平化输出：每行代表一个评论（包括子评论）
                    result = [
                        keyword, 
                        thread.get("content"), 
                        comment.get("content"), 
                        comment.get("comment_level", 1),  # 评论层级
                        thread.get("url"), 
                        1 if has_media else 0
                    ]
                    results[keyword].append(result)
        return result_keys, results


data_manager = DataManager()
