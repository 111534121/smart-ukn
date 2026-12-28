"""
線上申辦與進度追蹤、申請表單下載

- 學生在「行政申請流程」挑一項申辦，線上填表送出 → 依表單的簽核關卡逐關審核 → 完成 (或退回)
- 每一關誰能審：關卡 role 為「老師」時只有那位老師本人能簽 (導師關卡 = 該生班導、任課 / 指導老師 = 指定的老師)，
  處室 / 科辦不能代簽老師關卡；唯一例外是科主任關卡且主任沒有系統帳號 → 由科辦代為送簽。「教職員」關卡限教職員/管理員
- 學生、家長看得到每一關目前跑到哪；退回時附上原因，學生可修改後重新送出
- /forms/<code>：可列印的空白表單、?example=1 填寫範例、?download=doc 下載 Word 檔
  舊網址 /forms/xxx.pdf 會轉到新的表單頁；static/forms 內放了真正的檔案時直接下載該檔
- 線上蓋章：每一關核准時蓋電子章 (審核人、時間、驗證碼)，記在 history，然後自動送交下一關的審核人；
  /applications/<id>/signed 是填好內容 + 各關電子章的可列印申請表，/api/applications/stamp/<驗證碼> 可查驗真偽
- 上傳自己的申請表：學生把紙本 / 外部表單拍照或存成 PDF 上傳，自己挑要經過哪幾關 (導師、科主任、各處室…)，
  一樣逐關蓋章。存在同一張 online_applications (item_id = 0、form_code = 'upload')，檔案放 data/application_uploads
- 老師章：核准時蓋的是審核人自己的印章 (系統依姓名刻，或自己上傳的印章圖)，見 seals.py

app.py 呼叫 applications.init_app(app, deps) 註冊；deps 提供 fetch_db_rows、db_execute、write_audit_log、
load_checklists、load_student、class_student_ids、notify_student、forms_folder、upload_dir、seal_dir。
"""
import base64
import calendar
import hashlib
import json
import logging
import os
import re
import time
import uuid
from datetime import datetime
from types import SimpleNamespace
from urllib.parse import quote

from flask import (Blueprint, g, has_request_context, jsonify, make_response, redirect, render_template, request,
                   send_from_directory, session, url_for)
from werkzeug.utils import safe_join, secure_filename

from .forms import (COMMON_FIELDS, FORMS, GENERIC_FIELDS, example_date_text, form_code_from_url, fresh_fields, stages_for,
                    template_for_item, validate_fields)
from .seals import SEAL_MAX_KB, SealStore, name_seal_svg, seal_text

bp = Blueprint("applications", __name__, template_folder="templates")
logger = logging.getLogger(__name__)
deps = SimpleNamespace()

STATUS_RUNNING, STATUS_DONE, STATUS_REJECTED, STATUS_WITHDRAWN = "審核中", "已完成", "已退回", "已撤回"
OFFICE_ADMIN_ROLES = ("教職員", "行政人員", "內容管理人員", "處室承辦", "科助", "管理員", "系統管理員")
REVIEW_ROLES = ("老師",) + OFFICE_ADMIN_ROLES
# 家長只簽「自己孩子的申請、而且這一關寫明 role=家長」(例如資管科實習家長同意書)；不給印章、不看別人的申請
SIGN_ROLES = REVIEW_ROLES + ("家長",)
FIELD_MAX = 300
EXTRA_FIELDS_MAX, EXTRA_KEY_MAX = 20, 50  # 表單沒定義的額外欄位：最多幾個、欄位名稱最長幾字
RETAIN_MONTHS = 3  # 完成 / 退回 / 撤回後保留幾個月 (蓋章申請表、上傳的檔案都看得到)
ROOT =os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---- 上傳自己的申請表 ----
UPLOAD_ITEM_ID, UPLOAD_FORM_CODE = 0, "upload"
UPLOAD_MAX_FILE_MB, UPLOAD_MAX_FILES, UPLOAD_MAX_TOTAL_MB = 5, 3, 15  # UPLOAD_MAX_FILES：「其他附件」最多幾個
UPLOAD_SIGNATURES = {"pdf": b"%PDF", "png": b"\x89PNG", "jpg": b"\xff\xd8\xff", "jpeg": b"\xff\xd8\xff"}
# 上傳分成三格，每格只收該收的格式，學生沒辦法拿一張隨便的照片充當申請表：
#   form       申請表本身：只收 PDF (紙本用手機「掃描文件」存成 PDF)
#   photo      證件照：只收 JPG / PNG，只有 UPLOAD_TYPES 有列 photos 的申請種類才要 (而且必交)
#   attachment 其他附件 (同意書、證明…)：PDF / JPG / PNG 都可以，選交
UPLOAD_SLOTS = {
    "form": {"label": "申請表", "exts": ("pdf",), "types": "PDF"},
    "photo": {"label": "證件照", "exts": ("jpg", "jpeg", "png"), "types": "JPG、PNG"},
    "attachment": {"label": "附件", "exts": ("pdf", "jpg", "jpeg", "png"), "types": "PDF、JPG、PNG"},
}
UPLOAD_FIELDS = [
    {"key": "title", "label": "申請項目"},
    {"key": "reason", "label": "申請事項說明"},
]
# 學生可以挑的簽章關卡 (依序)；role 決定誰能蓋：老師 = 導師班老師，教職員 = 處室承辦人
ROUTE_OPTIONS = [
    {"key": "advisor", "name": "導師簽章", "icon": "🧑‍🏫", "role": "老師"},
    {"key": "teacher", "name": "任課教師簽章", "icon": "👨‍🏫", "role": "老師"},
    {"key": "chair", "name": "科主任簽章", "icon": "🏫", "role": "老師"},
    {"key": "academic", "name": "教務處課務組", "icon": "🏢", "role": "行政人員"},
    {"key": "registry", "name": "教務處註冊組", "icon": "🏢", "role": "行政人員"},
    {"key": "student_affairs", "name": "學務處生輔組", "icon": "🏢", "role": "行政人員"},
    {"key": "activities", "name": "學務處課外活動組", "icon": "🏢", "role": "行政人員"},
    {"key": "general_affairs", "name": "總務處", "icon": "🏢", "role": "行政人員"},
    {"key": "research", "name": "研究發展處", "icon": "🏢", "role": "行政人員"},
    {"key": "general_edu", "name": "通識教育中心", "icon": "🏢", "role": "行政人員"},
    {"key": "cashier", "name": "出納組", "icon": "💰", "role": "行政人員"},
]
ROUTE_BY_KEY = {o["key"]: o for o in ROUTE_OPTIONS}
# 學生只要選「要申請什麼」，簽章關卡由系統依申請種類排好，不用自己挑
UPLOAD_TYPES = [
    # 12/28：實習簽核不經過導師，送出直接到科主任；導師收到「已繳交」提醒、看得到內容
    {"key": "internship", "name": "校外實習申請", "route": ["chair", "research"], "homeroom_notice": True},
    {"key": "suspend", "name": "休學申請", "route": ["advisor", "chair", "student_affairs", "registry"]},
    {"key": "resume", "name": "復學申請", "route": ["advisor", "registry"]},
    {"key": "transfer", "name": "轉科申請", "route": ["advisor", "chair", "registry"]},
    {"key": "credit_change", "name": "超修 / 減修學分申請", "route": ["advisor", "chair", "academic"]},
    {"key": "cross_class", "name": "跨班 / 跨部選課申請", "route": ["teacher", "chair", "academic"]},
    {"key": "makeup_exam", "name": "補考申請", "route": ["teacher", "academic"]},
    {"key": "gen_ed_credit", "name": "通識課程學分抵免", "route": ["general_edu", "academic"]},
    {"key": "enrollment_cert", "name": "在學證明 / 成績單申請", "route": ["registry"]},
    # photos：這個申請一定要附的照片 (一項一張，只收 JPG / PNG)；其他申請種類不會出現照片欄
    {"key": "student_card", "name": "學生證補發申請", "route": ["registry", "cashier"], "photos": ["2 吋證件照"]},
    {"key": "tuition_defer", "name": "學雜費緩繳申請", "route": ["advisor", "student_affairs", "cashier"]},
    {"key": "club_event", "name": "社團活動申請", "route": ["activities"]},
    {"key": "venue", "name": "場地 / 器材借用申請", "route": ["activities", "general_affairs"]},
]
UPLOAD_TYPE_BY_KEY = {t["key"]: t for t in UPLOAD_TYPES}

# 上傳前可先下載的空白申請表 (/forms/upload_<key>)：各申請種類要填的欄位、附件
_REASON = {"key": "reason", "label": "申請原因", "long": True, "tip": "寫具體原因，承辦人才看得懂要辦什麼"}
UPLOAD_FORM_FIELDS = {
    "internship": ([{"key": "company", "label": "實習機構名稱", "example": "○○科技股份有限公司"},
                    {"key": "period", "label": "實習期間", "example": "2027-01-18 至 2027-02-19"},
                    {"key": "supervisor", "label": "機構指導人員 / 電話", "example": "李大華 經理 / 02-1234-5678"},
                    {**_REASON, "label": "實習內容", "example": "協助網站前端維護與測試。"}],
                   ["實習機構同意書", "家長同意書"]),
    "suspend": ([{"key": "period", "label": "休學期間", "example": "115 學年度第 2 學期起 1 學期"},
                 {**_REASON, "label": "休學原因", "example": "家庭因素需暫時返家協助。"}],
                ["家長同意書 (未成年者)", "學生證"]),
    "resume": ([{"key": "suspend_period", "label": "原休學期間", "example": "115 學年度第 2 學期"},
                {"key": "resume_term", "label": "復學學期", "example": "116 學年度第 1 學期"},
                {"key": "class_after", "label": "復學後編入班級", "example": "資管三忠"}],
               ["休學證明書"]),
    "transfer": ([{"key": "from_dept", "label": "原就讀科系", "example": "資訊管理科"},
                  {"key": "to_dept", "label": "申請轉入科系", "example": "數位設計科"},
                  {**_REASON, "label": "轉科原因", "example": "對設計領域較有興趣，已修過相關選修課。"}],
                 ["歷年成績單"]),
    "credit_change": ([{"key": "semester", "label": "學年度 / 學期", "example": "115 學年度第 2 學期"},
                       {"key": "change", "label": "超修 / 減修", "example": "超修 3 學分 (共 28 學分)"},
                       {**_REASON, "example": "上學期成績平均 85 分以上，想提早修完畢業學分。"}],
                      ["歷年成績單"]),
    "cross_class": ([{"key": "course", "label": "科目代碼 / 名稱", "example": "CS305 網頁程式設計"},
                     {"key": "class_name", "label": "開課班級", "example": "資管三孝 (進修部)"},
                     {"key": "teacher", "label": "任課教師", "example": "林志明 老師"},
                     {**_REASON, "example": "本班該科時段與重補修衝堂。"}], []),
    "makeup_exam": ([{"key": "course", "label": "科目代碼 / 名稱", "example": "CS201 資料結構"},
                     {"key": "exam", "label": "缺考考試", "example": "期中考 (2026-11-10)"},
                     {**_REASON, "label": "缺考原因", "example": "當天發燒就醫，附診斷證明。"}],
                    ["缺考證明 (就醫證明、公假單等)"]),
    "gen_ed_credit": ([{"key": "orig_course", "label": "原修習課程 / 學分", "example": "○○大學 生命教育 2 學分"},
                       {"key": "score", "label": "原課程成績", "example": "82 分"},
                       {"key": "target", "label": "申請抵免科目", "example": "通識 生命教育 2 學分"}],
                      ["原校成績單", "課程大綱"]),
    "enrollment_cert": ([{"key": "doc", "label": "申請文件", "example": "中文在學證明 2 份、英文成績單 1 份"},
                         {"key": "usage", "label": "用途", "example": "申請獎學金"},
                         {"key": "pickup", "label": "領取方式", "example": "臨櫃自取"}], []),
    "student_card": ([{"key": "cause", "label": "補發原因", "example": "遺失"},
                      {"key": "date", "label": "遺失 / 損壞日期", "example": "2026-11-12"}],
                     ["2 吋證件照 1 張", "補發費用收據"]),
    "tuition_defer": ([{"key": "semester", "label": "學年度 / 學期", "example": "115 學年度第 2 學期"},
                       {"key": "amount", "label": "緩繳金額", "example": "新臺幣 25,000 元"},
                       {"key": "pay_date", "label": "預計繳清日期", "example": "2027-04-30"},
                       {**_REASON, "example": "家中經濟臨時困難，學貸尚在審核中。"}],
                      ["相關證明文件 (如學貸申請證明)"]),
    "club_event": ([{"key": "club", "label": "社團名稱", "example": "資訊研究社"},
                    {"key": "event", "label": "活動名稱", "example": "期末程式黑客松"},
                    {"key": "time", "label": "活動時間 / 地點", "example": "2026-12-12 09:00-17:00 / 資訊大樓 501"},
                    {"key": "people", "label": "預計人數", "example": "40 人"},
                    {**_REASON, "label": "活動內容", "example": "分組實作校園服務小程式，下午成果發表。"}],
                   ["活動企劃書", "經費預算表"]),
    "venue": ([{"key": "place", "label": "借用場地 / 器材", "example": "野聲館 2 樓、無線麥克風 2 支"},
               {"key": "time", "label": "借用時間", "example": "2026-12-12 08:30-17:30"},
               {**_REASON, "label": "借用用途", "example": "資訊研究社期末黑客松。"}],
              []),
}


