"""
把「康寧大學校規與申辦表單資料.xlsx」(各單位官網整理的表單 / 法規 / 常見問答 / 線上系統) 匯入資料庫

用法：
    python tools/import_campus_data.py <xlsx 路徑>            預演：只讀 Excel，列出每張表會新增 / 更新幾筆，不寫資料庫
    python tools/import_campus_data.py <xlsx 路徑> --apply    真的寫入 MySQL (先備份要被更新的舊資料到 tools/import_logs/)

分流規則 (依每列的「類型」欄；「對應專題功能」只記在內容裡當參考，因為 online_applications / leave_requests
是學生送出的申請紀錄，facility_booking / school_calendar / ai_chat / notices 這幾張表不存在)：
    類型 = 表單 / 作業流程 / 線上表單         → checklist_items (申辦項目)
    類型 = 法規 / 專區頁面 / 辦理須知 / 系統   → knowledge_base (規章與說明)
    教務處法規、常見問答、行事曆                → knowledge_base
    線上系統                                    → online_systems (新表)
日期與編號一律照原本文字保存 (例如 115.03.12)，不轉成日期。
重複執行不會重複新增：checklist_items 以「名稱 + 連結」、knowledge_base 以「文件名 + 網址」、online_systems 以「名稱」判斷是否已存在，存在就更新。
讀 Excel 只用 Python 內建模組 (xlsx 是 zip + xml，公式讀快取值，等同 openpyxl data_only=True)，不用另外安裝套件。
"""
import sys as _sys
_sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__))))
from campus.official_map import office_location  # noqa: E402
import argparse
import collections
import json
import os
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"}

UNIT_SHEETS = ["教務處表單流程", "學務處", "總務處", "秘書室", "資圖中心與圖書館", "研發處", "其他行政單位", "獎助學金", "資管科",
               "各系科與中心"]  # 12/11 新增：15 個系科／中心的表單與法規
CHECKLIST_TYPES = {"表單", "作業流程", "線上表單"}
ONLINE_WAYS = {"線上", "兩者（有線上系統）"}

# knowledge_categories：原有 1-4，新增 5-7 給原本放不進去的單位
NEW_CATEGORIES = [(5, "行政法規與秘書", "🏛️", 5), (6, "資訊與圖書", "💻", 6), (7, "研發與系科", "🔬", 7)]
UNIT_CATEGORY = [  # (單位開頭, category_id)，由上往下比對第一個符合的
    ("教務處", 1), ("學務處", 2), ("體育室", 2), ("總務處", 4),
    ("秘書室", 5), ("人事室", 5), ("會計室", 5), ("招生中心", 5), ("推廣教育中心", 5),
    ("資訊暨圖書中心", 6), ("資圖中心", 6), ("圖書館", 6),
    ("研發處", 7), ("國際暨兩岸事務處", 7), ("外語中心", 7),
]


# ---------- 讀 xlsx ----------

