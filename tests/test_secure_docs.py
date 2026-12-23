"""
上傳證件自動遮蔽個資＋授權／雙重驗證才看得到原件 (secure_docs)

測試環境 (conftest)：SECURE_DOC_DIR 在 tmp、SECURE_DOC_DISABLE_OCR=1 (只用 PDF 文字層)、SECURE_DOC_OTP_DEMO=1 (驗證碼直接回傳)
"""
import io
import json
import logging
import os
from datetime import timedelta

import pytest

import scholarship_apply
import secure_docs
from secure_docs import detect, pages
from doc_samples import PDF as BLANK_PDF, PNG as BLANK_PNG

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEMO = os.path.join(ROOT, "static", "demo-docs")
# 假證件上的虛構個資：測試裡要確定這些字不會以明文出現在資料庫 / log
FAKE_PII = ["A234567891", "0912-345-678", "0912345678", "0001234-5678901", "康寧路三段999號",
            "lin.xiaoyu.demo@example.com", "96年4月12日"]


def demo_file(name):
    with open(os.path.join(DEMO, name), "rb") as fh:
        return fh.read()


@pytest.fixture(autouse=True)
def isolated(monkeypatch, tmp_path):
    monkeypatch.setattr(scholarship_apply.deps, "upload_dir", str(tmp_path / "uploads"))
    monkeypatch.setattr(scholarship_apply.deps, "notify_student", lambda sid, subject: True)
    scholarship_apply.DEMO_APPLICATIONS.clear()
    yield
    scholarship_apply.DEMO_APPLICATIONS.clear()


def logout(client):
    client.post("/api/auth/logout")


def upload_doc(client, name="fake_id_copy.pdf", data=None, purpose="scholarship"):
    data = demo_file(name) if data is None else data
    return client.post("/api/secure-docs", data={"file": (io.BytesIO(data), name), "purpose": purpose},
                       content_type="multipart/form-data")


def confirm(client, doc, boxes=None):
    return client.put(f"/api/secure-docs/{doc['id']}/boxes",
                      json={"boxes": doc["boxes"] if boxes is None else boxes, "confirm": True})


def submitted_scholarship_doc(client, login, name="fake_id_copy.pdf"):
    """student2 上傳假身分證影本 → 預覽確認 → 放進獎學金暫存 → 送出；回傳文件編號"""
    login("student2")
    doc = upload_doc(client, name).get_json()["data"]
    assert confirm(client, doc).status_code == 200
    res = client.post(f"/api/scholarships/{10}/draft/secure-docs", json={"doc_id": doc["id"]})
    assert res.status_code in (200, 201), res.get_json()
    res = client.post("/api/scholarships/10/apply", data={"note": ""}, content_type="multipart/form-data")
    assert res.status_code == 201, res.get_json()
    files = res.get_json()["data"]["files"]
    assert files[0]["secure_doc"] == doc["id"] and files[0]["redacted"]
    logout(client)
    return doc["id"]


def get_code(client, doc_id, reason="核對身分證字號"):
    res = client.post(f"/api/secure-docs/{doc_id}/original/request", json={"reason": reason})
    assert res.status_code == 200, res.get_json()
    data = res.get_json()["data"]
    assert data["demo"] and len(data["demo_code"]) == 6
    return data["demo_code"]


def verify(client, doc_id, code):
    return client.post(f"/api/secure-docs/{doc_id}/original/verify", json={"code": code})


def wrong(code):
    return f"{(int(code) + 1) % 10 ** 6:06d}"


# ---------- 個資格式比對 ----------

@pytest.mark.parametrize("text, kind", [
    ("身分證字號 A123456789", "身分證字號"),
    ("統一證號 AC01234567", "身分證字號"),       # 新式居留證
    ("出生日期：民國 96 年 4 月 12 日", "出生日期"),
    ("生日 2007/04/12", "出生日期"),
    ("2007-04-12 生", "出生日期"),
    ("手機 0912-345-678", "電話"),
    ("0912345678", "電話"),
    ("+886 912 345 678", "電話"),
    ("電話 (02)2632-1181", "電話"),
    ("02-26321181", "電話"),
    ("戶籍地址：臺北市內湖區康寧路三段75巷137號", "地址"),
    ("新北市汐止區大同路一段888號5樓", "地址"),
    ("帳號 0001234-5678901", "帳號"),
    ("存摺帳號：012-34-567890-1", "帳號"),
    ("12345678901234", "帳號"),
    ("Email: someone.test@example.com", "Email"),
])
def test_detects_pii_formats(text, kind):
    text = "".join(text.split())  # 跟實際流程一樣：OCR / PDF 文字層的空白先拿掉
    kinds = [k for _, _, k in detect.find_spans(text)]
    assert kind in kinds, (text, kinds)