def upload_form_code(key):
    return f"upload_{key}"


def upload_form_template(code):
    """/forms/upload_<key> 的表單定義 (與 FORMS 同格式)；不是上傳種類回傳 None"""
    key = code[len("upload_"):] if code.startswith("upload_") else None
    t = UPLOAD_TYPE_BY_KEY.get(key)
    if not t:
        return None
    fields, attachments = UPLOAD_FORM_FIELDS.get(key, (GENERIC_FIELDS, []))
    signers = [{"name": ROUTE_BY_KEY[k]["name"], "icon": ROUTE_BY_KEY[k]["icon"], "role": ROUTE_BY_KEY[k]["role"]}
               for k in t["route"]]
    return {"title": t["name"] + ("表" if not t["name"].endswith("表") else ""),
            "office": signers[-1]["name"],
            "intro": "填好後掃描或存成 PDF，回到系統「上傳自己的申請表」送出，各關會線上蓋章。",
            "fields": fresh_fields(fields),
            "signers": signers, "attachments": attachments,
            "notes": ["簽核欄不用自己找老師蓋，線上送出後系統會依序送到每一關。"]}

# MySQL 離線時的示範資料：王小明一張停修跑到「導師簽核」、一張證照獎勵已完成
DEMO_APPLICATIONS = [
    {"id": 1, "student_id": "S112001", "item_id": 1, "form_code": "course_withdraw_form", "business_name": "學生課程停修（棄修）申請",
     "fields": {"phone": "0912-345-678", "semester": "115 學年度第 1 學期", "course_code": "CS201", "course_name": "資料結構",
                "credits": "3", "teacher": "林志明 老師", "reason": "期中考後評估跟不上進度，擬於下學期重新修習。"},
     "stages": stages_for(FORMS["course_withdraw_form"]), "current_stage": 2, "status": STATUS_RUNNING,
     "history": [{"stage": 0, "action": "送出", "by": "王小明", "note": "", "at": "2026-10-14 09:12"},
                 {"stage": 1, "action": "核准", "by": "林志明 老師", "note": "同意停修，下學期記得重修。", "at": "2026-10-15 13:40"}],
     "submitted_at": "2026-10-14 09:12", "updated_at": "2026-10-15 13:40"},
    {"id": 2, "student_id": "S112001", "item_id": 5, "form_code": "certificate_reward_form", "business_name": "專業證照與競賽獲獎獎勵金申請",
     "fields": {"phone": "0912-345-678", "cert_name": "網頁設計乙級技術士", "cert_no": "113-012345", "issuer": "勞動部勞動力發展署",
                "issued_date": "2026-07-20", "advisor": "陳雅婷 老師", "account": "0001234-0567890"},
     "stages": stages_for(FORMS["certificate_reward_form"]), "current_stage": 4, "status": STATUS_DONE,
     "history": [{"stage": 0, "action": "送出", "by": "王小明", "note": "", "at": "2026-09-08 10:05"},
                 {"stage": 1, "action": "核准", "by": "陳雅婷 老師", "note": "", "at": "2026-09-08 16:20"},
                 {"stage": 2, "action": "核准", "by": "周立威 (研發處)", "note": "", "at": "2026-09-10 11:00"},
                 {"stage": 3, "action": "核准", "by": "出納組", "note": "已撥款 5,000 元", "at": "2026-09-18 09:30"}],
     "submitted_at": "2026-09-08 10:05", "updated_at": "2026-09-18 09:30"},
]


def init_app(app, app_deps):
    import interaction
    import secure_docs
    secure_docs.register_context("application", lambda app_id: _viewer_for(app_id), lambda app_id: _reviewer_for(app_id))
    interaction.register_thread("application", _thread_info, _reviewer_for)
    deps.__dict__.update(app_deps.__dict__)
    if not getattr(deps, "upload_dir", None):
        deps.upload_dir = os.path.join(ROOT, "data", "application_uploads")
    if not getattr(deps, "seal_dir", None):
        deps.seal_dir = os.path.join(ROOT, "data", "seals")
    app.register_blueprint(bp)


def seal_store():
    return SealStore(deps.seal_dir)


def _error(message, code=400):
    return jsonify({"status": "error", "message": message}), code


def _now():
    return datetime.now().strftime("%Y-%m-%d %H:%M")


# ---------- 資料存取 (MySQL online_applications；離線用 DEMO_APPLICATIONS) ----------

def _row_to_app(row):
    def load(value, default):
        if isinstance(value, str):
            try:
                return json.loads(value)
            except ValueError:
                return default
        return value if value is not None else default
    fmt = lambda v: v.strftime("%Y-%m-%d %H:%M") if isinstance(v, datetime) else v
    return {
        "id": row["id"], "student_id": row["student_id"], "item_id": row["item_id"], "form_code": row.get("form_code"),
        "business_name": row["business_name"], "fields": load(row.get("fields_json", row.get("fields")), {}),
        "stages": load(row.get("stages_json", row.get("stages")), []), "current_stage": int(row["current_stage"]),
        "status": row["status"], "history": load(row.get("history_json", row.get("history")), []),
        "submitted_at": fmt(row["submitted_at"]), "updated_at": fmt(row.get("updated_at")),
    }


def load_applications(student_ids=None):
    """student_ids 為 None 時讀全部"""
    if student_ids is not None and not student_ids:
        return []
    sql, params = "SELECT * FROM online_applications", ()
    if student_ids is not None:
        sql += f" WHERE student_id IN ({', '.join(['%s'] * len(student_ids))})"
        params = tuple(student_ids)
    rows = deps.fetch_db_rows(sql + " ORDER BY submitted_at DESC, id DESC", params)
    if rows is None:
        rows = [a for a in DEMO_APPLICATIONS if student_ids is None or a["student_id"] in student_ids]
        rows = sorted(rows, key=lambda a: (a["submitted_at"], a["id"]), reverse=True)
    return [_row_to_app(r) for r in rows]


def get_application(app_id):
    rows = deps.fetch_db_rows("SELECT * FROM online_applications WHERE id = %s", (app_id,))
    if rows is None:
        rows = [a for a in DEMO_APPLICATIONS if a["id"] == app_id]
    return _row_to_app(rows[0]) if rows else None


def save_transition(app, stage, status, history, expect_stage):
    """只在申請仍停在 expect_stage 且審核中時更新，避免兩個人同時按核准跳兩關；成功回傳 True"""
    history_json = json.dumps(history, ensure_ascii=False)
    result = deps.db_execute(
        "UPDATE online_applications SET current_stage = %s, status = %s, history_json = %s "
        "WHERE id = %s AND current_stage = %s AND status = %s",
        (stage, status, history_json, app["id"], expect_stage, STATUS_RUNNING))
    if result is not None:
        return result["rowcount"] > 0
    demo = next((a for a in DEMO_APPLICATIONS if a["id"] == app["id"]), None)
    if not demo or demo["current_stage"] != expect_stage or demo["status"] != STATUS_RUNNING:
        return False
    demo.update(current_stage=stage, status=status, history=history, updated_at=_now())
    return True


# ---------- 電子章 ----------

def reviewer_label(stage):
    """這一關由誰審 (給「送交下一關」與「等待誰」的提示用)"""
    if stage.get("role") == "老師" and "科主任" in str(stage.get("name") or ""):
        return "科主任（沒有帳號時由科辦代為送簽）"
    return {"老師": "導師班老師", "教職員": "處室承辦人", "行政人員": "處室承辦人", "家長": "家長"}.get(stage.get("role"), "承辦人")


def stamp_code(app, stage_index, signer, at, seal=None):
    """驗證碼綁申請內容 (上傳的檔案含 SHA-256)、關卡、審核人與用的那顆章：事後被改過就對不上"""
    data = {"id": app["id"], "student_id": app["student_id"], "stage": stage_index,
            "name": app["stages"][stage_index]["name"], "fields": app["fields"], "by": signer, "at": at}
    if seal:  # 加上老師章之前蓋的章沒有這一項，驗證碼照舊
        data["seal"] = seal
    payload = json.dumps(data, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:12].upper()


def current_seal():
    """登入者現在的印章：上傳過印章圖就用圖，沒有就用系統依姓名刻的章"""
    image = seal_store().current(session.get("username", ""))
    if image:
        return {"type": "image", "file": image}
    return {"type": "name", "text": seal_text(session.get("full_name") or session.get("username"))}


def make_stamp(app, stage_index, signer, at):
    seal = current_seal()
    from flask import g
    if g.get("approval_mark"):
        seal["audit"] = g.approval_mark
    position = (request.get_json(silent=True) or {}).get("stamp_position")
    if position:
        seal["position"] = position
        if g.get("initial_seal"):
            seal["initial"] = g.initial_seal
    return {"name": app["stages"][stage_index]["name"], "by": signer, "role": session.get("role"), "at": at,
            "seal": seal, "code": stamp_code(app, stage_index, signer, at, seal)}


def stamps_of(app):
    """{關卡: 電子章}；同一關退回後重送是新的申請，所以一關只會有一個章"""
    return {h["stage"]: h["stamp"] for h in app["history"] if h.get("stamp")}


def _bare_name(name):
    """「林志明 老師」「林志明老師」→「林志明」，比對老師姓名用"""
    return re.sub(r"\s*老師\s*$", "", str(name or "")).strip()


def _dept_key(name):
    """「資訊管理科（五專）」「企業管理學系（科）」→「資訊管理科」「企業管理科」，比對科別用"""
    return re.sub(r"[（(].*$", "", str(name or "")).replace("學系", "科").strip()


def chair_rank(title):
    """職稱是不是科 (系) 主任：0 = 主任 (「兼科主任」「主任」)、1 = 代理主任 (「兼資管科代理主任」)、None = 不是。
    副主任、中心主任、院長不算。職稱用「兼」「、」「（）」分段，每段看結尾是不是「主任」，不寫死人名"""
    ranks = []
    for part in re.split(r"[兼、，,／/（）()\s]+", str(title or "")):
        if not part.endswith("主任") or "副主任" in part or "中心" in part or "院" in part:
            continue
        ranks.append(1 if "代理" in part else 0)
    return min(ranks) if ranks else None


def dept_chair_profile(dept_name, profiles=None):
    """某科的主任 (沒有主任就找代理主任) 的教師名錄資料；查不到回 None"""
    if profiles is None:
        import faculty
        profiles = faculty.load_profiles()
    dept = _dept_key(dept_name)
    found = [(chair_rank(p.get("title")), i, p) for i, p in enumerate(profiles)
             if _dept_key(p.get("dept_name")) == dept and chair_rank(p.get("title")) is not None]
    return min(found, key=lambda x: x[:2])[2] if found else None


def _dept_chair(app):
    """申請學生所屬科的科主任姓名：依教師名錄職稱找「主任」，沒有主任就找「代理主任」(例：資管科代理主任周建羽)；查不到回 None"""
    cache = g.setdefault("_dept_chairs", {}) if has_request_context() else {}
    student = deps.load_student(app["student_id"]) or {}
    dept = _dept_key(student.get("dept_name"))
    if not dept:
        return None
    if dept not in cache:
        try:
            import faculty
            profiles = faculty.load_profiles()
        except Exception:  # 教師名錄讀不到就當作不知道誰是主任，沿用導師規則
            logger.warning("讀取教師名錄失敗，科主任關卡改由導師簽", exc_info=True)
            profiles = []
        chair = dept_chair_profile(dept, profiles)
        cache[dept] = _bare_name(chair.get("name")) if chair else None
    return cache[dept]


def _project_advisor(app):
    """若表單未填指導老師 (例如專題更換申請單)，嘗試從專題系統找出該生所屬組別的指導老師"""
    try:
        import im_projects
        team = im_projects.team_for_student(app["student_id"])
        return _bare_name(team.get("advisor")) if team else None
    except Exception:
        return None


def named_signer(app, stage):
    """這一關有指定由誰簽嗎：任課教師關卡 = 表單填的任課老師；科主任關卡 = 該科主任；指導老師關卡 = 表單填的指導老師或專題指導老師。沒有指定回 None"""
    name = str(stage.get("name") or "")
    if stage.get("role") != "老師":
        return None
    if "任課" in name:
        return _bare_name(app["fields"].get("teacher")) or None
    if "科主任" in name:
        return _dept_chair(app)
    if "指導老師" in name:
        return _bare_name(app["fields"].get("advisor")) or _project_advisor(app) or None
    return None


def _teacher_may_sign(app, stage, student_class):
    """老師關卡：指定的老師 (有帳號) 只能本人簽；沒指定或那位老師沒有帳號 → 導師班老師簽"""
    named = named_signer(app, stage)
    lookup = getattr(deps, "teacher_username", None)
    if named and lookup and lookup(named):
        return _bare_name(session.get("full_name")) == named
    if _chair_by_office(app, stage):
        return False
    return student_class is not None and student_class == session.get("advised_class")


