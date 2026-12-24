"""12/20 使用者確認：每種獎學金的承辦單位、資管科分機 282／283 的用途；12/22 起 280 照官網顯示 (不再藏)"""
import importlib.util
import os

import pytest

import app as app_module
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


def test_named_scholarship_is_not_answered_with_the_general_list(client):
    card = ask(client, "冠淳獎助學金要準備什麼")
    assert "冠淳" in card["first"] and "申請書" in card["first"]


def test_280_is_no_longer_hidden():
    """12/22 拿掉「280 不放回答卡」的規則：益西曲珍照官網 280 / 289，回答卡、名錄、地圖一致"""
    import assistant.answer_card as ac
    assert not hasattr(ac, "drop_280")
    yi = next(t for t in official_map.load()["teachers"] if t["name"] == "益西曲珍")
    assert yi["ext"] == "分機 280 / 289"
    card = {"first": "益西曲珍老師分機 280 / 289", "lines": ["分機 280 / 289"], "actions": [], "contact": {"phone": "分機 280 / 289"}}
    out = ac._finish(card, type("Ctx", (), {"deps": None, "group": None})(), 1, [])
    assert out["first"].endswith("280 / 289") and out["lines"] == ["分機 280 / 289"] and out["contact"]["phone"] == "分機 280 / 289"
    # 資管科辦公室 (科辦) 本身的電話還是 282
    assert next(o for o in facilities.OFFICES if o["id"] == 11)["phone"] == "分機 282"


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
    old = sa.make_stamp(app, "承辦", "2026-12-01 10:00", "學務處生活輔導組")  # 固定日期
    assert sa.make_stamp(app, old["by"], old["at"], old["office"])["code"] == old["code"]
    assert sa.make_stamp(app, "承辦", "2026-12-20 10:00")["office"] == "學務處課外活動組"  # 固定日期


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


def test_teacher_place_card_shows_full_extension(client):
    """12/22：回答卡照官網顯示老師分機，280 不再藏 (益西曲珍 280 / 289)；徐鵬翔在行政大樓 6 樓研究發展處"""
    card = ask(client, "益西曲珍在哪")
    assert "C501" in card["first"] and "分機 280 / 289" in card["first"]
    card = ask(client, "徐鵬翔在哪")
    assert "行政大樓 6 樓 研究發展處" in card["first"] and "分機 273 / 107" in card["first"]


def test_im_assistant_ext_283_confirmed(client):
    # 12/24 資管科官網首頁聯絡人：資管科助理蘇渝婷分機 283 → 不再標「待核對」
    assert so.IM_ASSISTANT["phone"] == "02-2632-1181 分機 283"
    card = ask(client, "實習志願怎麼申請")
    assert "283" in card["contact"]["phone"] and "待核對" not in card["contact"]["phone"]