@pytest.mark.parametrize("text", [
    "學號 111534130", "發證日期 2024/09/01", "臺北市立南港高級中學", "成績 85 分，GPA 3.6",
    "申請日期 2026-12-14", "康寧大學資訊管理科",  # 固定日期
])
def test_does_not_mask_normal_text(text):
    assert detect.find_spans("".join(text.split())) == []


def test_find_boxes_never_returns_text():
    line = [(ch, (i * 10, 0, i * 10 + 9, 12)) for i, ch in enumerate("身分證字號A123456789")]
    lines = [line]
    boxes = detect.find_boxes(lines)
    assert boxes and all(set(b) == {"kind", "box"} for b in boxes)
    assert "A123456789" not in json.dumps(boxes)


# ---------- 上傳、自動遮蔽、預覽調整 ----------

@pytest.mark.parametrize("name, at_least", [("fake_id_copy.pdf", 3), ("fake_passbook.pdf", 3), ("fake_student_card.pdf", 2)])
def test_demo_pdfs_auto_masked_without_ocr(client, login, name, at_least):
    """環境沒有 tesseract 時退回 PDF 文字層，一樣能自動遮蔽"""
    login("student2")
    res = upload_doc(client, name)
    assert res.status_code == 201, res.get_json()
    data = res.get_json()["data"]
    assert data["ocr_mode"] == "pdf-text" and data["auto_count"] >= at_least
    assert res.get_json()["message"] == f"已自動遮蔽 {data['auto_count']} 處"
    assert data["page_urls"] and "redacted_urls" not in data


@pytest.mark.parametrize("name, data", [("photo.png", BLANK_PNG), ("scan.jpg", None)])
def test_images_without_ocr_ask_for_manual_boxes(client, login, name, data):
    if data is None:
        from PIL import Image
        buf = io.BytesIO()
        Image.new("RGB", (120, 80), "white").save(buf, "JPEG")
        data = buf.getvalue()
    login("student2")
    res = upload_doc(client, name, data)
    assert res.status_code == 201
    view = res.get_json()["data"]
    assert view["ocr_mode"] == "none" and "請手動框選" in view["ocr_note"] and view["auto_count"] == 0


def test_rejects_other_formats_and_fake_files(client, login):
    login("student2")
    assert upload_doc(client, "a.docx", b"PK\x03\x04").status_code == 400
    assert upload_doc(client, "a.pdf", b"%PDF-1.4 broken").status_code == 400
    assert upload_doc(client, "a.png", b"MZ not an image").status_code == 400


def test_only_students_upload(client, login):
    login("staff1")
    assert upload_doc(client).status_code == 403


def test_student_adjusts_boxes_then_confirms(client, login):
    login("student2")
    doc = upload_doc(client).get_json()["data"]
    auto = doc["boxes"]
    # 取消一個自動框、手動加一個
    boxes = auto[1:] + [{"page": 0, "x": 0.1, "y": 0.1, "w": 0.2, "h": 0.05}]
    res = client.put(f"/api/secure-docs/{doc['id']}/boxes", json={"boxes": boxes})
    assert res.status_code == 200 and res.get_json()["data"]["masked_count"] == len(auto)
    assert client.get(f"/api/secure-docs/{doc['id']}/draft-page/0").status_code == 200
    res = confirm(client, doc, boxes)
    data = res.get_json()["data"]
    assert data["status"] == "confirmed" and data["redacted_urls"] and "page_urls" not in data
    # 確認後就看不到原圖、也不能改框
    assert client.get(f"/api/secure-docs/{doc['id']}/draft-page/0").status_code == 404
    assert confirm(client, doc).status_code == 409
    png = client.get(data["redacted_urls"][0])
    assert png.status_code == 200 and png.data.startswith(b"\x89PNG")


