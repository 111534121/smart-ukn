"""12/27 獎學金比對補齊系統算得出來的數字：前一學期 (不含暑修) 學業平均依學分加權、修習學分、不及格、記過以上處分；
12/27 (0049) 起不比 GPA (學校成績是百分制)：條件照學校寫法比學業平均、修習學分、記過；學校沒寫分數的依承辦單位公告，附學期平均當參考。
智慧搜尋和「獎助學金」頁用同一份比對結果，舊規則 (件數一致、隱私說明在最後) 也一起檢查。"""
import re
from datetime import date

import pytest

import app as app_module
from campus import services

TODAY = date(2026, 12, 27)  # 115-1
COURSES = [{"course_id": "A", "credits": 3}, {"course_id": "B", "credits": 2}, {"course_id": "CR101", "credits": 0},
           {"course_id": "S", "credits": 3}]
RECORDS = [
    {"course_id": "A", "semester": "114-1", "score": 60.0, "is_passed": 1},
    {"course_id": "A", "semester": "114-2", "score": 90.0, "is_passed": 1},
    {"course_id": "B", "semester": "114-2", "score": 50.0, "is_passed": 0},
    {"course_id": "CR101", "semester": "114-2", "score": 85.0, "is_passed": 1},   # 操行 0 學分，不算進學業平均
    {"course_id": "S", "semester": "114-5", "score": 0.0, "is_passed": 0},        # 暑修，不是「前一學期」
    {"course_id": "A", "semester": "115-1", "score": 99.0, "is_passed": 1},       # 本學期還沒結束
]


@pytest.fixture()
def fake_grades(monkeypatch):
    monkeypatch.setattr(app_module, "load_student_credits", lambda sid: [dict(r) for r in RECORDS])
    monkeypatch.setattr(app_module, "load_course_map", lambda: COURSES)
    monkeypatch.setattr(app_module, "_demerits_in", lambda sid, term: 1 if term == "114-2" else 0)


def test_previous_term_skips_summer_and_current():
    assert app_module.previous_term(RECORDS, TODAY) == "114-2"
    assert app_module.previous_term([r for r in RECORDS if r["semester"] != "114-2"], TODAY) == "114-1"
    assert app_module.previous_term([{"semester": "114-5"}], TODAY) is None


def test_term_stats_weighted_average(fake_grades):
    s = app_module.scholarship_term_stats("X", TODAY)
    # (90×3 + 50×2) / 5 = 74.0；CR101 (0 學分) 和暑修不算
    assert {k: s[k] for k in ("term", "avg", "credits", "fails", "demerits", "no_credit")} == \
        {"term": "114-2", "avg": 74.0, "credits": 5, "fails": 1, "demerits": 1, "no_credit": 0}
    # 114 學年 (114-1＋114-2)：操行用 CR101 的學期操行成績 (114-2 85 分)；不及格 1 科 (B)，暑修 114-5 不算
    assert (s["year"], s["year_conduct"], s["year_conduct_source"], s["year_fails"]) == ("114", 85.0, "學期操行成績", 1)


def _profile(gpa=None):
    return {"grade_level": 4, "dept_id": "CS", "gpa": gpa, "conduct_score": 86.0, "identity_type": None,
            "term_stats": {"term": "114-2", "avg": 74.0, "credits": 5, "fails": 1, "demerits": 0}}


def test_school_average_judged_not_gpa():
    """12/27 (0049)：學校成績是百分制，條件比前一學期學業平均、修習學分、記過處分；不比 GPA"""
    sch = {"id": 1, "name": "測試獎學金", "min_avg": 80, "min_credits": 12, "no_demerit_required": 1, "deadline": None}
    r = app_module.evaluate_scholarship(sch, _profile(3.9), ("114-2", 1), {}, TODAY, False)
    assert r["status"] == "不符合" and "GPA" not in str(r)
    assert "前一學期學業平均需 80 分以上，你 114-2 學期 74 分，還差 6 分" in r["missing"]
    assert any("修 5 學分，還差 7 學分" in m for m in r["missing"])
    assert next(c for c in r["checks"] if c["item"] == "記過處分")["passed"]
    # 家長看不到數字
    p = app_module.evaluate_scholarship(sch, _profile(), ("114-2", 1), {}, TODAY, True)
    assert not any(re.search(r"\d", m) for m in p["missing"])


