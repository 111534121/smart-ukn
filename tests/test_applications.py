"""線上申辦進度 (送出 → 逐關簽核 → 完成 / 退回) 與申請表單下載"""
import copy
import io
import os

import pytest

import applications
from doc_samples import PNG as REAL_PNG


@pytest.fixture(autouse=True)
def fresh_apps(monkeypatch, tmp_path):
    monkeypatch.setattr(applications, "DEMO_APPLICATIONS", copy.deepcopy(applications.DEMO_APPLICATIONS))
    # 上傳的申請表、老師章寫到暫存資料夾，不動 data/
    monkeypatch.setattr(applications.deps, "upload_dir", str(tmp_path / "uploads"))
    monkeypatch.setattr(applications.deps, "seal_dir", str(tmp_path / "seals"))


WITHDRAW_FIELDS = {"phone": "0912-000-000", "semester": "115-1", "course_code": "CS201", "course_name": "資料結構",
                   "credits": "3", "teacher": "林老師", "reason": "跟不上進度"}


def submit(client, item_id=1, fields=None):
    return client.post("/api/applications", json={"item_id": item_id, "fields": fields or WITHDRAW_FIELDS})


def test_form_pages_blank_example_and_word(client):
    blank = client.get("/forms/course_withdraw_form")
    assert blank.status_code == 200 and "學生課程停修申請單" in blank.get_data(as_text=True)
    assert "資料結構" not in blank.get_data(as_text=True)

    example = client.get("/forms/course_withdraw_form?example=1").get_data(as_text=True)
    assert "資料結構" in example and "填寫小提醒" in example

    doc = client.get("/forms/course_withdraw_form?download=doc&example=1")
    assert doc.status_code == 200 and doc.mimetype == "application/msword"
    assert "attachment" in doc.headers["Content-Disposition"]
    assert client.get("/forms/no_such_form").status_code == 404


def test_student_sees_stepper_for_demo_application(client, login):
    login("student1")
    apps = client.get("/api/applications/mine").get_json()["data"]
    withdraw = next(a for a in apps if a["id"] == 1)
    assert [s["state"] for s in withdraw["steps"]] == ["done", "done", "current", "pending", "pending", "pending"]
    assert "導師簽核" in withdraw["summary"]


def test_submit_requires_fields_and_blocks_duplicates(client, login):
    login("student2")
    res = submit(client, fields={"phone": "0912"})
    assert res.status_code == 400 and "停修原因" in res.get_json()["message"]
    res = submit(client)
    assert res.status_code == 201
    data = res.get_json()["data"]
    assert data["current_stage"] == 1 and data["steps"][1]["state"] == "current"
    assert submit(client).status_code == 409  # 同一項目已經有一張審核中


def test_full_approval_flow_with_roles(client, login, offline_db):
    login("student2")  # 資管四忠，導師是 teacher1
    app_id = submit(client).get_json()["data"]["id"]

    client.post("/api/auth/logout")
    login("teacher1")
    pending = client.get("/api/applications/review").get_json()["data"]
    assert any(a["id"] == app_id for a in pending)
    assert client.post(f"/api/applications/{app_id}/review", json={"action": "reject"}).status_code == 400  # 退回要寫原因
    for _ in range(2):  # 任課教師 (林老師沒帳號 → 導師簽)、導師
        assert client.post(f"/api/applications/{app_id}/review", json={"action": "approve"}).status_code == 200
    # 第 3 關科主任 (教師名錄查得到、沒有帳號) 由科辦代為送簽，不落回導師；第 4 關課務組老師也不能審
    assert client.post(f"/api/applications/{app_id}/review", json={"action": "approve"}).status_code == 404

    client.post("/api/auth/logout")
    login("staff1")
    assert client.post(f"/api/applications/{app_id}/review", json={"action": "approve"}).status_code == 200  # 科主任 (科辦代簽)
    res = client.post(f"/api/applications/{app_id}/review", json={"action": "approve"}).get_json()
    assert res["data"]["status"] == "已完成" and res["data"]["progress_percent"] == 100
    assert offline_db, "完成時要通知學生"


def test_review_stamp_coordinates(client, login):
    login("student2")
    app_id = submit(client).get_json()["data"]["id"]
    client.post("/api/auth/logout")
    login("teacher1")
    url = f"/api/applications/{app_id}/review"
    pos = dict(page=1, x=100, y=1240, width=248, height=158, pageWidth=1240, pageHeight=1754)
    assert client.post(url, json={"action": "approve", "stamp_position": dict(pos, x=9999)}).status_code == 400
    res = client.post(url, json={"action": "approve", "stamp_position": pos}).get_json()
    assert res["data"]["history"][-1]["stamp"]["seal"]["position"] == pos


