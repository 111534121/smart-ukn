"""12/29 個資：獎學金的身分條件 (低收入戶、中低收入戶、身心障礙、原住民…) 平台一律不讀資料庫的身分別，
學生在每一項獎學金旁自己勾選；勾了且成績也符合才算「確定符合」，可以接著線上送件。
勾選只存在學生自己的帳號 (scholarship_self_ticks)，不寫回身分別欄位，老師、家長、承辦人都看不到勾了什麼。
智慧搜尋的獎學金卡片跟獎助學金頁同一套分類。
示範資料：S112001 在示範資料裡登記中低收入戶 (平台不讀)、S112002 沒登記 (scholarship_demo.py)。"""
import io

import pytest

import app as app_module
import scholarship_apply
from doc_samples import PDF

CLEAN = 11  # 康寧關懷助學金（示範）：限低收入戶、中低收入戶，長期受理，本系統線上送件
DATE = "2026-10-01"


@pytest.fixture(autouse=True)
def isolated(monkeypatch, tmp_path):
    monkeypatch.setattr(scholarship_apply.deps, "upload_dir", str(tmp_path / "uploads"))
    monkeypatch.setattr(scholarship_apply.deps, "notify_student", lambda sid, subject: True)
    scholarship_apply.DEMO_APPLICATIONS.clear()
    yield
    scholarship_apply.DEMO_APPLICATIONS.clear()


def match(client):
    return client.get(f"/api/scholarships/match?date={DATE}").get_json()


def find(data, sid=CLEAN):
    for key in ("eligible", "confirm", "partial", "ineligible"):
        for r in data.get(key) or []:
            if r["id"] == sid:
                return key, r
    return None, None


def tick(client, checked=True, sid=CLEAN):
    return client.put(f"/api/scholarships/{sid}/self-tick", json={"checked": checked})


def card(client):
    c = client.post("/api/assistant/ask", json={"question": "獎學金"}).get_json()["card"]
    return c, {g["key"]: g for g in c.get("groups") or []}


@pytest.mark.parametrize("user", ["student1", "student2"])
def test_identity_never_read(client, login, user):
    """有沒有登記身分別都一樣：不顯示「系統已判斷：身分別」，放在要確認，請學生自己勾"""
    login(user)
    key, r = find(match(client))
    assert key == "confirm" and r["self_ticked"] is False
    assert not any("身分" in c["item"] for c in r["checks"])
    sc = [c for c in r["self_checks"] if c.get("identity")]
    assert len(sc) == 1 and "身分條件請自己勾選，正式資格由承辦單位審查" in sc[0]["reason"]
    assert r["tick_items"] == ["符合低收入戶、中低收入戶身分"]


def test_profile_has_no_identity(client):
    for sid in ("S112001", "S112002"):
        profile = app_module.load_scholarship_profile(sid, app_module.datetime.now().date())
        assert "identity_type" not in profile and "identity_demo" not in profile


def test_tick_moves_to_eligible_and_back(client, login):
    login("student2")
    res = tick(client)
    assert res.status_code == 200 and "承辦單位審查" in res.get_json()["message"]
    key, r = find(match(client))
    assert key == "eligible" and r["self_ticked"] is True and r["self_checks"] == []
    assert any(c.get("self") and c["passed"] for c in r["checks"])
    assert tick(client, False).status_code == 200
    assert find(match(client))[0] == "confirm"


def test_tick_is_private(client, login):
    """勾選只存在學生自己的帳號：家長、老師人數統計都不看，也不寫回身分別欄位"""
    from campus.common import store
    login("student1")
    tick(client)
    assert store.data["scholarship_self_ticks"] == {"S112001": [CLEAN]}
    assert app_module.scholarship_match_for("S112001")[CLEAN]["status"] == "要確認"  # 老師統計用：不看勾選
    assert app_module.scholarship_match_for("S112001", with_ticks=True)[CLEAN]["status"] == "確定符合"
    login("parent1")  # 子女 S112001
    data = match(client)
    assert CLEAN in {x["id"] for x in data["identity_hidden"]} and find(data)[0] is None
    assert tick(client).status_code == 403  # 家長不能幫忙勾


def test_apply_needs_tick_first(client, login):
    login("student2")
    files = lambda: {"files": [(io.BytesIO(PDF), "低收入戶證明.pdf")]}  # noqa: E731
    res = client.post(f"/api/scholarships/{CLEAN}/apply", data=files(), content_type="multipart/form-data")
    assert res.status_code == 400 and "請先在這項獎學金旁勾選身分條件" in res.get_json()["message"]
    tick(client)
    res = client.post(f"/api/scholarships/{CLEAN}/apply", data=files(), content_type="multipart/form-data")
    assert res.status_code in (200, 201), res.get_json()
    login("staff1")  # 承辦人看不到身分別，只看到「學生自行勾選」
    mine = next(a for a in client.get("/api/admin/scholarship-applications?status=all").get_json()["data"]
                if a["student_id"] == "S112002")
    assert mine["identity"] == "學生自行勾選身分條件，請核對證明文件"


def test_checklist_identity_is_self(client, login):
    login("student1")
    c = next(x for x in next(s for s in client.get("/api/campus/scholarships").get_json()["data"]
                             if s["id"] == "SCH05")["criteria"] if x["id"] == "need")
    assert c["source"] == "self" and c["auto_value"] is None and c["checked"] is False
    assert c["hint"] == "身分條件請自己勾選，正式資格由承辦單位審查" and "identity" not in c


def test_card_matches_page(client, login):
    """智慧搜尋卡片：符合 = 頁面確定符合；成績符合但身分沒勾 → 看身分；兩邊數字對得起來"""
    login("student2")
    for ticked in (False, True):
        tick(client, ticked)
        data = match(client)
        c, groups = card(client)
        count = {k: g["count"] for k, g in groups.items()}
        assert count.get("ok", 0) == len(data["eligible"])
        assert count.get("ok", 0) + count.get("confirm", 0) + count.get("ident", 0) == len(data["eligible"]) + len(data["confirm"])
        in_ident = any("康寧關懷" in n for n in groups.get("ident", {}).get("names", []))
        in_ok = any("康寧關懷" in x["full"] for x in groups.get("ok", {}).get("items", []))
        assert (in_ok, in_ident) == ((True, False) if ticked else (False, True))
