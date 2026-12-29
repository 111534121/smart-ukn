"""Read-only timelines for the department roster. No documents or signature data."""
import applications
from applications.forms import IM_ONLINE
from . import _teams, _member_ids, _intern, _flow_public, NOT_NEEDED


def timeline(title, status, labels, index, note="", times=(), state="current"):
    steps = [dict(name=name, state="done" if i < index else state if i == index else "pending",
                  at=times[i] if i < len(times) else "") for i, name in enumerate(labels)]
    return dict(title=title, status=status, steps=steps, note=note)


def project(team):
    stages = team["stages"]
    status = team["advisor_status"]
    cards = [timeline("專題指導申請單", status, ["送出分組", "指導老師確認", "完成"],
                      3 if status == "已確認" else 1, team.get("advisor_note"), [team.get("created_at")],
                      "rejected" if "婉拒" in status else "current")]
    for key, title in [("proposal", "題目初審"), ("recheck", "題目複評"),
                       ("midterm", "期中進度審查申請表"), ("final", "期末審查")]:
        st = stages[key]
        status = st["status"]
        if status == NOT_NEEDED or (key == "recheck" and status == "未開放"):
            continue
        last = (st.get("reviews") or [{}])[-1]
        returned = status in ("已退回", "未通過")
        labels = ["線上送出", "指導老師審查", "完成"]
        times = [st.get("submitted_at"), last.get("at"), st.get("passed_at")]
        index = 3 if status == "已通過" else 1
        if key == "midterm":
            labels = ["線上送出", "指導老師簽名", "科助初審", "科主任複審", "紙本收件", "完成"]
            paper = (st.get("paper") or {}).get("at")
            signed = [(st.get(k) or {}).get("at") for k in ("signature", "staff_signature", "director_signature")]
            times = [st.get("submitted_at"), *signed, paper, paper]
            index = {"審查中": 1, "待科助審查": 2, "待科主任複審": 3,
                     "已通過": 6 if paper else 4}.get(status, 1 + sum(map(bool, signed)))
            if status == "已通過":
                status = "已完成" if paper else "已簽核，待收紙本"
            if returned:
                times[index] = last.get("at")
        if status in ("未開放", "待送件"):
            index = 0
        cards.append(timeline(title, status, labels, index, last.get("comment") if returned else "", times,
                              "rejected" if returned else "pending" if status == "未開放" else "current"))
    return dict(name=team["name"], topic=team.get("topic"), cards=cards)


def progress(sid, team_ids=None):
    result = dict(teams=[project(t) for t in _teams() if sid in _member_ids(t)
                         and (team_ids is None or t["id"] in team_ids)], project=[], internship=[])
    data = _intern()
    flow = _flow_public(data["choices"].get(sid))
    status = flow["status"]
    resume = data["resumes"].get(sid)
    from .placement import public
    workflow = public(data["choices"].get(sid) or {})
    result["internship"].extend([
        dict(workflow_stage=workflow["stage"], **timeline("學生實習志願序", status or "未送件", ["學生送出", "送達科助"],  # 12/29 不經過導師，時間軸拿掉導師那一格
                 {"導師退回": 1, "已送科助": 2}.get(status, 0),  # 舊資料的「導師退回」：第 2 格標退回 (沒送到科助)
                 flow["advisor_comment"], [flow["submitted_at"], flow["reviewed_at"]],
                 "rejected" if status == "導師退回" else "current")),
        timeline("學生實習履歷", "已上傳" if resume else "未上傳", ["上傳履歷", "完成"],
                 2 if resume else 0, times=[(resume or {}).get("at")])])
    forms = applications.load_applications([sid])
    for name, (mode, code) in IM_ONLINE.items():
        if mode != "form":
            continue
        cards = result["internship" if "實習" in name else "project"]
        matches = [a for a in forms if a["form_code"] == code and not applications.is_past_retention(a)]
        if not matches:
            cards.append(dict(title=name, status="無申請紀錄", steps=[]))
        for a in matches:
            info = applications.describe(a)
            cards.append(dict(title=f"{name} · #{a['id']}", status=a["status"], note=info["summary"],
                              steps=[{k: step.get(k) for k in ("name", "state", "at")} for step in info["steps"]]))
    return result
