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
        self.role_type = "enum('學生','家長','教職員','老師','管理員','系統管理員','行政人員','內容管理人員','處室承辦','科助','住宿管理員','訪客')"
        self.alters = 0

    def cursor(self):
        db, conn = self.db, self

        class Cur:
            rowcount = 0
            _rows = []

            def execute(self, sql, params=()):
                if sql.startswith("SHOW COLUMNS FROM `users` LIKE 'role'"):  # sqlite 沒有 enum：用 role_type 模擬
                    self._rows = [("role", conn.role_type)]
                    return
                if sql.startswith("ALTER TABLE `users` MODIFY `role`"):
                    conn.role_type = sql.split("`role` ", 1)[1].removesuffix(" NOT NULL")
                    conn.alters += 1
                    return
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


def test_0040_imchair_role_and_account():
    conn = Conn()
    m = load("0040_demo_imchair.py")
    m.run(conn)
    assert "'資管科主任'" in conn.role_type and "'訪客'" in conn.role_type and conn.alters == 1
    u = user(conn, "imchair")
    assert u["role"] == "資管科主任" and u["full_name"] == "周建羽" and u["student_id"] is None
    assert u["password_hash"].startswith("!")  # 還沒設密碼
    assert conn.db.execute("SELECT COUNT(*) FROM demo_accounts WHERE username = 'imchair'").fetchone()[0] == 1
    m.run(conn)  # 重跑：不再改 enum、不重建帳號
    assert conn.alters == 1 and conn.db.execute("SELECT COUNT(*) FROM users WHERE username = 'imchair'").fetchone()[0] == 1


def test_enum_with():
    m = load("0040_demo_imchair.py")
    assert m.enum_with("enum('學生','家長')", "資管科主任") == "enum('學生','家長','資管科主任')"
    assert m.enum_with("enum('學生','資管科主任')", "資管科主任") is None
    assert m.enum_with("", "資管科主任") is None


def test_imchair_not_a_teacher_so_office_still_signs_chair_stage(monkeypatch):
    """imchair 角色不是「老師」：app._teacher_username 只找角色「老師」，所以線上申辦的科主任關卡照舊由科辦代簽"""
    import app as app_module
    seen = []

    def fake_rows(sql, params=()):
        seen.append(sql)
        rows = [{"username": "imchair", "role": "資管科主任", "full_name": "周建羽"}]
        return [r for r in rows if "role = '老師'" not in sql or r["role"] == "老師"]
    monkeypatch.setattr(app_module, "fetch_db_rows", fake_rows)
    assert app_module._teacher_username("周建羽") is None
    assert seen and "role = '老師'" in seen[0]


def test_remove_tool_removes_imchair_too():
    conn = Conn()
    load("0039_demo_parent_111534130.py").run(conn)
    load("0040_demo_imchair.py").run(conn)
    remove_demo_identity.main(conn)
    assert user(conn, "imchair") is None and user(conn, "p111534130") is None
