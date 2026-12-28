"""Run python -m im_projects.seed_midterm on a stopped local test instance only."""
import io
import os
from pathlib import Path

from . import (FILE_SPECS, NOT_NEEDED, _new_stages, _save_file, _store,
               _teams, _ts, deps, midterm)

TAG = "midterm-signoff-v1"


def attachment(title, lines, landscape=False):
    from reportlab.pdfgen.canvas import Canvas
    stream = io.BytesIO()
    width, height = (800, 450) if landscape else (595, 842)
    page = Canvas(stream, pagesize=(width, height))
    page.setTitle(title)
    page.setFillColorRGB(.04, .22, .45)
    page.setFont("Helvetica-Bold", 22)
    page.drawString(42, height-75, title)
    page.setFont("Helvetica", 14)
    for i, line in enumerate(lines):
        page.drawString(42, height-125-i*32, line)
    page.drawString(42, 36, "Synthetic classroom exercise / not an official submission")
    page.save()
    return stream.getvalue()


CASES = [
    ("線上簽核練習組", "校園專題送審流程測試", "審查中", 0),
    ("借用管理組", "教室設備借用與歸還紀錄", "待科助審查", 1),
    ("行事曆組", "班級行事曆與期限提醒", "已退回", 1),
    ("活動報名組", "校園活動報名與簽到", "待科主任複審", 2),
    ("失物招領組", "校園失物招領與認領追蹤", "已通過", 3),
    ("實習紀錄組", "實習週誌與繳交進度", "已通過", 3),
]


def simulated_mark(tid, role):
    from PIL import Image, ImageDraw
    folder = Path(deps.upload_dir)
    folder.mkdir(parents=True, exist_ok=True)
    name = f"sample-{tid}-{role}.png"
    image = Image.new("RGB", (196, 56), "white")
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((2,2,193,53), radius=5, outline="#933622", width=3)
    draw.text((14,18), "DEMO / "+role.upper(), fill="#933622", font_size=17)
    image.save(folder/name)
    return name


def prepare(team, number):
    st = team["stages"]["midterm"]
    _, _, status, count = CASES[number-1]
    stamp = team["created_at"]
    st["status"] = status
    roles = [
        ("advisor", "signature", "指導老師", "已完成原型，請補充使用者操作測試。"),
        ("staff", "staff_signature", "科助", "表單、簡報及書面報告已核對。"),
        ("director", "director_signature", "科主任", "同意通過，請於期末展示實測成果。"),
    ]
    for code,key,role,note in roles[:count]:
        by = "模擬"+role
        st[key] = dict(by=by, account="fixture-"+code, at=stamp, comment=note,
                       score=85 if key=="signature" else None,
                       image=simulated_mark(team["id"],code))
        st["reviews"].append(dict(at=stamp,by=by,action=role+"通過",comment=note))
    if number == 3:
        reason = "請補上書面報告中的提醒時間欄位及組員分工，再重新送件。"
        st["reviews"].append(dict(at=stamp,by="模擬科助",action="科助退回補件",comment=reason))
        thread = dict(need_more=True, comments=[])
        for side,by,text in [("reviewer","模擬科助",reason),
                             ("student","虛構組員甲","已收到，請問簡報也要重新上傳嗎？"),
                             ("reviewer","模擬科助","是，請一併上傳修正版簡報與報告。")]:
            thread["comments"].append(dict(id=f"sample-{team['id']}-{len(thread['comments'])}",
                by=by, by_key="fixture-"+side, role="科助" if side=="reviewer" else "學生",
                side=side, text=text, at=stamp, need_more=side=="reviewer", system=False))
        _store().data.setdefault("app_threads",{})[f"project:{team['id']}"] = thread
    if count==3:
        st.update(office_approved=True,passed_at=stamp)
        team["stages"]["final"]["status"]="待送件"
    if number==5:
        st["paper"]=dict(at=stamp,by="模擬科助",note="已核對份數",slides=3,reports=1)
        st["reviews"].append(dict(at=stamp,by="模擬科助",action="紙本已收件",comment="簡報三份、書面報告一份"))


