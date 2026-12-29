"""示範用校內獎學金「康寧關懷助學金（示範）」：長期受理 (沒有截止日)、限低收／中低收，
本系統線上申請完整流程：學生自己勾身分條件 (12/29 個資，平台不讀身分別) → 上傳文件 → 承辦審核 → 核定 (電子章)。"""
import io

import pytest

import scholarship_apply
from doc_samples import PDF

NAME = "康寧關懷助學金（示範）"


@pytest.fixture(autouse=True)
def isolated(monkeypatch, tmp_path):
    monkeypatch.setattr(scholarship_apply.deps, "upload_dir", str(tmp_path / "uploads"))
    monkeypatch.setattr(scholarship_apply.deps, "notify_student", lambda sid, subject: True)
    scholarship_apply.DEMO_APPLICATIONS.clear()
    yield
    scholarship_apply.DEMO_APPLICATIONS.clear()


def demo_item(client, date="2026-10-01"):
    data = client.get(f"/api/scholarships/match?date={date}").get_json()
    return data, next((r for r in data["confirm"] if r["name"] == NAME), None)  # 身分條件還沒勾 → 要確認


def test_rolling_never_expires(client, login):
    login("student1")  # 登記中低收入戶
    _, r = demo_item(client, "2099-12-31")
    assert r and r["rolling"] and r["deadline"] is None and r["deadline_label"] == "長期受理"
    assert r["days_left"] is None and r["is_urgent"] is False
    assert r["apply"]["mode"] == "本系統" and "長期受理" in r["apply"]["steps"][-1]
    item = next(s for s in client.get("/api/campus/scholarships").get_json()["data"] if s["name"] == NAME)
    assert item["deadline_label"] == "長期受理" and item["expired"] is False and item["can_check"] is True
    assert item["internal_id"] == r["id"]
    need = next(c for c in item["criteria"] if c["id"] == "need")
    assert need["source"] == "self" and need["auto_value"] is None  # 12/29 個資：平台不讀身分別，學生自己勾


def test_full_online_flow(client, login):
    login("student1")
    _, r = demo_item(client)
    assert client.put(f"/api/scholarships/{r['id']}/self-tick", json={"checked": True}).status_code == 200  # 自己勾身分條件
    res = client.post(f"/api/scholarships/{r['id']}/apply", data={"files": [(io.BytesIO(PDF), "中低收入戶證明.pdf")]},
                      content_type="multipart/form-data")
    assert res.status_code == 201, res.get_json()
    app_id = res.get_json()["data"]["id"]
    assert client.get("/api/scholarships/applications/mine").get_json()["data"][0]["status"] == "審核中"
    login("staff1")
    assert app_id in [a["id"] for a in client.get("/api/admin/scholarship-applications").get_json()["data"]]
    res = client.post(f"/api/admin/scholarship-applications/{app_id}/review", json={"action": "approve"})
    assert res.status_code == 200 and res.get_json()["data"]["status"] == "已核准"
    assert res.get_json()["data"]["stamp"]["no"]
    login("student1")
    assert client.get("/api/scholarships/applications/mine").get_json()["data"][0]["status"] == "已核准"


def test_admin_can_save_rolling(client, login):
    import app as app_module
    fields, err = app_module._clean_scholarship_payload({"name": "測試長期受理", "provider": "校內", "deadline": ""})
    assert err is None and fields["deadline"] is None
    assert app_module._clean_scholarship_payload({"name": "x", "deadline": "2027/01/01"})[1]