def test_original_encrypted_and_redacted_stored_apart(client, login, tmp_path):
    login("student2")
    raw = demo_file("fake_id_copy.pdf")
    doc = upload_doc(client, data=raw).get_json()["data"]
    confirm(client, doc)
    folder = tmp_path / "secure_docs"
    enc = (folder / f"{doc['id']}.orig.enc").read_bytes()
    assert raw not in enc and b"%PDF" not in enc
    assert (folder / f"{doc['id']}.redacted.p0.png").exists()


def test_redacted_image_really_blacked_out():
    raw = demo_file("fake_id_copy.pdf")
    images, lines, mode = pages.load_pages(raw, "pdf")
    boxes = detect.find_boxes(lines[0])
    assert mode == "pdf-text" and boxes
    frac = [pages.to_fraction(b["box"], images[0].size) for b in boxes]
    out = pages.redact(images[0], frac).convert("L")
    x0, y0, x1, y1 = boxes[0]["box"]
    cx, cy = int((x0 + x1) / 2), int((y0 + y1) / 2)
    assert out.getpixel((cx, cy)) < 20


# ---------- 權限：沒有權限的人看不到原件 (連按鈕都沒有) ----------

def test_others_cannot_see_draft_or_request(client, login):
    login("student2")
    doc = upload_doc(client).get_json()["data"]
    logout(client)
    for user in ("student1", "staff1", "teacher1", "parent2"):
        login(user)
        assert client.get(f"/api/secure-docs/{doc['id']}").status_code == 404
        assert client.get(f"/api/secure-docs/{doc['id']}/draft-page/0").status_code == 404
        assert client.post(f"/api/secure-docs/{doc['id']}/original/request", json={"reason": "看看"}).status_code == 404
        logout(client)
    assert client.get(f"/api/secure-docs/{doc['id']}").status_code == 401


def test_reviewer_sees_redacted_with_button_others_do_not(client, login):
    doc_id = submitted_scholarship_doc(client, login)
    login("staff1")  # 獎學金由行政人員審核
    view = client.get(f"/api/secure-docs/{doc_id}").get_json()["data"]
    assert view["can_request_original"] and view["reason_required"] and "original_urls" not in view
    assert client.get(view["redacted_urls"][0]).status_code == 200
    assert client.get(f"/api/secure-docs/{doc_id}/original/0").status_code == 403  # 沒驗證不能看
    logout(client)

    login("teacher1")  # 老師不是獎學金的審核者：可能看得到遮蔽版，但沒有查看原件按鈕
    res = client.get(f"/api/secure-docs/{doc_id}")
    if res.status_code == 200:
        assert not res.get_json()["data"]["can_request_original"]
    assert client.post(f"/api/secure-docs/{doc_id}/original/request", json={"reason": "看看"}).status_code in (403, 404)
    assert client.get(f"/api/secure-docs/{doc_id}/original/0").status_code in (403, 404)
    logout(client)

    login("student1")
    assert client.get(f"/api/secure-docs/{doc_id}").status_code == 404
    assert client.get(f"/api/secure-docs/{doc_id}/file").status_code == 404


def test_reviewer_must_give_reason(client, login):
    doc_id = submitted_scholarship_doc(client, login)
    login("staff1")
    res = client.post(f"/api/secure-docs/{doc_id}/original/request", json={"reason": ""})
    assert res.status_code == 400 and "原因" in res.get_json()["message"]


# ---------- 驗證碼：成功、過期、錯太多次鎖定 ----------

def test_full_flow_watermarked_original_for_10_minutes(client, login, monkeypatch):
    doc_id = submitted_scholarship_doc(client, login)
    login("staff1")
    code = get_code(client, doc_id)
    res = verify(client, doc_id, code)
    assert res.status_code == 200, res.get_json()
    view = res.get_json()["data"]
    assert view["original_urls"] and 590 <= view["grant_left"] <= 600
    img = client.get(view["original_urls"][0])
    assert img.status_code == 200 and img.mimetype == "image/png"
    assert "no-store" in img.headers["Cache-Control"] and "attachment" not in img.headers.get("Content-Disposition", "")
    assert not img.data.startswith(b"%PDF")  # 給的是畫好浮水印的圖片，不是原檔

    # 同一個驗證碼不能再用
    assert verify(client, doc_id, code).status_code == 400
    # 10 分鐘後失效
    later = secure_docs._now() + timedelta(minutes=10, seconds=1)
    monkeypatch.setattr(secure_docs, "_now", lambda: later)
    assert client.get(view["original_urls"][0]).status_code == 403
    assert "original_urls" not in client.get(f"/api/secure-docs/{doc_id}").get_json()["data"]


