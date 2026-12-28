"""12/24 資管科主任資料更正 (依資管科官網首頁 im.ukn.edu.tw 聯絡人)：
0037 周建羽 講師兼資管科代理主任、分機 280；0038 嚴竹華 副教授 (拿掉兼科主任)；程式備援資料、地圖資料一致"""
import importlib.util
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from test_migration_0029 import Conn  # 用 sqlite 模擬 MariaDB 的連線


def load(filename):
    spec = importlib.util.spec_from_file_location(filename[:4], os.path.join(ROOT, "db_migrations", filename))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def make_db():
    conn = Conn()
    conn.db.execute("CREATE TABLE teacher_directory (id INTEGER PRIMARY KEY, name TEXT, title TEXT, ext TEXT, "
                    "pending_action TEXT, updated_at TEXT)")
    conn.db.execute("CREATE TABLE faculty_profiles (id INTEGER PRIMARY KEY, name TEXT, title TEXT, research_summary TEXT)")
    conn.db.executemany("INSERT INTO teacher_directory VALUES (?,?,?,?,?,NULL)", [
        (2, "周建羽", "講師兼科副主任", "分機 283", None),
        (4, "嚴竹華", "副教授兼科主任", "分機 286", None),
        (9, "周建羽", "講師兼科副主任", "分機 283", "update")])  # 有人送出修改在等審核：不動
    conn.db.executemany("INSERT INTO faculty_profiles VALUES (?,?,?,?)", [
        (2, "周建羽", "講師兼科副主任", "國立臺中科技大學資訊管理碩士，現任資管科副主任，專長於大數據分析。"),
        (4, "嚴竹華", "副教授兼科主任", "中原大學企業管理研究所碩士，現任資管科主任，專長於企業管理。")])
    return conn


def rows(conn, sql):
    return conn.db.execute(sql).fetchall()


def test_0037_chou_acting_chair_ext_280():
    conn = make_db()
    m = load("0037_im_acting_chair_chou.py")
    m.run(conn)
    assert rows(conn, "SELECT id, title, ext FROM teacher_directory WHERE name='周建羽' ORDER BY id") == [
        (2, "講師兼資管科代理主任", "分機 280"), (9, "講師兼科副主任", "分機 283")]
    assert rows(conn, "SELECT title, research_summary FROM faculty_profiles WHERE id=2")[0] == (
        "講師兼資管科代理主任", "國立臺中科技大學資訊管理碩士，現任資管科代理主任，專長於大數據分析。")
    before = rows(conn, "SELECT * FROM teacher_directory") + rows(conn, "SELECT * FROM faculty_profiles")
    m.run(conn)  # 重跑不會再變
    assert rows(conn, "SELECT * FROM teacher_directory") + rows(conn, "SELECT * FROM faculty_profiles") == before


def test_chou_consistent_in_code_and_map():
    import faculty
    from campus import facilities
    import build_official_map as b
    prof = next(p for p in faculty.DEMO_PROFILES if p["name"] == "周建羽")
    assert prof["title"] == "講師兼資管科代理主任" and "副主任" not in prof["research_summary"]
    office = next(t for t in facilities.TEACHER_OFFICES if t["name"] == "周建羽")
    assert office["title"] == "講師兼資管科代理主任" and office["ext"] == "分機 280"
    for path in ("campus/official_map.json", "db_migrations/data/0006_official_campus_map.json"):
        data = json.load(open(os.path.join(ROOT, path), encoding="utf-8"))
        t = next(x for x in data["teachers"] if x["name"] == "周建羽")
        assert t["ext"] == "分機 280" and t["title"] == "代理主任", path
        assert b.apply_official_site_fixes(data) == 0  # 重新從試算表產生也一樣
    sql = open(os.path.join(ROOT, "smart_ukn.sql"), encoding="utf-8").read()
    assert "'周建羽', '講師兼科副主任'" not in sql and "'周建羽', '講師兼資管科代理主任'" in sql


def test_0038_yan_title_associate_professor():
    conn = make_db()
    m = load("0038_im_yan_title.py")
    m.run(conn)
    assert rows(conn, "SELECT title, ext FROM teacher_directory WHERE id=4")[0] == ("副教授", "分機 286")
    assert rows(conn, "SELECT title, research_summary FROM faculty_profiles WHERE id=4")[0] == (
        "副教授", "中原大學企業管理研究所碩士，專長於企業管理。")
    before = rows(conn, "SELECT * FROM faculty_profiles")
    m.run(conn)
    assert rows(conn, "SELECT * FROM faculty_profiles") == before


def test_yan_consistent_in_code():
    import faculty
    from campus import facilities
    prof = next(p for p in faculty.DEMO_PROFILES if p["name"] == "嚴竹華")
    assert prof["title"] == "副教授" and "主任" not in prof["research_summary"]
    office = next(t for t in facilities.TEACHER_OFFICES if t["name"] == "嚴竹華")
    assert office["title"] == "副教授" and office["ext"] == "分機 286"  # 280 是周建羽代理主任的分機
    sql = open(os.path.join(ROOT, "smart_ukn.sql"), encoding="utf-8").read()
    assert "副教授兼科主任', '資訊管理科" not in sql


def test_directory_chair_is_chou_after_yan_change(client):
    # 嚴竹華不再兼科主任 → 申辦流程的科主任關卡依職稱找到代理主任周建羽
    import applications
    with client.application.test_request_context():
        assert applications.dept_chair_profile("資訊管理科（五專）")["name"] == "周建羽"
        app = applications.get_application(1)  # 王小明，資訊管理科
        assert applications.named_signer(app, {"name": "科主任簽核", "role": "老師"}) == "周建羽"
