"""12/29 報告用示範帳號 (db_migrations/0039 起記在 demo_accounts 表)，報告後 tools/remove_demo_identity.py 一併移除"""
import importlib.util
import os
import re
import sqlite3
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import remove_demo_identity  # noqa: E402


def load(filename):
    spec = importlib.util.spec_from_file_location("m" + filename[:4], os.path.join(ROOT, "db_migrations", filename))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def to_sqlite(sql):
    sql = sql.replace("%s", "?").replace("INSERT IGNORE", "INSERT OR IGNORE")
    sql = re.sub(r"\)\s*ENGINE=.*$", ")", sql.strip(), flags=re.S)  # 拿掉 MariaDB 的表格選項
    sql = re.sub(r"COMMENT '[^']*'", "", sql)
    return sql.replace("current_timestamp()", "CURRENT_TIMESTAMP")


class Conn:
    """用 sqlite 模擬 MariaDB 連線 (migration 用 conn.cursor()、工具用 fetch_db_rows / db_execute)"""

    def __init__(self):
        self.db = sqlite3.connect(":memory:")
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys = ON")
        self.db.execute("CREATE TABLE students (student_id TEXT PRIMARY KEY)")
        self.db.execute("CREATE TABLE users (user_id INTEGER PRIMARY KEY, username TEXT UNIQUE, password_hash TEXT, role TEXT, "
                        "student_id TEXT, full_name TEXT, permissions TEXT, is_active INTEGER DEFAULT 1, default_password TEXT)")
        self.db.execute("INSERT INTO students VALUES ('111534130')")

    def cursor(self):
        db = self.db

        class Cur:
            rowcount = 0
            _rows = []

            def execute(self, sql, params=()):
                c = db.execute(to_sqlite(sql), params)
                self.rowcount = c.rowcount
                self._rows = c.fetchall() if sql.lstrip().upper().startswith("SELECT") else []

            def fetchone(self):
                return self._rows[0] if self._rows else None
        return Cur()

    def commit(self):
        self.db.commit()

    # tools/remove_demo_identity.py 用的介面 (同 app.fetch_db_rows / app.db_execute)
    def fetch_db_rows(self, sql, params=()):
        try:
            return [dict(r) for r in self.db.execute(to_sqlite(sql), params).fetchall()]
        except sqlite3.OperationalError:
            return None  # 沒有這張表

    def db_execute(self, sql, params=()):
        c = self.db.execute(to_sqlite(sql), params)
        self.db.commit()
        return {"rowcount": c.rowcount}


def user(conn, username):
    r = conn.db.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    return dict(r) if r else None


def test_0039_creates_demo_parent_without_password():
    conn = Conn()
    m = load("0039_demo_parent_111534130.py")
    m.run(conn)
    p = user(conn, "p111534130")
    assert p["role"] == "家長" and p["student_id"] == "111534130" and "示範" in p["full_name"]
    # 還沒設密碼：不是雜湊、不是數字，登入頁只收數字密碼 → 任何密碼都登不進去
    assert p["password_hash"].startswith("!") and not p["password_hash"].startswith(("scrypt:", "pbkdf2:"))
    assert not re.fullmatch(r"[0-9]+", p["password_hash"]) and p["default_password"] == ""
    note = conn.db.execute("SELECT note FROM demo_accounts WHERE username = 'p111534130'").fetchone()["note"]
    assert "示範資料" in note and "remove_demo_identity" in note


def test_0039_rerun_keeps_password_set_later():
    conn = Conn()
    m = load("0039_demo_parent_111534130.py")
    m.run(conn)
    conn.db.execute("UPDATE users SET password_hash = 'scrypt:設好的' WHERE username = 'p111534130'")
    m.run(conn)
    assert user(conn, "p111534130")["password_hash"] == "scrypt:設好的"
    assert conn.db.execute("SELECT COUNT(*) FROM users WHERE username = 'p111534130'").fetchone()[0] == 1


def test_0039_skips_when_student_missing():
    conn = Conn()
    conn.db.execute("DELETE FROM students")
    load("0039_demo_parent_111534130.py").run(conn)
    assert user(conn, "p111534130") is None


def test_remove_tool_deletes_demo_accounts_only():
    conn = Conn()
    conn.db.execute("INSERT INTO users (username, role, full_name) VALUES ('parent1', '家長', '真的家長')")
    load("0039_demo_parent_111534130.py").run(conn)
    remove_demo_identity.main(conn)
    assert user(conn, "p111534130") is None
    assert user(conn, "parent1") is not None  # 不是示範帳號的不動
    assert conn.db.execute("SELECT COUNT(*) FROM demo_accounts").fetchone()[0] == 0


def test_remove_tool_deactivates_when_still_referenced():
    conn = Conn()
    load("0039_demo_parent_111534130.py").run(conn)
    conn.db.execute("CREATE TABLE logs (id INTEGER PRIMARY KEY, username TEXT REFERENCES users(username))")
    conn.db.execute("INSERT INTO logs (username) VALUES ('p111534130')")
    remove_demo_identity.main(conn)
    assert user(conn, "p111534130")["is_active"] == 0  # 刪不掉就停用，一樣登不進去


def test_remove_tool_without_tables():
    conn = Conn()
    assert remove_demo_identity.main(conn) == 0
