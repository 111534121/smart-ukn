"""資管科「專題審查申請系統」(展示版) 與「實習志願序、履歷上傳」。

專題流程：學生送分組名單 → 指導老師確認 → 題目初審 (只要申請單) → 期中審查 (PPT＋Word) → 期末審查 (依規格上傳更多檔案)。
- 老師 (只有該組的指導老師) 線上看檔案、寫評語、通過或退回；退回走①互動服務的退件原因與留言串 (kind = "project")。
- 各階段完成率接到②校務管理「校務統計與決策建議」，也可以「公告結果」(通知全部組員)。
實習：學生填志願序 (最多 5 個) 與上傳履歷 (履歷有電話、地址、生日 → 走 secure_docs 自動遮蔽＋看原件要驗證碼＋浮水印)。

資料放在 campus_store.json：
- im_project_teams：組別 (成員、指導老師、三個階段的狀態／檔案／審查紀錄)
- im_project_announcements：公告過的階段結果
- im_internship：{"choices": {學號: {...}}, "resumes": {學號: {...}}}
展示資料 (CAMPUS_DEMO_DATA 不是 0 時) 第一次用到時建立，組員、題目全部虛構，標 demo: True。
"""
import io
import os
import random
import re
import uuid
from datetime import date, datetime, timedelta
from types import SimpleNamespace

from flask import Blueprint, jsonify, request, send_file, session

bp = Blueprint("im_projects", __name__)
deps = SimpleNamespace()
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

STAGES = [("proposal", "題目初審"), ("midterm", "期中審查"), ("final", "期末審查")]
STAGE_NAME = dict(STAGES)
STAGE_INSIGHT = {"proposal": "初審", "midterm": "期中", "final": "期末"}
STAGE_WEEK = {"proposal": 4, "midterm": 10, "final": 20}  # 開學後第幾週截止 (跟校務統計一致)
# 每個階段要交的檔案：(欄位, 名稱, 可接受的副檔名)
FILE_SPECS = {
    "proposal": [("form", "題目申請單", ("pdf", "docx", "doc"))],
    "midterm": [("ppt", "期中簡報 (PPT)", ("pptx", "ppt", "pdf")), ("report", "期中書面報告 (Word)", ("docx", "doc", "pdf"))],
    "final": [("report", "期末書面報告", ("docx", "doc", "pdf")), ("ppt", "期末簡報", ("pptx", "ppt", "pdf")),
              ("poster", "專題海報", ("pdf", "png", "jpg", "jpeg")), ("code", "程式原始碼 (ZIP)", ("zip",)),
              ("license", "專題製作授權書", ("pdf",))],
}
FILE_MAX_MB = 20
NAME_MIN, NAME_MAX = 2, 30
TOPIC_MIN, TOPIC_MAX = 4, 60
COMMENT_MAX = 500
MEMBERS_MIN, MEMBERS_MAX = 2, 5
STAFF_VIEW = ("行政人員", "教職員", "管理員", "系統管理員")  # 教職員是舊身分 (登入時已改成行政人員)
ANNOUNCE_ROLES = ("老師",) + STAFF_VIEW
DEPT_WORDS = ("資管", "資訊管理")

# 實習單位 (全部虛構，名稱後面都標「虛構」)
INTERNSHIP_SITES = [
    {"id": "S01", "name": "晨曦資訊股份有限公司（虛構）", "city": "臺北市內湖區", "role": "網站前端開發實習生", "slots": 2},
    {"id": "S02", "name": "藍海雲端科技（虛構）", "city": "臺北市南港區", "role": "雲端維運助理", "slots": 2},
    {"id": "S03", "name": "青松數位行銷（虛構）", "city": "新北市汐止區", "role": "社群數據分析助理", "slots": 3},
    {"id": "S04", "name": "橡果軟體工作室（虛構）", "city": "臺北市松山區", "role": "App 測試工程助理", "slots": 2},
    {"id": "S05", "name": "北辰醫療資訊（虛構）", "city": "臺北市北投區", "role": "醫療系統資料整理", "slots": 1},
    {"id": "S06", "name": "星河電商平台（虛構）", "city": "臺北市信義區", "role": "電商後台管理實習生", "slots": 3},
    {"id": "S07", "name": "康寧大學資訊暨圖書中心（校內）", "city": "臺北市內湖區", "role": "校園網路與電腦教室維護", "slots": 2},
    {"id": "S08", "name": "微光教育科技（虛構）", "city": "線上／臺北市大安區", "role": "教學平台內容維護", "slots": 2},
]
SITE_IDS = {s["id"] for s in INTERNSHIP_SITES}
CHOICES_MAX = 5

# 檔案內容檢查 (只改副檔名不算)
MAGIC = {
    "pdf": (b"%PDF",), "png": (b"\x89PNG",), "jpg": (b"\xff\xd8\xff",), "jpeg": (b"\xff\xd8\xff",),
    "docx": (b"PK\x03\x04",), "pptx": (b"PK\x03\x04",), "zip": (b"PK\x03\x04",),
    "doc": (b"\xd0\xcf\x11\xe0",), "ppt": (b"\xd0\xcf\x11\xe0",),
}
MIME = {"pdf": "application/pdf", "png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg", "zip": "application/zip",
        "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
        "doc": "application/msword", "ppt": "application/vnd.ms-powerpoint"}


