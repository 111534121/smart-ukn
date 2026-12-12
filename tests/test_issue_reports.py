"""問題反映：任何人都能回報網站的問題，管理員在後台處理，處理完回報的人看得到結果"""
import io

import pytest

from campus import issue_reports


@pytest.fixture(autouse=True)
def reset_rate_limit():
    issue_reports._recent.clear()


def report(client, **over):
    return client.post("/api/campus/issue-reports", json={
        "kind": "資料過期", "description": "獎學金截止日期好像是去年的", "page": "/#scholarships", "feature": "獎助學金", **over})


def test_anyone_can_report_and_validation(client):
    assert report(client).status_code == 200            # 未登入也可以
    assert report(client, kind="抱怨").status_code == 400
    assert report(client, description="  ").status_code == 400


def test_full_flow_reporter_sees_admin_reply(client, login):
    login("student1")
    rid = report(client).get_json()["data"]["id"]
    mine = client.get("/api/campus/issue-reports/mine").get_json()["data"]
    assert any(r["id"] == rid and r["status"] == "待處理" for r in mine)

    # 學生不能進後台
    assert client.get("/api/admin/issue-reports").status_code == 403
    assert client.put(f"/api/admin/issue-reports/{rid}", json={"status": "已處理"}).status_code == 403

    client.post("/api/auth/logout")
    login("admin")
    data = client.get("/api/admin/issue-reports").get_json()
    item = next(r for r in data["data"] if r["id"] == rid)
    assert item["page"] == "/#scholarships" and item["feature"] == "獎助學金" and item["reporter_role"] == "學生"
    assert client.put(f"/api/admin/issue-reports/{rid}", json={"status": "不存在"}).status_code == 400
    res = client.put(f"/api/admin/issue-reports/{rid}", json={"status": "已處理", "admin_note": "已更新成 115-2 的日期"})
    assert res.status_code == 200

    client.post("/api/auth/logout")
    login("student1")
    done = next(r for r in client.get("/api/campus/issue-reports/mine").get_json()["data"] if r["id"] == rid)
    assert done["status"] == "已處理" and done["admin_note"] == "已更新成 115-2 的日期"


def test_screenshot_must_be_real_image(client):
    fake = (io.BytesIO(b"MZ\x90\x00 this is an exe"), "shot.png")
    res = client.post("/api/campus/issue-reports", data={"kind": "功能壞掉", "description": "按鈕按了沒反應", "screenshot": fake},
                      content_type="multipart/form-data")
    assert res.status_code == 400 and "不是真的圖片" in res.get_json()["message"]


def test_rate_limited(client):
    codes = [report(client).status_code for _ in range(issue_reports.RATE_LIMIT + 1)]
    assert codes[-1] == 429 and codes[0] == 200
