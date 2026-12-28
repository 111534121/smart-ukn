"""資管科「專題審查申請系統」(展示版) 與「實習志願序、履歷上傳」。

專題流程：學生送分組名單 → 指導老師確認 → 題目初審 (只要申請單) → [初審未通過才要：初審複評 (修正申請單＋審查意見回覆表)]
→ 期中審查 (PPT＋Word) → 期末審查 (依規格上傳更多檔案)。
- 老師 (只有該組的指導老師) 線上看檔案、寫評語、通過或退回；退回走①互動服務的退件原因與留言串 (kind = "project")。
- 各階段完成率接到②校務管理「校務統計與決策建議」，也可以「公告結果」(通知全部組員)。
實習：學生從資管科官網「實習合作單位一覽表」的 38 個單位填志願序 (最多 5 個) 與上傳履歷 (履歷有電話、地址、生日 → 走 secure_docs 自動遮蔽＋看原件要驗證碼＋浮水印)。

資料放在 campus_store.json：
- im_project_teams：組別 (成員、指導老師、三個階段的狀態／檔案／審查紀錄)
- im_project_announcements：公告過的階段結果
- im_internship：{"choices": {學號: {...}}, "resumes": {學號: {...}}}
展示資料 (CAMPUS_DEMO_DATA 不是 0 時) 第一次用到時建立，組員、題目全部虛構，標 demo: True。
"""
import io
import json
import os
import random
import re
import uuid
from datetime import date, datetime, timedelta
from types import SimpleNamespace

from flask import Blueprint, jsonify, request, send_file, session

bp = Blueprint("im_projects", __name__, template_folder="templates")
deps = SimpleNamespace()
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