def init_app(app, app_deps):
    deps.__dict__.update(app_deps.__dict__)
    if not getattr(deps, "upload_dir", None):
        deps.upload_dir = os.path.join(ROOT, "data", "project_uploads")
    app.register_blueprint(bp)
    import interaction
    import secure_docs
    interaction.register_thread("project", _thread_info, lambda team_id: _is_advisor(get_team(team_id)))
    secure_docs.register_context("internship", lambda sid: _can_view_internship(sid), lambda sid: _can_view_internship(sid))


# ---------- 共用 ----------

def _store():
    from campus.common import store
    return store


def _now():
    return datetime.now()


def _ts(dt=None):
    return (dt or _now()).strftime("%Y-%m-%d %H:%M")


def _error(message, code=400):
    return jsonify({"status": "error", "message": message}), code


def _ok(data=None, message="", code=200):
    body = {"status": "success", "data": data}
    if message:
        body["message"] = message
    return jsonify(body), code


def _demo_on():
    import interaction
    return interaction.demo_enabled()


def _role():
    return session.get("role")


def _me_name():
    """老師的名字 (帳號姓名「彭賓鈺 老師」→「彭賓鈺」)"""
    return re.sub(r"\s*老師\s*$", "", str(session.get("full_name") or "")).strip()


def _student():
    sid = session.get("student_id") if _role() == "學生" else None
    return deps.load_student(sid) if sid else None


def _is_im(student):
    return bool(student) and any(w in f"{student.get('class_name', '')}{student.get('dept_name', '')}" for w in DEPT_WORDS)


def advisors():
    """可以選的指導老師：資管科專任教師 (campus/facilities.py)"""
    from campus.facilities import TEACHER_OFFICES
    return [{"name": t["name"], "title": t.get("title", "")} for t in TEACHER_OFFICES if t.get("dept") == "資訊管理科"]


def _text(value, lo, hi, label):
    """去頭尾空白、連續空白變一個；長度不對回錯誤訊息"""
    if not isinstance(value, str):
        return None, f"請填{label}"
    v = re.sub(r"[ \t　]+", " ", value).strip()
    if len(v) < lo:
        return None, f"請填{label}" if not v else f"{label}至少 {lo} 個字"
    if len(v) > hi:
        return None, f"{label}最多 {hi} 個字"
    return v, None


def _semester_start(today):
    return date(today.year, 8, 1) if today.month >= 8 else (date(today.year, 2, 1) if today.month >= 2 else date(today.year - 1, 8, 1))


def stage_due(stage, today=None):
    return _semester_start(today or date.today()) + timedelta(weeks=STAGE_WEEK[stage])


# ---------- 組別資料 ----------

def _teams():
    return _store().section("im_project_teams", list)


def get_team(team_id):
    ensure_demo()
    try:
        team_id = int(team_id)
    except (TypeError, ValueError):
        return None
    return next((t for t in _teams() if t["id"] == team_id), None)


def _save():
    _store().save()


def _new_stages():
    return {k: {"status": "未開放", "files": [], "reviews": [], "topic": "", "submitted_at": "", "passed_at": ""} for k, _ in STAGES}


def _member_ids(team):
    return [m["student_id"] for m in team["members"]]


def _is_member(team):
    return bool(team) and _role() == "學生" and session.get("student_id") in _member_ids(team)


def _is_advisor(team):
    return bool(team) and _role() == "老師" and team.get("advisor") == _me_name()


def _can_view(team):
    return _is_member(team) or _is_advisor(team) or _role() in STAFF_VIEW


def team_for_student(student_id):
    ensure_demo()
    return next((t for t in _teams() if student_id in _member_ids(t)), None)


def _current_stage(team):
    for key, _ in STAGES:
        if team["stages"][key]["status"] != "已通過":
            return key
    return None


def _advisor_target(team):
    username = team.get("advisor_username") or (deps.teacher_username(team["advisor"]) if hasattr(deps, "teacher_username") else None)
    return {"user": f"user:{username}"} if username else None


def _push(targets, type_, title, body, team, actor=None):
    import interaction
    interaction.push(targets, type_, title, body, {"tab": "tab-projects"}, f"project:{team['id']}", actor=actor)


def _members_targets(team):
    import interaction
    return [interaction.student_target(s) for s in _member_ids(team)]


def _thread_info(team_id):
    team = get_team(team_id)
    if not team:
        return None
    stage = _current_stage(team)
    status = "已完成" if not stage else f"{STAGE_NAME[stage]}：{team['stages'][stage]['status']}"
    adv = _advisor_target(team)
    return {"student_id": team["leader"], "student_ids": _member_ids(team), "title": f"專題：{team['name']}",
            "status": status, "finished": stage is None, "reviewers": [adv] if adv else [],
            "link": {"tab": "tab-projects"}, "type": "資管科專題審查", "office": "資訊管理科", "class": team.get("class", "")}


def _file_public(f):
    return {"id": f["id"], "slot": f["slot"], "label": f["label"], "name": f["name"], "size": f["size"], "at": f["at"],
            "url": f"/api/projects/files/{f['id']}"}