def _chair_by_office(app, stage):
    """12/24：科主任關卡查得到主任但主任沒有帳號 → 由科辦 (處室承辦人) 代為送簽，不再退回給導師。
    (之前會落回導師：班導核准後同一張又出現在待簽核，看起來像卡在導師這關)"""
    if "科主任" not in str(stage.get("name") or ""):
        return False
    named = named_signer(app, stage)
    lookup = getattr(deps, "teacher_username", None)
    return bool(named) and not (lookup and lookup(named))


# 處室關卡 → 哪個處室 (與底下的組) 才能蓋。關卡名稱含關鍵字就比對；沒列到的關卡任何承辦人都能處理
STAGE_OFFICES = [
    (("課務",), "教務處", "課務組"),
    (("註冊",), "教務處", "註冊組"),
    (("生輔", "生活輔導"), "學生事務處", "生活輔導組"),
    (("課外活動",), "學生事務處", "課外活動組"),
    (("出納",), "總務處", "出納組"),
    (("總務處",), "總務處", ""),
    (("研發", "研究發展"), "研究發展處", ""),
    (("通識",), "通識教育中心", ""),
    (("資管科",), "資訊管理科（五專）", ""),
]
OFFICE_ANY_STAGE_ROLES = ("管理員", "系統管理員")  # 管理員可代任何處室處理


def office_may_sign(stage):
    """處室承辦人只能蓋自己處室的關卡；帳號沒設處室 (舊帳號) 或上層處室 (例：教務處) 可蓋底下各組"""
    office = session.get("office") or ""
    if session.get("role") in OFFICE_ANY_STAGE_ROLES or not office:
        return True
    from campus.office_catalog import canonical
    office = canonical(office)
    name = str(stage.get("name") or "")
    for keys, parent, group in STAGE_OFFICES:
        if any(k in name for k in keys):
            if not office.startswith(parent):
                return False
            sub = office.split("／", 1)[1] if "／" in office else ""
            return not sub or not group or group in sub
    return True


def can_view(app, student_class=None):
    """申請人本人、綁定家長、導師班老師、被指定要簽 (或簽過) 的老師、教職員 / 行政人員 / 管理員"""
    role = session.get("role")
    if role in OFFICE_ADMIN_ROLES:
        return True
    if role == "老師":
        if student_class is not None and student_class == session.get("advised_class"):
            return True
        me = _bare_name(session.get("full_name"))
        if not me:
            return False
        return (any(named_signer(app, st) == me for st in app["stages"][1:-1])
                or any(_bare_name(h.get("by")) == me for h in app["history"][1:]))
    return role in ("學生", "家長") and session.get("student_id") == app["student_id"]


# ---------- 顯示用整理 ----------

def can_review(app, student_class=None):
    """目前登入者能不能審這張申請目前這一關"""
    role = session.get("role")
    if app["status"] != STATUS_RUNNING or role not in SIGN_ROLES:
        return False
    stage = app["stages"][app["current_stage"]]
    if role == "家長" or stage.get("role") == "家長":  # 家長關卡只有該生綁定的家長能簽 (處室、老師不能代簽)
        return role == "家長" and stage.get("role") == "家長" and session.get("student_id") == app["student_id"]
    if role in OFFICE_ADMIN_ROLES:
        # 12/24：老師關卡只有老師本人能簽，處室 / 科辦不能代簽；
        # 唯一例外：科主任關卡且主任沒有系統帳號 → 科辦代為送簽。處室關卡只能蓋自己處室的
        if stage.get("role") == "老師":
            return _chair_by_office(app, stage)
        return office_may_sign(stage)
    return stage.get("role") == "老師" and _teacher_may_sign(app, stage, student_class)


from . import pdf_stamp


def describe(app, student=None):
    """補上前端畫進度條要的欄位：每一關的狀態與時間、目前在哪一關、下一步要做什麼"""
    stages, current, status = app["stages"], app["current_stage"], app["status"]
    last_action = {}
    for h in app["history"]:
        last_action[h["stage"]] = h
    steps = []
    for i, st in enumerate(stages):
        if status == STATUS_DONE or i < current:
            state = "done"
        elif i == current:
            state = {STATUS_REJECTED: "rejected", STATUS_WITHDRAWN: "withdrawn"}.get(status, "current")
        else:
            state = "pending"
        h = last_action.get(i)
        steps.append({**st, "state": state, "at": h["at"] if h and state in ("done", "rejected") else None,
                      "by": h["by"] if h and state in ("done", "rejected") else None})
    last = app["history"][-1] if app["history"] else {}
    if status == STATUS_DONE:
        summary = "已全部完成 🎉"
    elif status == STATUS_REJECTED:
        summary = f"在「{stages[current]['name']}」被退回：{last.get('note') or '請洽承辦單位'}"
    elif status == STATUS_WITHDRAWN:
        summary = "已撤回"
    else:
        summary = f"目前在「{stages[current]['name']}」，等待{reviewer_label(stages[current])}蓋章"
    total = len(stages) - 1
    stamps = stamps_of(app)
    finished_at, keep_until = retention(app)
    files = [{"name": f["name"], "size": f["size"], "url": f"/api/applications/{app['id']}/files/{i}",
              # 改版前上傳的檔案沒有 slot，標成「檔案」
              "slot": f.get("slot"), "label": f.get("label") or UPLOAD_SLOTS.get(f.get("slot"), {}).get("label", "檔案"),
              **_secure_flags(f)}
             for i, f in enumerate(app["fields"].get("_files") or [])]
    tpl_for_labels = FORMS.get(app.get("form_code") or "") or {}
    field_labels = {f["key"]: f["label"] for f in COMMON_FIELDS}
    for f in tpl_for_labels.get("fields") or []:
        field_labels[f["key"]] = f["label"]
    field_labels.setdefault("title", "申請表名稱")
    field_labels.setdefault("reason", "申請事項說明")
    return {
        **app, "fields": {k: v for k, v in app["fields"].items() if not k.startswith("_")}, "files": files,
        "field_labels": field_labels,
        "is_upload": app.get("form_code") == UPLOAD_FORM_CODE,
        "route_keys": [s.get("key") for s in stages[1:-1]],
        "steps": steps, "summary": summary, "stamp_count": len(stamps),
        "original_pdf": bool(pdf_stamp.form_file(app)),
        "stamped_pdf_url": f"/api/applications/{app['id']}/stamped.pdf"
            if status == STATUS_DONE and stamps and pdf_stamp.form_file(app) else None,
        "signed_url": f"/applications/{app['id']}/signed",
        "next_stage": stages[current + 1]["name"] if status == STATUS_RUNNING and current + 1 < len(stages) else None,
        "progress_percent": 100 if status == STATUS_DONE else round(min(current, total) / total * 100),
        "student_name": (student or {}).get("full_name", ""), "class_name": (student or {}).get("class_name", ""),
        "can_withdraw": status == STATUS_RUNNING and session.get("role") == "學生",
        "can_review": can_review(app, (student or {}).get("class_name")),
        # 目前這一關是科主任關卡、主任沒有帳號 → 由科辦代為送簽 (LINE「我的申請」用來寫「由科辦代為送簽」)
        "current_by_office": status == STATUS_RUNNING and current < len(stages) and _chair_by_office(app, stages[current]),
        "finished_at": finished_at, "keep_until": keep_until.isoformat() if keep_until else None,
        "keep_days_left": (keep_until - datetime.now().date()).days if keep_until else None,
        "thread": _thread_flags(app["id"]),
    }


def _thread_flags(app_id):
    import interaction
    return interaction.thread_flags("application", app_id)


# ---------- 保存期限：完成 (或退回、撤回) 後保留三個月 ----------

def _add_months(d, months):
    y, m = divmod(d.month - 1 + months, 12)
    year, month = d.year + y, m + 1
    last_day = calendar.monthrange(year, month)[1]
    return d.replace(year=year, month=month, day=min(d.day, last_day))


def retention(app):
    """(結束時間, 保存到哪天)；審核中的申請還沒開始算，回傳 (None, None)"""
    if app["status"] == STATUS_RUNNING or not app["history"]:
        return None, None
    finished_at = app["history"][-1]["at"]
    try:
        finished = datetime.strptime(finished_at[:10], "%Y-%m-%d").date()
    except ValueError:
        return finished_at, None
    return finished_at, _add_months(finished, RETAIN_MONTHS)


def is_past_retention(app):
    _, keep_until = retention(app)
    return bool(keep_until) and keep_until < datetime.now().date()


def _retention_error():
    return _error(f"這張申請已超過 {RETAIN_MONTHS} 個月保存期限，資料不再提供查看；需要證明請洽承辦單位", 410)


PURGE_EVERY_SECONDS = 6 * 3600  # 多久清一次過期的上傳檔
_last_purge = [0.0]


def purge_expired_uploads():
    """超過保存期限的申請：把學生上傳的檔案 (申請表、證件照、附件) 從硬碟刪掉，個資不再留著。
    申請紀錄本身保留 (畫面本來就不給看)；回傳刪了幾個檔"""
    removed = 0
    for app in load_applications():
        if not is_past_retention(app):
            continue
        for f in app["fields"].get("_files") or []:
            path = safe_join(deps.upload_dir, str(f.get("stored") or ""))
            if not path or not os.path.isfile(path):
                continue
            try:
                os.remove(path)
                removed += 1
            except OSError:
                logger.warning("刪除過期上傳檔失敗：%s", path, exc_info=True)
    return removed


def maybe_purge_expired_uploads():
    """有人打開申請清單時順便清 (每 PURGE_EVERY_SECONDS 最多一次)，不用另外排程"""
    now = time.time()
    if now - _last_purge[0] < PURGE_EVERY_SECONDS:
        return
    _last_purge[0] = now
    try:
        removed = purge_expired_uploads()
        if removed:
            logger.info("已刪除 %d 個超過保存期限的申請上傳檔", removed)
    except Exception:
        logger.warning("清除過期申請上傳檔失敗", exc_info=True)


# ---------- 學生：送出、查看、撤回 ----------

def _find_item(item_id):
    if int(item_id) == 0:
        found = next((c for c in deps.load_checklists() if int(c.get("item_id", -1)) == 0), None)
        if found:
            return found
        return {
            "item_id": 0, "category_id": None, "category_name": "通用申辦",
            "business_name": "自行上傳之申請表件", "form_download_url": "#upload",
            "required_docs": "自行上傳之申請表及相關附件", "steps": ["上傳檔案", "線上送出", "審核"],
        }
    return next((c for c in deps.load_checklists() if int(c["item_id"]) == item_id), None)


@bp.route("/api/applications/form/<int:item_id>", methods=["GET"])
def application_form(item_id):
    """線上申請要填的欄位、簽核關卡 (欄位 example 當提示)"""
    item = _find_item(item_id)
    if not item:
        return _error("找不到該申辦項目", 404)
    code, tpl = template_for_item(item)
    student = deps.load_student(session["student_id"]) if session.get("role") == "學生" and session.get("student_id") else None
    return jsonify({
        "status": "success", "item_id": item_id, "business_name": item["business_name"], "form_code": code,
        "title": tpl["title"], "office": tpl["office"], "intro": tpl["intro"], "attachments": tpl["attachments"],
        "common_fields": fresh_fields(COMMON_FIELDS), "fields": fresh_fields(tpl["fields"]), "stages": stages_for(tpl),
        "prefill": {k: (student or {}).get(k, "") for k in ("student_id", "full_name", "class_name")},
        "form_url": f"/forms/{code}" if code else None,
    }), 200


@bp.route("/api/applications/mine", methods=["GET"])
def my_applications():
    """學生本人 (或綁定的家長) 的所有線上申請與每一關進度"""
    if session.get("role") not in ("學生", "家長") or not session.get("student_id"):
        return jsonify({"status": "success", "requires_login": True, "data": []}), 200
    maybe_purge_expired_uploads()
    student_id = session["student_id"]
    student = deps.load_student(student_id)
    apps = [describe(a, student) for a in load_applications([student_id]) if not is_past_retention(a)]
    # 審核中、被退回的排前面
    order = {STATUS_REJECTED: 0, STATUS_RUNNING: 1, STATUS_DONE: 2, STATUS_WITHDRAWN: 3}
    apps.sort(key=lambda a: order.get(a["status"], 9))
    return jsonify({"status": "success", "requires_login": False, "data": apps}), 200


