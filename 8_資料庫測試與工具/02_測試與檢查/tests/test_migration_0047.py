"""db_migrations/0047：全新安裝 (smart_ukn.sql + 更新檔) 少的請假簽核欄位、忘記密碼表補齊；可重跑、原資料不動

12/27 組員實測全新安裝：沒跑 init_db.py 的人首頁、老師提醒、請假審核、行事曆都 500 (Unknown column 'approval_stage')。
"""
import importlib.util
import os
import re

from test_migration_0029 import ROOT, Conn


def load():
    spec = importlib.util.spec_from_file_location("m0047", os.path.join(ROOT, "db_migrations", "0047_fresh_install_missing_schema.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_adds_missing_columns_and_table_once():
    m = load()
    # SQLite 測不了 MySQL 的 COMMENT／ENGINE，換成同欄位的簡化版，測的是「缺才補、可重跑、原資料不動」
    m.LEAVE_COLUMNS = (("approval_stage", "INTEGER NOT NULL DEFAULT 1"), ("stage_history", "TEXT DEFAULT NULL"))
    m.RESET_TABLE = "CREATE TABLE IF NOT EXISTS password_reset_requests (request_id INTEGER PRIMARY KEY, account TEXT NOT NULL)"
    conn = Conn()
    m.run(conn)  # 什麼表都沒有也不會壞，也不會先建忘記密碼表 (要等 users 表)
    assert conn.db.execute("SELECT name FROM sqlite_master WHERE name='password_reset_requests'").fetchone() is None
    conn.db.execute("CREATE TABLE users (user_id INTEGER PRIMARY KEY)")
    conn.db.execute("CREATE TABLE leave_requests (id INTEGER, reason TEXT)")
    conn.db.execute("INSERT INTO leave_requests VALUES (1, '發燒')")
    m.run(conn)
    m.run(conn)
    assert conn.db.execute("SELECT id, reason, approval_stage, stage_history FROM leave_requests").fetchall() == [(1, "發燒", 1, None)]
    assert conn.db.execute("SELECT name FROM sqlite_master WHERE name='password_reset_requests'").fetchone()


def test_definitions_match_init_db_and_fresh_sql():
    """更新檔、init_db.py、smart_ukn.sql 三邊的定義要一樣，全新安裝一開始就有"""
    m = load()
    init_db = open(os.path.join(ROOT, "init_db.py"), encoding="utf-8").read()
    sql = open(os.path.join(ROOT, "smart_ukn.sql"), encoding="utf-8").read()
    leave = re.search(r"CREATE TABLE `leave_requests` \((.*?)\) ENGINE", sql, re.S).group(1)
    for column, definition in m.LEAVE_COLUMNS:
        assert f'("{column}", "{definition}")' in init_db
        assert f"`{column}` {definition}" in leave
    reset = re.search(r"CREATE TABLE IF NOT EXISTS `password_reset_requests` \((.*?)\) ENGINE", sql, re.S)
    assert reset, "smart_ukn.sql 要有 password_reset_requests"
    for column in ("request_id", "account", "matched_user_id", "status", "ip_address", "created_at", "resolved_at", "resolved_by"):
        assert f"`{column}`" in reset.group(1)
