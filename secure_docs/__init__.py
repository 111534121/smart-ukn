"""
上傳證件自動遮蔽個資 + 授權／雙重驗證才看得到原件

流程：
1. 學生上傳 (POST /api/secure-docs) → 原件用 Fernet 加密存檔；圖片 OCR / PDF 文字層找出個資 → 自動框起來
2. 學生預覽 (只有自己、而且是還沒確認的時候看得到原圖)，可以新增或取消遮蔽框 → 確認後產生「遮蔽版」
3. 送出申請時文件掛到那張申請上 (attach)；之後所有人預設只看得到遮蔽版
4. 上傳者本人、負責審核那張申請的老師或行政人員可以申請看原件：審核者要填原因 → 6 位數驗證碼
   (5 分鐘有效、錯 5 次鎖 15 分鐘；正式環境寄 Email，展示模式直接顯示在畫面上並標「展示用」)
   → 通過後 10 分鐘內可以看，畫面是伺服器畫好浮水印 (查看者帳號 + 時間) 的圖片，不提供原檔下載
5. 每次申請、驗證、查看都記錄 (誰、何時、哪份、原因、成功或失敗)；學生看得到誰看過自己的原件

個資明文不落地：比對結果只存「類別 + 位置」，不存比到的字；log、稽核紀錄只寫文件編號與數量。

各申請模組用 register_context(類別, can_view, can_review) 告訴這裡「誰看得到這張申請、誰負責審核」。
設定：SECURE_DOC_KEY (加密金鑰，任意長字串；沒設定時自動產生在資料夾裡並警告)、SECURE_DOC_DIR、
SECURE_DOC_OTP_DEMO (1 = 驗證碼顯示在畫面；沒設定時，沒有 SMTP 就是展示模式)、TESSERACT_CMD。
"""
import base64
import hashlib
import hmac
import logging
import os
import secrets
import uuid
from datetime import datetime, timedelta
from types import SimpleNamespace

from flask import Blueprint, Response, jsonify, request, session
from werkzeug.utils import secure_filename

from . import detect, pages
from .pages import DocError

bp = Blueprint("secure_docs", __name__)
deps = SimpleNamespace()
log = logging.getLogger(__name__)

OTP_TTL = timedelta(minutes=5)
OTP_MAX_TRIES = 5
LOCK_TTL = timedelta(minutes=15)
GRANT_TTL = timedelta(minutes=10)
MAX_MB = 5
MAX_BOXES = 80
SIGNATURES = {"pdf": b"%PDF", "png": b"\x89PNG", "jpg": b"\xff\xd8\xff", "jpeg": b"\xff\xd8\xff"}
DRAFT, CONFIRMED, ATTACHED = "draft", "confirmed", "attached"
LOG_ROLES = ("行政人員", "管理員", "系統管理員")  # 後台查全部查看紀錄
OCR_NOTE = "自動辨識無法使用，請手動框選"

_contexts = {}


def init_app(app, app_deps):
    deps.__dict__.update(app_deps.__dict__)
    app.register_blueprint(bp)


def register_context(kind, can_view, can_review):
    """kind：例如 "scholarship"；can_view(ref_id) / can_review(ref_id) 依目前登入者判斷 (回傳 bool)"""
    _contexts[kind] = (can_view, can_review)


def _now():
    return datetime.now()


def _ts(dt):
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def _error(message, code=400):
    return jsonify({"status": "error", "message": message}), code


# ---------- 存放與加密 ----------

def doc_dir():
    root = os.getenv("SECURE_DOC_DIR") or (os.path.join(os.getenv("PERSISTENT_ROOT"), "secure_docs") if os.getenv("PERSISTENT_ROOT")
                                           else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "secure_docs"))
    os.makedirs(root, exist_ok=True)
    return root


