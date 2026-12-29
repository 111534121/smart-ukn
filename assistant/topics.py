"""智慧搜尋「整理頁」：搜尋後先給一頁分好類、每項都是連結的清單，點進去才到原本的頁面。

定位 (12/14 老師意見)：以「資訊暨圖書中心」與「資訊管理科」的關鍵字為主；
其他處室的問題只給對的處室連結 (例如註冊組)，不再替其他處室加新資料。

- TOPICS：固定分類 (減免與就學貸款、獎助學金、資管科專題、實習、資圖中心、資管科)。
  每一類由「本站功能」(固定連結) + 「學校官網公告」(從知識庫依標題／網址挑出來) 組成，
  官網連結全部取自知識庫或 campus/source_pages.json，不自己編網址。
- OFFICE_LINKS：處室官方頁面 (測試會檢查每個網址都在 campus/source_pages.json 裡)。
- build_digest()：問題對到固定分類就用分類；對不到就把原本的搜尋結果分組，其他處室的問題只給處室連結。
"""
import re

# 處室 → 官方頁面 (取自 campus/source_pages.json；測試 test_office_links_come_from_official_source_pages 會核對)
OFFICE_LINKS = {
    "教務處註冊組": "https://daa.ukn.edu.tw/p/412-1021-565.php?Lang=zh-tw",
    "教務處課程與教學組": "https://daa.ukn.edu.tw/p/412-1021-566.php?Lang=zh-tw",
    "學務處生活輔導組": "https://ukn05.ukn.edu.tw/p/412-1003-3493.php?Lang=zh-tw",
    "學務處課外活動組": "https://ukn05.ukn.edu.tw/p/412-1003-1030.php?Lang=zh-tw",
    "學生輔導中心": "https://ukn05.ukn.edu.tw/p/450-1003-38642,c0.php?Lang=zh-tw",
    "通識教育中心": "https://cge.ukn.edu.tw/",
    "研究發展處": "https://tc.ukn.edu.tw/p/412-1020-2913.php?Lang=zh-tw",
    "總務處出納組": "https://ga.ukn.edu.tw/p/450-1022-3809,c1.php?Lang=zh-tw",
    "資訊暨圖書中心": "https://ils.ukn.edu.tw/",
    "圖書館": "https://library.ukn.edu.tw/",
    "資訊管理科": "https://im.ukn.edu.tw/p/412-1028-1193.php?Lang=zh-tw",
}
FOCUS_OFFICES = ("資訊暨圖書中心", "圖書館", "資訊管理科")

# 學雜費減免的身分別 (政府補助，不用還)；連到學務處「學雜費減免、低收免住宿申請」官方頁
# 第 4 欄：搜尋時的別稱 (打「身障」也要把「身心障礙」排第一)
TUITION_IDENTITIES = [
    ("低收入戶學生", "持低收入戶證明，可減免學雜費並免住宿費；本站可以線上申請", "/#low-income", ("低收入", "低收")),
    ("中低收入戶學生", "持中低收入戶證明，依規定減免部分學雜費", None, ("中低收入", "中低收", "中低")),
    ("身心障礙學生／身心障礙人士子女", "依障礙程度與家庭所得減免學雜費", None, ("身障", "身心障礙", "障礙", "殘障")),
    ("原住民族學生", "具原住民身分，依規定減免學雜費", None, ("原住民", "原民")),
    ("特殊境遇家庭子女", "持特殊境遇家庭證明，依規定減免部分學雜費", None, ("特殊境遇", "特境")),
    ("軍公教遺族、現役軍人子女", "依撫卹或現役證明，減免學雜費", None, ("遺族", "軍公教", "軍人", "撫卹")),
]
LOAN_WORDS = ("就學貸款", "助學貸款", "學貸", "就貸", "貸款", "對保")
TUITION_OFFICIAL = "https://ukn05.ukn.edu.tw/p/412-1003-4710.php?Lang=zh-tw"


def _host(url):
    m = re.match(r"https?://([^/]+)", str(url or ""))
    return m.group(1) if m else ""


def _rule_title(r):
    return str(r.get("official_term") or r.get("keyword") or "").strip()