def test_stored_gpa_ignored():
    """學生資料裡的示範 GPA 不再拿來比，條件只寫 min_gpa 的不會被判斷"""
    sch = {"id": 1, "name": "舊條件", "min_gpa": 3.0, "deadline": None}
    r = app_module.evaluate_scholarship(sch, _profile(2.0), ("114-2", 0), {}, TODAY, False)
    assert r["status"] == "確定符合" and not r["checks"] and "GPA" not in str(r)


def test_unnumbered_standard_needs_confirmation_with_reference():
    """學校只寫「學業成績達一定標準」：依承辦單位公告、附公告連結，歸在要確認，附學期平均當參考"""
    sch = {"id": 9, "name": "學海飛颺（出國研修）", "academic_note": "學業標準依承辦單位公告", "deadline": None,
           "announcement_url": "https://sa.ukn.edu.tw/p/412-1003-4377.php?Lang=zh-tw"}
    r = app_module.evaluate_scholarship(sch, _profile(), ("114-2", 1), {}, TODAY, False)
    c = r["self_checks"][0]
    assert r["status"] == "要確認" and c["short"] == "學業標準依承辦單位公告" and c["url"].startswith("https://sa.ukn.edu.tw")
    assert c["ref"].startswith("114-2 學期平均 74 分")
    assert "ref" not in app_module.evaluate_scholarship(sch, _profile(), ("114-2", 1), {}, TODAY, True)["self_checks"][0]


def test_private_self_checks_like_identity():
    """清寒助學金：平均 60 分系統判斷；家庭年所得、沒領其他政府助學金學生自己勾，比照身分別 (家長看不到)"""
    sch = {"id": 2, "name": "清寒助學金", "min_avg": 60, "deadline": None, "self_check_private": 1,
           "self_check_items": "家庭年所得 70 萬元以下｜本學期未領取其他政府助學金"}
    r = app_module.evaluate_scholarship(sch, _profile(), ("114-2", 1), {}, TODAY, False)
    assert r["status"] == "要確認" and r["identity_based"]
    assert [c["item"] for c in r["self_checks"]] == ["家庭年所得 70 萬元以下", "本學期未領取其他政府助學金"]
    p = app_module.evaluate_scholarship(sch, _profile(), ("114-2", 1), {}, TODAY, True)
    assert all("只有學生本人看得到" in c["reason"] for c in p["self_checks"])


def test_catalog_uses_same_numbers(monkeypatch):
    monkeypatch.setattr(services.deps, "scholarship_term_stats",
                        lambda sid: {"term": "114-2", "avg": 74.0, "credits": 5, "fails": 1, "demerits": 0}, raising=False)
    a = services.auto_answers("X")
    assert (a["avg"], a["term"], a["avg_80"], a["avg_60"]) == (74.0, "114-2", False, True)
    assert a["no_warning"] is False and a["no_demerit"] is True and a["credits_12"] is False
    monkeypatch.setattr(services.deps, "scholarship_term_stats",
                        lambda sid: {"term": None, "avg": None, "credits": None, "fails": None, "demerits": None}, raising=False)
    a = services.auto_answers("X")
    assert a["no_warning"] is None and a["no_demerit"] is None and a["credits_12"] is None  # 查不到不當符合也不當不符合


def test_search_confirm_item_shows_average_and_link(client, login):
    """精簡版：待確認的學海飛颺一行寫「需確認學業標準」，點開有學期平均參考和學校公告連結；畫面不出現 GPA"""
    login("student1")
    card = client.post("/api/assistant/ask", json={"question": "獎學金"}).get_json()["card"]
    assert "GPA" not in str(card)
    confirm = next(g for g in card["groups"] if g["key"] == "confirm")
    item = next(x for x in confirm["items"] if x["full"] == "學海飛颺（出國研修）")
    assert item["name"] == "學海飛颺" and item["why"] == "需確認學業標準"
    assert any(d.startswith("參考：") and "學期平均" in d for d in item["details"])
    assert item["links"][0]["url"].startswith("https://")


