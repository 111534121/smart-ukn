"""期中審查總覽、申請期間與班級通知。"""
import hashlib
import json
from datetime import date, datetime, timedelta, timezone

from flask import request, session

from campus.class_events import local_assistant
from . import bp, _teams, _store, _ok, _error, _ts, _members_targets, _advisor_target

TAIPEI = timezone(timedelta(hours=8))
OTHER_DATES = ("proposal", "recheck", "final")
DEFAULT = dict(proposal="", recheck="", final="", opens="", due="", correction="", allow_late=False, allow_resubmit=True,
               three_days=True, one_day=True, revision=0)


def settings():
    return {**DEFAULT, **_store().data.get("im_midterm_dates", {})}


RESUBMIT_DAYS = 7  # 12/29：老師／科助退回後，系統自動給 7 天補件


def resubmit_due(today=None):
    """退回當下自動指派的補件截止日 (退回日＋7 天)"""
    return ((today or datetime.now(TAIPEI).date()) + timedelta(days=RESUBMIT_DAYS)).isoformat()


def auto_due(key, today=None):
    """科助沒設定時，系統依學期週次自動算的截止日 (各階段開學後第幾週)"""
    from . import STAGE_WEEK, _semester_start
    return (_semester_start(today or datetime.now(TAIPEI).date()) + timedelta(weeks=STAGE_WEEK[key])).isoformat()


def window(stage, today=None):
    """期中審查的送件期間。12/29：期限改成系統自動 ——
    退回：科助設的補件截止日 → 退回時系統自動給的 7 天 → 申請截止日；
    沒有退回：科助設的申請截止日 → 系統依學期週次自動算。
    系統自動的期限逾期仍可送 (標逾期)；科助自己設的期限照「允許逾期送件」開關"""
    cfg = settings()
    today = (today or datetime.now(TAIPEI).date()).isoformat()
    returned = stage["status"] == "已退回"
    if returned and cfg["correction"]:
        due, source = cfg["correction"], "科助設定"
    elif returned and stage.get("resubmit_due"):
        due, source = stage["resubmit_due"], "系統自動 (退回後 7 天)"
    elif cfg["due"]:
        due, source = cfg["due"], "科助設定"
    else:
        due, source = auto_due("midterm"), "系統自動 (依學期週次)"
    reason = ""
    if returned and not cfg["allow_resubmit"]:
        reason = "補件尚未開放，請聯絡科助"
    elif cfg["opens"] and today < cfg["opens"]:
        reason = f'{cfg["opens"]} 起開放送件'
    elif due and today > due and not cfg["allow_late"] and source == "科助設定":
        reason = "已超過截止日，請聯絡科助"
    return dict(due=due, reason=reason, returned=returned, source=source,
                late=bool(due and today > due), allow_late=cfg["allow_late"] or source != "科助設定")


def stage_window(team, key, today=None):
    """任一階段的截止日：期中看 window()；其他階段被退回時用退回後 7 天，否則用階段截止日"""
    st = team["stages"][key]
    if key == "midterm":
        return window(st, today)
    from . import stage_due
    today = today or datetime.now(TAIPEI).date()
    returned = st["status"] == "已退回"
    if returned and st.get("resubmit_due"):
        due, source = st["resubmit_due"], "系統自動 (退回後 7 天)"
    else:
        due = stage_due(key, today).isoformat()
        source = "科助設定" if settings().get(key) else "系統自動 (依學期週次)"
    return dict(due=due, reason="", returned=returned, source=source, late=today.isoformat() > due, allow_late=True)


@bp.put("/api/projects/midterms/settings")
def set_dates():
    if not local_assistant():
        return _error("限資管科助設定", 403)
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return _error("請提供期限設定")
    cfg = DEFAULT.copy()
    for key in ("opens", "due", "correction", *OTHER_DATES):
        value = data.get(key, settings().get(key, "") if key in OTHER_DATES else "")
        try:
            cfg[key] = "" if value == "" else date.fromisoformat(value).isoformat()
        except (TypeError, ValueError):
            return _error("日期格式錯誤")
    if cfg["opens"] and cfg["due"] and cfg["opens"] > cfg["due"]:
        return _error("申請截止日不能早於開放日")
    if cfg["correction"] and (not cfg["due"] or cfg["correction"] < cfg["due"]):
        return _error("請先設定申請截止日，補件截止日不得更早")
    for key in ("allow_late","allow_resubmit","three_days","one_day"):
        if type(data.get(key)) is not bool:
            return _error("請確認送件與提醒設定")
        cfg[key] = data[key]
    with _store().lock:
        if data.get("revision") != settings()["revision"]:
            return _error("設定已更新，請重新整理後再試", 409)
        cfg.update(revision=data["revision"]+1, by=session["username"], at=_ts())
        _store().data["im_midterm_dates"] = cfg
        _store().save()
    return _ok(cfg)


