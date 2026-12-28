"""遺失物招領：登錄 → 這是我的 → 學務處確認領回；過期自動下架；認領人資料只有學務處看得到"""
import io
from datetime import date, datetime, timedelta

import pytest

from campus import lost_found as lf

URL = "/api/campus/lost-found"
NOW = datetime.now().strftime("%Y-%m-%d %H:%M")


@pytest.fixture
def affairs(monkeypatch):
    from campus import admin_cases
    monkeypatch.setattr(admin_cases, "assignments", lambda: {"demo_group_guidance": "學生事務處／生活輔導組"})


def post(client, **kw):
    data = {"title": "藍色筆袋", "category": "書本文具", "place": "C3080 教室", "found_at": NOW, "description": "有拉鍊", **kw}
    return client.post(URL, data=data)


def test_post_validation_and_photo(client, login):
    assert post(client).status_code == 401
    login("student1")
    assert "還沒填" in post(client, title="").get_json()["message"]
    assert post(client, category="寵物").status_code == 400
    future = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d %H:%M")
    assert post(client, found_at=future).status_code == 400
    bad = client.post(URL, data={"title": "x", "category": "其他", "place": "y", "found_at": NOW, "photo": (io.BytesIO(b"not an image"), "a.png")})
    assert bad.status_code == 400
    res = post(client)
    assert res.status_code == 201 and res.get_json()["data"]["is_finder"]
    client.post("/api/auth/logout")
    login("parent1")
    assert post(client).status_code == 403


def test_claim_and_return_flow(client, login, affairs):
    login("student1")
    item = post(client).get_json()["data"]
    assert client.post(f"{URL}/{item['id']}/claim", json={"note": "自己的"}).status_code == 400  # 不能認領自己登錄的
    client.post("/api/auth/logout")

    login("student2")
    assert client.post(f"{URL}/{item['id']}/claim", json={}).status_code == 400
    assert client.post(f"{URL}/{item['id']}/claim", json={"note": "裡面有一支紅筆"}).status_code == 200
    assert client.post(f"{URL}/{item['id']}/claim", json={"note": "again"}).status_code == 409
    row = next(r for r in client.get(URL).get_json()["data"] if r["id"] == item["id"])
    assert row["status"] == "待確認領回" and row["my_claim"] and "claims" not in row
    assert client.post(f"{URL}/{item['id']}/return", json={"claim_key": "x"}).status_code == 403
    client.post("/api/auth/logout")

    login("teacher1")
    row = next(r for r in client.get(URL).get_json()["data"] if r["id"] == item["id"])
    assert "claims" not in row and row["claim_count"] == 1  # 老師看不到認領人
    client.post("/api/auth/logout")

    login("demo_group_guidance")
    row = next(r for r in client.get(URL).get_json()["data"] if r["id"] == item["id"])
    key = row["claims"][0]["key"]
    assert client.post(f"{URL}/{item['id']}/return", json={"claim_key": "nobody"}).status_code == 400
    done = client.post(f"{URL}/{item['id']}/return", json={"claim_key": key}).get_json()["data"]
    assert done["status"] == "已領回"
    assert client.post(f"{URL}/{item['id']}/return", json={"claim_key": key}).status_code == 409


def test_expired_items_taken_down(client, login):
    login("student1")
    item = post(client).get_json()["data"]
    lf.expire_old(today=date.today() + timedelta(days=lf.KEEP_DAYS + 1))
    client.post("/api/auth/logout")
    login("student2")
    assert item["id"] not in [r["id"] for r in client.get(URL).get_json()["data"]]  # 別人看不到過期的
    assert client.post(f"{URL}/{item['id']}/claim", json={"note": "我的"}).status_code == 404


def test_withdraw_by_finder_only(client, login):
    login("student1")
    item = post(client).get_json()["data"]
    client.post("/api/auth/logout")
    login("student2")
    assert client.post(f"{URL}/{item['id']}/withdraw").status_code == 404
    client.post("/api/auth/logout")
    login("student1")
    assert client.post(f"{URL}/{item['id']}/withdraw").get_json()["data"]["status"] == "已下架"
