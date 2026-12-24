"""證照、比賽獎狀與作品集上傳：學生上傳 → 班導確認後才算數 → 同年級持有人數統計。

資料存放 (T10)：
- MySQL 的 certificates 已有 review_status 欄位 (執行 init_db.py) → 上傳與審核都存在 certificates 表，
  畢業門檻直接讀同一張表 (只算 kind='證照' 且 review_status='已通過')
- 連不上 MySQL 或還沒補欄位 → 退回 data/campus_store.json (示範模式)，
  通過審核的證照同步加入記憶體的 deps.certificates
- 第一次連上 MySQL 時，自動把 campus_store.json 裡學生上傳的紀錄搬進 certificates
"""
import json
import re

from flask import Blueprint, request

from .common import deps, error, ok, require, store, next_id, now_str, current_user, find_student, all_students, SCHOOL_STAFF_AND_ADMIN_ROLES

bp = Blueprint("campus_certs", __name__)

KINDS = ("證照", "競賽", "作品")
MAX_FILES = 4

# 可抵免學分的證照門檻：對應校規法規知識庫「語言證照抵免辦法」的既有條文，
# match_keywords 命中其一即視為持有該類證照；之後若有更多抵免規則，照同樣格式往下加即可。
CERT_EXEMPTION_RULES = [
    {
        "id": "toeic550", "match_keywords": ["多益", "TOEIC"], "min_score": 550, "label": "多益 (TOEIC) 550 分以上",
        "exempts_course": "基礎英文(一)、基礎英文(二)", "credits": 4, "office": "教務處註冊組",
        "note": "通過全民英檢中高級、多益 550 分以上或同等國際英語檢定標準者，得申請抵免。",
    },
    {
        "id": "gept_mid", "match_keywords": ["全民英檢", "GEPT"], "levels": ["中高級", "高級", "優級"], "label": "全民英檢 (GEPT) 中高級複試通過",
        "exempts_course": "基礎英文(一)、基礎英文(二)", "credits": 4, "office": "教務處註冊組",
        "note": "通過全民英檢中高級、多益 550 分以上或同等國際英語檢定標準者，得申請抵免。",
    },
]


# 示範模式的比賽與作品：(學號, 類別, 名稱, 主辦單位, 日期, 名次, 說明)
DEMO_CONTESTS_AND_WORKS = [
    ("S112001", "競賽", "校內程式設計競賽", "康寧大學資訊管理科", "2026-05-20", "第二名", ""),
    ("S112002", "競賽", "全國技藝競賽 資訊技術類", "教育部國民及學前教育署", "2026-05-15", "佳作", ""),
    ("S112002", "作品", "校園失物招領 App", "", "2026-06-10", "", "課堂期末專案，可以拍照登記失物"),
    ("S112005", "競賽", "校內英文單字比賽", "康寧大學語言中心", "2026-04-22", "第一名", ""),
]


RULE_ONLY_KEYS = ("match_keywords", "min_score", "levels")


def meets_rule(rule, cert_name):
    """證照名稱有沒有達到這條抵免門檻：多益要寫出 550 分以上、全民英檢要中高級以上 (初級、中級不算)"""
    name = str(cert_name or "")
    if not any(kw in name for kw in rule["match_keywords"]):
        return False
    if rule.get("min_score"):
        return any(int(x) >= rule["min_score"] for x in re.findall(r"\d{3}", name))
    if rule.get("levels"):
        return any(level in name for level in rule["levels"])
    return True


EXEMPTION_FORM_CODE = "english_waiver_form"  # 申請抵免用既有線上申辦的「通識外語證照免修 / 學分抵免申請書」


def exemption_reminder(student_id):
    """回傳這位學生「還沒有，但考到可以抵免學分」的證照清單；已持有同一條規則的證照就不再提醒"""
    held = [i["name"] for i in submissions() if i["student_id"] == student_id and i["status"] == "已通過"]
    reminders = []
    # 同一門課已經有一張達標的證照 (例：多益 600 分) 就不用再提醒考另一種 (全民英檢中高級)
    covered = {r["exempts_course"] for r in CERT_EXEMPTION_RULES if any(meets_rule(r, name) for name in held)}
    for rule in CERT_EXEMPTION_RULES:
        if rule["exempts_course"] not in covered:
            reminders.append({k: v for k, v in rule.items() if k not in RULE_ONLY_KEYS})
    return reminders


