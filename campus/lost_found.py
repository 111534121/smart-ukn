"""遺失物招領 (12/24 官網學生專區第 6 項，新功能)。

- 登入的人 (學生、老師、行政人員) 都可以登錄撿到的東西：名稱、類別、地點、撿到時間、說明、照片
- 失主按「這是我的」，寫可以證明是自己的特徵 (例：裡面有什麼、哪裡有刮痕)；同一件東西可以有好幾個人認領
- 學生事務處 (行政案件工作台分派在學生事務處的承辦人) 與管理員確認交還給誰，其他認領自動結束
- 招領期限 30 天 (示範，依學務處公告調整)，過期沒人領自動下架；登錄的人或學務處也可以自己下架
認領人的姓名與說明只有學務處和認領人自己看得到。資料存在 campus_store.json 的 lost_found_items。
"""
from datetime import date, datetime, timedelta

from flask import Blueprint, request

from .common import current_user, deps, error, next_id, now_str, ok, require, store, user_key

bp = Blueprint("campus_lost_found", __name__)

KEEP_DAYS = 30
CATEGORIES = ("證件卡片", "錢包皮夾", "3C 產品", "鑰匙", "衣物配件", "水壺餐具", "雨傘", "書本文具", "其他")
ACTIVE = ("招領中", "待確認領回")
POST_ROLES = ("學生", "老師", "教職員", "行政人員", "內容管理人員", "處室承辦", "科助", "住宿管理員", "管理員", "系統管理員")
TEXT_MAX = {"title": 40, "place": 60, "description": 300, "note": 200}


def _demo_items():
    """示範資料：兩件招領中的東西 (日期依今天推算)"""
    today = date.today()
    d1, d2 = today - timedelta(days=2), today - timedelta(days=6)
    return [
        {"id": 1, "title": "藍色保溫水壺", "category": "水壺餐具", "place": "第一教學大樓 3F C3080 教室", "found_at": f"{d1} 12:10",
         "description": "500ml，杯蓋有貓咪貼紙", "photo": "", "finder_key": "user:demo", "finder_name": "示範登錄",
         "status": "招領中", "claims": [], "expires_on": (d1 + timedelta(days=KEEP_DAYS)).isoformat(),
         "returned_to": "", "handled_by": "", "created_at": f"{d1} 12:30:00"},
        {"id": 2, "title": "黑色折疊傘", "category": "雨傘", "place": "行政大樓 1F 大廳", "found_at": f"{d2} 17:40",
         "description": "自動開收，握把有一圈白色膠帶", "photo": "", "finder_key": "user:demo", "finder_name": "示範登錄",
         "status": "招領中", "claims": [], "expires_on": (d2 + timedelta(days=KEEP_DAYS)).isoformat(),
         "returned_to": "", "handled_by": "", "created_at": f"{d2} 18:00:00"},
    ]


def items():
    return store.section("lost_found_items", _demo_items)


def expire_old(today=None):
    """過了招領期限還沒人領回的自動下架 (讀取時順便處理，不用另外排程)"""
    today = (today or date.today()).isoformat()
    changed = 0
    with store.lock:
        for it in items():
            if it["status"] in ACTIVE and it["expires_on"] < today:
                it["status"] = "已下架"
                it["handled_by"] = "過期自動下架"
                changed += 1
        if changed:
            store.save()
    return changed


def staff(user):
    from .office_hours import counseling_staff  # 學生事務處承辦人 (住宿管理除外) 與管理員
    return counseling_staff(user)


def view(it, user):
    key, is_staff = user_key(), staff(user)
    mine_claim = next((c for c in it["claims"] if c["key"] == key), None)
    out = {k: v for k, v in it.items() if k not in ("claims", "finder_key")}
    out.update(claim_count=len([c for c in it["claims"] if c.get("status") != "未領回"]), is_finder=it["finder_key"] == key,
               my_claim=mine_claim, can_manage=is_staff)
    if is_staff:
        out["claims"] = it["claims"]
    if not is_staff and it["status"] == "已領回":
        out["returned_to"] = "已交還失主" if not mine_claim else out["returned_to"]
    return out


def _text(data, key):
    return str(data.get(key) or "").strip()[:TEXT_MAX[key]]


def _notify(targets, title, body=""):
    try:
        import interaction
        interaction.push(targets, "other", title, body, {"tab": "tab-lostfound"})
    except Exception:
        pass


def _target(key):
    return {"user": key}


@bp.route("/api/campus/lost-found", methods=["GET"])
@require()
def list_items():
    u = current_user()
    expire_old()
    key = user_key()
    rows = []
    for it in items():
        mine = it["finder_key"] == key or any(c["key"] == key for c in it["claims"])
        if it["status"] in ACTIVE or mine or staff(u):
            rows.append(view(it, u))
    rows.sort(key=lambda r: (r["status"] not in ACTIVE, r["found_at"]), reverse=False)
    active = sorted([r for r in rows if r["status"] in ACTIVE], key=lambda r: r["found_at"], reverse=True)
    closed = sorted([r for r in rows if r["status"] not in ACTIVE], key=lambda r: r["found_at"], reverse=True)
    return ok(data=active + closed, categories=CATEGORIES, keep_days=KEEP_DAYS, is_staff=staff(u),
              can_post=u["role"] in POST_ROLES)