def public_team(team, viewer=""):
    import interaction
    flags = interaction.thread_flags("project", team["id"])
    stages = []
    for key, name in STAGES:
        st = team["stages"][key]
        stages.append({"key": key, "name": name, "status": st["status"], "topic": st.get("topic", ""),
                       "submitted_at": st.get("submitted_at", ""), "passed_at": st.get("passed_at", ""),
                       "due": stage_due(key).isoformat(),
                       "files": [_file_public(f) for f in st["files"]], "reviews": st["reviews"][-10:],
                       "spec": [{"slot": s, "label": l, "ext": list(e)} for s, l, e in FILE_SPECS[key]]})
    return {"id": team["id"], "name": team["name"], "topic": team.get("topic", ""), "class": team.get("class", ""),
            "members": team["members"], "leader": team["leader"], "advisor": team["advisor"],
            "advisor_status": team["advisor_status"], "advisor_note": team.get("advisor_note", ""),
            "created_at": team["created_at"], "current_stage": _current_stage(team), "stages": stages,
            "thread": flags, "demo": bool(team.get("demo")), "viewer": viewer,
            "can_submit": viewer == "member" and team["advisor_status"] == "已確認",
            "can_review": viewer == "advisor"}


# ---------- 檔案 ----------

def _upload_dir():
    os.makedirs(deps.upload_dir, exist_ok=True)
    return deps.upload_dir


def check_file(name, data, allowed):
    """回傳 (副檔名, 錯誤訊息)"""
    name = str(name or "")
    ext = name.rsplit(".", 1)[-1].lower() if "." in name else ""
    if ext not in allowed:
        return None, f"「{name or '檔案'}」格式不對，只收 {'、'.join(e.upper() for e in allowed)}"
    if not data:
        return None, f"「{name}」是空的檔案"
    if len(data) > FILE_MAX_MB * 1024 * 1024:
        return None, f"「{name}」超過 {FILE_MAX_MB} MB"
    if not any(data.startswith(m) for m in MAGIC.get(ext, ())):
        return None, f"「{name}」內容不是真的 {ext.upper()} 檔 (只改副檔名不算)，請重新存檔後再上傳"
    return ext, None


def _save_file(team_id, slot, label, name, ext, data):
    fid = uuid.uuid4().hex[:16]
    stored = f"proj{int(team_id)}_{slot}_{fid}.{ext}"
    with open(os.path.join(_upload_dir(), stored), "wb") as fh:
        fh.write(data)
    safe_name = re.sub(r"[\\/:*?\"<>|\r\n]", "_", str(name))[-80:]
    return {"id": fid, "slot": slot, "label": label, "name": safe_name, "stored": stored, "ext": ext,
            "size": len(data), "at": _ts()}


def _find_file(file_id):
    for team in _teams():
        for key, _ in STAGES:
            for f in team["stages"][key]["files"]:
                if f["id"] == file_id:
                    return team, f
    return None, None


# ---------- 展示資料 ----------

DEMO_TOPICS = ["校園失物招領 LINE Bot", "社團活動報名與簽到系統", "圖書館座位預約 App", "二手教科書交換平台",
               "實習日誌線上填報系統", "宿舍報修進度追蹤", "課堂即時問答小工具", "校園餐廳點餐排隊系統",
               "電腦教室設備報修平台", "專題成果展線上投票", "學生證照進度儀表板", "社區長者用藥提醒 App",
               "寵物認養媒合網站", "校園二手腳踏車租借", "讀書會時間媒合工具", "志工時數登錄系統",
               "外語自學打卡 App", "校園停車位即時看板", "班級共同行事曆", "活動攝影照片分享平台", "午餐訂購統計工具",
               "校園導覽 AR 小程式"]
DEMO_SURNAMES = "陳林黃張李王吳劉蔡楊許鄭謝郭洪曾周廖賴徐"
DEMO_GIVEN = ["宥廷", "品妍", "冠霖", "子晴", "柏翰", "若彤", "承恩", "語涵", "睿哲", "芷瑜", "定謙", "詠晴", "昱辰", "沛恩"]


def _demo_pdf(text):
    """展示用 PDF (只有英文說明文字)"""
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (595, 842), "white")
    d = ImageDraw.Draw(img)
    for i, line in enumerate(text.split("\n")):
        d.text((48, 60 + i * 22), line, fill="black")
    buf = io.BytesIO()
    img.save(buf, format="PDF")
    return buf.getvalue()


def _demo_zip(text):
    import zipfile
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("README.txt", text)
    return buf.getvalue()


def _demo_files(team_id, stage):
    """展示組的檔案不寫進硬碟，下載時才產生 (英文說明的 PDF／ZIP)"""
    out = []
    for slot, label, exts in FILE_SPECS[stage]:
        ext = "pdf" if "pdf" in exts else "zip"
        out.append({"id": uuid.uuid4().hex[:16], "slot": slot, "label": label, "name": f"展示_第{team_id}組_{slot}.{ext}",
                    "stored": "", "ext": ext, "size": 0, "at": _ts(), "demo": True, "stage": stage})
    return out


