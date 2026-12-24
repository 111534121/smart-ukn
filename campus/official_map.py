"""官方校園地圖資料 (campus/official_map.json，由 tools/build_official_map.py 從試算表產生) 的共用邏輯。

facilities.py (示範模式 / 第一次灌資料) 跟 db_migrations/0006 (更新已經存在的 teacher_directory) 都用這裡，
兩邊對「哪位老師在哪」的判斷才會一致。
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))

# 申辦流程 (checklist_items) 的承辦單位 → 辦公地點與電話。依試算表「校園地圖樓層」與臺北校區分機表；
# 查不到位置的單位留空白 (畫面上就不顯示地點)，不要再像以前一樣全部寫成教務處 A201。
MAIN_PHONE = "02-2632-1181"
OFFICE_LOCATIONS = [  # (承辦單位開頭, 地點, 電話)；越精確的放越前面
    ("學務處 生活輔導組(宿舍)", "慈暉樓 學生宿舍（生輔組舍監）", f"{MAIN_PHONE} 分機 480, 481"),
    ("學務處 生活輔導組", "行政大樓 1 樓 學務處", f"{MAIN_PHONE} 分機 464, 412"),
    ("生輔組", "行政大樓 1 樓 學務處", f"{MAIN_PHONE} 分機 464, 412"),
    ("學務處 課外活動組", "行政大樓 1 樓 學務處", f"{MAIN_PHONE} 分機 420"),
    ("學務處 學輔中心", "行政大樓 1 樓 學生輔導中心", f"{MAIN_PHONE} 分機 440～443（主任 440、心理師 432／442）"),
    ("學務處 軍訓室", "行政大樓 1 樓 軍訓室", MAIN_PHONE),
    ("學務處", "行政大樓 1 樓 學務處", MAIN_PHONE),
    ("教務處 課程與教學組", "行政大樓 2 樓 教務處（課務組）", f"{MAIN_PHONE} 分機 323, 325"),
    ("課務組", "行政大樓 2 樓 教務處（課務組）", f"{MAIN_PHONE} 分機 323, 325"),
    ("教務處 註冊組", "行政大樓 2 樓 教務處（註冊組）", f"{MAIN_PHONE} 分機 324, 312, 313"),
    ("註冊組", "行政大樓 2 樓 教務處（註冊組）", f"{MAIN_PHONE} 分機 324, 312, 313"),
    ("教務處", "行政大樓 2 樓 教務處", MAIN_PHONE),
    ("總務處", "行政大樓 1 樓 總務處", MAIN_PHONE),
    ("人事室", "行政大樓 3 樓 人事室", MAIN_PHONE),
    ("會計室", "行政大樓 3 樓 會計室", MAIN_PHONE),
    ("資訊管理科", "第一教學大樓 3 樓 資管科辦公室（科辦）", f"{MAIN_PHONE} 分機 282"),  # 申辦項目統一打科辦 282 (12/24 官網首頁聯絡人：283 是科助蘇渝婷、280 是代理主任周建羽)
    ("資訊暨圖書中心", "第一教學大樓 2 樓 C2040 資圖中心", MAIN_PHONE),
    ("圖書館", "克明樓（圖書館）1 樓", MAIN_PHONE),
    ("推廣教育中心", "慈暉樓 B1 產學營運暨推廣教育處", MAIN_PHONE),
]
# 以前示範資料編的地點 (康寧樓、卓越樓、圖資大樓都不是學校真的大樓名)，遇到就換掉
OLD_FAKE_LOCATIONS = ("康寧樓 2 樓 A201 (教務處)", "康寧樓 2 樓 A201 (課務組)", "康寧樓 2 樓 A202 (註冊組)",
                      "卓越樓 3 樓 C305 (通識教育中心)", "圖資大樓 2 樓 研發處實習就業組", "行政大樓 1 樓 學務處生輔組")
OLD_FAKE_PHONES = ("02-2632-1181 分機 310", "02-2632-1181 分機 310, 312", "02-2632-1181 分機 321, 322",
                   "02-2632-1181 分機 520, 521", "02-2632-1181 分機 612", "02-2632-1181 分機 211")


def office_location(unit):
    """承辦單位 → (地點, 電話)；查不到回傳 ("", 總機)"""
    unit = str(unit or "").strip()
    for prefix, where, phone in OFFICE_LOCATIONS:
        if unit.startswith(prefix):
            return where, phone
    return "", MAIN_PHONE


def load(path=None):
    with open(path or os.path.join(HERE, "official_map.json"), encoding="utf-8") as f:
        return json.load(f)


def _bare(name):
    """「林宛萱（實習組長）」→「林宛萱」；「MARTIN（黃霆陽）」這種括號裡是名字的保留"""
    return re.sub(r"（[^）]*(組長|主任|老師)[^）]*）", "", str(name or "")).strip()


def same_person(a, b):
    """試算表跟官網抓的名字偶爾差一個字 (例：彭賓鈺寫成彭賞鈺、李惠瀅寫成李惠澄)：同姓、長度一樣、只差一個字就當同一人"""
    a, b = _bare(a), _bare(b)
    if a == b:
        return True
    return len(a) == len(b) == 3 and a[0] == b[0] and sum(x != y for x, y in zip(a, b)) == 1


def find_official(name, official_teachers, dept=None):
    for t in official_teachers:
        if same_person(name, t["name"]) and (_bare(name) == _bare(t["name"]) or not dept or not t["dept"] or dept == t["dept"]):
            return t
    return None


def location_fields(t):
    """官方資料 → teacher_directory 的位置欄位"""
    return {"building": t["building"], "floor": t["floor"], "office": t["office"], "ext": t["ext"]}


def leftover_fix(row):
    """官方資料沒列到的老師：舊示範資料的「B 棟」改成第二教學大樓 E；資管科辦公室在 C 棟 3 樓 (12/22 現場確認，沒有房號；以前寫的 C2100 是錯的)"""
    fix = {}
    if row.get("building") == "LIB":  # 舊示範的圖書館代碼；圖書館是克明樓 D
        fix["building"] = "D"
    if row.get("building") == "B":
        fix["building"] = "E"
        if str(row.get("office") or "").startswith("B"):
            fix["office"] = "E" + str(row["office"])[1:]
    if row.get("office") == "資管科辦公室":
        fix.update(building="C", floor=3, office="資管科辦公室（科辦）")
    return fix


def merged_teachers(teacher_offices, data=None):
    """示範用 TEACHER_OFFICES 套上官方位置，再補上官方資料裡有、示範資料沒有的老師"""
    data = data or load()
    official = data["teachers"]
    out, used = [], set()
    for t in teacher_offices:
        hit = find_official(t["name"], official, t.get("dept"))
        item = dict(t)
        if hit:
            used.add(hit["name"])
            item.update(location_fields(hit))
        else:
            item.update(leftover_fix(item))
        out.append(item)
    for t in official:
        if t["name"] in used:
            continue
        out.append({"name": _bare(t["name"]), "title": t["title"], "dept": t["dept"] or t["unit"],
                    "unit": "", "office_hours": [], "email": "",
                    **location_fields(t)})
    return out
