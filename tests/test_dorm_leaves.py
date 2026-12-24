"""宿舍外宿／晚歸請假：住宿生申請 → 宿舍管理員審核；家長看得到；跟課堂請假分開"""
from datetime import date, timedelta

from campus import services

TODAY = date.today()


def d(n):
    return (TODAY + timedelta(days=n)).isoformat()


def base(**kw):
    return {"kind": "外宿", "date": d(2), "return_date": d(3), "destination": "回家 (新北市板橋區)",
            "reason": "週末回家", "phone": "0912-345-678", **kw}


def test_validation_rules():
    ok = lambda data: services.check_dorm_leave(data)[1]
    assert ok(base()) is None
    assert "已經過去" in ok(base(date=d(-1)))
    assert "提前" in ok(base(date=d(40), return_date=d(41)))
    assert "回宿舍日期" in ok(base(return_date=d(2)))
    assert "最多" in ok(base(return_date=d(30)))
    assert "還沒填" in ok(base(destination=""))
    assert "聯絡電話" in ok(base(phone="abc"))
    assert ok(base(kind="晚歸", return_time="23:40")) is None
    assert ok(base(kind="晚歸", return_time="01:30")) is None
    assert "門禁" in ok(base(kind="晚歸", return_time="21:00"))
    # 門禁依官網：專一至專三週一至週四 19:40，其他 22:00
    monday = TODAY + timedelta(days=(7 - TODAY.weekday()) % 7 or 7)
    friday = monday + timedelta(days=4)
    assert services.dorm_curfew("資管二忠", monday) == "19:40"
    assert services.dorm_curfew("資管二忠", friday) == "22:00"
    assert services.dorm_curfew("資管五忠", monday) == "22:00"
    young = lambda day, t: services.check_dorm_leave(base(kind="晚歸", date=day.isoformat(), return_time=t), class_name="資管二忠")
    assert young(monday, "20:30")[1] is None and young(monday, "20:30")[0]["curfew"] == "19:40"
    assert "22:00" in young(friday, "20:30")[1]
    assert "回宿舍時間" in ok(base(kind="晚歸", return_time="25:00"))
    assert "外宿或晚歸" in ok(base(kind="病假"))


def test_student_apply_staff_review_parent_sees(client, login):
    login("student1")
    mine = client.get("/api/campus/dorm/leaves/mine").get_json()["data"]
    assert any(a["status"] == "已核准" for a in mine)  # 示範資料
    res = client.post("/api/campus/dorm/leaves", json=base())
    assert res.status_code == 200, res.get_json()
    leave_id = res.get_json()["data"]["id"]
    # 同一晚不能重複請 (外宿 d2→d3 跟 d2 晚歸重疊)
    assert client.post("/api/campus/dorm/leaves", json=base(kind="晚歸", return_time="22:30")).status_code == 409
    # 隔天晚上的晚歸不重疊
    assert client.post("/api/campus/dorm/leaves", json=base(kind="晚歸", date=d(3), return_time="22:30")).status_code == 200
    client.post("/api/auth/logout")

    login("student2")
    assert client.post(f"/api/campus/dorm/leaves/{leave_id}/cancel").status_code == 404  # 不能動別人的
    assert client.get("/api/campus/dorm/leaves").status_code == 403
    client.post("/api/auth/logout")

    login("dorm_demo")
    assert client.post(f"/api/campus/dorm/leaves/{leave_id}/review", json={"action": "reject"}).status_code == 400
    res = client.post(f"/api/campus/dorm/leaves/{leave_id}/review", json={"action": "approve", "note": "記得簽到"})
    assert res.status_code == 200 and res.get_json()["data"]["status"] == "已核准"
    assert client.post(f"/api/campus/dorm/leaves/{leave_id}/review", json={"action": "approve"}).status_code == 409
    client.post("/api/auth/logout")

    login("parent1")
    rows = client.get("/api/campus/dorm/leaves/mine").get_json()["data"]
    assert any(a["id"] == leave_id and a["status"] == "已核准" for a in rows)
    assert client.post("/api/campus/dorm/leaves", json=base()).status_code == 403
    client.post("/api/auth/logout")

    login("student1")
    assert client.post(f"/api/campus/dorm/leaves/{leave_id}/cancel").status_code == 200
    assert client.post(f"/api/campus/dorm/leaves/{leave_id}/cancel").status_code == 409


def test_teacher_without_dorm_permission_cannot_review(client, login):
    login("teacher1")
    assert client.get("/api/campus/dorm/leaves").status_code == 403