def _demo_bytes(team, f):
    text = f"DEMO FILE (fictional data)\nTeam #{team['id']}\nStage: {f.get('stage', '')}\nItem: {f['slot']}"
    return _demo_pdf(text) if f["ext"] == "pdf" else _demo_zip(text)


def ensure_demo():
    """第一次用到時建立展示組別 (全部虛構)；關掉展示資料 (CAMPUS_DEMO_DATA=0) 就不建立"""
    s = _store()
    if not _demo_on() or s.data.get("im_project_demo_seeded"):
        return
    with s.lock:
        if s.data.get("im_project_demo_seeded"):
            return
        s.data["im_project_demo_seeded"] = True
        teams = s.section("im_project_teams", list)
        rng = random.Random("im-projects-demo")
        names = advisors()
        today = date.today()
        # 彭賓鈺老師 (teacher1) 的組別刻意放在各種狀態，展示審查流程；其他老師的組別湊統計
        plan = ["待確認", "proposal審查中", "midterm審查中", "final審查中", "proposal已退回", "全部通過", "midterm待送件"]
        for i, topic in enumerate(DEMO_TOPICS):
            tid = len(teams) + 1
            adv = "彭賓鈺" if i < len(plan) else names[(i % (len(names) - 1)) + 1]["name"]
            cls = "資管五忠" if i % 2 == 0 else "資管五孝"
            members = []
            for k in range(3 + i % 2):
                nm = DEMO_SURNAMES[(i * 3 + k) % len(DEMO_SURNAMES)] + DEMO_GIVEN[(i * 5 + k * 3) % len(DEMO_GIVEN)]
                members.append({"student_id": f"D11{2000 + i * 10 + k}", "name": f"{nm}（虛構）", "class": cls})
            team = {"id": tid, "name": f"第 {tid} 組", "topic": topic, "class": cls, "members": members,
                    "leader": members[0]["student_id"], "advisor": adv, "advisor_username": None,
                    "advisor_status": "已確認", "advisor_note": "", "created_at": _ts(datetime.now() - timedelta(days=90)),
                    "stages": _new_stages(), "demo": True}
            state = plan[i] if i < len(plan) else rng.choice(["midterm審查中", "全部通過", "final待送件", "final待送件", "midterm待送件", "final審查中"])
            if state == "待確認":
                team["advisor_status"] = "待確認"
                teams.append(team)
                continue
            order = [k for k, _ in STAGES]
            target, status = (None, "已通過") if state == "全部通過" else (state[:-3], state[-3:])
            for key in order:
                st = team["stages"][key]
                if target is None or order.index(key) < order.index(target):
                    st["files"] = _demo_files(tid, key)
                    st["status"], st["submitted_at"], st["passed_at"] = "已通過", _ts(datetime.now() - timedelta(days=60)), _ts(datetime.now() - timedelta(days=55))
                    st["reviews"].append({"at": st["passed_at"], "by": f"{adv} 老師", "action": "通過", "comment": "內容完整，通過。", "tag": ""})
                    if key == "proposal":
                        st["topic"] = topic
                elif key == target:
                    st["status"] = status
                    if status in ("審查中", "已退回"):
                        st["files"] = _demo_files(tid, key)
                        st["submitted_at"] = _ts(datetime.now() - timedelta(days=3))
                        if key == "proposal":
                            st["topic"] = topic
                    if status == "已退回":
                        st["reviews"].append({"at": _ts(datetime.now() - timedelta(days=1)), "by": f"{adv} 老師", "action": "退回",
                                              "comment": "題目範圍太大，請縮小到一個主要功能後重新送件。", "tag": "資料填寫錯誤"})
                else:
                    st["status"] = "未開放"
            teams.append(team)
        s.save()
    # 退件原因也寫進留言串 (跟真的退件一樣；要在請求裡才知道是誰)
    from flask import has_request_context
    if not has_request_context():
        return
    import interaction
    for t in list(_teams()):
        if t.get("demo") and t["stages"]["proposal"]["status"] == "已退回" and not interaction.thread_flags("project", t["id"])["comment_count"]:
            interaction.add_comment("project", t["id"], "退件原因（資料填寫錯誤）：題目範圍太大，請縮小到一個主要功能後重新送件。",
                                    "reviewer", _thread_info(t["id"]), system=True, tag="資料填寫錯誤")


# ---------- 給校務統計 ----------

def insight_teams(today=None):
    """校務統計「專題審查完成率」用：已確認指導老師的組別，各階段有沒有通過"""
    ensure_demo()
    today = today or date.today()
    out = []
    for t in _teams():
        if t["advisor_status"] != "已確認":
            continue
        out.append({"team": t["name"], "class": t.get("class", ""), "demo": bool(t.get("demo")),
                    "stages": {STAGE_INSIGHT[k]: {"due": stage_due(k, today), "done": t["stages"][k]["status"] == "已通過"}
                               for k, _ in STAGES}})
    return out


def results():
    teams = [t for t in _teams() if t["advisor_status"] == "已確認"]
    rows = []
    for key, name in STAGES:
        passed = [t for t in teams if t["stages"][key]["status"] == "已通過"]
        reviewing = sum(1 for t in teams if t["stages"][key]["status"] == "審查中")
        rows.append({"key": key, "stage": name, "total": len(teams), "passed": len(passed), "reviewing": reviewing,
                     "rate": round(len(passed) * 100 / len(teams)) if teams else 0, "due": stage_due(key).isoformat(),
                     "passed_teams": [{"name": t["name"], "topic": t["stages"]["proposal"].get("topic") or t.get("topic", ""),
                                       "class": t.get("class", "")} for t in passed]})
    return rows