def deadlines(who, today):
    """學生的專題截止提醒 (前 3 天、前 1 天)：期中送件／補件，和各階段被退回後的 7 天補件期限"""
    if who["role"] != "學生":
        return []
    from . import STAGE_NAME
    cfg = settings()
    result = []
    for team in _store().data.get("im_project_teams", []):
        if team.get("demo") or not any(m["student_id"] == who["student_id"] for m in team["members"]):
            continue
        for key, st in team["stages"].items():
            if st["status"] not in ("待送件", "已退回") or (key != "midterm" and st["status"] != "已退回"):
                continue
            w = stage_window(team, key, today)
            if not w["due"] or w["reason"]:
                continue
            days = (date.fromisoformat(w["due"])-today).days
            if (days == 3 and cfg["three_days"]) or (days == 1 and cfg["one_day"]):
                task = "補件" if w["returned"] else "送件"
                result.append(dict(title=f"專題{STAGE_NAME[key]}{task} · {team['name']}", end_date=w["due"],
                                   office="資管科", link={"tab": "tab-projects"}))
    return result


def remaining(due, now=None):
    if not due:
        return ""
    end = datetime.fromisoformat(due).replace(tzinfo=TAIPEI) + timedelta(days=1)
    seconds = (end - (now or datetime.now(TAIPEI))).total_seconds()
    if seconds <= 0:
        return "已逾期"
    minutes = int(seconds // 60)
    if not minutes:
        return "剩不到 1 分鐘"
    days, minutes = divmod(minutes, 1440)
    hours, minutes = divmod(minutes, 60)
    return "剩餘 " + (f"{days} 天 " if days else "") + (f"{hours} 小時 " if hours else "") + f"{minutes} 分鐘"


def submission_info(team, key):
    st = team["stages"][key]
    w = stage_window(team, key)
    ready = team["advisor_status"] == "已確認" and st["status"] in ("待送件", "已退回")
    return dict(due=w["due"], reason=w["reason"], can_notify=bool(ready and not w["reason"] and w["due"]))


def reminder(team):
    st = team["stages"]["midterm"]
    w = window(st)
    if st["status"] in ("待送件", "已退回") and not w["reason"]:
        label = "補件重送" if w["returned"] else "上傳期中簡報和書面報告"
        when = ""
        if w["due"]:
            when = "（已逾期，仍可送件）" if w["late"] else f'（截止日 {w["due"]}）'
        return label+when, _members_targets(team), [m["name"] for m in team["members"]]
    if st["status"] == "審查中":
        target = _advisor_target(team)
        if target:
            return "審閱期中申請表並簽核", [target], [team["advisor"]+" 老師"]
    if st.get("office_approved") and not st.get("paper"):
        return "繳交紙本簡報 3 份與書面報告 1 份", _members_targets(team), [m["name"] for m in team["members"]]
    return None


def summary(team):
    last = team.get("last_midterm_notice", {})
    return dict(remindable=bool(reminder(team)), last_notice=last, advisor_status=team["advisor_status"],
                proposal_status=team["stages"]["proposal"]["status"])


@bp.post("/api/projects/midterms/reminders")
def notify():
    import interaction
    if not local_assistant():
        return _error("限資管科助催繳", 403)
    data = request.get_json(silent=True)
    ids = data.get("ids") if isinstance(data,dict) else None
    if not isinstance(ids,list) or not ids or not all(type(i) is int for i in ids):
        return _error("請先選擇組別")
    from . import STAGES
    key = data.get("stage", "midterm")
    if not isinstance(key, str) or key not in dict(STAGES):
        return _error("無效的繳交階段")
    student_only = "stage" in data
    title = dict(STAGES)[key]
    with _store().lock:
        teams = [t for t in _teams() if not t.get("demo") and t["id"] in ids]
        if len(teams) != len(set(ids)):
            return _error("組別已變更，請重新整理",409)
        batch = []
        for team in teams:
            stage = team["stages"][key]
            info = submission_info(team, key)
            if student_only:
                if not info["can_notify"]:
                    return _error("組別已繳交、未開放或尚未設定期限，請重新整理", 409)
                label = ("補件重送" if stage["status"] == "已退回" else "繳交") + title + "資料"
                item = label, _members_targets(team), [m["name"] for m in team["members"]]
            else:
                item = reminder(team)
            if not item:
                return _error("案件狀態已改變或不在送件期間，請重新整理",409)
            label, targets, people = item
            due = info["due"] if stage["status"] in ("待送件", "已退回") else ""
            batch.append(dict(id=team["id"], name=team["name"], people=people, targets=targets,
                              text=f"請{label}。請至「專題審查」查看進度。", due=due, stage=key,
                              status=stage["status"], student_only=student_only,
                              version=len(stage.get("versions",[])), last=team.get("last_"+key+"_notice")))
        digest = hashlib.sha256(json.dumps(batch,sort_keys=True).encode()).hexdigest()
        # Recalculate at send time without invalidating a preview on every minute boundary.
        for entry in batch:
            if entry["due"]:
                entry["text"] += f' 截止 {entry["due"]} 23:59（台灣時間），{remaining(entry["due"])}。'
        if data.get("action") == "preview":
            return _ok(dict(key=digest, items=[{k:v for k,v in b.items() if k!="targets"} for b in batch]))
        if data.get("action") != "send" or data.get("key") != digest:
            return _error("收件人或案件狀態已改變，請重新預覽",409)
        for team, entry in zip(teams,batch):
            notice = interaction.push(entry["targets"], "application", title+"提醒 · "+team["name"],
                                      entry["text"], {"tab":"tab-projects"}, f"project:{team['id']}")
            team["last_"+key+"_notice"] = dict(at=_ts(), by=session["username"], id=notice["id"])
        _store().save()
        return _ok(message=f"已發送 {len(batch)} 組站內提醒")
