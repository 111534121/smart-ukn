"""12/27 實習單位換成資管科官網「實習合作單位一覽表」38 個 + 志願不能重複 (畫面擋、後端也擋)
- 舊的 8 個虛構單位與「資訊暨圖書中心（校內）」拿掉；有學生填過的舊單位先備份、標「已下架」，不直接刪
- 重複志願的錯誤訊息要講是第幾志願和第幾志願；已經存了重複的舊資料，打開時提示、不能送出
"""
import json
import os

import pytest

import im_projects



def _resume(client):
    """12/29 起沒上傳履歷不能送出實習志願：送出前先上傳"""
    import io
    from doc_samples import PDF
    r = client.post("/api/internship/resume", data={"file": (io.BytesIO(PDF), "履歷.pdf")}, content_type="multipart/form-data")
    assert r.status_code == 200, r.get_json()

@pytest.fixture(autouse=True)
def fresh_internship(monkeypatch):
    from campus.common import store
    with store.lock:
        store.data.pop("im_internship", None)
    monkeypatch.setenv("CAMPUS_DEMO_DATA", "0")
    yield
    with store.lock:
        store.data.pop("im_internship", None)


def put(client, choices):
    return client.put("/api/internship/choices", json={"choices": choices})


def test_duplicate_message_names_both_positions(client, login):
    login("student1")
    r = put(client, ["IM05", "", "IM05", "", ""])
    assert r.status_code == 400 and "第 1 志願和第 3 志願重複" in r.get_json()["message"]
    r = put(client, ["", "IM02", "IM07", "", "IM07"])
    assert r.status_code == 400 and "第 3 志願和第 5 志願重複" in r.get_json()["message"]
    assert put(client, ["", "", "", "", ""]).status_code == 400          # 全部不選
    r = put(client, ["IM05", "", "IM09", "", ""])                        # 中間清空的志願可以
    assert r.status_code == 200
    assert client.get("/api/internship/mine").get_json()["data"]["choices"] == ["IM05", "IM09"]


def _legacy_store(choices):
    from campus.common import store
    old = [{"id": f"S0{i}", "name": f"舊單位{i}（虛構）", "role": "助理", "slots": 2} for i in range(1, 7)]
    old.append({"id": "S07", "name": "康寧大學資訊暨圖書中心（校內）", "role": "維護", "slots": 2})
    old.append({"id": "S08", "name": "舊單位8（虛構）", "role": "助理", "slots": 2})
    old.append({"id": "S09", "name": "科助自己加的單位", "role": "助理", "slots": 1})
    with store.lock:
        store.data["im_internship"] = {"sites": old, "choices": choices, "resumes": {}}


def test_migration_backs_up_and_keeps_picked_legacy_as_retired(client, login):
    from campus.common import store
    _legacy_store({"S112001": {"choices": ["S02", "S09"], "status": "草稿", "updated_at": "2026-12-01 10:00"}})
    login("student1")
    d = client.get("/api/internship/mine").get_json()["data"]
    ids = [s["id"] for s in d["sites"]]
    assert ids[:38] == [f"IM{i:02d}" for i in range(1, 39)]
    assert "S02" in ids and "S09" in ids                     # 有人選的舊單位、科助自己加的保留
    assert not any(x in ids for x in ("S01", "S03", "S07", "S08"))  # 沒人選的虛構／校內單位拿掉
    old = next(s for s in d["sites"] if s["id"] == "S02")
    assert old["retired"] is True and not next(s for s in d["sites"] if s["id"] == "S09")["retired"]
    assert d["choices"] == ["S02", "S09"]                    # 學生的志願沒被動
    data = store.data["im_internship"]
    path = os.path.join(os.path.dirname(store.path), data["sites_backup"])
    with open(path, encoding="utf-8") as f:
        backup = json.load(f)
    assert len(backup["sites"]) == 9 and backup["choices"]["S112001"]["choices"] == ["S02", "S09"]
    # 已下架的不能再存、也不能送出
    assert put(client, ["S02"]).status_code == 400
    r = client.post("/api/internship/submit", json={})
    assert r.status_code == 409 and "下架" in r.get_json()["message"]
    # 再讀一次不會重複搬移
    assert client.get("/api/internship/mine").get_json()["data"]["sites"][38]["id"] == "S02"
    # 科助新增的單位 id 從現有最大號往後，不會用回舊號
    login("staff1")
    r = client.post("/api/internship/sites", json={"name": "新單位", "role": "助理"})
    assert r.get_json()["data"]["id"] == "S10"


def test_stored_duplicates_are_flagged_and_cannot_be_submitted(client, login):
    from campus.common import store
    login("student1")
    client.get("/api/internship/mine")  # 建好官網清單
    with store.lock:
        store.data["im_internship"]["choices"]["S112001"] = {"choices": ["IM04", "IM10", "IM04"], "status": "草稿", "updated_at": "x"}
    d = client.get("/api/internship/mine").get_json()["data"]
    assert d["duplicate"] == "第 1 志願和第 3 志願重複"
    r = client.post("/api/internship/submit", json={})
    assert r.status_code == 409 and "第 1 志願和第 3 志願重複" in r.get_json()["message"]
    assert put(client, ["IM04", "IM10", "IM11"]).status_code == 200
    assert client.get("/api/internship/mine").get_json()["data"]["duplicate"] == ""
    _resume(client)
    assert client.post("/api/internship/submit", json={}).status_code == 200


def test_new_store_has_no_fictional_units(client, login):
    login("teacher1")
    d = client.get("/api/internship/overview").get_json()["data"]
    assert len(d["sites"]) == 38 and d["source"]["name"] == "資管科官網 校外實習頁"
    assert not any("虛構" in s["name"] or "校內" in s["name"] for s in d["sites"])
