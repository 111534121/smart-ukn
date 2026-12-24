"""12/17 老師意見：
- 推薦選課只放這學期 (PLAN_TERM 115-2 下學期) 有開的課：分上下學期的課 (英文、數學、程式設計…) 上學期那段不能選、不推薦
- 「一鍵選課」改名「推薦選課」；xx% = (已修 + 這學期可採計) ÷ 畢業學分
- 導師可以幫導師班學生跑推薦選課 (只看結果，不存)；別班、學生、家長不行
"""
import pytest

from campus import courses_ext
from campus.courses_ext import off_term_reason, term_half


@pytest.mark.parametrize("cid,name,ids,half", [
    ("EN101", "基礎英文(一)", (), 1),
    ("EN102", "基礎英文(二)", (), 2),
    ("CS401", "畢業專題研討(一)", (), 1),
    ("5341524B", "一年數學", (), 2),            # 學校正式課號：結尾 B 是下學期
    ("5341524", "一年數學", ("5341524B",), 1),  # 有 B 那段的才算上學期
    ("5341519", "一年英文", ("5341519B",), 1),
    ("5344356H", "響應式網頁設計", (), None),    # 一學期的選修：兩學期都可能開
    ("5341336", "生成式人工智慧之應用", (), None),
])
def test_term_half(cid, name, ids, half):
    assert term_half(cid, name, ids) == half


def test_off_term_reason_follows_plan_term(monkeypatch):
    monkeypatch.setattr(courses_ext, "PLAN_TERM", "115-2")
    assert "上學期才開" in off_term_reason(1) and off_term_reason(2) is None and off_term_reason(None) is None
    monkeypatch.setattr(courses_ext, "PLAN_TERM", "116-1")
    assert "下學期才開" in off_term_reason(2) and off_term_reason(1) is None


def offerings(client):
    return {o["offering_id"]: o for o in client.get("/api/campus/course-plan/offerings").get_json()["data"]}


def test_off_term_course_blocked_for_everyone_and_cannot_be_saved(client, login):
    anon = offerings(client)
    assert anon["CS401-A"]["off_term"] and anon["CS401-A"]["blocked"] == anon["CS401-A"]["off_term"]
    assert anon["EN102-A"]["blocked"] is None  # 英文(二) 下學期有開
    login("student1")
    off = offerings(client)
    assert "上學期才開" in off["CS401-A"]["blocked"]
    r = client.put("/api/campus/course-plan/mine", json={"offering_ids": ["EN102-A", "CS401-A"]})
    assert r.status_code == 400 and "上學期才開" in r.get_json()["message"]
    check = client.post("/api/campus/course-plan/check", json={"offering_ids": ["CS401-A"]}).get_json()
    assert any(i["type"] == "off_term" for i in check["issues"])


def test_recommend_never_includes_off_term_courses(client, login):
    login("student1")
    r = client.post("/api/campus/course-plan/recommend", json={"offering_ids": ["CS401-A", "EN102-A"]}).get_json()
    assert "CS401-A" not in r["offering_ids"]
    assert r["plan_term"] == "115-2"
    mine = client.get("/api/campus/course-plan/mine").get_json()
    assert "CS401-A" not in mine["effective_offering_ids"]  # 自動補必修也不補這學期沒開的


def test_percent_matches_formula(client, login):
    """畫面上的 xx%：以上推薦的課都修過後會達到的比例 = (已修 + 這學期可採計) ÷ 畢業學分"""
    login("student1")
    r = client.post("/api/campus/course-plan/recommend", json={"offering_ids": []}).get_json()
    gp = r["graduation_progress"]
    assert gp["percent"] == round(min(100, gp["projected"] / gp["threshold"] * 100), 1)
    c = client.post("/api/campus/course-plan/check", json={"offering_ids": r["offering_ids"]}).get_json()["credits"]
    assert c["progress_score"] == round(min(100, (c["earned"] + c["planned"]) / c["threshold"] * 100), 1)
    assert c["progress_score"] == gp["percent"]


def test_saved_off_term_course_not_on_home_timetable(client, login):
    from campus.common import store
    with store.lock:
        store.section("course_plans", dict)["S112001"] = {"offering_ids": ["CS401-A", "EN102-A"], "saved_at": "2026-12-17 10:00"}  # 固定日期
    rows = courses_ext.planned_schedule_rows("S112001")
    assert [r["course_name"] for r in rows] == ["英文(二)"]


def test_teacher_recommend_permissions(client, login):
    url = "/api/campus/course-plan/student/S112001/recommend"
    assert client.post(url, json={}).status_code == 401
    login("student1")
    assert client.post(url, json={}).status_code == 403
    login("parent1")
    assert client.post(url, json={}).status_code == 403
    login("teacher1")
    assert client.post("/api/campus/course-plan/student/NO_SUCH/recommend", json={}).status_code == 404
    assert client.post(url, json={"offering_ids": "CS102-A"}).status_code == 400  # 格式不對
    r = client.post(url, json={"offering_ids": []})
    assert r.status_code == 200
    body = r.get_json()
    assert "CS401-A" not in body["offering_ids"] and body["summary"]
    # 只看結果不存：學生的選課沒變
    login("student1")
    assert client.get("/api/campus/course-plan/mine").get_json()["offering_ids"] is None


def test_teacher_cannot_recommend_for_other_class(client, login, monkeypatch):
    from campus import common
    real = common.find_student
    monkeypatch.setattr(courses_ext, "find_student", lambda sid: {**real(sid), "class_name": "別班"} if real(sid) else None)
    login("teacher1")
    r = client.post("/api/campus/course-plan/student/S112001/recommend", json={})
    assert r.status_code == 403