def cert_score_text(cert_name):
    """證照名稱裡的分數或級數 (例「多益測驗 600 分」→「600 分」、「全民英檢中高級」→「中高級」)，帶入申請表的成績欄"""
    name = cert_name or ""
    m = re.search(r"(\d{3})\s*分?", name)
    if m:
        return f"{m.group(1)} 分"
    return next((lv for lv in ("優級", "中高級", "高級", "中級", "初級") if lv in name), "")


def exemption_ready(student_id):
    """12/24：已經考到 (班導確認過) 可以抵免的證照 → 「申請抵免」走既有線上申辦逐關簽核 (導師 → 科主任 → 教務處)。
    同一門課只列一次；已經送過的帶申請狀態，不再出現申請按鈕"""
    import applications
    approved = [i for i in submissions() if i["student_id"] == student_id and i["status"] == "已通過"]
    item_id = applications.item_id_for_form(EXEMPTION_FORM_CODE)
    latest = applications.latest_application(student_id, item_id) if item_id is not None else None
    ready, courses = [], set()
    for rule in CERT_EXEMPTION_RULES:
        cert = next((c for c in approved if meets_rule(rule, c["name"])), None)
        if not cert or rule["exempts_course"] in courses:
            continue
        courses.add(rule["exempts_course"])
        ready.append({**{k: v for k, v in rule.items() if k not in RULE_ONLY_KEYS},
                      "cert_name": cert["name"], "cert_date": cert.get("issue_date") or "",
                      "apply_item_id": item_id,
                      "application": ({"id": latest["id"], "status": latest["status"]} if latest else None),
                      "prefill": {"exam_name": cert["name"], "score": cert_score_text(cert["name"]),
                                  "exam_date": cert.get("issue_date") or "",
                                  "course_name": f"{rule['exempts_course']}  共 {rule['credits']} 學分"}})
    return ready


# =====================================================================
# 資料存取：MySQL 有欄位就用 MySQL，否則用 campus_store.json
# =====================================================================

def use_db():
    if deps.fetch_db_rows("SELECT review_status FROM certificates LIMIT 1") is None:
        return False
    _import_json_once()
    return True


def _row_to_item(r):
    try:
        files = json.loads(r.get("attachments") or "[]")
    except ValueError:
        files = []
    return {
        "id": r["cert_id"], "student_id": r["student_id"], "student_name": r.get("full_name") or "",
        "class_name": r.get("class_name") or "", "admission_year": r.get("admission_year"),
        "kind": r.get("kind") or "證照", "name": r["cert_name"], "issuer": r.get("issuing_org") or "",
        "number": r.get("cert_number") or "", "issue_date": str(r.get("issue_date") or "")[:10],
        "award": r.get("award") or "", "description": r.get("description") or "", "files": files,
        "status": r.get("review_status") or "已通過", "reviewer": r.get("reviewer") or "",
        "review_note": r.get("review_note") or "", "created_at": str(r.get("created_at") or "")[:19],
        "reviewed_at": str(r.get("reviewed_at") or "")[:19],
    }


def _insert_db(item):
    res = deps.db_execute(
        "INSERT INTO certificates (student_id, kind, cert_name, issuing_org, cert_number, issue_date, award, description, "
        "attachments, review_status, reviewer, review_note, reviewed_at) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
        (item["student_id"], item["kind"], item["name"], item.get("issuer") or "", item.get("number") or None,
         item.get("issue_date") or None, item.get("award") or None, item.get("description") or None,
         json.dumps(item.get("files") or [], ensure_ascii=False), item["status"], item.get("reviewer") or None,
         item.get("review_note") or None, item.get("reviewed_at") or None))
    return res["lastrowid"]


def _import_json_once():
    """campus_store.json 裡學生上傳的紀錄 (不含「系統匯入」的既有證照) 搬進 MySQL，只做一次"""
    flags = store.data.setdefault("migrated_to_mysql", {})
    if flags.get("cert_submissions"):
        return
    with store.lock:
        for item in store.data.get("cert_submissions") or []:
            if item.get("reviewer") == "系統匯入":
                continue
            _insert_db(item)
        flags["cert_submissions"] = True
        store.save()