def kb_items(rules, title_re=None, hosts=None, exclude_re=None, limit=6):
    """從知識庫挑出官網項目：標題符合 title_re、網址在 hosts 裡 (都可省略)；同標題只留一個"""
    out, seen = [], set()
    pat = re.compile(title_re) if title_re else None
    ex = re.compile(exclude_re) if exclude_re else None
    for r in rules:
        url, title = str(r.get("url") or ""), _rule_title(r)
        if r.get("feature") or not url.startswith("http") or not title or title in seen:
            continue
        if pat and not pat.search(title):
            continue
        if ex and ex.search(title):
            continue
        if hosts and _host(url) not in hosts:
            continue
        seen.add(title)
        content = str(r.get("content") or "").strip()
        out.append({"title": title, "desc": content[:60] + ("…" if len(content) > 60 else ""), "url": url, "kind": "官網"})
        if len(out) >= limit:
            break
    return out


def site(title, desc, url):
    return {"title": title, "desc": desc, "url": url, "kind": "本站"}


def office_item(name, contacts=()):
    c = next((x for x in contacts if x.get("office") == name), None)
    desc = f"{c['location']}，{c['phone']}" if c else "到處室官網看最新公告與聯絡方式"
    return {"title": name, "desc": desc, "url": OFFICE_LINKS.get(name, ""), "kind": "處室"}


# ---------- 固定分類 ----------
# triggers：問題裡出現就用這一類 (依順序比，前面的優先)；groups(rules, contacts) 產生分組
def _tuition(rules, contacts):
    loan = [{**it, "words": LOAN_WORDS} for it in kb_items(rules, r"就學貸款|就貸|對保", limit=4)]
    reduce = kb_items(rules, r"減免", exclude_re=r"獎學金", limit=4)
    return [
        {"name": "① 就學貸款", "desc": "自己向銀行貸款繳學費，畢業後再分期還；學校負責收件與對保文件",
         "items": [{**site("就學貸款線上申請", "對保後上傳對保單、撥款通知書 (自動遮蔽個資)，線上追蹤審核", "/#student-loan"),
                    "words": LOAN_WORDS}]
                  + loan + [{**office_item("學務處課外活動組", contacts), "words": LOAN_WORDS}]},
        {"name": "② 身分別學雜費減免", "desc": "符合身分由政府補助學雜費，不用還；每學期開學前後收件",
         "items": [{"title": t, "desc": d, "url": u or TUITION_OFFICIAL, "kind": "本站" if u else "官網", "words": w}
                   for t, d, u, w in TUITION_IDENTITIES] + reduce},
    ]


# 低收入戶、中低收入戶除了減免，還可以另外申請的助學金 (12/14：相關的都要列在底下，但要標明是助學金、不是減免)
AID_SEE_NOTICE = "申請時間、能否和學雜費減免同時領，詳見學校公告（點開看學務處官網）"
LOW_INCOME_AID = [
    # 申請時間、能不能和減免同時領每年可能變動：不寫死，一律「詳見學校公告」，項目本身連到學務處官網公告
    ("學產基金低收入戶助學金", "限低收入戶學生，教育部學產基金另外發給的助學金。" + AID_SEE_NOTICE,
     "https://ukn05.ukn.edu.tw/p/412-1003-4779.php?Lang=zh-tw"),
    ("大專校院弱勢學生助學計畫", "依家庭經濟狀況申請的助學金。" + AID_SEE_NOTICE,
     "https://ukn05.ukn.edu.tw/p/412-1003-1094.php?Lang=zh-tw"),
    ("弱勢生活助學金", "依家庭經濟狀況申請的助學金。" + AID_SEE_NOTICE,
     "https://ukn05.ukn.edu.tw/p/412-1003-4577.php?Lang=zh-tw"),
]


def _low_income_aid():
    return {"name": "也可以申請的助學金（這是助學金，不是減免）",
            "desc": "減免是少繳學雜費；助學金是另外發給你的錢，要另外申請",
            "items": [{"title": t, "desc": d, "url": u, "kind": "官網"} for t, d, u in LOW_INCOME_AID]}


def _tuition_pay(rules, contacts):
    """問到「繳學費」才多列這一組 (學雜費怎麼繳是出納組，不是減免)"""
    return {"name": "③ 繳學費", "desc": "學雜費繳費單、繳費方式與期限；有減免或貸款的人繳費金額會先扣掉",
            "items": [office_item("總務處出納組", contacts)]}


def _scholarship(rules, contacts):
    return [
        {"name": "本站：依成績自動比對", "desc": "系統依成績與操行判斷你符合哪些獎助學金；身分條件平台不讀取，由你自己勾選",
         "items": [site("獎助學金檢核", "看符合資格的項目、收藏、線上申請", "/#scholarship")]},
        {"name": "清寒與弱勢助學金", "desc": "依家庭經濟狀況補助，部分要搭配生活學習時數",
         "items": kb_items(rules, r"清寒|弱勢|助學金|午餐補助", exclude_re=r"簽到|減免", limit=6)},
        {"name": "獎學金", "desc": "依成績、表現或身分申請，名額與期限以公告為準",
         "items": kb_items(rules, r"獎學金|獎助學金", exclude_re=r"清寒|弱勢|簽收|合約|同意書", limit=6)},
        {"name": "承辦單位", "desc": "", "items": [office_item("學務處課外活動組", contacts)]},
    ]