# ---------- 專題 API ----------

@bp.route("/api/projects/mine", methods=["GET"])
def my_project():
    if "username" not in session:
        return _error("請先登入", 401)
    if _role() != "學生":
        return _error("只有學生可以看自己的專題", 403)
    stu = _student()
    team = team_for_student(session.get("student_id"))
    return _ok({"eligible": _is_im(stu), "team": public_team(team, "member") if team else None,
                "advisors": advisors(), "members_min": MEMBERS_MIN, "members_max": MEMBERS_MAX,
                "spec": {k: [{"slot": s, "label": l, "ext": list(e)} for s, l, e in FILE_SPECS[k]] for k, _ in STAGES}})


@bp.route("/api/projects/teams", methods=["POST"])
def create_team():
    if "username" not in session:
        return _error("請先登入", 401)
    if _role() != "學生":
        return _error("只有學生可以送分組名單", 403)
    me = _student()
    if not _is_im(me):
        return _error("這是資管科的專題系統，只有資管科學生可以送分組名單", 403)
    data = request.get_json(silent=True) or {}
    name, msg = _text(data.get("name"), NAME_MIN, NAME_MAX, "組名")
    if msg:
        return _error(msg)
    raw = data.get("members")
    if not isinstance(raw, list) or not all(isinstance(x, str) for x in raw):
        return _error("組員學號格式不對")
    ids = []
    for x in [me["student_id"]] + [str(x).strip().upper() for x in raw]:
        if x and x not in ids:
            ids.append(x)
    if not MEMBERS_MIN <= len(ids) <= MEMBERS_MAX:
        return _error(f"一組 {MEMBERS_MIN}～{MEMBERS_MAX} 人 (含自己)")
    if any(not re.fullmatch(r"[A-Z]\d{6,9}", x) for x in ids):
        return _error("學號格式不對，例如 S112002")
    advisor = str(data.get("advisor") or "").strip()
    if advisor not in {a["name"] for a in advisors()}:
        return _error("請從清單選指導老師")
    members = []
    for sid in ids:
        stu = deps.load_student(sid)
        if not stu:
            return _error(f"找不到學號 {sid}")
        if not _is_im(stu):
            return _error(f"{sid} 不是資管科學生，不能加入資管科專題")
        members.append({"student_id": sid, "name": stu.get("full_name", ""), "class": stu.get("class_name", "")})
    ensure_demo()
    s = _store()
    with s.lock:
        teams = s.section("im_project_teams", list)
        taken = [sid for sid in ids for t in teams if sid in _member_ids(t)]
        if taken:
            return _error(f"{'、'.join(dict.fromkeys(taken))} 已經在別的組了")
        if any(t["name"] == name for t in teams):
            return _error("這個組名已經有人用了")
        team = {"id": max((t["id"] for t in teams), default=0) + 1, "name": name, "topic": "", "class": me.get("class_name", ""),
                "members": members, "leader": me["student_id"], "advisor": advisor,
                "advisor_username": deps.teacher_username(advisor) if hasattr(deps, "teacher_username") else None,
                "advisor_status": "待確認", "advisor_note": "", "created_at": _ts(), "stages": _new_stages(), "demo": False}
        teams.append(team)
        s.save()
    _push([t for t in [_advisor_target(team)] if t], "application", f"專題指導邀請：{name}",
          f"{me.get('full_name', '')} 等 {len(members)} 人請你擔任指導老師", team)
    _push(_members_targets(team), "application", f"已送出分組名單：{name}", f"等待 {advisor} 老師確認", team, actor="system")
    return _ok(public_team(team, "member"), "已送出分組名單，等指導老師確認", 201)


@bp.route("/api/projects/teams/<int:team_id>/advisor", methods=["PUT"])
def change_advisor(team_id):
    """老師婉拒 (或還沒確認) 時，組員可以改選指導老師"""
    team = get_team(team_id)
    if "username" not in session:
        return _error("請先登入", 401)
    if not _is_member(team):
        return _error("找不到這個組別", 404)
    if team["advisor_status"] == "已確認":
        return _error("指導老師已經確認，不能再改；有問題請先和老師討論")
    advisor = str((request.get_json(silent=True) or {}).get("advisor") or "").strip()
    if advisor not in {a["name"] for a in advisors()}:
        return _error("請從清單選指導老師")
    with _store().lock:
        team.update(advisor=advisor, advisor_status="待確認", advisor_note="",
                    advisor_username=deps.teacher_username(advisor) if hasattr(deps, "teacher_username") else None)
        _save()
    _push([t for t in [_advisor_target(team)] if t], "application", f"專題指導邀請：{team['name']}", "組員改請你擔任指導老師", team)
    return _ok(public_team(team, "member"), f"已改請 {advisor} 老師指導")


