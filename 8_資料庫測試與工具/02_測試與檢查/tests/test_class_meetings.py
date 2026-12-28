"""班會紀錄：幹部填寫 → 班導核閱／退回 → 幹部修改重送；同學只看已核閱；學務處看全部；建議欄只有導師與學務處看得到"""
from datetime import date, timedelta

import pytest

from campus import class_meetings as cm

URL = "/api/campus/class-meetings"
TODAY = date.today().isoformat()


@pytest.fixture(autouse=True)
def fresh(monkeypatch):
    from campus.common import store
    store.data["class_meeting_records"] = [dict(r) for r in cm.DEMO_RECORDS]
    monkeypatch.setattr(cm, "class_size", lambda c: 4 if c == "資管五忠" else 0)
    yield
    store.data.pop("class_meeting_records", None)


@pytest.fixture
def affairs(monkeypatch):
    from campus import admin_cases
    monkeypatch.setattr(admin_cases, "assignments", lambda: {"demo_group_guidance": "學生事務處／生活輔導組"})


def form(**kw):
    return {"meeting_date": TODAY, "attendance": 4, "topic": "寒假安全宣導", "chair": "王小明",
            "discussion": "寒假校外活動注意事項", "resolutions": "全班加入寒假聯絡群組", "suggestions": "希望多開自習教室", **kw}


def test_only_officers_write_and_validation(client, login):
    assert client.post(URL, json=form()).status_code == 401
    login("student2")  # 課程小老師不算班級幹部
    assert client.get(URL).get_json()["can_write"] is False
    assert client.post(URL, json=form()).status_code == 403
    login("student1")  # 班長
    res = client.get(URL).get_json()
    assert res["can_write"] and res["position"] == "班長" and res["my_class"] == "資管五忠"
    assert client.post(URL, json=form(topic="")).status_code == 400
    assert client.post(URL, json=form(attendance=9)).status_code == 400
    assert client.post(URL, json=form(attendance=0)).status_code == 400
    future = (date.today() + timedelta(days=1)).isoformat()
    assert client.post(URL, json=form(meeting_date=future)).status_code == 400
    assert client.post(URL, json=form(discussion="字" * 1001)).status_code == 400
    r = client.post(URL, json=form())
    assert r.status_code == 201 and r.get_json()["data"]["status"] == cm.PENDING


def test_review_flow_and_visibility(client, login, affairs):
    login("student1")
    item = client.post(URL, json=form()).get_json()["data"]
    iid = item["id"]
    login("student2")  # 同班同學只看得到已核閱的，也看不到建議欄
    rows = client.get(URL).get_json()["data"]
    assert [r["id"] for r in rows] == [1] and "suggestions" not in rows[0]
    assert client.put(f"{URL}/{iid}", json=form()).status_code == 404
    login("teacher1")
    rows = {r["id"]: r for r in client.get(URL).get_json()["data"]}
    assert rows[iid]["can_review"] and rows[iid]["suggestions"] == "希望多開自習教室"
    assert client.post(f"{URL}/{iid}/review", json={"action": "return"}).status_code == 400
    assert client.post(f"{URL}/{iid}/review", json={"action": "return", "comment": "決議請寫負責人"}).status_code == 200
    login("student1")
    assert client.put(f"{URL}/{iid}", json=form(resolutions="全班加入群組，由班長負責")).get_json()["data"]["status"] == cm.PENDING
    login("teacher1")
    assert client.post(f"{URL}/{iid}/review", json={"action": "approve", "comment": "OK"}).get_json()["data"]["status"] == cm.APPROVED
    assert client.post(f"{URL}/{iid}/review", json={"action": "approve"}).status_code == 409
    login("student1")
    assert client.put(f"{URL}/{iid}", json=form()).status_code == 409
    assert client.delete(f"{URL}/{iid}").status_code == 409
    login("student2")
    assert iid in [r["id"] for r in client.get(URL).get_json()["data"]]
    login("demo_group_guidance")
    res = client.get(URL).get_json()
    assert res["school_wide"] and iid in [r["id"] for r in res["data"]] and res["data"][0].get("suggestions")


def test_delete_pending_and_scope(client, login):
    login("student1")
    iid = client.post(URL, json=form()).get_json()["data"]["id"]
    assert client.delete(f"{URL}/{iid}").status_code == 200
    assert all(r["id"] != iid for r in cm.records())
    login("staff1")  # 不是學務處的行政人員：看不到任何班級
    res = client.get(URL).get_json()
    assert res["data"] == [] and res["classes"] == []
    login("parent1")
    assert client.get(URL).status_code == 403
