"""db_migrations/0030：徐鵬翔位置改成行政大樓 6F 研究發展處 (研究室位置待核對)；地圖資料一致"""
import importlib.util
import json
import os

from test_migration_0029 import ROOT, Conn


def load():
    spec = importlib.util.spec_from_file_location("m0030", os.path.join(ROOT, "db_migrations", "0030_hsu_research_office.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_moves_only_the_0029_row_once():
    conn = Conn()
    conn.db.execute("CREATE TABLE teacher_directory (id INTEGER, name TEXT, unit TEXT, office TEXT, building TEXT, floor INTEGER, "
                    "pending_action TEXT, updated_at TEXT)")
    conn.db.execute("INSERT INTO teacher_directory VALUES (1, '徐鵬翔', '研發處', '研發處（待核對）', 'A', NULL, NULL, ''),"
                    "(2, '徐鵬翔', '企管科', 'C6100 企管科教師研究室', 'C', 6, NULL, '')")
    m = load()
    m.run(conn)
    m.run(conn)
    rows = conn.db.execute("SELECT id, unit, office, building, floor FROM teacher_directory ORDER BY id").fetchall()
    assert rows == [(1, "研究發展處", "研究發展處（研究室位置待核對）", "A", 6),
                    (2, "企管科", "C6100 企管科教師研究室", "C", 6)]  # 後台改過的不動
    assert len("研究發展處（研究室位置待核對）") <= 20  # teacher_directory.office 是 varchar(20)


def test_map_files_have_new_location():
    for path in ("campus/official_map.json", "db_migrations/data/0006_official_campus_map.json"):
        t = next(x for x in json.load(open(os.path.join(ROOT, path), encoding="utf-8"))["teachers"] if x["name"] == "徐鵬翔")
        assert (t["building"], t["floor"], t["office"]) == ("A", 6, "研究發展處（研究室位置待核對）")