def read_workbook(path):
    """{分頁名稱: [ {欄名: 值}, ... ]}；以第一列為欄名，跳過整列空白"""
    z = zipfile.ZipFile(path)
    strings = []
    if "xl/sharedStrings.xml" in z.namelist():
        for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", NS):
            strings.append("".join(t.text or "" for t in si.iter("{%s}t" % NS["m"])))
    rels = {r.get("Id"): r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
    book = {}
    for s in ET.fromstring(z.read("xl/workbook.xml")).find("m:sheets", NS):
        target = rels[s.get("{%s}id" % NS["r"])].lstrip("/")
        target = target if target.startswith("xl/") else "xl/" + target
        rows = []
        for row in ET.fromstring(z.read(target)).iter("{%s}row" % NS["m"]):
            vals = {}
            for c in row.findall("m:c", NS):
                i, t, v = _col(c.get("r")), c.get("t"), c.find("m:v", NS)
                if t == "s" and v is not None:
                    val = strings[int(v.text)]
                elif t == "inlineStr":
                    val = "".join(x.text or "" for x in c.iter("{%s}t" % NS["m"]))
                else:
                    val = v.text if v is not None else None
                vals[i] = val.strip() if isinstance(val, str) else val
            if any(x not in (None, "") for x in vals.values()):
                rows.append([vals.get(i) for i in range(max(vals) + 1)])
        if not rows:
            book[s.get("name")] = []
            continue
        header = [str(h).strip() if h else "" for h in rows[0]]
        book[s.get("name")] = [{h: (r[i] if i < len(r) else None) for i, h in enumerate(header) if h} | {"_pos": r}
                               for r in rows[1:]]
    return book


def _col(ref):
    n = 0
    for ch in re.match(r"[A-Z]+", ref).group():
        n = n * 26 + ord(ch) - 64
    return n - 1


# ---------- 轉成各資料表的列 ----------

def category_for(unit, default=1):
    unit = unit or ""
    for prefix, cid in UNIT_CATEGORY:
        if unit.startswith(prefix):
            return cid
    if re.match(r"\S+(科|系|學院|中心)", unit):  # 資訊管理科、護理科、長期照護學系、通識教育中心…
        return 7
    return default


def cut(value, n, warn, what):
    value = "" if value is None else str(value)
    if len(value) > n:
        warn[what] += 1
        return value[:n]
    return value


def real_way(way, link):
    """試算表標「兩者」但只給一個連結：連結不是線上表單就只有紙本，不要標成線上系統"""
    online = re.search(r"forms\.gle|docs\.google\.com/forms|/p/423-|\.aspx", str(link or ""))
    return "紙本（下載列印）" if way == "兩者（有線上系統）" and link and not online else way


def steps_for(way, unit):
    unit = unit or "承辦單位"
    return {
        "紙本（下載列印）": ["下載並列印表單", f"填寫後送至{unit}"],
        "紙本（臨櫃辦理）": [f"至{unit}臨櫃辦理"],
        "線上": ["登入線上系統申請"],
        "兩者（有線上系統）": ["登入線上系統申請", f"或下載紙本表單填寫後送至{unit}"],
    }.get(way or "", ["參閱連結中的作業流程說明"])


def build(book):
    warn = collections.Counter()
    checklist, kb, systems = [], [], []
    for sheet in UNIT_SHEETS:
        for row in book.get(sheet, []):
            # 各單位分頁欄名有三種寫法 (F 欄：說明 / 費用／辦理說明 / 說明／編號與日期；E 欄：適用對象／資格)，一律照位置取
            name, unit, typ, cat, who, note, link, feature, source, way = (row["_pos"] + [None] * 10)[:10]
            if not name:
                continue
            if typ in CHECKLIST_TYPES:
                way = real_way(way, link)
                checklist.append({
                    "category_id": 3 if sheet == "獎助學金" else category_for(unit),
                    "category_name": cut(unit, 50, warn, "checklist.category_name 超過 50 字"),
                    "business_name": cut(name, 100, warn, "checklist.business_name 超過 100 字"),
                    "steps_json": json.dumps(steps_for(way, unit), ensure_ascii=False),
                    "required_docs": "\n".join(x for x in (f"申請方式：{way}" if way else "", note or "", f"來源：{source}" if source else "") if x),
                    "form_download_url": cut(link, 300, warn, "checklist.form_download_url 超過 300 字") or None,
                    "system_url": (cut(link, 300, warn, "checklist.system_url 超過 300 字") or None) if way in ONLINE_WAYS else None,
                    "audience": cut(who or "學生", 20, warn, "checklist.audience 超過 20 字 (已截斷)"),
                    "_sheet": sheet, "_way": way,
                })
            else:
                kb.append(kb_row(3 if sheet == "獎助學金" else category_for(unit), cat or typ or sheet, name,
                                 [f"單位：{unit}" if unit else "", f"類型：{typ}" if typ else "", f"適用對象：{who}" if who else "",
                                  note or "", f"對應功能：{feature}" if feature else ""],
                                 link or source, warn, sheet))
    for row in book.get("教務處法規", []):
        name, unit, cat, code, ver, link, feature, source = (row["_pos"] + [None] * 8)[:8]
        if name:
            kb.append(kb_row(1, cat or "教務處法規", name,
                             [f"單位：{unit}" if unit else "", f"編號：{code}" if code else "", f"版本日期：{ver}" if ver else "",
                              f"對應功能：{feature}" if feature else ""], link or source, warn, "教務處法規"))
    for row in book.get("常見問答", []):
        q, unit, cat, answer, feature, source = (row["_pos"] + [None] * 6)[:6]
        if q:
            kb.append(kb_row(category_for(unit), cat or "常見問答", q, [answer or "", f"單位：{unit}" if unit else ""],
                             source, warn, "常見問答", doc_name=f"常見問答：{q}"))
    for row in book.get("行事曆", []):
        year, name, link, feature, source = (row["_pos"] + [None] * 5)[:5]
        if name:
            kb.append(kb_row(1, "行事曆", name, [f"{year} 學年度行事曆 (PDF)" if year else "行事曆 (PDF)"], link or source, warn, "行事曆"))
    for row in book.get("線上系統", []):
        name, unit, purpose, note, url, host, feature, source = (row["_pos"] + [None] * 8)[:8]
        if name:
            systems.append({"name": cut(name, 100, warn, "online_systems.name 超過 100 字"), "office": unit or "",
                            "purpose": purpose or "", "description": note or "", "url": url or "", "host": host or "",
                            "related_feature": feature or "", "source_url": source or "", "_sheet": "線上系統"})
    return checklist, kb, systems, warn


# ---------- 規章內容寫成一句話 (智慧搜尋直接把 content 念給使用者聽) ----------
# 2026-12-10 以前匯入時是把欄位串成「單位：學務處\n類型：專區頁面\n適用對象：在校生\n對應功能：knowledge_base」，
# 搜尋結果看起來像資料庫內部格式；db_migrations/0003 會用 prose_from_old() 把舊格式改寫成這裡的一句話。
FIELD_PREFIXES = ("單位", "類型", "適用對象", "編號", "版本日期", "對應功能")
# 「對應功能」是 Excel 給工程師看的資料表名稱，只有本站真的有對應功能的才翻成人話告訴使用者
FEATURE_HINTS = {
    "leave_requests": "也可以直接在本站「線上請假」辦理。",
    "facility_booking": "借教室可以直接在本站「教室與櫃子租借」線上看空教室、送出申請。",
    "online_applications": "本站「行政申請流程」有整理要準備什麼、去哪裡辦。",
    "checklist_items": "本站「行政申請流程」有整理要準備什麼、去哪裡辦。",
}


# Excel 裡給組員看的整理備註，不是給使用者看的 (例如「已逐筆展開，見本頁下方」「可能可串接或參考」)
INTERNAL_NOTE_WORDS = ("本頁下方", "已逐筆", "已展開", "可串接", "可參考做", "待確認")


def clean_note(note):
    parts = re.split(r"(?<=[。；;])|，(?=已逐筆|已展開|見本頁|可能可串接)", str(note or ""))
    return "".join(p for p in parts if p and not any(w in p for w in INTERNAL_NOTE_WORDS)).strip("，、；; ")


def for_students(who):
    """適用對象有學生 (或全校) 才提示本站功能；本站的線上請假、行政申請流程都是給學生用的"""
    who = str(who or "")
    return not who or "生" in who or any(w in who for w in ("全校", "校內", "不限"))


def _sentence(text):
    text = str(text or "").strip()
    return text if not text or text[-1] in "。！？.!?）)」" else text + "。"


def kb_prose(name, unit="", typ="", who="", note="", code="", ver="", feature=""):
    unit_txt = unit or "承辦單位"
    note = clean_note(note)
    if typ == "法規" and not (code or ver) and "｜" in str(note or ""):  # 各處室法規的說明欄常寫「學01-01｜110.11.24」
        code, _, ver = str(note).partition("｜")
        code, ver, note = code.strip(), ver.strip(), ""
    who_txt = f"，適用{who}" if who else ""
    if code or ver:  # 教務處法規 (有編號、版本日期)
        extra = "，".join(x for x in (f"編號 {code}" if code else "", f"{ver} 版" if ver else "") if x)
        text = f"「{name}」是{unit_txt}的{'規定' if typ == '法規' else '法規'}（{extra}）{who_txt}。全文請點下方「原文」。"
    elif typ == "專區頁面":
        text = f"「{name}」由{unit_txt}負責{who_txt}。{_sentence(note)}詳細內容請點下方「原文」查看{unit_txt}的專區頁面。"
    elif typ == "系統":
        text = f"「{name}」是{unit_txt}的線上系統{who_txt}。{_sentence(note)}請點下方「原文」進入系統。"
    elif typ == "法規":
        text = f"「{name}」是{unit_txt}的規定{who_txt}。{_sentence(note)}全文請點下方「原文」。"
    elif note:  # 辦理須知等：先講怎麼辦，再講誰受理
        text = f"{_sentence(note)}「{name}」由{unit_txt}受理{who_txt}。"
    else:
        text = f"「{name}」由{unit_txt}受理{who_txt}。詳細內容請點下方「原文」。"
    hints = {FEATURE_HINTS[f.strip()] for f in str(feature or "").replace("／", "/").split("/")
             if f.strip() in FEATURE_HINTS} if for_students(who) else set()
    return text + "".join(sorted(hints))


def prose_from_old(content, name):
    """舊格式 (欄位一行一個) → 一句話；不是舊格式的原樣回傳"""
    lines = [l.strip() for l in str(content or "").split("\n") if l.strip()]
    fields, rest = {}, []
    for line in lines:
        key, sep, value = line.partition("：")
        if sep and key in FIELD_PREFIXES:
            fields[key] = value.strip()
        else:
            rest.append(line)
    if not fields.get("單位") and "對應功能" not in fields:
        return content
    if not any(k in fields for k in ("類型", "適用對象", "編號", "版本日期", "對應功能")):
        # 常見問答：「答案\n單位：xx」→「答案（承辦：xx）」
        return f"{_sentence(' '.join(rest))}（承辦：{fields['單位']}）" if rest else content
    return kb_prose(name, fields.get("單位", ""), fields.get("類型", ""), fields.get("適用對象", ""), " ".join(rest),
                    fields.get("編號", ""), fields.get("版本日期", ""), fields.get("對應功能", ""))


def kb_row(category_id, subcategory, name, parts, url, warn, sheet, doc_name=None):
    return {
        "category_id": category_id,
        "subcategory": cut(subcategory, 50, warn, "knowledge_base.subcategory 超過 50 字"),
        "keyword": cut(name, 255, warn, "knowledge_base.keyword 超過 255 字"),
        "official_term": cut(name, 255, warn, "knowledge_base.official_term 超過 255 字"),
        "content": prose_from_old("\n".join(p for p in parts if p), name) or name,
        "doc_name": cut(doc_name or name, 255, warn, "knowledge_base.doc_name 超過 255 字"),
        "url": cut(url or "", 500, warn, "knowledge_base.url 超過 500 字"),
        "_sheet": sheet,
    }


# ---------- 寫入 MySQL ----------

ONLINE_SYSTEMS_DDL = """
CREATE TABLE IF NOT EXISTS online_systems (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL COMMENT '系統名稱',
    office VARCHAR(100) NOT NULL DEFAULT '' COMMENT '負責單位',
    purpose VARCHAR(255) NOT NULL DEFAULT '' COMMENT '用途',
    description TEXT COMMENT '說明',
    url VARCHAR(500) NOT NULL DEFAULT '' COMMENT '系統網址',
    host VARCHAR(255) NOT NULL DEFAULT '' COMMENT '主機（網域）',
    related_feature VARCHAR(255) NOT NULL DEFAULT '' COMMENT '對應專題功能',
    source_url VARCHAR(500) NOT NULL DEFAULT '' COMMENT '資料來源頁',
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY uq_online_systems_name (name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='學校線上系統清單 (校園資料 Excel 匯入)'
"""


def connect():
    try:
        from dotenv import load_dotenv
        load_dotenv(os.path.join(ROOT, ".env"))
    except ImportError:
        pass
    import mysql.connector
    return mysql.connector.connect(host=(os.getenv("DB_HOST") or "127.0.0.1"), user=(os.getenv("DB_USER") or "root"),
                                   password=os.getenv("DB_PASSWORD", ""), database=(os.getenv("DB_NAME") or "smart_ukn"),
                                   port=int(os.getenv("DB_PORT") or 3306), charset="utf8mb4", connection_timeout=3)


def existing_keys(cur):
    cur.execute("SELECT item_id, business_name, COALESCE(form_download_url, '') FROM checklist_items")
    chk = {(b, u): i for i, b, u in cur.fetchall()}
    cur.execute("SELECT id, doc_name, url FROM knowledge_base")
    kb = {(d, u): i for i, d, u in cur.fetchall()}
    cur.execute("SHOW TABLES LIKE 'online_systems'")
    sys_ = {}
    if cur.fetchall():
        cur.execute("SELECT id, name FROM online_systems")
        sys_ = {n: i for i, n in cur.fetchall()}
    cur.execute("SELECT category_id FROM knowledge_categories")
    cats = {r[0] for r in cur.fetchall()}
    return chk, kb, sys_, cats


def apply(conn, checklist, kb, systems, only_new=False):
    """only_new=True：已經有的 (同名同連結) 不更新，只新增沒有的 —— 給後來的 migration 用，才不會蓋掉管理員在後台改過的內容"""
    cur = conn.cursor()
    chk_keys, kb_keys, sys_keys, cats = existing_keys(cur)
    backup = {"checklist_items": [], "knowledge_base": [], "online_systems": []}
    inserted = {"checklist_items": [], "knowledge_base": [], "online_systems": []}
    try:
        for cid, name, icon, order in NEW_CATEGORIES:
            if cid not in cats:
                cur.execute("INSERT INTO knowledge_categories (category_id, category_name, icon, sort_order) VALUES (%s,%s,%s,%s)",
                            (cid, name, icon, order))
        cur.execute(ONLINE_SYSTEMS_DDL)
        dcur = conn.cursor(dictionary=True)
        for r in checklist:
            vals = (r["category_id"], r["category_name"], r["business_name"], r["steps_json"], r["required_docs"],
                    r["form_download_url"], r["system_url"], r["audience"])
            item_id = chk_keys.get((r["business_name"], r["form_download_url"] or ""))
            if item_id and only_new:
                continue
            if item_id:
                dcur.execute("SELECT * FROM checklist_items WHERE item_id=%s", (item_id,))
                backup["checklist_items"].append(dcur.fetchone())
                cur.execute("UPDATE checklist_items SET category_id=%s, category_name=%s, business_name=%s, steps_json=%s, "
                            "required_docs=%s, form_download_url=%s, system_url=%s, audience=%s WHERE item_id=%s", vals + (item_id,))
            else:
                where, phone = office_location(r["category_name"])  # 依承辦單位填地點；以前沒填，全部變成教務處 A201
                cur.execute("INSERT INTO checklist_items (category_id, category_name, business_name, steps_json, required_docs, "
                            "form_download_url, system_url, audience, office_location, contact_phone) "
                            "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)", vals + (where, phone))
                inserted["checklist_items"].append(cur.lastrowid)
                chk_keys[(r["business_name"], r["form_download_url"] or "")] = cur.lastrowid
        for r in kb:
            vals = (r["category_id"], r["subcategory"], r["keyword"], r["official_term"], r["content"], r["doc_name"], r["url"])
            kid = kb_keys.get((r["doc_name"], r["url"]))
            if kid and only_new:
                continue
            if kid:
                dcur.execute("SELECT * FROM knowledge_base WHERE id=%s", (kid,))
                backup["knowledge_base"].append(dcur.fetchone())
                cur.execute("UPDATE knowledge_base SET category_id=%s, subcategory=%s, keyword=%s, official_term=%s, content=%s, "
                            "doc_name=%s, url=%s WHERE id=%s", vals + (kid,))
            else:
                cur.execute("INSERT INTO knowledge_base (category_id, subcategory, keyword, official_term, content, doc_name, url, page) "
                            "VALUES (%s,%s,%s,%s,%s,%s,%s,1)", vals)
                inserted["knowledge_base"].append(cur.lastrowid)
                kb_keys[(r["doc_name"], r["url"])] = cur.lastrowid
        for r in systems:
            vals = (r["name"], r["office"], r["purpose"], r["description"], r["url"], r["host"], r["related_feature"], r["source_url"])
            if only_new and r["name"] in sys_keys:
                continue
            if r["name"] in sys_keys:
                dcur.execute("SELECT * FROM online_systems WHERE id=%s", (sys_keys[r["name"]],))
                backup["online_systems"].append(dcur.fetchone())
            cur.execute("INSERT INTO online_systems (name, office, purpose, description, url, host, related_feature, source_url) "
                        "VALUES (%s,%s,%s,%s,%s,%s,%s,%s) ON DUPLICATE KEY UPDATE office=VALUES(office), purpose=VALUES(purpose), "
                        "description=VALUES(description), url=VALUES(url), host=VALUES(host), "
                        "related_feature=VALUES(related_feature), source_url=VALUES(source_url)", vals)
            if r["name"] not in sys_keys:
                inserted["online_systems"].append(cur.lastrowid)
                sys_keys[r["name"]] = cur.lastrowid
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    os.makedirs(os.path.join(ROOT, "tools", "import_logs"), exist_ok=True)
    log = os.path.join(ROOT, "tools", "import_logs", f"campus_import_{datetime.now():%Y%m%d_%H%M%S}.json")
    with open(log, "w", encoding="utf-8") as f:
        json.dump({"inserted_ids": inserted, "updated_before": backup}, f, ensure_ascii=False, indent=1, default=str)
    return inserted, backup, log


# ---------- 主程式 ----------

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("xlsx")
    ap.add_argument("--apply", action="store_true", help="真的寫入資料庫 (沒加就只預演)")
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    book = read_workbook(args.xlsx)
    checklist, kb, systems, warn = build(book)
    print(f"讀取 {args.xlsx}：{len(book)} 個分頁\n")
    print(f"checklist_items (申辦項目)：{len(checklist)} 筆")
    for s, n in collections.Counter(r["_sheet"] for r in checklist).items():
        print(f"   {s}：{n}")
    print(f"knowledge_base (規章與說明)：{len(kb)} 筆")
    for s, n in collections.Counter(r["_sheet"] for r in kb).items():
        print(f"   {s}：{n}")
    print(f"online_systems (線上系統，新表)：{len(systems)} 筆")
    print("knowledge_base 分類分布：", dict(sorted(collections.Counter(r["category_id"] for r in kb).items())))
    dup_c = [k for k, n in collections.Counter((r["business_name"], r["form_download_url"]) for r in checklist).items() if n > 1]
    dup_k = [k for k, n in collections.Counter((r["doc_name"], r["url"]) for r in kb).items() if n > 1]
    if dup_c or dup_k:
        print(f"Excel 內重複 (同名同連結，匯入後只會留一筆)：checklist {len(dup_c)} 組、knowledge_base {len(dup_k)} 組")
    for w, n in warn.items():
        print(f"⚠️ {w}：{n} 筆")

    try:
        conn = connect()
    except Exception as e:
        print(f"\n⚠️ 連不上 MySQL ({e.__class__.__name__})：無法比對資料庫裡已經有哪些，以上是 Excel 端的筆數。開好 MySQL 再跑一次預演。")
        if args.apply:
            sys.exit(1)
        return
    cur = conn.cursor()
    chk_keys, kb_keys, sys_keys, cats = existing_keys(cur)
    new_c = len({(r["business_name"], r["form_download_url"] or "") for r in checklist} - set(chk_keys))
    new_k = len({(r["doc_name"], r["url"]) for r in kb} - set(kb_keys))
    new_s = len({r["name"] for r in systems} - set(sys_keys))
    print(f"\n對照目前資料庫：")
    print(f"   checklist_items 新增 {new_c}、更新 {len(checklist) - new_c - len(dup_c)}（目前共 {len(chk_keys)} 筆）")
    print(f"   knowledge_base  新增 {new_k}、更新 {len(kb) - new_k - len(dup_k)}（目前共 {len(kb_keys)} 筆）")
    print(f"   online_systems  新增 {new_s}、更新 {len(systems) - new_s}（{'已存在' if sys_keys else '會新建這張表'}）")
    print(f"   knowledge_categories 新增分類：{[c[1] for c in NEW_CATEGORIES if c[0] not in cats] or '無'}")
    if not args.apply:
        print("\n這是預演，資料庫沒有任何改動。確認後加 --apply 才會寫入。")
        conn.close()
        return
    inserted, backup, log = apply(conn, checklist, kb, systems)
    conn.close()
    print(f"\n✅ 已寫入。新增：{ {k: len(v) for k, v in inserted.items()} }，更新前的舊資料備份：{ {k: len(v) for k, v in backup.items()} }")
    print(f"   紀錄檔 (含新增的 id，可用來復原)：{log}")


if __name__ == "__main__":
    main()