def _secret():
    """SECURE_DOC_KEY 可以是任意長字串 (Render 的 generateValue 也可以)，用 SHA-256 轉成 Fernet 金鑰"""
    raw = os.getenv("SECURE_DOC_KEY", "").strip()
    if not raw:
        path = os.path.join(doc_dir(), ".secure_doc_key")
        if not os.path.isfile(path):
            log.warning("沒有設定 SECURE_DOC_KEY，自動產生一把金鑰存在資料夾裡；正式環境請改用環境變數")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(secrets.token_urlsafe(48))
        with open(path, encoding="utf-8") as fh:
            raw = fh.read().strip()
    return hashlib.sha256(raw.encode("utf-8")).digest()


def _fernet():
    from cryptography.fernet import Fernet
    return Fernet(base64.urlsafe_b64encode(_secret()))


def _orig_path(doc_id):
    return os.path.join(doc_dir(), secure_filename(f"{doc_id}.orig.enc"))


def _redacted_path(doc_id, page):
    return os.path.join(doc_dir(), secure_filename(f"{doc_id}.redacted.p{int(page)}.png"))


def _read_original(doc):
    with open(_orig_path(doc["id"]), "rb") as fh:
        return _fernet().decrypt(fh.read())


def _store():
    from campus.common import store
    return store


def _docs():
    return _store().section("secure_docs", dict)


def get_doc(doc_id):
    with _store().lock:
        d = _docs().get(str(doc_id))
        return dict(d) if d else None


def _save_doc(doc):
    s = _store()
    with s.lock:
        _docs()[doc["id"]] = doc
        s.save()


# ---------- 建立、遮蔽 ----------

def check_file(name, data):
    """回傳 (錯誤訊息, 副檔名)"""
    ext = name.rsplit(".", 1)[-1].lower() if "." in name else ""
    if ext not in SIGNATURES:
        return f"「{name}」格式不支援，只能上傳 PDF、JPG、PNG", None
    if not data:
        return f"「{name}」是空檔案", None
    if len(data) > MAX_MB * 1024 * 1024:
        return f"「{name}」超過 {MAX_MB} MB，請壓縮後再上傳", None
    if not data.startswith(SIGNATURES[ext]):
        return f"「{name}」內容不是真的 {ext.upper()} 檔", None
    return None, ext


