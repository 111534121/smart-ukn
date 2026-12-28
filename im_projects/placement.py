"""Department review, assignment and acknowledgement of advisor-approved choices."""
import time
import os
from flask import request, session, render_template, current_app, Response, make_response
from public_portal import public_site_url
from .demo_gateway import START, guarded, TOKEN
from . import (bp, midterm, _intern, _store, _save, _ts, _error, _ok, _sites,
               _flow_status, _intern_push, deps)
from .department_internships import _resume, people_for

STAFF, CHAIR = "待科助審查", "待科主任複審"
SUPPLEMENT, REVISE = "待補履歷", "待修改志願"
ALLOCATE, CONFIRM, DONE = "待分發", "待學生確認", "已完成"


def stage(rec):
    if _flow_status(rec) != "已送科助":
        return _flow_status(rec) or "尚未填寫"
    return rec.get("workflow", {}).get("stage", STAFF)


def public(rec):
    flow = (rec or {}).get("workflow", {})
    return dict(stage=stage(rec), version=flow.get("version", 1),
                allocation=flow.get("allocation"), events=flow.get("events", []),
                signed=[role for role, key in (("科助", "staff_signature"), ("科主任", "director_signature"))
                        if flow.get(key)])


def new_round(rec):
    flow = rec.setdefault("workflow", {})
    flow["version"] = flow.get("version", 0) + 1
    flow["stage"] = STAFF
    flow.pop("pending", None)


def frozen(data, sid):
    rec = data["choices"].get(sid)
    return stage(rec) in (CHAIR, ALLOCATE, CONFIRM, DONE) or (
        stage(rec) == STAFF and (sid in data["resumes"] or rec.get("workflow", {}).get("pending")))


def used(site_id):
    return sum(r.get("workflow", {}).get("allocation", {}).get("id") == site_id
               for r in _intern()["choices"].values())


def _role(sid):
    from campus.class_events import local_assistant
    if session.get("role") == "學生" and session.get("student_id") == sid:
        return "學生"
    role = "科主任" if midterm.director() else "科助" if local_assistant() else None
    if role:
        if sid in people_for(deps.department_students(), _intern()):
            return role


def _event(flow, role, label, note):
    flow.setdefault("events", []).append(dict(role=role, action=label, note=note, at=_ts(),
                                               by=session.get("full_name") or session["username"]))


def _reset(flow):
    old = {k: flow.pop(k) for k in ("staff_signature", "director_signature", "snapshot") if k in flow}
    if old:
        flow.setdefault("archive", []).append(dict(version=flow["version"], **old))
    flow.pop("pending", None)


def _issue(flow, current, lan):
    store = midterm._signatures()
    os.makedirs(store.folder, exist_ok=True)
    token, _ = store.new_sign_token(session["username"], session.get("full_name") or session["username"],
                                    time.time(), minutes=5)
    flow["pending"] = dict(status=current, pending_stage=current, pending_hash=midterm._hash(token),
                           pending_score=None, version=flow["version"])
    _save()
    path = "/internship/sign#" + token
    base = public_site_url()
    if os.getenv("MIDTERM_DEMO_DIR"):
        tunnel = current_app.config.get("MIDTERM_TUNNEL")
        base = tunnel() if tunnel else None
        link = base + "/demo-midterm/0#" + token if base else None
    elif base:
        link = base.rstrip("/") + path
    elif request.is_secure and request.host.split(":")[0] not in ("localhost", "127.0.0.1"):
        link = request.host_url.rstrip("/") + path
    elif lan and request.remote_addr == "127.0.0.1":
        from .placement_lan import temporary_url
        link = temporary_url(token)
    else:
        link = None
    return _ok(dict(token=token, path=path, qr=midterm._qr_svg(link).decode() if link else None,
                    lan=not link and request.remote_addr == "127.0.0.1" and not os.getenv("MIDTERM_DEMO_DIR")))


@bp.route("/internship/sign", methods=["GET", "POST"])
def phone_entry():
    token = request.headers.get("X-Demo-Sign", "")
    if not token and request.method == "GET":
        return guarded(Response(START.replace("期中審查", "實習申請"), mimetype="text/html"))
    if not TOKEN.fullmatch(token):
        return _error("無效的簽名連結", 410)
    return guarded(make_response(phone(token)))


def phone(token):
    with _store().lock:
        store = midterm._signatures()
        info = store.sign_token(token, time.time())
        if info:
            for sid, rec in _intern()["choices"].items():
                flow = rec.get("workflow", {})
                pending = flow.get("pending", {})
                if (pending and pending["status"] == stage(rec) and pending["version"] == flow["version"]
                        and midterm._match(pending, token)):
                    if request.method == "POST":
                        return midterm.receive_signature(pending, store, token)
                    context = f"實習志願與履歷 · {sid} · 第 {flow['version']} 版 · {stage(rec)}"
                    return render_template("seal_sign.html", valid=True, name=info["name"], project=context,
                                           internship=True, token=token), 200, {
                        "Cache-Control": "no-store", "Referrer-Policy": "no-referrer"}
        return _error("連結已使用或失效，請重新產生", 410)