@bp.route("/api/applications", methods=["POST"])
def submit_application():
    if "username" not in session:
        return _error("請先登入學生帳號", 401)
    if session.get("role") != "學生" or not session.get("student_id"):
        return _error("線上申請僅限學生本人送出", 403)
    student_id = session["student_id"]
    data = request.get_json(silent=True) or {}
    form_code_req = str(data.get("form_code", "")).strip().lower()
    raw_item_id = data.get("item_id")
    if raw_item_id is None and form_code_req == "upload":
        item_id = 0
    else:
        try:
            item_id = int(raw_item_id)
        except (TypeError, ValueError):
            return _error("請選擇申辦項目")

    if form_code_req == "upload" or item_id == 0:
        item_id = 0
        item = _find_item(0)
        code = "upload"
        tpl = FORMS["upload"]
    else:
        item = _find_item(item_id)
        if not item:
            return _error("找不到該申辦項目", 404)
        code, tpl = template_for_item(item)

    given = data.get("fields")
    given = given if isinstance(given, dict) else {}
    fields, missing = {}, []
    for f in [c for c in COMMON_FIELDS if not c.get("auto")] + tpl["fields"]:
        value = str(given.get(f["key"]) or "").strip()
        if len(value) > FIELD_MAX:
            return _error(f"「{f['label']}」最多 {FIELD_MAX} 字")
        if not value and not f.get("optional"):
            missing.append(f["label"])
        if value:
            fields[f["key"]] = value

    # 表單沒定義的欄位 (例：附檔網址、檔名) 也收，但有上限：底線開頭是系統內部欄位 (例 _files 上傳檔清單)，學生不能自己帶；
    # 只收文字 / 數字，個數、名稱長度、內容長度都有限制，避免塞爆資料庫
    extra = 0
    for k, v in given.items():
        k = str(k)
        if k in fields or k.startswith("_") or not isinstance(v, (str, int, float, bool)):
            continue
        if len(k) > EXTRA_KEY_MAX:
            return _error("欄位名稱太長")
        if isinstance(v, str):
            v = v.strip()
            if len(v) > FIELD_MAX:
                return _error(f"「{k}」最多 {FIELD_MAX} 字")
            if not v:
                continue
        extra += 1
        if extra > EXTRA_FIELDS_MAX:
            return _error(f"額外欄位最多 {EXTRA_FIELDS_MAX} 個")
        fields[k] = v

    if missing:
        return _error(f"還沒填：{'、'.join(missing)}")
    invalid = validate_fields(tpl, fields)
    if invalid:
        return _error(invalid)
    if not tpl.get("repeatable") and any(a["item_id"] == item_id and a["status"] == STATUS_RUNNING for a in load_applications([student_id])):
        return _error("這個項目已經有一張審核中的申請，請等結果出來或先撤回", 409)

    stages = stages_for(tpl)
    if homeroom_missing(student_id, stages):
        return _error(NO_HOMEROOM_MESSAGE)
    business_name = str(data.get("business_name") or item["business_name"]).strip()
    app_id = insert_application(student_id, item_id, code, business_name, fields, stages)
    _drop_draft(student_id, item_id)  # 送出了，暫存就不用留
    app = get_application(app_id)
    return jsonify({"status": "success", "message": f"已線上送出，下一關：{stages[1]['name']}",
                    "data": describe(app, deps.load_student(student_id))}), 201


# ---------- 暫存：文件還沒備齊時先存起來，下次 (換台電腦也可以) 再進來繼續填 ----------
# 存在 campus_store.json 的 application_drafts：{學號: {項目編號: {fields, business_name, saved_at}}}；送出後自動刪掉

DRAFT_MAX_FIELDS = 40


def _drafts(student_id):
    from campus.common import store
    return store.section("application_drafts", dict).setdefault(student_id, {})


def _drop_draft(student_id, item_id):
    from campus.common import store
    with store.lock:
        if _drafts(student_id).pop(str(item_id), None) is not None:
            store.save()


def _draft_student():
    if session.get("role") != "學生" or not session.get("student_id"):
        return None
    return session["student_id"]


@bp.route("/api/applications/drafts", methods=["GET"])
def list_drafts():
    student_id = _draft_student()
    if not student_id:
        return jsonify({"status": "success", "data": []}), 200
    items = [{"item_id": int(k), **v} for k, v in _drafts(student_id).items()]
    items.sort(key=lambda d: d["saved_at"], reverse=True)
    return jsonify({"status": "success", "data": items}), 200


@bp.route("/api/applications/drafts/<int:item_id>", methods=["GET", "PUT", "DELETE"])
def draft(item_id):
    from campus.common import store
    student_id = _draft_student()
    if not student_id:
        return _error("暫存僅限學生本人使用", 403)
    if request.method == "GET":
        return jsonify({"status": "success", "data": _drafts(student_id).get(str(item_id))}), 200
    if request.method == "DELETE":
        _drop_draft(student_id, item_id)
        return jsonify({"status": "success", "message": "已刪除暫存"}), 200
    item = _find_item(item_id)
    if not item:
        return _error("找不到該申辦項目", 404)
    given = (request.get_json(silent=True) or {}).get("fields")
    if not isinstance(given, dict):
        return _error("暫存內容格式錯誤")
    fields = {str(k)[:50]: str(v)[:FIELD_MAX] for k, v in list(given.items())[:DRAFT_MAX_FIELDS]
              if isinstance(v, (str, int, float)) and str(v).strip()}
    if not fields:
        return _error("還沒有填任何內容，不需要暫存")
    saved_at = _now()
    with store.lock:
        _drafts(student_id)[str(item_id)] = {"fields": fields, "business_name": item["business_name"], "saved_at": saved_at}
        store.save()
    return jsonify({"status": "success", "message": f"已暫存（{saved_at[:16]}），下次打開這張申請會自動帶入", "saved_at": saved_at}), 200


NO_HOMEROOM_MESSAGE = "你的班級還沒設定班導，請洽科辦"


def is_homeroom_stage(stage):
    """導師關卡 (「指導老師」不算)"""
    name = str(stage.get("name") or "")
    return stage.get("role") == "老師" and "導師" in name.replace("指導老師", "")


def homeroom_missing(student_id, stages):
    """12/24：申請有導師關卡、學生的班級卻沒設定班導 → 送出就擋下 (不然那一關沒有人能簽，會一直卡住)。
    回傳錯誤訊息；有班導或沒有導師關卡回 None"""
    lookup = getattr(deps, "class_advisor", None)
    if not lookup or not any(is_homeroom_stage(st) for st in stages):
        return None
    class_name = (deps.load_student(student_id) or {}).get("class_name")
    return None if class_name and lookup(class_name) else NO_HOMEROOM_MESSAGE


def insert_application(student_id, item_id, code, business_name, fields, stages):
    """寫進 online_applications (MySQL 離線時寫進 DEMO_APPLICATIONS)，回傳申請編號"""
    now = _now()
    history = [{"stage": 0, "action": "送出", "by": session.get("full_name", ""), "note": "", "at": now}]
    result = deps.db_execute(
        "INSERT INTO online_applications (student_id, item_id, form_code, business_name, fields_json, stages_json, "
        "current_stage, status, history_json, submitted_at) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, NOW())",
        (student_id, item_id, code, business_name, json.dumps(fields, ensure_ascii=False),
         json.dumps(stages, ensure_ascii=False), 1, STATUS_RUNNING, json.dumps(history, ensure_ascii=False)))
    if result is not None:
        app_id = result["lastrowid"]
    else:
        app_id = max((a["id"] for a in DEMO_APPLICATIONS), default=0) + 1
        DEMO_APPLICATIONS.append({"id": app_id, "student_id": student_id, "item_id": item_id, "form_code": code,
                                  "business_name": business_name, "fields": fields, "stages": stages,
                                  "current_stage": 1, "status": STATUS_RUNNING, "history": history,
                                  "submitted_at": now, "updated_at": now})
    deps.write_audit_log("online_applications", app_id, "新增", after={"item_id": item_id, "form_code": code, "status": STATUS_RUNNING})
    _notify_submitted(app_id)
    return app_id


# ---------- ①互動服務：留言串、通知 (interaction 套件) ----------

def stage_targets(app, stage_index, class_name=None):
    """這一關由誰審 → 通知對象：導師／任課老師關卡通知該班導師，處室關卡通知行政人員"""
    if not 0 < stage_index < len(app["stages"]) - 1:
        return []
    role = app["stages"][stage_index].get("role")
    if role == "老師":
        named = named_signer(app, app["stages"][stage_index])
        username = named and getattr(deps, "teacher_username", None) and deps.teacher_username(named)
        if username:  # 任課教師、科主任關卡：通知被指定的那位老師
            return [{"user": f"user:{username}"}]
        if _chair_by_office(app, app["stages"][stage_index]):  # 科主任沒有帳號：通知科辦代為送簽
            return [{"role": "行政人員"}]
        if class_name is None:
            class_name = (deps.load_student(app["student_id"]) or {}).get("class_name")
        return [{"role": "老師", "class": class_name}] if class_name else []
    return [{"role": "行政人員"}] if role in ("行政人員", "教職員") else []


def _office_of(app):
    tpl = FORMS.get(app.get("form_code") or "") or {}
    offices = [st["name"] for st in app["stages"][1:-1] if st.get("role") in ("行政人員", "教職員")]
    return tpl.get("office") if tpl.get("office") and tpl.get("office") != "各承辦單位" else (offices[0] if offices else "導師／科辦")


def _thread_info(app_id):
    app = get_application(app_id)
    if not app:
        return None
    student = deps.load_student(app["student_id"]) or {}
    reviewers = []
    for i in range(1, len(app["stages"]) - 1):
        for t in stage_targets(app, i, student.get("class_name")):
            if t not in reviewers:
                reviewers.append(t)
    return {"student_id": app["student_id"], "title": app["business_name"], "status": app["status"],
            "finished": app["status"] in (STATUS_DONE, STATUS_REJECTED), "reviewers": reviewers,
            "link": {"tab": "tab-checklist", "scrollTo": f"online-app-{app['id']}"}, "type": app["business_name"],
            "office": _office_of(app), "class": student.get("class_name") or ""}


def _notify_submitted(app_id):
    import interaction
    app = get_application(app_id)
    if not app:
        return
    link = {"tab": "tab-checklist", "scrollTo": f"online-app-{app_id}"}
    interaction.push([interaction.student_target(app["student_id"])], "application", f"已送出：{app['business_name']}",
                     f"下一關：{app['stages'][1]['name']}", link, f"application:{app_id}", actor="system")
    interaction.push(stage_targets(app, 1), "application", f"新申請待審：{app['business_name']}",
                     f"申請編號 #{app_id}", {"tab": "tab-checklist"}, f"application:{app_id}")
    _notify_homeroom_submitted(app)


def _notify_homeroom_submitted(app):
    """12/28：專題、實習表單簽核不經過老師 → 送出時提醒導師班老師「已繳交」(只是告知，不用簽)；
    導師可以在首頁「線上申辦審核」選「全部」看到內容 (can_view 本來就允許導師班老師)"""
    import interaction
    code = app.get("form_code") or ""
    tpl = (UPLOAD_TYPE_BY_KEY.get(str((app.get("fields") or {}).get("type") or "")) if code == UPLOAD_FORM_CODE
           else FORMS.get(code)) or {}
    if not tpl.get("homeroom_notice"):
        return
    student = deps.load_student(app["student_id"]) or {}
    cls = student.get("class_name")
    if not cls:
        return
    who = student.get("full_name") or app["student_id"]
    project = str((app.get("fields") or {}).get("project") or "").strip()
    title = (f"導師班 {who} 這組已經繳交：{app['business_name']}" if project
             else f"導師班 {who} 已經繳交：{app['business_name']}")
    body = (f"專題：{project}。" if project else "") + "不用你簽核，已直接送到下一關；可以在首頁「線上申辦審核」選「全部」看內容"
    interaction.push([{"role": "老師", "class": cls}], "application", title, body,
                     {"tab": "tab-home", "scrollTo": "homeAppReview"}, f"application:{app['id']}")


# ---------- 學生：上傳自己的申請表，選申請種類，關卡由系統排好 ----------

@bp.route("/api/applications/upload-options", methods=["GET"])
def upload_options():
    """上傳申請表時可以選的申請種類 (各自帶好簽章關卡) 與檔案限制"""
    types = [{"key": t["key"], "name": t["name"], "stages": [ROUTE_BY_KEY[k] for k in t["route"]],
              "form_url": f"/forms/{upload_form_code(t['key'])}",
              "photos": t.get("photos", []),
              # 證件照有自己的上傳欄，不重複列在「其他附件」的提示裡
              "attachments": [a for a in UPLOAD_FORM_FIELDS.get(t["key"], ([], []))[1]
                              if not any(a.startswith(p) for p in t.get("photos", []))]}
             for t in UPLOAD_TYPES]
    return jsonify({"status": "success", "types": types,
                    "limits": {"max_mb": UPLOAD_MAX_FILE_MB, "max_files": UPLOAD_MAX_FILES,
                               "max_total_mb": UPLOAD_MAX_TOTAL_MB, "types": "PDF、JPG、PNG",
                               "slots": {k: {"label": s["label"], "types": s["types"],
                                             "accept": ",".join("." + e for e in s["exts"])}
                                         for k, s in UPLOAD_SLOTS.items()}}}), 200


def _check_one_file(f, slot):
    """回傳 (錯誤訊息, None) 或 (None, (檔名, 副檔名, 內容))；副檔名與檔頭都要符合這一格收的格式"""
    name = os.path.basename(f.filename)
    ext = name.rsplit(".", 1)[-1].lower() if "." in name else ""
    rule = UPLOAD_SLOTS[slot]
    if ext not in rule["exts"]:
        if slot == "form" and ext in UPLOAD_SIGNATURES:
            return (f"「{name}」是照片，申請表只收 PDF。請用手機「掃描文件」把填好的申請表存成 PDF 再上傳"
                    "（iPhone：檔案 App → 掃描文件；Android：Google 雲端硬碟 → 掃描）"), None
        if slot == "photo" and ext == "pdf":
            return f"「{name}」是 PDF，證件照請上傳 JPG 或 PNG 照片檔", None
        return f"「{name}」格式不支援，{rule['label']}只能上傳 {rule['types']}", None
    data = f.read()
    if not data:
        return f"「{name}」是空檔案", None
    if len(data) > UPLOAD_MAX_FILE_MB * 1024 * 1024:
        return f"「{name}」超過 {UPLOAD_MAX_FILE_MB} MB（目前 {len(data) / 1024 / 1024:.1f} MB），請壓縮後再上傳", None
    if not data.startswith(UPLOAD_SIGNATURES[ext]):
        return f"「{name}」內容不是真的 {ext.upper()} 檔，請重新存檔後再上傳", None
    return None, (name, ext, data)