def test_approve_stamps_and_forwards_to_next_reviewer(client, login):
    login("student2")
    app_id = submit(client).get_json()["data"]["id"]
    client.post("/api/auth/logout")
    login("teacher1")
    res = client.post(f"/api/applications/{app_id}/review", json={"action": "approve", "note": "同意"}).get_json()
    assert "已蓋章" in res["message"] and "送交下一關「導師簽核」" in res["message"]
    stamp = res["data"]["history"][-1]["stamp"]
    assert stamp["name"] == "任課教師簽核" and stamp["by"] == "彭賓鈺 老師" and len(stamp["code"]) == 12
    assert res["data"]["stamp_count"] == 1 and res["data"]["next_stage"] == "科主任簽核"
    assert "等待導師班老師蓋章" in res["data"]["summary"]

    html = client.get(f"/applications/{app_id}/signed").get_data(as_text=True)
    assert stamp["code"] in html and "待蓋章" in html and "跟不上進度" in html
    client.post("/api/auth/logout")
    login("staff1")
    logs = client.get("/api/admin/audit-logs?table_name=approval").get_json()["data"]
    entry = next(r for r in logs if r["record_id"] == f"apps-{app_id}" and r["action_type"]=="SIGN_STAFF")
    assert entry["after_json"]["account"] == "teacher1"
    assert entry["after_json"]["seal"] == stamp["seal"]
    assert entry["changed_at"] and entry["ip_address"]

    client.post("/api/auth/logout")
    check = client.get(f"/api/applications/stamp/{stamp['code'].lower()}").get_json()  # 不用登入
    assert check["valid"] and check["stage"] == "任課教師簽核" and "○" in check["student_name"]

    # 蓋章後申請內容被改 → 章失效
    target = next(a for a in applications.DEMO_APPLICATIONS if a["id"] == app_id)
    target["fields"]["reason"] = "被偷改"
    assert not client.get(f"/api/applications/stamp/{stamp['code']}").get_json()["valid"]


def test_reject_does_not_stamp(client, login):
    login("student2")
    app_id = submit(client).get_json()["data"]["id"]
    client.post("/api/auth/logout")
    login("teacher1")  # 第 1 關是老師關卡，只有老師本人 (這裡落到班導) 能審，處室不能代簽
    res = client.post(f"/api/applications/{app_id}/review", json={"action": "reject", "note": "缺附件"}).get_json()
    assert "stamp" not in res["data"]["history"][-1] and res["data"]["stamp_count"] == 0


def test_signed_form_access(client, login):
    assert client.get("/applications/1/signed").status_code == 401
    login("student2")  # 申請 1 是王小明的
    assert client.get("/applications/1/signed").status_code == 404
    client.post("/api/auth/logout")
    login("student1")
    html = client.get("/applications/1/signed").get_data(as_text=True)
    assert "系統加上電子章前核准" in html  # 舊的示範資料核准時沒有章
    client.post("/api/auth/logout")
    login("parent1")
    assert client.get("/applications/1/signed").status_code == 200


def test_teacher_cannot_review_other_class(client, login):
    applications.DEMO_APPLICATIONS.append({**copy.deepcopy(applications.DEMO_APPLICATIONS[0]), "id": 99, "student_id": "S112004"})
    login("teacher1")  # S112004 是資管四孝，不是 teacher1 的導師班
    assert client.post("/api/applications/99/review", json={"action": "approve"}).status_code == 404
    assert all(a["id"] != 99 for a in client.get("/api/applications/review?status=all").get_json()["data"])


def test_reject_then_withdraw_rules(client, login):
    login("student2")
    app_id = submit(client).get_json()["data"]["id"]
    client.post("/api/auth/logout")
    login("teacher1")
    res = client.post(f"/api/applications/{app_id}/review", json={"action": "reject", "note": "成績單沒附"}).get_json()
    assert res["data"]["status"] == "已退回" and res["data"]["steps"][1]["state"] == "rejected"

    client.post("/api/auth/logout")
    login("student2")
    assert client.post(f"/api/applications/{app_id}/withdraw").status_code == 400  # 已退回不能撤回
    assert submit(client).status_code == 201  # 退回後可以重新送出


def test_feature_map_admin_only_and_traces_tables(client, login):
    assert client.get("/admin/feature-map").status_code == 401
    login("student1")
    assert client.get("/admin/feature-map").status_code == 403
    client.post("/api/auth/logout")
    login("admin", "123456")
    html = client.get("/admin/feature-map").get_data(as_text=True)
    assert "online_applications" in html and "applications/__init__.py" in html
    assert "COURSE_MAP_SQL" in html  # SQL 寫在模組常數也追得到


def test_parent_can_view_but_not_submit(client, login):
    login("parent1")
    assert client.get("/api/applications/mine").get_json()["data"]
    assert submit(client).status_code == 403


