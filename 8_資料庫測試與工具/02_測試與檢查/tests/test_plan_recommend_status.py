"""推薦選課進度：畫面一律寫「推薦」不寫「選課完成」；按推薦並儲存才算完成；
班導看得到導師班學生選了什麼，行政人員、管理員只看完成推薦選課了沒"""
import re
from pathlib import Path

import pytest

from campus.common import store

URL = "/api/campus/course-plan/class-status"
ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(autouse=True)
def clean_plans():
    keep = {k: dict(store.data.get(k) or {}) for k in ("course_plans", "course_plan_recommends")}
    store.data["course_plans"], store.data["course_plan_recommends"] = {}, {}
    yield
    store.data.update(keep)


def status_of(client, sid):
    return next(r for r in client.get(URL).get_json()["data"] if r["student_id"] == sid)


def recommend_and_save(client):
    rec = client.post("/api/campus/course-plan/recommend", json={}).get_json()
    assert rec["status"] == "success", rec
    return client.put("/api/campus/course-plan/mine", json={"offering_ids": rec["offering_ids"], "from_recommend": True})


def test_wording_says_recommend_not_completed():
    for f in ("static/js/campus-features.js", "static/index.html", "campus/courses_ext.py"):
        text = (ROOT / f).read_text(encoding="utf-8")
        assert not re.search(r"選課完成|完成選課|選課已選填成功|已選填成功", text), f


def test_status_flow_and_teacher_sees_courses(client, login):
    login("teacher1")
    assert status_of(client, "S112001")["status"]["code"] == "none"
    assert client.get(URL + "?class_name=別班").status_code == 403

    login("student1")
    client.post("/api/campus/course-plan/recommend", json={})
    login("teacher1")
    assert status_of(client, "S112001")["status"]["label"] == "已按推薦，還沒儲存"

    login("student1")
    res = recommend_and_save(client)
    assert res.status_code == 200 and res.get_json()["message"].startswith("已儲存推薦選課")
    assert client.get("/api/campus/course-plan/mine").get_json()["from_recommend"] is True
    login("teacher1")
    row = status_of(client, "S112001")
    assert row["status"]["code"] == "done" and row["status"]["label"] == "已完成推薦選課"
    assert row["courses"] and row["credits"] == sum(c["credits"] for c in row["courses"])
    assert client.get("/api/campus/course-plan/student/S112001").get_json()["status"]["code"] == "done"


def test_admin_and_staff_only_see_status(client, login):
    login("student1")
    recommend_and_save(client)
    for who in ("admin", "staff1"):
        login(who)
        res = client.get(URL + "?class_name=資管五忠").get_json()
        assert res["show_courses"] is False
        row = next(r for r in res["data"] if r["student_id"] == "S112001")
        assert row["status"]["code"] == "done" and "courses" not in row
        detail = client.get("/api/campus/course-plan/student/S112001").get_json()
        assert detail["limited"] is True and "plan" not in detail and detail["status"]["code"] == "done"


def test_manual_save_is_not_recommend(client, login):
    login("student1")
    rec = client.post("/api/campus/course-plan/recommend", json={}).get_json()
    assert client.put("/api/campus/course-plan/mine", json={"offering_ids": rec["offering_ids"]}).get_json()["message"].startswith("已儲存選課試排")
    login("teacher1")
    assert status_of(client, "S112001")["status"]["code"] == "manual"
    login("student1")
    assert client.get(URL).status_code == 403
    login("parent1")
    assert client.get(URL).status_code == 403
