"""申請與表單以資訊管理科為主 (12/16)：前台只列資管科、17 張科網表單各自的線上辦法、家長線上簽實習同意書、週記可重複送"""
import pytest

import app as app_module
import applications.forms as forms_module
from applications.forms import FORMS, IM_ONLINE, online_mode

URL = "https://im.ukn.edu.tw/p/405-1028-{},c1193.php?Lang=zh-tw"
IM_ROWS = [
    {"item_id": 900, "category_id": None, "category_name": "資訊管理科", "business_name": "06.實習家長同意書",
     "steps_json": [], "required_docs": "", "form_download_url": URL.format(2627), "system_url": "", "audience": "資管科學生"},
    {"item_id": 901, "category_id": None, "category_name": "資訊管理科", "business_name": "08.實習週記",
     "steps_json": [], "required_docs": "", "form_download_url": URL.format(2629), "system_url": "", "audience": "資管科學生"},
    {"item_id": 902, "category_id": None, "category_name": "資訊管理科", "business_name": "02.專題初審申請單",
     "steps_json": [], "required_docs": "", "form_download_url": URL.format(2636), "system_url": "", "audience": "資管科學生"},
    {"item_id": 903, "category_id": None, "category_name": "資訊管理科", "business_name": "03.實習成果封面及側標",
     "steps_json": [], "required_docs": "", "form_download_url": URL.format(5146), "system_url": "", "audience": "資管科學生"},
]


@pytest.fixture
def im_scope(monkeypatch):
    monkeypatch.setattr(forms_module, "FORM_SCOPE_DEPT", "資訊管理科")
    rows = list(app_module.DEMO_CHECKLISTS) + [dict(r) for r in IM_ROWS]
    monkeypatch.setattr(app_module, "DEMO_CHECKLISTS", rows)
    from campus import calendar_ext
    monkeypatch.setattr(calendar_ext.deps, "checklists", rows)  # 表單下載 (/api/campus/forms) 走這份


def test_seventeen_official_forms_all_mapped():
    assert len(IM_ONLINE) == 17
    for name, (mode, value) in IM_ONLINE.items():
        assert mode in ("form", "projects", "reference"), name
        if mode == "form":
            assert value in FORMS and FORMS[value]["office"] == "資訊管理科", name
    other = {"category_name": "教務處 註冊組", "business_name": "06.實習家長同意書"}
    assert online_mode(other) is None  # 只認資管科


def test_front_list_only_shows_im(client, login, im_scope):
    rows = client.get("/api/checklists").get_json()["data"]
    # 12/24：全校通用的線上表單 (停車證 parking_permit_form) 也列在前台
    assert rows and all("資訊管理" in (r["category_name"] or "") or str(r["item_id"]) == "0" or forms_module.in_form_scope(r) and r["form_download_url"] == "/forms/parking_permit_form" for r in rows)
    by_id = {r["item_id"]: r["online"] for r in rows}
    assert by_id[900]["mode"] == "form" and by_id[900]["code"] == "im_intern_parent_consent"
    assert by_id[902]["mode"] == "projects" and by_id[903]["mode"] == "reference"
    # 後台 ?all=1 (行政人員) 看全部處室；學生加 ?all=1 沒用
    assert len(client.get("/api/checklists?all=1").get_json()["data"]) == len(rows)
    login("staff1")
    assert len(client.get("/api/checklists?all=1").get_json()["data"]) > len(rows)
    forms = client.get("/api/campus/forms").get_json()["data"]
    assert forms and all("資訊管理" in f["office"] or f["checklist_id"] == 0 or f["code"] in forms_module.ALWAYS_IN_SCOPE_FORMS for f in forms)


