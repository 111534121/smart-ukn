"""③個人學習：學習指標、落點分析、二技升學建議 (計算在 learning/logic.py)。

權限：
- 學生看自己的，家長看綁定的孩子 (session 的 student_id)；不接受從網址指定別人的學號
- 老師只看導師班的成績分布 (人數與區間，不給個人排名、不給姓名)
- 落點只給自己的 PR 與「前 25%」這類區間；少於 5 人顯示「人數不足」
資料：歷年成績 (student_credits)、GPA (students.gpa，沒有時用歷年成績換算)、修業科目表比對、學業預警、缺曠、
      證照／競賽 (certificates)、獎懲與幹部 (student_records)、專題 (im_projects)。二技資料在 learning/data/twotech_115.json。
"""
import json
import os
from datetime import date
from types import SimpleNamespace

from flask import Blueprint, jsonify, session

from . import logic

bp = Blueprint("learning", __name__)
deps = SimpleNamespace()
HERE = os.path.dirname(os.path.abspath(__file__))
TWOTECH_FILE = os.path.join(HERE, "data", "twotech_115.json")


def init_app(app, app_deps):
    global deps
    deps = app_deps
    app.register_blueprint(bp)


def _ok(**payload):
    return jsonify({"status": "success", **payload}), 200


def _error(message, code=400):
    return jsonify({"status": "error", "message": message}), code


def _target_student():
    """學生本人、家長的孩子；其他身分回傳錯誤"""
    role = session.get("role")
    if not role:
        return None, _error("請先登入", 401)
    if role not in ("學生", "家長"):
        return None, _error("這一頁只給學生和家長看", 403)
    sid = session.get("student_id")
    if not sid:
        return None, _error("帳號沒有綁定學號", 403)
    stu = deps.load_student(sid)
    if not stu:
        return None, _error("查無學籍資料", 404)
    return stu, None


def twotech_config():
    with open(TWOTECH_FILE, encoding="utf-8") as f:
        return json.load(f)


def _credits_of_factory():
    cmap = {c["course_id"]: c for c in deps.load_course_map()}
    return (lambda cid: int((cmap.get(cid) or {}).get("credits") or 0)), (lambda cid: (cmap.get(cid) or {}).get("course_name") or cid)


def metric_for(stu, credits_of, records=None):
    """排名用的歷年成績：學校的 GPA；沒有時用歷年成績換算 4.0 制"""
    if stu.get("gpa") is not None:
        return float(stu["gpa"])
    recs = records if records is not None else deps.load_student_credits(stu["student_id"])
    return logic.gpa_from_records(recs, credits_of)


def _peer_metrics(peers, credits_of):
    need = [p["student_id"] for p in peers if p.get("gpa") is None]
    many = deps.load_credits_many(need) if need else {}
    return {p["student_id"]: metric_for(p, credits_of, many.get(p["student_id"], [])) for p in peers}


def placement_for(stu):
    credits_of, name_of = _credits_of_factory()
    my_records = deps.load_student_credits(stu["student_id"])
    mine = metric_for(stu, credits_of, my_records)
    class_peers = deps.load_peers(class_name=stu.get("class_name")) if stu.get("class_name") else []
    dept_peers = deps.load_peers(dept_id=stu.get("dept_id"), grade_level=stu.get("grade_level")) if stu.get("dept_id") else []
    for group in (class_peers, dept_peers):
        if not any(p["student_id"] == stu["student_id"] for p in group):
            group.append(stu)
    class_m = _peer_metrics(class_peers, credits_of)
    dept_m = _peer_metrics(dept_peers, credits_of)
    # 各科：自己每科最近一次的分數 vs 班上同一科
    my_latest = {}
    for r in my_records:
        if r.get("score") is not None and credits_of(r["course_id"]) > 0:
            my_latest[r["course_id"]] = float(r["score"])
    peer_records = deps.load_credits_many([p["student_id"] for p in class_peers])
    peer_latest = {}
    for sid, recs in peer_records.items():
        latest = {}
        for r in recs:
            if r.get("score") is not None:
                latest[r["course_id"]] = float(r["score"])
        for cid, s in latest.items():
            peer_latest.setdefault(cid, []).append(s)
    return {
        "metric": "歷年 GPA（4.0 制）", "my_value": mine,
        "class": logic.placement(mine, list(class_m.values()), f"班上（{stu.get('class_name') or '—'}）", "班上"),
        "dept": logic.placement(mine, list(dept_m.values()), "科內同年級", "科內同年級"),
        "courses": logic.course_placements(my_latest, peer_latest, name_of) if my_latest else [],
    }


