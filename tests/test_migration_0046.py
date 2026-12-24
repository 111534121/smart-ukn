"""db_migrations/0046：leave_requests 加事後補請原因欄位，可重跑、原資料不動"""
import importlib.util
import os

from test_migration_0029 import ROOT, Conn


def test_adds_the_column_once():
    spec = importlib.util.spec_from_file_location("m0046", os.path.join(ROOT, "db_migrations", "0046_leave_backfill_reason.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    conn = Conn()
    m.run(conn)  # 沒有表也不會壞
    conn.db.execute("CREATE TABLE leave_requests (id INTEGER, reason TEXT)")
    conn.db.execute("INSERT INTO leave_requests VALUES (1, '發燒')")
    m.run(conn)
    m.run(conn)
    assert conn.db.execute("SELECT id, reason, backfill_reason FROM leave_requests").fetchall() == [(1, "發燒", None)]