def test_watermark_has_viewer_and_changes_image():
    from PIL import Image
    img = Image.new("RGB", (400, 300), "white")
    marked = pages.watermark(img, "staff1")
    assert marked.size == img.size and marked.tobytes() != img.tobytes()


def test_otp_expires_after_5_minutes(client, login, monkeypatch):
    doc_id = submitted_scholarship_doc(client, login)
    login("staff1")
    code = get_code(client, doc_id)
    later = secure_docs._now() + timedelta(minutes=5, seconds=1)
    monkeypatch.setattr(secure_docs, "_now", lambda: later)
    res = verify(client, doc_id, code)
    assert res.status_code == 400 and "過期" in res.get_json()["message"]


def test_five_wrong_codes_lock(client, login):
    doc_id = submitted_scholarship_doc(client, login)
    login("staff1")
    code = get_code(client, doc_id)
    for i in range(4):
        res = verify(client, doc_id, wrong(code))
        assert res.status_code == 400 and f"還可以再試 {4 - i} 次" in res.get_json()["message"]
    assert verify(client, doc_id, wrong(code)).status_code == 423
    # 鎖住後正確的碼也不行、也不能重新要碼
    assert verify(client, doc_id, code).status_code == 423
    assert client.post(f"/api/secure-docs/{doc_id}/original/request", json={"reason": "再試"}).status_code == 423


def test_lock_released_after_15_minutes(client, login, monkeypatch):
    doc_id = submitted_scholarship_doc(client, login)
    login("staff1")
    code = get_code(client, doc_id)
    for _ in range(5):
        verify(client, doc_id, wrong(code))
    later = secure_docs._now() + timedelta(minutes=15, seconds=1)
    monkeypatch.setattr(secure_docs, "_now", lambda: later)
    code = get_code(client, doc_id)
    assert verify(client, doc_id, code).status_code == 200


def test_production_mode_sends_email_and_hides_code(client, login, monkeypatch):
    sent = []
    monkeypatch.setenv("SECURE_DOC_OTP_DEMO", "0")
    monkeypatch.setattr(secure_docs, "_send_code", lambda email, code, doc: sent.append((email, code)))
    doc_id = submitted_scholarship_doc(client, login)
    login("staff1")
    res = client.post(f"/api/secure-docs/{doc_id}/original/request", json={"reason": "核對"})
    data = res.get_json()["data"]
    assert res.status_code == 200 and "demo_code" not in data and not data["demo"]
    assert sent and sent[0][0].startswith("staff1@") and len(sent[0][1]) == 6
    assert verify(client, doc_id, sent[0][1]).status_code == 200


def test_owner_can_view_own_original_without_reason(client, login):
    doc_id = submitted_scholarship_doc(client, login)
    login("student2")
    view = client.get(f"/api/secure-docs/{doc_id}").get_json()["data"]
    assert view["can_request_original"] and not view["reason_required"]
    code = get_code(client, doc_id, reason="")
    assert verify(client, doc_id, code).status_code == 200


# ---------- 查看紀錄 ----------

def test_access_log_written_and_shown_to_student_and_admin(client, login):
    doc_id = submitted_scholarship_doc(client, login)
    login("staff1")
    code = get_code(client, doc_id, reason="核對戶籍資料")
    verify(client, doc_id, wrong(code))
    verify(client, doc_id, code)
    logout(client)

    login("student2")  # 學生看得到誰看過自己的原件
    rows = client.get("/api/secure-docs/access-log/mine").get_json()["data"]
    assert [r["result"] for r in rows] == ["查看原件", "驗證碼錯誤", "寄出驗證碼"]
    assert all(r["viewer"] == "staff1" and r["reason"] == "核對戶籍資料" and r["doc_id"] == doc_id and r["at"] for r in rows)
    assert client.get("/api/admin/secure-docs/access-log").status_code == 403
    logout(client)

    login("student1")  # 別人的紀錄看不到
    assert client.get("/api/secure-docs/access-log/mine").get_json()["data"] == []
    logout(client)

    login("staff1")  # 行政人員後台查全部
    rows = client.get("/api/admin/secure-docs/access-log?q=staff1").get_json()["data"]
    assert len(rows) == 3
    assert client.get("/api/admin/secure-docs/access-log?q=nobody").get_json()["data"] == []
    logout(client)
    login("teacher1")
    assert client.get("/api/admin/secure-docs/access-log").status_code == 403


