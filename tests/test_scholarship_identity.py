"""獎學金依身分別自動比對：有登記身分別 → 系統判斷；沒登記 → 「系統查不到，請自己勾選」，
系統判斷的和要自己勾的分開；家長看不到身分別；送件時自己勾的條件要勾選確認。
示範資料：S112001 登記中低收入戶、S112002 沒登記 (scholarship_demo.py)。"""
import io

import pytest

import scholarship_apply
from doc_samples import PDF

CLEAN = 11  # 康寧關懷助學金：限低收入戶、中低收入戶 (12/27 清寒助學金改照學校條件，不看身分別)


@pytest.fixture(autouse=True)
def isolated(monkeypatch, tmp_path):
    monkeypatch.setattr(scholarship_apply.deps, "upload_dir", str(tmp_path / "uploads"))
    monkeypatch.setattr(scholarship_apply.deps, "notify_student", lambda sid, subject: True)
    scholarship_apply.DEMO_APPLICATIONS.clear()
    yield
    scholarship_apply.DEMO_APPLICATIONS.clear()


def checklist(client, sid="SCH05"):
    return next(s for s in client.get("/api/campus/scholarships").get_json()["data"] if s["id"] == sid)


def need(item):
    return next(c for c in item["criteria"] if c["id"] == "need")


def test_checklist_splits_system_and_self(client, login):
    login("student1")  # 登記中低收入戶
    c = need(checklist(client))
    assert c["source"] == "system" and c["auto_value"] is True and c["checked"] is True and c["hint"] == ""
    assert "identity" not in c  # 不回傳身分別清單
    login("student2")  # 沒登記
    c = need(checklist(client))
    assert c["source"] == "self" and c["auto_value"] is None and c["hint"] == "系統查不到，請自己勾選"
    other = [x for x in checklist(client)["criteria"] if x["id"] != "need"]
    assert all(x["source"] == "self" for x in other)  # 戶籍、在學：系統沒有資料


def test_parent_never_sees_identity(client, login):
    login("parent1")  # 子女 S112001 有登記身分別
    assert need(checklist(client))["source"] == "self"
    data = client.get("/api/scholarships/match?date=2026-10-01").get_json()
    assert CLEAN in {r["id"] for r in data["identity_hidden"]}
    assert "中低收入戶" not in str(data) or all("中低收入戶" not in str(r.get("checks")) for r in data["eligible"])
    assert not any(c["item"] == "身分別" for r in data["eligible"] + data["partial"] + data["ineligible"] for c in r["checks"])


def test_match_system_judged_vs_self(client, login):
    login("student1")
    r = next(x for x in client.get("/api/scholarships/match?date=2026-10-01").get_json()["eligible"] if x["id"] == CLEAN)
    assert r["self_checks"] == [] and any(c["item"] == "身分別" and c["passed"] for c in r["checks"])
    login("student2")
    r = next(x for x in client.get("/api/scholarships/match?date=2026-10-01").get_json()["confirm"] if x["id"] == CLEAN)
    assert [c["item"] for c in r["self_checks"]] == ["身分別"] and "系統查不到，請自己勾選" in r["self_checks"][0]["reason"]
    assert not any(c["item"] == "身分別" for c in r["checks"])


def test_apply_needs_self_confirm(client, login):
    login("student2")
    url = f"/api/scholarships/{CLEAN}/apply"
    res = client.post(url, data={"files": [(io.BytesIO(PDF), "證明.pdf")]}, content_type="multipart/form-data")
    assert res.status_code == 400 and "請先勾選確認" in res.get_json()["message"]
    res = client.post(url, data={"files": [(io.BytesIO(PDF), "證明.pdf")], "self_confirm": "1"}, content_type="multipart/form-data")
    assert res.status_code == 201, res.get_json()
