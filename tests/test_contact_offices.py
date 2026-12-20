"""12/20 使用者確認：每種獎學金的承辦單位、資管科分機 282／283 的用途、280 不出現在頁尾與回答卡"""
import importlib.util
import os

import pytest

import app as app_module
from assistant.answer_card import drop_280
from campus import facilities, official_map, scholarship_offices as so

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def ask(client, q):
    return client.post("/api/assistant/ask", json={"question": q}).get_json()["card"]


@pytest.mark.parametrize("name,office", [
    ("冠淳獎助學金", "學務處課外活動組"), ("學業成績優良獎學金", "學務處暨通識中心"), ("學生運動競賽獎勵要點", "體育室"),
    ("國際交流獎學金", "外語中心"), ("競賽達人競賽獎學金", "資管科科助"), ("職場實習獎學金", "企業管理科"),
    ("清寒僑生助學金", "學務處生活輔導組"), ("研究所優秀僑生獎學金", "學務處生活輔導組")])
def test_office_follows_the_sheet(name, office):
    assert so.office_of(name)["office"] == office


def test_general_and_department_defaults():
    assert so.office_of("清寒助學金")["office"] == so.office_of("")["office"] == "學務處課外活動組"
    assert so.office_of("資訊管理科專題研究獎學金", "CS")["office"] == "資管科科助"
    assert so.office_of("護理科實習獎學金", ["NUR"])["office"] == "護理科"


def test_life_office_only_handles_overseas_students():
    assert all("僑生" in r["name"] for r in so.SHEET if r["office"] == "學務處生活輔導組")
    for s in app_module.DEMO_SCHOLARSHIPS:
        assert "生活輔導" not in str(app_module.scholarship_apply_info(s, ["成績單"]))
    from campus import services
    assert "生輔" not in str(services.SCHOLARSHIPS)


@pytest.mark.parametrize("q,office,phone", [
    ("獎學金", "學務處課外活動組", "420"), ("獎學金找誰", "學務處課外活動組", "420"),
    ("冠淳獎助學金怎麼申請", "學務處課外活動組", "420"), ("僑生獎學金找誰", "學務處生活輔導組", "464"),
    ("競賽達人競賽獎學金找誰", "資管科科助", "283"), ("國際交流獎學金找誰", "外語中心", "561"),
    ("書卷獎找誰", "學務處課外活動組", "420"),
    ("實習志願怎麼申請", "資管科科助", "283"), ("專題表單下載", "資管科科助", "283"),
    ("LINE 綁定找誰", "資訊管理科", "282"), ("資管科電話", "資訊管理科", "282")])
def test_answer_card_contact(client, q, office, phone):
    card = ask(client, q)
    assert card["contact"]["office"] == office and phone in card["contact"]["phone"]
    assert "280" not in card["contact"]["phone"]


def test_named_scholarship_is_not_answered_with_the_general_list(client):
    card = ask(client, "冠淳獎助學金要準備什麼")
    assert "冠淳" in card["first"] and "申請書" in card["first"]


def test_drop_280():
    assert drop_280("分機 280, 283") == "分機 283"
    assert drop_280("分機 280 / 289") == "分機 289"
    assert drop_280("分機 281 / 280") == "分機 281"
    assert drop_280("分機 280") == "分機 282"
    assert drop_280("每年 280 人") == "每年 280 人"


def test_280_is_not_in_public_office_lists():
    for text in (str(app_module.CAMPUS_CONTACT_DIRECTORY), str(facilities.OFFICES), str(official_map.OFFICE_LOCATIONS)):
        assert "280" not in text
    for page in ("index.html", "admin.html", "staff-admin.html", "privacy.html", "accessibility.html"):
        html = open(os.path.join(ROOT, "static", page), encoding="utf-8").read()
        assert "分機 280" not in html and "轉 280" not in html


def test_saved_map_phone_is_updated_but_edited_one_is_kept(client):
    from campus.common import store
    facilities.load_offices()
    row = next(o for o in store.data["campus_map_config"]["offices"] if o["id"] == 11)
    row["phone"] = "分機 280, 283"
    assert "282" in next(o for o in facilities.load_offices() if o["id"] == 11)["phone"]
    row["phone"] = "分機 999"
    assert next(o for o in facilities.load_offices() if o["id"] == 11)["phone"] == "分機 999"


def test_old_stamp_still_verifies_after_office_change():
    import scholarship_apply as sa
    app = {"id": 1, "student_id": "S112001", "scholarship_id": 1, "scholarship_name": "清寒助學金", "files": []}
    old = sa.make_stamp(app, "承辦", "2026-12-01 10:00", "學務處生活輔導組")
    assert sa.make_stamp(app, old["by"], old["at"], old["office"])["code"] == old["code"]
    assert sa.make_stamp(app, "承辦", "2026-12-20 10:00")["office"] == "學務處課外活動組"


def test_migration_only_touches_old_values():
    spec = importlib.util.spec_from_file_location("m16", os.path.join(ROOT, "db_migrations", "0016_contact_offices.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    sqls = []

    class Cur:
        rowcount = 0

        def execute(self, sql, *a):
            sqls.append(sql)

    class Conn:
        committed = False

        def cursor(self):
            return Cur()

        def commit(self):
            self.committed = True

    conn = Conn()
    m.run(conn)
    assert conn.committed and len(sqls) == 4
    assert all(s.startswith("UPDATE") and " WHERE " in s for s in sqls)
