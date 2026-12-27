"""
獎助學金：資格比對 (差一點符合) → 線上申請上傳文件 → 生輔組審核 → 核准蓋電子章 → 查驗

示範模式 (conftest 讓 MySQL 離線)：student2 (S112002) 符合「測試用操行獎學金」(id 10)，
student1 (S112001) 操行差 2 分且前學期 1 科不及格 → 差一點就符合。
"""
import io
from datetime import date

import pytest

import app as app_module
import scholarship_apply

SCH_ID = 90  # conftest.TEST_SCHOLARSHIP (測試用操行獎學金)
from doc_samples import PDF, PNG  # 真的小 PDF / PNG：證明文件會被打開來自動遮蔽個資


def originals(tmp_path):
    """加密存放的原件 (secure_docs)"""
    folder = tmp_path / "secure_docs"
    return sorted(folder.glob("*.orig.enc")) if folder.exists() else []


@pytest.fixture(autouse=True)
def isolated(monkeypatch, tmp_path):
    notified = []
    monkeypatch.setattr(scholarship_apply.deps, "upload_dir", str(tmp_path / "uploads"))
    monkeypatch.setattr(scholarship_apply.deps, "notify_student", lambda sid, subject: notified.append((sid, subject)) or True)
    scholarship_apply.DEMO_APPLICATIONS.clear()
    yield notified
    scholarship_apply.DEMO_APPLICATIONS.clear()


def upload(client, *files, sch_id=SCH_ID, note=""):
    data = {"files": [(io.BytesIO(content), name) for name, content in files], "note": note}
    return client.post(f"/api/scholarships/{sch_id}/apply", data=data, content_type="multipart/form-data")


# ---------- 資格比對：差一點符合 ----------

# 12/27：學校成績是百分制，條件改比前一學期學業平均 (依學分加權)，不比 GPA (db_migrations/0049)
SCH = {"id": 1, "name": "測試獎學金", "deadline": "2099-12-31", "min_avg": 80, "min_conduct": 85, "no_fail_required": 1}
BASE = {"grade_level": 2, "dept_id": "CS", "conduct_score": 90}


def evaluate(profile=None, fails=0, sch=None):
    profile = dict(profile or {})
    avg = profile.pop("avg", 85)
    stats = {"term": "113-1", "avg": avg, "credits": 18, "fails": fails, "demerits": 0}
    return app_module.evaluate_scholarship(sch or SCH, {**BASE, **profile, "term_stats": stats}, ("113-1", fails), {},
                                           date(2026, 11, 9), False)


@pytest.mark.parametrize("profile, fails, expected", [
    ({}, 0, "確定符合"),
    ({"avg": 77}, 0, "差一點"),             # 剛好差 3 分
    ({"avg": 76.9}, 0, "不符合"),           # 差 3.1 分，差太多
    ({"conduct_score": 82}, 0, "差一點"),   # 差 3 分
    ({"conduct_score": 81}, 0, "不符合"),
    ({}, 1, "差一點"),                     # 前學期 1 科不及格
    ({}, 2, "不符合"),
    ({"avg": 78, "conduct_score": 83}, 1, "差一點"),  # 每一項都只差一點
    ({"avg": 78, "conduct_score": 70}, 0, "不符合"),    # 有一項差很多就不算
    ({"avg": None}, 0, "要確認"),            # 沒有成績資料：系統判斷不了，不算符合也不算不符合
    ({"conduct_score": None}, 0, "要確認"),
    ({"avg": None, "conduct_score": 60}, 0, "不符合"),
])
def test_near_match(profile, fails, expected):
    r = evaluate(profile, fails)
    assert ("差一點" if r["near"] else r["status"]) == expected and (not r["near"] or r["status"] == "不符合")


def test_no_grade_record_needs_confirmation():
    r = app_module.evaluate_scholarship(SCH, dict(BASE), (None, 0), {}, date(2026, 11, 9), False)
    assert r["status"] == "要確認" and [c["item"] for c in r["self_checks"]] == ["學業平均", "前學期無不及格"]


def test_hard_condition_never_partial():
    sch = {**SCH, "departments": "NUR"}
    assert evaluate({"avg": 79}, sch=sch)["status"] == "不符合"


def test_gap_shown_in_reason():
    r = evaluate({"avg": 78.5})
    assert any("還差 1.5 分" in m for m in r["missing"])
    assert "GPA" not in str(r)


def test_demo_students(client, login):
    login("student1")
    # 示範截止日 (migration 0005) 移到下學期後，其他獎學金也還沒截止，所以只確認這一筆在對的分類裡
    assert SCH_ID in [x["id"] for x in client.get("/api/scholarships/match").get_json()["partial"]]
    client.post("/api/auth/logout")
    login("student2")
    assert SCH_ID in [x["id"] for x in client.get("/api/scholarships/match").get_json()["eligible"]]


# ---------- 上傳文件與大小限制 ----------