def seed() -> list[int]:
    store = _store()
    if Path(store.path).exists():
        import json
        # Do not replace an unreadable or concurrently modified store.
        if json.loads(Path(store.path).read_text(encoding="utf-8")) != store.data:
            raise RuntimeError("資料已變更，請關閉網站再執行")
    teams = _teams()
    existing = {t.get("sample_number",1): t for t in teams if t.get("fixture")==TAG}
    if any(m["student_id"]=="S112001" for t in teams if t.get("fixture")!=TAG for m in t["members"]):
        raise ValueError("測試學生已有其他專題，請使用獨立展示資料夾")
    for number in range(1,len(CASES)+1):
        if number not in existing:
            existing[number] = build(teams,number)
            teams.append(existing[number])
    store.save()
    return [existing[n]["id"] for n in range(1,len(CASES)+1)]


def build(teams,number):
    name,topic,_,_ = CASES[number-1]
    ids = ("S112001", f"D900{100-number:03d}")
    if any(ids[1] in {m["student_id"] for m in t["members"]} for t in teams):
        raise ValueError("虛構組員已在其他組別，請使用獨立展示資料夾")
    tid = max((t["id"] for t in teams), default=0)+1
    stamp = _ts()
    team = dict(id=tid, name=f"【展示 {number:02d}】{name}", leader=ids[0], sample_number=number,
                topic=topic, advisor="測試指導老師",
                advisor_username="teacher1", advisor_status="已確認", advisor_note="測試前置設定",
                created_at=stamp, stages=_new_stages(), fixture=TAG, demo=False,
                members=[{"name": "虛構組員"+name, "student_id": sid, "class": "測試班"}
                         for sid, name in zip(ids, ("甲", "乙"))])
    team["class"] = "測試班"
    stages = team["stages"]
    stages["proposal"].update(status="已通過", topic=team["topic"], submitted_at=stamp, passed_at=stamp)
    stages["recheck"]["status"] = NOT_NEEDED
    checks = ["學生送件", "附件格式", "表單版本", "教師簽名", "評分範圍", "退回原因",
              "補件重送", "科助初審", "主任複審", "下載權限", "紙本收件", "歷程查詢"]
    description = "\n".join(
        f"第 {i} 項練習為「{name}」。使用虛構組別切換角色，記錄操作前後的關卡與畫面提示。"
        "核對未授權帳號無法修改資料，重新整理後仍能查看已儲存的結果。"
        for i, name in enumerate(checks, 1))
    form = midterm.parse_form(team, dict(
        year="116", track="software", overview=topic+"\n"+description,
        progress="完成流程設計，進行跨角色操作驗證。",
        dictionary="組別、送件版本、評語、簽核關卡、紙本收件時間。",
        repository="本機測試，不含外部連結。",
        member_S112001="測試表單送件及補件。", **{"member_"+ids[1]:"核對進度與下載檔。"}))
    files = []
    for slot, label, _ in FILE_SPECS["midterm"]:
        slides = slot == "ppt"
        title = "Midterm review" if slides else "Midterm test report"
        lines = (["1. Submit the draft", "2. Collect three signatures", "3. Download the final PDF"]
                 if slides else ["Scope: local test accounts only.", "Check each role and review status.",
                                 "Check that resubmission clears old signatures.",
                                 "Check that the signed PDF is available after approval."])
        title = f"Case {number:02d} / {title}"
        files.append(_save_file(tid, slot, label, slot+".pdf", "pdf", attachment(title, lines, slides)))
    stages["midterm"].update(status="審查中", form=form, submitted_at=stamp, files=files,
                              reviews=[dict(at=stamp, by="測試設定", action="送件", comment="待指導老師簽名")])
    prepare(team, number)
    return team


if __name__ == "__main__":
    deps.upload_dir = os.getenv("PROJECT_UPLOAD_DIR", str(Path(__file__).resolve().parents[1]/"data"/"project_uploads"))
    print("測試案件編號", seed())
