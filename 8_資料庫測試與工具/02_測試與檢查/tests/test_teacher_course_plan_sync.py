"""老師端與學生端選課系統連動與課表同步測試：
1. 權限控管：未登入 401、學生/家長 403、老師僅能看自己導師班學生
2. 老師能看到學生要修的科目、需要重修的科目、目前選課與同步課表
3. 未儲存選課前與儲存選課後，學生端與老師端看到的 effective_offering_ids 與課表完全一致
4. 老師推薦選課與建議（含擋修/衝堂驗證、僅送出建議、直接同步套用到學生課表）
"""


def test_teacher_course_plan_permissions(client, login):
    assert client.get("/api/campus/course-plan/student/S112001").status_code == 401

    login("student1")
    assert client.get("/api/campus/course-plan/student/S112001").status_code == 403
    assert client.put("/api/campus/course-plan/student/S112001/advisory", json={"note": "hi"}).status_code == 403

    login("parent1")
    assert client.get("/api/campus/course-plan/student/S112001").status_code == 403

    login("teacher1")
    assert client.get("/api/campus/course-plan/student/NO_SUCH_ID").status_code == 404
    res = client.get("/api/campus/course-plan/student/S112001")
    assert res.status_code == 200
    body = res.get_json()
    assert body["student"]["student_id"] == "S112001"
    assert len(body["courses_to_take"]) > 0
    assert len(body["retake_courses"]) > 0  # 王小明有未通過科目需重修


def test_student_and_teacher_timetable_always_in_sync(client, login):
    # 1. 學生尚未儲存選課前，雙方看到的預排課表與 effective_offering_ids 必須一致
    login("student1")
    stu_mine = client.get("/api/campus/course-plan/mine").get_json()
    assert stu_mine["offering_ids"] is None
    assert len(stu_mine["effective_offering_ids"]) > 0
    stu_week = client.get("/api/student/week-schedule").get_json()["data"]

    login("teacher1")
    tch_view = client.get("/api/campus/course-plan/student/S112001").get_json()
    assert tch_view["plan"]["effective_offering_ids"] == stu_mine["effective_offering_ids"]
    assert tch_view["current_schedule"] == stu_week

    # 2. 學生儲存選課後，老師端立即同步看到相同的選課與課表
    login("student1")
    chosen = ["CS102-A", "CS302-A", "EN102-A", "CS303-A"]
    save_res = client.put("/api/campus/course-plan/mine", json={"offering_ids": chosen})
    assert save_res.status_code == 200, save_res.get_json()
    stu_check = client.post("/api/campus/course-plan/check", json={"offering_ids": save_res.get_json()["offering_ids"]}).get_json()
    stu_mine_after = client.get("/api/campus/course-plan/mine").get_json()

    login("teacher1")
    tch_after = client.get("/api/campus/course-plan/student/S112001").get_json()
    assert tch_after["plan"]["is_saved"] is True
    assert tch_after["plan"]["saved_offering_ids"] == chosen
    assert tch_after["plan"]["effective_offering_ids"] == stu_mine_after["effective_offering_ids"]
    assert tch_after["plan"]["evaluation"]["timetable"] == stu_check["timetable"]


def test_teacher_advisory_validation_and_direct_sync(client, login):
    login("teacher1")
    # 擋修 (CS301-A 需先過資料結構) 或 衝堂 (CS302-A 與 CS102-B 都在週四) 不能送出推薦
    bad_prereq = client.put(
        "/api/campus/course-plan/student/S112001/advisory",
        json={"offering_ids": ["CS301-A"], "note": "試排", "sync_to_student": False},
    )
    assert bad_prereq.status_code == 400 and "擋修" in bad_prereq.get_json()["message"]

    bad_clash = client.put(
        "/api/campus/course-plan/student/S112001/advisory",
        json={"offering_ids": ["CS302-A", "CS102-B"], "note": "試排", "sync_to_student": False},
    )
    assert bad_clash.status_code == 400 and "衝堂" in bad_clash.get_json()["message"]

    # 僅送出建議（不同步覆蓋學生課表）
    rec_ids = ["CS102-A", "CS302-A", "EN102-A", "CS304-A"]
    adv_only = client.put(
        "/api/campus/course-plan/student/S112001/advisory",
        json={"offering_ids": rec_ids, "note": "建議加選資安實務", "sync_to_student": False},
    )
    assert adv_only.status_code == 200, adv_only.get_json()

    login("student1")
    mine = client.get("/api/campus/course-plan/mine").get_json()
    assert mine["advisory"]["note"] == "建議加選資安實務"
    assert mine["advisory"]["offering_ids"] == rec_ids
    assert mine["in_sync"] is False  # 學生還沒套用

    # 老師直接同步套用到學生課表
    login("teacher1")
    synced = client.put(
        "/api/campus/course-plan/student/S112001/advisory",
        json={"offering_ids": rec_ids, "note": "已協助排好課表", "sync_to_student": True},
    )
    assert synced.status_code == 200, synced.get_json()
    synced_body = synced.get_json()
    assert synced_body["in_sync"] is True
    assert synced_body["plan"]["saved_offering_ids"] == rec_ids

    login("student1")
    mine_synced = client.get("/api/campus/course-plan/mine").get_json()
    assert mine_synced["offering_ids"] == rec_ids
    assert mine_synced["effective_offering_ids"] == synced_body["plan"]["effective_offering_ids"]
    assert mine_synced["in_sync"] is True
