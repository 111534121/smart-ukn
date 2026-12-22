"""每種獎學金的承辦單位與電話 (12/20 使用者確認)

- 單位照試算表「獎助學金」分頁 B 欄 (scholarship_offices.json)；沒指定哪一種、或試算表沒列的 → 學務處課外活動組
- 學務處生活輔導組只負責僑生獎助學金
- 只限某一科的獎學金 → 那一科；資管科 → 資管科科助 (不寫姓名；分機 283 待核對)
- 資管科分機：282 科辦公室 (一般聯絡、申辦項目)；科助 (實習志願彙整、科內獎學金、表單送件) 的分機待核對 (12/22 官網：283 是周建羽主任個人分機)；280 照官網顯示 (12/22 起不再藏，益西曲珍 280 / 289)
"""
import json
import os
import re

MAIN = "02-2632-1181"
HOURS = "週一至週五 08:30 - 17:00"
IM_ROOM = "第一教學大樓 3 樓 資管科辦公室（科辦）"  # 12/22 現場確認在 3 樓、沒有房號 (以前寫的 C2100 是錯的)

DEFAULT_OFFICE = {"office": "學務處課外活動組", "location": "行政大樓 1 樓 學務處", "phone": f"{MAIN} 分機 420", "hours": "週一至週五 08:00 - 17:30"}
LIFE_OFFICE = {"office": "學務處生活輔導組", "location": "行政大樓 1 樓 學務處", "phone": f"{MAIN} 分機 464, 412", "hours": "週一至週五 08:00 - 17:30"}
IM_OFFICE = {"office": "資訊管理科", "location": IM_ROOM, "phone": f"{MAIN} 分機 282", "hours": HOURS}
IM_ASSISTANT = {"office": "資管科科助", "location": IM_ROOM, "phone": f"{MAIN} 分機 283（待核對）", "hours": HOURS}  # 12/22：科助分機先不動，待核對
# 其他單位：地點、分機同校園地圖 (campus/facilities.py OFFICES)；官網沒寫的只給總機，不編
OFFICES = {
    "學務處課外活動組": DEFAULT_OFFICE,
    "學務處生活輔導組": LIFE_OFFICE,
    "資訊管理科": IM_ASSISTANT,  # 科內獎學金找科助
    "護理科": {"location": "行政大樓 6 樓", "phone": f"{MAIN} 分機 200, 202"},
    "外語中心": {"location": "第二教學大樓 2 樓 E203", "phone": f"{MAIN} 分機 561, 566"},
    "數位影視動畫科": {"location": "第二教學大樓 4 樓 E403", "phone": f"{MAIN} 分機 240, 241"},
    "資圖中心": {"location": "第一教學大樓 2 樓 C2040", "phone": MAIN},
    "研發處": {"location": "", "phone": f"{MAIN} 分機 107, 113"},
}
DEPT_OFFICE = {"CS": "資訊管理科", "NUR": "護理科"}

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "scholarship_offices.json"), encoding="utf-8") as _f:
    SHEET = json.load(_f)


def _core(name):
    """「學業成績優良獎學金頒發要點」→「學業成績優良獎學金」"""
    name = re.sub(r"（.*?）|-.*$|\s", "", str(name or ""))
    return re.sub(r"(獎勵實施要點|審查作業須知|頒發作業要點|獎勵要點|頒發要點|實施要點|實施辦法|要點|辦法)$", "", name)


for _r in SHEET:
    _r["core"] = _core(_r["name"])


def office_info(office):
    """單位名稱 → {office, location, phone, hours}"""
    return {"office": office, "location": "", "phone": MAIN, "hours": "", **OFFICES.get(office, {})}


def find(text):
    """文字裡講到試算表哪一種獎學金 (取名稱最長的)；沒有回 None"""
    q = re.sub(r"\s", "", str(text or ""))
    hits = [r for r in SHEET if len(r["core"]) >= 4 and r["core"] in q]
    return max(hits, key=lambda r: len(r["core"]), default=None)


def office_of(name="", departments=None):
    """某一項獎學金的承辦單位資訊"""
    row = find(name)
    if row:
        return office_info(row["office"])
    if "僑生" in str(name or ""):
        return dict(LIFE_OFFICE)
    depts = [d.strip() for d in (departments.split(",") if isinstance(departments, str) else departments or []) if str(d).strip()]
    if len(depts) == 1 and depts[0] in DEPT_OFFICE:
        return office_info(DEPT_OFFICE[depts[0]])
    return dict(DEFAULT_OFFICE)
