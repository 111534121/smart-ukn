"""12/27 獎學金比對補齊系統算得出來的數字：前一學期 (不含暑修) 學業平均依學分加權、修習學分、不及格、記過以上處分；
GPA 不自行換算 (學校沒有公開百分制換 GPA 對照表)，只附學期平均當參考；「依排名核發」寫學期平均、排名以學校公告為準。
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


def test_gpa_not_converted_but_average_shown():
    sch = {"id": 1, "name": "書卷獎", "min_gpa": 3.5, "deadline": None, "description": "依排名核發"}
    r = app_module.evaluate_scholarship(sch, _profile(), ("114-2", 1), {}, TODAY, False)
    gpa = next(c for c in r["self_checks"] if c["item"] == "GPA")
    assert "不換算" in gpa["reason"] and gpa["ref"].startswith("你 114-2 學期平均 74 分")
    assert r["notes"] == ["114-2 學期平均 74 分，排名請以學校公告為準"]
    assert r["status"] == "要確認"
    # 家長看不到數字
    p = app_module.evaluate_scholarship(sch, _profile(), ("114-2", 1), {}, TODAY, True)
    assert "ref" not in next(c for c in p["self_checks"] if c["item"] == "GPA")
    assert p["notes"] == ["排名請以學校公告為準"]


def test_stored_gpa_still_judged():
    sch = {"id": 1, "name": "成績獎學金", "min_gpa": 3.0, "deadline": None}
    r = app_module.evaluate_scholarship(sch, _profile(3.35), ("114-2", 0), {}, TODAY, False)
    assert r["status"] == "確定符合" and not r["self_checks"]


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


def test_search_line_shows_average_and_old_rules(client, login, monkeypatch):
    """GPA 查不到的學生：〔待確認〕寫出學期平均；件數一致、隱私說明在最後 (舊規則)"""
    real = app_module.load_scholarship_profile

    def no_gpa(sid, today):
        p = real(sid, today)
        return p and {**p, "gpa": None}
    monkeypatch.setattr(app_module, "load_scholarship_profile", no_gpa)
    login("student1")
    card = client.post("/api/assistant/ask", json={"question": "獎學金"}).get_json()["card"]
    waiting = [x for x in card["lines"] if x.startswith("〔待確認〕")]
    assert waiting and all("不換算" in x for x in waiting if "GPA" in x)
    assert any("學期平均" in x for x in waiting)
    nums = {k: int(v) for v, k in re.findall(r"(\d+) 項(確定符合|要先確認|差一點)", card["first"])}
    tags = {"確定符合": "〔符合〕", "要先確認": "〔待確認〕", "差一點": "〔差一點〕"}
    rest = re.search(r"其餘 (\d+) 項", "".join(card["lines"]))
    assert sum(nums.get(k, 0) - sum(x.startswith(t) for x in card["lines"]) for k, t in tags.items()) == (int(rest.group(1)) if rest else 0)
    ident = re.search(r"另外 (\d+) 項要符合特定身分", card["first"])
    if ident:
        assert sum(x.startswith("〔看身分〕") and x.endswith("身分才能申請") for x in card["lines"]) == int(ident.group(1))
        assert card["lines"][-1].startswith("〔看身分〕的項目為了保護隱私")
    # 「獎助學金」頁 (/api/scholarships/match) 是同一份結果：待確認的件數一樣
    match = client.get("/api/scholarships/match").get_json()
    assert nums.get("要先確認", 0) == len([r for r in match["confirm"] if not r["identity_based"]])