@bp.route("/api/learning/indicators", methods=["GET"])
def indicators():
    stu, err = _target_student()
    if err:
        return err
    sid = stu["student_id"]
    credits_of, name_of = _credits_of_factory()
    records = deps.load_student_credits(sid)
    audit = deps.graduation_audit(sid)
    passed = {r["course_id"] for r in records if r.get("is_passed")}
    earned = sum(credits_of(c) for c in passed) if records else None
    try:
        attendance = deps.attendance(sid)
    except Exception:
        attendance = None
    early = deps.early_warning(sid) if records else None
    return _ok(student={"student_id": sid, "full_name": stu.get("full_name"), "class_name": stu.get("class_name")},
               graduation=logic.graduation_progress(audit, earned, deps.graduation_threshold),
               trend={**logic.trend_summary(logic.semester_averages(records, credits_of)),
                      "summer": logic.summer_terms(records, credits_of, name_of)},
               warnings=logic.warnings_summary(early, attendance))


@bp.route("/api/learning/placement", methods=["GET"])
def my_placement():
    stu, err = _target_student()
    if err:
        return err
    return _ok(student={"student_id": stu["student_id"], "full_name": stu.get("full_name")}, **placement_for(stu))


@bp.route("/api/learning/placement/class", methods=["GET"])
def class_distribution():
    """導師看自己導師班的分布：只有人數與區間"""
    role = session.get("role")
    if not role:
        return _error("請先登入", 401)
    if role != "老師":
        return _error("只有導師可以看班級分布", 403)
    cls = session.get("advised_class")
    if not cls:
        return _error("你目前沒有導師班", 403)
    credits_of, _ = _credits_of_factory()
    peers = deps.load_peers(class_name=cls)
    values = list(_peer_metrics(peers, credits_of).values())
    return _ok(class_name=cls, metric="歷年 GPA（4.0 制）", **logic.distribution(values))


@bp.route("/api/learning/twotech", methods=["GET"])
def twotech():
    stu, err = _target_student()
    if err:
        return err
    sid = stu["student_id"]
    cfg = twotech_config()
    rank = placement_for(stu)["dept"]
    certs = [c for c in deps.load_certs(sid) if c.get("status") == "已通過"]
    records = deps.load_records(sid)
    team = deps.team_for(sid)
    assets = logic.student_assets(certs, records, team, rank)
    return _ok(student={"student_id": sid, "full_name": stu.get("full_name"), "grade_level": stu.get("grade_level")},
               year_label=cfg["year_label"], disclaimer=cfg["disclaimer"], sources=cfg["sources"],
               assets=assets, cards=logic.school_cards(cfg, assets), skill=logic.skill_channel_hint(cfg, assets),
               skill_cards=logic.skill_cards(cfg, assets),
               english_note=cfg["english_note"], timeline=logic.timeline(cfg, date.today()), timeline_note=cfg["timeline_note"])


def twotech_deadlines(who, today=None):
    """通知中心的二技時程提醒：資管 4、5 年級學生，各時程前 remind_days 天內出現"""
    if who.get("role") != "學生" or not who.get("student_id"):
        return []
    stu = deps.load_student(who["student_id"])
    cfg = twotech_config()
    if not stu or stu.get("dept_id") != "CS" or stu.get("grade_level") not in cfg.get("remind_grades", []):
        return []
    return [{"title": t["title"] + "（二技升學）", "end_date": t["date"], "office": "技專校院招生委員會聯合會",
             "link": {"tab": "tab-twotech"}, "remind_days": cfg.get("remind_days", 14)} for t in cfg["timeline"]]
