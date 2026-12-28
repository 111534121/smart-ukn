"""問題反映：任何人 (含未登入) 都可以回報「資料有誤／資料過期／功能壞掉／建議」，自動帶上目前頁面與功能名稱，
可附一張截圖；管理員、行政人員在後台看得到，可標記處理中／已處理並寫回覆，處理完回報的人會在通知中心看到。

跟以前被裁撤的「意見箱」(/api/campus/feedback) 不同：這裡只收「網站本身的問題」，用來維護資料正確，
也當報告裡「使用者回饋」的證據。資料存 MySQL issue_reports 表 (db_migrations/0008 建表)，連不上時退回 campus_store.json。
後台顯示回報內容一定要 escapeHtml (12/12 測出後台會執行別人輸入的程式碼)。
"""
import time
from collections import deque
from threading import Lock

from flask import Blueprint, request

from .common import deps, error, ok, require, store, next_id, now_str, current_user, user_key, SCHOOL_STAFF_AND_ADMIN_ROLES

bp = Blueprint("campus_issue_reports", __name__)

KINDS = ("資料有誤", "資料過期", "功能壞掉", "建議")
STATUSES = ("待處理", "處理中", "已處理")
FIELDS = ("kind", "description", "page", "feature", "screenshot_url", "reporter_key", "reporter_name", "reporter_role",
          "status", "admin_note", "handled_by", "created_at", "updated_at")
SCREENSHOT_EXTS = {"png", "jpg", "jpeg", "webp"}
RATE_LIMIT, RATE_WINDOW = 5, 600  # 同一個 IP 10 分鐘內最多回報 5 次，避免被灌爆
_rate_lock = Lock()
_recent = {}


def _too_many(ip):
    now = time.monotonic()
    with _rate_lock:
        q = _recent.setdefault(ip, deque())
        while q and now - q[0] > RATE_WINDOW:
            q.popleft()
        if len(q) >= RATE_LIMIT:
            return True
        q.append(now)
        return False


def use_db():
    return deps.fetch_db_rows("SELECT COUNT(*) AS n FROM issue_reports") is not None


def _row(r):
    item = dict(r)
    for k in ("created_at", "updated_at"):
        if item.get(k) is not None:
            item[k] = str(item[k])[:19]
    return item


def all_reports():
    if use_db():
        return [_row(r) for r in deps.fetch_db_rows("SELECT * FROM issue_reports ORDER BY id DESC") or []]
    return sorted((dict(x) for x in store.section("issue_reports", list)), key=lambda x: x["id"], reverse=True)


def insert_report(item):
    if use_db():
        res = deps.db_execute("INSERT INTO issue_reports (" + ", ".join(FIELDS) + ") VALUES (" + ", ".join(["%s"] * len(FIELDS)) + ")",
                              tuple(item.get(k) for k in FIELDS))
        if res is None:
            raise ConnectionError("問題反映寫入資料庫失敗")
        return {**item, "id": res["lastrowid"]}
    with store.lock:
        items = store.section("issue_reports", list)
        full = {"id": next_id(items), **item}
        items.append(full)
        store.save()
        return dict(full)


def update_report(report_id, patch):
    if use_db():
        keys = list(patch)
        deps.db_execute("UPDATE issue_reports SET " + ", ".join(f"{k}=%s" for k in keys) + " WHERE id=%s",
                        tuple(patch[k] for k in keys) + (report_id,))
        return next((r for r in all_reports() if r["id"] == report_id), None)
    with store.lock:
        target = next((r for r in store.section("issue_reports", list) if r["id"] == report_id), None)
        if not target:
            return None
        target.update(patch)
        store.save()
        return dict(target)


