"""把試算表「校園地圖樓層」「大樓樓層數」轉成程式用的官方校園地圖資料 (2026-12-12 待辦：校園地圖資料換成官方資料)。

用法：python tools/build_official_map.py [xlsx 路徑]
輸出：
  campus/official_map.json                      ← facilities.py 讀 (示範模式與第一次灌資料用)
  db_migrations/data/0006_official_campus_map.json ← migration 0006 讀 (更新已經存在的 teacher_directory)

只收「有寫在哪棟」的老師；「位置待確認」的不收，原本資料保留不動。
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from import_campus_data import read_workbook  # noqa: E402

DEFAULT_XLSX = os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "康寧大學校規與申辦表單資料.xlsx")

BUILDING_CODES = {"行政大樓": "A", "第一教學大樓": "C", "第二教學大樓": "E", "慈暉樓": "CIH", "克明樓": "D", "野聲館": "SAC"}

# 試算表的「單位」→ 程式裡的科系全名 (跟 TEACHER_OFFICES、departments 一致)
DEPT_NAMES = [("資管科", "資訊管理科"), ("護理科", "護理科"), ("應用外語科", "應用外語科"), ("應外科", "應用外語科"),
              ("外語中心", "應用外語科"), ("視光科", "視光科"), ("長照系", "長期照護學系"), ("嬰保系", "嬰幼兒保育學系"),
              ("數位影視動畫科", "數位影視動畫科"), ("企管科", "企業管理學系")]
TEACHER_TITLE_WORDS = ("教師", "主任", "組長")
# 12/22 交辦：連章宸、胡珮高、杜崇勇改放第一教學大樓 6F C6100 (試算表備註雖寫待核對，照交辦放進 6F)
PLACED_BY_REQUEST = {"連章宸", "胡珮高", "杜崇勇"}


# 12/22 依各科系官網師資頁修正 (官網為準，試算表寫錯的字)：產生資料時套用，重新匯入試算表也不會改回去
OFFICIAL_SITE_NAMES = {"李惠澄": "李惠瀅", "王詩鳳": "王詩嵐", "梁可蕙": "梁可憲", "彭賞鈺": "彭賓鈺"}
# 12/24 資管科官網首頁聯絡人：周建羽 代理主任 分機 280；益西曲珍 依官網導師名單
OFFICIAL_SITE_EXT = {"周建羽": "分機 280", "益西曲珍": "分機 280 / 289"}
OFFICIAL_SITE_TITLE = {"周建羽": "代理主任"}  # 地圖上的職稱寫法 (教師、主任…)
# 試算表沒有、官網有的老師：徐鵬翔 企管系副教授兼研發長 (行政大樓 6F 研究發展處；研究室位置待核對)
OFFICIAL_SITE_EXTRA = [{"name": "徐鵬翔", "building": "A", "floor": 6, "office": "研究發展處（研究室位置待核對）", "ext": "分機 273 / 107",
                        "dept": "企業管理學系", "unit": "研究發展處", "title": "副教授兼研發長", "uncertain": True}]


def apply_official_site_fixes(data):
    """官網師資頁的姓名、分機、補列老師套到地圖資料上；回傳改了幾處 (重跑是 0)"""
    changed = 0
    for t in data["teachers"]:
        new = OFFICIAL_SITE_NAMES.get(t["name"])
        if new:
            t["name"] = new
            changed += 1
        ext = OFFICIAL_SITE_EXT.get(t["name"])
        if ext and t.get("ext") != ext:
            t["ext"] = ext
            changed += 1
        title = OFFICIAL_SITE_TITLE.get(t["name"])
        if title and t.get("title") != title:
            t["title"] = title
            changed += 1
    names = {t["name"] for t in data["teachers"]}
    for extra in OFFICIAL_SITE_EXTRA:
        if extra["name"] not in names:
            data["teachers"].append(dict(extra))
            changed += 1
    return changed

def floor_of(text):
    text = str(text or "").strip().upper()
    if re.fullmatch(r"B\d", text):
        return -int(text[1])
    m = re.fullmatch(r"(\d+)F", text)
    return int(m.group(1)) if m else None


def dept_of(unit, title):
    for key, name in DEPT_NAMES:
        if key in unit or key in title:
            return name
    return ""


def ext_of(raw):
    raw = str(raw or "").strip()
    return f"分機 {raw.replace('/', ' / ')}" if raw else ""


def office_text(room, unit):
    """辦公室欄位：有房號寫「C6100 企管科教師研究室」；房號欄不是代碼 (例如「科辦」) 寫「資管科辦公室（科辦）」"""
    code = room.split("/")[0] if room else ""
    if not code:
        return unit
    if re.match(r"[A-Z]\d", code):
        return f"{code} {unit}"
    return f"{unit}（{code}）"


def uncertain(note):
    """備註寫「待核對」一定標；只寫「樓層依代碼推斷」的，若同一句已經寫了「確認」或「依…分機表」就不標
    (房間代碼 C501 這種第一碼就是樓層，分機表確認房間後樓層也跟著確定)。"""
    if "待核對" in note:
        return True
    if "推斷" in note:
        return not ("確認" in note or re.search(r"依.{0,8}分機表", note))
    return False


def build(xlsx):
    wb = dict(read_workbook(xlsx))
    buildings = {}
    for r in wb["大樓樓層數"]:
        name = re.sub(r"[（(].*", "", r["大樓"]).strip()
        buildings[BUILDING_CODES[name]] = {"floors": int(r["地上樓層"] or 1), "basements": int(r["地下樓層"] or 0),
                                           "use": r["主要用途"] or "", "note": r["備註"] or ""}

    teachers, rooms, staff = {}, [], {}
    for r in wb["校園地圖樓層"]:
        bname = str(r.get("大樓") or "").strip()
        code = BUILDING_CODES.get(bname)
        if not code:
            continue  # 位置待確認
        floor = floor_of(r.get("樓層"))
        room = str(r.get("房間代碼") or "").strip().rstrip("?")
        unit = str(r.get("單位／空間") or "").strip()
        name = str(r.get("姓名") or "").strip()
        title = str(r.get("職稱") or "").strip()
        note = str(r.get("備註／待核對") or "").strip()
        if not name:
            # 備註寫「待核對」的空間也放進「樓層待確認」格
            rooms.append({"building": code, "floor": None if "待核對" in note else floor, "code": room, "name": unit, "note": note})
            continue
        if not unit.endswith(("研究室", "主任室")) and (room or re.search(r"[室處組館]|中心", unit)):
            # 辦公空間 (例如 A605 通識教育中心、5F 校長室)：當成空間列出，備註寫有哪些人、分機；沒有房號的用單位名稱分組
            who = name if not title or title in name else f"{name}（{title}）"
            slot = staff.setdefault((code, None if "待核對" in note else floor, room.split("/")[0] if room else unit), {"unit": unit, "people": [], "room": room.split("/")[0] if room else ""})
            slot["people"].append(who + (f" 分機 {r.get('分機')}" if r.get("分機") else ""))
        if not any(w in title for w in TEACHER_TITLE_WORDS):
            continue  # 約聘人員、組員、書記：不是老師
        entry = {"name": name, "building": code, "floor": floor,
                 "office": office_text(room, unit)[:20],
                 "ext": ext_of(r.get("分機")), "dept": dept_of(unit, title), "unit": unit, "title": title,
                 "uncertain": uncertain(note)}
        if "待核對" in note and name not in PLACED_BY_REQUEST:
            # 備註寫「待核對」(例：A503～A506 現場平面圖沒標、李主任不在 A605) → 樓層空白，地圖放「樓層待確認」格；
            # 房號還是寫出來 (先不要刪)，後面標「待核對」
            entry.update(floor=None, office=office_text(room, re.sub(r"（[^）]*）", "", unit))[:15] + "（待核對）")
        old = teachers.get(name)
        # 同一個人出現兩次 (例如研究室＋科辦)：有房間代碼的比較精確
        if not old or (room and not old["office"][:1].isalpha()):
            teachers[name] = entry
    known = {(r["building"], r["code"]) for r in rooms if r["code"]} | {(r["building"], r["name"]) for r in rooms}
    for (code, floor, key), slot in staff.items():
        if (code, key) not in known and (code, slot["unit"]) not in known:
            rooms.append({"building": code, "floor": floor, "code": slot["room"], "name": slot["unit"],
                          "note": "人員：" + "、".join(slot["people"])})
    data = {"source": "康寧大學校規與申辦表單資料.xlsx（校園地圖樓層、大樓樓層數分頁）",
            "buildings": buildings, "rooms": rooms, "teachers": list(teachers.values())}
    apply_official_site_fixes(data)
    return data


def main():
    xlsx = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_XLSX
    data = build(xlsx)
    for path in (os.path.join(ROOT, "campus", "official_map.json"),
                 os.path.join(ROOT, "db_migrations", "data", "0006_official_campus_map.json")):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
    print(f"大樓 {len(data['buildings'])}、空間 {len(data['rooms'])}、老師 {len(data['teachers'])} 位")


if __name__ == "__main__":
    main()
