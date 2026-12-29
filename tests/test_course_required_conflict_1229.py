"""12/29 選課：科助現場改開課時間 → 必修撞必修要給解法 (換班、這學期先不排、申請衝堂)；每學期學分進度分上下學期

student1 王小明 (資管五忠) 下學期要排的必修：程式設計(二) CS102-A/B、資料庫管理實務 CS302-A (週四 1-3)、基礎英文(二) EN102-A/B
"""


def slot(client, oid, weekday=None, start=None, end=None):
    url = f"/api/campus/course-plan/offerings/{oid}/slot"
    if weekday is None:
        return client.delete(url)
    return client.put(url, json={"weekday": weekday, "period_start": start, "period_end": end})


def check(client, ids):
    return client.post("/api/campus/course-plan/check", json={"offering_ids": ids}).get_json()


def required_conflicts(body):
    return [i for i in body["issues"] if i["type"] == "required_conflict"]


def test_only_staff_can_move_course_time(client, login):
    login("student1")
    assert slot(client, "EN102-A", 4, 1, 2).status_code == 403
    assert client.get("/api/campus/course-plan/offerings/manage").status_code == 403
    client.post("/api/auth/logout")
    assert slot(client, "EN102-A", 4, 1, 2).status_code == 401


def test_move_creates_required_clash_with_solutions_then_switch(client, login):
    login("staff1")
    assert slot(client, "NOPE-A", 4, 1, 2).status_code == 404
    assert slot(client, "EN102-A", 7, 1, 2).status_code == 400
    assert slot(client, "EN102-A", 4, 3, 2).status_code == 400
    # 基礎英文兩班都排到週四 1-3 節附近 → 跟必修「資料庫管理實務」(週四 1-3) 撞
    assert slot(client, "EN102-A", 4, 1, 2).status_code == 200
    assert slot(client, "EN102-B", 4, 3, 4).status_code == 200
    rows = {o["offering_id"]: o for o in client.get("/api/campus/course-plan/offerings/manage").get_json()["data"]}
    assert rows["EN102-A"]["slot"] == "週四 第 1-2 節" and rows["EN102-A"]["moved_from"] == "週二 第 1-2 節"
    client.post("/api/auth/logout")

    login("student1")
    off = {o["offering_id"]: o for o in client.get("/api/campus/course-plan/offerings").get_json()["data"]}
    assert off["EN102-A"]["moved_from"]
    body = check(client, ["CS102-A", "CS302-A", "EN102-A"])
    [c] = required_conflicts(body)
    assert "必修撞必修" in c["message"] and "衝堂" in c["message"]
    actions = [s["action"] for s in c["solutions"]]
    assert "switch" not in actions and actions.count("defer") == 2 and actions[-1] == "advice"  # 兩班都撞，沒得換
    # 學生打開選課頁：每一班都撞也照樣排進去，畫面才看得到
    mine = client.get("/api/campus/course-plan/mine").get_json()
    assert any(i.startswith("EN102") for i in mine["effective_offering_ids"])
    client.post("/api/auth/logout")

    login("staff1")
    assert slot(client, "EN102-B").status_code == 200  # B 班恢復週三 3-4 → 可以換班
    client.post("/api/auth/logout")
    login("student1")
    [c] = required_conflicts(check(client, ["CS102-A", "CS302-A", "EN102-A"]))
    switch = [s for s in c["solutions"] if s["action"] == "switch"]
    assert switch and switch[0]["from"] == "EN102-A" and switch[0]["to"] == "EN102-B"
    assert not required_conflicts(check(client, ["CS102-A", "CS302-A", "EN102-B"]))


def test_defer_required_is_remembered(client, login):
    login("staff1")
    slot(client, "EN102-A", 4, 1, 2)
    slot(client, "EN102-B", 4, 3, 4)
    client.post("/api/auth/logout")
    login("student1")
    res = client.put("/api/campus/course-plan/mine", json={"offering_ids": ["CS102-A", "CS302-A"], "deferred_required": ["EN102", "CS302"]})
    assert res.status_code == 200, res.get_json()
    mine = client.get("/api/campus/course-plan/mine").get_json()
    assert mine["deferred_required"] == ["EN102"]  # CS302 有排進去，不算先不排
    assert not any(i.startswith("EN102") for i in mine["effective_offering_ids"])


def test_moving_course_notifies_students_who_saved_it(client, login):
    login("student1")
    assert client.put("/api/campus/course-plan/mine", json={"offering_ids": ["CS102-A", "CS302-A", "EN102-A"]}).status_code == 200
    client.post("/api/auth/logout")
    login("staff1")
    msg = slot(client, "EN102-A", 5, 1, 2).get_json()["message"]
    assert "週五 第 1-2 節" in msg and "1 位" in msg
    client.post("/api/auth/logout")
    login("student1")
    assert any(n["title"] == "開課時間異動" for n in client.get("/api/notifications").get_json()["data"])


def test_term_credits_split_upper_lower_with_normal_pace(client, login):
    login("student1")
    d = client.get("/api/campus/course-plan/term-credits").get_json()
    assert d["normal_per_semester"] == 22 and len(d["rows"]) == 10
    assert [r["half"] for r in d["rows"][:2]] == ["上", "下"]
    assert d["rows"][0]["term"] == "112-1" and d["rows"][0]["label"] == "1 年級上學期"
    for r in d["rows"]:
        assert r["normal_cumulative"] == 22 * (d["rows"].index(r) + 1)
        if r["state"] == "done":
            assert r["status"] in ("超前", "正常", "落後")
        else:
            assert r["min"] <= r["suggested"] <= r["max"]
    client.post("/api/auth/logout")
    login("teacher1")
    assert client.get("/api/campus/course-plan/term-credits").status_code == 403


def test_current_term():
    from datetime import date
    from campus.courses_ext import current_term
    assert current_term(date(2026, 12, 29)) == "115-1"
    assert current_term(date(2027, 1, 10)) == "115-1"
    assert current_term(date(2027, 3, 1)) == "115-2"
    assert current_term(date(2026, 8, 1)) == "115-1"