def test_partial_student_cannot_apply(client, login):
    login("student1")
    res = upload(client, ("a.pdf", PDF))
    assert res.status_code == 400 and "不符合" in res.get_json()["message"]


@pytest.mark.parametrize("files, message", [
    ([], "至少上傳 1 個"),
    ([("a.exe", b"MZ")], "格式不支援"),
    ([("fake.pdf", b"MZ\x90\x00 not a pdf")], "不是真的 PDF"),
    ([("empty.pdf", b"")], "空檔案"),
    ([("big.pdf", b"%PDF" + b"0" * (5 * 1024 * 1024))], "超過 5 MB"),
    ([(f"{i}.pdf", PDF) for i in range(6)], "最多上傳 5 個"),
    ([(f"{i}.pdf", b"%PDF" + b"0" * (4 * 1024 * 1024)) for i in range(4)], "合計超過 15 MB"),
])
def test_upload_rejected(client, login, files, message):
    login("student2")
    res = upload(client, *files)
    assert res.status_code == 400 and message in res.get_json()["message"]
    assert not scholarship_apply.DEMO_APPLICATIONS


def test_per_file_and_total_limits_fit_request_limit():
    assert scholarship_apply.MAX_TOTAL_MB * 1024 * 1024 < app_module.app.config["MAX_CONTENT_LENGTH"]


def test_apply_stores_files_outside_static(client, login, tmp_path):
    login("student2")
    res = upload(client, ("成績單.pdf", PDF), ("低收證明.png", PNG), note="謝謝")
    assert res.status_code == 201, res.get_json()
    data = res.get_json()["data"]
    assert data["status"] == "審核中" and len(data["files"]) == 2
    assert "stored" not in data["files"][0]  # 不回傳存放檔名
    assert len(originals(tmp_path)) == 2 and not (tmp_path / "uploads").exists()
    assert originals(tmp_path)[0].read_bytes() not in (PDF, PNG)  # 原件加密存放
    assert data["files"][0]["redacted"] and data["files"][0]["secure_doc"]
    got = client.get(data["files"][0]["url"])
    assert got.data.startswith(b"%PDF") and got.data != PDF  # 下載拿到的是遮蔽版
    # 同一項不能重複送件
    assert upload(client, ("a.pdf", PDF)).status_code == 409


def test_other_student_cannot_download(client, login):
    login("student2")
    url = upload(client, ("a.pdf", PDF)).get_json()["data"]["files"][0]["url"]
    client.post("/api/auth/logout")
    login("student1")
    assert client.get(url).status_code == 404


# ---------- 審核、電子章、查驗 ----------

def submit_and_login_staff(client, login):
    login("student2")
    app_id = upload(client, ("a.pdf", PDF)).get_json()["data"]["id"]
    client.post("/api/auth/logout")
    login("staff1")  # 生輔組承辦 (教職員)
    return app_id


def review(client, app_id, action, note=""):
    return client.post(f"/api/admin/scholarship-applications/{app_id}/review", json={"action": action, "note": note})


def test_reject_needs_reason(client, login, isolated):
    app_id = submit_and_login_staff(client, login)
    assert review(client, app_id, "reject").status_code == 400
    res = review(client, app_id, "reject", "缺成績單")
    assert res.status_code == 200 and res.get_json()["data"]["stamp"] is None
    assert isolated == [("S112002", "【康寧大學】獎助學金「測試用操行獎學金」申請已退回")]
    # 退回後可以重新送件
    client.post("/api/auth/logout")
    login("student2")
    assert upload(client, ("b.pdf", PDF)).status_code == 201


def test_approve_stamps_and_verifies(client, login, isolated):
    app_id = submit_and_login_staff(client, login)
    assert [a["id"] for a in client.get("/api/admin/scholarship-applications").get_json()["data"]] == [app_id]
    res = review(client, app_id, "approve")
    assert res.status_code == 200
    stamp = res.get_json()["data"]["stamp"]
    assert stamp["no"].startswith("康大學輔字第") and len(stamp["code"]) == 16
    assert isolated[-1][1].endswith("申請已核准")
    # 不能再核准一次
    assert review(client, app_id, "approve").status_code == 409

    cert = client.get(f"/scholarship/applications/{app_id}/certificate")
    assert cert.status_code == 200 and stamp["code"] in cert.get_data(as_text=True)

    client.post("/api/auth/logout")
    check = client.get(f"/api/scholarships/stamp/{stamp['code'].lower()}").get_json()  # 不用登入、不分大小寫
    assert check["valid"] and check["no"] == stamp["no"]
    assert "S112002" not in str(check) and "○" in check["student_name"]

    # 核准後檔案被換掉 → 驗證碼對不上
    scholarship_apply.DEMO_APPLICATIONS[0]["files"][0]["sha256"] = "0" * 64
    assert not client.get(f"/api/scholarships/stamp/{stamp['code']}").get_json()["valid"]