@bp.route("/api/campus/lost-found", methods=["POST"])
@require(*POST_ROLES)
def post_item():
    u = current_user()
    form = request.form if request.form else (request.get_json(silent=True) or {})
    title, place, description = _text(form, "title"), _text(form, "place"), _text(form, "description")
    category = form.get("category")
    missing = [n for n, v in (("東西名稱", title), ("撿到地點", place)) if not v]
    if missing:
        return error(f"還沒填：{'、'.join(missing)}")
    if category not in CATEGORIES:
        return error("請選擇類別")
    raw_at = str(form.get("found_at") or "").strip().replace("T", " ")[:16]
    try:
        found = datetime.strptime(raw_at, "%Y-%m-%d %H:%M")
    except ValueError:
        return error("請填撿到的日期與時間")
    if found > datetime.now() + timedelta(minutes=5) or found < datetime.now() - timedelta(days=KEEP_DAYS):
        return error(f"撿到時間要在最近 {KEEP_DAYS} 天內，而且不能是未來")
    photo = ""
    f = request.files.get("photo")
    if f and f.filename:
        url, _name, ftype = deps.save_uploaded_file(f, prefix="lostfound")
        if not url or ftype != "image":
            return error("照片只收 JPG、PNG 圖片")
        photo = url
    with store.lock:
        rows = items()
        it = {"id": next_id(rows), "title": title, "category": category, "place": place, "found_at": found.strftime("%Y-%m-%d %H:%M"),
              "description": description, "photo": photo, "finder_key": user_key(), "finder_name": u["full_name"],
              "status": "招領中", "claims": [], "expires_on": (found.date() + timedelta(days=KEEP_DAYS)).isoformat(),
              "returned_to": "", "handled_by": "", "created_at": now_str()}
        rows.append(it)
        store.save()
    deps.write_audit_log("lost_found_items", it["id"], "新增", after={"title": title, "place": place})
    return ok(message=f"已登錄招領：{title}；請把東西送到學務處生活輔導組 (行政大樓 1 樓) 保管", data=view(it, u))[0], 201


def _find(item_id):
    return next((it for it in items() if it["id"] == item_id), None)


@bp.route("/api/campus/lost-found/<int:item_id>/claim", methods=["POST"])
@require(*POST_ROLES)
def claim(item_id):
    u = current_user()
    note = _text(request.get_json(silent=True) or {}, "note")
    if not note:
        return error("請寫可以證明是你的東西的特徵 (例：裡面有什麼、哪裡有刮痕)")
    key = user_key()
    with store.lock:
        expire_old()
        it = _find(item_id)
        if not it or it["status"] not in ACTIVE:
            return error("這件東西已經領回或下架了", 404)
        if it["finder_key"] == key:
            return error("這是你自己登錄的招領", 400)
        if any(c["key"] == key for c in it["claims"]):
            return error("你已經認領過了，等學務處聯絡你", 409)
        it["claims"].append({"key": key, "name": u["full_name"], "student_id": u.get("student_id") or "", "role": u["role"],
                             "note": note, "at": now_str(), "status": "待確認"})
        it["status"] = "待確認領回"
        store.save()
    deps.write_audit_log("lost_found_items", item_id, "修改", after={"claim_by": key})
    _notify([_target(key)], f"已送出認領：{it['title']}", "帶證件到學務處生活輔導組 (行政大樓 1 樓) 確認後領回")
    return ok(message="已送出認領，帶證件到學務處生活輔導組 (行政大樓 1 樓) 確認後就能領回", data=view(it, u))


@bp.route("/api/campus/lost-found/<int:item_id>/return", methods=["POST"])
@require()
def confirm_return(item_id):
    u = current_user()
    if not staff(u):
        return error("確認領回由學務處處理", 403)
    data = request.get_json(silent=True) or {}
    with store.lock:
        it = _find(item_id)
        if not it:
            return error("找不到這件招領", 404)
        if it["status"] not in ACTIVE:
            return error("這件東西已經領回或下架了", 409)
        target = next((c for c in it["claims"] if c["key"] == data.get("claim_key")), None)
        if not target:
            return error("請選擇要交還給哪一位認領人")
        for c in it["claims"]:
            c["status"] = "已領回" if c is target else "未領回"
        it.update(status="已領回", returned_to=f"{target['name']} {target['student_id']}".strip(), handled_by=u["full_name"])
        store.save()
    deps.write_audit_log("lost_found_items", item_id, "修改", after={"status": "已領回", "returned_to": target["key"]})
    _notify([_target(target["key"])], f"已領回：{it['title']}", f"學務處 {u['full_name']} 確認")
    others = [_target(c["key"]) for c in it["claims"] if c is not target]
    if others:
        _notify(others, f"「{it['title']}」已由其他認領人領回", "如果真的是你的，請到學務處生活輔導組詢問")
    return ok(message=f"已確認交還給 {target['name']}", data=view(it, u))


@bp.route("/api/campus/lost-found/<int:item_id>/withdraw", methods=["POST"])
@require()
def withdraw(item_id):
    u = current_user()
    with store.lock:
        it = _find(item_id)
        if not it or not (it["finder_key"] == user_key() or staff(u)):
            return error("找不到這件招領", 404)
        if it["status"] not in ACTIVE:
            return error("已經結案了", 409)
        it.update(status="已下架", handled_by=u["full_name"])
        store.save()
    deps.write_audit_log("lost_found_items", item_id, "修改", after={"status": "已下架"})
    if it["claims"]:
        _notify([_target(c["key"]) for c in it["claims"]], f"招領「{it['title']}」已下架", "請洽學務處生活輔導組")
    return ok(message="已下架", data=view(it, u))
