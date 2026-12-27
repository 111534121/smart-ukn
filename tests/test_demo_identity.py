"""示範用身分別 (db_migrations/0035，12/29 報告後用 tools/remove_demo_identity.py 移除)：
- 沒登記真實身分別的學生，有示範身分別時由系統自動判斷 (標「示範資料」)
- 用示範身分別：康寧關懷助學金（示範）自動判斷符合 → 線上申請
- 身分別只有學生本人和獎助學金承辦人看得到；家長、智慧搜尋、通知 (identity_based) 不顯示
- 移除後恢復成「系統查不到，請自己勾選」
這裡用 S112002 (沒登記身分別) 模擬 111534130 的示範身分別。"""
import io

import pytest

import app as app_module
import scholarship_apply
from doc_samples import PDF

ROLLING = 11  # 康寧關懷助學金（示範）：限低收入戶、中低收入戶，長期受理
OVERRIDES = {}


@pytest.fixture(autouse=True)
def isolated(monkeypatch, tmp_path):
    monkeypatch.setattr(scholarship_apply.deps, "upload_dir", str(tmp_path / "uploads"))
    monkeypatch.setattr(scholarship_apply.deps, "notify_student", lambda sid, subject: True)
    monkeypatch.setattr(app_module, "demo_identity", lambda sid: OVERRIDES.get(sid, ""))
    OVERRIDES.clear()
    OVERRIDES["S112002"] = "低收入戶"
    scholarship_apply.DEMO_APPLICATIONS.clear()
    yield
    OVERRIDES.clear()
    scholarship_apply.DEMO_APPLICATIONS.clear()


def match(client):
    return client.get("/api/scholarships/match?date=2026-10-01").get_json()


def rolling(data):
    return next(r for r in data["eligible"] + data["confirm"] + data["partial"] + data["ineligible"] if r["id"] == ROLLING)


def test_demo_identity_auto_judged(client, login):
    login("student2")
    r = rolling(match(client))
    assert r in match(client)["eligible"] and r["self_checks"] == [] and r["identity_based"] is True
    check = next(c for c in r["checks"] if c["item"] == "身分別")
    assert check["passed"] and check.get("demo") is True
    assert r["deadline_label"] == "長期受理"
    need = next(c for c in next(s for s in client.get("/api/campus/scholarships").get_json()["data"]
                                if s["id"] == "SCH05")["criteria"] if c["id"] == "need")
    assert need["source"] == "system" and need["auto_value"] is True


def test_real_identity_wins_over_demo(client, login):
    OVERRIDES["S112001"] = "原住民"  # 已登記中低收入戶：用真實資料，不看示範
    login("student1")
    check = next(c for c in rolling(match(client))["checks"] if c["item"] == "身分別")
    assert check["passed"] and not check.get("demo")


def test_demo_apply_and_officer_sees_identity(client, login):
    login("student2")
    res = client.post(f"/api/scholarships/{ROLLING}/apply",
                      data={"files": [(io.BytesIO(PDF), "低收入戶證明.pdf")]}, content_type="multipart/form-data")
    assert res.status_code in (200, 201), res.get_json()
    login("staff1")
    apps = client.get("/api/admin/scholarship-applications?status=all").get_json()["data"]
    mine = next(a for a in apps if a["student_id"] == "S112002")
    assert mine["identity"] == "低收入戶（示範資料）"
    login("admin")  # 系統管理員不看身分別
    apps = client.get("/api/admin/scholarship-applications?status=all").get_json()["data"]
    assert all("identity" not in a for a in apps)


def test_identity_hidden_from_search(client, login):
    """有沒有登記身分別，要看身分的獎學金都只列在「看身分」(只有名稱)，看不出比對結果 (12/27 精簡版)"""
    login("student2")
    q = "獎學金"
    def identity_view():
        card = client.post("/api/assistant/ask", json={"question": q}).get_json()["card"]
        groups = {g["key"]: g for g in card["groups"]}
        assert not any("康寧關懷" in x["full"] for k in ("ok", "near", "confirm") for x in groups.get(k, {}).get("items", []))
        return groups["ident"]["names"], card["first"]
    registered = identity_view()
    OVERRIDES.clear()
    assert registered == identity_view()
    assert "康寧關懷助學金" in registered[0]


def test_remove_restores_self_check(client, login):
    OVERRIDES.clear()  # = tools/remove_demo_identity.py 刪掉示範資料
    login("student2")
    r = rolling(match(client))
    assert [c["item"] for c in r["self_checks"]] == ["身分別"] and "系統查不到，請自己勾選" in r["self_checks"][0]["reason"]
