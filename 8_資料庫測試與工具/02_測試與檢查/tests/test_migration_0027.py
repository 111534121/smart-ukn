"""db_migrations/0027：資五忠導師姓名「彭賓鈺」→「彭賞鈺」，只改名字、只換整格相同的值"""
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


def load():
    spec = importlib.util.spec_from_file_location("m0027", os.path.join(ROOT, "db_migrations", "0027_rename_peng_shangyu.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_renames_only_exact_names_and_is_idempotent():
    m, conn = load(), Conn()
    conn.db.execute("CREATE TABLE users (user_id INTEGER, username TEXT, full_name TEXT, advised_class TEXT)")
    conn.db.execute("INSERT INTO users VALUES (6, 'teacher1', '彭賓鈺 老師', '資管五忠'), (7, 'x', '彭賓鈺的助理', '')")
    conn.db.execute("CREATE TABLE class_schedule (id INTEGER, teacher TEXT, classroom TEXT)")
    conn.db.execute("INSERT INTO class_schedule VALUES (1, '彭賓鈺', 'C4070')")
    conn.db.execute("CREATE TABLE audit_logs (log_id INTEGER, changed_by TEXT)")
    conn.db.execute("INSERT INTO audit_logs VALUES (1, '彭賓鈺 老師')")
    store = FakeStore({"im_project_teams": [{"advisor": "彭賓鈺", "reviews": [{"by": "彭賓鈺 老師", "comment": "彭賓鈺老師說要改"}]}],
                       "other": {"note": "跟彭賓鈺約時間"}})
    m.run(conn, store)
    assert conn.db.execute("SELECT full_name, advised_class FROM users ORDER BY user_id").fetchall() == [
        ("彭賞鈺 老師", "資管五忠"), ("彭賓鈺的助理", "")]
    assert conn.db.execute("SELECT teacher, classroom FROM class_schedule").fetchone() == ("彭賞鈺", "C4070")
    assert conn.db.execute("SELECT changed_by FROM audit_logs").fetchone() == ("彭賓鈺 老師",)   # 操作紀錄保留原樣
    team = store.data["im_project_teams"][0]
    assert team["advisor"] == "彭賞鈺" and team["reviews"][0]["by"] == "彭賞鈺 老師"
    assert team["reviews"][0]["comment"] == "彭賓鈺老師說要改" and store.data["other"]["note"] == "跟彭賓鈺約時間"  # 句子裡的不動
    saved = store.saved
    m.run(conn, store)
    assert store.saved == saved  # 重跑沒有東西要改，不再存檔
    assert conn.db.execute("SELECT full_name FROM users WHERE user_id = 6").fetchone() == ("彭賞鈺 老師",)