@bp.route("/api/campus/issue-reports", methods=["POST"])
def create_report():
    if _too_many(request.remote_addr or "unknown"):
        return error("回報太頻繁了，請過幾分鐘再試", 429)
    data = request.form if (request.form or request.files) else (request.get_json(silent=True) or {})
    kind = str(data.get("kind") or "").strip()
    if kind not in KINDS:
        return error(f"請選擇問題類型（{'／'.join(KINDS)}）")
    description = str(data.get("description") or "").strip()
    if len(description) < 4:
        return error("請簡單說明一下問題（至少 4 個字）")
    screenshot_url = None
    f = request.files.get("screenshot")
    if f and f.filename:
        ext = f.filename.rsplit(".", 1)[-1].lower() if "." in f.filename else ""
        if ext not in SCREENSHOT_EXTS:
            return error("截圖只收 PNG、JPG、WEBP 圖片")
        screenshot_url, _, _ = deps.save_uploaded_file(f, prefix="issue")
        if not screenshot_url:
            return error("截圖內容不是真的圖片檔，請重新截圖後再上傳")
    u = current_user()
    now = now_str()
    item = insert_report({
        "kind": kind, "description": description[:1000],
        "page": str(data.get("page") or "").strip()[:200], "feature": str(data.get("feature") or "").strip()[:100],
        "screenshot_url": screenshot_url,
        "reporter_key": user_key() if u else None,
        "reporter_name": (u or {}).get("full_name") or "未登入的使用者",
        "reporter_role": (u or {}).get("role") or "未登入",
        "status": "待處理", "admin_note": "", "handled_by": "", "created_at": now, "updated_at": now,
    })
    return ok(message="已收到你的回報，謝謝！處理完會在通知中心告訴你" if u else "已收到你的回報，謝謝！", data={"id": item["id"]})


@bp.route("/api/campus/issue-reports/mine", methods=["GET"])
@require()
def my_reports():
    me = user_key()
    return ok(data=[{k: r.get(k) for k in ("id", "kind", "description", "page", "feature", "status", "admin_note", "created_at", "updated_at")}
                    for r in all_reports() if r.get("reporter_key") == me])


@bp.route("/api/admin/issue-reports", methods=["GET"])
@require(*SCHOOL_STAFF_AND_ADMIN_ROLES)
def admin_list():
    status = request.args.get("status", "")
    items = [r for r in all_reports() if not status or r["status"] == status]
    counts = {s: sum(1 for r in all_reports() if r["status"] == s) for s in STATUSES}
    return ok(data=items, counts=counts, kinds=list(KINDS), statuses=list(STATUSES))


@bp.route("/api/admin/issue-reports/<int:report_id>", methods=["PUT"])
@require(*SCHOOL_STAFF_AND_ADMIN_ROLES)
def admin_update(report_id):
    data = request.get_json(silent=True) or {}
    status = str(data.get("status") or "").strip()
    if status not in STATUSES:
        return error(f"狀態只能是 {'／'.join(STATUSES)}")
    before = next((r for r in all_reports() if r["id"] == report_id), None)
    if not before:
        return error("找不到這筆回報", 404)
    u = current_user()
    updated = update_report(report_id, {"status": status, "admin_note": str(data.get("admin_note") or "").strip()[:300],
                                        "handled_by": u.get("full_name") or "", "updated_at": now_str()})
    deps.write_audit_log("issue_reports", report_id, "修改", before={"status": before["status"]}, after={"status": status})
    note = str(data.get("admin_note") or "").strip()[:300]
    notified = False
    if before.get("reporter_key") and (status != before["status"] or (note and note != (before.get("admin_note") or ""))):
        import interaction  # 回覆 / 狀態改變 → 反映者的通知中心
        interaction.push([{"user": before["reporter_key"]}], "feedback", f"你反映的問題{status}：{before['kind']}",
                         f"回覆：{note}" if note else f"「{(before.get('description') or '')[:40]}」",
                         {"tab": "tab-notifcenter"}, f"issue:{report_id}")
        notified = True
    return ok(message=f"已標記為「{status}」" + ("，已通知反映者" if notified else ""), data=updated)