def check_upload_files(form_files, photo_files=(), attachment_files=(), photos_needed=()):
    """依三格分別檢查。回傳 (錯誤訊息, None) 或 (None, [(格, 標籤, 檔名, 副檔名, 內容), ...])"""
    form_files = [f for f in form_files if f and f.filename]
    photo_files = [f for f in photo_files if f and f.filename]
    attachment_files = [f for f in attachment_files if f and f.filename]
    if not form_files:
        return "請上傳填好的申請表 (PDF)", None
    if len(form_files) > 1:
        return "申請表只能上傳 1 個 PDF；其他文件請放在「其他附件」", None
    if photos_needed and len(photo_files) < len(photos_needed):
        return f"這項申請要附「{'、'.join(photos_needed)}」，請在照片欄上傳 JPG 或 PNG", None
    if not photos_needed and photo_files:
        return "這項申請不用附證件照，其他文件請放在「其他附件」", None
    if len(photo_files) > len(photos_needed):
        return f"照片只要 {len(photos_needed)} 張（{'、'.join(photos_needed)}）", None
    if len(attachment_files) > UPLOAD_MAX_FILES:
        return f"其他附件最多 {UPLOAD_MAX_FILES} 個", None
    jobs = [("form", "申請表", f) for f in form_files] + \
           [("photo", label, f) for label, f in zip(photos_needed, photo_files)] + \
           [("attachment", "附件", f) for f in attachment_files]
    checked = []
    for slot, label, f in jobs:
        message, item = _check_one_file(f, slot)
        if message:
            return message, None
        checked.append((slot, label, *item))
    if sum(len(c[-1]) for c in checked) > UPLOAD_MAX_TOTAL_MB * 1024 * 1024:
        return f"檔案合計超過 {UPLOAD_MAX_TOTAL_MB} MB，請壓縮後再上傳", None
    return None, checked


@bp.route("/api/applications/upload", methods=["POST"])
def submit_upload():
    if "username" not in session:
        return _error("請先登入學生帳號", 401)
    if session.get("role") != "學生" or not session.get("student_id"):
        return _error("上傳申請表僅限學生本人", 403)
    student_id = session["student_id"]
    form = request.form
    kind = UPLOAD_TYPE_BY_KEY.get(str(form.get("type") or "").strip())
    reason = str(form.get("reason") or "").strip()
    phone = str(form.get("phone") or "").strip()
    if not kind:
        return _error("請從下拉選單選要申請的項目")
    title = kind["name"]
    if not phone:
        return _error("請填聯絡電話，處室有問題才找得到你")
    if len(reason) > FIELD_MAX or len(phone) > 30:
        return _error(f"說明最多 {FIELD_MAX} 字")
    route = kind["route"]  # 簽章關卡由申請種類決定，學生不能自己改
    if homeroom_missing(student_id, [ROUTE_BY_KEY[k] for k in route]):  # 檔案還沒存就先擋
        return _error(NO_HOMEROOM_MESSAGE)
    files = request.files
    form_files = files.getlist("form")
    attachment_files = files.getlist("attachments")
    if not form_files and files.getlist("files"):
        # 舊版頁面 (瀏覽器快取) 只有一格 files：第一個當申請表，其餘當附件，一樣要過申請表只收 PDF 的檢查
        legacy = files.getlist("files")
        form_files, attachment_files = legacy[:1], legacy[1:] + attachment_files
    # 證件照、附件可以先在預覽畫面確認過遮蔽範圍 (secure_docs)，這裡只帶文件編號
    photo_docs, attach_docs, message = _secure_docs_from_form(form.get("secure_docs"))
    if message:
        return _error(message)
    photos_needed = kind.get("photos", [])
    if len(photo_docs) > len(photos_needed):
        return _error(f"照片只要 {len(photos_needed)} 張（{'、'.join(photos_needed)}）" if photos_needed
                      else "這項申請不用附證件照，其他文件請放在「其他附件」")
    message, checked = check_upload_files(form_files, files.getlist("photo"), attachment_files,
                                          photos_needed[len(photo_docs):])
    if message:
        return _error(message)
    if sum(1 for c in checked if c[0] == "attachment") + len(attach_docs) > UPLOAD_MAX_FILES:
        return _error(f"其他附件最多 {UPLOAD_MAX_FILES} 個")
    if sum(len(c[-1]) for c in checked) + sum(d["size"] for d in photo_docs + attach_docs) > UPLOAD_MAX_TOTAL_MB * 1024 * 1024:
        return _error(f"檔案合計超過 {UPLOAD_MAX_TOTAL_MB} MB，請壓縮後再上傳")

    os.makedirs(deps.upload_dir, exist_ok=True)
    import secure_docs
    saved = [{"name": d["name"], "size": d["size"], "sha256": d["sha256"], "slot": "photo", "label": label, "secure_doc": d["id"]}
             for label, d in zip(photos_needed, photo_docs)] + \
            [{"name": d["name"], "size": d["size"], "sha256": d["sha256"], "slot": "attachment", "label": "附件", "secure_doc": d["id"]}
             for d in attach_docs]
    for slot, label, name, ext, data in checked:
        if slot != "form":
            # 證件照、附件：原件加密，自動遮蔽個資 (沒經過預覽的舊頁面也一樣保護)
            try:
                doc = secure_docs.create_doc(session.get("username", ""), student_id, name, data, "application", confirm=True)
            except secure_docs.DocError as e:
                return _error(str(e))
            saved.append({"name": doc["name"], "size": doc["size"], "sha256": doc["sha256"], "slot": slot, "label": label,
                          "secure_doc": doc["id"]})
            continue
        stored = f"app_{secure_filename(student_id)}_{datetime.now():%Y%m%d%H%M%S}_{uuid.uuid4().hex[:8]}.{ext}"
        with open(os.path.join(deps.upload_dir, stored), "wb") as fh:
            fh.write(data)
        saved.append({"name": name, "stored": stored, "size": len(data), "sha256": hashlib.sha256(data).hexdigest(),
                      "slot": slot, "label": label})
    fields = {"title": title, "type": kind["key"], "reason": reason, "phone": phone, "_files": saved}
    stages = [{"name": "線上送出", "icon": "📤", "role": "學生"}] + \
             [dict(ROUTE_BY_KEY[k]) for k in route] + [{"name": "完成", "icon": "✅", "role": None}]
    # 申請表排第一個 (蓋章、下載都靠它的位置)，證件照、附件接在後面
    saved.sort(key=lambda f: {"form": 0, "photo": 1}.get(f["slot"], 2))
    fields["_files"] = saved
    app_id = insert_application(student_id, UPLOAD_ITEM_ID, UPLOAD_FORM_CODE, title, fields, stages)
    for f in saved:
        if f.get("secure_doc"):
            secure_docs.attach(f["secure_doc"], session.get("username", ""), "application", app_id)
    return jsonify({"status": "success", "message": f"已上傳並送出，下一關：{stages[1]['name']}",
                    "data": describe(get_application(app_id), deps.load_student(student_id))}), 201


def _secure_docs_from_form(raw):
    """form 欄位 secure_docs = JSON {"photo": [文件編號], "attachment": [文件編號]} → (證件照文件, 附件文件, 錯誤訊息)"""
    if not raw:
        return [], [], None
    import secure_docs
    try:
        data = json.loads(raw)
        ids = {k: [str(x) for x in (data.get(k) or [])][:UPLOAD_MAX_FILES + 2] for k in ("photo", "attachment")}
    except (ValueError, TypeError, AttributeError):
        return [], [], "附件資料格式錯誤，請重新選擇檔案"
    docs = {}
    for k, values in ids.items():
        docs[k] = []
        for doc_id in values:
            doc = secure_docs.usable_for(doc_id, session.get("username"))
            if not doc:
                return [], [], "有附件還沒確認遮蔽範圍，或已經用在別的申請，請重新選擇檔案"
            docs[k].append(doc)
    if len({d["id"] for d in docs["photo"] + docs["attachment"]}) != len(docs["photo"]) + len(docs["attachment"]):
        return [], [], "同一份文件不能重複附上"
    return docs["photo"], docs["attachment"], None


def _secure_flags(f):
    if not f.get("secure_doc"):
        return {}
    import secure_docs
    doc = secure_docs.get_doc(f["secure_doc"])
    return secure_docs.summary(doc) if doc else {}


def _reviewer_for(app_id):
    """負責審核這張申請的人：流程裡有導師／老師關卡 → 導師班老師；有處室關卡 → 行政人員"""
    app = get_application(app_id)
    if not app:
        return False
    roles = {st.get("role") for st in app["stages"][1:-1]}
    role = session.get("role")
    if role == "行政人員":
        return "行政人員" in roles or "教職員" in roles
    if role == "老師" and "老師" in roles:  # 導師班老師，或被指定簽任課教師／科主任關卡的老師
        student = deps.load_student(app["student_id"]) or {}
        return can_view(app, student.get("class_name") or None)
    return False


def _viewer_for(app_id):
    app = get_application(app_id)
    if not app:
        return False
    return can_view(app, (deps.load_student(app["student_id"]) or {}).get("class_name"))


LOW_INCOME_FORM_CODE = "low_income_waiver_form"
LOW_INCOME_ITEM_ID = 6


def item_id_for_form(code):
    """申辦清單裡用這張本站表單 (/forms/<code>) 的項目編號；沒有回 None (例：證照學分抵免提醒的「申請抵免」)"""
    for c in deps.load_checklists():
        if form_code_from_url(c.get("form_download_url")) == code:
            return int(c["item_id"])
    return None


def latest_application(student_id, item_id):
    """這位學生這個申辦項目最近一次的線上申請 (沒有回 None)；撤回的不算"""
    return next((a for a in load_applications([student_id])
                 if int(a.get("item_id") or -1) == int(item_id) and a.get("status") != STATUS_WITHDRAWN), None)


def _low_income_item_id():
    for c in deps.load_checklists():
        if form_code_from_url(c.get("form_download_url")) == LOW_INCOME_FORM_CODE:
            return int(c["item_id"])
    return LOW_INCOME_ITEM_ID


@bp.route("/api/applications/low-income/config", methods=["GET"])
def low_income_config():
    tpl = FORMS[LOW_INCOME_FORM_CODE]
    item_id = _low_income_item_id()
    role = session.get("role")
    student_id = session.get("student_id")
    student = deps.load_student(student_id) if (role in ("學生", "家長") and student_id) else None
    mine = []
    if role in ("學生", "家長") and student_id:
        mine = [describe(a, student) for a in load_applications([student_id])
                if a.get("form_code") == LOW_INCOME_FORM_CODE or a.get("item_id") == item_id]
    return jsonify({
        "status": "success",
        "item_id": item_id,
        "form_code": LOW_INCOME_FORM_CODE,
        "title": tpl["title"],
        "office": tpl["office"],
        "intro": tpl["intro"],
        "stages": stages_for(tpl),
        "attachments": tpl["attachments"],
        "notes": tpl["notes"],
        "official_url": "https://www.ukn.edu.tw/?Lang=zh-tw",
        "printable_form_url": f"/forms/{LOW_INCOME_FORM_CODE}",
        "student": {
            "student_id": (student or {}).get("student_id", ""),
            "full_name": (student or {}).get("full_name", ""),
            "class_name": (student or {}).get("class_name", ""),
            "dept_name": (student or {}).get("dept_name", ""),
        } if student else None,
        "can_apply": role == "學生" and bool(student_id),
        "requires_login": "username" not in session or role not in ("學生", "家長"),
        "applications": mine,
    }), 200


