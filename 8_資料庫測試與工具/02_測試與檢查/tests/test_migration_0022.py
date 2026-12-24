"""db_migrations/0022：學生輔導中心分機，只改舊寫法"""
import importlib.util
import os
import sqlite3

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Conn:
    """sqlite 包成 %s 參數 (跟 mysql-connector 一樣)"""
    def __init__(self):
        self.db = sqlite3.connect(":memory:")

    def cursor(self):
        db = self.db

        class Cur:
            rowcount = 0

            def execute(self, sql, params=()):
                self.rowcount = db.execute(sql.replace("%s", "?"), params).rowcount

            def close(self):
                pass
        return Cur()

    def commit(self):
        self.db.commit()

    def rollback(self):
        self.db.rollback()


def test_only_old_phone_is_updated_and_rerun_is_noop():
    spec = importlib.util.spec_from_file_location("m0022", os.path.join(ROOT, "db_migrations", "0022_counseling_center_phone.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    conn = Conn()
    conn.db.execute("CREATE TABLE checklist_items (item_id INTEGER, contact_phone TEXT)")
    conn.db.executemany("INSERT INTO checklist_items VALUES (?, ?)", [(1, m.OLD), (2, "後台改過的電話"), (3, m.OLD)])
    m.run(conn)
    m.run(conn)
    assert [r[0] for r in conn.db.execute("SELECT contact_phone FROM checklist_items ORDER BY item_id")] == [m.NEW, "後台改過的電話", m.NEW]
