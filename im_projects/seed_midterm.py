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


def seed():
    store = _store()
    if Path(store.path).exists():
        import json
        # Do not replace an unreadable or concurrently modified store.
        if json.loads(Path(store.path).read_text(encoding="utf-8")) != store.data:
            raise RuntimeError("資料已變更，請關閉網站再執行")
    teams = _teams()
    for t in teams:
        if t.get("fixture") == TAG:
            return t["id"]
    ids = ("S112001", "D900099")
    if any(m["student_id"] in ids for t in teams for m in t["members"]):
        raise ValueError("測試組員已有專題，未變更既有分組")
    tid = max((t["id"] for t in teams), default=0)+1
    stamp = _ts()
    team = dict(id=tid, name="【測試】線上簽核練習組", leader=ids[0],
                topic="校園專題送審流程測試", advisor="測試指導老師",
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
        year="116", track="software", overview=description,
        progress="完成流程設計，進行跨角色操作驗證。",
        dictionary="組別、送件版本、評語、簽核關卡、紙本收件時間。",
        repository="本機測試，不含外部連結。",
        member_S112001="測試表單送件及補件。", member_D900099="核對進度與下載檔。"))
    files = []
    for slot, label, _ in FILE_SPECS["midterm"]:
        slides = slot == "ppt"
        title = "Midterm review" if slides else "Midterm test report"
        lines = (["1. Submit the draft", "2. Collect three signatures", "3. Download the final PDF"]
                 if slides else ["Scope: local test accounts only.", "Check each role and review status.",
                                 "Check that resubmission clears old signatures.",
                                 "Check that the signed PDF is available after approval."])
        files.append(_save_file(tid, slot, label, slot+".pdf", "pdf", attachment(title, lines, slides)))
    stages["midterm"].update(status="審查中", form=form, submitted_at=stamp, files=files,
                              reviews=[dict(at=stamp, by="測試設定", action="送件", comment="待指導老師簽名")])
    teams.append(team)
    store.save()
    return tid


if __name__ == "__main__":
    deps.upload_dir = os.getenv("PROJECT_UPLOAD_DIR", str(Path(__file__).resolve().parents[1]/"data"/"project_uploads"))
    print("測試案件編號", seed())