@bp.route("/api/applications/low-income", methods=["POST"])
def submit_low_income_application():
    """低收入戶學雜費減免暨免住宿線上申請：結構化表單欄位＋佐證證明上傳，寫入 student_applications 與老師/行政後台即時連動"""
    if "username" not in session:
        return _error("請先登入學生帳號", 401)
    if session.get("role") != "學生" or not session.get("student_id"):
        return _error("低收入戶線上申請僅限學生本人送出", 403)
    student_id = session["student_id"]
    item_id = _low_income_item_id()
    tpl = FORMS[LOW_INCOME_FORM_CODE]
    if homeroom_missing(student_id, stages_for(tpl)):  # 檔案還沒存就先擋
        return _error(NO_HOMEROOM_MESSAGE)

    if any((a.get("form_code") == LOW_INCOME_FORM_CODE or a.get("item_id") == item_id) and a["status"] == STATUS_RUNNING
           for a in load_applications([student_id])):
        return _error("你已有一張審核中的低收入戶減免申請，請等待審核結果或先撤回後再重送", 409)

    raw = request.form if request.form else (request.get_json(silent=True) or {})
    fields, missing = {}, []
    for f in [c for c in COMMON_FIELDS if not c.get("auto")] + tpl["fields"]:
        value = str(raw.get(f["key"]) or "").strip()
        if len(value) > FIELD_MAX:
            return _error(f"「{f['label']}」最多 {FIELD_MAX} 字")
        if not value and not f.get("optional"):
            missing.append(f["label"])
        if value:
            fields[f["key"]] = value
    if missing:
        return _error(f"請先填寫必填欄位：{'、'.join(missing)}")

    # 佐證文件上傳（低收入戶證明書、三個月內戶籍謄本／戶口名簿為必附；免住宿切結書／其他附件選附）
    cert_files = [f for f in request.files.getlist("low_income_cert") if f and f.filename]
    household_files = [f for f in request.files.getlist("household_doc") if f and f.filename]
    dorm_files = [f for f in request.files.getlist("dorm_waiver_doc") if f and f.filename]
    extra_files = [f for f in request.files.getlist("extra_files") if f and f.filename]
    if not cert_files:
        return _error("請上傳有效期限內之「低收入戶證明書」（PDF 或照片）")
    if not household_files:
        return _error("請上傳三個月內之「新式戶口名簿或全戶戶籍謄本」（PDF 或照片）")

    jobs = (
        [("attachment", "低收入戶證明書", f) for f in cert_files[:2]] +
        [("attachment", "戶口名簿／戶籍謄本", f) for f in household_files[:2]] +
        [("attachment", "免住宿切結書", f) for f in dorm_files[:2]] +
        [("attachment", "補充佐證", f) for f in extra_files[:3]]
    )
    checked = []
    for slot, label, f in jobs:
        msg, item = _check_one_file(f, slot)
        if msg:
            return _error(msg)
        checked.append((slot, label, *item))
    if sum(len(c[-1]) for c in checked) > UPLOAD_MAX_TOTAL_MB * 1024 * 1024:
        return _error(f"上傳檔案合計超過 {UPLOAD_MAX_TOTAL_MB} MB，請壓縮後再上傳")

    # 證明書、戶籍謄本都有個資：原件加密，自動遮蔽 (審核流程一律看遮蔽版，要看原件得填原因＋驗證碼)
    msg, saved = _save_secure(checked, student_id)
    if msg:
        return _error(msg)
    fields["_files"] = saved

    stages = stages_for(tpl)
    business_name = f"低收入戶學雜費減免申請（{fields.get('semester', '')}）".strip()
    app_id = insert_application(student_id, item_id, LOW_INCOME_FORM_CODE, business_name, fields, stages)
    _attach_secure(saved, app_id)
    _drop_draft(student_id, item_id)
    app = get_application(app_id)
    return jsonify({
        "status": "success",
        "message": f"低收入戶線上申請已送出（編號 #{app_id}），下一關：{stages[1]['name']}",
        "data": describe(app, deps.load_student(student_id)),
    }), 201


def _save_secure(checked, student_id):
    """[(格, 標籤, 檔名, 副檔名, 內容)] → secure_docs 文件 (原件加密＋自動遮蔽)；任一份失敗就全部刪掉。回傳 (錯誤訊息, 檔案清單)"""
    import secure_docs
    saved = []
    for slot, label, name, ext, data in checked:
        try:
            doc = secure_docs.create_doc(session.get("username", ""), student_id, name, data, "application", confirm=True)
        except secure_docs.DocError as e:
            for f in saved:
                secure_docs.delete_doc(f["secure_doc"])
            return str(e), None
        saved.append({"name": doc["name"], "size": doc["size"], "sha256": doc["sha256"], "slot": slot, "label": label,
                      "secure_doc": doc["id"]})
    return None, saved


def _attach_secure(saved, app_id):
    import secure_docs
    for f in saved:
        secure_docs.attach(f["secure_doc"], session.get("username", ""), "application", app_id)


# ---------- 就學貸款申請 (對保單、撥款通知書線上繳交；比照低收入戶線上申請) ----------

STUDENT_LOAN_FORM_CODE = "student_loan_form"
STUDENT_LOAN_ITEM_ID = 9002  # 申辦清單沒有這一項時用的編號 (online_applications.item_id 沒有外鍵；用表單代碼分辨)
LOAN_SEMESTERS = ("115 學年度第 1 學期", "115 學年度第 2 學期", "116 學年度第 1 學期")
LOAN_BANKS = ("臺北富邦銀行", "臺灣銀行", "高雄銀行")  # 學校指定台北富邦 (12/22 學務處查證)，其他兩家保留給已在辦的人
LOAN_ITEMS = ("學雜費", "住宿費", "書籍費", "生活費", "實習費", "電腦及網路使用費", "學生團體保險費", "海外研修費")
LOAN_INCOME_LEVELS = ("120 萬元以下（全額補貼利息）", "120～148 萬元（半額補貼利息）", "超過 148 萬元，家中 2 位以上子女就讀高中以上（不補貼利息）")
LOAN_RELATIONS = ("父親", "母親", "監護人", "配偶", "其他法定代理人")
LOAN_AMOUNT_MIN, LOAN_AMOUNT_MAX = 1000, 300000
PHONE_RE = re.compile(r"0\d{1,3}-?\d{3,4}-?\d{3,4}")


def _student_loan_item_id():
    for c in deps.load_checklists():
        if form_code_from_url(c.get("form_download_url")) == STUDENT_LOAN_FORM_CODE:
            return int(c["item_id"])
    return STUDENT_LOAN_ITEM_ID


@bp.route("/api/applications/student-loan/config", methods=["GET"])
def student_loan_config():
    tpl = FORMS[STUDENT_LOAN_FORM_CODE]
    role = session.get("role")
    student_id = session.get("student_id")
    student = deps.load_student(student_id) if (role in ("學生", "家長") and student_id) else None
    mine = [describe(a, student) for a in load_applications([student_id]) if a.get("form_code") == STUDENT_LOAN_FORM_CODE] \
        if role in ("學生", "家長") and student_id else []
    return jsonify({
        "status": "success", "form_code": STUDENT_LOAN_FORM_CODE, "title": tpl["title"], "office": tpl["office"],
        "intro": tpl["intro"], "stages": stages_for(tpl), "attachments": tpl["attachments"], "notes": tpl["notes"],
        "official_url": "https://ukn05.ukn.edu.tw/p/412-1003-858.php?Lang=zh-tw", "phone": tpl.get("phone", ""), "flow": tpl.get("flow", []),
        "printable_form_url": f"/forms/{STUDENT_LOAN_FORM_CODE}",
        "options": {"semesters": LOAN_SEMESTERS, "banks": LOAN_BANKS, "items": LOAN_ITEMS, "income_levels": LOAN_INCOME_LEVELS,
                    "relations": LOAN_RELATIONS, "amount_min": LOAN_AMOUNT_MIN, "amount_max": LOAN_AMOUNT_MAX},
        "student": {k: (student or {}).get(k, "") for k in ("student_id", "full_name", "class_name", "dept_name")} if student else None,
        "can_apply": role == "學生" and bool(student_id),
        "requires_login": "username" not in session or role not in ("學生", "家長"),
        "applications": mine,
    }), 200


def _loan_fields(raw):
    """就學貸款表單欄位防呆：選項要在清單裡、金額是整數且在範圍內、電話格式。回傳 (錯誤訊息, 欄位)"""
    def val(k):
        v = raw.get(k)
        return re.sub(r"\s+", " ", str(v)).strip() if v is not None else ""
    f = {k: val(k) for k in ("semester", "loan_bank", "income_level", "guardian_name", "guardian_relation", "phone",
                             "guardian_phone", "note")}
    if f["semester"] not in LOAN_SEMESTERS:
        return "請選擇申請學年度 / 學期", None
    if f["loan_bank"] not in LOAN_BANKS:
        return "請選擇承貸銀行（臺灣銀行、高雄銀行、臺北富邦銀行）", None
    amount = val("loan_amount").replace(",", "").replace("，", "")
    if not amount.isdigit():
        return "貸款金額請填整數數字，例如 45000", None
    if not LOAN_AMOUNT_MIN <= int(amount) <= LOAN_AMOUNT_MAX:
        return f"貸款金額要在 {LOAN_AMOUNT_MIN:,}～{LOAN_AMOUNT_MAX:,} 元之間，請和對保單核對", None
    f["loan_amount"] = str(int(amount))
    items = raw.getlist("loan_items") if hasattr(raw, "getlist") else raw.get("loan_items") or []
    items = [items] if isinstance(items, str) else items
    items = [str(i).strip() for i in items if str(i).strip()]
    if not items:
        return "請至少勾選一個貸款項目", None
    if any(i not in LOAN_ITEMS for i in items) or len(set(items)) != len(items):
        return "貸款項目有不在清單裡的選項", None
    f["loan_items"] = "、".join(items)
    if f["income_level"] not in LOAN_INCOME_LEVELS:
        return "請選擇家庭年所得級距", None
    if not 2 <= len(f["guardian_name"]) <= 30:
        return "請填連帶保證人 / 家長姓名（2～30 字）", None
    if f["guardian_relation"] not in LOAN_RELATIONS:
        return "請選擇與申請人關係", None
    for key, label in (("phone", "學生聯絡電話"), ("guardian_phone", "家長聯絡電話")):
        if not PHONE_RE.fullmatch(f[key]):
            return f"{label}格式不對，例如 0912-345-678", None
    if len(f["note"]) > FIELD_MAX:
        return f"補充說明最多 {FIELD_MAX} 字", None
    if not f["note"]:
        f.pop("note")
    if str(raw.get("data_confirm") or "") not in ("1", "on", "true", "已確認"):
        return "請勾選「對保單金額、項目與本表相同」切結", None
    f["data_confirm"] = "已確認對保單金額、項目與本表相同"
    return None, f


@bp.route("/api/applications/student-loan", methods=["POST"])
def submit_student_loan_application():
    """就學貸款申請：表單欄位＋對保單、撥款通知書上傳 (走證件遮蔽)，寫入 online_applications，跟其他線上申請一樣逐關審核"""
    if "username" not in session:
        return _error("請先登入學生帳號", 401)
    if session.get("role") != "學生" or not session.get("student_id"):
        return _error("就學貸款申請僅限學生本人送出", 403)
    student_id = session["student_id"]
    if any(a.get("form_code") == STUDENT_LOAN_FORM_CODE and a["status"] == STATUS_RUNNING for a in load_applications([student_id])):
        return _error("你已有一張審核中的就學貸款申請，請等審核結果，或先撤回再重送", 409)
    if homeroom_missing(student_id, stages_for(FORMS[STUDENT_LOAN_FORM_CODE])):  # 檔案還沒存就先擋
        return _error(NO_HOMEROOM_MESSAGE)
    msg, fields = _loan_fields(request.form)
    if msg:
        return _error(msg)
    contract = [f for f in request.files.getlist("loan_contract") if f and f.filename]
    notice = [f for f in request.files.getlist("disbursement_notice") if f and f.filename]
    extra = [f for f in request.files.getlist("extra_files") if f and f.filename]
    if not contract:
        return _error("請上傳「就學貸款對保單（學校存執聯）」（PDF 或照片）")
    if not notice:
        return _error("請上傳「撥款通知書」（PDF 或照片）")
    if len(contract) > 2 or len(notice) > 2 or len(extra) > 2:
        return _error("每一格最多上傳 2 個檔案")
    jobs = ([("attachment", "就學貸款對保單", f) for f in contract] + [("attachment", "撥款通知書", f) for f in notice]
            + [("attachment", "補充佐證", f) for f in extra])
    checked = []
    for slot, label, f in jobs:
        err, item = _check_one_file(f, slot)
        if err:
            return _error(err)
        checked.append((slot, label, *item))
    if sum(len(c[-1]) for c in checked) > UPLOAD_MAX_TOTAL_MB * 1024 * 1024:
        return _error(f"上傳檔案合計超過 {UPLOAD_MAX_TOTAL_MB} MB，請壓縮後再上傳")
    # 對保單、撥款通知書有身分證字號、地址、帳號：原件加密＋自動遮蔽，審核看遮蔽版，看原件要填原因＋驗證碼＋浮水印
    err, saved = _save_secure(checked, student_id)
    if err:
        return _error(err)
    fields["_files"] = saved
    tpl = FORMS[STUDENT_LOAN_FORM_CODE]
    stages = stages_for(tpl)
    item_id = _student_loan_item_id()
    app_id = insert_application(student_id, item_id, STUDENT_LOAN_FORM_CODE, f"就學貸款申請（{fields['semester']}）", fields, stages)
    _attach_secure(saved, app_id)
    app = get_application(app_id)
    return jsonify({
        "status": "success",
        "message": f"就學貸款申請已送出（編號 #{app_id}），下一關：{stages[1]['name']}",
        "data": describe(app, deps.load_student(student_id)),
    }), 201