def submissions():
    """全部的上傳紀錄 (含系統匯入的既有證照)，格式與 JSON 版相同"""
    if use_db():
        rows = deps.fetch_db_rows(
            "SELECT c.*, s.full_name, s.class_name, s.admission_year FROM certificates c "
            "LEFT JOIN students s ON c.student_id = s.student_id ORDER BY c.cert_id") or []
        return [_row_to_item(r) for r in rows]
    return _json_submissions()


def add_submission(item):
    """item 不含 id；回傳含 id 的完整資料"""
    if use_db():
        new_id = _insert_db(item)
        return next(i for i in submissions() if i["id"] == new_id)
    with store.lock:
        items = _json_submissions()
        full = {"id": next_id(items), **item}
        items.append(full)
        store.save()
    return full


def remove_submission(item_id):
    if use_db():
        deps.db_execute("DELETE FROM certificates WHERE cert_id = %s", (item_id,))
        return
    with store.lock:
        items = _json_submissions()
        items[:] = [i for i in items if i["id"] != item_id]
        store.save()


def save_review(item_id, status, reviewer, note):
    reviewed_at = now_str()
    if use_db():
        deps.db_execute("UPDATE certificates SET review_status = %s, reviewer = %s, review_note = %s, reviewed_at = %s "
                        "WHERE cert_id = %s", (status, reviewer, note or None, reviewed_at, item_id))
        return next(i for i in submissions() if i["id"] == item_id)
    with store.lock:
        item = next(i for i in _json_submissions() if i["id"] == item_id)
        item.update(status=status, reviewer=reviewer, review_note=note, reviewed_at=reviewed_at)
        store.save()
    return item


def _json_submissions():
    def seed():
        # 既有證照資料視為已審核通過
        items = []
        for c in deps.certificates:
            stu = find_student(c["student_id"]) or {}
            items.append({
                "id": len(items) + 1, "student_id": c["student_id"], "student_name": stu.get("full_name", ""),
                "class_name": stu.get("class_name", ""), "admission_year": stu.get("admission_year"),
                "kind": "證照", "name": c["cert_name"], "issuer": c.get("issuing_org", ""),
                "number": c.get("cert_number", ""), "issue_date": c.get("issue_date", ""), "award": "",
                "description": "", "files": [], "status": "已通過", "reviewer": "系統匯入", "review_note": "",
                "created_at": f"{c.get('issue_date', '')} 00:00:00", "reviewed_at": now_str(),
            })
        # 示範用的比賽與作品 (虛構)
        for sid, kind, name, issuer, issue_date, award, desc in DEMO_CONTESTS_AND_WORKS:
            stu = find_student(sid) or {}
            items.append({
                "id": len(items) + 1, "student_id": sid, "student_name": stu.get("full_name", ""),
                "class_name": stu.get("class_name", ""), "admission_year": stu.get("admission_year"),
                "kind": kind, "name": name, "issuer": issuer, "number": "", "issue_date": issue_date, "award": award,
                "description": desc, "files": [], "status": "已通過", "reviewer": "系統匯入", "review_note": "",
                "created_at": f"{issue_date} 00:00:00", "reviewed_at": now_str(),
            })
        return items
    return store.section("cert_submissions", seed)


def sync_to_graduation(item):
    """示範模式：審核通過的證照加入畢業門檻計算用的記憶體資料 (MySQL 模式讀同一張表，不需要同步)"""
    if item["kind"] != "證照" or item["status"] != "已通過" or use_db():
        return
    if any(c["student_id"] == item["student_id"] and c["cert_name"] == item["name"] for c in deps.certificates):
        return
    deps.certificates.append({
        "cert_id": max((c["cert_id"] for c in deps.certificates), default=0) + 1,
        "student_id": item["student_id"], "cert_name": item["name"], "issuing_org": item["issuer"],
        "cert_number": item["number"], "theory_score": None, "practical_score": None,
        "cert_status": "及格發證", "issue_date": item["issue_date"],
    })


def init_sync():
    for item in submissions():
        sync_to_graduation(item)


def can_review(u, item):
    if u["role"] in SCHOOL_STAFF_AND_ADMIN_ROLES:
        from .admin_cases import is_dorm_staff
        if is_dorm_staff(u):
            return False
        return True
    return u["role"] == "老師" and u.get("advised_class") and u["advised_class"] == item["class_name"]