def create_doc(owner, owner_student_id, name, data, purpose="", confirm=False):
    """存原件 (加密) + 自動找個資；confirm=True 直接產生遮蔽版 (沒經過預覽的舊介面、API 直接上傳)"""
    message, ext = check_file(name, data)
    if message:
        raise DocError(message)
    images, texts, mode = pages.load_pages(data, ext)
    boxes = []
    for p, (img, lines) in enumerate(zip(images, texts)):
        for hit in detect.find_boxes(lines, pad=max(2, img.size[0] // 300)):
            boxes.append({"page": p, "kind": hit["kind"], "auto": True, **pages.to_fraction(hit["box"], img.size)})
    doc_id = uuid.uuid4().hex[:16]
    with open(_orig_path(doc_id), "wb") as fh:
        fh.write(_fernet().encrypt(data))
    doc = {"id": doc_id, "owner": owner, "owner_student_id": owner_student_id, "name": os.path.basename(name)[:120],
           "ext": ext, "size": len(data), "sha256": hashlib.sha256(data).hexdigest(), "purpose": str(purpose)[:30],
           "pages": [{"w": img.size[0], "h": img.size[1]} for img in images], "ocr_mode": mode,
           "boxes": boxes, "auto_count": len(boxes), "status": DRAFT, "context": None, "created_at": _ts(_now())}
    _save_doc(doc)
    deps.write_audit_log("secure_docs", doc_id, "新增", after={"pages": len(images), "auto_masked": len(boxes), "ocr": mode})
    if confirm:
        doc = set_boxes(doc, boxes, confirm=True)
    return doc


def _clean_boxes(doc, boxes):
    out = []
    for b in (boxes or [])[:MAX_BOXES]:
        try:
            page = int(b.get("page", 0))
            x, y, w, h = (min(1.0, max(0.0, float(b[k]))) for k in ("x", "y", "w", "h"))
        except (TypeError, ValueError, KeyError, AttributeError):
            continue
        if not 0 <= page < len(doc["pages"]) or w < 0.003 or h < 0.003:
            continue
        kind = b.get("kind") if b.get("kind") in detect.KINDS else "手動"
        out.append({"page": page, "kind": kind, "auto": bool(b.get("auto")) and kind != "手動",
                    "x": round(x, 4), "y": round(y, 4), "w": round(min(w, 1 - x), 4), "h": round(min(h, 1 - y), 4)})
    return out


def set_boxes(doc, boxes, confirm=False):
    """更新遮蔽框並重畫遮蔽版；confirm=True 之後就不能再改 (上傳者也看不到沒遮的預覽了)"""
    doc = dict(doc)
    doc["boxes"] = _clean_boxes(doc, boxes)
    if confirm:
        images, _, _ = pages.load_pages(_read_original(doc), doc["ext"], with_text=False)
        for p, img in enumerate(images):
            with open(_redacted_path(doc["id"], p), "wb") as fh:
                fh.write(pages.png_bytes(pages.redact(img, [b for b in doc["boxes"] if b["page"] == p])))
        doc["status"] = CONFIRMED
        doc["confirmed_at"] = _ts(_now())
    _save_doc(doc)
    if confirm:
        deps.write_audit_log("secure_docs", doc["id"], "修改", after={"status": CONFIRMED, "masked": len(doc["boxes"]),
                                                                    "manual": sum(not b["auto"] for b in doc["boxes"])})
    return doc


def attach(doc_id, owner, kind, ref_id):
    """送出申請時把文件掛到那張申請；只能掛自己的、已確認的文件"""
    doc = get_doc(doc_id)
    if not doc or doc["owner"] != owner or doc["status"] not in (CONFIRMED, ATTACHED):
        return None
    doc["status"], doc["context"] = ATTACHED, {"kind": kind, "id": ref_id}
    _save_doc(doc)
    return doc


def usable_for(doc_id, owner):
    """申請送件前檢查：是不是自己的、已確認遮蔽、還沒掛到別的申請"""
    doc = get_doc(doc_id)
    return doc if doc and doc["owner"] == owner and doc["status"] == CONFIRMED else None


def delete_doc(doc_id):
    s = _store()
    with s.lock:
        doc = _docs().pop(str(doc_id), None)
        if doc:
            s.save()
    if not doc:
        return
    for path in [_orig_path(doc["id"])] + [_redacted_path(doc["id"], p) for p in range(len(doc["pages"]))]:
        try:
            os.remove(path)
        except OSError:
            pass


def redacted_images(doc):
    from PIL import Image
    return [Image.open(_redacted_path(doc["id"], p)).convert("RGB") for p in range(len(doc["pages"]))]


def redacted_response(doc_id, download_name=None):
    """申請附件下載一律給遮蔽版：單頁圖片 → PNG，PDF 或多頁 → 純圖片 PDF"""
    doc = get_doc(doc_id)
    if not doc or doc["status"] == DRAFT:
        return _error("找不到這個檔案", 404)
    base = (download_name or doc["name"]).rsplit(".", 1)[0] + "_遮蔽版"
    if doc["ext"] == "pdf" or len(doc["pages"]) > 1:
        body, mime, ext = pages.pdf_bytes(redacted_images(doc)), "application/pdf", "pdf"
    else:
        with open(_redacted_path(doc["id"], 0), "rb") as fh:
            body, mime, ext = fh.read(), "image/png", "png"
    from urllib.parse import quote
    return Response(body, mimetype=mime, headers={
        "Content-Disposition": f"inline; filename*=UTF-8''{quote(base + '.' + ext)}", "Cache-Control": "private, no-store"})


def summary(doc):
    """給申請清單顯示用 (不含遮蔽框位置)"""
    return {"secure_doc": doc["id"], "redacted": True, "masked_count": len(doc.get("boxes") or []),
            "pages": len(doc["pages"]), "original_url": f"/api/secure-docs/{doc['id']}"}


# ---------- 權限 ----------

def _is_owner(doc):
    return session.get("username") == doc["owner"]


def _context_check(doc, which):
    ctx = doc.get("context") or {}
    fns = _contexts.get(ctx.get("kind"))
    if not fns:
        return False
    try:
        return bool(fns[which](ctx.get("id")))
    except Exception:
        log.exception("secure_docs：權限判斷失敗 (doc %s)", doc["id"])
        return False


def can_view_redacted(doc):
    return _is_owner(doc) or (doc["status"] == ATTACHED and _context_check(doc, 0))


def can_request_original(doc):
    """只有上傳者本人、負責審核這張申請的老師或行政人員"""
    if "username" not in session or doc["status"] == DRAFT:
        return False
    if _is_owner(doc):
        return True
    return doc["status"] == ATTACHED and session.get("role") in ("老師", "行政人員") and _context_check(doc, 1)


# ---------- 查看紀錄 ----------

def _logs():
    return _store().section("secure_doc_access_log", list)


def write_access(doc, result, reason=""):
    s = _store()
    entry = {"id": uuid.uuid4().hex[:12], "doc_id": doc["id"], "doc_name": doc["name"], "owner": doc["owner"],
             "context": doc.get("context"), "viewer": session.get("username", ""),
             "viewer_name": session.get("full_name", ""), "viewer_role": session.get("role", ""),
             "reason": str(reason or "")[:200], "result": result, "at": _ts(_now())}
    with s.lock:
        _logs().append(entry)
        del _logs()[:-5000]  # 只留最近 5000 筆
        s.save()
    return entry


# ---------- 驗證碼與查看授權 ----------

def _otps():
    return _store().section("secure_doc_otps", dict)


def _grants():
    return _store().section("secure_doc_grants", dict)


def _key(doc_id):
    return f"{doc_id}:{session.get('username', '')}"


def _hash_code(code, salt):
    return hmac.new(_secret(), f"{salt}:{code}".encode(), hashlib.sha256).hexdigest()


def otp_demo_mode():
    flag = os.getenv("SECURE_DOC_OTP_DEMO", "").strip()
    if flag:
        return flag == "1"
    return not os.getenv("SMTP_HOST")


def _email_for_session():
    if session.get("role") == "學生" and session.get("student_id"):
        from attendance.notify import campus_email
        return campus_email(session["student_id"])
    return f"{session.get('username', '').lower()}@{os.getenv('STAFF_EMAIL_DOMAIN', 'ukn.edu.tw')}"


def _mask_email(email):
    name, _, domain = email.partition("@")
    return f"{name[:2]}***@{domain}"


def _send_code(email, code, doc):
    from attendance.notify import get_mailer
    get_mailer().send(email, "【康寧大學】查看原件驗證碼",
                      f"您正在申請查看「{doc['name']}」的原件。\n驗證碼：{code}（5 分鐘內有效）\n如果不是您本人操作，請立即通知學務處。")


def _locked_until(doc_id):
    rec = _otps().get(_key(doc_id)) or {}
    until = rec.get("locked_until")
    if until and until > _ts(_now()):
        return until
    return None


def _live_grant(doc_id):
    g = _grants().get(_key(doc_id))
    return g if g and g["expires"] > _ts(_now()) else None


# ---------- 路由 ----------

def _login_required():
    if "username" not in session:
        return _error("請先登入", 401)
    return None


def _doc_or_404(doc_id, check):
    doc = get_doc(doc_id)
    if not doc or not check(doc):
        return None, _error("找不到這份文件", 404)
    return doc, None


def view(doc):
    owner_draft = _is_owner(doc) and doc["status"] == DRAFT
    data = {"id": doc["id"], "name": doc["name"], "ext": doc["ext"], "size": doc["size"], "status": doc["status"],
            "pages": doc["pages"], "auto_count": doc["auto_count"], "masked_count": len(doc["boxes"]),
            "ocr_mode": doc["ocr_mode"], "ocr_note": OCR_NOTE if doc["ocr_mode"] == "none" else "",
            "is_owner": _is_owner(doc), "can_request_original": can_request_original(doc),
            "reason_required": not _is_owner(doc), "otp_demo": otp_demo_mode()}
    if owner_draft:
        data["boxes"] = doc["boxes"]
        data["page_urls"] = [f"/api/secure-docs/{doc['id']}/draft-page/{p}" for p in range(len(doc["pages"]))]
    elif doc["status"] != DRAFT:
        data["redacted_urls"] = [f"/api/secure-docs/{doc['id']}/redacted/{p}" for p in range(len(doc["pages"]))]
    grant = _live_grant(doc["id"]) if "username" in session else None
    if grant:
        data["grant_expires"] = grant["expires"]
        data["grant_left"] = max(0, int((datetime.strptime(grant["expires"], "%Y-%m-%d %H:%M:%S") - _now()).total_seconds()))
        data["original_urls"] = [f"/api/secure-docs/{doc['id']}/original/{p}" for p in range(len(doc["pages"]))]
    return data


@bp.route("/api/secure-docs/status", methods=["GET"])
def status():
    ocr = pages.ocr_status()
    return jsonify({"status": "success", "ocr_available": ocr["available"], "ocr_lang": ocr["lang"],
                    "ocr_note": "" if ocr["available"] else OCR_NOTE, "otp_demo": otp_demo_mode()}), 200


@bp.route("/api/secure-docs", methods=["POST"])
def upload():
    """multipart：file、purpose (scholarship / application)；只有學生本人上傳自己的證件"""
    err = _login_required()
    if err:
        return err
    if session.get("role") != "學生":
        return _error("只有學生可以上傳申請證件", 403)
    f = request.files.get("file")
    if not f or not f.filename:
        return _error("請選擇要上傳的檔案")
    try:
        doc = create_doc(session["username"], session.get("student_id"), f.filename, f.read(), request.form.get("purpose", ""))
    except DocError as e:
        return _error(str(e))
    return jsonify({"status": "success", "message": f"已自動遮蔽 {doc['auto_count']} 處", "data": view(doc)}), 201


@bp.route("/api/secure-docs/<doc_id>", methods=["GET", "DELETE"])
def doc_info(doc_id):
    err = _login_required()
    if err:
        return err
    doc, err = _doc_or_404(doc_id, can_view_redacted)
    if err:
        return err
    if request.method == "DELETE":
        if not _is_owner(doc) or doc["status"] == ATTACHED:
            return _error("已送出的文件不能刪除", 409)
        delete_doc(doc["id"])
        return jsonify({"status": "success", "message": "已刪除"}), 200
    return jsonify({"status": "success", "data": view(doc)}), 200


@bp.route("/api/secure-docs/<doc_id>/draft-page/<int:page>", methods=["GET"])
def draft_page(doc_id, page):
    """確認前讓上傳者看自己的原圖來調整遮蔽框 (確認後就沒有這個入口)"""
    err = _login_required()
    if err:
        return err
    doc, err = _doc_or_404(doc_id, lambda d: _is_owner(d) and d["status"] == DRAFT)
    if err:
        return err
    if not 0 <= page < len(doc["pages"]):
        return _error("找不到這一頁", 404)
    images, _, _ = pages.load_pages(_read_original(doc), doc["ext"], with_text=False)
    return Response(pages.png_bytes(images[page]), mimetype="image/png", headers={"Cache-Control": "private, no-store"})


@bp.route("/api/secure-docs/<doc_id>/boxes", methods=["PUT"])
def update_boxes(doc_id):
    """{boxes: [{page, x, y, w, h, kind?, auto?}], confirm: bool}；座標是 0~1 的比例"""
    err = _login_required()
    if err:
        return err
    doc, err = _doc_or_404(doc_id, lambda d: _is_owner(d))
    if err:
        return err
    if doc["status"] != DRAFT:
        return _error("已確認的文件不能再修改遮蔽範圍", 409)
    data = request.get_json(silent=True) or {}
    doc = set_boxes(doc, data.get("boxes"), confirm=bool(data.get("confirm")))
    msg = f"已確認，共遮蔽 {len(doc['boxes'])} 處" if doc["status"] == CONFIRMED else "已更新遮蔽範圍"
    return jsonify({"status": "success", "message": msg, "data": view(doc)}), 200


@bp.route("/api/secure-docs/<doc_id>/redacted/<int:page>", methods=["GET"])
def redacted_page(doc_id, page):
    err = _login_required()
    if err:
        return err
    doc, err = _doc_or_404(doc_id, lambda d: d["status"] != DRAFT and can_view_redacted(d))
    if err:
        return err
    if not 0 <= page < len(doc["pages"]):
        return _error("找不到這一頁", 404)
    with open(_redacted_path(doc["id"], page), "rb") as fh:
        return Response(fh.read(), mimetype="image/png", headers={"Cache-Control": "private, no-store"})


@bp.route("/api/secure-docs/<doc_id>/file", methods=["GET"])
def redacted_file(doc_id):
    err = _login_required()
    if err:
        return err
    doc, err = _doc_or_404(doc_id, can_view_redacted)
    if err:
        return err
    return redacted_response(doc["id"])


@bp.route("/api/secure-docs/<doc_id>/original/request", methods=["POST"])
def request_original(doc_id):
    """{reason}：審核者必填。寄出 (或展示模式直接回傳) 6 位數驗證碼"""
    err = _login_required()
    if err:
        return err
    doc, err = _doc_or_404(doc_id, can_view_redacted)
    if err:
        return err
    if not can_request_original(doc):
        write_access(doc, "無權限")
        return _error("你沒有查看這份原件的權限", 403)
    reason = str((request.get_json(silent=True) or {}).get("reason") or "").strip()
    if not _is_owner(doc) and len(reason) < 2:
        return _error("請填寫查看原因")
    until = _locked_until(doc["id"])
    if until:
        return _error(f"驗證碼錯太多次，已鎖定到 {until[11:16]}，請稍後再試", 423)
    code = f"{secrets.randbelow(10 ** 6):06d}"
    salt = secrets.token_hex(8)
    s = _store()
    with s.lock:
        _otps()[_key(doc["id"])] = {"hash": _hash_code(code, salt), "salt": salt, "tries": 0, "reason": reason[:200],
                                   "expires": _ts(_now() + OTP_TTL)}
        s.save()
    email = _email_for_session()
    demo = otp_demo_mode()
    if not demo:
        try:
            _send_code(email, code, doc)
        except Exception as e:
            log.warning("secure_docs：驗證碼寄送失敗 (%s)", type(e).__name__)
            return _error("驗證碼寄送失敗，請稍後再試", 502)
    write_access(doc, "寄出驗證碼", reason)
    data = {"expires_in": int(OTP_TTL.total_seconds()), "email": _mask_email(email), "demo": demo}
    if demo:
        data["demo_code"] = code  # 展示模式：畫面上直接顯示並標「展示用」
    msg = "展示模式：驗證碼直接顯示在下方（正式環境會寄到信箱）" if demo else f"驗證碼已寄到 {_mask_email(email)}，5 分鐘內有效"
    return jsonify({"status": "success", "message": msg, "data": data}), 200


@bp.route("/api/secure-docs/<doc_id>/original/verify", methods=["POST"])
def verify_original(doc_id):
    err = _login_required()
    if err:
        return err
    doc, err = _doc_or_404(doc_id, can_view_redacted)
    if err:
        return err
    if not can_request_original(doc):
        write_access(doc, "無權限")
        return _error("你沒有查看這份原件的權限", 403)
    code = "".join(str((request.get_json(silent=True) or {}).get("code") or "").split())
    key, s = _key(doc["id"]), _store()
    with s.lock:
        rec = _otps().get(key)
        until = _locked_until(doc["id"])
        if until:
            result = ("鎖定中", f"驗證碼錯太多次，已鎖定到 {until[11:16]}，請稍後再試", 423)
        elif not rec or not rec.get("hash"):
            result = ("沒有驗證碼", "請先按「取得驗證碼」", 400)
        elif rec["expires"] <= _ts(_now()):
            _otps().pop(key, None)
            result = ("驗證碼過期", "驗證碼已過期，請重新取得", 400)
        elif hmac.compare_digest(_hash_code(code, rec["salt"]), rec["hash"]):
            _otps().pop(key, None)
            expires = _ts(_now() + GRANT_TTL)
            _grants()[key] = {"expires": expires, "reason": rec.get("reason", "")}
            result = ("成功", None, 200)
        else:
            rec["tries"] += 1
            if rec["tries"] >= OTP_MAX_TRIES:
                _otps()[key] = {"locked_until": _ts(_now() + LOCK_TTL)}
                result = ("錯太多次鎖定", f"驗證碼錯 {OTP_MAX_TRIES} 次，已鎖定 15 分鐘", 423)
            else:
                result = ("驗證碼錯誤", f"驗證碼錯誤，還可以再試 {OTP_MAX_TRIES - rec['tries']} 次", 400)
        reason = (rec or {}).get("reason", "")
        s.save()
    label, message, code_status = result
    write_access(doc, "查看原件" if label == "成功" else label, reason)
    if label != "成功":
        return _error(message, code_status)
    return jsonify({"status": "success", "message": "驗證成功，原件開放 10 分鐘", "data": view(doc)}), 200


@bp.route("/api/secure-docs/<doc_id>/original/<int:page>", methods=["GET"])
def original_page(doc_id, page):
    """驗證通過 10 分鐘內：伺服器畫好浮水印的圖片 (不提供原檔)"""
    err = _login_required()
    if err:
        return err
    doc, err = _doc_or_404(doc_id, can_view_redacted)
    if err:
        return err
    if not can_request_original(doc) or not _live_grant(doc["id"]):
        return _error("查看時間已到或尚未驗證，請重新申請查看原件", 403)
    if not 0 <= page < len(doc["pages"]):
        return _error("找不到這一頁", 404)
    from flask import g
    g.approval_original = _read_original(doc)
    images, _, _ = pages.load_pages(g.approval_original, doc["ext"], with_text=False)
    marked = pages.watermark(images[page], session.get("username", ""))
    return Response(pages.png_bytes(marked), mimetype="image/png",
                    headers={"Cache-Control": "private, no-store", "Content-Disposition": "inline",
                             "X-Content-Type-Options": "nosniff"})


@bp.route("/api/secure-docs/access-log/mine", methods=["GET"])
def my_access_log():
    """學生：誰在什麼時候看過 (或申請看) 我的原件；我自己看的不列"""
    err = _login_required()
    if err:
        return err
    me = session["username"]
    with _store().lock:
        rows = [dict(r) for r in _logs() if r["owner"] == me and r["viewer"] != me]
    rows.reverse()
    return jsonify({"status": "success", "data": rows[:200]}), 200


@bp.route("/api/admin/secure-docs/access-log", methods=["GET"])
def all_access_log():
    err = _login_required()
    if err:
        return err
    if session.get("role") not in LOG_ROLES:
        return _error("權限不足", 403)
    q = str(request.args.get("q") or "").strip().lower()
    with _store().lock:
        rows = [dict(r) for r in _logs()]
    if q:
        rows = [r for r in rows if q in f"{r['doc_name']} {r['owner']} {r['viewer']} {r['viewer_name']} {r['result']}".lower()]
    rows.reverse()
    return jsonify({"status": "success", "data": rows[:500]}), 200