def test_upload_application_form_code_upload_and_item_id_zero(client, login):
    # 測試自主上傳申請表 (item_id: 0, form_code: 'upload')
    login("student2")
    form_res = client.get("/api/applications/form/0")
    assert form_res.status_code == 200
    form_data = form_res.get_json()
    assert form_data["form_code"] == "upload"

    # 送出自訂上傳申請表
    upload_payload = {
        "item_id": 0,
        "form_code": "upload",
        "business_name": "英文能力證明抵免申請",
        "fields": {
            "phone": "0912-345-678",
            "file_url": "/uploads/application_cert_proof.pdf",
            "file_name": "多益證書成績單.pdf",
            "file_size": 204800,
            "description": "已取得多益 750 分證書，申請外語抵免。"
        }
    }
    submit_res = client.post("/api/applications", json=upload_payload)
    assert submit_res.status_code == 201
    app_data = submit_res.get_json()["data"]
    assert app_data["item_id"] == 0
    assert app_data["form_code"] == "upload"
    assert app_data["business_name"] == "英文能力證明抵免申請"
    assert app_data["fields"]["file_url"] == "/uploads/application_cert_proof.pdf"
    assert app_data["fields"]["file_name"] == "多益證書成績單.pdf"

    # 學生在我的申請中可看到這筆
    my_res = client.get("/api/applications/mine")
    assert my_res.status_code == 200
    my_apps = my_res.get_json()["data"]
    upload_app = next(a for a in my_apps if a["id"] == app_data["id"])
    assert upload_app["item_id"] == 0
    assert upload_app["form_code"] == "upload"

    # 教職員 (staff1) 進行審核核准
    client.post("/api/auth/logout")
    login("staff1")
    review_res = client.post(f"/api/applications/{app_data['id']}/review", json={"action": "approve"})
    assert review_res.status_code == 200
    assert review_res.get_json()["data"]["status"] == "已完成"
# ---------- 學生上傳自己的申請表、老師章 ----------

from doc_samples import PDF
PNG = REAL_PNG


def upload(client, type="resume", files=None, **form):
    data = {"type": type, "phone": "0912-000-000", "reason": "寒假實習", **form}
    data["files"] = files if files is not None else [(io.BytesIO(PDF), "實習申請.pdf")]
    return client.post("/api/applications/upload", data=data, content_type="multipart/form-data")


def test_upload_options_list_types_with_fixed_stages(client):
    types = client.get("/api/applications/upload-options").get_json()["types"]
    resume = next(t for t in types if t["key"] == "resume")
    assert resume["name"] == "復學申請" and [s["name"] for s in resume["stages"]] == ["導師簽章", "教務處註冊組"]
    assert all(t["stages"] for t in types)


def test_upload_validates_type_and_files(client, login):
    login("student2")
    assert upload(client, type="").status_code == 400
    assert upload(client, type="no_such").status_code == 400
    res = upload(client, files=[(io.BytesIO(b"MZ fake exe"), "form.pdf")])
    assert res.status_code == 400 and "不是真的 PDF" in res.get_json()["message"]
    assert upload(client, files=[(io.BytesIO(PDF), "a.docx")]).status_code == 400
    assert upload(client, phone="").status_code == 400


def _real_jpg():
    """證件照會被打開來自動遮蔽個資，要用真的 JPG"""
    from PIL import Image
    buf = io.BytesIO()
    Image.new("RGB", (60, 80), (230, 230, 230)).save(buf, "JPEG")
    return buf.getvalue()


JPG = _real_jpg()


def upload_slots(client, type="resume", form=None, photo=None, attachments=None):
    """新版三格上傳：form (申請表，只收 PDF)、photo (證件照)、attachments (其他附件)"""
    data = {"type": type, "phone": "0912-000-000", "reason": "測試"}
    if form is not None:
        data["form"] = form
    if photo is not None:
        data["photo"] = photo
    if attachments is not None:
        data["attachments"] = attachments
    return client.post("/api/applications/upload", data=data, content_type="multipart/form-data")


def test_photo_cannot_be_uploaded_as_the_form(client, login):
    """學生拿一張照片充當申請表要被擋下 (新版欄位、舊版 files 欄位都一樣)"""
    login("student2")
    for res in (upload_slots(client, form=[(io.BytesIO(JPG), "自拍.jpg")]),
                upload(client, files=[(io.BytesIO(JPG), "自拍.jpg"), (io.BytesIO(PDF), "表.pdf")])):
        assert res.status_code == 400 and "申請表只收 PDF" in res.get_json()["message"]
    assert upload_slots(client, form=[(io.BytesIO(PNG), "表.png")]).status_code == 400
    res = upload_slots(client, form=[(io.BytesIO(PDF), "表1.pdf"), (io.BytesIO(PDF), "表2.pdf")])
    assert res.status_code == 400 and "只能上傳 1 個" in res.get_json()["message"]
    assert upload_slots(client).status_code == 400  # 沒有申請表