@bp.route("/api/projects/teams/<int:team_id>/advisor-decision", methods=["POST"])
def advisor_decision(team_id):
    team = get_team(team_id)
    if "username" not in session:
        return _error("請先登入", 401)
    if not _is_advisor(team):
        return _error("找不到這個組別", 404)
    if team["advisor_status"] != "待確認":
        return _error(f"這組已經{team['advisor_status']}")
    data = request.get_json(silent=True) or {}
    action = data.get("action")
    if action not in ("accept", "decline"):
        return _error("請選擇同意或婉拒")
    note = data.get("note") or ""
    if not isinstance(note, str) or len(note.strip()) > COMMENT_MAX:
        return _error(f"說明最多 {COMMENT_MAX} 字")
    note = note.strip()
    if action == "decline" and not note:
        return _error("婉拒請寫原因，學生才知道怎麼改")
    with _store().lock:
        team["advisor_status"] = "已確認" if action == "accept" else "已婉拒"
        team["advisor_note"] = note
        team["advisor_username"] = session.get("username")
        if action == "accept":
            team["stages"]["proposal"]["status"] = "待送件"
        _save()
    if action == "accept":
        _push(_members_targets(team), "application", f"指導老師已確認：{team['name']}", "可以開始送「題目初審」申請單", team)
        return _ok(public_team(team, "advisor"), "已同意指導，學生可以送題目初審")
    _push(_members_targets(team), "application", f"指導老師婉拒：{team['name']}", f"原因：{note}；請改選其他老師", team)
    return _ok(public_team(team, "advisor"), "已婉拒，學生會收到通知")


@bp.route("/api/projects/teams/<int:team_id>/stages/<stage>/submit", methods=["POST"])
def submit_stage(team_id, stage):
    team = get_team(team_id)
    if "username" not in session:
        return _error("請先登入", 401)
    if not _is_member(team):
        return _error("找不到這個組別", 404)
    if stage not in FILE_SPECS:
        return _error("沒有這個審查階段", 404)
    if team["advisor_status"] != "已確認":
        return _error("指導老師確認後才能送審")
    st = team["stages"][stage]
    if st["status"] not in ("待送件", "已退回"):
        return _error(f"「{STAGE_NAME[stage]}」目前是「{st['status']}」，不能送件")
    topic = None
    if stage == "proposal":
        topic, msg = _text(request.form.get("topic"), TOPIC_MIN, TOPIC_MAX, "專題題目")
        if msg:
            return _error(msg)
    saved = []
    for slot, label, exts in FILE_SPECS[stage]:
        files = [f for f in request.files.getlist(slot) if f and f.filename]
        if not files:
            return _error(f"請上傳「{label}」")
        if len(files) > 1:
            return _error(f"「{label}」只能一個檔案")
        data = files[0].read(FILE_MAX_MB * 1024 * 1024 + 1)
        ext, msg = check_file(files[0].filename, data, exts)
        if msg:
            return _error(msg)
        saved.append((slot, label, files[0].filename, ext, data))
    with _store().lock:
        old = st["files"]
        st["files"] = [_save_file(team["id"], *x) for x in saved]
        st["status"], st["submitted_at"] = "審查中", _ts()
        if topic:
            st["topic"] = team["topic"] = topic
        _save()
    for f in old:  # 重新送件：舊檔刪掉
        if not f.get("stored"):
            continue
        try:
            os.remove(os.path.join(_upload_dir(), f["stored"]))
        except OSError:
            pass
    _push([t for t in [_advisor_target(team)] if t], "application", f"專題{STAGE_NAME[stage]}待審：{team['name']}",
          topic or "組員已上傳檔案", team)
    return _ok(public_team(team, "member"), f"已送出「{STAGE_NAME[stage]}」，等指導老師審查")


@bp.route("/api/projects/teams/<int:team_id>/stages/<stage>/review", methods=["POST"])
def review_stage(team_id, stage):
    team = get_team(team_id)
    if "username" not in session:
        return _error("請先登入", 401)
    if not _is_advisor(team):
        return _error("找不到這個組別", 404)
    if stage not in FILE_SPECS:
        return _error("沒有這個審查階段", 404)
    st = team["stages"][stage]
    if st["status"] != "審查中":
        return _error(f"「{STAGE_NAME[stage]}」目前是「{st['status']}」，沒有要審的檔案")
    data = request.get_json(silent=True) or {}
    action = data.get("action")
    if action not in ("approve", "reject"):
        return _error("請選擇通過或退回")
    comment = data.get("comment") or ""
    if not isinstance(comment, str):
        return _error("評語格式不對")
    comment = re.sub(r"[ \t　]+", " ", comment).strip()
    if len(comment) > COMMENT_MAX:
        return _error(f"評語最多 {COMMENT_MAX} 字")
    if action == "reject" and not comment:
        return _error("退回請寫原因，學生才知道要改什麼")
    import interaction
    tag = None
    with _store().lock:
        if action == "approve":
            st["status"], st["passed_at"] = "已通過", _ts()
            order = [k for k, _ in STAGES]
            nxt = order[order.index(stage) + 1] if order.index(stage) + 1 < len(order) else None
            if nxt and team["stages"][nxt]["status"] == "未開放":
                team["stages"][nxt]["status"] = "待送件"
        else:
            st["status"] = "已退回"
            tag = interaction.classify_reason(comment, data.get("tag"))
        st["reviews"].append({"at": _ts(), "by": session.get("full_name", ""), "action": "通過" if action == "approve" else "退回",
                              "comment": comment, "tag": tag or ""})
        _save()
    info = _thread_info(team["id"])
    if action == "reject":
        interaction.record_rejection("project", team["id"], info, comment, tag)
        _push(_members_targets(team), "application", f"專題{STAGE_NAME[stage]}被退回：{team['name']}", f"原因：{comment}", team)
        return _ok(public_team(team, "advisor"), "已退回，原因已寫進留言串並通知組員")
    if comment:
        interaction.add_comment("project", team["id"], f"{STAGE_NAME[stage]}評語：{comment}", "reviewer", info, system=True)
    _push(_members_targets(team), "application", f"專題{STAGE_NAME[stage]}已通過：{team['name']}", comment or "老師已通過", team)
    return _ok(public_team(team, "advisor"), f"「{STAGE_NAME[stage]}」已通過")