def test_certificate_only_after_approval(client, login):
    app_id = submit_and_login_staff(client, login)
    assert client.get(f"/scholarship/applications/{app_id}/certificate").status_code == 404


# ---------- 申請表範本 ----------

def test_form_template_needs_login(client):
    assert client.get(f"/scholarship/{SCH_ID}/form-template").status_code == 401


def test_form_template_blank_prefills_own_data(client, login):
    login("student2")
    html = client.get(f"/scholarship/{SCH_ID}/form-template").get_data(as_text=True)
    assert "測試用操行獎學金" in html and "S112002" in html
    assert "示範章・僅供參考" not in html and "王小明" not in html


def test_form_template_sample_has_demo_stamp_and_fake_data(client, login):
    login("student2")
    res = client.get(f"/scholarship/{SCH_ID}/form-template?mode=sample")
    html = res.get_data(as_text=True)
    assert res.status_code == 200
    assert "示範章・僅供參考" in html and "王小明" in html
    assert "S112002" not in html  # 範例不放真實學生資料
    assert "核准後" in html       # 說明電子章只在審核通過後才有


def test_form_template_unknown_scholarship(client, login):
    login("student2")
    assert client.get("/scholarship/99999/form-template").status_code == 404


def test_withdraw(client, login):
    login("student2")
    app_id = upload(client, ("a.pdf", PDF)).get_json()["data"]["id"]
    assert client.post(f"/api/scholarships/applications/{app_id}/withdraw", json={}).status_code == 200
    assert client.post(f"/api/scholarships/applications/{app_id}/withdraw", json={}).status_code == 400
    assert client.get("/api/scholarships/applications/mine").get_json()["data"][0]["status"] == "已撤回"


# ---------- 自動暫存：文件還沒備齊先存在帳號裡，下次再進來繼續 (1210 指導老師建議) ----------

def draft_upload(client, *files, sch_id=SCH_ID):
    data = {"files": [(io.BytesIO(content), name) for name, content in files]}
    return client.post(f"/api/scholarships/{sch_id}/draft/files", data=data, content_type="multipart/form-data")


def test_draft_keeps_files_and_note_then_submit_uses_them(client, login, tmp_path):
    login("student2")
    res = draft_upload(client, ("成績單.pdf", PDF))
    assert res.status_code == 200, res.get_json()
    assert client.put(f"/api/scholarships/{SCH_ID}/draft", json={"note": "還差低收證明"}).status_code == 200
    # 重新登入 (換台電腦) 還在
    client.post("/api/auth/logout")
    login("student2")
    drafts = client.get("/api/scholarships/drafts").get_json()["data"]
    assert len(drafts) == 1 and drafts[0]["note"] == "還差低收證明"
    assert [f["name"] for f in drafts[0]["files"]] == ["成績單.pdf"]
    assert "stored" not in drafts[0]["files"][0]
    assert client.get(drafts[0]["files"][0]["url"]).data.startswith(b"%PDF")
    # 補上第二個文件，直接送出：暫存的檔案與備註一起送
    draft_upload(client, ("低收證明.png", PNG))
    res = upload(client, note="")
    assert res.status_code == 201, res.get_json()
    data = res.get_json()["data"]
    assert [f["name"] for f in data["files"]] == ["成績單.pdf", "低收證明.png"] and data["note"] == "還差低收證明"
    assert client.get("/api/scholarships/drafts").get_json()["data"] == []
    # 送出後檔案變成申請附件，不能被刪
    assert len(originals(tmp_path)) == 2


def test_draft_remove_file_and_discard_delete_stored_files(client, login, tmp_path):
    login("student2")
    draft_upload(client, ("a.pdf", PDF), ("b.png", PNG))
    res = client.delete(f"/api/scholarships/{SCH_ID}/draft/files/0")
    assert [f["name"] for f in res.get_json()["data"]["files"]] == ["b.png"]
    assert len(originals(tmp_path)) == 1
    assert client.delete(f"/api/scholarships/{SCH_ID}/draft").status_code == 200
    assert originals(tmp_path) == []
    assert client.get("/api/scholarships/drafts").get_json()["data"] == []
    # 沒有暫存也沒選檔案就送出 → 擋下
    assert upload(client).status_code == 400


def test_draft_limits_count_existing_files(client, login):
    login("student2")
    draft_upload(client, *[(f"{i}.pdf", PDF) for i in range(5)])
    res = draft_upload(client, ("6.pdf", PDF))
    assert res.status_code == 400 and "暫存裡已經有 5 個" in res.get_json()["message"]
    assert draft_upload(client, ("x.pdf", b"not a pdf")).status_code == 400


def test_draft_only_for_students(client, login):
    assert draft_upload(client, ("a.pdf", PDF)).status_code == 401
    login("parent1")
    assert draft_upload(client, ("a.pdf", PDF)).status_code == 403
    assert client.get("/api/scholarships/drafts").get_json()["data"] == []