def test_photo_required_only_for_types_that_need_it(client, login):
    login("student2")
    opts = {t["key"]: t for t in client.get("/api/applications/upload-options").get_json()["types"]}
    assert opts["student_card"]["photos"] == ["2 吋證件照"] and opts["resume"]["photos"] == []
    assert opts["student_card"]["attachments"] == ["補發費用收據"]  # 證件照有自己的欄位，不重複列在附件

    form = lambda: [(io.BytesIO(PDF), "補發.pdf")]
    # 學生證補發：沒附照片、照片欄放 PDF 都擋
    res = upload_slots(client, type="student_card", form=form())
    assert res.status_code == 400 and "2 吋證件照" in res.get_json()["message"]
    res = upload_slots(client, type="student_card", form=form(), photo=[(io.BytesIO(PDF), "照片.pdf")])
    assert res.status_code == 400 and "證件照請上傳 JPG 或 PNG" in res.get_json()["message"]
    # 不用照片的申請硬塞照片：擋
    res = upload_slots(client, type="resume", form=form(), photo=[(io.BytesIO(JPG), "a.jpg")])
    assert res.status_code == 400 and "不用附證件照" in res.get_json()["message"]

    # 正確：申請表 PDF + 證件照 JPG + 附件 (照片也可以)
    res = upload_slots(client, type="student_card", form=form(), photo=[(io.BytesIO(JPG), "大頭照.jpg")],
                       attachments=[(io.BytesIO(REAL_PNG), "收據.png")])
    assert res.status_code == 201, res.get_json()
    files = res.get_json()["data"]["files"]
    assert [(f["slot"], f["label"], f["name"]) for f in files] == [
        ("form", "申請表", "補發.pdf"), ("photo", "2 吋證件照", "大頭照.jpg"), ("attachment", "附件", "收據.png")]


def test_attachment_limit(client, login):
    login("student2")
    res = upload_slots(client, form=[(io.BytesIO(PDF), "表.pdf")],
                       attachments=[(io.BytesIO(PDF), f"{i}.pdf") for i in range(4)])
    assert res.status_code == 400 and "其他附件最多 3 個" in res.get_json()["message"]


def test_student_cannot_pick_own_stages(client, login):
    login("student2")
    res = upload(client, route=["cashier"], title="自己取的名字")  # 舊參數一律忽略
    data = res.get_json()["data"]
    assert res.status_code == 201 and data["business_name"] == "復學申請"
    assert data["route_keys"] == ["advisor", "registry"]


def test_upload_flows_through_chosen_stages_with_personal_seals(client, login):
    login("student2")  # 資管四忠，導師是 teacher1
    res = upload(client)
    assert res.status_code == 201
    data = res.get_json()["data"]
    assert [s["name"] for s in data["steps"]] == ["線上送出", "導師簽章", "教務處註冊組", "完成"]
    assert data["is_upload"] and data["files"][0]["name"] == "實習申請.pdf"
    assert "_files" not in data["fields"]  # 存檔名不外流
    app_id = data["id"]
    assert client.get(data["files"][0]["url"]).data == PDF

    # 老師上傳自己的印章圖，再核准 → 申請表上蓋的是這張圖
    client.post("/api/auth/logout")
    login("teacher1")
    assert client.get("/api/seals/mine").get_json()["type"] == "name"
    bad = client.post("/api/seals/mine", data={"seal": (io.BytesIO(b"not image"), "seal.png")}, content_type="multipart/form-data")
    assert bad.status_code == 400
    ok = client.post("/api/seals/mine", data={"seal": (io.BytesIO(PNG), "seal.png")}, content_type="multipart/form-data")
    assert ok.status_code == 200 and client.get("/api/seals/mine").get_json()["type"] == "image"
    res = client.post(f"/api/applications/{app_id}/review", json={"action": "approve"}).get_json()
    stamp = res["data"]["history"][-1]["stamp"]
    assert stamp["seal"]["type"] == "image" and "教務處註冊組" in res["message"]
    assert client.get(f"/applications/{app_id}/seal/1").data == PNG

    # 換回系統刻的章：已經蓋好的那關仍是原本的圖
    assert client.delete("/api/seals/mine").status_code == 200
    assert client.get(f"/applications/{app_id}/seal/1").data == PNG

    # 行政人員沒上傳過 → 蓋系統依姓名刻的章
    client.post("/api/auth/logout")
    login("staff1")
    res = client.post(f"/api/applications/{app_id}/review", json={"action": "approve"}).get_json()
    assert res["data"]["status"] == "已完成"
    seal = res["data"]["history"][-1]["stamp"]["seal"]
    assert seal["type"]=="name" and seal["text"]=="周立威"
    assert seal["audit"]["code"]==res["signature_code"]
    html = client.get(f"/applications/{app_id}/signed").get_data(as_text=True)
    assert "復學申請" in html and "實習申請.pdf" in html and "周立威的印章" in html

    # 驗證碼綁著上傳的檔案：檔案被換掉章就失效
    assert client.get(f"/api/applications/stamp/{stamp['code']}").get_json()["valid"]
    target = next(a for a in applications.DEMO_APPLICATIONS if a["id"] == app_id)
    target["fields"]["_files"][0]["sha256"] = "0" * 64
    assert not client.get(f"/api/applications/stamp/{stamp['code']}").get_json()["valid"]