def _project(rules, contacts):
    return [
        {"name": "本站：專題審查申請", "desc": "分組名單 → 指導老師確認 → 題目初審 → 期中 → 期末，線上送件與看評語",
         "items": [site("專題審查申請（資管科）", "送分組名單、上傳初審／期中／期末檔案、看老師評語", "/#projects"),
                   site("專題審查完成率", "各階段完成率與公告結果", "/#projects")]},
        {"name": "資管科專題辦法", "desc": "專題選修、指導與評定的規定",
         "items": kb_items(rules, r"專題", hosts=("im.ukn.edu.tw", "oes3.im.ukn.edu.tw"), limit=6)},
        {"name": "承辦單位", "desc": "", "items": [office_item("資訊管理科", contacts)]},
    ]


def _internship(rules, contacts):
    return [
        {"name": "本站：實習志願與履歷", "desc": "填實習志願序 (最多 5 個)、上傳履歷 (個資自動遮蔽)",
         "items": [site("實習志願序與履歷上傳", "資管科實習單位志願、履歷", "/#internship")]},
        {"name": "資管科與研發處實習資訊", "desc": "",
         "items": kb_items(rules, r"實習", hosts=("im.ukn.edu.tw", "tc.ukn.edu.tw"), limit=6)
                  + [office_item("研究發展處", contacts), office_item("資訊管理科", contacts)]},
    ]


def _ils(rules, contacts):
    return [
        {"name": "資訊暨圖書中心", "desc": "校園網路、帳號密碼、電腦教室與自學中心",
         "items": kb_items(rules, hosts=("ils.ukn.edu.tw",), limit=6) + [office_item("資訊暨圖書中心", contacts),
                  site("自學中心與電腦教室位置", "第一教學大樓 C3010 自學中心", "/#map")]},
        {"name": "圖書館", "desc": "借還書、館際合作、借書證",
         "items": kb_items(rules, hosts=("library.ukn.edu.tw",), limit=6) + [office_item("圖書館", contacts)]},
    ]


def _im(rules, contacts):
    return [
        {"name": "資管科公告與辦法", "desc": "",
         "items": kb_items(rules, hosts=("im.ukn.edu.tw", "oes3.im.ukn.edu.tw"), limit=8)},
        {"name": "本站：資管科學生常用", "desc": "",
         "items": [site("專題審查申請", "分組、初審、期中、期末", "/#projects"),
                   site("實習志願序與履歷", "填志願、傳履歷", "/#internship"),
                   site("教室與櫃子租借", "資管科電腦教室、專題會議室", "/#rent")]},
        {"name": "承辦單位", "desc": "", "items": [office_item("資訊管理科", contacts)]},
    ]


TOPICS = [
    {"key": "tuition", "title": "學雜費減免與就學貸款",
     "note": "減免分兩類：① 就學貸款 (自己貸款抵學費) ② 身分別學雜費減免 (政府補助)。獎學金、清寒助學金是另一類。",
     "triggers": ("減免", "學雜費", "學費", "就學貸款", "學貸", "就貸", "貸款", "對保", "低收", "中低收", "身障", "身心障礙", "障礙",
                  "原住民", "原民", "特殊境遇", "特境", "遺族", "軍公教", "身分別", "身份別", "特殊身分", "特殊身份", "特殊生"),
     "groups": _tuition, "related": [("獎學金與助學金", "獎學金")],
     "hide_features": ("獎助學金檢核",)},  # 「助學貸款」跟「獎助學金」只差一個字，詳細結果不要混進去
    {"key": "scholarship", "title": "獎學金與助學金",
     "note": "依成績、表現或家庭經濟狀況申請；學雜費減免、就學貸款是另一類。",
     "triggers": ("獎學金", "助學金", "獎助", "清寒", "弱勢"),
     "groups": _scholarship, "related": [("學雜費減免與就學貸款", "減免")]},
    {"key": "project", "title": "資管科專題",
     "note": "", "triggers": ("專題",), "groups": _project, "related": [("實習志願與履歷", "實習")]},
    {"key": "internship", "title": "實習志願與履歷",
     "note": "", "triggers": ("實習", "履歷", "志願序"), "groups": _internship, "related": [("資管科專題", "專題")]},
    {"key": "ils", "title": "資訊暨圖書中心與圖書館",
     "note": "",
     "triggers": ("資圖", "圖資", "資訊中心", "網路", "wifi", "無線", "帳號", "密碼", "信箱", "email", "印表", "列印",
                  "電腦教室", "自學中心", "圖書館", "借書", "還書", "館際", "軟體", "授權", "office"),
     "groups": _ils, "related": [("資管科", "資管科")]},
    {"key": "im", "title": "資訊管理科",
     "note": "", "triggers": ("資管", "資訊管理", "科辦"), "groups": _im, "related": [("資訊暨圖書中心", "資圖中心")]},
]