STAGES = [("proposal", "題目初審"), ("recheck", "初審複評"), ("midterm", "期中審查"), ("final", "期末審查")]
STAGE_NAME = dict(STAGES)
STAGE_INSIGHT = {"proposal": "初審", "midterm": "期中", "final": "期末"}  # 校務統計只看這三個 (複評算在初審裡)
STAGE_WEEK = {"proposal": 4, "recheck": 6, "midterm": 10, "final": 20}  # 開學後第幾週截止 (跟校務統計一致)
# 初審複評：老師把初審判「未通過」的組才要送 (修正後的申請單＋審查意見回覆表)，複評通過才進期中；
# 初審直接通過的組，複評標「不需複評」跳過。初審「退回」= 修改後重送初審，不用走複評
NOT_NEEDED, FAILED = "不需複評", "未通過"
DONE_STATES = ("已通過", NOT_NEEDED, FAILED)  # 這一階段結束了 (未通過的初審由複評接手)
# 每個階段要交的檔案：(欄位, 名稱, 可接受的副檔名)
FILE_SPECS = {
    "proposal": [("form", "題目申請單", ("pdf", "docx", "doc"))],
    "recheck": [("form", "修正後題目申請單", ("pdf", "docx", "doc")), ("reply", "審查意見回覆表", ("pdf", "docx", "doc"))],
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
OFFICE_ROLES = ("行政人員", "教職員", "內容管理人員", "處室承辦", "科助")
STAFF_VIEW = OFFICE_ROLES + ("管理員", "系統管理員")  # 教職員是舊身分 (登入時已改成行政人員)
ANNOUNCE_ROLES = ("老師",) + STAFF_VIEW
DEPT_WORDS = ("資管", "資訊管理")

# 實習單位：資管科官網「校外實習」頁的「實習合作單位一覽表」(共 38 個，原文是「單位名稱-職務」，一字不改)。
# 官網沒寫名額、地區、期間、工作內容 → 這些欄位留空，畫面顯示「依科辦公告」，不要自己編。
# 12/27 以前的 8 個虛構單位與「資訊暨圖書中心（校內）」已拿掉 (舊 id S01–S08，見 _migrate_sites)。
SITES_SOURCE = {"name": "資管科官網 校外實習頁", "url": "https://im.ukn.edu.tw/p/405-1028-2654,c82.php?Lang=zh-tw"}
SITES_VERSION = "im-official-2654"
OFFICIAL_SITES = [
    ("台北市聯合院本部資訊室", "醫院軟體系統開發人員"),
    ("台北市聯合醫院各院區", "資訊系統維護人員"),
    ("穩懋半導體", "助理工程師"),
    ("緯穎科技服務股份有限公司", "產品測試技術人員"),
    ("威策電腦股份有限公司", "助理工程師"),
    ("中央研究院(數位文化中心)", "網頁設計人員"),
    ("日盛聯合會計師事務所", "會計助理"),
    ("正方聯合會計師事務所", "會計助理"),
    ("金灒記帳士事務所", "會計助理"),
    ("新光網股份有限公司", "ERP程式開發人員"),
    ("北祥科技服務股份有限公司", "金融科技軟體設計實習生"),
    ("台灣經濟新報文化事業股份有限公司", "資料庫編輯實習生"),
    ("(宏泰建設集團)富泰建設股份有限公司", "資訊部助理"),
    ("宇泰華科技股份有限公司", "軟體測試人員"),
    ("朔方科技股份有限公司", "資訊設備維護人員"),
    ("廣視電子科技股份有限公司", "資訊助理"),
    ("普格諾斯科技股份有限公司", "軟體程式開發實習生"),
    ("上網資通股份有限公司", "網站管理人員"),
    ("冠茂物流股份有限公司", "電子商務網站建置及維護人員"),
    ("黑快馬股份有限公司", "網頁程式設計人員"),
    ("信東流通事業股份有限公司", "大數據資料建置"),
    ("中華民國電腦教育發展協會", "行政資訊助理"),
    ("捷州資訊股份有限公司", "硬體測試人員、行政助理"),
    ("經緯智慧科技股份有限公司", "軟體測試助理人員"),
    ("鼎業科技有限公司", "軟體工程師或助理工程師協助人員"),
    ("百珈國際有限公司", "個人電腦安裝、維修及軟體程式修改、測試"),
    ("新北市立聯合醫院三重院區", "資訊人員"),
    ("展浪國際有限公司", "行政資訊助理"),
    ("阿默企業有限公司", "MIS人員"),
    ("燦坤實業股份有限公司", "門市工作人員"),
    ("香港商聯寶電腦有限公司台灣分公司", "電腦軟體系統開發測試人員"),
    ("會通資訊股份有限公司", "程式設計系統測試與修改人員"),
    ("惠眾系統有限公司", "電腦維護、網路管理"),
    ("會眾會計師事務所", "會計助理"),
    ("凱達通訊股份有限公司", "作業平台管理助理"),
    ("台北市榮民服務處", "硬體維修與設備更新人員"),
    ("賁華室內裝修有限公司", "資訊行政助理"),
    ("皮斯瑞科技股份有限公司", "程式功能測試人員"),
]
INTERNSHIP_SITES = [
    {"id": f"IM{i:02d}", "name": name, "role": role, "slots": None, "city": "", "address": "", "period": "", "hours": "",
     "requirements": "", "contact": "", "description": "", "source": "official"}
    for i, (name, role) in enumerate(OFFICIAL_SITES, 1)
]
# 舊的展示單位 (虛構＋校內)：有學生填過就留著標「已下架」，沒人填就拿掉
LEGACY_SITE_IDS = ("S01", "S02", "S03", "S04", "S05", "S06", "S07", "S08")
LEGACY_SITE_NAMES = ("（虛構）", "康寧大學資訊暨圖書中心（校內）")
# 依職務名稱的關鍵字分類 (方便找；一個職務可以同時在兩類)
SITE_CATEGORIES = [
    ("軟體開發", ("開發", "程式設計", "網頁設計", "軟體設計", "軟體工程師", "軟體程式", "網站建置")),
    ("測試", ("測試",)),
    ("網管維護", ("維護", "維修", "網路", "網站管理", "MIS", "資訊人員", "資訊設備", "作業平台", "安裝")),
    ("資料處理", ("資料庫", "資料建置")),
    ("行政／會計", ("會計", "行政")),
]
SITE_CATEGORY_OTHER = "其他"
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
    interaction.register_deadline_source(tracking.deadlines)
    interaction.register_thread("project", _thread_info, lambda team_id: _is_advisor(get_team(team_id)) or _office_team(get_team(team_id)))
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
    if stage in tracking.OTHER_DATES and tracking.settings()[stage]:
        return date.fromisoformat(tracking.settings()[stage])
    if stage == "midterm" and tracking.settings()["due"]:
        return date.fromisoformat(tracking.settings()["due"])
    return _semester_start(today or date.today()) + timedelta(weeks=STAGE_WEEK[stage])


# ---------- 組別資料 ----------

def _teams():
    teams = _store().section("im_project_teams", list)
    for t in teams:  # 加複評之前建立的組別補上 recheck (初審已過 → 不需複評)
        if "recheck" not in t["stages"]:
            t["stages"]["recheck"] = {"status": NOT_NEEDED if t["stages"]["proposal"]["status"] == "已通過" else "未開放",
                                      "files": [], "reviews": [], "topic": "", "submitted_at": "", "passed_at": ""}
    return teams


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
    return bool(team) and _role() == "老師" and (team["advisor_username"] == session.get("username") if team.get("advisor_username") else team.get("advisor") == _me_name())


def _office_team(team):
    if not team or team.get("demo"):
        return False
    stage = team["stages"]["midterm"]
    return bool(stage.get("submitted_at") and
                (midterm.office() or (midterm.director() and stage.get("staff_signature"))))


def _can_view(team):
    return _is_member(team) or _is_advisor(team) or _role() in STAFF_VIEW


def team_for_student(student_id):
    ensure_demo()
    return next((t for t in _teams() if student_id in _member_ids(t)), None)


def _current_stage(team):
    for key, _ in STAGES:
        if team["stages"][key]["status"] not in DONE_STATES:
            return key
    return None


def _proposal_passed(team):
    """題目確定了：初審直接通過，或初審未通過但複評通過"""
    return team["stages"]["proposal"]["status"] == "已通過" or team["stages"]["recheck"]["status"] == "已通過"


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
            "status": status, "finished": stage is None, "reviewers": ([adv] if adv else []) + ([{"user": "user:cs"}] if team["stages"]["midterm"]["submitted_at"] else []),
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
                       "due": tracking.window(st)["due"] if key == "midterm" else stage_due(key).isoformat(),
                       "window": tracking.window(st) if key == "midterm" else None,
                       "files": [_file_public(f) for f in st["files"]], "reviews": st["reviews"] if key == "midterm" else st["reviews"][-10:],
                       "form": st.get("form"), "committee": st.get("committee"),
                       "signoffs": midterm.progress(st) if key=="midterm" else [], "signed": bool(st.get("signature")), "score": (st.get("signature") or {}).get("score"),
                       "paper": st.get("paper"), "office_approved": st.get("office_approved", False),
                       "versions": [{"at": v["at"], "has_form": bool(v.get("form")), "files": [_file_public(f) for f in v["files"]]}
                                    for v in st.get("versions", [])],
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
            stage = team["stages"][key]
            for f in stage["files"] + [f for v in stage.get("versions", []) for f in v["files"]]:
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


RECHECK_DEMO_TOPIC = "校園停車位即時查詢系統"


def _ensure_recheck_demo():
    """展示「初審未通過 → 送複評」：彭賓鈺老師 (teacher1) 名下一組停在「初審複評：審查中」。
    已經建過展示資料的電腦也補得上 (另一個旗標)；組員、題目全部虛構"""
    s = _store()
    if not _demo_on() or s.data.get("im_project_recheck_demo_seeded"):
        return
    with s.lock:
        if s.data.get("im_project_recheck_demo_seeded"):
            return
        s.data["im_project_recheck_demo_seeded"] = True
        teams = _teams()
        tid = max((t["id"] for t in teams), default=0) + 1
        members = [{"student_id": f"D11{9000 + tid * 10 + k}", "name": f"{nm}（虛構）", "class": "資管五忠"}
                   for k, nm in enumerate(("周以晴", "蔡宇翔", "鄭可欣"))]
        team = {"id": tid, "name": f"第 {tid} 組", "topic": RECHECK_DEMO_TOPIC, "class": "資管五忠", "members": members,
                "leader": members[0]["student_id"], "advisor": "彭賓鈺", "advisor_username": None,
                "advisor_status": "已確認", "advisor_note": "", "created_at": _ts(datetime.now() - timedelta(days=60)),
                "stages": _new_stages(), "demo": True}
        p, r = team["stages"]["proposal"], team["stages"]["recheck"]
        p.update(status=FAILED, files=_demo_files(tid, "proposal"), topic="校園停車與交通整合平台",
                 submitted_at=_ts(datetime.now() - timedelta(days=20)))
        p["reviews"].append({"at": _ts(datetime.now() - timedelta(days=15)), "by": "彭賓鈺 老師", "action": "未通過",
                             "comment": "題目涵蓋停車、公車、共享機車，範圍太大且資料來源不明，請聚焦一項並附資料來源後送複評。", "tag": ""})
        r.update(status="審查中", files=_demo_files(tid, "recheck"), topic=RECHECK_DEMO_TOPIC,
                 submitted_at=_ts(datetime.now() - timedelta(days=2)))
        teams.append(team)
        s.save()


def ensure_demo():
    """第一次用到時建立展示組別 (全部虛構)；關掉展示資料 (CAMPUS_DEMO_DATA=0) 就不建立"""
    s = _store()
    if not _demo_on():
        return
    if s.data.get("im_project_demo_seeded"):
        _ensure_recheck_demo()  # 舊的展示資料沒有複評組，補一組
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
                if key == "recheck":  # 一般展示組沒走複評：初審過了就「不需複評」(複評的展示組另外建)
                    st["status"] = NOT_NEEDED if target != "proposal" else "未開放"
                    continue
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
    _ensure_recheck_demo()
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
                    "stages": {name: {"due": stage_due(k, today),
                                      "done": _proposal_passed(t) if k == "proposal" else t["stages"][k]["status"] == "已通過"}
                               for k, name in STAGE_INSIGHT.items()}})
    return out


