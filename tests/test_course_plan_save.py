"""選課檢查：會擋的課標出原因、選完可以儲存 (有問題不能存)、家長看得到子女存的選課

student1 王小明：資料結構沒過 → 系統分析與設計 (CS301) 擋修；程式設計(二) 兩班都能選
student2 李美華：程式設計(二) 已及格
"""


def offerings(client):
    return {o["offering_id"]: o for o in client.get("/api/campus/course-plan/offerings").get_json()["data"]}


def save(client, ids):
    return client.put("/api/campus/course-plan/mine", json={"offering_ids": ids})


def test_offerings_carry_block_reasons_for_students(client, login):
    # 未登入：擋修／已及格由前端自己判斷，只有「這學期沒開」(上學期才開的課) 後端直接標
    assert all(o["blocked"] is None or o["blocked"] == o["off_term"] for o in offerings(client).values())

    login("student1")
    off = offerings(client)
    assert off["CS301-A"]["blocked"].startswith("擋修") and "資料結構" in off["CS301-A"]["blocked"]
    assert off["CS102-A"]["blocked"] is None
    client.post("/api/auth/logout")
    login("student2")
    off = offerings(client)
    assert "CS102-A" not in off and "CS102-B" not in off  # 修過的課不列出來


def test_passed_matches_by_course_name_across_codes():
    """學校正式課號和示範課號是同一門課：課名一樣就算修過；結尾 B 的正式課號算下學期 (二)"""
    from campus.courses_ext import Passed
    course_map = [
        {"course_id": "CS201", "course_name": "資料結構"}, {"course_id": "5343113", "course_name": "資料結構"},
        {"course_id": "CS102", "course_name": "程式設計(一)"}, {"course_id": "CS103", "course_name": "程式設計(二)"},
        {"course_id": "5342829", "course_name": "程式設計"}, {"course_id": "5342829B", "course_name": "程式設計"},
        {"course_id": "CS999", "course_name": "演算法分析"},
    ]
    p = Passed({"5343113", "5342829"}, course_map)
    assert "CS201" in p and "5343113" in p          # 課號不同、課名相同
    assert "CS102" in p and "CS103" not in p        # 沒有 B 只算上學期 (一)
    assert "CS999" not in p
    assert "CS103" in Passed({"5342829B"}, course_map)
    assert set(p) == {"5343113", "5342829"} and len(p) == 2


def test_save_and_reload_plan(client, login):
    login("student1")
    assert client.get("/api/campus/course-plan/mine").get_json()["offering_ids"] is None
    res = save(client, ["CS102-A", "CS302-A", "EN102-A"])
    assert res.status_code == 200, res.get_json()
    body = res.get_json()
    assert "已儲存" in body["message"] and body["offering_ids"] == ["CS102-A", "CS302-A", "EN102-A"]
    mine = client.get("/api/campus/course-plan/mine").get_json()
    assert mine["offering_ids"] == ["CS102-A", "CS302-A", "EN102-A"] and mine["saved_at"]

    client.post("/api/auth/logout")
    login("parent1")  # 王小明的家長看得到，但不能改
    assert client.get("/api/campus/course-plan/mine").get_json()["offering_ids"] == ["CS102-A", "CS302-A", "EN102-A"]
    assert save(client, ["CS102-A"]).status_code == 403


def test_cannot_save_plan_with_problems(client, login):
    login("student1")
    cases = {
        "擋修": ["CS301-A"],
        "重複選課": ["CS102-A", "CS102-B"],
        "衝堂": ["CS102-B", "CS302-A"],  # 週四 2-4 節 vs 週四 1-3 節
    }
    for word, ids in cases.items():
        res = save(client, ids)
        assert res.status_code == 400 and word in res.get_json()["message"], (word, res.get_json())
    assert save(client, []).status_code == 400
    assert save(client, ["NOPE-A"]).status_code == 400
    assert client.get("/api/campus/course-plan/mine").get_json()["offering_ids"] is None  # 都沒存進去


def test_only_students_save(client, login):
    assert save(client, ["CS102-A"]).status_code == 401
    login("teacher1")
    assert save(client, ["CS102-A"]).status_code == 403


