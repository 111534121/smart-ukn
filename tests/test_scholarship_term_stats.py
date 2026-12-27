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
    assert s == {"term": "114-2", "avg": 74.0, "credits": 5, "fails": 1, "demerits": 1, "no_credit": 0}


def _profile(gpa=None):
    return {"grade_level": 4, "dept_id": "CS", "gpa": gpa, "conduct_score": 86.0, "identity_type": None,
            "term_stats": {"term": "114-2", "avg": 74.0, "credits": 5, "fails": 1, "demerits": 0}}


def test_school_average_judged_not_gpa():
    """12/27 (0049)：學校成績是百分制，條件比前一學期學業平均、修習學分、記過處分；不比 GPA"""
    sch = {"id": 1, "name": "校內學業優秀獎學金", "min_avg": 80, "min_credits": 12, "no_demerit_required": 1, "deadline": None}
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


def test_search_line_shows_average_and_old_rules(client, login):
    """〔待確認〕寫出學期平均；畫面不出現 GPA；件數一致、隱私說明在最後 (舊規則)"""
    login("student1")
    card = client.post("/api/assistant/ask", json={"question": "獎學金"}).get_json()["card"]
    assert "GPA" not in str(card)
    waiting = [x for x in card["lines"] if x.startswith("〔待確認〕")]
    assert any("學業標準依承辦單位公告" in x and "學期平均" in x for x in waiting)
    nums = {k: int(v) for v, k in re.findall(r"(\d+) 項(確定符合|要先確認|差一點)", card["first"])}
    tags = {"確定符合": "〔符合〕", "要先確認": "〔待確認〕", "差一點": "〔差一點〕"}
    rest = re.search(r"其餘 (\d+) 項", "".join(card["lines"]))
    assert sum(nums.get(k, 0) - sum(x.startswith(t) for x in card["lines"]) for k, t in tags.items()) == (int(rest.group(1)) if rest else 0)
    ident = re.search(r"另外 (\d+) 項要符合特定身分", card["first"])
    if ident:
        assert sum(x.startswith("〔看身分〕") and not x.startswith("〔看身分〕的項目") for x in card["lines"]) == int(ident.group(1))
        assert card["lines"][-1].startswith("〔看身分〕的項目為了保護隱私")
    # 「獎助學金」頁 (/api/scholarships/match) 是同一份結果：待確認的件數一樣
    match = client.get("/api/scholarships/match").get_json()
    assert nums.get("要先確認", 0) == len([r for r in match["confirm"] if not r["identity_based"]])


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