def test_admin_form_fields_validated():
    """後台新增／修改獎助學金：學業平均 0～100、學分 1～40、自己勾選的條件最多 5 項；不再收 GPA"""
    clean = app_module._clean_scholarship_payload
    ok, err = clean({"name": "測試", "min_avg": "80", "min_credits": "12", "no_demerit_required": True,
                     "self_check_items": "家庭年所得 70 萬元以下\n本學期未領取其他政府助學金", "self_check_private": "on",
                     "academic_note": " 學業標準依承辦單位公告 ", "min_gpa": "3.5"})
    assert err is None and "min_gpa" not in ok
    assert (ok["min_avg"], ok["min_credits"], ok["no_demerit_required"], ok["self_check_private"]) == (80.0, 12, 1, 1)
    assert ok["self_check_items"] == "家庭年所得 70 萬元以下｜本學期未領取其他政府助學金"
    assert ok["academic_note"] == "學業標準依承辦單位公告"
    assert clean({"name": "測試", "min_avg": "120"})[1] == "前一學期學業平均須介於 0～100"
    assert "前一學期修習學分" in clean({"name": "測試", "min_credits": "0"})[1]
    assert "最多 5 項" in clean({"name": "測試", "self_check_items": "\n".join("abcdef")})[1]
    # 沒有自己勾選的條件時，隱私勾選不存
    assert clean({"name": "測試", "self_check_private": 1})[0]["self_check_private"] == 0


def test_conduct_award_follows_official_rule():
    """操行成績優良獎學金 (官網：各班操行成績前 3～5 名，沒有固定分數)：不再比操行 88，歸在要確認，附目前操行當參考"""
    sch = next(s for s in app_module.DEMO_SCHOLARSHIPS if s["id"] == 10)
    assert sch["name"] == "操行成績優良獎學金" and sch["min_conduct"] is None and not sch["no_fail_required"]
    r = app_module.evaluate_scholarship(sch, _profile(), ("114-2", 1), {}, TODAY, False)
    c = r["self_checks"][0]
    assert r["status"] == "要確認" and not r["near"] and c["item"] == "操行排名" and "排名請以學校公告為準" in c["short"]
    assert c["ref"] == "你目前操行成績 86 分（僅供參考）" and c["url"].endswith("615294833.docx")
    assert "ref" not in app_module.evaluate_scholarship(sch, _profile(), ("114-2", 1), {}, TODAY, True)["self_checks"][0]


def test_im_contest_follows_official_rule():
    """資管科專題競賽獎學金 (官網：本科在學學生參加資管科專題競賽並獲優勝)：沒有年級限制，限資管科，得獎由學生自己勾"""
    sch = next(s for s in app_module.DEMO_SCHOLARSHIPS if s["id"] == 5)
    assert sch["name"] == "資管科專題競賽獎學金" and sch["min_grade"] is None and sch["amount"] == 900
    r = app_module.evaluate_scholarship(sch, _profile(), ("114-2", 1), {"CS": "資訊管理科"}, TODAY, False)
    assert r["status"] == "要確認" and [c["item"] for c in r["checks"]] == ["科系"]
    assert r["self_checks"][0]["item"] == "參加資管科專題競賽並獲優勝（第一～三名或佳作）" and not r["identity_based"]
    nur = app_module.evaluate_scholarship(sch, {**_profile(), "dept_id": "NUR"}, ("114-2", 1), {}, TODAY, False)
    assert nur["status"] == "不符合"


@pytest.mark.parametrize("sch_id", [6, 8])
def test_no_source_rules_become_by_office(sch_id):
    """產學合作、護理科實習：沒有出處的操行分數、年級拿掉，改「條件依承辦單位公告」(要確認)；科系限制保留"""
    sch = next(s for s in app_module.DEMO_SCHOLARSHIPS if s["id"] == sch_id)
    assert sch["min_conduct"] is None and sch["min_grade"] is None and not sch["no_fail_required"]
    r = app_module.evaluate_scholarship(sch, {**_profile(), "dept_id": sch["departments"]}, ("114-2", 1), {}, TODAY, False)
    assert r["status"] == "要確認" and [c["item"] for c in r["checks"]] == ["科系"]
    assert r["self_checks"][0]["item"] == "申請條件" and r["self_checks"][0]["short"] == "條件依承辦單位公告"