@bp.post("/api/internship/process/<sid>")
def process(sid):
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return _error("請送出表單")
    role = _role(sid)
    if not role:
        return _error("無權操作", 403)
    action = body.get("action")
    note = str(body.get("comment") or "").strip()
    if len(note) > 500:
        return _error("留言最多 500 字")
    with _store().lock:
        data = _intern()
        rec = data["choices"].get(sid)
        if not rec or not rec.get("forwarded_at"):
            return _error("尚未由導師送交科助", 409)
        current = stage(rec)
        flow = rec.setdefault("workflow", {})
        flow.setdefault("version", 1)
        if body.get("stage") != current or body.get("version") != flow["version"]:
            return _error("案件已更新，請重新整理", 409)
        reviewer = (role, current) in (("科助", STAFF), ("科主任", CHAIR))
        if action == "comment" and note:
            label = "留言"
        elif ((reviewer and action in ("supplement", "revise", "back"))
              or (role == "科助" and current == ALLOCATE and action == "revise")):
            if not note:
                return _error("請填寫退回原因")
            if action == "back" and role != "科主任":
                return _error("無權退回科助", 403)
            _reset(flow)
            if action == "revise":
                rec["status"] = REVISE
                label = "退回修改志願，學生改完重送科助"
            elif action == "supplement":
                flow["stage"] = SUPPLEMENT
                flow["previous_doc"] = data["resumes"].get(sid, {}).get("doc")
                label = "通知補交履歷"
            else:
                new_round(rec)
                label = "退回科助重審"
        elif role == "學生" and current == SUPPLEMENT and action == "resubmit":
            doc = _resume(data, sid)
            if not doc or doc["id"] == flow.get("previous_doc"):
                return _error("請先上傳新履歷")
            new_round(rec)
            label = "履歷補件重送"
        elif reviewer and action in ("sign-link", "poll", "approve"):
            doc = _resume(data, sid)
            if not doc:
                return _error("履歷尚未齊全，請先通知補件")
            if action == "sign-link":
                return _issue(flow, current, body.get("lan") is True)
            pending = flow.get("pending")
            if not pending or pending["status"] != current or pending["version"] != flow["version"]:
                return _error("請重新簽名", 409)
            if action == "poll":
                token = str(body.get("signature_token") or "")
                info = midterm._signatures().token_info(token)
                if (not info or info["username"] != session["username"] or info["expires"] <= time.time()
                        or not midterm._match(pending, token)):
                    return _error("簽名已失效", 410)
                return _ok(bool(pending.get("pending_image")))
            try:
                midterm.confirm_signature(pending, body)
            except ValueError as exc:
                return _error(str(exc))
            key = midterm.KEYS[midterm.ROLES[current]]
            flow[key] = dict(pending[key], ip=request.remote_addr)
            flow.pop("pending")
            if current == STAFF:
                flow["snapshot"] = dict(choices=list(rec["choices"]), resume=doc["id"])
            flow["stage"] = CHAIR if current == STAFF else ALLOCATE
            label = "簽名通過" if current == STAFF else "簽名核准"
        elif role == "科助" and current == ALLOCATE and action == "assign":
            site_id = body.get("site")
            site = next((s for s in _sites() if s["id"] == site_id and not s.get("retired")), None)
            if not site or site_id not in rec["choices"]:
                return _error("請選擇學生志願內仍上架的單位")
            if site.get("slots") is not None and used(site_id) >= site["slots"]:
                return _error("名額已滿，請重新選擇", 409)
            flow["allocation"] = dict(id=site_id, name=site["name"], role=site.get("role"),
                                      rank=rec["choices"].index(site_id)+1, at=_ts())
            flow["stage"] = CONFIRM
            label = "公布分發 · " + site["name"]
        elif role == "學生" and current == CONFIRM and action == "confirm":
            flow["stage"] = DONE
            flow["confirmed_at"] = _ts()
            label = "確認實習單位"
        else:
            return _error("請輸入留言" if action == "comment" else "目前無法執行此操作", 403)
        _event(flow, role, label, note)
        _save()
        result = public(rec)
    import interaction
    targets = [] if role == "學生" else [interaction.student_target(sid)]
    if role != "科助":
        targets.append({"user": "user:cs"})
    if role != "科主任" and (result["stage"] == CHAIR or (action == "comment" and result["signed"])):
        targets.extend({"user": "user:" + user} for user in midterm.directors())
    _intern_push(targets, "實習志願 · "+label, note or result["stage"], sid)
    return _ok(result, label)