@bp.get("/api/applications/<int:app_id>/stamped.pdf")
def stamped_application_pdf(app_id):
    from flask import current_app
    if "username" not in session:
        return _error("請先登入系統", 401)
    app = get_application(app_id)
    if not app or not pdf_stamp.form_file(app):
        return _error("找不到申請表", 404)
    student = deps.load_student(app["student_id"]) or {}
    reviewing = can_review(app, student.get("class_name"))
    completed = app["status"] == STATUS_DONE and bool(stamps_of(app))
    owner = session.get("role") == "學生" and session.get("student_id") == app["student_id"]
    staff = session.get("role") in REVIEW_ROLES and can_view(app, student.get("class_name"))
    if not (reviewing or (completed and (owner or staff)) or
            (staff and stamps_of(app) and app["status"] == STATUS_RUNNING)):
        return _error("找不到申請表", 404)
    if is_past_retention(app):
        return _retention_error()
    page = request.args.get("page", type=int)
    try:
        if request.args.get("seal") and reviewing:
            response = make_response(pdf_stamp.seal_png(current_seal(), deps.seal_dir))
            response.mimetype = "image/png"
        else:
            import signing
            layers = list(stamps_of(app).values())
            if reviewing and signing.director():
                initial = signing.lookup("apps",app).get("initial")
                if initial:
                    layers.append({"seal":initial})
            saved = None
            final_code = layers[-1]["seal"].get("audit",{}).get("code") if layers else None
            if completed and final_code:
                saved = signing.database().execute("""SELECT c.pdf,l.file_hash_sha256 FROM approval_copies c
                    JOIN approval_audit_logs l ON l.revision=c.revision
                    WHERE c.document_id=? AND c.capability IS NOT NULL AND l.signature_code=?
                    ORDER BY l.id DESC LIMIT 1""",("apps-"+str(app_id),final_code)).fetchone()
                if not saved:
                    return _error("找不到核定檔，請聯絡承辦單位",409)
            if saved:
                import approval_security
                raw = saved[0]
                if approval_security.digest(raw)!=saved[1]:
                    return _error("核定檔指紋不符",409)
                from pypdf import PdfReader
                import io
                count = len(PdfReader(io.BytesIO(raw)).pages)
            else:
                raw, count = pdf_stamp.build(app, layers, deps)
            from flask import g
            g.approval_original = raw
            if page is not None:
                if not 1 <= page <= count:
                    return _error("頁碼錯誤", 400)
                response = make_response(pdf_stamp.preview(raw, page))
                response.mimetype = "image/png"
                response.headers["X-Page-Count"] = str(count)
            else:
                response = make_response(raw)
                response.mimetype = "application/pdf"
                response.headers["Content-Disposition"] = f'attachment; filename="application-{app_id}-signed.pdf"'
            deps.write_audit_log("approval", f"apps-{app_id}", "表單預覽" if page else "簽核檔下載",
                                 after={"account": session["username"], "page": page})
    except Exception:
        current_app.logger.exception("Cannot render application %s", app_id)
        return _error("無法產生簽核檔，請確認 PDF 未加密、檔案與印章可讀", 422)
    response.headers["Cache-Control"] = "private, no-store"
    return response


@bp.route("/api/applications/<int:app_id>/files/<int:index>", methods=["GET"])
def download_upload(app_id, index):
    """申請人本人、家長、導師班老師、處室可下載；別人的回 404"""
    if "username" not in session:
        return _error("請先登入系統", 401)
    if session.get("role") not in ("學生", "家長") + REVIEW_ROLES:
        return _error("你的身分無法查看申請表", 403)
    app = get_application(app_id)
    student = deps.load_student(app["student_id"]) if app else None
    files = (app or {}).get("fields", {}).get("_files") or []
    if not app or not can_view(app, (student or {}).get("class_name")) or not 0 <= index < len(files):
        return _error("找不到這個檔案", 404)
    if is_past_retention(app):
        return _retention_error()
    f = files[index]
    if f.get("secure_doc"):  # 證件照、附件一律給遮蔽版；要看原件走「查看原件」(授權 + 驗證碼)
        import secure_docs
        return secure_docs.redacted_response(f["secure_doc"], f["name"])
    if not os.path.isfile(os.path.join(deps.upload_dir, f["stored"])):
        return _error("檔案已不存在，請洽承辦單位", 404)
    return send_from_directory(deps.upload_dir, f["stored"], download_name=f["name"])


@bp.route("/api/applications/<int:app_id>/withdraw", methods=["POST"])
def withdraw_application(app_id):
    if "username" not in session:
        return _error("請先登入系統", 401)
    if session.get("role") != "學生":
        return _error("只有學生本人可以撤回", 403)
    app = get_application(app_id)
    if not app or app["student_id"] != session.get("student_id"):
        return _error("找不到這張申請", 404)
    if app["status"] != STATUS_RUNNING:
        return _error("只能撤回審核中的申請")
    history = app["history"] + [{"stage": app["current_stage"], "action": "撤回", "by": session.get("full_name", ""), "note": "", "at": _now()}]
    if not save_transition(app, app["current_stage"], STATUS_WITHDRAWN, history, app["current_stage"]):
        return _error("申請狀態剛剛有變動，請重新整理", 409)
    deps.write_audit_log("online_applications", app_id, "修改", before={"status": app["status"]}, after={"status": STATUS_WITHDRAWN})
    return jsonify({"status": "success", "message": "已撤回申請"}), 200


# ---------- 老師 / 處室：審核 ----------

@bp.route("/api/applications/review", methods=["GET"])
def review_list():
    """status=pending (預設，輪到我審的) 或 all；老師看得到導師班學生，以及指定要自己簽 (任課教師、科主任) 的申請"""
    role = session.get("role")
    if "username" not in session:
        return _error("請先登入系統", 401)
    if role not in SIGN_ROLES:
        return _error("權限不足，僅限老師與處室人員", 403)
    # 老師要讀全部再用 can_view 篩：任課教師、科主任關卡的學生不一定在自己導師班
    student_ids = ([session.get("student_id")] if session.get("student_id") else []) if role == "家長" else None
    maybe_purge_expired_uploads()
    students = {}
    result = []
    for app in load_applications(student_ids):
        if is_past_retention(app):
            continue
        if app["student_id"] not in students:
            students[app["student_id"]] = deps.load_student(app["student_id"]) or {}
        if role == "老師" and not can_view(app, students[app["student_id"]].get("class_name")):
            continue
        item = describe(app, students[app["student_id"]])
        if request.args.get("status", "pending") == "pending" and not item["can_review"]:
            continue
        result.append(item)
    return jsonify({"status": "success", "scope": session.get("advised_class") if role == "老師" else "全校", "data": result}), 200


@bp.route("/api/applications/<int:app_id>/review", methods=["POST"])
def review_application(app_id):
    if "username" not in session:
        return _error("請先登入系統", 401)
    if session.get("role") not in SIGN_ROLES:
        return _error("權限不足，僅限老師與處室人員", 403)
    app = get_application(app_id)
    student = deps.load_student(app["student_id"]) if app else None
    if not app or not can_review(app, (student or {}).get("class_name")):
        if (app and app["status"] == STATUS_RUNNING and session.get("role") in OFFICE_ADMIN_ROLES
                and app["stages"][app["current_stage"]].get("role") == "老師"):
            # 處室看得到這張，但目前是老師關卡：明確告訴他不能代簽 (不是找不到)
            return _error("目前這一關要由老師本人簽，處室不能代簽", 403)
        return _error("找不到這張申請，或目前這一關不是由你審核", 404)
    data = request.get_json(silent=True) or {}
    action = data.get("action")
    note = str(data.get("note") or "").strip()[:200]
    if action not in ("approve", "reject"):
        return _error("action 須為 approve 或 reject")
    if action == "reject" and not note:
        return _error("退回請寫原因，讓學生知道要怎麼補件")
    import interaction
    tag = interaction.classify_reason(note, data.get("tag")) if action == "reject" else None

    import signing
    response = signing.gate("apps", app, action == "approve", note)
    if response is not None:
        return response
    current = app["current_stage"]
    last_signer = len(app["stages"]) - 2
    if action == "approve":
        stage, status = (current + 1, STATUS_DONE if current >= last_signer else STATUS_RUNNING)
    else:
        stage, status = current, STATUS_REJECTED
    signer, at = session.get("full_name", "") or session.get("username", ""), _now()
    entry = {"stage": current, "action": "核准" if action == "approve" else "退回", "by": signer, "note": note, "at": at}
    if tag:
        entry["tag"] = tag  # 退件原因分類 (②統計前 5 名)
    if action == "approve":
        entry["stamp"] = make_stamp(app, current, signer, at)  # 核准才蓋章，退回不蓋
    if action == "approve" and data.get("stamp_position") and pdf_stamp.form_file(app):
        try:
            pdf_stamp.build(app, [*stamps_of(app).values(), entry["stamp"]], deps)
        except Exception:
            return _error("無法在原始 PDF 蓋章，請確認頁碼、文件與印章", 422)
    history = app["history"] + [entry]
    if not save_transition(app, stage, status, history, current):
        return _error("這一關剛剛已經有人處理過了，請重新整理", 409)
    deps.write_audit_log("online_applications", app_id, "修改",
                         before={"current_stage": current, "status": app["status"]}, after={"current_stage": stage, "status": status})
    notified = False
    if status in (STATUS_DONE, STATUS_REJECTED):
        notified = deps.notify_student(app["student_id"], f"【康寧大學】線上申辦「{app['business_name']}」{status}")
    _notify_reviewed(app, action, stage, status, note, tag, student)
    if status == STATUS_DONE:
        message = f"已蓋章（驗證碼 {entry['stamp']['code']}），各關都蓋完，整張申請完成"
    elif status == STATUS_REJECTED:
        message = "已退回"
    else:
        nxt = app["stages"][stage]
        message = f"已蓋章（驗證碼 {entry['stamp']['code']}），送交下一關「{nxt['name']}」，等待{reviewer_label(nxt)}審核"
    if notified:
        message += "，已通知學生"
    return jsonify({"status": "success", "message": message, "data": describe(get_application(app_id), student)}), 200


def _notify_reviewed(app, action, stage, status, note, tag, student):
    import interaction
    info = _thread_info(app["id"])
    link = info["link"]
    me = interaction.student_target(app["student_id"])
    if action == "reject":
        interaction.record_rejection("application", app["id"], info, note, tag)
        interaction.push([me], "application", f"被退件：{app['business_name']}", f"原因：{note}", link, f"application:{app['id']}")
    elif status == STATUS_DONE:
        interaction.push([me], "application", f"已核准：{app['business_name']}", "各關都蓋好章了，歡迎給這次申請一個評分", link,
                         f"application:{app['id']}")
    else:
        interaction.push([me], "application", f"{app['stages'][stage - 1]['name']}已核准：{app['business_name']}",
                         f"送交下一關「{app['stages'][stage]['name']}」", link, f"application:{app['id']}")
        interaction.push(stage_targets(app, stage, (student or {}).get("class_name")), "application",
                         f"新申請待審：{app['business_name']}", f"申請編號 #{app['id']}", {"tab": "tab-checklist"}, f"application:{app['id']}")


# ---------- 蓋好章的申請表與查驗 ----------

@bp.route("/applications/<int:app_id>/signed", methods=["GET"])
def signed_form(app_id):
    """填好的內容 + 每一關的電子章，可列印 / 存成 PDF"""
    if "username" not in session:
        return _error("請先登入系統", 401)
    if session.get("role") not in ("學生", "家長") + REVIEW_ROLES:
        return _error("你的身分無法查看申請表", 403)
    app = get_application(app_id)
    student = deps.load_student(app["student_id"]) if app else None
    if not app or not can_view(app, (student or {}).get("class_name")):
        return _error("找不到這張申請", 404)
    if is_past_retention(app):
        return _retention_error()
    if app["form_code"] == UPLOAD_FORM_CODE:
        tpl = {"title": app["fields"].get("title") or app["business_name"], "office": "", "fields": UPLOAD_FIELDS}
    else:
        tpl = FORMS.get(app["form_code"]) or {"title": app["business_name"], "office": "", "fields": GENERIC_FIELDS}
    known = {f["key"] for f in tpl["fields"]}
    fields = [(f["label"], app["fields"].get(f["key"], "")) for f in tpl["fields"]]
    fields += [(k, v) for k, v in app["fields"].items() if k not in known and k != "phone" and not k.startswith("_") and v]
    approved = {h["stage"]: h for h in app["history"] if h["action"] == "核准"}
    stamps = stamps_of(app)
    # 每顆章一個查驗 QR code：任何人用手機掃描就能打開公開查驗頁 (不用登入)
    verify_qrs = {i: {"url": _verify_url(st["code"]),
                      "img": "data:image/svg+xml;base64," + base64.b64encode(_qr_svg(_verify_url(st["code"]))).decode()}
                  for i, st in stamps.items() if st.get("code")}
    return render_template("application_signed.html", app=describe(app, student), tpl=tpl, fields=fields,
                           student=student or {}, stamps=stamps, approved=approved, verify_qrs=verify_qrs,
                           signers=list(enumerate(app["stages"]))[1:-1], name_seal=name_seal_svg)