def test_uploaded_file_hidden_from_others(client, login):
    login("student2")
    app_id = upload(client).get_json()["data"]["id"]
    client.post("/api/auth/logout")
    login("student1")
    assert client.get(f"/api/applications/{app_id}/files/0").status_code == 404
    client.post("/api/auth/logout")
    login("parent1")  # 王小明的家長
    assert client.get(f"/api/applications/{app_id}/files/0").status_code == 404


def test_students_have_no_seal(client, login):
    login("student1")
    assert client.get("/api/seals/mine").status_code == 403


def test_name_seal_layout():
    from applications.seals import name_seal_svg, seal_text
    assert seal_text("彭賓鈺 老師") == "彭賓鈺" and seal_text("周立威 (研發處)") == "周立威"
    svg = str(name_seal_svg("<script>"))
    assert "<script>" not in svg  # 姓名有跳脫


# ---------- 手機簽名 ----------

def test_phone_signature_link_flow(client, login):
    login("teacher1")
    link = client.post("/api/seals/sign-link").get_json()
    token = link["token"]
    assert link["url"].endswith(f"/seal/sign/{token}")
    qr = client.get(link["qr_url"])
    assert qr.status_code == 200 and qr.mimetype == "image/svg+xml"
    assert client.get(f"/api/seals/sign-link/{token}/status").get_json()["signed"] is False

    # 手機端：沒登入也能開、能簽
    phone = client.application.test_client()
    page = phone.get(f"/seal/sign/{token}").get_data(as_text=True)
    assert "彭賓鈺，請在下方簽名" in page
    bad = phone.post(f"/seal/sign/{token}", data={"signature": (io.BytesIO(b"not png"), "s.png")}, content_type="multipart/form-data")
    assert bad.status_code == 400  # 不是圖片：連結還能再用
    ok = phone.post(f"/seal/sign/{token}", data={"signature": (io.BytesIO(PNG), "s.png")}, content_type="multipart/form-data")
    assert ok.status_code == 200
    # 只能簽一次
    again = phone.post(f"/seal/sign/{token}", data={"signature": (io.BytesIO(PNG), "s.png")}, content_type="multipart/form-data")
    assert again.status_code == 410 and "用過或過期" in phone.get(f"/seal/sign/{token}").get_data(as_text=True)

    # 電腦端：狀態變成已簽，印章換成手寫簽名，核准時蓋的就是它
    assert client.get(f"/api/seals/sign-link/{token}/status").get_json()["signed"] is True
    seal = client.get("/api/seals/mine").get_json()
    assert seal["kind"] == "signature" and client.get("/api/seals/mine/image").data == PNG


def test_cancel_and_session_binding(client, login):
    login("staff1")
    link = client.post("/api/seals/sign-link").get_json()
    token = link["token"]
    other = client.application.test_client()
    with other.session_transaction() as sess:
        sess.update(username="staff1", role="行政人員")
    assert other.get(link["qr_url"]).status_code != 200
    assert other.delete(f"/api/seals/sign-link/{token}").status_code == 404
    assert client.delete(f"/api/seals/sign-link/{token}").status_code == 200
    assert other.post(f"/seal/sign/{token}").status_code == 410


def test_sign_link_belongs_to_creator_and_expires(client, login, monkeypatch):
    login("teacher1")
    token = client.post("/api/seals/sign-link").get_json()["token"]
    client.post("/api/auth/logout")
    login("staff1")
    assert client.get(f"/api/seals/sign-link/{token}/status").status_code == 404  # 別人的連結
    assert client.get(f"/api/seals/sign-link/{token}/qr.svg").status_code == 404
    # 過期
    from applications.seals import SealStore
    store = SealStore(applications.deps.seal_dir)
    tokens = store._load_tokens()
    tokens[token]["expires"] = 0
    store._save_tokens(tokens)
    phone = client.application.test_client()
    assert phone.post(f"/seal/sign/{token}", data={"signature": (io.BytesIO(PNG), "s.png")},
                      content_type="multipart/form-data").status_code == 410
    assert phone.get("/seal/sign/no-such-token").status_code == 200  # 顯示「已過期」頁，不是錯誤頁