@bp.route("/api/projects/advising", methods=["GET"])
def advising():
    if "username" not in session:
        return _error("請先登入", 401)
    if _role() == "老師":
        me = _me_name()
        teams = [t for t in _all_teams() if t["advisor"] == me]
        return _ok({"scope": f"{me} 老師指導的組別", "teams": [public_team(t, "advisor") for t in teams]})
    if _role() in STAFF_VIEW:
        return _ok({"scope": "全部組別 (只能看，審查由指導老師處理)", "teams": [public_team(t, "staff") for t in _all_teams()]})
    return _error("只有老師和行政人員可以看", 403)


def _all_teams():
    ensure_demo()
    return list(_teams())


@bp.route("/api/projects/files/<file_id>", methods=["GET"])
def download_file(file_id):
    if "username" not in session:
        return _error("請先登入", 401)
    if not re.fullmatch(r"[0-9a-f]{16}", str(file_id)):
        return _error("找不到這個檔案", 404)
    ensure_demo()
    team, f = _find_file(file_id)
    if not team or not _can_view(team):
        return _error("找不到這個檔案", 404)
    if f.get("demo"):
        src = io.BytesIO(_demo_bytes(team, f))
    else:
        src = os.path.join(_upload_dir(), f["stored"])
        if not f["stored"] or not os.path.exists(src):
            return _error("檔案已經不在了，請組員重新上傳", 404)
    inline = f["ext"] in ("pdf", "png", "jpg", "jpeg")
    resp = send_file(src, mimetype=MIME.get(f["ext"], "application/octet-stream"), as_attachment=not inline,
                     download_name=f["name"])
    resp.headers["Cache-Control"] = "private, no-store"
    return resp


@bp.route("/api/projects/results", methods=["GET"])
def project_results():
    if "username" not in session:
        return _error("請先登入", 401)
    if _role() not in ("學生",) + ANNOUNCE_ROLES:
        return _error("只有學生、老師和行政人員可以看", 403)
    ensure_demo()
    anns = _store().section("im_project_announcements", list)
    return _ok({"stages": results(), "announcements": anns[-10:][::-1], "can_announce": _role() in ANNOUNCE_ROLES})


@bp.route("/api/projects/results/announce", methods=["POST"])
def announce_results():
    if "username" not in session:
        return _error("請先登入", 401)
    if _role() not in ANNOUNCE_ROLES:
        return _error("只有老師和行政人員可以公告", 403)
    stage = (request.get_json(silent=True) or {}).get("stage")
    if stage not in STAGE_NAME:
        return _error("請選擇要公告的階段")
    ensure_demo()
    row = next(r for r in results() if r["key"] == stage)
    text = f"專題{row['stage']}結果：{row['passed']}／{row['total']} 組通過 (完成率 {row['rate']}%)"
    s = _store()
    with s.lock:
        anns = s.section("im_project_announcements", list)
        anns.append({"stage": stage, "text": text, "by": session.get("full_name", ""), "at": _ts()})
        del anns[:-50]
        s.save()
    import interaction
    targets = [interaction.student_target(sid) for t in _teams() if t["advisor_status"] == "已確認" for sid in _member_ids(t)]
    interaction.push(targets, "announcement", text, "通過的組別名單在「專題審查與實習」頁", {"tab": "tab-projects"}, f"project-results:{stage}")
    return _ok(row, f"已公告：{text}")


# ---------- 實習志願序與履歷 ----------

def _intern():
    data = _store().section("im_internship", dict)
    data.setdefault("choices", {})
    data.setdefault("resumes", {})
    return data


def _can_view_internship(student_id):
    """履歷 (遮蔽版、申請看原件)：資管科老師、該生導師、行政人員；本人另外由 secure_docs 判斷"""
    if _role() in ("行政人員", "教職員"):
        return True
    if _role() == "老師":
        stu = deps.load_student(str(student_id)) or {}
        return any(w in str(session.get("dept_name") or "") for w in DEPT_WORDS) or \
            (session.get("advised_class") and session.get("advised_class") == stu.get("class_name"))
    return False


