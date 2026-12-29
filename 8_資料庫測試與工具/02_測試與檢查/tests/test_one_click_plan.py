"""12/16 一鍵選課：推薦不超過學分上限、不選擋修／已及格／衝堂的課、沒按確定不會存 (取消還原另見 test_plan_preview_ui.js)"""
from campus.courses_ext import credit_limits, recommend_plan, offerings_with_course


def off(oid, cid, wd, a, b, credits=3, ctype="專業選修", req=0, pre=None, blocked=None, name=None):
    return {"offering_id": oid, "course_id": cid, "weekday": wd, "period_start": a, "period_end": b, "credits": credits,
            "course_type": ctype, "is_required": req, "prerequisite_id": pre, "prerequisite_name": pre,
            "course_name": name or cid, "blocked": blocked}


REQ = off("R1", "REQ1", 1, 1, 3, req=1, ctype="專業必修")


def test_credit_limits_by_grade():
    assert credit_limits(1) == (20, 32) and credit_limits(3) == (20, 32)
    assert credit_limits(4) == (12, 28) and credit_limits(5) == (12, 28)
    assert credit_limits(None) == (12, 28)


def test_recommend_never_exceeds_cap():
    offerings = [REQ] + [off(f"E{i}", f"EL{i}", 2 + i % 4, 1 + (i // 4) * 3, 3 + (i // 4) * 3) for i in range(12)]
    r = recommend_plan(offerings, set(), ["R1"], cap=12)
    assert r["base"] == ["R1"]
    assert r["total"] <= 12
    assert len(r["recommended"]) == 3  # 3 + 3*3 = 12


def test_recommend_skips_blocked_passed_and_conflicts():
    offerings = [
        REQ,
        off("P1", "PASSED", 2, 1, 3),                     # 已及格
        off("B1", "BLK", 3, 1, 3, pre="NOPE"),            # 擋修 (先修沒過)
        off("C1", "CLASH", 1, 2, 4),                      # 跟必修 R1 衝堂
        off("M1", "MULTI", 1, 3, 5), off("M2", "MULTI", 4, 1, 3),  # 同一門課兩班：第一班衝堂 → 挑第二班
        off("OK", "GOOD", 5, 1, 3),
    ]
    r = recommend_plan(offerings, {"PASSED"}, ["R1"], cap=32)
    assert set(r["recommended"]) == {"M2", "OK"}
    reasons = {s["course_name"]: s["reason"] for s in r["skipped"]}
    assert reasons["PASSED"] == "已經及格"
    assert reasons["BLK"].startswith("擋修")
    assert "衝堂" in reasons["CLASH"]
    assert r["reason"] and "排不滿" in r["reason"]  # 離上限還很遠，要說明原因


def test_recommend_priority_shortfall_then_credits():
    offerings = [off("G", "GE", 2, 1, 2, credits=2, ctype="通識教育"), off("BIG", "BIG", 3, 1, 3, credits=3),
                 off("SMALL", "SMALL", 4, 1, 2, credits=2)]
    r = recommend_plan(offerings, set(), [], cap=5, short_types={"通識教育"})
    assert r["recommended"][0] == "G"            # 畢業還缺的類別優先
    assert r["recommended"] == ["G", "BIG"]      # 再來是學分大的；SMALL 放不下
    assert r["total"] == 5


def test_recommend_keeps_only_required_from_current():
    offerings = [REQ, off("E1", "EL1", 2, 1, 3)]
    r = recommend_plan(offerings, set(), ["R1", "E1", "NOT_EXIST"], cap=32)
    assert r["base"] == ["R1"] and r["recommended"] == ["E1"]


def test_api_recommend_respects_limits_and_does_not_save(client, login):
    login("student1")
    before = client.get("/api/campus/course-plan/mine").get_json()
    res = client.post("/api/campus/course-plan/recommend", json={"offering_ids": ["CS102-A"]})
    body = res.get_json()
    assert res.status_code == 200, body
    by_id = {o["offering_id"]: o for o in offerings_with_course()}
    assert body["total"] <= body["max_credits"]
    assert sum(by_id[i]["credits"] for i in body["offering_ids"]) == body["total"]
    blocked = {o["offering_id"] for o in client.get("/api/campus/course-plan/offerings").get_json()["data"] if o["blocked"]}
    assert not blocked & set(body["recommended"])
    chosen = [by_id[i] for i in body["offering_ids"]]
    for i, a in enumerate(chosen):  # 沒有衝堂
        for b in chosen[i + 1:]:
            assert not (a["weekday"] == b["weekday"] and a["period_start"] <= b["period_end"] and b["period_start"] <= a["period_end"])
    # 沒按確定：儲存的選課沒變
    assert client.get("/api/campus/course-plan/mine").get_json()["offering_ids"] == before["offering_ids"]
    # 按確定 = 走既有的儲存 (會再跑一次檢查)
    saved = client.put("/api/campus/course-plan/mine", json={"offering_ids": body["offering_ids"]}).get_json()
    assert saved["status"] == "success" and saved["message"].startswith("已儲存選課試排，共")


def test_api_recommend_only_students(client, login):
    assert client.post("/api/campus/course-plan/recommend", json={}).status_code == 401
    login("parent1")
    assert client.post("/api/campus/course-plan/recommend", json={}).status_code == 403


def test_api_recommend_rejects_bad_input(client, login):
    login("student1")
    assert client.post("/api/campus/course-plan/recommend", json={"offering_ids": "CS102-A"}).status_code == 400


def test_save_over_grade_limit_warns_but_saves(client, login, monkeypatch):
    """12/22 課務組公告：學分超過上限只提示、不擋儲存 (上限調到 3 學分時選 2 門照樣存，回傳 warnings)"""
    import campus.courses_ext as ce
    monkeypatch.setattr(ce, "student_limits", lambda sid=None: (1, 3, "測試上限 1～3 學分"))
    login("student1")
    res = client.put("/api/campus/course-plan/mine", json={"offering_ids": ["CS102-A", "EN102-B"]})
    body = res.get_json()
    assert res.status_code == 200, body
    assert any("超過上限 3 學分" in w and "測試上限" in w for w in body["warnings"])