def test_denied_attempt_logged(client, login):
    doc_id = submitted_scholarship_doc(client, login)
    login("teacher1")
    client.post(f"/api/secure-docs/{doc_id}/original/request", json={"reason": "看看"})
    logout(client)
    login("staff1")
    rows = client.get("/api/admin/secure-docs/access-log").get_json()["data"]
    if any(r["viewer"] == "teacher1" for r in rows):  # 老師看得到遮蔽版時，嘗試要記成「無權限」
        assert all(r["result"] == "無權限" for r in rows if r["viewer"] == "teacher1")


# ---------- 資料庫 / log 裡沒有明文個資 ----------

def test_no_plaintext_pii_in_store_files_or_logs(client, login, tmp_path, caplog):
    audits = []
    real_audit = secure_docs.deps.write_audit_log
    secure_docs.deps.write_audit_log = lambda *a, **k: audits.append(json.dumps([a, k], ensure_ascii=False, default=str))
    caplog.set_level(logging.DEBUG)
    try:
        for name in ("fake_id_copy.pdf", "fake_passbook.pdf"):
            scholarship_apply.DEMO_APPLICATIONS.clear()
            doc_id = submitted_scholarship_doc(client, login, name)
            login("staff1")
            verify(client, doc_id, get_code(client, doc_id))
            client.get(f"/api/secure-docs/{doc_id}/original/0")
            logout(client)
    finally:
        secure_docs.deps.write_audit_log = real_audit

    store_json = json.dumps(secure_docs._store().data, ensure_ascii=False, default=str)
    on_disk = ""
    for path in tmp_path.rglob("*"):
        if path.is_file() and path.suffix in (".json", ".log", ".txt", ".enc"):
            on_disk += path.read_bytes().decode("utf-8", "ignore")
    logs = "\n".join(r.getMessage() for r in caplog.records)
    for text in FAKE_PII:
        assert text not in store_json, text
        assert text not in on_disk, text
        assert text not in logs, text
        assert all(text not in a for a in audits), text
    assert '"boxes"' in store_json  # 只存遮蔽框位置


# ---------- 線上簽核：附件一律顯示遮蔽版 ----------

def test_application_attachment_redacted_and_reviewer_can_request(client, login):
    login("student1")  # 資管五忠，導師 teacher1
    doc = upload_doc(client, "fake_passbook.pdf", purpose="application").get_json()["data"]
    confirm(client, doc)
    data = {"type": "resume", "phone": "0912-000-000", "reason": "測試",
            "form": [(io.BytesIO(BLANK_PDF), "申請表.pdf")],
            "secure_docs": json.dumps({"photo": [], "attachment": [doc["id"]]})}
    res = client.post("/api/applications/upload", data=data, content_type="multipart/form-data")
    assert res.status_code == 201, res.get_json()
    files = res.get_json()["data"]["files"]
    att = next(f for f in files if f.get("secure_doc") == doc["id"])
    assert att["slot"] == "attachment"
    # 同一份文件不能再用在別的申請
    res = client.post("/api/applications/upload", data={**data, "form": [(io.BytesIO(BLANK_PDF), "表.pdf")]},
                      content_type="multipart/form-data")
    assert res.status_code == 400
    logout(client)

    login("teacher1")  # 導師簽章關卡的審核者
    view = client.get(f"/api/secure-docs/{doc['id']}").get_json()["data"]
    assert view["can_request_original"] and view["redacted_urls"]
    code = get_code(client, doc["id"], reason="核對帳戶")
    assert verify(client, doc["id"], code).status_code == 200
    logout(client)

    login("student2")
    assert client.get(f"/api/secure-docs/{doc['id']}").status_code == 404
