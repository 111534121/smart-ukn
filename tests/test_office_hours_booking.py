"""Office Hour 與輔導老師預約：擴充教師名錄的 Office Hour，學生預約 → 老師本人或學務處確認"""
from datetime import datetime

import pytest

from campus import office_hours as oh

TEACHER = {"id": "t:測試老師", "kind": "teacher", "name": "測試老師", "unit": "資訊管理科", "location": "C 棟", "ext": "",
           "office_hours": [{"weekday": d, "start": "10:00", "end": "11:00"} for d in range(1, 8)]}


@pytest.fixture(autouse=True)
def fixed_hosts(monkeypatch):
    monkeypatch.setattr(oh, "_teacher_hosts", lambda: [TEACHER])
    monkeypatch.setattr(oh, "_no_class", lambda day: False)


def first_slot(client, host="t:測試老師"):
    return next(s for s in client.get(f"/api/campus/office-hours/slots?host={host}").get_json()["data"] if not s["taken"])


def test_slots_are_cut_from_office_hours():
    now = datetime(2026, 12, 21, 8, 0)  # 週一早上
    slots = oh.slots_for(TEACHER, now=now)
    assert [(s["start"], s["end"]) for s in slots if s["date"] == "2026-12-21"] == [("10:00", "10:30"), ("10:30", "11:00")]
    late = oh.slots_for(TEACHER, now=datetime(2026, 12, 21, 10, 15))
    assert [s["start"] for s in late if s["date"] == "2026-12-21"] == ["10:30"]  # 已經過的時段不給約
    counselor = oh.slots_for(oh.COUNSELORS[0], now=now)
    assert [s["start"] for s in counselor if s["date"] == "2026-12-21"] == ["09:00", "10:00", "11:00", "13:30", "14:30", "15:30"]


def test_student_books_teacher_confirms(client, login, monkeypatch):
    me = {"name": "別的老師"}
    monkeypatch.setattr(oh, "teacher_name", lambda u: me["name"])
    login("student1")
    slot = first_slot(client)
    body = {"host_id": "t:測試老師", "date": slot["date"], "start": slot["start"], "topic": "專題討論", "note": "想討論題目"}
    assert client.post("/api/campus/office-hours/book", json={**body, "topic": "亂寫"}).status_code == 400
    res = client.post("/api/campus/office-hours/book", json=body)
    assert res.status_code == 200, res.get_json()
    bid = res.get_json()["data"]["id"]
    assert client.post("/api/campus/office-hours/book", json=body).status_code == 409  # 同一位老師還沒到的預約只能一筆
    client.post("/api/auth/logout")

    login("student2")
    assert client.post("/api/campus/office-hours/book", json=body).status_code == 409  # 時段被約走了
    assert client.post(f"/api/campus/office-hours/{bid}", json={"action": "cancel"}).status_code == 404
    client.post("/api/auth/logout")

    login("teacher1")
    assert client.get("/api/campus/office-hours/mine").get_json()["data"] == []  # 不是被預約的老師看不到
    assert client.post(f"/api/campus/office-hours/{bid}", json={"action": "confirm"}).status_code == 404
    me["name"] = "測試老師"
    rows = client.get("/api/campus/office-hours/mine").get_json()["data"]
    assert [r["id"] for r in rows] == [bid] and rows[0]["can_handle"]
    assert client.post(f"/api/campus/office-hours/{bid}", json={"action": "decline"}).status_code == 400
    assert client.post(f"/api/campus/office-hours/{bid}", json={"action": "confirm"}).get_json()["data"]["status"] == "已確認"

    # 確認後老師可以一鍵加入行事曆 (沿用停調課的個人行程)，重複加會擋
    r = client.post(f"/api/campus/office-hours/{bid}/calendar", json={})
    assert r.status_code == 200, r.get_json()
    assert client.post(f"/api/campus/office-hours/{bid}/calendar", json={}).status_code == 409
    assert client.get("/api/campus/office-hours/mine").get_json()["data"][0]["in_calendar"] is True
    client.post("/api/auth/logout")

    login("student2")
    assert client.post(f"/api/campus/office-hours/{bid}/calendar", json={}).status_code == 404
    client.post("/api/auth/logout")

    login("student1")
    assert client.post(f"/api/campus/office-hours/{bid}/calendar", json={}).status_code == 200
    from campus.calendar_ext import list_my_events
    assert any(e.get("source") == f"office-hour-{bid}" for e in list_my_events("S112001"))
    assert client.post(f"/api/campus/office-hours/{bid}", json={"action": "confirm"}).status_code == 403
    assert client.post(f"/api/campus/office-hours/{bid}", json={"action": "cancel"}).get_json()["data"]["status"] == "已取消"
    assert client.post(f"/api/campus/office-hours/{bid}", json={"action": "cancel"}).status_code == 409


def test_counselor_booking_handled_by_student_affairs(client, login, monkeypatch):
    login("student1")
    slot = first_slot(client, "c:counselor")
    res = client.post("/api/campus/office-hours/book", json={"host_id": "c:counselor", "date": slot["date"], "start": slot["start"], "topic": "專題討論"})
    assert res.status_code == 400  # 輔導老師只有輔導類主題
    res = client.post("/api/campus/office-hours/book", json={"host_id": "c:counselor", "date": slot["date"], "start": slot["start"], "topic": "人際與情緒"})
    assert res.status_code == 200
    bid = res.get_json()["data"]["id"]
    client.post("/api/auth/logout")
    login("teacher1")
    assert client.post(f"/api/campus/office-hours/{bid}", json={"action": "confirm"}).status_code == 404
    client.post("/api/auth/logout")
    from campus import admin_cases
    monkeypatch.setattr(admin_cases, "assignments", lambda: {"demo_group_guidance": "學生事務處／生活輔導組"})
    login("demo_group_guidance")
    rows = client.get("/api/campus/office-hours/mine").get_json()
    assert rows["counseling_staff"] and [r["id"] for r in rows["data"]] == [bid]
    assert client.post(f"/api/campus/office-hours/{bid}", json={"action": "decline", "reply": "請改約週三"}).get_json()["data"]["status"] == "已婉拒"