# ---------- 保存三個月 ----------

def _finish_upload(client, login):
    login("student2")
    app_id = upload(client, type="enrollment_cert").get_json()["data"]["id"]
    client.post("/api/auth/logout")
    login("staff1")
    client.post(f"/api/applications/{app_id}/review", json={"action": "approve"})
    client.post("/api/auth/logout")
    login("student2")
    return app_id


def test_finished_application_kept_three_months(client, login):
    from datetime import date
    app_id = _finish_upload(client, login)
    mine = next(a for a in client.get("/api/applications/mine").get_json()["data"] if a["id"] == app_id)
    assert mine["status"] == "已完成" and mine["keep_until"] == applications._add_months(date.today(), 3).isoformat()
    assert 89 <= mine["keep_days_left"] <= 92
    assert "保存至" in client.get(f"/applications/{app_id}/signed").get_data(as_text=True)

    # 結束超過三個月：清單看不到，申請表與檔案回 410；章仍可查驗真偽
    target = next(a for a in applications.DEMO_APPLICATIONS if a["id"] == app_id)
    code = target["history"][-1]["stamp"]["code"]
    target["history"][-1]["at"] = "2020-01-01 10:00"
    assert all(a["id"] != app_id for a in client.get("/api/applications/mine").get_json()["data"])
    assert client.get(f"/applications/{app_id}/signed").status_code == 410
    assert client.get(f"/api/applications/{app_id}/files/0").status_code == 410
    assert client.get(f"/api/applications/stamp/{code}").get_json()["valid"]


def test_running_application_has_no_deadline(client, login):
    login("student2")
    data = upload(client).get_json()["data"]
    assert data["keep_until"] is None and data["status"] == "審核中"


def test_add_months_handles_month_end():
    from datetime import date
    assert applications._add_months(date(2026, 11, 30), 3) == date(2027, 2, 28)
    assert applications._add_months(date(2026, 10, 15), 3) == date(2027, 1, 15)


def test_draft_save_resume_and_cleared_after_submit(client, login):
    """文件還沒備齊可以先暫存，下次打開自動帶入；送出後暫存自動刪掉"""
    assert client.put("/api/applications/drafts/1", json={"fields": {"reason": "x"}}).status_code == 403  # 未登入
    login("student2")
    client.delete("/api/applications/drafts/1")
    assert client.put("/api/applications/drafts/1", json={"fields": {"reason": "  "}}).status_code == 400
    assert client.put("/api/applications/drafts/1", json={"fields": "亂寫"}).status_code == 400
    assert client.put("/api/applications/drafts/99999", json={"fields": {"reason": "x"}}).status_code == 404
    res = client.put("/api/applications/drafts/1", json={"fields": {"course_name": "資料結構", "reason": "跟不上"}})
    assert res.status_code == 200
    draft = client.get("/api/applications/drafts/1").get_json()["data"]
    assert draft["fields"] == {"course_name": "資料結構", "reason": "跟不上"}
    assert any(d["item_id"] == 1 for d in client.get("/api/applications/drafts").get_json()["data"])

    assert submit(client).status_code == 201
    assert client.get("/api/applications/drafts/1").get_json()["data"] is None


# ---------- 送出時多帶的欄位：底線開頭不收、有數量與長度上限 ----------

def test_extra_fields_are_limited(client, login):
    login("student2")
    fields = {**WITHDRAW_FIELDS, "_files": [{"stored": "別人的檔.pdf"}], "nested": {"a": 1}, "file_name": "證明.pdf"}
    data = submit(client, fields=fields).get_json()["data"]
    assert data["files"] == []  # 偽造的 _files 不會變成上傳檔
    app = applications.get_application(data["id"])
    assert "_files" not in app["fields"] and "nested" not in app["fields"] and app["fields"]["file_name"] == "證明.pdf"

    client.post(f"/api/applications/{data['id']}/withdraw")
    too_long = submit(client, fields={**WITHDRAW_FIELDS, "note": "x" * (applications.FIELD_MAX + 1)})
    assert too_long.status_code == 400
    many = {**WITHDRAW_FIELDS, **{f"k{i}": "v" for i in range(applications.EXTRA_FIELDS_MAX + 1)}}
    assert submit(client, fields=many).status_code == 400


# ---------- 關卡要對到該簽的人 ----------

def _approve(client, app_id):
    return client.post(f"/api/applications/{app_id}/review", json={"action": "approve"})


