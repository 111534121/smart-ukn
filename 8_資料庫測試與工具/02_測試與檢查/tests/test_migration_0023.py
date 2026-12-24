"""db_migrations/0023 與 tools/build_official_map.py：校園地圖 rev176 (蓋欣玉、李惠澄、李威侃、確認過的不再標待核對)"""
import importlib.util
import json
import os
import sqlite3
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))


class Conn:
    """sqlite 包成 %s 參數 (跟 mysql-connector 一樣)；SHOW TABLES 換成 sqlite_master"""
    def __init__(self):
        self.db = sqlite3.connect(":memory:")

    def cursor(self):
        db = self.db

        class Cur:
            rowcount = 0
            _rows = []

            def execute(self, sql, params=()):
                if sql.startswith("SHOW TABLES LIKE"):
                    name = sql.split("'")[1]
                    self._rows = db.execute("SELECT name FROM sqlite_master WHERE name = ?", (name,)).fetchall()
                    return
                c = db.execute(sql.replace("%s", "?").replace("NOW()", "'2026-12-22'"), params)  # 固定日期
                self.rowcount = c.rowcount
                self._rows = c.fetchall()

            def fetchone(self):
                return self._rows[0] if self._rows else None

            def close(self):
                pass
        return Cur()

    def commit(self):
        self.db.commit()

    def rollback(self):
        self.db.rollback()


def load_migration():
    spec = importlib.util.spec_from_file_location("m0023", os.path.join(ROOT, "db_migrations", "0023_campus_map_rev176.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def make_table(conn):
    conn.db.execute("""CREATE TABLE teacher_directory (id INTEGER PRIMARY KEY, name TEXT, title TEXT, dept TEXT, unit TEXT,
        office TEXT, building TEXT, floor INTEGER, ext TEXT, email TEXT, office_hours TEXT, photo_url TEXT,
        is_published INTEGER, status TEXT, pending_action TEXT, submitted_by TEXT, created_at TEXT, updated_at TEXT)""")
    rows = [(1, "蓋欣玉", "C502 視光科教師研究室", "C", 5, None),
            (2, "李惠瀅", "A605 應用外語科主任室", "A", 6, None),
            (3, "楊景琦", "C501 資管科教師研究室", "C", 5, None)]
    conn.db.executemany("INSERT INTO teacher_directory (id, name, office, building, floor, pending_action) VALUES (?,?,?,?,?,?)", rows)


def rows(conn):
    return {r[0]: r[1:] for r in conn.db.execute("SELECT name, building, floor, office, ext FROM teacher_directory")}


def test_moves_and_adds_and_rerun_is_noop():
    m = load_migration()
    conn = Conn()
    make_table(conn)
    m.run(conn)
    m.run(conn)
    got = rows(conn)
    assert got["蓋欣玉"][:3] == ("E", 3, "視光科教師研究室")
    assert got["李惠瀅"][:3] == ("A", None, "應用外語科主任室（待核對）")
    assert got["楊景琦"][:3] == ("C", 5, "C501 資管科教師研究室")
    assert got["李威侃"] == ("A", 6, "A605 通識中心教研室（華語中心）", "分機 592")
    assert conn.db.execute("SELECT COUNT(*) FROM teacher_directory WHERE name = '李威侃'").fetchone()[0] == 1


def test_edited_or_pending_rows_are_left_alone():
    m = load_migration()
    conn = Conn()
    make_table(conn)
    conn.db.execute("UPDATE teacher_directory SET office = '後台改過' WHERE name = '蓋欣玉'")
    conn.db.execute("UPDATE teacher_directory SET pending_action = '修改' WHERE name = '李惠瀅'")
    m.run(conn)
    got = rows(conn)
    assert got["蓋欣玉"][:3] == ("C", 5, "後台改過")
    assert got["李惠瀅"][:3] == ("A", 6, "A605 應用外語科主任室")


def test_official_map_matches_spreadsheet_fixes():
    with open(os.path.join(ROOT, "campus", "official_map.json"), encoding="utf-8") as f:
        data = json.load(f)
    t = {x["name"]: x for x in data["teachers"]}
    assert (t["蓋欣玉"]["building"], t["蓋欣玉"]["floor"]) == ("E", 3)
    assert t["李惠瀅"]["floor"] is None and "待核對" in t["李惠瀅"]["office"]  # 12/22 依官網改成李惠瀅
    for name in ("楊景琦", "溫華昇", "潘素卿", "徐偉鈞", "張振華", "王毓祥", "許存惠", "薛惠琪", "李威侃"):
        assert t[name]["uncertain"] is False, name
    a605 = [r for r in data["rooms"] if r["code"] == "A605"]
    assert a605 and "曾瑞好" in a605[0]["note"] and "李威侃" in a605[0]["note"]


def test_uncertain_rule():
    from build_official_map import uncertain
    assert uncertain("位置待核對")
    assert uncertain("樓層依代碼推斷")
    assert not uncertain("12/21 行政單位分機表確認在 C507；樓層依代碼推斷")
    assert not uncertain("12/21 依行政單位分機表：A605 教研室；樓層依代碼推斷")
    assert not uncertain("")


def test_map_offices_get_a605_once(monkeypatch):
    from campus import facilities
    cfg = facilities._default_map_config()
    cfg["data_version"] = facilities.MAP_DATA_VERSION
    cfg["offices"] = [o for o in cfg["offices"] if o["id"] != 29]

    class FakeStore:
        def section(self, name, factory):
            return cfg

        def save(self):
            pass
    monkeypatch.setattr(facilities, "store", FakeStore())
    got = [o for o in facilities.load_offices() if o["id"] == 29]
    assert got and got[0]["location"] == "行政大樓 6 樓 A605" and "曾瑞好" in got[0]["phone"]
    # 後台刪掉之後不會再補回來
    cfg["offices"] = [o for o in cfg["offices"] if o["id"] != 29]
    assert not [o for o in facilities.load_offices() if o["id"] == 29]