@bp.route("/applications/<int:app_id>/seal/<int:stage>", methods=["GET"])
def stamp_seal_image(app_id, stage):
    """申請表上某一關蓋的印章圖 (上傳的印章圖才有；系統刻的章直接畫在頁面上)"""
    if "username" not in session:
        return _error("請先登入系統", 401)
    if session.get("role") not in ("學生", "家長") + REVIEW_ROLES:
        return _error("你的身分無法查看申請表", 403)
    app = get_application(app_id)
    student = deps.load_student(app["student_id"]) if app else None
    if not app or not can_view(app, (student or {}).get("class_name")):
        return _error("找不到這張申請", 404)
    if is_past_retention(app):
        return _retention_error()
    seal = (stamps_of(app).get(stage) or {}).get("seal") or {}
    path = seal_store().path_of(seal.get("file")) if seal.get("type") == "image" else None
    if not path:
        return _error("這一關沒有印章圖", 404)
    return send_from_directory(deps.seal_dir, os.path.basename(path))


STAMP_CODE_RE = re.compile(r"[0-9A-F]{12}")


def _apps_with_stamp_code(code):
    """公開查驗頁不用登入，不能每查一次就把全部申請讀出來：先在資料庫用驗證碼字串篩 (code 已確認只含 0-9A-F，LIKE 安全)"""
    rows = deps.fetch_db_rows("SELECT * FROM online_applications WHERE history_json LIKE %s", (f"%{code}%",))
    if rows is None:  # MySQL 離線：示範資料
        return [_row_to_app(a) for a in DEMO_APPLICATIONS]
    return [_row_to_app(r) for r in rows]


def lookup_stamp(code):
    """查驗電子章；只回傳遮蔽後的姓名，不回傳學號與申請內容"""
    code = (code or "").strip().upper()
    if not STAMP_CODE_RE.fullmatch(code):  # 驗證碼一定是 12 碼 0-9A-F，格式不對不用查資料庫
        return {"valid": False, "code": code, "message": "查無此驗證碼"}
    for app in _apps_with_stamp_code(code):
        for stage, stamp in stamps_of(app).items():
            if stamp.get("code") != code:
                continue
            if stamp_code(app, stage, stamp["by"], stamp["at"], stamp.get("seal")) != code:
                return {"valid": False, "code": code, "message": "申請內容在蓋章後被變更過，這個章已失效"}
            name = (deps.load_student(app["student_id"]) or {}).get("full_name") or ""
            masked = name[:1] + "○" * max(len(name) - 2, 0) + (name[-1:] if len(name) > 1 else "")
            return {"valid": True, "code": code, "business_name": app["business_name"], "stage": stamp["name"],
                    "by": stamp["by"], "at": stamp["at"], "student_name": masked}
    return {"valid": False, "code": code, "message": "查無此驗證碼"}


def _verify_url(code):
    from campus.meetings import share_base  # 有設 PUBLIC_SITE_URL (ngrok) 就用公開網址，手機掃了才打得開
    return f"{share_base()}/verify/stamp/{quote(code)}"


@bp.route("/api/applications/stamp/<code>", methods=["GET"])
def verify_stamp(code):
    """任何人拿到蓋章的申請表都能查"""
    return jsonify({"status": "success", **lookup_stamp(code)}), 200


@bp.route("/verify/stamp/<code>", methods=["GET"])
def verify_stamp_page(code):
    """申請表上的 QR code 打開的公開查驗頁 (不用登入)"""
    return render_template("stamp_verify.html", r=lookup_stamp(code))


# ---------- 老師 / 行政人員：我的印章 ----------

def _seal_auth():
    if "username" not in session:
        return _error("請先登入系統", 401)
    if session.get("role") not in REVIEW_ROLES:
        return _error("只有老師與行政人員有印章", 403)
    return None


@bp.route("/api/seals/mine", methods=["GET"])
def my_seal():
    """目前的印章：上傳過的圖，或系統依姓名刻的章 (svg)"""
    denied = _seal_auth()
    if denied:
        return denied
    seal = current_seal()
    display = session.get("full_name") or session.get("username")
    kind = "name" if seal["type"] == "name" else ("signature" if seal["file"].startswith("sig_") else "image")
    return jsonify({"status": "success", "type": seal["type"], "kind": kind, "name": seal_text(display),
                    "svg": str(name_seal_svg(display, size=120)),
                    "image_url": "/api/seals/mine/image" if seal["type"] == "image" else None,
                    "max_kb": SEAL_MAX_KB}), 200


def _sync_user_seal_db(username, stored_filename, original_filename="", file_size=0, mime_type="image/png"):
    """將印章／手寫簽名同步至 MySQL user_seals 資料表（離線或無此表時靜默略過）"""
    if not getattr(deps, "db_execute", None):
        return
    try:
        deps.db_execute(
            "INSERT INTO user_seals (username, seal_filename, original_filename, file_size, mime_type, is_active) "
            "VALUES (%s, %s, %s, %s, %s, 1) "
            "ON DUPLICATE KEY UPDATE seal_filename = VALUES(seal_filename), original_filename = VALUES(original_filename), "
            "file_size = VALUES(file_size), mime_type = VALUES(mime_type), is_active = 1, updated_at = CURRENT_TIMESTAMP",
            (username, stored_filename, original_filename, int(file_size or 0), mime_type)
        )
    except Exception:  # 印章檔已存在硬碟，資料庫沒寫進去不影響蓋章；記下來方便查
        logger.warning("同步印章到 user_seals 失敗：%s", username, exc_info=True)


def _deactivate_user_seal_db(username):
    """恢復姓名刻章時停用 user_seals 中該帳號的圖片印章紀錄"""
    if not getattr(deps, "db_execute", None):
        return
    try:
        deps.db_execute(
            "UPDATE user_seals SET is_active = 0, updated_at = CURRENT_TIMESTAMP WHERE username = %s",
            (username,)
        )
    except Exception:
        logger.warning("停用 user_seals 印章紀錄失敗：%s", username, exc_info=True)


@bp.route("/api/seals/mine", methods=["POST"])
def upload_my_seal():
    denied = _seal_auth()
    if denied:
        return denied
    f = request.files.get("seal")
    if not f or not f.filename:
        return _error("請選擇印章圖檔")
    raw_name = os.path.basename(f.filename)
    raw_bytes = f.read()
    message, stored = seal_store().save(session["username"], raw_name, raw_bytes)
    if message:
        return _error(message)
    ext = raw_name.rsplit(".", 1)[-1].lower() if "." in raw_name else "png"
    mime_type = "image/png" if ext == "png" else "image/jpeg"
    _sync_user_seal_db(session["username"], stored, raw_name, len(raw_bytes), mime_type)
    deps.write_audit_log("user_seals", session["username"], "修改", after={"seal_filename": stored, "original_filename": raw_name})
    return jsonify({"status": "success", "message": "已換成你上傳的印章，之後核准都蓋這顆（之前蓋過的不受影響）"}), 200


@bp.route("/api/seals/mine", methods=["DELETE"])
def reset_my_seal():
    denied = _seal_auth()
    if denied:
        return denied
    seal_store().reset(session["username"])
    _deactivate_user_seal_db(session["username"])
    deps.write_audit_log("user_seals", session["username"], "刪除", after={"is_active": 0})
    return jsonify({"status": "success", "message": "已改回系統依姓名刻的章"}), 200


@bp.route("/api/seals/mine/image", methods=["GET"])
def my_seal_image():
    denied = _seal_auth()
    if denied:
        return denied
    stored = seal_store().current(session["username"])
    if not stored:
        return _error("還沒上傳印章圖", 404)
    return send_from_directory(deps.seal_dir, stored)


# ---------- 手機簽名：掃 QR code 或開網址，在手機上手寫簽名 ----------

def _qr_svg(text):
    import qrcode
    from io import BytesIO
    from qrcode.image.svg import SvgPathFillImage
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=8, border=4)
    qr.add_data(text)
    qr.make(fit=True)
    out = BytesIO()
    qr.make_image(image_factory=SvgPathFillImage).save(out)
    return out.getvalue()


def _sign_url(token):
    from campus.meetings import share_base  # 用 127.0.0.1 開網站時換成區網 IP，手機才連得到
    return f"{share_base()}/seal/sign/{token}"


from threading import RLock

_sign_lock = RLock()


def cancel_session_link():
    with _sign_lock:
        token = session.pop("sign_token", None)
        if token:
            seal_store().cancel_sign_token(token)


@bp.delete("/api/seals/sign-link/<token>")
def cancel_sign_link(token):
    if session.get("sign_token") != token:
        return _error("無效連結", 404)
    cancel_session_link()
    return jsonify(status="success")


@bp.route("/api/seals/sign-link", methods=["POST"])
def create_sign_link():
    """產生一次性的手機簽名連結 (5 分鐘內有效)"""
    denied = _seal_auth()
    if denied:
        return denied
    now = datetime.now().timestamp()
    with _sign_lock:
        cancel_session_link()
        token, info = seal_store().new_sign_token(session["username"], session.get("full_name") or session["username"], now, minutes=5)
        session["sign_token"] = token
    url = _sign_url(token)
    return jsonify({"status": "success", "token": token, "url": url,
                    "public": url.startswith("https://") and ".local" not in url,  # 公開網址：手機用行動網路也打得開
                    "qr_url": f"/api/seals/sign-link/{token}/qr.svg",
                    "expires_at": datetime.fromtimestamp(info["expires"]).strftime("%H:%M")}), 201


def _own_token(token):
    if token != session.get("sign_token"):
        return None
    info = seal_store().token_info(token)
    return info if info and info["username"] == session.get("username") else None


@bp.route("/api/seals/sign-link/<token>/qr.svg", methods=["GET"])
def sign_link_qr(token):
    denied = _seal_auth()
    if denied:
        return denied
    if not _own_token(token):
        return _error("找不到這個簽名連結", 404)
    resp = make_response(_qr_svg(_sign_url(token)))
    resp.headers["Content-Type"] = "image/svg+xml"
    resp.headers["Cache-Control"] = "no-store"
    return resp


@bp.route("/api/seals/sign-link/<token>/status", methods=["GET"])
def sign_link_status(token):
    """電腦端每 2 秒問一次：手機簽好了沒"""
    denied = _seal_auth()
    if denied:
        return denied
    info = _own_token(token)
    if not info:
        return _error("找不到這個簽名連結", 404)
    return jsonify({"status": "success", "signed": info["used"],
                    "expired": not info["used"] and info["expires"] <= datetime.now().timestamp()}), 200


@bp.route("/seal/sign/<token>", methods=["GET"])
def sign_page(token):
    """手機開的簽名頁 (不用登入，連結本身就是通行證)"""
    info = seal_store().sign_token(token, datetime.now().timestamp())
    return render_template("seal_sign.html", token=token, valid=bool(info),
                           name=seal_text((info or {}).get("name")))


@bp.route("/seal/sign/<token>", methods=["POST"])
def submit_signature(token):
    with _sign_lock:
        return _submit_signature(token)


def _submit_signature(token):
    store = seal_store()
    info = store.sign_token(token, datetime.now().timestamp())
    if not info:
        return _error("這個簽名連結已經用過或過期了，請在電腦上重新產生", 410)
    f = request.files.get("signature")
    if not f:
        return _error("沒有收到簽名")
    raw_bytes = f.read()
    message, stored = store.save(info["username"], "signature.png", raw_bytes, prefix="sig")
    if message:
        return _error(message)
    _sync_user_seal_db(info["username"], stored, "signature.png", len(raw_bytes), "image/png")
    store.use_sign_token(token)
    return jsonify({"status": "success", "message": "簽名已儲存，之後核准時就蓋這個簽名"}), 200


# ---------- 申請表單：可列印、下載 Word、填寫範例 ----------

@bp.route("/forms/<path:filename>")
def form_page(filename):
    # 管理員自行放進 static/forms 的正式檔案 (safe_join 擋掉 ../ 路徑穿越)
    target = safe_join(deps.forms_folder, filename)
    if target and os.path.isfile(target):
        return send_from_directory(deps.forms_folder, filename, as_attachment=True)
    code = filename
    for ext in (".pdf", ".doc", ".docx"):
        if code.endswith(ext):
            code = code[: -len(ext)]
            if code in FORMS:  # 舊網址 /forms/xxx.pdf
                return redirect(url_for(".form_page", filename=code), code=302)
    tpl = FORMS.get(code) or upload_form_template(code)
    if not tpl:
        return jsonify({"status": "error", "message": "找不到該表單"}), 404

    example = request.args.get("example") == "1"
    word = request.args.get("download") == "doc"
    item = None if code not in FORMS else next(
        (c for c in deps.load_checklists() if form_code_from_url(c.get("form_download_url")) == code), None)
    tips = [f for f in COMMON_FIELDS + tpl["fields"] if f.get("tip")]
    html = render_template("application_form.html", code=code, form={**tpl, "fields": fresh_fields(tpl["fields"])},
                           common_fields=fresh_fields(COMMON_FIELDS), example=example,
                           word=word, tips=tips, tip_no={f["key"]: i + 1 for i, f in enumerate(tips)},
                           stages=stages_for(tpl), item=item, example_date=example_date_text())
    if not word:
        return html
    filename = f"{tpl['title']}{'_填寫範例' if example else ''}.doc"
    resp = make_response("﻿" + html)
    resp.headers["Content-Type"] = "application/msword; charset=utf-8"
    resp.headers["Content-Disposition"] = f"attachment; filename=\"{code}.doc\"; filename*=UTF-8''{quote(filename)}"
    return resp