def test_office_stage_only_for_matching_office(client, login):
    login("student2")
    app_id = submit(client).get_json()["data"]["id"]
    client.post("/api/auth/logout")
    login("teacher1")
    for _ in range(2):  # 任課教師 (林老師沒帳號 → 導師簽)、導師
        assert _approve(client, app_id).status_code == 200
    assert _approve(client, app_id).status_code == 404  # 科主任沒帳號 → 科辦代簽，不落回導師
    client.post("/api/auth/logout")
    login("demo_group_curriculum")
    assert _approve(client, app_id).status_code == 200  # 科主任關卡 (科辦代為送簽)
    client.post("/api/auth/logout")

    login("demo_group_cashier")  # 總務處／出納組不能蓋「課務組核備」
    assert _approve(client, app_id).status_code == 404
    assert all(a["id"] != app_id for a in client.get("/api/applications/review").get_json()["data"])
    client.post("/api/auth/logout")
    login("demo_group_curriculum")  # 教務處／課務組可以
    assert _approve(client, app_id).get_json()["data"]["status"] == "已完成"


def test_office_may_sign_rules(client):
    stage = {"name": "教務處註冊組", "role": "行政人員"}
    cases = [("教務處", True), ("教務處／註冊組", True), ("教務處／課務組", False), ("總務處／出納組", False),
             ("", True)]
    for office, expected in cases:
        with client.application.test_request_context():
            from flask import session
            session.update(role="處室承辦", office=office)
            assert applications.office_may_sign(stage) is expected, office
    with client.application.test_request_context():
        from flask import session
        session.update(role="管理員", office="總務處")
        assert applications.office_may_sign(stage)
        session.update(role="處室承辦", office="學務處")  # 舊名稱照樣認得
        assert applications.office_may_sign({"name": "學務處生輔組", "role": "行政人員"})
        session.update(office="學生事務處／住宿管理")
        assert not applications.office_may_sign({"name": "學務處生輔組", "role": "行政人員"})


def test_named_course_teacher_signs_instead_of_advisor(client, login, monkeypatch):
    # 任課老師「林老師」(姓名比對時去掉稱謂 → 林) 有帳號 → 只有他能簽，導師 (teacher1) 不能代簽
    monkeypatch.setattr(applications.deps, "teacher_username", lambda name: "lin" if name == "林" else None)
    login("student2")
    app_id = submit(client).get_json()["data"]["id"]
    client.post("/api/auth/logout")
    login("teacher1")
    assert _approve(client, app_id).status_code == 404
    assert all(a["id"] != app_id for a in client.get("/api/applications/review").get_json()["data"])


def test_named_teacher_outside_advised_class_can_see_and_sign(client, login, monkeypatch):
    # 學生不在 teacher1 的導師班，但表單任課老師填 teacher1 → teacher1 看得到、可以蓋任課教師章，導師關卡就不行
    original = applications.deps.load_student

    def other_class(student_id):
        s = original(student_id)
        return {**s, "class_name": "資管一甲"} if s else s
    monkeypatch.setattr(applications.deps, "load_student", other_class)
    monkeypatch.setattr(applications.deps, "teacher_username", lambda name: "teacher1" if name == "彭賓鈺" else None)
    monkeypatch.setattr(applications.deps, "class_advisor", lambda c: "林導師")  # 資管一甲有班導 (不是 teacher1)，才送得出去
    login("student2")
    app_id = submit(client, fields={**WITHDRAW_FIELDS, "teacher": "彭賓鈺 老師"}).get_json()["data"]["id"]
    client.post("/api/auth/logout")
    login("teacher1")
    pending = client.get("/api/applications/review").get_json()["data"]
    assert any(a["id"] == app_id for a in pending)
    assert _approve(client, app_id).status_code == 200  # 任課教師簽核
    assert _approve(client, app_id).status_code == 404  # 導師簽核：不是他的導師班
    assert client.get(f"/applications/{app_id}/signed").status_code == 200  # 簽過的申請看得到


def test_dept_chair_stage_uses_faculty_directory(client, monkeypatch):
    import faculty
    monkeypatch.setattr(faculty, "load_profiles", lambda: [
        {"name": "嚴竹華", "title": "副教授", "dept_name": "資訊管理科"},
        {"name": "劉璧瑜", "title": "副教授兼護理科副主任", "dept_name": "資訊管理科"},  # 副主任不算
        {"name": "周建羽", "title": "講師兼資管科代理主任", "dept_name": "資訊管理科"},
        {"name": "某某", "title": "教授兼科主任", "dept_name": "護理科"}])
    app = applications.get_application(1)  # 王小明，資訊管理科（五專）
    with client.application.test_request_context():
        assert applications.named_signer(app, {"name": "科主任簽核", "role": "老師"}) == "周建羽"
        assert applications.named_signer(app, {"name": "導師簽核", "role": "老師"}) is None