def _site_counts():
    counts = {s["id"]: 0 for s in INTERNSHIP_SITES}
    for c in _intern()["choices"].values():
        if c.get("choices"):
            counts[c["choices"][0]] = counts.get(c["choices"][0], 0) + 1
    return counts


@bp.route("/api/internship/mine", methods=["GET"])
def internship_mine():
    if "username" not in session:
        return _error("請先登入", 401)
    if _role() != "學生":
        return _error("只有學生可以填實習志願", 403)
    sid = session.get("student_id")
    data = _intern()
    import secure_docs
    resume = data["resumes"].get(sid)
    doc = secure_docs.get_doc(resume["doc"]) if resume else None
    counts = _site_counts()
    return _ok({"eligible": _is_im(_student()), "sites": [{**s, "first_choice_count": counts.get(s["id"], 0)} for s in INTERNSHIP_SITES],
                "choices": (data["choices"].get(sid) or {}).get("choices", []),
                "updated_at": (data["choices"].get(sid) or {}).get("updated_at", ""), "max": CHOICES_MAX,
                "resume": {**secure_docs.summary(doc), "name": doc["name"], "at": resume["at"]} if doc else None})


@bp.route("/api/internship/choices", methods=["PUT"])
def internship_choices():
    if "username" not in session:
        return _error("請先登入", 401)
    if _role() != "學生":
        return _error("只有學生可以填實習志願", 403)
    if not _is_im(_student()):
        return _error("這是資管科的實習志願，只有資管科學生可以填", 403)
    raw = (request.get_json(silent=True) or {}).get("choices")
    if not isinstance(raw, list) or not all(isinstance(x, str) for x in raw):
        return _error("志願格式不對")
    if not raw:
        return _error("至少選 1 個志願")
    if len(raw) > CHOICES_MAX:
        return _error(f"最多 {CHOICES_MAX} 個志願")
    if len(set(raw)) != len(raw):
        return _error("同一個單位不能重複填")
    if any(x not in SITE_IDS for x in raw):
        return _error("有不在清單裡的實習單位")
    s = _store()
    with s.lock:
        _intern()["choices"][session["student_id"]] = {"choices": raw, "updated_at": _ts()}
        s.save()
    return _ok({"choices": raw}, f"已儲存 {len(raw)} 個志願")


@bp.route("/api/internship/resume", methods=["POST", "DELETE"])
def internship_resume():
    if "username" not in session:
        return _error("請先登入", 401)
    if _role() != "學生":
        return _error("只有學生本人可以上傳履歷", 403)
    if not _is_im(_student()):
        return _error("這是資管科的實習履歷，只有資管科學生可以上傳", 403)
    import secure_docs
    sid, owner = session["student_id"], session["username"]
    data = _intern()
    old = data["resumes"].get(sid)
    if request.method == "DELETE":
        if not old:
            return _error("還沒有上傳履歷", 404)
        with _store().lock:
            data["resumes"].pop(sid, None)
            _save()
        secure_docs.delete_doc(old["doc"])
        return _ok(None, "已刪除履歷")
    # 履歷有電話、地址、生日：一律走證件遮蔽 (前端先預覽遮蔽範圍再送 doc_id；沒經過預覽的直接上傳也自動遮蔽)
    if request.files.get("file"):
        f = request.files["file"]
        try:
            doc = secure_docs.create_doc(owner, sid, f.filename, f.read(), "internship", confirm=True)
        except secure_docs.DocError as e:
            return _error(str(e))
    else:
        doc_id = str((request.get_json(silent=True) or {}).get("doc_id") or "")
        doc = secure_docs.usable_for(doc_id, owner) if doc_id else None
        if not doc:
            return _error("請先選履歷檔並確認遮蔽範圍")
    secure_docs.attach(doc["id"], owner, "internship", sid)
    with _store().lock:
        data["resumes"][sid] = {"doc": doc["id"], "at": _ts()}
        _save()
    if old and old["doc"] != doc["id"]:
        secure_docs.delete_doc(old["doc"])
    return _ok({**secure_docs.summary(doc), "name": doc["name"]}, "已上傳履歷 (個資已自動遮蔽)")


@bp.route("/api/internship/overview", methods=["GET"])
def internship_overview():
    if "username" not in session:
        return _error("請先登入", 401)
    if _role() not in ANNOUNCE_ROLES:
        return _error("只有老師和行政人員可以看", 403)
    import secure_docs
    data = _intern()
    sites = {s["id"]: s for s in INTERNSHIP_SITES}
    rows = []
    for sid in sorted(set(data["choices"]) | set(data["resumes"])):
        stu = deps.load_student(sid) or {}
        if _role() == "老師" and not _can_view_internship(sid):
            continue
        res = data["resumes"].get(sid)
        doc = secure_docs.get_doc(res["doc"]) if res else None
        rows.append({"student_id": sid, "name": stu.get("full_name", ""), "class": stu.get("class_name", ""),
                     "choices": [sites[c]["name"] for c in (data["choices"].get(sid) or {}).get("choices", []) if c in sites],
                     "resume": {**secure_docs.summary(doc), "name": doc["name"]} if doc else None})
    counts = _site_counts()
    return _ok({"students": rows, "sites": [{**s, "first_choice_count": counts.get(s["id"], 0)} for s in INTERNSHIP_SITES]})