def match_topic(question):
    q = str(question or "").lower().replace(" ", "").replace("-", "")
    return next((t for t in TOPICS if any(w in q for w in t["triggers"])), None)


def _clean(groups):
    """拿掉空的分組、同一個網址只出現一次"""
    seen, out = set(), []
    for g in groups:
        items = []
        for it in g["items"]:
            key = (it["title"], it["url"])
            if not it["url"] or key in seen:
                continue
            seen.add(key)
            items.append(it)
        if items:
            out.append({**g, "items": items})
    return out


def build_digest(question, rules_all, contacts, flows=(), rules=(), office_names=()):
    """回傳整理頁 {title, note, groups:[{name, desc, items:[{title, desc, url, kind}]}], related:[{label, q}], topic}；
    沒有東西可以列時回 None (畫面就直接顯示原本的搜尋結果)"""
    topic = match_topic(question)
    if topic:
        q = str(question or "").lower().strip()
        raw = topic["groups"](rules_all, contacts)
        if topic["key"] == "tuition" and any(w in q for w in ("繳", "學費", "繳費")):
            raw.append(_tuition_pay(rules_all, contacts))
        groups = _clean(raw)
        # 跟搜尋字直接相關的排前面 (例如「借書」：圖書館那一組、借閱辦法先列)
        # 指名某個身分別／貸款 (「身障」→ 身心障礙)；對到的字越長越準 (「中低收入戶」排中低收，不是低收)
        word_len = lambda it: max((len(w) for w in it.get("words") or () if w in q), default=0)
        word_hit = lambda it: word_len(it) > 0
        hit = lambda it: q and (q in it["title"].lower() or q in it["desc"].lower())
        for g in groups:
            g["items"].sort(key=lambda it: (-word_len(it), 0 if hit(it) else 1))
        if any(g["name"][:1] in "①②③" for g in groups):
            # 有編號的照編號順序；只有指名某個身分或貸款時，那一組移到最前面 (「減免」這種總稱維持 ①②)
            groups.sort(key=lambda g: 0 if any(word_hit(it) for it in g["items"]) else 1)
        else:
            groups.sort(key=lambda g: 0 if any(hit(it) for it in g["items"]) else 1)
        for g in groups:
            for it in g["items"]:
                it.pop("words", None)
        if topic["key"] == "tuition" and "低收" in q:  # 低收入戶、中低收入戶：身分別減免那組後面接助學金
            at = next((i + 1 for i, g in enumerate(groups) if g["name"].startswith("②")), len(groups))
            groups.insert(at, _low_income_aid())
        if groups:
            return {"topic": topic["key"], "title": topic["title"], "note": topic["note"], "groups": groups,
                    "hide_features": list(topic.get("hide_features") or ()),
                    "related": [{"label": lbl, "q": q} for lbl, q in topic["related"]]}
    # 對不到固定分類：本站功能照列；其他處室的問題只給處室連結 (不列其他處室的規章細節)
    features = [site(r["title"], r.get("excerpt", "")[:60], r["url"]) for r in rules if r.get("feature") and r.get("url")]
    offices = [office_item(n, contacts) for n in office_names if n in OFFICE_LINKS]
    groups = []
    if offices:
        groups.append({"name": "承辦處室", "desc": "這類問題請直接看處室官網或洽詢", "items": offices})
    if features:
        groups.append({"name": "本站可以辦的功能", "desc": "", "items": features})
    if not offices:
        kb = [{"title": r["title"], "desc": (r.get("excerpt") or "")[:60], "url": r["url"], "kind": "官網"}
              for r in rules if not r.get("feature") and str(r.get("url") or "").startswith("http")][:6]
        if kb:
            groups.append({"name": "學校官網公告與規定", "desc": "", "items": kb})
    groups = _clean(groups)
    if not groups:
        return None
    return {"topic": "", "title": f"「{question}」相關項目", "note": "", "groups": groups, "related": []}