def test_chair_rank_by_title_not_name():
    rank = applications.chair_rank
    assert rank("助理教授兼科主任") == 0 and rank("教授兼學院院長、科主任") == 0 and rank("主任（兼外語中心主任）") == 0
    assert rank("講師兼資管科代理主任") == 1
    for title in ("副教授", "講師兼科副主任", "副教授兼護理科副主任", "教授兼學院院長", "主任秘書", None):
        assert rank(title) is None, title
    profiles = [{"name": "周建羽", "title": "講師兼資管科代理主任", "dept_name": "資訊管理科"},
                {"name": "某甲", "title": "助理教授兼科主任", "dept_name": "資訊管理科"},
                {"name": "某乙", "title": "教授兼科主任", "dept_name": "護理科"}]
    assert applications.dept_chair_profile("資訊管理科（五專）", profiles)["name"] == "某甲"  # 有正式主任先找主任
    assert applications.dept_chair_profile("資訊管理科", profiles[:1])["name"] == "周建羽"  # 沒有就找代理主任
    assert applications.dept_chair_profile("視光科", profiles) is None


# ---------- 查驗電子章 / 過期檔案清除 ----------

def test_stamp_lookup_rejects_bad_format_without_scanning(client, monkeypatch):
    monkeypatch.setattr(applications, "_apps_with_stamp_code", lambda code: pytest.fail("不該查資料庫"))
    for bad in ("", "xyz", "' OR 1=1 --", "ABCDEF12345", "ABCDEF1234567"):
        assert client.get(f"/api/applications/stamp/{bad or '%20'}").get_json()["valid"] is False


def test_purge_expired_uploads_removes_files(tmp_path):
    os.makedirs(applications.deps.upload_dir, exist_ok=True)
    old_path = os.path.join(applications.deps.upload_dir, "old.pdf")
    new_path = os.path.join(applications.deps.upload_dir, "new.pdf")
    for p in (old_path, new_path):
        with open(p, "wb") as fh:
            fh.write(b"%PDF-1.4")
    base = {"student_id": "S112001", "item_id": 0, "form_code": "upload", "business_name": "測試", "stages": [],
            "current_stage": 1, "status": applications.STATUS_DONE, "submitted_at": "2020-01-01 00:00", "updated_at": None}
    applications.DEMO_APPLICATIONS.extend([
        {**base, "id": 901, "fields": {"_files": [{"stored": "old.pdf"}, {"stored": "../escape.pdf"}]},
         "history": [{"stage": 0, "action": "核准", "at": "2020-01-01 00:00"}]},
        {**base, "id": 902, "fields": {"_files": [{"stored": "new.pdf"}]},
         "history": [{"stage": 0, "action": "核准", "at": applications._now()}]},
    ])
    assert applications.purge_expired_uploads() == 1
    assert not os.path.exists(old_path) and os.path.exists(new_path)


def test_original_pdf_overlay_and_student_download(client, login):
    from reportlab.pdfgen.canvas import Canvas
    from pypdf import PdfReader
    buf = io.BytesIO()
    c = Canvas(buf, pagesize=(480, 700))
    for n in (1, 2):
        c.drawString(32, 600, f"preserved text {n}")
        c.showPage()
    c.save()
    original = buf.getvalue()
    login("student2")
    item = upload(client, type="enrollment_cert", files=[(io.BytesIO(original), "form.pdf")]).get_json()["data"]
    assert item["original_pdf"] and not item["stamped_pdf_url"]
    path = f"/api/applications/{item['id']}"
    link = path + "/stamped.pdf"
    assert client.get(link).status_code == 404
    client.post("/api/auth/logout")
    login("staff1")
    preview = client.get(link+"?page=2")
    assert preview.status_code == 200 and preview.headers["X-Page-Count"] == "2"
    assert client.get(link+"?seal=1").mimetype == "image/png"
    pos = dict(page=3, x=600, y=1200, width=248, height=158, pageWidth=1240, pageHeight=1754)
    assert client.post(path+"/review", json={"action":"approve","stamp_position":pos}).status_code == 422
    pos["page"] = 2
    result = client.post(path+"/review", json={"action":"approve","stamp_position":pos})
    assert result.get_json()["data"]["stamped_pdf_url"] == link
    client.post("/api/auth/logout")
    login("student1")
    assert client.get(link).status_code == 404
    client.post("/api/auth/logout")
    login("student2")
    assert client.get(item["files"][0]["url"]).data == original
    signed = client.get(link)
    assert signed.mimetype == "application/pdf"
    pdf = PdfReader(io.BytesIO(signed.data))
    assert pdf.is_encrypted and len(pdf.pages)==2
    assert all(len(page.images)==1 and not page.extract_text() for page in pdf.pages)
    assert abs(float(pdf.pages[1].mediabox.width)-480)<1
    assert pdf.pages[1].mediabox.height>700
    assert signed.data == client.get(link).data
