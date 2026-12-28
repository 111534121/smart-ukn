"""②校務管理：統計儀表板、決策建議、CSV 匯出。

資料來源：線上申請 (online_applications)、獎助學金申請、問題反映、①的滿意度與退件原因；
CAMPUS_DEMO_DATA 沒關掉時再加上 demo.py 的展示資料 (日期相對今天，畫面會標「含展示資料」)。

權限 (依權限只看自己單位)：
  老師      → 導師班學生的申請、導師班的專題組別；不看問題反映
  行政人員  → 帳號有設定處室 (office) 就只看該處室 (例：教務處 → 課務組、註冊組…)；沒設定看全校
  管理員    → 全校
"""
import csv
import io
import logging
import re
from datetime import date, datetime
from types import SimpleNamespace
from urllib.parse import quote

from flask import Blueprint, Response, jsonify, request, session

from . import demo, rules, stats as stats_mod

log = logging.getLogger(__name__)

bp = Blueprint("insights", __name__)
deps = SimpleNamespace()

VIEW_ROLES = ("老師", "行政人員", "教職員", "內容管理人員", "處室承辦", "科助", "管理員", "系統管理員")
ALL_SCOPE_ROLES = ("管理員", "系統管理員")
FILTER_MAX = 60


def init_app(app, app_deps):
    deps.__dict__.update(app_deps.__dict__)
    app.register_blueprint(bp)


def _error(message, code=400):
    return jsonify({"status": "error", "message": message}), code


def _day(value):
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    if isinstance(value, datetime):
        return value.date()
    try:
        return date.fromisoformat(str(value)[:10])
    except ValueError:
        return None


def unit_of(office):
    """處室比對單位：「教務處註冊組」→「教務處」、「通識教育中心」→「通識教育中心」"""
    m = re.match(r"^(.+?(?:處|中心))", str(office or ""))
    return m.group(1) if m else str(office or "")


# ---------- 讀真實資料，整理成統計用的紀錄 ----------

def _threads():
    import interaction
    return interaction.all_threads()


def application_records():
    import applications
    import interaction
    threads = _threads()
    students = {}
    out = []
    for app in deps.load_applications():
        submitted = _day(app.get("submitted_at"))
        if not submitted:
            continue
        sid = app["student_id"]
        if sid not in students:
            students[sid] = deps.load_student(sid) or {}
        last = app["history"][-1] if app["history"] else {}
        status = {"已完成": "approved", "已退回": "rejected", "已撤回": "withdrawn"}.get(app["status"], "pending")
        t = threads.get(f"application:{app['id']}") or {}
        out.append({
            "id": f"app-{app['id']}", "source": "application", "type": app["business_name"], "office": applications._office_of(app),
            "class": students[sid].get("class_name") or "", "student_id": sid, "submitted": submitted,
            "finished": _day(last.get("at")) if status != "pending" else None, "status": status,
            "reject_tag": (last.get("tag") or t.get("reject_tag") or interaction.classify_reason(last.get("note"))) if status == "rejected" else None,
            "waiting_since": _day(last.get("at")) or submitted, "rating": (t.get("rating") or {}).get("stars"),
        })
    return out


def scholarship_records():
    import interaction
    import scholarship_apply
    threads = _threads()
    out = []
    students = {}
    for app in deps.load_scholarship_apps():
        submitted = _day(app.get("submitted_at"))
        if not submitted:
            continue
        sid = app["student_id"]
        if sid not in students:
            students[sid] = deps.load_student(sid) or {}
        status = {"已核准": "approved", "已退回": "rejected", "已撤回": "withdrawn"}.get(app["status"], "pending")
        t = threads.get(f"scholarship:{app['id']}") or {}
        out.append({
            "id": f"sch-{app['id']}", "source": "scholarship", "type": "獎助學金申請", "office": scholarship_apply.STAMP_OFFICE,
            "class": students[sid].get("class_name") or "", "student_id": sid, "submitted": submitted,
            "finished": _day(app.get("reviewed_at")) or submitted if status != "pending" else None, "status": status,
            "reject_tag": (t.get("reject_tag") or interaction.classify_reason(app.get("review_note"))) if status == "rejected" else None,
            "waiting_since": submitted, "rating": (t.get("rating") or {}).get("stars"),
        })
    return out