def _year_profile(conduct=82.0, source="學期操行成績", fails=0, terms=("114-1", "114-2")):
    return {**_profile(), "term_stats": {"term": "114-2", "avg": 88.0, "credits": 9, "fails": 0, "demerits": 0, "year": "114",
                                         "year_terms": list(terms), "year_conduct": conduct, "year_conduct_source": source,
                                         "year_fails": fails}}


def test_academic_award_follows_official_rule():
    """學業成績優良獎學金 (官網原文)：班上學業平均前 3～5 名 → 要確認 (附學期平均)；
    學年上、下學期操行平均 80 分以上、所修科目全部及格由系統判斷；第 1 名 3,000 元為上限"""
    sch = next(s for s in app_module.DEMO_SCHOLARSHIPS if s["id"] == 1)
    assert sch["amount"] == 3000 and sch["min_avg"] is None and sch["min_credits"] is None and not sch["no_demerit_required"]
    r = app_module.evaluate_scholarship(sch, _year_profile(), ("114-2", 0), {}, TODAY, False)
    assert r["status"] == "要確認" and [(c["item"], c["passed"]) for c in r["checks"]] == [("學年操行平均", True), ("學年全部及格", True)]
    rank = r["self_checks"][0]
    assert rank["item"] == "學業排名" and "排名請以學校公告為準" in rank["short"] and rank["ref"].startswith("114-2 學期平均 88 分")
    bad = app_module.evaluate_scholarship(sch, _year_profile(conduct=75, fails=2), ("114-2", 0), {}, TODAY, False)
    assert bad["status"] == "不符合" and "學年上、下學期操行平均需 80 分以上，你 114 學年平均 75 分，還差 5 分" in bad["missing"]
    assert "需 114 學年所修科目全部及格，你有 2 科不及格" in bad["missing"]
    # 沒有學期操行成績：用學籍資料的操行成績，寫出來源
    src = app_module.evaluate_scholarship(sch, _year_profile(conduct=78, source="學籍資料"), ("114-2", 0), {}, TODAY, False)
    assert any("學籍資料，沒有分學期" in m for m in src["missing"])
    # 沒有成績紀錄：請自己勾選
    none = app_module.evaluate_scholarship(sch, _year_profile(conduct=None, terms=()), ("114-2", 0), {}, TODAY, False)
    assert [c["item"] for c in none["self_checks"]] == ["學年操行平均", "學年全部及格", "學業排名"]
    # 家長看不到數字
    p = app_module.evaluate_scholarship(sch, _year_profile(conduct=75, fails=2), ("114-2", 0), {}, TODAY, True)
    assert not any(re.search(r"\d", m) for m in p["missing"]) and "ref" not in p["self_checks"][0]


def test_catalog_academic_matches_match(monkeypatch):
    """「獎助學金」頁下方清單的學業成績優良跟資格比對同一套條件與數字"""
    item = services.SCHOLARSHIP_BY_ID["SCH01"]
    assert [c["text"] for c in item["criteria"]] == ["班上學業平均前 3～5 名（依班級人數），排名請以學校公告為準",
                                                      "學年上、下學期操行平均 80 分以上", "學年所修科目全部及格"]
    monkeypatch.setattr(services.deps, "scholarship_term_stats", lambda sid: {
        "term": "114-2", "avg": 88.0, "credits": 9, "fails": 0, "demerits": 0, "year": "114", "year_terms": ["114-1", "114-2"],
        "year_conduct": 80.0, "year_conduct_source": "學期操行成績", "year_fails": 2}, raising=False)
    a = services.auto_answers("X")
    assert a["year_conduct_80"] is True and a["year_all_pass"] is False


def test_saved_checks_follow_criterion_ids():
    """學生存的勾選依條件 id 對應：條件換過 (SCH01 照官網改)，舊的照順序勾選不會套到新條件上"""
    sch = services.SCHOLARSHIP_BY_ID["SCH01"]
    assert services._saved_checks(sch, [True, False, False]) == {}  # 舊條件 (平均 80…) 時存的
    assert services._saved_checks(sch, {"rank": True}) == {"rank": True}
    other = services.SCHOLARSHIP_BY_ID["SCH02"]
    assert services._saved_checks(other, [True, False, True]) == {"income": True, "avg": False, "other": True}
