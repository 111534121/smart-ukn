"""db_migrations/0024 與校園地圖 12/22 現場照片更新：
行政大樓、第一教學大樓 6 層；C6100 企管科三位老師；護理科 A503~A506「待核對」；資管科辦公室改 3 樓 (分機 282)"""
import importlib.util
import json
import os
import sqlite3
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from campus import facilities, official_map  # noqa: E402


class Conn:
    """sqlite 包成 mysql-connector 的樣子：%s 參數、cursor(dictionary=True)、SHOW TABLES LIKE"""
    def __init__(self):
        self.db = sqlite3.connect(":memory:")
        self.db.row_factory = sqlite3.Row

    def cursor(self, dictionary=False):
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
                self._rows = [dict(r) for r in c.fetchall()]

            def fetchone(self):
                return self._rows[0] if self._rows else None

            def fetchall(self):
                return self._rows
        return Cur()

    def commit(self):
        self.db.commit()


def load_migration():
    spec = importlib.util.spec_from_file_location("m0024", os.path.join(ROOT, "db_migrations", "0024_campus_map_1222.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def make_db():
    conn = Conn()
    conn.db.execute("""CREATE TABLE teacher_directory (id INTEGER PRIMARY KEY, name TEXT, office TEXT, building TEXT,
        floor INTEGER, pending_action TEXT, updated_at TEXT)""")
    conn.db.executemany("INSERT INTO teacher_directory VALUES (?,?,?,?,?,?,NULL)", [
        (1, "連章宸", "C6100 企管科教師研究室", "CIH", None, None),
        (2, "王凱立", "A503 護理科教師研究室", "A", 5, None),
        (3, "周建羽", "C2100 資管科辦公室", "C", 2, None),
        (4, "朱緯國", "C2100 資管科辦公室", "C", 2, "update"),   # 老師送出還在等審核：不動
        (5, "董俊平", "A504 護理科教師研究室", "A", 4, None),   # 後台改過 (不是舊值)：不動
    ])
    conn.db.execute("CREATE TABLE checklist_items (id INTEGER PRIMARY KEY, office_location TEXT, contact_phone TEXT)")
    conn.db.executemany("INSERT INTO checklist_items VALUES (?,?,?)", [
        (1, "第一教學大樓 2 樓 C2100 資管科辦公室", "02-2632-1181 分機 283"),
        (2, "行政大樓 2 樓 教務處", "02-2632-1181 分機 283"),
    ])
    return conn


def rows(conn, sql):
    return [dict(r) for r in conn.db.execute(sql).fetchall()]


def test_migration_moves_only_old_values_and_is_idempotent():
    conn, m = make_db(), load_migration()
    m.run(conn)
    t = {r["id"]: r for r in rows(conn, "SELECT * FROM teacher_directory")}
    assert (t[1]["building"], t[1]["floor"], t[1]["office"]) == ("C", 6, "C6100 企管科教師研究室")
    assert t[2]["floor"] is None and t[2]["office"].endswith("（待核對）")  # 護理科研究室：沒刪，放「樓層待確認」
    assert (t[3]["floor"], t[3]["office"]) == (3, "資管科辦公室（科辦）")
    assert t[4]["office"] == "C2100 資管科辦公室"
    assert (t[5]["floor"], t[5]["office"]) == (4, "A504 護理科教師研究室")
    c = {r["id"]: r for r in rows(conn, "SELECT * FROM checklist_items")}
    assert c[1] == {"id": 1, "office_location": "第一教學大樓 3 樓 資管科辦公室（科辦）", "contact_phone": "02-2632-1181 分機 282"}
    assert c[2]["contact_phone"] == "02-2632-1181 分機 283"  # 別的處室不動
    before = rows(conn, "SELECT * FROM teacher_directory") + rows(conn, "SELECT * FROM checklist_items")
    m.run(conn)
    assert rows(conn, "SELECT * FROM teacher_directory") + rows(conn, "SELECT * FROM checklist_items") == before


def test_migration_data_matches_official_map():
    moves = {x["name"]: x for x in load_migration().load_moves()}
    official = {t["name"]: t for t in official_map.load()["teachers"]}
    for name in ("連章宸", "胡珮高", "杜崇勇"):
        assert moves[name]["new"] == {"building": "C", "floor": 6, "office": "C6100 企管科教師研究室"}
        assert official[name]["floor"] == 6
    for name, m in moves.items():  # 0024 的資料寫試算表舊名 (李惠澄、梁可蕙)，12/22 地圖改成官網寫法；同一人比對
        hit = official.get(name) or official_map.find_official(name, list(official.values()))
        assert m["new"]["office"] == hit["office"]


def test_buildings_six_floors_and_spaces():
    b = official_map.load()["buildings"]
    assert b["A"]["floors"] == 6 and b["C"]["floors"] == 6
    code_floors = {x["code"]: x["floors"] for x in facilities.CAMPUS_BUILDINGS}
    assert code_floors["A"] == 6 and code_floors["C"] == 6
    spaces = facilities.map_spaces(facilities.OFFICES, facilities.ROOMS)
    on = lambda code, f: [s for s in spaces if s["building"] == code and s["floor"] == f]  # noqa: E731
    c6 = on("C", 6)
    assert any(s["name"] == "教室" and s["code"].split("/") == ["C6010", "C6020", "C6030", "C6070", "C6080",
                                                               "C6090", "C6100", "C6110", "C6120"] for s in c6)
    a6 = " ".join(s["code"] + s["name"] for s in on("A", 6))
    for word in ("研究發展處", "A602/A603教師研究室", "A606佩普洛會談室", "A608資源教室", "A610原住民族學生資源中心"):
        assert word in a6
    # 12/24：A609 國際暨兩岸事務處列在處室 (有分機)，空間清單不重複列
    assert "國際暨兩岸事務處" not in a6
    assert any(o["name"] == "國際暨兩岸事務處" and o["floor"] == 6 for o in facilities.OFFICES)
    a5 = " ".join(s["code"] + s["name"] for s in on("A", 5))
    assert "校長室" in a5 and "副校長室" in a5 and "A500/A501/A502教室" in a5


def test_im_office_on_third_floor_ext_282():
    im = next(o for o in facilities.OFFICES if o["id"] == 11)
    assert (im["name"], im["location"], im["phone"]) == ("資管科辦公室（科辦）", "第一教學大樓 3 樓", "分機 282")
    for r in facilities.ROOMS:
        assert "C2100" not in json.dumps(r, ensure_ascii=False)
    where, phone = official_map.office_location("資訊管理科")
    assert "3 樓" in where and phone.endswith("分機 282")  # 12/22 官網：申辦項目統一打科辦 282 (283 是周建羽主任個人分機)


def test_store_upgrade_1222_only_old_values():
    cfg = {"buildings": [{"code": "C", "floors": 5, "desc": "x"}],
           "rooms": [{"room_id": "C3080", "apply_at": "第一教學大樓 2 樓 C2100 資管科辦公室"},
                     {"room_id": "C4040", "apply_at": "管理員自己改過"}],
           "offices": [{"id": 11, "name": "資管科辦公室", "location": "第一教學大樓 2 樓 C2100", "phone": "分機 280, 283"}]}
    facilities._apply_fixes_1222(cfg)
    rooms = {r["room_id"]: r for r in cfg["rooms"]}
    assert rooms["C3080"]["apply_at"] == "第一教學大樓 3 樓 資管科辦公室（科辦）"
    assert rooms["C4040"]["apply_at"] == "管理員自己改過"
    assert cfg["offices"][0]["location"] == "第一教學大樓 3 樓"


def test_smart_search_im_office_answer():
    """12/22 交辦：智慧搜尋問「資管科辦公室在哪」要回答：第一教學大樓 3 樓，分機 282"""
    import app
    card = app.app.test_client().post("/api/assistant/ask", json={"question": "資管科辦公室在哪"}).get_json()["card"]
    assert "第一教學大樓 3 樓" in card["first"] and "分機 282" in card["first"] and "C2100" not in card["first"]