def test_parent_signs_internship_consent(client, login, im_scope):
    login("student1")
    form = client.get("/api/applications/form/900").get_json()
    assert form["title"] == FORMS["im_intern_parent_consent"]["title"]
    fields = {f["key"]: f["example"] for f in form["fields"]}
    res = client.post("/api/applications", json={"item_id": 900, "fields": {**fields, "phone": "0912-345-678"}})
    assert res.status_code == 201, res.get_json()
    app_id = res.get_json()["data"]["id"]
    client.post("/api/auth/logout")

    # 家長關卡：老師、行政人員都不能代簽
    login("staff1")
    assert client.post(f"/api/applications/{app_id}/review", json={"action": "approve"}).status_code == 404
    client.post("/api/auth/logout")

    login("parent1")
    pending = client.get("/api/applications/review").get_json()["data"]
    assert [a["id"] for a in pending] == [app_id]
    mine = next(a for a in client.get("/api/applications/mine").get_json()["data"] if a["id"] == app_id)
    assert mine["can_review"] is True
    res = client.post(f"/api/applications/{app_id}/review", json={"action": "approve"})
    assert res.status_code == 200, res.get_json()
    assert client.post(f"/api/applications/{app_id}/review", json={"action": "approve"}).status_code == 404  # 下一關不是家長
    client.post("/api/auth/logout")

    login("staff1")
    res = client.post(f"/api/applications/{app_id}/review", json={"action": "approve"})
    assert res.status_code == 200 and "完成" in res.get_json()["message"]


def test_weekly_journal_can_be_sent_every_week(client, login, im_scope):
    login("student1")
    fields = {f["key"]: f["example"] for f in client.get("/api/applications/form/901").get_json()["fields"]}
    for week in ("3", "4"):
        res = client.post("/api/applications", json={"item_id": 901, "fields": {**fields, "week": week, "phone": "0912-345-678"}})
        assert res.status_code == 201, res.get_json()


def test_checklist_steps_must_go_in_order(client, login, monkeypatch):
    """防呆：辦理步驟第一步沒勾不能勾後面；取消前面的步驟時後面的一起取消"""
    monkeypatch.setattr(app_module, "DEMO_CHECKLIST_PROGRESS", {})
    row = {"item_id": 950, "category_id": None, "category_name": "資訊管理科", "business_name": "06.實習家長同意書",
           "steps_json": ["一", "二", "三"], "required_docs": "", "form_download_url": "", "system_url": "", "audience": ""}
    monkeypatch.setattr(app_module, "DEMO_CHECKLISTS", list(app_module.DEMO_CHECKLISTS) + [row])
    login("student1")
    post = lambda i, done: client.post("/api/checklist/progress", json={"item_id": 950, "step_index": i, "done": done})
    res = post(1, True)
    assert res.status_code == 400 and "步驟 1" in res.get_json()["message"]
    assert post(0, True).status_code == 200
    assert post(1, True).status_code == 200
    assert post(2, True).get_json()["progress"] == [0, 1, 2]
    # 取消步驟 1 → 步驟 2、3 一起取消
    assert post(0, False).get_json()["progress"] == []


def test_checklists_not_empty_when_no_im_rows(monkeypatch):
    """沒接資料庫的示範資料沒有資管科：前台申辦清單改列全部，不能是空的 (全站功能檢測靠這個)"""
    monkeypatch.setattr(forms_module, "FORM_SCOPE_DEPT", "資訊管理科")
    rows = [r for r in app_module.DEMO_CHECKLISTS if "資訊管理" not in str(r.get("category_name") or "")]
    from campus import calendar_ext
    monkeypatch.setattr(calendar_ext.deps, "checklists", rows)
    monkeypatch.setattr(app_module, "DEMO_CHECKLISTS", rows)
    monkeypatch.setattr(app_module, "get_db_connection", lambda: None)
    data = app_module.app.test_client().get("/api/checklists").get_json()["data"]
    assert len(data) == len([r for r in rows])


def test_checklists_only_im_when_im_rows_exist(im_scope, monkeypatch):
    monkeypatch.setattr(app_module, "get_db_connection", lambda: None)
    data = app_module.app.test_client().get("/api/checklists").get_json()["data"]
    assert data and all("資訊管理" in d["category_name"] or str(d["item_id"]) == "0" or d.get("form_download_url") == "/forms/parking_permit_form" for d in data)


