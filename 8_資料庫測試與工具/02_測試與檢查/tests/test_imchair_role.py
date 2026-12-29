"""imchair 的角色不能被開網站的 schema 補齊清掉 (12/27：admin_db 每次開網站用固定清單 MODIFY role，
把 0040 加的「資管科主任」拿掉，MariaDB 把 imchair 的角色改成空白，科主任複審簽不了)"""
import re

import admin_db
from test_demo_accounts import Conn, load, user

BASE = "enum('學生','家長','教職員','老師','管理員','系統管理員','行政人員','內容管理人員','處室承辦','科助','住宿管理員','訪客')"


class FakeMySQL:
    """admin_db.init_mysql_schema 用的連線：記下所有 SQL，role 欄位型別可指定"""

    def __init__(self, role_type):
        self.role_type, self.sqls = role_type, []

    def cursor(self, dictionary=False):
        outer = self

        class Cur:
            def execute(self, sql, params=()):
                outer.sqls.append(" ".join(sql.split()))
                if sql.strip().startswith("SHOW COLUMNS FROM users"):
                    self._rows = [{"Field": f, "Type": t} for f, t in (
                        ("role", outer.role_type), ("office", "varchar(100)"), ("permissions", "varchar(255)"),
                        ("is_active", "tinyint(1)"), ("default_password", "varchar(50)"))]
                else:
                    self._rows = []

            def fetchall(self):
                return self._rows

            def fetchone(self):
                return self._rows[0] if self._rows else None

            def close(self):
                pass
        return Cur()

    def commit(self):
        pass

    def close(self):
        pass


def role_alters(monkeypatch, role_type):
    fake = FakeMySQL(role_type)
    monkeypatch.setattr(admin_db, "_get_mysql_conn", lambda: fake)
    admin_db.init_mysql_schema()
    return [s for s in fake.sqls if "MODIFY COLUMN role" in s]


def test_startup_keeps_existing_role_options(monkeypatch):
    with_chair = BASE[:-1] + ",'資管科主任')"
    assert role_alters(monkeypatch, with_chair) == []  # 已經都有：不改，「資管科主任」保留


def test_startup_only_adds_missing_options(monkeypatch):
    alters = role_alters(monkeypatch, "enum('學生','家長','自訂角色')")
    assert len(alters) == 1
    options = re.findall(r"'([^']*)'", alters[0])
    assert options[:3] == ["學生", "家長", "自訂角色"]  # 原本的照順序留著
    assert "資管科主任" in options and "住宿管理員" in options


class ConnWithTables(Conn):
    """test_demo_accounts 的 Conn 再多認得 SHOW TABLES LIKE"""

    def cursor(self):
        inner, db = super().cursor(), self.db

        class Cur:
            def execute(self, sql, params=()):
                if sql.startswith("SHOW TABLES LIKE"):
                    self._rows = db.execute("SELECT name FROM sqlite_master WHERE name = ?", (sql.split("'")[1],)).fetchall()
                    self.rowcount = 0
                    return
                inner.execute(sql, params)
                self._rows, self.rowcount = inner._rows, inner.rowcount

            def fetchone(self):
                return self._rows[0] if self._rows else None
        return Cur()


def test_0048_restores_blank_imchair_role_once():
    conn = ConnWithTables()
    conn.db.execute("INSERT INTO users (username, password_hash, role, full_name) VALUES ('imchair', 'scrypt:設好的', '', '周建羽')")
    conn.db.execute("INSERT INTO users (username, password_hash, role, full_name) VALUES ('other', 'x', '', '別人')")
    m = load("0048_restore_imchair_role.py")
    m.run(conn)
    m.run(conn)
    chair = user(conn, "imchair")
    assert chair["role"] == "資管科主任" and chair["password_hash"] == "scrypt:設好的"  # 密碼不動
    assert user(conn, "other")["role"] == ""  # 只動 imchair
    assert "'資管科主任'" in conn.role_type and conn.alters == 1