def test_plan_blocked_when_total_credits_would_exceed_graduation_cap(monkeypatch):
    """已修學分加上本次規劃學分，合計超過畢業學分上限 (220) 時不能存：不管學生實際修了多少課，
    只要「已修 + 本次規劃」超過上限就該擋下來，不能多修。"""
    from campus.courses_ext import evaluate_plan, Passed
    from campus import courses_ext

    fake_course_map = [
        {"course_id": "ALREADY-1", "course_name": "已修課程一", "credits": 110},
        {"course_id": "ALREADY-2", "course_name": "已修課程二", "credits": 100},
        {"course_id": "CS102", "course_name": "程式設計(一)", "credits": 3, "course_type": "必修"},
    ]
    monkeypatch.setattr(courses_ext.deps, "load_course_map", lambda: fake_course_map)
    monkeypatch.setattr(courses_ext.deps, "graduation_threshold", 220)

    passed = Passed({"ALREADY-1", "ALREADY-2"}, fake_course_map)  # 已修 210 學分
    result, message = evaluate_plan(["CS102-A"], passed, set())  # 再選 3 學分 -> 合計 213，還沒超過
    assert message is None
    assert not any(i["type"] == "over_graduation_cap" for i in result["issues"])

    fake_course_map[1]["credits"] = 115  # 已修改成 110 + 115 = 225，已經超過畢業學分上限
    passed = Passed({"ALREADY-1", "ALREADY-2"}, fake_course_map)
    result, message = evaluate_plan([], passed, set())
    assert message is None
    over = next(i for i in result["issues"] if i["type"] == "over_graduation_cap")
    assert over["level"] == "error" and "225" in over["message"] and "220" in over["message"]


def test_donut_lists_earned_and_planned_courses(monkeypatch):
    """12/24：圓餅圖點深色 (已修及格)、淺色 (本學期可採計) 要列出是哪些課，學分加起來要跟圖上的數字一樣"""
    from campus.courses_ext import evaluate_plan, Passed
    from campus import courses_ext

    fake_course_map = [
        {"course_id": "ALREADY-1", "course_name": "已修課程一", "credits": 3},
        {"course_id": "ALREADY-2", "course_name": "已修課程二", "credits": 2},
        {"course_id": "CS102", "course_name": "程式設計(一)", "credits": 3, "course_type": "必修"},
    ]
    monkeypatch.setattr(courses_ext.deps, "load_course_map", lambda: fake_course_map)
    result, _ = evaluate_plan(["CS102-A"], Passed({"ALREADY-1", "ALREADY-2"}, fake_course_map), set())
    c = result["credits"]
    assert [x["course_name"] for x in c["earned_courses"]] == ["已修課程一", "已修課程二"]
    assert sum(x["credits"] for x in c["earned_courses"]) == c["earned"] == 5
    assert [x["offering_id"] for x in c["planned_courses"]] == ["CS102-A"]
    assert sum(x["credits"] for x in c["planned_courses"]) == c["planned"]


def test_saved_plan_shows_on_home_timetable(client, login):
    """12/17：智慧選課存好之後，首頁課表也要排進選好的課 (標 planned)；家長看子女也一樣"""
    from campus.common import store
    login("student1")
    ok_ids = [i for i, o in offerings(client).items() if not o["blocked"]]
    pick = next(i for i in ("CS102-A", "CS102-B") if i in ok_ids)
    res = save(client, [pick])
    assert res.status_code == 200, res.get_json()
    rows = client.get("/api/student/week-schedule").get_json()["data"]
    planned = [r for r in rows if r["planned"]]
    assert planned and planned[0]["course_name"] == offerings(client)[pick]["course_name"]
    o = offerings(client)[pick]
    assert (planned[0]["weekday"], planned[0]["period_start"], planned[0]["period_end"]) == (o["weekday"], o["period_start"], o["period_end"])
    # 沒存過選課的學生課表不會多出 planned
    with store.lock:
        store.section("course_plans", dict).pop("S112001", None)
    assert not [r for r in client.get("/api/student/week-schedule").get_json()["data"] if r["planned"]]


def test_clash_with_this_semester_classes_is_blocked_but_self_study_is_ok(client, login, monkeypatch):
    """12/17：智慧選課跟本學期正式的課撞堂 → 標紅、不能存；跟自習同一節 → 可以選 (自習時段可以上課)"""
    from campus.common import deps
    fixed = [{"weekday": 2, "period_start": 1, "period_end": 2, "course_name": "統計學"},
             {"weekday": 1, "period_start": 1, "period_end": 5, "course_name": "自習/班週會/教師諮詢時間/證照輔導"}]
    monkeypatch.setattr(deps, "fixed_schedule", lambda sid: fixed)
    login("student1")
    off = offerings(client)
    assert off["EN102-A"]["blocked"] == "跟本學期的「統計學」（週二 第 1-2 節）衝堂"     # 週二 1-2 節撞統計學
    assert off["CS102-A"]["blocked"] is None                                             # 週一 3-5 節是自習，可以選
    res = save(client, ["EN102-A"])
    assert res.status_code == 400 and "跟本學期的「統計學」" in res.get_json()["message"]
    chk = client.post("/api/campus/course-plan/check", json={"offering_ids": ["EN102-A"]}).get_json()
    assert any(i["type"] == "fixed_conflict" for i in chk["issues"])
    rec = client.post("/api/campus/course-plan/recommend", json={"offering_ids": []}).get_json()
    assert "EN102-A" not in rec["offering_ids"]