@bp.route("/api/campus/certs/mine", methods=["GET"])
@require("學生", "家長")
def my_certs():
    sid = current_user()["student_id"]
    items = [i for i in submissions() if i["student_id"] == sid]
    items.sort(key=lambda x: x["created_at"], reverse=True)
    return ok(data=items)


@bp.route("/api/campus/certs", methods=["POST"])
@require("學生")
def create_cert():
    u = current_user()
    form = request.form
    kind = form.get("kind", "證照")
    name = str(form.get("name") or "").strip()[:80]
    if kind not in KINDS:
        return error("類別只能是證照、競賽或作品")
    if not name:
        return error("請填寫名稱")
    if str(form.get("issue_date") or "").strip():
        date_err = deps.past_date_error(form.get("issue_date"), "取得／得獎日期")
        if date_err:
            return error(date_err)
    files = request.files.getlist("files")[:MAX_FILES]
    saved = []
    for f in files:
        if not f or not f.filename:
            continue
        url, original, ftype = deps.save_uploaded_file(f, prefix=f"cert_{u['student_id']}")
        if not url:
            return error(f"檔案格式不支援：{f.filename}（僅限 PDF、PNG、JPG、WEBP）")
        saved.append({"url": url, "name": original, "type": ftype})
    if kind != "作品" and not saved:
        return error("請上傳證書或獎狀的照片 / PDF，班導才能確認")
    stu = find_student(u["student_id"]) or {}
    item = add_submission({
            "student_id": u["student_id"], "student_name": u["full_name"],
            "class_name": stu.get("class_name") or u["class_name"], "admission_year": stu.get("admission_year"),
            "kind": kind, "name": name, "issuer": str(form.get("issuer") or "").strip()[:80],
            "number": str(form.get("number") or "").strip()[:50], "issue_date": str(form.get("issue_date") or "").strip()[:10],
            "award": str(form.get("award") or "").strip()[:60], "description": str(form.get("description") or "").strip()[:500],
            "files": saved, "status": "待審核", "reviewer": "", "review_note": "", "created_at": now_str(),
            "reviewed_at": "",
    })
    return ok(message="已送出，等班導確認後就會列入紀錄", data=item)


@bp.route("/api/campus/certs/<int:item_id>", methods=["DELETE"])
@require("學生")
def delete_cert(item_id):
    u = current_user()
    item = next((i for i in submissions() if i["id"] == item_id), None)
    if not item or item["student_id"] != u["student_id"]:
        return error("找不到這筆資料", 404)
    if item["status"] == "已通過":
        return error("已通過審核的紀錄不能自行刪除，請洽班導", 403)
    remove_submission(item_id)
    return ok(message="已刪除")


# ---------- 證照牆：便利貼自己排位置 ----------
# 位置存在 data/campus_store.json 的 cert_board (不用資料庫)：{學號: {證照 id: {"x": 0~1, "y": 0~1, "z": 疊放順序}}}
# x、y 是「便利貼左上角在牆上可移動範圍的比例」，手機、電腦牆的大小不同也排得一樣

def board_layout(student_id):
    return dict(store.section("cert_board", dict).get(student_id) or {})


@bp.route("/api/campus/certs/board", methods=["GET"])
@require("學生")
def get_board():
    sid = current_user()["student_id"]
    return ok(layout=board_layout(sid))


@bp.route("/api/campus/certs/board", methods=["PUT"])
@require("學生")
def save_board():
    """整面牆一起存；只收自己的證照，其他 id 直接忽略"""
    sid = current_user()["student_id"]
    positions = (request.get_json(silent=True) or {}).get("positions")
    if not isinstance(positions, dict):
        return error("positions 格式不正確")
    from .services import favorite_scholarships
    # 收藏的獎學金也貼在牆上，key 是 "sch-<獎學金 id>"
    mine = {str(i["id"]) for i in submissions() if i["student_id"] == sid} | \
           {f"sch-{i}" for i in favorite_scholarships(sid)}
    layout = {}
    for key, pos in positions.items():
        if str(key) not in mine or not isinstance(pos, dict):
            continue
        try:
            x, y, z = float(pos.get("x")), float(pos.get("y")), int(pos.get("z") or 0)
        except (TypeError, ValueError):
            return error("位置必須是數字")
        layout[str(key)] = {"x": round(min(max(x, 0.0), 1.0), 4), "y": round(min(max(y, 0.0), 1.0), 4),
                            "z": min(max(z, 0), 10000)}
    with store.lock:
        store.section("cert_board", dict)[sid] = layout
        store.save()
    return ok(message="已記住排列位置", layout=layout)


