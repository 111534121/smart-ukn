"""db_migrations/0028：把 0027 改回來，資五忠導師是「彭賓鈺」；跑完 0027 再跑 0028 要回到原樣"""
import importlib.util
import os
import sqlite3
import threading

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Conn:
    def __init__(self):
        self.db = sqlite3.connect(":memory:")

    def cursor(self):
        db = self.db

        class Cur:
            rowcount = 0
            _rows = []

            def execute(self, sql, params=()):
                if sql.startswith("SHOW TABLES LIKE"):
                    self._rows = db.execute("SELECT name FROM sqlite_master WHERE name = ?", (sql.split("'")[1],)).fetchall()
                    return
                if sql.startswith("SHOW COLUMNS FROM"):
                    table, col = sql.split("`")[1], sql.split("'")[1]
                    self._rows = [r for r in db.execute(f"PRAGMA table_info({table})").fetchall() if r[1] == col]
                    return
                c = db.execute(sql.replace("%s", "?"), params)
                self.rowcount = c.rowcount

            def fetchone(self):
                return self._rows[0] if self._rows else None
        return Cur()

    def commit(self):
        self.db.commit()


class FakeStore:
    def __init__(self, data):
        self.data, self.lock, self.saved = data, threading.Lock(), 0

    def save(self):
        self.saved += 1


def load(name, fname):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, "db_migrations", fname))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_0028_restores_original_name_after_0027():
    m27 = load("m0027", "0027_rename_peng_shangyu.py")
    m28 = load("m0028", "0028_restore_peng_binyu.py")
    conn = Conn()
    conn.db.execute("CREATE TABLE users (user_id INTEGER, username TEXT, full_name TEXT)")
    conn.db.execute("INSERT INTO users VALUES (6, 'teacher1', '彭賓鈺 老師'), (7, 'x', '彭賞鈺的助理')")
    conn.db.execute("CREATE TABLE class_schedule (id INTEGER, teacher TEXT)")
    conn.db.execute("INSERT INTO class_schedule VALUES (1, '彭賓鈺')")
    data = {"im_project_teams": [{"advisor": "彭賓鈺", "reviews": [{"by": "彭賓鈺 老師", "comment": "彭賞鈺老師說要改"}]}]}
    store = FakeStore(data)
    m27.run(conn, store)
    assert conn.db.execute("SELECT full_name FROM users WHERE user_id = 6").fetchone() == ("彭賞鈺 老師",)
    m28.run(conn, store)
    assert conn.db.execute("SELECT full_name FROM users ORDER BY user_id").fetchall() == [("彭賓鈺 老師",), ("彭賞鈺的助理",)]
    assert conn.db.execute("SELECT teacher FROM class_schedule").fetchone() == ("彭賓鈺",)
    team = store.data["im_project_teams"][0]
    assert team["advisor"] == "彭賓鈺" and team["reviews"][0]["by"] == "彭賓鈺 老師"
    assert team["reviews"][0]["comment"] == "彭賞鈺老師說要改"  # 句子裡的不動
    saved = store.saved
    m28.run(conn, store)
    assert store.saved == saved
    # 0027 模組本身沒被 0028 改到 (重新載入仍是 彭賓鈺→彭賞鈺)
    assert load("m0027b", "0027_rename_peng_shangyu.py").NEW == "彭賞鈺"
