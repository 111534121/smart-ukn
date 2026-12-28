"""db_migrations/0026：0024 改錯的資管科申辦電話改回科助分機 283 (12/20 規則：一般聯絡 282；實習、表單送件、科內獎學金 283)"""
import importlib.util
import os
import sqlite3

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
                c = db.execute(sql.replace("%s", "?"), params)
                self.rowcount = c.rowcount

            def fetchone(self):
                return self._rows[0] if self._rows else None
        return Cur()

    def commit(self):
        self.db.commit()


def load():
    spec = importlib.util.spec_from_file_location("m0026", os.path.join(ROOT, "db_migrations", "0026_im_flows_ext_283.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_reverts_only_0024_values_and_is_idempotent():
    m, conn = load(), Conn()
    conn.db.execute("CREATE TABLE checklist_items (item_id INTEGER PRIMARY KEY, office_location TEXT, contact_phone TEXT)")
    loc = "第一教學大樓 3 樓 資管科辦公室（科辦）"
    conn.db.executemany("INSERT INTO checklist_items VALUES (?,?,?)", [
        (1, loc, "02-2632-1181 分機 282"),
        (2, loc, "02-2632-1181 分機 289"),            # 後台改過：不動
        (3, "行政大樓 2 樓 教務處", "02-2632-1181 分機 282"),  # 別的處室：不動
    ])
    m.run(conn)
    rows = dict(conn.db.execute("SELECT item_id, contact_phone FROM checklist_items").fetchall())
    assert rows == {1: "02-2632-1181 分機 283", 2: "02-2632-1181 分機 289", 3: "02-2632-1181 分機 282"}
    m.run(conn)
    assert dict(conn.db.execute("SELECT item_id, contact_phone FROM checklist_items").fetchall()) == rows


def test_no_table_is_fine():
    load().run(Conn())