def results():
    teams = [t for t in _teams() if t["advisor_status"] == "已確認"]
    rows = []
    for key, name in STAGES:
        # 複評只算要送複評的組 (初審未通過的)；初審也列出「未通過、要送複評」的組
        group = [t for t in teams if t["stages"]["recheck"]["status"] not in ("未開放", NOT_NEEDED)] if key == "recheck" else teams
        passed = [t for t in group if t["stages"][key]["status"] == "已通過"]
        failed = [t for t in group if t["stages"][key]["status"] == FAILED]
        reviewing = sum(1 for t in group if t["stages"][key]["status"] in ("審查中","待科助審查","待科主任複審"))
        rows.append({"key": key, "stage": name, "total": len(group), "passed": len(passed), "reviewing": reviewing,
                     "failed": len(failed), "rate": round(len(passed) * 100 / len(group)) if group else 0,
                     "due": stage_due(key).isoformat(),
                     "passed_teams": [{"name": t["name"], "topic": t.get("topic") or t["stages"]["proposal"].get("topic", ""),
                                       "class": t.get("class", "")} for t in passed],
                     "failed_teams": [{"name": t["name"], "topic": t.get("topic") or t["stages"]["proposal"].get("topic", ""),
                                       "class": t.get("class", "")} for t in failed]})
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
    samples = []
    if team and team.get("fixture") == "midterm-signoff-v1":
        for case in _teams():
            if case.get("fixture") != team["fixture"] or not _is_member(case):
                continue
            stage = case["stages"]["midterm"]
            status = "紙本已收件" if stage.get("paper") else "待收紙本" if stage.get("office_approved") else stage["status"]
            samples.append(dict(id=case["id"], name=case["name"], status=status))
            if case["id"] == request.args.get("sample",type=int):
                team = case
    active = deps.project_teacher_names()
    return _ok({"eligible": _is_im(stu), "samples": samples, "team": public_team(team, "member") if team else None,
                "advisors": [{**a, "active": a["name"] in active} for a in advisors()], "members_min": MEMBERS_MIN, "members_max": MEMBERS_MAX,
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
    if any(not re.fullmatch(r"(?:[A-Z]\d{6,9}|[0-9]{9})", x) for x in ids):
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
    if stage in ("proposal", "recheck"):  # 複評送修正後的題目
        topic, msg = _text(request.form.get("topic"), TOPIC_MIN, TOPIC_MAX, "專題題目")
        if msg:
            return _error(msg)
    if stage == "midterm":
        try:
            submitted_form = midterm.parse_form(team, request.form)
        except ValueError as e:
            return _error(str(e))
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
        if st["status"] not in ("待送件", "已退回"):
            return _error("案件狀態已變更，請重新整理", 409)
        if stage == "midterm":
            reason = tracking.window(st)["reason"]
            if reason:
                return _error(reason, 409)
        old = st["files"]
        st["files"] = [_save_file(team["id"], *x) for x in saved]
        if stage == "midterm":
            if old:
                st.setdefault("versions", []).append({"at": st["submitted_at"], "files": old, "form": st.get("form"), **{k:st.get(k) for k in midterm.KEYS.values()}})
                old = []
            for field in (*midterm.KEYS.values(), "pending_stage", "pending_hash", "pending_image", "pending_score"):
                st.pop(field, None)
            st["form"] = submitted_form
            st["reviews"].append({"at": _ts(), "by": session.get("full_name", ""),
                                  "action": "補件重送" if st["submitted_at"] else "學生送件",
                                  "comment": "待指導老師審查"})
        st["status"], st["submitted_at"] = "審查中", _ts()
        if topic:
            st["topic"] = team["topic"] = topic
        _save()
    if stage == "midterm":
        import interaction
        interaction._update_thread("project", team_id, lambda t: t.update(need_more=False))
    for f in old:  # 重新送件：舊檔刪掉
        if not f.get("stored"):
            continue
        try:
            os.remove(os.path.join(_upload_dir(), f["stored"]))
        except OSError:
            pass
    _push([t for t in [_advisor_target(team)] if t], "application", f"專題{STAGE_NAME[stage]}待審：{team['name']}",
          topic or "組員已上傳檔案", team)
    # 12/28：送件的組員 (含自己) 也收到「已送出」，跟線上申辦一樣有紀錄可查
    _push(_members_targets(team), "application", f"已送出專題{STAGE_NAME[stage]}：{team['name']}",
          f"等 {team.get('advisor') or '指導'} 老師審查", team, actor="system")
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
    # fail：初審未通過、要送複評 (只有初審有)；reject：退回修改後重送同一階段
    if action not in ("approve", "reject", "fail") or (action == "fail" and stage != "proposal"):
        return _error("請選擇通過、退回" + ("或未通過 (送複評)" if stage == "proposal" else ""))
    comment = data.get("comment") or ""
    if not isinstance(comment, str):
        return _error("評語格式不對")
    comment = re.sub(r"[ \t　]+", " ", comment).strip()
    if len(comment) > COMMENT_MAX:
        return _error(f"評語最多 {COMMENT_MAX} 字")
    if action == "reject" and not comment:
        return _error("退回請寫原因，學生才知道要改什麼")
    if action == "fail" and not comment:
        return _error("未通過請寫審查意見，學生要照著寫「審查意見回覆表」送複評")
    import interaction
    tag = None
    with _store().lock:
        if st["status"] != "審查中" or (data.get("version") is not None and data["version"] != len(st.get("versions", []))+1):
            return _error("送審版本已變更，請重新整理", 409)
        if stage == "midterm" and not team.get("demo") and action == "approve":
            try:
                midterm.confirm_signature(st, data)
            except ValueError as e:
                return _error(str(e))
            st["status"] = "待科助審查"
        elif action == "approve":
            st["status"], st["passed_at"] = "已通過", _ts()
            if stage == "proposal" and team["stages"]["recheck"]["status"] == "未開放":
                team["stages"]["recheck"]["status"] = NOT_NEEDED  # 初審直接通過，不用複評
            order = [k for k, _ in STAGES]
            nxt = next((k for k in order[order.index(stage) + 1:] if team["stages"][k]["status"] != NOT_NEEDED), None)
            if nxt and team["stages"][nxt]["status"] == "未開放":
                team["stages"][nxt]["status"] = "待送件"
        elif action == "fail":
            st["status"] = FAILED
            team["stages"]["recheck"]["status"] = "待送件"
        else:
            st["status"] = "已退回"
            tag = interaction.classify_reason(comment, data.get("tag"))
        st["reviews"].append({"at": _ts(), "by": session.get("full_name", ""),
                              "action": {"approve": "指導老師通過" if stage=="midterm" else "通過", "reject": "退回", "fail": FAILED}[action],
                              "comment": comment, "tag": tag or ""})
        _save()
    info = _thread_info(team["id"])
    if action == "fail":
        interaction.add_comment("project", team["id"], f"題目初審未通過，請送「初審複評」。審查意見：{comment}", "reviewer", info, system=True)
        _push(_members_targets(team), "application", f"專題題目初審未通過：{team['name']}",
              "請依審查意見修正題目申請單、填「審查意見回覆表」，送初審複評", team)
        return _ok(public_team(team, "advisor"), "已判定初審未通過，組員會收到通知送複評")
    if action == "reject":
        interaction.record_rejection("project", team["id"], info, comment, tag)
        _push(_members_targets(team), "application", f"專題{STAGE_NAME[stage]}被退回：{team['name']}", f"原因：{comment}", team)
        return _ok(public_team(team, "advisor"), "已退回，原因已寫進留言串並通知組員")
    if comment:
        interaction.add_comment("project", team["id"], f"{STAGE_NAME[stage]}評語：{comment}", "reviewer", info, system=True)
    if stage == "midterm" and not team.get("demo"):
        _push(_members_targets(team) + [{"user": "user:cs"}], "application",
              f"期中審查待科助確認：{team['name']}", comment or "指導老師已通過", team)
        return _ok(public_team(team, "advisor"), "已送交科助審查")
    _push(_members_targets(team), "application", f"專題{STAGE_NAME[stage]}已通過：{team['name']}", comment or "老師已通過", team)
    return _ok(public_team(team, "advisor"), f"「{STAGE_NAME[stage]}」已通過")


@bp.get("/api/projects/midterms")
def office_midterms():
    if not (midterm.office() or midterm.director()):
        return _error("限資管科助與主任查詢", 403)
    with _store().lock:
        items, examples = [], []
        for team in _teams():
            if team.get("demo"):
                if _demo_on() and midterm.office():
                    examples.append(dict(id=team["id"], name=team["name"], topic=team["topic"],
                        advisor=team["advisor"], members=team["members"], demo=True,
                        submissions={k:dict(status=st["status"], submitted_at=st.get("submitted_at"),
                            files=[_file_public(f) for f in st["files"] if f.get("demo")],
                            **{**tracking.submission_info(team,k), "can_notify":False})
                            for k,st in team["stages"].items()}))
                continue
            if midterm.director() and not team["stages"]["midterm"].get("staff_signature"):
                continue
            public = public_team(team, "office")
            stage = next(x for x in public["stages"] if x["key"] == "midterm")
            items.append({**{k: public[k] for k in ("id", "name", "topic", "members", "advisor", "thread")},
                          "submissions": {x["key"]: dict(status=x["status"], files=x["files"],
                              submitted_at=x["submitted_at"], topic=x["topic"],
                              last=team.get("last_"+x["key"]+"_notice", {}),
                              **tracking.submission_info(team, x["key"])) for x in public["stages"]}
                              if midterm.office() else {},
                          "stage": stage, **tracking.summary(team), "submitted": bool(stage["submitted_at"])})
    response, status = jsonify(status="success",data=items,examples=examples,director=midterm.director(),proxy=midterm.proxy_chair(),
                               settings=tracking.settings(), stage_dates={k: stage_due(k).isoformat()
                               for k in tracking.OTHER_DATES}), 200
    response.headers["Cache-Control"] = "private, no-store"
    return response, status


@bp.post("/api/projects/teams/<int:team_id>/midterm/office")
def office_decision(team_id):
    import interaction
    team = get_team(team_id)
    if not _office_team(team):
        return _error("沒有此案件權限", 403)
    data = request.get_json(silent=True) or {}
    action = data.get("action")
    note = data.get("comment", "")
    if action not in ("approve", "reject", "receive", "committee") or not isinstance(note, str):
        return _error("請選擇審查動作並檢查備註")
    note = note.strip()
    if len(note) > COMMENT_MAX or (action == "reject" and not note):
        return _error("退回必須填寫原因，備註最多 500 字")
    with _store().lock:
        st = team["stages"]["midterm"]
        if data.get("version") != len(st.get("versions", [])) + 1:
            return _error("附件版本已變更，請重新整理", 409)
        at, by = _ts(), session.get("full_name") or session["username"]
        if action in ("committee","receive") and (not midterm.office() or midterm.director()):
            return _error("限科助登記",403)
        if action == "committee":
            if not st.get("office_approved") or st.get("committee"):
                return _error("尚未核准或已登錄評分", 409)
            try:
                points = midterm.score(data.get("score"))
            except ValueError as e:
                return _error(str(e))
            st["committee"] = dict(score=points, by=by, at=at)
            label = "審查小組評分已登錄"
        elif action == "receive":
            if st["status"] != "已通過" or not st.get("office_approved") or st.get("paper"):
                return _error("尚未核准或已登記收件", 409)
            if data.get("slides") != 3 or data.get("reports") != 1:
                return _error("請確認簡報紙本 3 份及書面報告 1 份")
            st["paper"] = {"at": at, "by": by, "note": note, "slides": 3, "reports": 1}
            label = "紙本已收件"
        elif st["status"] not in ("待科助審查","待科主任複審") or not midterm.allowed(team):
            return _error("目前非您的審查關卡", 409)
        elif action == "reject":
            proxy = st["status"] == "待科主任複審" and not midterm.director()
            label = midterm.ROLES[st["status"]] + ("（科辦代簽）" if proxy else "") + "退回補件"
            st["status"] = "已退回"
        else:
            chair_stage = st["status"] == "待科主任複審"
            proxy = chair_stage and not midterm.director()
            if not st.get("signature") or (chair_stage and not st.get("staff_signature")):
                return _error("缺少前一關簽名")
            try:
                midterm.confirm_signature(st, data)
            except ValueError as e:
                return _error(str(e))
            if chair_stage:
                st.update(status="已通過", passed_at=at, office_approved=True)
                if team["stages"]["final"]["status"] == "未開放":
                    team["stages"]["final"]["status"] = "待送件"
                label = "科主任核准（科辦代簽），待繳紙本" if proxy else "科主任核准，待繳紙本"
            else:
                st["status"] = "待科主任複審"
                label = ("科助初審通過，待科主任複審（主任沒有帳號，由科辦代簽）" if midterm.director_unavailable()
                         else "科助初審通過，待科主任複審")
        st["reviews"].append(dict(at=at, by=by, action=label, comment=note))
        _save()
    info = _thread_info(team_id)
    if action == "reject":
        interaction.record_rejection("project", team_id, info, note)
    else:
        interaction.add_comment("project", team_id, "期中審查 · " + label + " " + note, "reviewer", info, system=True)
    _push(_members_targets(team) + [t for t in [_advisor_target(team)] if t], "application",
          f"期中審查 · {label}：{team['name']}", note or label, team)
    if action == "approve":
        if label.startswith("科助初審"):  # 下一關是科主任；主任沒有帳號就提醒科辦自己代簽
            targets = {session["username"]} if midterm.director_unavailable() else midterm.directors()
        else:
            targets = {"cs"} if midterm.director() else set()  # 科辦代簽完成的不用再通知自己
        _push([{"user":"user:"+u} for u in targets], "application", label, team["name"], team)
    return _ok(message=label)


@bp.route("/api/projects/advising", methods=["GET"])
def advising():
    if "username" not in session:
        return _error("請先登入", 401)
    if _role() == "老師":
        me = _me_name()
        teams = [t for t in _all_teams() if _is_advisor(t)]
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
    office_submission = (team and (not team.get("demo") or (_demo_on() and f.get("demo"))) and midterm.office() and any(
        st.get("submitted_at") and f in st.get("files", []) for st in team["stages"].values()))
    if not team or not (_can_view(team) or office_submission or (_office_team(team) and
            (f in team["stages"]["midterm"]["files"] or any(f in v["files"] for v in team["stages"]["midterm"].get("versions", []))))):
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


REVIEW_RESULTS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "review_results.json")


@bp.route("/api/projects/official-reviews", methods=["GET"])
def official_reviews():
    """資管科網站公告的專題「初審」「複評」結果 (tools/import_project_reviews.py 從公告 PDF 整理；組員只有遮蔽後姓名)"""
    if "username" not in session:
        return _error("請先登入", 401)
    try:
        with open(REVIEW_RESULTS_FILE, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError):
        data = {}
    return _ok({k: data.get(k, []) for k in ("初審", "複評")})


@bp.route("/api/projects/results/announce", methods=["POST"])
def announce_results():
    if "username" not in session:
        return _error("請先登入", 401)
    if _role() not in ANNOUNCE_ROLES:
        return _error("只有老師和行政人員可以公告", 403)
    body = request.get_json(silent=True)
    stage = body.get("stage") if isinstance(body, dict) else None
    if not isinstance(stage, str) or stage not in STAGE_NAME:  # 送來 list/dict 不能拿去查表，直接回 400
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
    interaction.push(targets, "announcement", text, "通過的組別名單在「專題審查」頁", {"tab": "tab-projects"}, f"project-results:{stage}")
    return _ok(row, f"已公告：{text}")


# ---------- 實習志願序與履歷 ----------

def _intern():
    data = _store().section("im_internship", dict)
    data.setdefault("choices", {})
    data.setdefault("resumes", {})
    if not data.get("no_advisor_1228"):
        # 12/28：簽核不經過導師 → 之前送出、還停在「待導師審核」的一次轉成「已送科助」(只做一次)
        for rec in data["choices"].values():
            if isinstance(rec, dict) and rec.get("status") == "待導師審核":
                rec.update(status="已送科助", forwarded_at=rec.get("submitted_at") or _ts())
                rec.setdefault("history", []).append({"at": _ts(), "action": "簽核不經過導師，直接傳給科助", "comment": ""})
        data["no_advisor_1228"] = True
        _store().save()
    return data


def _can_view_internship(student_id):
    """履歷 (遮蔽版、申請看原件)：資管科老師、該生導師、行政人員；本人另外由 secure_docs 判斷"""
    if _role() in OFFICE_ROLES:
        return True
    if _role() == "老師":
        stu = deps.load_student(str(student_id)) or {}
        return any(w in str(session.get("dept_name") or "") for w in DEPT_WORDS) or \
            (session.get("advised_class") and session.get("advised_class") == stu.get("class_name"))
    return False


def _site_counts():
    counts = {s["id"]: 0 for s in _sites()}  # _sites() 先跑，舊資料會先換成官網清單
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
    mine = (data["choices"].get(sid) or {}).get("choices", [])
    return _ok({"eligible": _is_im(_student()), "sites": [_site_public(s, counts) for s in _sites()],
                "source": SITES_SOURCE, "categories": [n for n, _ in SITE_CATEGORIES] + [SITE_CATEGORY_OTHER],
                "choices": mine, "duplicate": _duplicate_message(mine),
                "updated_at": (data["choices"].get(sid) or {}).get("updated_at", ""), "max": CHOICES_MAX,
                "id": sid, "forwarded": bool((data["choices"].get(sid) or {}).get("forwarded_at")),
                "resume_locked": placement.frozen(data, sid),
                "workflow": placement.public(data["choices"].get(sid)),
                **_flow_public(data["choices"].get(sid)),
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
    if len(raw) > CHOICES_MAX:
        return _error(f"最多 {CHOICES_MAX} 個志願")
    raw = [x.strip() for x in raw]
    dup = _duplicate_message(raw)  # 空白 = 這個志願不選；重複的位置照畫面上的第幾志願
    if dup:
        return _error(f"{dup}，同一個單位只能填一次")
    raw = [x for x in raw if x]
    if not raw:
        return _error("至少選 1 個志願")
    active = _active_site_ids()
    if any(x not in {y["id"] for y in _sites()} for x in raw):
        return _error("有不在清單裡的實習單位")
    if any(x not in active for x in raw):
        return _error("有志願的實習單位已經下架，請改選其他單位")
    s = _store()
    with s.lock:
        rec = _intern()["choices"].get(session["student_id"]) or {}
        if _flow_status(rec) in LOCKED_STATUS:
            return _error(f"志願已經{_flow_status(rec)}，不能再改" + ("；要改請先「撤回」" if _flow_status(rec) == "待導師審核" else ""), 409)
        rec.update({"choices": raw, "updated_at": _ts()})
        rec.setdefault("status", "草稿")
        _intern()["choices"][session["student_id"]] = rec
        s.save()
    return _ok({"choices": raw}, f"已儲存 {len(raw)} 個志願 (還沒送出，按「送出給導師」導師才看得到)")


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
    if placement.frozen(data, sid):
        return _error("履歷已進入簽核，請先聯絡科助退回", 409)
    old = data["resumes"].get(sid)
    if request.method == "DELETE":
        if not old:
            return _error("還沒有上傳履歷", 404)
        with _store().lock:
            if placement.frozen(data, sid) or data["resumes"].get(sid) != old:
                return _error("資料已更新，請重新整理", 409)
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
    with _store().lock:
        if placement.frozen(data, sid) or data["resumes"].get(sid) != old:
            return _error("資料已更新，請重新整理", 409)
        secure_docs.attach(doc["id"], owner, "internship", sid)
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
    sites = {s["id"]: s for s in _sites()}
    rows = []
    for sid in sorted(set(data["choices"]) | set(data["resumes"])):
        stu = deps.load_student(sid) or {}
        if _role() == "老師" and not _can_view_internship(sid):
            continue
        rec = data["choices"].get(sid)
        res = data["resumes"].get(sid)
        doc = secure_docs.get_doc(res["doc"]) if res else None
        rows.append({"student_id": sid, "name": stu.get("full_name", ""), "class": stu.get("class_name", ""),
                     **_flow_public(rec),
                     "choices": [sites[c]["name"] for c in (rec or {}).get("choices", []) if c in sites],
                     "resume": {**secure_docs.summary(doc), "name": doc["name"]} if doc else None})
    counts = _site_counts()
    return _ok({"students": rows, "sites": [_site_public(s, counts) for s in _sites()], "source": SITES_SOURCE})


# =====================================================================
# 12/17 老師意見：實習流程做完整
#   實習單位基本資料 (科助維護) → 學生填志願「送出」→ 直接傳給科助彙整 (彙整表、下載 CSV)。實習媒合這次不做。
#   12/28：簽核不經過導師；導師收到「已繳交」提醒，可在導師班清單看內容。
#   舊資料還停在「待導師審核」的，導師仍可同意／退回 (review 端點保留給這些舊案件)。
# =====================================================================

FLOW_STATUSES = ("草稿", "待導師審核", "導師退回", "已送科助")
LOCKED_STATUS = ("待導師審核", "已送科助")
SITE_FIELDS = {  # 欄位: (最短, 最長, 名稱)；slots 另外檢查
    "name": (2, 60, "單位名稱"), "city": (0, 40, "地區"), "address": (0, 80, "地址"), "role": (2, 40, "實習職缺"),
    "period": (0, 40, "實習期間"), "hours": (0, 40, "上班時間"), "requirements": (0, 200, "條件"),
    "contact": (0, 60, "聯絡窗口"), "description": (0, 300, "工作內容"),
}
COMMENT_LIMIT = 500


def _sites():
    """實習單位 (科助可以新增、修改、刪除)；第一次用時從官網清單複製一份到 campus_store"""
    data = _intern()
    if "sites" not in data:
        data["sites"] = [dict(x) for x in INTERNSHIP_SITES]
        data["sites_version"] = SITES_VERSION
    elif data.get("sites_version") != SITES_VERSION:
        _migrate_sites(data)
    return data["sites"]


def _is_legacy_site(site):
    return site.get("id") in LEGACY_SITE_IDS and any(w in str(site.get("name", "")) for w in LEGACY_SITE_NAMES)


def _migrate_sites(data):
    """舊的虛構展示單位換成官網 38 個。換之前 sites 與 choices 先備份到 campus_store.json 同一個資料夾；
    已經有學生填進志願的舊單位不刪，標 retired (畫面顯示「已下架」、不能再選)，等科辦決定怎麼處理；
    科助自己新增的單位 (不是舊的展示單位) 保留"""
    picked = {c for rec in data.get("choices", {}).values() for c in (rec.get("choices") or [])}
    try:
        backup_dir = os.path.dirname(os.path.abspath(_store().path))
        path = os.path.join(backup_dir, f"im_internship_before_official_sites_{_now():%Y%m%d_%H%M%S}.json")
        data["sites_backup"] = os.path.basename(path)
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"sites": data.get("sites", []), "choices": data.get("choices", {})}, f, ensure_ascii=False, indent=1)
    except OSError:
        pass
    old = data.get("sites") or []
    kept = []
    for x in old:
        if not _is_legacy_site(x):
            kept.append(x)
        elif x.get("id") in picked:
            kept.append({**x, "retired": True})
    official_names = {(x["name"], x["role"]) for x in INTERNSHIP_SITES}
    kept = [x for x in kept if (x.get("name"), x.get("role")) not in official_names]
    data["sites"] = [dict(x) for x in INTERNSHIP_SITES] + kept
    data["sites_version"] = SITES_VERSION
    _store().save()


def _site_categories(site):
    role = str(site.get("role") or "")
    return [name for name, words in SITE_CATEGORIES if any(w in role for w in words)] or [SITE_CATEGORY_OTHER]


def _site_public(site, counts=None):
    out = {**site, "categories": _site_categories(site), "retired": bool(site.get("retired"))}
    if site.get("source") == "official":
        out["source"] = SITES_SOURCE
    else:
        out.pop("source", None)
    if counts is not None:
        out["first_choice_count"] = counts.get(site["id"], 0)
    return out


def _active_site_ids():
    return {x["id"] for x in _sites() if not x.get("retired")}


def _duplicate_message(choices):
    """回傳「第 1 志願和第 3 志願重複」(位置照學生填的，空白的志願也算一格)；沒重複回空字串"""
    seen = {}
    for i, c in enumerate(choices):
        if not c:
            continue
        if c in seen:
            return f"第 {seen[c] + 1} 志願和第 {i + 1} 志願重複"
        seen[c] = i
    return ""


def _flow_status(rec):
    if not rec or not rec.get("choices"):
        return None
    return rec.get("status") or "草稿"


def _flow_public(rec):
    return {"status": _flow_status(rec), "submitted_at": (rec or {}).get("submitted_at", ""),
            "advisor_comment": (rec or {}).get("advisor_comment", ""), "advisor_name": (rec or {}).get("advisor_name", ""),
            "reviewed_at": (rec or {}).get("reviewed_at", ""), "history": (rec or {}).get("history", [])[-10:]}


def _is_im_staff():
    """科助 = 資管科的行政人員；管理員也可以"""
    role = _role()
    if role in ("管理員", "系統管理員"):
        return True
    if role not in OFFICE_ROLES:
        return False
    office = str(session.get("office") or "")
    if office:  # 有寫處室的照處室 (教務處、學務處的行政人員不是科助)
        return any(w in office for w in DEPT_WORDS)
    if role == "科助":
        return True
    return any(w in str(session.get("dept_name") or "") for w in DEPT_WORDS)


def _is_homeroom_of(student):
    return _role() == "老師" and bool(session.get("advised_class")) and session.get("advised_class") == (student or {}).get("class_name")


def _log(rec, action, comment=""):
    rec.setdefault("history", []).append({"action": action, "by": session.get("full_name", ""), "at": _ts(), "comment": comment})
    del rec["history"][:-30]


def _intern_push(targets, title, body, sid):
    import interaction
    interaction.push(targets, "internship", title, body, {"tab": "tab-internship"}, f"internship:{sid}")


def _site_input(raw, partial=False):
    if not isinstance(raw, dict):
        return None, "資料格式不對"
    out = {}
    for key, (lo, hi, label) in SITE_FIELDS.items():
        if key not in raw:
            if partial:
                continue
            if lo:
                return None, f"請填{label}"
            out[key] = ""
            continue
        v = raw.get(key)
        if not isinstance(v, str):
            return None, f"{label}格式不對"
        v = re.sub(r"\s+", " ", v).strip()
        if len(v) < lo:
            return None, f"請填{label}" if not v else f"{label}至少 {lo} 個字"
        if len(v) > hi:
            return None, f"{label}最多 {hi} 個字"
        out[key] = v
    if "slots" in raw or not partial:
        v = raw.get("slots")
        if v is None or (isinstance(v, str) and not v.strip()):
            out["slots"] = None  # 官網沒寫名額 → 留空，畫面顯示「依科辦公告」
        else:
            try:
                slots = int(v)
            except (TypeError, ValueError):
                return None, "名額要是數字"
            if isinstance(v, bool) or not 1 <= slots <= 50:
                return None, "名額要在 1–50 之間"
            out["slots"] = slots
    return out, None


def _choosers(site_id):
    return [sid for sid, rec in _intern()["choices"].items() if site_id in (rec.get("choices") or [])]


@bp.route("/api/internship/sites", methods=["GET"])
def internship_sites():
    """實習單位基本資料：登入的資管科學生、老師、行政人員都看得到"""
    if "username" not in session:
        return _error("請先登入", 401)
    if _role() not in ("學生",) + ANNOUNCE_ROLES:
        return _error("沒有權限", 403)
    counts = _site_counts()
    return _ok({"sites": [_site_public(x, counts) for x in _sites()], "can_edit": _is_im_staff(), "source": SITES_SOURCE,
                "categories": [n for n, _ in SITE_CATEGORIES] + [SITE_CATEGORY_OTHER]})


@bp.route("/api/internship/sites", methods=["POST"])
def internship_site_create():
    if "username" not in session:
        return _error("請先登入", 401)
    if not _is_im_staff():
        return _error("只有資管科科助可以新增實習單位", 403)
    data, err = _site_input(request.get_json(silent=True))
    if err:
        return _error(err)
    s = _store()
    with s.lock:
        sites = _sites()
        if any(x["name"] == data["name"] and x["role"] == data["role"] for x in sites):
            return _error("已經有同一個單位、同一個職缺了", 409)
        # 舊的展示單位用過 S01–S08，新的從 S09 起跳，舊志願的 id 不會被別的單位接走
        nums = [int(x["id"][1:]) for x in sites if re.fullmatch(r"S\d+", x["id"])] + [len(LEGACY_SITE_IDS)]
        site = {"id": f"S{max(nums) + 1:02d}", **data}
        sites.append(site)
        s.save()
    return _ok(site, f"已新增實習單位：{site['name']}", 201)


@bp.route("/api/internship/sites/<site_id>", methods=["PUT", "DELETE"])
def internship_site_edit(site_id):
    if "username" not in session:
        return _error("請先登入", 401)
    if not _is_im_staff():
        return _error("只有資管科科助可以修改實習單位", 403)
    s = _store()
    with s.lock:
        sites = _sites()
        site = next((x for x in sites if x["id"] == site_id), None)
        if not site:
            return _error("找不到這個實習單位", 404)
        if request.method == "DELETE":
            who = _choosers(site_id)
            if who:
                return _error(f"已經有 {len(who)} 位學生把它填進志願，不能刪；可以改名額或內容", 409)
            sites.remove(site)
            s.save()
            return _ok(None, f"已刪除實習單位：{site['name']}")
        data, err = _site_input(request.get_json(silent=True), partial=True)
        if err:
            return _error(err)
        if not data:
            return _error("沒有要修改的欄位")
        if data.get("slots") is not None and data["slots"] < placement.used(site_id):
            return _error("名額不能低於已分發人數", 409)
        site.update(data)
        s.save()
    return _ok(site, f"已更新實習單位：{site['name']}")


@bp.route("/api/internship/submit", methods=["POST"])
def internship_submit():
    """學生把志願送給班導 (草稿或被退回後才能送)"""
    if "username" not in session:
        return _error("請先登入", 401)
    if _role() != "學生":
        return _error("只有學生可以送出實習志願", 403)
    stu = _student()
    if not _is_im(stu):
        return _error("這是資管科的實習志願，只有資管科學生可以送", 403)
    sid = session["student_id"]
    s = _store()
    with s.lock:
        rec = _intern()["choices"].get(sid)
        status = _flow_status(rec)
        if not status:
            return _error("請先選志願並儲存")
        if status in LOCKED_STATUS:
            return _error(f"志願已經{status}，不用再送", 409)
        valid = _active_site_ids()
        if any(c not in valid for c in rec["choices"]):
            return _error("有志願的實習單位已經被刪除或下架，請重新選擇後儲存", 409)
        dup = _duplicate_message(rec["choices"])
        if dup:
            return _error(f"{dup}，請修改後儲存再送出", 409)
        # 12/28：簽核不經過導師，送出就直接傳給科助；導師只會收到「已繳交」提醒、可以在導師班清單看內容
        placement.new_round(rec)  # 117 的科助／科主任簽核流程從新的一輪「待科助審查」開始
        now = _ts()
        rec.update({"status": "已送科助", "submitted_at": now, "forwarded_at": now,
                    "advisor_comment": "", "advisor_name": "", "reviewed_at": ""})
        _log(rec, "送出，直接傳給科助")
        s.save()
    name = stu.get("full_name", sid)
    import interaction
    interaction.push([interaction.student_target(sid)], "internship", "已送出實習志願",
                     "已直接傳給科助彙整，導師也會收到你已繳交的提醒", {"tab": "tab-internship"}, f"internship:{sid}", actor="system")
    _intern_push([{"role": "行政人員"}], f"{name} 送出實習志願", "請到「實習志願與履歷」的實習志願彙整查看", sid)
    if stu.get("class_name"):
        _intern_push([{"role": "老師", "class": stu["class_name"]}], f"導師班 {name} 已繳交實習志願",
                     "已直接送科助彙整，不用你簽核；可以到「實習志願與履歷」的導師班清單看內容", sid)
    return _ok(_flow_public(rec), "已送出，志願直接傳給科助彙整；導師會收到你已繳交的提醒")


@bp.route("/api/internship/withdraw", methods=["POST"])
def internship_withdraw():
    if "username" not in session:
        return _error("請先登入", 401)
    if _role() != "學生":
        return _error("只有學生本人可以撤回", 403)
    sid = session["student_id"]
    s = _store()
    with s.lock:
        rec = _intern()["choices"].get(sid)
        if _flow_status(rec) != "待導師審核":
            return _error("只有「待導師審核」的志願可以撤回", 409)
        rec["status"] = "草稿"
        _log(rec, "撤回")
        s.save()
    return _ok(_flow_public(rec), "已撤回，可以修改志願後再送出")


@bp.route("/api/internship/advisees", methods=["GET"])
def internship_advisees():
    """班導：自己導師班學生的實習志願 (只看得到自己班)"""
    if "username" not in session:
        return _error("請先登入", 401)
    if _role() != "老師" or not session.get("advised_class"):
        return _error("只有班導可以看導師班的實習志願", 403)
    import secure_docs
    cls = session["advised_class"]
    data = _intern()
    sites = {x["id"]: x for x in _sites()}
    rows = []
    for sid in deps.class_student_ids(cls) or []:
        stu = deps.load_student(sid) or {}
        rec = data["choices"].get(sid)
        res = data["resumes"].get(sid)
        doc = secure_docs.get_doc(res["doc"]) if res else None
        rows.append({"student_id": sid, "name": stu.get("full_name", ""), **_flow_public(rec),
                     "choices": [{"id": c, "name": sites[c]["name"], "role": sites[c]["role"]} if c in sites else {"id": c, "name": "（已刪除的單位）", "role": ""}
                                 for c in (rec or {}).get("choices", [])],
                     "resume": {**secure_docs.summary(doc), "name": doc["name"]} if doc else None})
    order = {"待導師審核": 0, "已送科助": 1, "導師退回": 2, "草稿": 3, None: 4}
    rows.sort(key=lambda r: (order.get(r["status"], 5), r["student_id"]))
    submitted = sum(1 for r in rows if r["status"] == "已送科助")
    return _ok({"class_name": cls, "students": rows, "submitted": submitted, "total": len(rows),
                "pending": sum(1 for r in rows if r["status"] == "待導師審核")})


@bp.route("/api/internship/review/<student_id>", methods=["POST"])
def internship_review(student_id):
    """班導同意 (→ 傳給科助彙整) 或退回 (要寫意見)"""
    if "username" not in session:
        return _error("請先登入", 401)
    if _role() != "老師":
        return _error("只有班導可以審實習志願", 403)
    stu = deps.load_student(str(student_id)) if re.fullmatch(r"[A-Za-z0-9]{3,20}", str(student_id)) else None
    if not stu:
        return _error("找不到這位學生", 404)
    if not _is_homeroom_of(stu):
        return _error("只能審自己導師班學生的志願", 403)
    body = request.get_json(silent=True) or {}
    decision = body.get("decision")
    if decision not in ("approve", "return"):
        return _error("請選同意或退回")
    comment = body.get("comment") or ""
    if not isinstance(comment, str):
        return _error("意見格式不對")
    comment = comment.strip()
    if len(comment) > COMMENT_LIMIT:
        return _error(f"意見最多 {COMMENT_LIMIT} 字")
    if decision == "return" and not comment:
        return _error("退回請寫意見，讓學生知道要改什麼")
    sid = stu["student_id"]
    s = _store()
    with s.lock:
        rec = _intern()["choices"].get(sid)
        if _flow_status(rec) != "待導師審核":
            return _error("這位學生的志願現在不是「待導師審核」", 409)
        rec.update({"status": "已送科助" if decision == "approve" else "導師退回", "advisor_comment": comment,
                    "advisor_name": _me_name() or session.get("full_name", ""), "reviewed_at": _ts()})
        if decision == "approve":
            rec["forwarded_at"] = rec["reviewed_at"]
        _log(rec, "導師同意，傳給科助" if decision == "approve" else "導師退回", comment)
        s.save()
    import interaction
    if decision == "approve":
        _intern_push([interaction.student_target(sid)], "導師同意你的實習志願", comment or "已傳給科助彙整", sid)
        _intern_push([{"role": "行政人員"}], f"{stu.get('full_name', sid)} 的實習志願已由導師同意", "請到「實習志願與履歷」的實習志願彙整查看", sid)
        return _ok(_flow_public(rec), "已同意，志願已傳給科助彙整")
    _intern_push([interaction.student_target(sid)], "導師退回你的實習志願", comment, sid)
    return _ok(_flow_public(rec), "已退回，學生會看到你的意見")


def _summary_rows():
    data = _intern()
    sites = {x["id"]: x for x in _sites()}
    rows = []
    for sid, rec in data["choices"].items():
        if _flow_status(rec) != "已送科助":
            continue
        stu = deps.load_student(sid) or {}
        rows.append({"student_id": sid, "name": stu.get("full_name", ""), "class": stu.get("class_name", ""),
                     "choices": [sites[c]["name"] if c in sites else "（已刪除的單位）" for c in rec.get("choices", [])],
                     "choice_ids": list(rec.get("choices", [])),
                     "advisor_name": rec.get("advisor_name", ""), "advisor_comment": rec.get("advisor_comment", ""),
                     "forwarded_at": rec.get("forwarded_at", ""), "has_resume": sid in data["resumes"]})
    rows.sort(key=lambda r: (r["class"], r["student_id"]))
    return rows, sites


@bp.route("/api/internship/summary", methods=["GET"])
def internship_summary():
    """科助彙整：導師已同意的志願；每個單位第 1–5 志願各幾人"""
    if "username" not in session:
        return _error("請先登入", 401)
    if not _is_im_staff():
        return _error("只有資管科科助可以看實習志願彙整", 403)
    rows, sites = _summary_rows()
    by_site = []
    for x in sites.values():
        ranks = [sum(1 for r in rows if len(r["choice_ids"]) > i and r["choice_ids"][i] == x["id"]) for i in range(CHOICES_MAX)]
        by_site.append({"id": x["id"], "name": x["name"], "role": x["role"], "slots": x.get("slots"), "retired": bool(x.get("retired")), "ranks": ranks})
    waiting = sum(1 for rec in _intern()["choices"].values() if _flow_status(rec) == "待導師審核")
    return _ok({"students": rows, "sites": by_site, "waiting_advisor": waiting})


@bp.route("/api/internship/summary.csv", methods=["GET"])
def internship_summary_csv():
    if "username" not in session:
        return _error("請先登入", 401)
    if not _is_im_staff():
        return _error("只有資管科科助可以下載實習志願彙整", 403)
    import csv
    import io as _io
    from flask import Response
    rows, _ = _summary_rows()
    buf = _io.StringIO()
    w = csv.writer(buf)
    w.writerow(["班級", "學號", "姓名"] + [f"第{i + 1}志願" for i in range(CHOICES_MAX)] + ["導師", "導師意見", "傳給科助時間", "有履歷"])

    def cell(v):  # 防 Excel 公式注入
        v = str(v or "")
        return "'" + v if v[:1] in ("=", "+", "-", "@") else v
    for r in rows:
        w.writerow([cell(r["class"]), cell(r["student_id"]), cell(r["name"])]
                   + [cell(c) for c in (r["choices"] + [""] * CHOICES_MAX)[:CHOICES_MAX]]
                   + [cell(r["advisor_name"]), cell(r["advisor_comment"]), cell(r["forwarded_at"]), "有" if r["has_resume"] else "沒有"])
    return Response("\ufeff" + buf.getvalue(), mimetype="text/csv; charset=utf-8",
                    headers={"Content-Disposition": "attachment; filename*=UTF-8''internship_summary.csv"})


def pending_alerts():
    """供 /api/staff/alerts 呼叫：回傳目前登入老師待審的專題指導邀請、專題階段審查、導師班實習志願"""
    if _role() != "老師":
        return []
    out = []
    me = _me_name()
    if me:
        for t in _all_teams():
            if t.get("advisor") != me:
                continue
            if t.get("advisor_status") == "待確認":
                out.append({
                    "key": f"proj-adv-{t['id']}", "type": "專題審查", "goto": "tab-projects",
                    "title": f"專題指導邀請：{t['name']}（{len(t.get('members') or [])} 人），等你確認",
                    "detail": f"{t.get('class', '')} · 分組名單確認".strip(" ·"),
                    "at": str(t.get("created_at") or "")[:16], "due_date": "",
                })
            elif t.get("advisor_status") == "已確認":
                for key, stage_name in STAGES:
                    st = t["stages"][key]
                    if st.get("status") in ("審查中","待科助審查","待科主任複審"):
                        out.append({
                            "key": f"proj-stage-{t['id']}-{key}", "type": "專題審查", "goto": "tab-projects",
                            "title": f"專題{stage_name}待審：{t['name']}",
                            "detail": (st.get("topic") or t.get("topic") or t.get("class") or ""),
                            "at": str(st.get("submitted_at") or "")[:16], "due_date": stage_due(key).isoformat(),
                        })
    cls = session.get("advised_class")
    if cls:
        data = _intern()
        sites = {x["id"]: x for x in _sites()}
        for sid in deps.class_student_ids(cls) or []:
            rec = data["choices"].get(sid)
            if _flow_status(rec) != "待導師審核":
                continue
            stu = deps.load_student(sid) or {}
            first = (rec.get("choices") or [None])[0]
            first_name = sites[first]["name"] if first in sites else ""
            out.append({
                "key": f"intern-{sid}", "type": "實習志願", "goto": "tab-internship",
                "title": f"{stu.get('full_name') or sid} 送出實習志願，等你審核",
                "detail": f"第一志願：{first_name}" if first_name else cls,
                "at": str(rec.get("submitted_at") or "")[:16], "due_date": "",
            })
    return out

from . import midterm, tracking, placement