def test_forms_list_marks_which_can_be_signed(im_scope):
    """12/24 表單下載：線上表單標出簽核關卡 (老師／行政人員逐關簽)，專題表單指到專題系統，封面格式這類不用簽"""
    client = app_module.app.test_client()
    data = {f["checklist_id"]: f for f in client.get("/api/campus/forms").get_json()["data"]}
    consent = data[900]["sign"]
    assert consent["mode"] == "online" and consent["item_id"] == 900 and consent["signers"]
    assert all(not s.endswith(("簽核", "核准", "簽章", "收件")) for s in consent["signers"])  # 只留「誰簽」
    assert data[902]["sign"]["mode"] == "system" and data[902]["sign"]["tab"] == "tab-projects"
    assert data[903]["sign"] is None


def test_group_variants_attached_to_project_forms(im_scope):
    """12/24 科網公告附的分組版表單：初審申請單 4 組、期中進度審查申請表 2 組，掛在表單下載的卡片上，分組名稱也搜得到"""
    import json
    from pathlib import Path
    from tools.data_links import data_files
    data = json.loads(Path("campus/form_variants.json").read_text(encoding="utf-8"))["forms"]
    assert len(data["專題初審申請單"]) == 4 and len(data["期中進度審查申請表"]) == 2
    assert all(v["url"].startswith("https://im.ukn.edu.tw/") and v["label"] for vs in data.values() for v in vs)
    assert any(p.replace("\\", "/").endswith("campus/form_variants.json") for p in data_files())  # 每天的連結檢查會掃到
    client = app_module.app.test_client()
    hits = client.get("/api/campus/forms?q=頻道經營").get_json()["data"]
    assert hits and any("頻道經營" in v["label"] for v in hits[0]["variants"])


IM_PROJECT_INTERN_FORMS = ("im_intern_parent_consent", "im_intern_weekly", "im_intern_leave", "im_project_review_reply",
                           "im_project_license", "im_project_change", "im_project_borrow")


def test_project_and_internship_forms_skip_teacher_signing():
    """12/28：專題、實習表單簽核不經過老師，送出直接到下一關；導師只收到已繳交提醒"""
    for code in IM_PROJECT_INTERN_FORMS:
        signers = FORMS[code]["signers"]
        assert signers and all(s["role"] != "老師" for s in signers), code
        assert FORMS[code].get("homeroom_notice") is True, code


def test_weekly_journal_goes_to_office_and_homeroom_sees_it(client, login, im_scope):
    login("student1")
    fields = {f["key"]: f["example"] for f in client.get("/api/applications/form/901").get_json()["fields"]}
    res = client.post("/api/applications", json={"item_id": 901, "fields": {**fields, "phone": "0912-345-678"}})
    assert res.status_code == 201, res.get_json()
    app_id = res.get_json()["data"]["id"]
    mine = next(a for a in client.get("/api/applications/mine").get_json()["data"] if a["id"] == app_id)
    assert "老師" not in str([s.get("role") for s in mine["stages"]])
    client.post("/api/auth/logout")

    login("teacher1")
    assert app_id not in [a["id"] for a in client.get("/api/applications/review").get_json()["data"]]  # 不用導師簽
    assert app_id in [a["id"] for a in client.get("/api/applications/review?status=all").get_json()["data"]]  # 但看得到
    assert client.post(f"/api/applications/{app_id}/review", json={"action": "approve"}).status_code in (403, 404)
    notifs = client.get("/api/notifications").get_json()["data"]
    assert any("已經繳交" in n["title"] and "實習週記" in n["title"] for n in notifs)
    client.post("/api/auth/logout")

    login("staff1")
    res = client.post(f"/api/applications/{app_id}/review", json={"action": "approve"})
    assert res.status_code == 200 and "完成" in res.get_json()["message"]
