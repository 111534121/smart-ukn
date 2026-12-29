"""12/29 班導看得到導師班學生的專題、實習資料，學生送出時班導收到「已繳交」提醒；別班老師看不到也收不到。
示範資料：teacher1 (彭賓鈺) 是資管五忠班導；student1 = S112001 資管五忠；S112004 = 資管四孝 (不是 teacher1 的班)。
涵蓋：線上申辦 7 張專題／實習表單、上傳「校外實習申請」、實習志願序、專題系統 (分組名單、題目初審)。"""
import copy
import io

import pytest

import app as app_module
import applications
import applications.forms as forms_module
from applications.forms import IM_ONLINE
from doc_samples import PDF

FORM_NAMES = [name for name, (mode, _) in IM_ONLINE.items() if mode == "form"]  # 7 張


@pytest.fixture(autouse=True)
def setup(monkeypatch, tmp_path):
    from campus.common import store
    monkeypatch.setenv("CAMPUS_DEMO_DATA", "0")
    monkeypatch.setattr(forms_module, "FORM_SCOPE_DEPT", "資訊管理科")
    rows = list(app_module.DEMO_CHECKLISTS) + [
        {"item_id": 950 + i, "category_id": None, "category_name": "資訊管理科", "business_name": f"{i + 1:02d}.{name}",
         "steps_json": [], "required_docs": "", "form_download_url": "", "system_url": "", "audience": "資管科學生"}
        for i, name in enumerate(FORM_NAMES)]
    monkeypatch.setattr(app_module, "DEMO_CHECKLISTS", rows)
    monkeypatch.setattr(applications, "DEMO_APPLICATIONS", copy.deepcopy(applications.DEMO_APPLICATIONS))
    monkeypatch.setattr(applications.deps, "upload_dir", str(tmp_path / "uploads"))
    monkeypatch.setattr(applications.deps, "seal_dir", str(tmp_path / "seals"))
    with store.lock:
        store.data.pop("im_internship", None)
    yield
    with store.lock:
        store.data.pop("im_internship", None)


def _notifs(client):
    return client.get("/api/notifications").get_json()["data"]


def _submit_form(client, item_id):
    fields = {f["key"]: f["example"] for f in client.get(f"/api/applications/form/{item_id}").get_json()["fields"]}
    res = client.post("/api/applications", json={"item_id": item_id, "fields": {**fields, "phone": "0912-345-678"}})
    assert res.status_code == 201, res.get_json()
    return res.get_json()["data"]["id"]


@pytest.mark.parametrize("idx", range(len(FORM_NAMES)), ids=FORM_NAMES)
def test_homeroom_sees_and_is_notified_for_each_form(client, login, idx):
    login("student1")
    app_id = _submit_form(client, 950 + idx)
    client.post("/api/auth/logout")

    login("teacher1")
    assert app_id in [a["id"] for a in client.get("/api/applications/review?status=all").get_json()["data"]]
    assert app_id not in [a["id"] for a in client.get("/api/applications/review").get_json()["data"]]  # 不用簽
    assert any("已經繳交" in n["title"] and "導師班" in n["title"] for n in _notifs(client))


@pytest.mark.parametrize("idx", range(len(FORM_NAMES)), ids=FORM_NAMES)
def test_other_class_form_hidden_from_teacher(client, login, idx):
    login("S112004")
    app_id = _submit_form(client, 950 + idx)
    client.post("/api/auth/logout")

    login("teacher1")
    assert app_id not in [a["id"] for a in client.get("/api/applications/review?status=all").get_json()["data"]]
    assert not any("已經繳交" in n["title"] for n in _notifs(client))


def _upload_internship(client):
    data = {"type": "internship", "phone": "0912-000-000", "reason": "寒假到實習機構協助網站維護",
            "form": [(io.BytesIO(PDF), "校外實習申請.pdf")]}
    res = client.post("/api/applications/upload", data=data, content_type="multipart/form-data")
    assert res.status_code == 201, res.get_json()
    return res.get_json()["data"]["id"]


def test_internship_application_upload(client, login, monkeypatch):
    import faculty
    monkeypatch.setattr(faculty, "load_profiles", lambda: [])
    login("student1")
    mine = _upload_internship(client)
    client.post("/api/auth/logout")
    login("S112004")
    other = _upload_internship(client)
    client.post("/api/auth/logout")

    login("teacher1")
    seen = [a["id"] for a in client.get("/api/applications/review?status=all").get_json()["data"]]
    assert mine in seen and other not in seen
    titles = [n["title"] for n in _notifs(client) if "已經繳交" in n["title"]]
    assert any("王小明" in t for t in titles) and not any("陳冠宇" in t for t in titles)


def test_internship_choices(client, login):
    for user in ("student1", "S112004"):
        login(user)
        assert client.put("/api/internship/choices", json={"choices": ["IM03", "IM01"]}).status_code == 200
        # 12/29 起沒上傳履歷不能送出：先上傳
        assert client.post("/api/internship/resume", data={"file": (io.BytesIO(PDF), "履歷.pdf")},
                           content_type="multipart/form-data").status_code == 200
        assert client.post("/api/internship/submit").status_code == 200
        client.post("/api/auth/logout")

    login("teacher1")
    res = client.get("/api/internship/advisees")
    assert res.status_code == 200, res.get_json()
    rows = {r["student_id"]: r for r in res.get_json()["data"]["students"]}
    assert rows["S112001"]["status"] == "已送科助" and rows["S112001"]["choices"] and "S112004" not in rows
    titles = [n["title"] for n in _notifs(client)]
    assert any("導師班" in t and "王小明" in t and "實習志願" in t for t in titles)
    assert not any("陳冠宇" in t for t in titles)


def test_project_team_and_proposal_notify_advisor(client, login):
    """專題系統：送分組名單、題目初審 → 指導老師 (這裡剛好也是班導) 收到提醒、看得到這組"""
    login("student1")
    res = client.post("/api/projects/teams", json={"name": "測試組", "members": ["S112002"], "advisor": "彭賓鈺"})
    assert res.status_code in (200, 201), res.get_json()
    team_id = res.get_json()["data"]["id"]
    client.post("/api/auth/logout")

    login("teacher1")
    assert any("專題指導邀請" in n["title"] for n in _notifs(client))
    assert client.post(f"/api/projects/teams/{team_id}/advisor-decision", json={"action": "accept"}).status_code == 200
    client.post("/api/auth/logout")

    login("student1")
    data = {"form": (io.BytesIO(PDF), "申請單.pdf"), "topic": "校園活動報名系統"}
    res = client.post(f"/api/projects/teams/{team_id}/stages/proposal/submit", data=data, content_type="multipart/form-data")
    assert res.status_code == 200, res.get_json()
    client.post("/api/auth/logout")

    login("teacher1")
    assert any("題目初審" in n["title"] and "待審" in n["title"] for n in _notifs(client))
    assert team_id in [t["id"] for t in client.get("/api/projects/advising").get_json()["data"]["teams"]]
