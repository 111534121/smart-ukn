"""db_migrations/0029：依官網師資頁修正姓名、徐鵬翔科系、周建羽／益西曲珍分機、資管科申辦電話回科辦 282；地圖資料一致"""
import importlib.util
import json
import os
import sqlite3
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))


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
                c = db.execute(sql.replace("%s", "?").replace("NOW()", "'2026-12-22'"), params)  # 固定日期
                self.rowcount = c.rowcount
                self._rows = c.fetchall() if sql.lstrip().upper().startswith("SELECT") else []

            def fetchone(self):
                return self._rows[0] if self._rows else None

            def fetchall(self):
                return list(self._rows)
        return Cur()

    def commit(self):
        self.db.commit()


def load():
    spec = importlib.util.spec_from_file_location("m0029", os.path.join(ROOT, "db_migrations", "0029_official_faculty_fix_1222.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def make_db():
    conn = Conn()
    conn.db.execute("CREATE TABLE teacher_directory (id INTEGER PRIMARY KEY, name TEXT, title TEXT, dept TEXT, unit TEXT, office TEXT, "
                    "building TEXT, floor INTEGER, ext TEXT, email TEXT, office_hours TEXT, photo_url TEXT, is_published INTEGER, "
                    "status TEXT, submitted_by TEXT, pending_action TEXT, created_at TEXT, updated_at TEXT)")
    for row in [(1, "周建羽", "分機 280", None), (2, "益西曲珍", "分機 289", None), (3, "王詩鳳", "分機 582", None),
                (4, "梁可蕙", "分機 236", "修改"), (5, "李惠瀅", "分機 560 / 595", None), (6, "楊景琦", "分機 289", None)]:
        conn.db.execute("INSERT INTO teacher_directory (id, name, ext, pending_action) VALUES (?,?,?,?)", row)
    conn.db.execute("CREATE TABLE checklist_items (item_id INTEGER, office_location TEXT, contact_phone TEXT)")
    conn.db.execute("INSERT INTO checklist_items VALUES (1, '第一教學大樓 3 樓 資管科辦公室（科辦）', '02-2632-1181 分機 283'),"
                    "(2, '第一教學大樓 3 樓 資管科辦公室（科辦）', '02-2632-1181 分機 999'), (3, '行政大樓 2 樓 教務處', '02-2632-1181 分機 283')")
    return conn


def test_fixes_names_ext_hsu_and_im_phone_once():
    m, conn = load(), make_db()
    m.run(conn)
    td = {r[0]: r[1:] for r in conn.db.execute("SELECT id, name, ext, dept, title FROM teacher_directory")}
    assert td[1][:2] == ("周建羽", "分機 283") and td[2][:2] == ("益西曲珍", "分機 280 / 289")
    assert td[3][0] == "王詩嵐"
    assert td[4][0] == "梁可蕙"            # 有人送出修改在等審核：不動
    assert td[5][0] == "李惠瀅" and td[6][1] == "分機 289"  # 別人的同分機不動
    hsu = [r for r in td.values() if r[0] == "徐鵬翔"]
    assert hsu == [("徐鵬翔", "分機 273 / 107", "企業管理學系", "副教授兼研發長")]
    phones = conn.db.execute("SELECT item_id, contact_phone FROM checklist_items ORDER BY item_id").fetchall()
    assert phones == [(1, "02-2632-1181 分機 282"), (2, "02-2632-1181 分機 999"), (3, "02-2632-1181 分機 283")]
    before = conn.db.execute("SELECT * FROM teacher_directory ORDER BY id").fetchall()
    m.run(conn)  # 重跑不再變、也不會多一位徐鵬翔
    assert conn.db.execute("SELECT * FROM teacher_directory ORDER BY id").fetchall() == before


def test_existing_hsu_in_long_term_care_moves_to_business_but_admin_edit_kept():
    m, conn = load(), make_db()
    conn.db.execute("INSERT INTO teacher_directory (id, name, dept, title, ext) VALUES (7, '徐鵬翔', '長期照護學系', '教師', '分機 690')")
    conn.db.execute("INSERT INTO teacher_directory (id, name, dept, title, ext) VALUES (8, '徐鵬翔', '數位影視動畫科', '教師', '')")
    m.run(conn)
    got = dict((r[0], r[1:]) for r in conn.db.execute("SELECT id, dept, title, ext FROM teacher_directory WHERE name = '徐鵬翔'"))
    assert got == {7: ("企業管理學系", "副教授兼研發長", "分機 273 / 107"), 8: ("數位影視動畫科", "教師", "")}


def test_map_files_match_official_site():
    import build_official_map as b
    from campus import official_map
    for path in ("campus/official_map.json", "db_migrations/data/0006_official_campus_map.json"):
        data = json.load(open(os.path.join(ROOT, path), encoding="utf-8"))
        t = {x["name"]: x for x in data["teachers"]}
        for old in ("李惠澄", "王詩鳳", "梁可蕙", "彭賞鈺"):
            assert old not in t, (path, old)
        assert {"李惠瀅", "王詩嵐", "梁可憲", "彭賓鈺"} <= set(t)
        assert t["周建羽"]["ext"] == "分機 280" and t["益西曲珍"]["ext"] == "分機 280 / 289"
        assert t["徐鵬翔"]["dept"] == "企業管理學系" and t["徐鵬翔"]["ext"] == "分機 273 / 107"
        assert b.apply_official_site_fixes(data) == 0  # 已經套過
    assert official_map.office_location("資訊管理科")[1] == "02-2632-1181 分機 282"