@bp.route("/api/campus/certs/review", methods=["GET"])
@require("老師", "行政人員", "管理員")
def review_list():
    u = current_user()
    from .admin_cases import is_dorm_staff
    if is_dorm_staff(u):
        return error("住宿管理帳號不能審核證照", 403)
    status = request.args.get("status", "待審核")
    items = [i for i in submissions() if can_review(u, i) and (status == "全部" or i["status"] == status)]
    items.sort(key=lambda x: x["created_at"], reverse=True)
    return ok(data=items, scope=u.get("advised_class") if u["role"] == "老師" else "全校")


@bp.route("/api/campus/certs/<int:item_id>/review", methods=["POST"])
@require("老師", "行政人員", "管理員")
def review(item_id):
    u = current_user()
    from .admin_cases import is_dorm_staff
    if is_dorm_staff(u):
        return error("住宿管理帳號不能審核證照", 403)
    data = request.get_json(silent=True) or {}
    action = data.get("action")
    if action not in ("approve", "reject"):
        return error("action 只能是 approve 或 reject")
    note = str(data.get("note", "")).strip()[:200]
    if action == "reject" and not note:
        return error("退回時請寫下原因，學生才知道要補什麼")
    item = next((i for i in submissions() if i["id"] == item_id), None)
    if not item:
        return error("找不到這筆資料", 404)
    if not can_review(u, item):
        return error("只有該班導師可以確認", 403)
    if item["status"] != "待審核":
        return error("案件已處理", 409)
    import signing
    response = signing.gate("certs", item, action == "approve", note)
    if response is not None:
        return response
    before = {"name": item.get("name"), "student_id": item.get("student_id"), "status": item["status"]}
    item = save_review(item_id, "已通過" if action == "approve" else "已退回", u["full_name"], note)
    deps.write_audit_log("certificates", item_id, "修改", before=before,
                         after={**before, "status": item["status"], "review_note": note})
    sync_to_graduation(item)
    try:
        import interaction
        interaction.push(
            [interaction.student_target(item["student_id"])], "application",
            f"{item.get('kind', '證照')}審核{item['status']}：{item.get('name', '')}",
            note or ("已同步計入畢業門檻" if action == "approve" else "請確認原因後補件"),
            {"tab": "tab-certs"}, f"cert:{item_id}",
        )
    except Exception:
        pass
    if signing.director():
        deps.notify_certificate(item["student_id"])
    return ok(message="已確認" if action == "approve" else "已退回", data=item)


@bp.route("/api/campus/certs/exemption-reminder", methods=["GET"])
@require("學生")
def exemption_reminder_route():
    """提醒：現在有管道可以考、考到能申請學分抵免的證照（只列出還沒持有的）"""
    sid = current_user()["student_id"]
    return ok(data=exemption_reminder(sid), ready=exemption_ready(sid))


@bp.route("/api/campus/certs/stats", methods=["GET"])
def stats():
    """同年級 (同一入學年度) 各證照的持有人數；只計算已通過審核的"""
    u = current_user()
    year = request.args.get("admission_year", type=int)
    if not year and u and u.get("student_id"):
        year = (find_student(u["student_id"]) or {}).get("admission_year")
    students = [s for s in all_students() if not year or s.get("admission_year") == year]
    sids = {s["student_id"] for s in students}
    approved = [i for i in submissions() if i["status"] == "已通過" and i["student_id"] in sids]
    per_cert = {}
    for kind in KINDS:
        per_cert[kind] = {}
    for i in approved:
        per_cert[i["kind"]].setdefault(i["name"], set()).add(i["student_id"])
    mine = set()
    if u and u.get("student_id"):
        mine = {i["name"] for i in approved if i["student_id"] == u["student_id"]}
    total = len(sids)

    def rows(kind):
        return sorted(({"name": n, "holders": len(s), "percent": round(len(s) / total * 100, 1) if total else 0,
                        "mine": n in mine} for n, s in per_cert[kind].items()), key=lambda r: -r["holders"])

    return ok(admission_year=year, cohort_size=total, certificates=rows("證照"), competitions=rows("競賽"),
              pending_count=sum(1 for i in submissions() if i["status"] == "待審核" and i["student_id"] in sids))