def issue_records():
    out = []
    for r in deps.load_issues():
        created = _day(r.get("created_at"))
        if created:
            out.append({"id": r["id"], "kind": r.get("kind"), "status": r.get("status"), "created": created})
    return out


def collect(today):
    records = application_records() + scholarship_records()
    issues = issue_records()
    if _demo_on():
        records += demo.demo_records(today)
        issues += demo.demo_issues(today)
    # 專題審查完成率：資管科「專題審查申請系統」的組別 (展示資料開著時含虛構展示組)
    try:
        import im_projects
        projects = im_projects.insight_teams(today)
    except Exception:
        log.exception("校務統計：讀取專題組別失敗")
        projects = demo.demo_projects(today) if _demo_on() else []
    return records, issues, projects


def _demo_on():
    import interaction
    return interaction.demo_enabled()


# ---------- 權限範圍 ----------

def scope(records, issues, projects):
    role = session.get("role")
    if role in ALL_SCOPE_ROLES:
        return records, issues, projects, "全校"
    if role == "老師":
        cls = session.get("advised_class") or ""
        return ([r for r in records if cls and r["class"] == cls], [],
                [p for p in projects if cls and p["class"] == cls], f"導師班 {cls}" if cls else "沒有導師班")
    office = unit_of(session.get("office"))
    if office:
        return [r for r in records if unit_of(r["office"]) == office], issues, projects, office
    return records, issues, projects, "全校"


def _filters():
    office = str(request.args.get("office") or "").strip()[:FILTER_MAX]
    type_ = str(request.args.get("type") or "").strip()[:FILTER_MAX]
    period = request.args.get("period") or "month"
    if period not in stats_mod.PERIODS:
        return None, _error("期間只能是 week、month、semester")
    return {"office": office, "type": type_, "period": period}, None


def build(today=None):
    today = today or date.today()
    if "username" not in session:
        return None, _error("請先登入", 401)
    if session.get("role") not in VIEW_ROLES:
        return None, _error("權限不足，僅限老師與行政人員", 403)
    f, err = _filters()
    if err:
        return None, err
    records, issues, projects, label = scope(*collect(today))
    options = {"offices": sorted({r["office"] for r in records}), "types": sorted({r["type"] for r in records})}
    if f["office"]:
        records = [r for r in records if r["office"] == f["office"]]
    if f["type"]:
        records = [r for r in records if r["type"] == f["type"]]
    result = stats_mod.compute(records, issues, projects, today, f["period"])
    return {"stats": result, "advice": rules.run(result), "scope": label, "filters": f, "options": options,
            "demo": _demo_on(), "thresholds": rules.THRESHOLDS}, None


@bp.route("/api/insights/summary", methods=["GET"])
def summary():
    data, err = build()
    if err:
        return err
    return jsonify({"status": "success", "data": data}), 200


@bp.route("/api/insights/export.csv", methods=["GET"])
def export_csv():
    data, err = build()
    if err:
        return err
    buf = io.StringIO()
    w = csv.writer(buf)
    s = data["stats"]
    w.writerow([f"校務統計（{s['period_label']} {s['start']} ～ {s['today']}）", f"範圍：{data['scope']}",
                "含展示資料" if data["demo"] else ""])
    w.writerows(stats_mod.csv_rows(s))
    w.writerow([])
    w.writerow(["決策建議"])
    for adv in data["advice"].values():
        w.writerow([adv["text"]])
    name = f"校務統計_{s['period_label']}_{s['today']}.csv"
    body = "﻿" + buf.getvalue()  # BOM：Excel 直接打開中文不會亂碼
    return Response(body.encode("utf-8"), mimetype="text/csv; charset=utf-8", headers={
        "Content-Disposition": f"attachment; filename=insights.csv; filename*=UTF-8''{quote(name)}",
        "Cache-Control": "no-store"})
