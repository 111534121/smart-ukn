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
            rooms.append({"building": code, "floor": floor, "code": room, "name": unit, "note": note})
            continue
        if room and not unit.endswith(("研究室", "主任室")):
            # 有房間代碼的辦公空間 (例如 A605 通識中心教研室)：當成空間列出，備註寫有哪些人、分機
            who = name if not title or title in name else f"{name}（{title}）"
            slot = staff.setdefault((code, floor, room.split("/")[0]), {"unit": unit, "people": []})
            slot["people"].append(who + (f" 分機 {r.get('分機')}" if r.get("分機") else ""))
        if not any(w in title for w in TEACHER_TITLE_WORDS):
            continue  # 約聘人員、組員、書記：不是老師
        entry = {"name": name, "building": code, "floor": floor,
                 "office": (f"{room.split('/')[0]} {unit}" if room else unit)[:20],
                 "ext": ext_of(r.get("分機")), "dept": dept_of(unit, title), "unit": unit, "title": title,
                 "uncertain": uncertain(note)}
        if "位置待核對" in note:
            # 例：A605 其實是通識中心教研室，李惠澄在哪還不確定 → 樓層空白 (地圖放「樓層待核對」格)
            entry.update(floor=None, office=f"{unit}（待核對）"[:20])
        old = teachers.get(name)
        # 同一個人出現兩次 (例如研究室＋科辦)：有房間代碼的比較精確
        if not old or (room and not old["office"][:1].isalpha()):
            teachers[name] = entry
    known = {(r["building"], r["code"]) for r in rooms if r["code"]}
    for (code, floor, room), slot in staff.items():
        if (code, room) not in known:
            rooms.append({"building": code, "floor": floor, "code": room, "name": slot["unit"],
                          "note": "人員：" + "、".join(slot["people"])})
    return {"source": "康寧大學校規與申辦表單資料.xlsx（校園地圖樓層、大樓樓層數分頁）",
            "buildings": buildings, "rooms": rooms, "teachers": list(teachers.values())}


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
