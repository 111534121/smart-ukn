"""智慧搜尋「回答卡」(12/19 交辦二；規則照試算表「智慧搜尋回答規則」分頁)

搜尋結果最上面先給一張回答卡：第一句直接回答，下面放細節，最後一行是承辦單位、地點、分機。
- 問題類型：QUESTION_TYPES (21 種裡的 16 種有判斷順序；一題符合好幾種時，順序數字小的當回答卡，其他放「猜你想知道」)
- 特殊狀況：只打主題、對不到主題、其他處室的事、資料庫沒資料、只有連結
- 主題：CARD_TOPICS (獎學金、學雜費減免與就學貸款、請假、專題、實習、推薦選課、找老師／地點、畢業學分、LINE)
  每個主題的「猜你想知道」追問、承辦單位、資料來源都寫在這裡的設定
- 回答一律取自資料庫既有資料 (申辦流程、規章、獎學金比對、期限、處室聯絡、地圖) 或本站程式本身的規則
  (例如請假最多回溯幾天)；資料庫沒有的數字、日期、規定不猜，第一句寫「本站沒有這項資料」或「學校還沒公告」
- 個人化：用目前登入者的身分呼叫本站既有的 API (ctx.get)，權限檢查完全沿用原本那支 API，
  所以老師看不到非導師班、家長只看到綁定的孩子；沒登入 (訪客) 不做任何個人化
- 不靠 AI：規則加資料庫組出回答，沒網路也能用；畫面不寫「AI」
"""
import re
from datetime import date, datetime

from campus import scholarship_offices

from . import credits

# ---------- 問題類型 (試算表 A～G 欄) ----------
# key, 名稱, 判斷順序, 關鍵字, 先拿掉再比的字 (例：「差在哪」不算「在哪裡」)
QUESTION_TYPES = [
    ("status", "我的狀態", 1, ("我的", "進度", "審核到哪", "通過了嗎", "還差", "我還缺"), ()),
    ("consequence", "後果", 2, ("會怎樣", "會被", "會不會被", "超過會", "超過的話", "沒交", "逾期", "後果"), ()),
    ("trouble", "出狀況", 3, ("掉了", "不見", "遺失", "弄丟", "丟了", "壞了", "錯了", "忘記", "被退件", "退件", "被退回", "沒通過"), ()),
    # 不用單一個「退」「換」(免得「退件」「交換學生」被判成這類)；「改善」不算
    ("change", "取消／修改", 4, ("取消", "撤回", "修改", "更改", "改", "換班", "換課", "更換", "退選", "退出"), ("改善",)),
    # 句子裡有「幾、多少」時讓給「多少」(classify)，例：「暑修可以申請幾學分」
    ("eligibility", "資格", 5, ("符合", "資格", "條件", "能申請", "可以申請", "能不能申請", "可不可以申請"), ()),
    # 「還是」要前後各有一個主題才算 (_compares_topics)，例：「重修還是補修」；「請假還是要附證明嗎」不算
    ("compare", "比較", 6, ("差別", "差在哪", "哪個好", "哪一個", "比較", "不同"), ()),
    ("when", "什麼時候", 7, ("何時", "什麼時候", "哪時候", "啥時候", "期限", "截止", "幾號", "哪天"), ()),
    ("hours", "開放時間", 8, ("幾點", "開到", "營業", "開放時間"), ()),
    ("amount", "多少", 9, ("多少", "多久", "金額", "幾學分", "幾天", "幾次", "要錢", "費用", "收費", "免費"), ()),
    ("prepare", "要準備什麼", 10, ("準備", "文件", "帶什麼", "附件", "要帶", "需要哪些"), ()),
    ("form", "下載表單", 11, ("表單", "申請書", "下載", "哪裡拿", "格式", "範本"), ()),
    ("who", "找誰", 12, ("找誰", "誰負責", "承辦", "電話", "分機", "誰簽"), ()),
    ("where", "在哪裡", 13, ("在哪", "哪裡", "哪一間", "幾樓", "位置", "怎麼去"), ("差在哪",)),
    ("what", "是什麼", 14, ("是什麼", "什麼意思", "是啥", "啥意思"), ("什麼時候", "是啥時候")),
    ("yesno", "是非題", 15, ("可以", "能不能", "會不會", "要不要", "是不是", "嗎"), ()),
    ("how", "怎麼辦", 16, ("怎麼", "如何", "流程", "申請", "辦理"), ()),
]
SPECIAL_TYPES = {
    "only_topic": "只打主題", "no_topic": "對不到主題", "other_office": "其他處室的事",
    "no_data": "資料庫沒資料", "link_only": "只有連結", "privacy": "別人的資料",
}
TYPE_LABEL = {k: label for k, label, *_ in QUESTION_TYPES} | SPECIAL_TYPES
TYPE_ORDER = {k: order for k, _, order, *_ in QUESTION_TYPES}
# 找主題詞時要拿掉的字：各類型的關鍵字，加上要看前後文才算類型的「還是」「超過」
TYPE_WORDS = [w for _, _, _, words, _ in QUESTION_TYPES for w in words] + ["還是", "超過"]

DISCLAIMER = "搜尋結果整理自學校公告與規章，實際規定以各處室最新公告為準。"
MAX_FOLLOWUPS = 5
FILLER = re.compile(r"請問|太多|我想要|我想|我要|想要|一下|的|了|呢|吧|啊|？|\?|！|!|，|,|。|\s")


ASKS_NUMBER = re.compile(r"幾(?!乎)|多少")
# 「A 還是 B」能拿來比的主題：回答卡的主題詞 (不含地點類的「處、組、樓」)，加上常拿來比、但沒有專屬主題的事
COMPARE_EXTRA = ("休學", "退學", "復學", "轉系", "轉學", "停修", "退選", "加選", "抵免", "暑修", "寒修", "二技", "升學", "就業",
                 "住宿", "宿舍", "外宿", "通勤")


def _compares_topics(q):
    """「還是」前後各有一個不同的主題才算比較；用「嗎」結尾的是在確認一件事，不是二選一"""
    before, sep, after = re.sub(r"\s", "", q).lower().partition("還是")
    if not sep or re.search(r"嗎[？?。!！]*$", after):
        return False
    words = [w for t in CARD_TOPICS if not t.get("needs_place") for w in t["triggers"]] + list(COMPARE_EXTRA)
    left, right = {w for w in words if w in before}, {w for w in words if w in after}
    return bool(left and right and left != right)


def classify(question):
    """回傳符合的類型 key，依判斷順序排好 (數字小的在前)"""
    q = str(question or "")
    hits = []
    for key, _, order, words, excludes in QUESTION_TYPES:
        text = q
        for ex in excludes:
            text = text.replace(ex, "")
        if any(w in text for w in words) or (key == "compare" and _compares_topics(q)):
            hits.append((order, key))
    if ASKS_NUMBER.search(q) and (TYPE_ORDER["eligibility"], "eligibility") in hits:  # 「資格」讓給「多少」
        hits.remove((TYPE_ORDER["eligibility"], "eligibility"))
        hits = list({*hits, (TYPE_ORDER["amount"], "amount")})
    return [k for _, k in sorted(hits)]


def core_words(question):
    """拿掉類型詞與贅字，剩下主題詞 (例：「兵役緩徵怎麼辦」→「兵役緩徵」)"""
    q = str(question or "")
    for w in sorted(TYPE_WORDS, key=len, reverse=True):
        q = q.replace(w, " ")
    return FILLER.sub("", q).strip()


# ---------- 身分 ----------
STAFF_ROLES = ("行政人員", "教職員", "內容管理人員", "處室承辦", "科助", "管理員", "系統管理員", "住宿管理員")


def role_group(role):
    if role == "學生":
        return "student"
    if role == "家長":
        return "parent"
    if role == "老師":
        return "teacher"
    if role in STAFF_ROLES:
        return "staff"
    return "visitor"  # 沒登入、訪客


class Ctx:
    """一次搜尋的情境：身分、呼叫本站 API (同一個請求內快取)、資料庫資料"""

    def __init__(self, role, deps, found=None, today=None, username="", full_name=""):
        self.role = role or ""
        self.group = role_group(role)
        self.deps = deps
        self.found = found or {"flows": [], "rules": [], "terms": []}
        self.today = today or date.today()
        self.username = username or ""
        self.full_name = full_name or ""
        self._cache = {}

    @property
    def logged_in(self):
        return self.group != "visitor"

    def get(self, path, public=False):
        """用目前登入者身分呼叫本站 GET API；不能看或出錯回 None (權限由那支 API 自己判斷)。
        沒登入只能讀 public=True 的 (申請說明這類公開設定)"""
        if not (self.logged_in or public) or not hasattr(self.deps, "internal_get"):
            return None
        if path not in self._cache:
            try:
                self._cache[path] = self.deps.internal_get(path)
            except Exception:  # 個人資料讀不到就當沒有，回答卡改給通用說明
                self._cache[path] = None
        return self._cache[path]

    def data(self, path):
        """API 回傳的 data 欄位 (沒有 data 就整包)"""
        res = self.get(path)
        if not isinstance(res, dict) or res.get("status") == "error":
            return None
        return res.get("data", res)


# ---------- 共用小工具 ----------
WEEK = "一二三四五六日"


def md(d):
    """2026-12-24 → 12/24（四）"""
    try:
        x = datetime.strptime(str(d)[:10], "%Y-%m-%d").date()
    except ValueError:
        return str(d)
    return f"{x.month}/{x.day}（{WEEK[x.weekday()]}）"


def days_left(d, today):
    try:
        return (datetime.strptime(str(d)[:10], "%Y-%m-%d").date() - today).days
    except ValueError:
        return None


def split_docs(text):
    """required_docs 字串 → 文件清單 (拿掉「申請方式：」「來源：」這類說明行)"""
    lines = [ln.strip() for ln in str(text or "").splitlines()]
    lines = [ln for ln in lines if ln and not re.match(r"^(申請方式|來源|依|另有)", ln)]
    items = [x.strip() for ln in lines for x in re.split(r"[、，,；;]", ln)]
    return [x for x in items if x and len(x) <= 40]


def first_sentence(text, limit=90):
    """規章內容的第一句 (到句號為止)"""
    t = re.sub(r"\s+", " ", str(text or "")).strip()
    m = re.match(r"(.+?[。！？])", t)
    s = m.group(1) if m else t
    return s if len(s) <= limit else s[:limit] + "…"


def short_step(s, limit=16):
    s = re.sub(r"^按「[^」]*」", "", str(s)).strip() or str(s)
    return s if len(s) <= limit else s[:limit] + "…"


def flow_office(f):
    return re.sub(r"\s+", "", str(f.get("category_name") or ""))


def is_ukn(url):
    return bool(re.match(r"https?://([a-z0-9-]+\.)*ukn\.edu\.tw", str(url or ""), re.I))


def official_link(url, office=""):
    """官網按鈕：學校網域寫「前往學校官網」，外部寫「前往外部網站：網域」"""
    if not url:
        return None
    if is_ukn(url):
        return {"label": "前往學校官網", "url": url, "kind": "external"}
    host = re.sub(r"^https?://", "", url).split("/")[0]
    return {"label": f"前往外部網站：{host}", "url": url, "kind": "external"}


LOGIN = {"label": "登入", "url": "/login", "kind": "login"}


def contact_for(office, deps, flows=()):
    """承辦資訊：處室聯絡表 → 申辦流程裡同處室的地點、電話、時間；都沒有回 None"""
    office = str(office or "").replace(" ", "")
    if not office:
        return None
    for c in getattr(deps, "card_contacts", None) or getattr(deps, "contacts", None) or []:
        name = str(c.get("office") or "").replace(" ", "")
        if name and (name == office or name in office or office in name):
            return {"office": c["office"], "location": c.get("location", ""), "phone": c.get("phone", ""), "hours": c.get("hours", "")}
    pool = list(flows) + list(_all_flows(deps))
    for f in pool:
        cat = flow_office(f)
        if cat and (office in cat or cat in office) and (f.get("office_location") or f.get("contact_phone")):
            return {"office": office, "location": f.get("office_location") or "", "phone": f.get("contact_phone") or "",
                    "hours": f.get("office_hours") or ""}
    return None


def office_in(question, ctx):
    """問題裡直接講到處室 (例：「註冊組幾點上班」)"""
    q = re.sub(r"資管科(?!科助)", "資訊管理科", str(question or "").replace(" ", ""))
    for c in getattr(ctx.deps, "card_contacts", None) or getattr(ctx.deps, "contacts", None) or []:
        name = str(c.get("office") or "").replace(" ", "")
        short = re.sub(r"^(教務處|學務處|總務處)", "", name)
        if name in q or (len(short) >= 3 and short in q):
            same = next((f for f in _all_flows(ctx.deps) if name in flow_office(f) and f.get("office_hours")), {})
            return {"office": c["office"], "location": c.get("location", ""), "phone": c.get("phone", ""), "hours": c.get("hours") or same.get("office_hours", "")}
    return None


def flow_contact(f):
    if not f:
        return None
    if "資訊管理" in flow_office(f):  # 資管科的流程都是表單送件 → 科助
        return dict(scholarship_offices.IM_ASSISTANT)
    return {"office": str(f.get("category_name") or "").replace(" ", ""), "location": f.get("office_location") or "",
            "phone": f.get("contact_phone") or "", "hours": f.get("office_hours") or ""}


def _all_flows(deps):
    try:
        return deps.load_checklists() or []
    except Exception:
        return []


def pick_flows(deps, name_re=None, office_re=None, ids=()):
    out = []
    for f in _all_flows(deps):
        if ids and f.get("item_id") in ids:
            out.append(f)
            continue
        if name_re and re.search(name_re, str(f.get("business_name") or "")) and \
                (not office_re or re.search(office_re, flow_office(f))):
            out.append(f)
    if ids:
        order = {i: n for n, i in enumerate(ids)}
        out.sort(key=lambda f: order.get(f.get("item_id"), 99))
    return out


def steps_card(f, lead=None):
    steps = [str(s) for s in (f.get("steps_json") or []) if str(s).strip()]
    if not steps:
        return None
    first = lead or f"共 {len(steps)} 步：" + " → ".join(short_step(s) for s in steps[:5]) + ("…" if len(steps) > 5 else "") + "。"
    return {"first": first, "steps": steps}


def rule_title(r):
    return str(r.get("official_term") or r.get("keyword") or "").strip()


def rule_source(r):
    if not r:
        return None
    return {"title": rule_title(r), "doc": r.get("doc_name") or "", "url": r.get("url") or ""}


# ---------- 主題設定 ----------
# triggers：問題裡出現就是這個主題 (依順序，前面優先)
# office：承辦單位 (承辦資訊那一行)；flows：資料庫申辦流程怎麼挑
# student_only：在校生的申請 (訪客問「怎麼辦」改成「這是在校生的申請，流程是…」，不給線上申請按鈕)
# im_forms：資管科內部表單 (訪客不給下載連結)
# followups：猜你想知道 {身分: [(按鈕文字, 實際問的問題)]}；student 是預設
CARD_TOPICS = [
    {"key": "line", "title": "LINE 綁定與指令", "triggers": ("line", "綁定"),
     "triggers_re": r"(?<![a-z])line(?![a-z])|^綁定", "office": "資訊管理科",
     "student_only": False, "login_needed": True, "tab": "/",
     "followups": {
         "student": [("怎麼綁定", "LINE 怎麼綁定"), ("可以輸入什麼", "LINE 可以輸入什麼指令"), ("我綁定了嗎", "我的 LINE 綁定了嗎"), ("綁定碼多久有效", "LINE 綁定碼要多久內輸入"),
                     ("可以換 LINE 帳號嗎", "LINE 可以換帳號嗎"), ("找誰問", "LINE 綁定找誰")],
         "visitor": [("怎麼綁定", "LINE 怎麼綁定"), ("可以輸入什麼", "LINE 可以輸入什麼指令"), ("找誰問", "LINE 綁定找誰")]}},
    {"key": "tuition", "title": "學雜費減免與就學貸款",
     "triggers": ("減免", "學雜費", "學費", "就學貸款", "學貸", "就貸", "助學貸款", "貸款", "對保", "低收", "身障", "原住民"),
     "office": "學務處課外活動組", "student_only": False, "tab": "/#student-loan",
     "followups": {
         "student": [("怎麼申請就學貸款", "就學貸款怎麼申請"), ("要準備什麼", "就學貸款要準備什麼"), ("什麼時候截止", "就學貸款什麼時候截止"),
                     ("我的申請到哪了", "我的就學貸款申請進度"), ("找誰問", "就學貸款找誰")],
         "visitor": [("怎麼申請", "就學貸款怎麼申請"), ("要準備什麼", "就學貸款要準備什麼"), ("找誰問", "就學貸款找誰")]}},
    {"key": "scholarship", "title": "獎學金", "triggers": ("獎學金", "助學金", "獎助", "書卷獎", "清寒", "弱勢", "急難救助"),
     # 沒指定哪一種 → 課外活動組；指定的照試算表 B 欄 (campus/scholarship_offices.py)
     "office": "學務處課外活動組", "student_only": False,
     "tab": "/#scholarship",
     "followups": {
         "student": [("我可以申請哪些", "我可以申請哪些獎學金"), ("需要準備什麼", "獎學金要準備什麼"), ("怎麼申請", "獎學金怎麼申請"),
                     ("什麼時候截止", "獎學金什麼時候截止"), ("找誰問", "獎學金找誰")],
         "teacher": [("導師班誰符合", "我可以申請哪些獎學金"), ("怎麼申請", "獎學金怎麼申請"), ("找誰問", "獎學金找誰")],
         "parent": [("孩子可以申請哪些", "我可以申請哪些獎學金"), ("什麼時候截止", "獎學金什麼時候截止"), ("找誰問", "獎學金找誰")],
         "visitor": [("有哪些獎學金", "我可以申請哪些獎學金"), ("怎麼申請", "獎學金怎麼申請"), ("找誰問", "獎學金找誰")]}},
    {"key": "leave", "title": "請假", "triggers": ("請假", "假單", "病假", "事假", "公假", "喪假", "心理假", "生理假", "補請", "銷假", "發燒", "感冒", "流感", "確診"),
     "office": "學務處生活輔導組", "student_only": True, "flow_ids": (2,), "tab": "/",
     "followups": {
         "student": [("可以事後補嗎", "請假可以事後補嗎"), ("要準備什麼", "請假要準備什麼"), ("我的假單到哪了", "我的請假進度"),
                     ("送出後可以撤回嗎", "請假送出後可以撤回嗎"), ("一次最多請幾天", "請假最多可以請幾天")],
         "teacher": [("我有幾件要簽", "請假"), ("可以事後補嗎", "請假可以事後補嗎"), ("找誰問", "請假找誰")],
         "staff": [("目前有幾件", "請假"), ("可以事後補嗎", "請假可以事後補嗎"), ("找誰問", "請假找誰")],
         "parent": [("孩子的假單", "我的請假進度"), ("可以事後補嗎", "請假可以事後補嗎"), ("找誰問", "請假找誰")],
         "visitor": [("可以事後補嗎", "請假可以事後補嗎"), ("找誰問", "請假找誰")]}},
    {"key": "internship", "title": "實習", "triggers": ("實習", "志願序", "履歷"),
     "office": "資管科科助", "student_only": True, "im_forms": True, "flow_ids": (301, 302, 303, 304, 305, 306, 307, 308),
     "tab": "/#internship",
     "followups": {
         "student": [("怎麼申請", "實習志願怎麼申請"), ("我的志願審核到哪", "我的實習志願審核到哪了"), ("送出後可以改嗎", "實習志願送出後可以改嗎"),
                     ("要準備什麼", "實習要準備什麼"), ("表單下載", "實習表單下載")],
         "teacher": [("我有幾件要審", "實習"), ("怎麼退回並寫意見", "實習志願怎麼退回"), ("找誰問", "實習找誰")],
         "staff": [("目前有幾份", "實習"), ("怎麼匯出彙整表", "實習志願彙整怎麼匯出"), ("實習單位怎麼維護", "實習單位怎麼修改")],
         "parent": [("有什麼要我簽", "實習"), ("找誰問", "實習找誰")],
         "visitor": [("流程是什麼", "實習怎麼申請"), ("找誰問", "實習找誰")]}},
    {"key": "project", "title": "專題", "triggers": ("專題",), "office": "資管科科助", "student_only": True, "im_forms": True,
     "flow_ids": (309, 310, 312, 313, 314, 315, 316, 317), "tab": "/#projects",
     "followups": {
         "student": [("怎麼申請", "專題怎麼申請"), ("我的專題進度", "我的專題進度"), ("一組幾人", "專題一組要多少人"),
                     ("表單下載", "專題表單下載"), ("找誰問", "專題找誰")],
         "teacher": [("我指導幾組", "專題"), ("找誰問", "專題找誰")],
         "visitor": [("流程是什麼", "專題怎麼申請"), ("找誰問", "專題找誰")]}},
    {"key": "exchange", "title": "交換學生", "triggers": ("交換學生", "交換生"), "office": "國際暨兩岸事務處", "student_only": False, "tab": "/",
     "followups": {"student": [("怎麼申請", "交換學生怎麼申請"), ("要準備什麼", "交換學生要準備什麼"), ("找誰問", "交換學生找誰")]}},
    # 「學分」不等於「畢業學分」：暑修、每學期、通識、輔系、學分費、單一科目都在這裡 (credits.py 分類)
    {"key": "credits", "title": "修課學分", "triggers": ("修課學分", "學分上限", "暑修學分", "通識學分", "學分費"),
     "match": credits.credit_kind, "office": "教務處課程與教學組", "student_only": False, "tab": "/#course-plan",
     "followups": {
         "student": [("每學期可以修幾學分", "每學期可以修幾學分"), ("暑修可以修幾學分", "暑修可以修幾學分"), ("通識要修幾學分", "通識要修幾學分"),
                     ("我還差幾學分", "我還差幾學分"), ("找誰問", "修課學分找誰")],
         "teacher": [("每學期可以修幾學分", "每學期可以修幾學分"), ("暑修可以修幾學分", "暑修可以修幾學分"), ("通識要修幾學分", "通識要修幾學分"),
                     ("找誰問", "修課學分找誰")]}},
    {"key": "retake", "title": "推薦選課（重補修）",
     "triggers": ("重補修", "重修", "補修", "推薦選課", "選課輔導", "擋修", "寒暑修"),
     "office": "教務處課程與教學組", "student_only": True, "flow_ids": (37, 23), "tab": "/#retake",
     "followups": {
         "student": [("我要重補修哪些", "我的重補修"), ("重修和補修差在哪", "重修和補修差在哪"), ("擋修是什麼", "擋修是什麼"),
                     ("重補修單下載", "重補修單下載"), ("找誰問", "重補修找誰")],
         "teacher": [("怎麼幫學生跑推薦選課", "推薦選課"), ("擋修是什麼", "擋修是什麼"), ("找誰問", "重補修找誰")],
         "visitor": [("重修和補修差在哪", "重修和補修差在哪"), ("擋修是什麼", "擋修是什麼")]}},
    {"key": "graduation", "title": "畢業學分", "triggers": ("畢業", "學分"),
     "match": credits.is_graduation, "office": "教務處註冊組", "student_only": False,
     "flow_ids": (4,), "tab": "/#graduation",
     "followups": {
         "student": [("畢業要幾學分", "畢業要幾學分"), ("我還差幾學分", "我還差幾學分"), ("畢業審查怎麼辦", "畢業學分審查怎麼辦"),
                     ("找誰問", "畢業學分找誰")],
         "teacher": [("導師班幾人達標", "畢業學分"), ("畢業要幾學分", "畢業要幾學分")],
         "visitor": [("畢業要幾學分", "畢業要幾學分"), ("找誰問", "畢業學分找誰")]}},
    {"key": "place", "title": "找老師／地點",
     "triggers": ("老師", "辦公室", "研究室", "教室", "大樓", "樓", "科辦", "地圖", "處", "組", "中心", "圖書館"),
     "office": "", "student_only": False, "tab": "/#map", "needs_place": True,
     "followups": {"student": [("在地圖上看", "")]}},
]
TOPIC_BY_KEY = {t["key"]: t for t in CARD_TOPICS}


def match_card_topic(question, places=()):
    q = str(question or "").lower().replace(" ", "")
    for t in CARD_TOPICS:
        if t.get("needs_place"):
            if places and any(w in q for w in t["triggers"]):
                return t
            continue
        if t.get("match"):
            if t["match"](q):
                return t
            continue
        if re.search(t["triggers_re"], q) if t.get("triggers_re") else any(w in q for w in t["triggers"]):
            return t
    return None


def topic_flows(topic, ctx):
    if topic.get("flow_ids"):
        return pick_flows(ctx.deps, ids=topic["flow_ids"])
    if topic.get("flow_re"):
        return pick_flows(ctx.deps, topic["flow_re"], topic.get("flow_office_re"))
    return []


# ---------- 回答卡 ----------
def new_card(topic, qtype, first, **kw):
    card = {"topic": topic["key"] if topic else "", "topic_title": topic["title"] if topic else "",
            "type": qtype, "type_label": TYPE_LABEL.get(qtype, ""), "first": first,
            "lines": [], "steps": [], "table": [], "actions": [], "contact": None, "source": None, "followups": []}
    card.update({k: v for k, v in kw.items() if v is not None})
    return card


def no_data(topic, ctx, what="這項資料", contact=None):
    contact = contact or (contact_for(topic["office"], ctx.deps) if topic and topic.get("office") else None)
    who = f"，請洽{contact['office']}" if contact else ""
    return new_card(topic, "no_data", f"本站沒有{what}{who}。", contact=contact)


def not_announced(topic, ctx, contact=None):
    contact = contact or (contact_for(topic["office"], ctx.deps) if topic and topic.get("office") else None)
    who = f"，請洽{contact['office']}" if contact else ""
    lead = "學校還沒公告" if topic else "本站沒有查到公告的日期"
    return new_card(topic, "no_data", f"{lead}{who}。", contact=contact)


def need_login(topic):
    return new_card(topic, "status", "這需要登入才能看。", actions=[LOGIN], login_required=True)


# ---------- 各主題的回答 ----------
# 要不要附證明：抄自學生請假辦法原文 (115.01.08 修正) 第 3、6 條；資料庫那一筆只有「全文請點原文」，不能拿來回答
LEAVE_SOURCE = {"title": "學生請假辦法 (115.01.08 修正)", "doc": "學生請假辦法",
                "url": "https://ukn05.ukn.edu.tw/var/file/3/1003/img/340/246324739.pdf"}


def _three_days_up(q):
    """問的是 3 日以上：「3 天」「超過 2 天」「五天」「住院」「一週」"""
    if re.search(r"住院|[一1]個?(?:週|星期|禮拜)", q):
        return True
    m = re.search(r"(超過)?\s*(\d+|[一二兩三四五六七八九十])\s*[天日]", q)
    if not m:
        return False
    n = int(m.group(2)) if m.group(2).isdigit() else {"兩": 2}.get(m.group(2)) or "一二三四五六七八九十".index(m.group(2)) + 1
    return n + bool(m.group(1)) >= 3


def _leave(qtype, ctx, q):
    t = TOPIC_BY_KEY["leave"]
    rules = getattr(ctx.deps, "leave_rules", None) or {}
    back, ahead, span, max_ahead = (rules.get("backfill_days"), rules.get("personal_ahead_days"),
                                    rules.get("max_span_days"), rules.get("max_ahead_days"))
    flow = next(iter(topic_flows(t, ctx)), None)
    g = ctx.group
    if qtype == "only_topic" and any(w in q for w in ("發燒", "感冒", "流感", "確診")):  # 只打症狀：教怎麼請假，不是查自己的假單
        qtype = "how"
    if qtype == "prepare" or "證明" in q and qtype in ("yesno", "what", "only_topic"):  # 學生請假辦法第 3、6 條
        sick = "病假未滿 3 日附就醫證明，3 日以上或住院要附醫院診斷證明。"
        kinds = [("病假", sick), ("事假", "事假要事先請，未成年要附家長（監護人）簽章的證明文件。"), ("喪假", "喪假要附死亡證明書或訃聞。"),
                 ("公假", "公假要附公假證明文件。"), ("心理假", "心理假不用附證明，每學期 5 日為限。")]
        hit = next((text for k, text in kinds if k in q), None)
        if "生理假" in q:
            first = "請假辦法沒有寫生理假要附什麼證明（每月至多 1 日），請洽學務處生活輔導組。"
        elif qtype == "prepare":
            if hit in (None, sick):  # 沒講假別時先答病假，其他假別列在下面
                hit = sick
                first = "病假 3 日以上或住院，要附醫院診斷證明；未滿 3 日附就醫證明。" if _three_days_up(q) else sick
            else:
                first = hit
        elif "心理假" in q:
            first = "不用，心理假不用附證明，每學期 5 日為限。"
        elif hit:
            first = f"要，{hit}"
        else:
            first = "要，線上請假時要上傳證明文件，缺證明會以曠課論；心理假每學期 5 日內不用附。"
        return new_card(t, "prepare" if qtype == "prepare" else "yesno", first, lines=[text for _, text in kinds if text != hit],
                        source=LEAVE_SOURCE)
    if qtype == "yesno" and re.search(r"補|事後|之後|過了", q) and back:
        night = rules.get("backfill_days_night")
        lines = [f"夜間學生（含在職專班）{night} 日內。" if night else "", "從請假的最後一天起算，超過期限請洽生輔組。"]
        if "事假" in q:
            first = f"原則上要事先請；突發或不可抗拒的情況，可以在事後 {back} 日內補請，要寫明原因。"
            lines.append("線上請假時勾選「突發或不可抗拒的情況」並填說明，由老師決定准不准。")
        elif "公假" in q:
            first = f"原則上要事先請；時間緊迫來不及事先辦理時，可以在事後 {back} 日內補請，要寫明原因並附公假證明。"
            lines[0] = ""  # 公假的補辦期限辦法寫 5 日，不分日夜間
        else:
            first = f"可以，突發或不可抗拒的情況，事後 {back} 日內（含假日）補請。"
            lines.append("事假、公假原則上要事先請，補請時要寫明原因，由老師決定准不准。")
        return new_card(t, qtype, first, lines=lines, source=LEAVE_SOURCE)
    if qtype == "when" and "期限" in q and flow and back:  # 期限欄本身就是一句完整的規定，不加「受理期間」
        return new_card(t, qtype, flow.get("deadline_week_info") or "", lines=["從請假的最後一天起算，超過期限請洽生輔組。"],
                        source=LEAVE_SOURCE) if flow.get("deadline_week_info") else None
    if qtype == "change":
        return new_card(t, qtype, "可以在審核前撤回：送出後還沒有人審核的假單，可以在首頁的請假紀錄按「撤回」；已經審核的就不能改。",
                        lines=["撤回後可以重新請一張正確的假。"])
    if qtype == "amount" and re.search(r"幾天|多少天|最多", q) and span:
        return new_card(t, qtype, f"單次請假最多 {span} 天" + (f"，最多可以預先請 {max_ahead} 天內的假" if max_ahead else "") + "。",
                        lines=["更長的請假請洽生輔組。"])
    if g in ("teacher", "staff") and qtype in ("only_topic", "how", "status", "amount"):
        rows = ctx.data("/api/leave-requests/review")
        if isinstance(rows, list):
            n = len(rows)
            who = "導師班的請假" if g == "teacher" else "請假"
            first = f"你有 {n} 件{who}等你簽核。" if n else f"目前沒有{who}等你簽核。"
            return new_card(t, qtype, first, actions=[{"label": "去簽核", "url": "/", "kind": "link"}] if n else [])
    if g in ("student", "parent") and qtype in ("status", "only_topic"):
        dash = ctx.get("/api/student/dashboard") or {}
        leave = dash.get("leave") if isinstance(dash, dict) else None
        if isinstance(leave, dict):
            items = leave.get("items") or []
            who = "孩子" if g == "parent" else "你"
            if not items:
                first = f"{who}目前沒有請假紀錄。"
            else:
                x = items[0]
                pending = leave.get("pending_count", 0)
                head = f"{who}有 {pending} 張假單審核中" if pending else f"{who}目前沒有審核中的假單"
                first = f"{head}；最近一張是 {x.get('leave_type', '')} {md(x.get('start_date'))}，{x.get('status', '')}。"
            lines = [f"{md(x.get('start_date'))}～{md(x.get('end_date'))} {x.get('leave_type', '')}：{x.get('status', '')}"
                     for x in items[:5]]
            acts = [{"label": "線上請假", "js": "leave", "kind": "action"}] if g == "student" else []
            return new_card(t, qtype, first, lines=lines, actions=acts)
    if flow and qtype in ("how", "only_topic"):
        sc = steps_card(flow)
        if sc:
            if g == "visitor":
                return new_card(t, "how", "這是在校生的申請，流程是：" + sc["first"].split("：", 1)[-1] + "登入後可以線上申請。",
                                steps=sc["steps"], actions=[LOGIN])
            acts = [{"label": "線上請假", "js": "leave", "kind": "action"}] if g == "student" else []
            return new_card(t, "how", sc["first"], steps=sc["steps"], actions=acts)
    return None


def _internship(qtype, ctx, q):
    t = TOPIC_BY_KEY["internship"]
    g = ctx.group
    flow_text = "共 4 步：選實習志願（最多 5 個）並上傳履歷 → 送出給導師 → 導師同意 → 傳給科助彙整。"
    steps = ["在「實習志願與履歷」選實習志願 (最多 5 個)、上傳履歷 (個資會自動遮蔽)", "按「送出給導師」",
             "導師同意 (退回時會寫意見，改好再送)", "導師同意後自動傳給資管科科助彙整"]
    if qtype == "amount" and "學分" in q:  # 資管科修業科目表的實習課
        rows = credits.find_courses("實習", _im_courses(ctx))
        if rows:
            nums = sorted({n for _, n in rows})
            return new_card(t, qtype, f"資管科的實習課是 {' 或 '.join(str(n) for n in nums)} 學分，看你修的是哪一門。",
                            lines=[f"{name}：{n} 學分" for name, n in rows], source=_curriculum_source(ctx))
    if g == "teacher" and qtype in ("only_topic", "how", "status", "yesno"):
        d = ctx.data("/api/internship/advisees")
        if isinstance(d, dict):
            if re.search(r"退回", q):
                return new_card(t, "how", "在「實習志願與履歷」打開學生的志願，按「退回」並寫意見 (必填)，學生改好可以再送。",
                                actions=[{"label": "去審核", "url": "/#internship", "kind": "link"}])
            n = d.get("pending", 0)
            missing = sum(1 for s in d.get("students") or [] if not s.get("status") or s.get("status") == "草稿")
            first = f"你的導師班有 {n} 份實習志願等你審核。" if n else "目前沒有實習志願等你審核。"
            return new_card(t, qtype, first, lines=[f"導師班還有 {missing} 位還沒送出志願。"] if missing else [],
                            actions=[{"label": "去審核", "url": "/#internship", "kind": "link"}])
    if g == "staff" and qtype in ("only_topic", "how", "status"):
        if re.search(r"匯出|彙整表", q):
            return new_card(t, "how", "在「實習志願與履歷」的實習志願彙整按「下載彙整表 (CSV)」，會列出每位學生的志願與導師意見。",
                            actions=[{"label": "看彙整", "url": "/#internship", "kind": "link"}])
        d = ctx.data("/api/internship/summary")
        if isinstance(d, dict):
            n = len(d.get("students") or [])
            first = f"目前有 {n} 份實習志願已送科助。" if n else "目前還沒有實習志願送到科助。"
            wait = d.get("waiting_advisor", 0)
            return new_card(t, qtype, first, lines=[f"還有 {wait} 份舊案件在等導師審核。"] if wait else ["學生送出後直接到科助，不用導師簽核。"],
                            actions=[{"label": "看彙整", "url": "/#internship", "kind": "link"}])
    if g == "staff" and qtype == "change" and re.search(r"單位", q):
        return new_card(t, qtype, "科助可以在「實習志願與履歷」的實習單位清單新增、修改或刪除單位；已被學生選的單位刪除後，學生要重選。",
                        actions=[{"label": "維護實習單位", "url": "/#internship", "kind": "link"}])
    if g == "parent":
        rows = ctx.data("/api/applications/review")
        if isinstance(rows, list):
            todo = [r for r in rows if r.get("can_review") and re.search(r"實習", str(r.get("business_name") or ""))]
            first = "孩子的實習同意書等你線上簽名。" if todo else "目前沒有要你簽名的實習文件。"
            return new_card(t, qtype, first, actions=[{"label": "去簽名", "url": "/#checklist", "kind": "link"}] if todo else [])
    mine = ctx.data("/api/internship/mine") if g == "student" else None
    status = (mine or {}).get("status") if isinstance(mine, dict) else None
    if qtype == "change":
        if g != "student":
            return new_card(t, qtype, "送出前可以隨時修改；送出後直接到科助 (不用導師簽核)，就不能自己改，要改請洽科助。",
                            contact=contact_for(t["office"], ctx.deps))
        if status == "待導師審核":
            first = "可以，你的志願還在等導師審核，先按「撤回」就能修改，改好再送出。"
        elif status == "已送科助":
            first = "不行，志願已送科助，不能再改；要改請洽資管科科辦。"
        else:
            first = "可以，還沒送出前都能修改；送出後會直接到科助，就不能自己改了。"
        return new_card(t, qtype, first, actions=[{"label": "我的實習志願", "url": "/#internship", "kind": "link"}])
    if qtype in ("status", "only_topic") and g == "student" and isinstance(mine, dict):
        if not mine.get("eligible"):
            return new_card(t, qtype, "實習志願只開放資管科學生填寫。")
        if not status:
            first = "你還沒填實習志願。"
        elif status == "草稿":
            first = f"你的志願已儲存但還沒送出 ({len(mine.get('choices') or [])} 個)，按「送出給科助」才算繳交，導師會收到提醒。"
        else:
            first = f"在「{status}」，{(mine.get('submitted_at') or '')[:10]} 送出。"
            if status == "導師退回" and mine.get("advisor_comment"):
                first = f"導師退回了，意見：{mine['advisor_comment'][:60]}"
        lines = [f"{h.get('at', '')[:16]} {h.get('action', '')}" for h in (mine.get("history") or [])[-5:]]
        return new_card(t, qtype, first, lines=lines, actions=[{"label": "我的實習志願", "url": "/#internship", "kind": "link"}])
    if qtype == "status" and g == "visitor":
        return need_login(t)
    if qtype == "prepare":
        return new_card(t, qtype, "要 2 樣：實習志願 (最多 5 個)、履歷 (上傳後個資自動遮蔽)。",
                        lines=["錄取後另有實習家長同意書等表單，可在「表單下載」找到。"])
    if qtype in ("how", "only_topic"):
        if g == "visitor":
            return new_card(t, "how", "這是在校生的申請，流程是：" + flow_text.split("：", 1)[1] + "登入後可以線上申請。",
                            steps=steps, actions=[LOGIN], contact=contact_for(t["office"], ctx.deps))
        if g == "staff":
            return new_card(t, "how", "實習志願由資管科科助彙整：" + flow_text.split("：", 1)[1], steps=steps)
        return new_card(t, "how", flow_text, steps=steps, contact=contact_for(t["office"], ctx.deps),
                        actions=[{"label": "填實習志願", "url": "/#internship", "kind": "link"}] if g == "student" else [])
    return None


def _project(qtype, ctx, q):
    t = TOPIC_BY_KEY["project"]
    g = ctx.group
    contact = contact_for(t["office"], ctx.deps)
    steps = ["送分組名單並選指導老師", "指導老師確認", "題目初審 (交題目申請單)", "期中審查 (交簡報、書面報告)",
             "期末審查 (交書面報告、簡報、海報、程式、授權書)"]
    how = "送分組名單 → 指導老師確認 → 題目初審 → 期中審查 → 期末審查。"
    go = [{"label": "專題審查申請", "url": "/#projects", "kind": "link"}]
    if qtype == "status" and g == "visitor":
        return need_login(t)
    if g == "teacher" and qtype in ("only_topic", "how", "status"):
        d = ctx.data("/api/projects/advising")
        if isinstance(d, dict):
            n = len(d.get("teams") or [])
            return new_card(t, qtype, f"你目前指導 {n} 組專題。" if n else "你目前沒有指導的專題組別。", actions=go)
    mine = ctx.data("/api/projects/mine") if g == "student" else None
    mine = mine if isinstance(mine, dict) else None
    if qtype == "amount" and mine and mine.get("members_min") and re.search(r"人", q):
        return new_card(t, qtype, f"每組 {mine['members_min']}～{mine['members_max']} 人。")
    team = (mine or {}).get("team")
    if qtype == "when" and team:
        nxt = next((x for x in team.get("stages") or [] if x.get("key") == team.get("current_stage")), None)
        if nxt and nxt.get("due"):
            left = days_left(nxt["due"], ctx.today)
            tail = f"還剩 {left} 天" if left >= 0 else "已經過了"
            return new_card(t, qtype, f"你的下一個期限是{nxt['name']}：{md(nxt['due'])}截止，{tail}。",
                            lines=[f"{x['name']}：{md(x['due'])}" for x in team["stages"] if x.get("due")], actions=go)
    if qtype in ("status", "only_topic") and mine:
        if not mine.get("eligible"):
            return new_card(t, qtype, "專題審查申請只開放資管科學生。")
        if not team:
            return new_card(t, qtype, "你還沒送專題分組名單。", steps=steps, actions=go)
        cur = next((x for x in team.get("stages") or [] if x.get("key") == team.get("current_stage")), None)
        if team.get("advisor_status") != "已確認":
            first = f"你們這組的指導老師：{team.get('advisor_status', '')}。"
        elif cur:
            first = f"你們這組在「{cur['name']}」，狀態：{cur['status']}。"
        else:
            first = "你們這組三個審查階段都通過了。"
        return new_card(t, qtype, first, lines=[f"{x['name']}：{x['status']}" for x in team.get("stages") or []], actions=go)
    if qtype in ("how", "only_topic"):
        if g == "visitor":
            return new_card(t, "how", f"這是在校生的申請，流程是：{how}", steps=steps, actions=[LOGIN], contact=contact)
        return new_card(t, "how", f"共 {len(steps)} 步：{how}", steps=steps, actions=go if g == "student" else [], contact=contact)
    return None


def _named_scholarship(qtype, ctx, q):
    """講到某一種獎學金：承辦單位照試算表 (僑生 → 生活輔導組、科內的 → 該科)；沒指定回 None"""
    t = TOPIC_BY_KEY["scholarship"]
    row = scholarship_offices.find(q)
    if row:
        c = scholarship_offices.office_info(row["office"])
        name = row["core"]
        acts = [{"label": "看學校公告", "url": row["url"], "kind": "external"}] if row["url"] else []
        if qtype == "who" or not row["note"]:
            first = f"「{name}」由{c['office']}承辦。" + ("" if qtype == "who" else "條件和期限看學校公告的辦法。")
            return new_card(t, qtype, first, contact=c, actions=acts)
        when, _, docs = row["note"].partition("；")
        docs = docs.split("；")[0]
        first = {"eligibility": f"「{name}」的條件：{row['who']}。", "prepare": f"「{name}」要{docs}。"}.get(qtype, f"「{name}」{when}。")
        return new_card(t, qtype, first, lines=[x for x in (f"條件：{row['who']}", docs) if x.split("：")[-1] not in first],
                        contact=c, actions=acts)
    if "僑生" in q:
        rows = [r for r in scholarship_offices.SHEET if r["who"] == "僑生"]
        return new_card(t, qtype, "僑生獎助學金由學務處生活輔導組承辦。", lines=[r["core"] for r in rows],
                        contact=dict(scholarship_offices.LIFE_OFFICE),
                        actions=[{"label": rows[0]["core"], "url": rows[0]["url"], "kind": "external"}] if rows else [])
    # 網站上比對用的獎學金 (書卷獎、護理科實習獎學金…)
    for s in (ctx.deps.load_scholarships() if hasattr(ctx.deps, "load_scholarships") else []) or []:
        short = re.sub(r"（.*?）", "", s["name"])
        if short in q and (qtype == "who" or len(short) > len("清寒助學金")):
            c = scholarship_offices.office_of(s["name"], s.get("departments"))
            due = f"截止日 {md(s['deadline'])}" if s.get("deadline") else "期限看學校公告"
            first = f"「{short}」由{c['office']}承辦。" if qtype == "who" else f"「{short}」由{c['office']}承辦，{due}。"
            return new_card(t, qtype, first, lines=[s.get("description") or ""], contact=c,
                            actions=[{"label": "看全部比對", "url": "/#scholarship", "kind": "link"}])
    return None


# 12/27 精簡版：智慧搜尋「獎學金」依狀態分組，每項一行「簡稱 — 還差什麼」，點開看完整名稱和原因，每項都有「去申請」
SCHOLARSHIP_GROUPS = (("ok", "符合", True), ("near", "差一點", True), ("confirm", "待確認", False), ("ident", "看身分", False))
SCHOLARSHIP_PRIVACY = "家庭經濟與身分資料屬個資，平台不讀取；看身分的項目請到「獎助學金」頁自己勾選，正式資格由承辦單位審查。"


SHORT_NAME_STEPS = (("資訊管理科", "資管科"), ("企業", ""), ("學生獎助學金", "獎助學金"), ("專題研究", "專題"), ("專題競賽", "專題"),
                    ("成績優良", "優良"), ("校內", ""))


def scholarship_short_name(name):
    """名稱太長用簡稱：拿掉括號說明；超過 8 個字再依序縮 (資訊管理科→資管科、去掉企業、學生、研究、校內)"""
    short = re.sub(r"[（(][^）)]*[）)]", "", str(name or "")).strip()
    for old, new in SHORT_NAME_STEPS:
        if len(short) <= 8:
            break
        short = short.replace(old, new)
    return short


def _apply_link(s):
    """去申請：學校線上系統 → 直接連過去；本系統線上送件、紙本 → 「獎助學金」頁 (有申請步驟和線上送件)"""
    info = s.get("apply") or {}
    url = info.get("url") if info.get("mode") == "線上" and str(info.get("url") or "").startswith("http") else "/#scholarship"
    return {"label": "去申請", "url": url, "kind": "link"}


# 家長看不到數字：差一點的項目只寫哪一項沒過
PARENT_SHORT = {"操行成績": "操行未達", "前學期無不及格": "有不及格", "學業平均": "平均未達", "修習學分": "學分未達", "記過處分": "有記過"}


# 一行放得下：學生自己勾的條件原文太長 (例：參加資管科專題競賽並獲優勝（第一～三名或佳作）) 用短標籤，原文放點開後
CHECK_TAGS = (("優勝", "競賽得獎"), ("所得", "家庭所得"), ("政府助學金", "其他助學金"))


def _check_tag(item):
    return next((tag for word, tag in CHECK_TAGS if word in item), item if len(item) <= 6 else "條件")


def _near_why(failed, parent):
    """差一點還差什麼：只差一項寫出來 (操行還差 1 分)，差兩項以上寫「N 項未達」，細節放點開後"""
    if len(failed) > 1:
        return f"{len(failed)} 項未達"
    c = failed[0] if failed else {}
    return (PARENT_SHORT.get(c.get("item"), f"{c.get('item', '')}未達") if parent else c.get("short") or c.get("reason") or c.get("item", ""))


def _sch_item(s, key, parent):
    """一項獎學金：row = 簡稱 — 還差什麼 (一行)；details = 點開後的完整名稱、原因、參考、期限"""
    due = f"{md(s['deadline'])}截止" if s.get("deadline") else "長期受理"
    if key == "ok":
        why = f"{md(s['deadline']).split('（')[0]} 截止" if s.get("deadline") else "長期受理"
        details = list(s.get("notes") or [])
    elif key == "near":
        failed = [c for c in s.get("checks") or [] if not c.get("passed")]
        why = _near_why(failed, parent)
        details = list(s.get("missing") or [])
    else:
        self_checks = s.get("self_checks") or []
        why = "需確認" + "、".join(dict.fromkeys(_check_tag(c["item"]) for c in self_checks)) if self_checks else "需確認條件"
        details = [c["reason"] for c in self_checks]
        details += [f"參考：{c['ref']}" for c in self_checks if c.get("ref")][:1] + list(s.get("notes") or [])
    links = [{"label": "學校公告", "url": c["url"]} for c in s.get("self_checks") or [] if str(c.get("url") or "").startswith("http")]
    # 一行要放得下手機 360 寬：行內名稱再去掉結尾的「獎學金／獎助學金／助學金」，完整名稱放點開後
    row = re.sub(r"(獎助學金|獎學金|助學金)$", "", scholarship_short_name(s["name"])).replace("資管科", "資管") or scholarship_short_name(s["name"])
    return {"name": row, "full": s["name"], "why": why,
            "details": list(dict.fromkeys(details)) + [due], "links": links[:1], "apply": _apply_link(s)}


def _scholarship_groups(t, qtype, who, parent, eligible, near, confirm, idents, page):
    """第一行四個數字 = 下面四組的項數；符合、差一點預設展開，待確認、看身分預設收起；看身分只列名稱，隱私說明放最後"""
    items = {"ok": [_sch_item(s, "ok", parent) for s in eligible],
             "near": [_sch_item(s, "near", parent) for s in near],
             "confirm": [_sch_item(s, "confirm", parent) for s in confirm]}
    names = [scholarship_short_name(s["name"]) for s in idents]
    # 12/27：看身分的每個名稱都連到「獎助學金」頁的那一項 (#scholarship-<id>，頁面會捲過去)；不顯示比對結果
    links = [{"name": n, "url": f"/#scholarship-{int(s['id'])}"} for n, s in zip(names, idents)]
    count = {**{k: len(v) for k, v in items.items()}, "ident": len(names)}
    first = f"依{who}的成績：" + "、".join(f"{count[k]} 項{title}" for k, title, _ in SCHOLARSHIP_GROUPS)
    if not count["ok"]:
        # 12/28：0 項符合時只改說法 (比對邏輯不變)，按鈕帶去獎助學金頁看身分條件
        first = "依成績暫無符合項目，身分條件請到獎助學金頁確認"
        page = [{"label": "到獎助學金頁確認", "url": "/#scholarship", "kind": "link"}]
    privacy = ("身分別只有學生本人看得到，請學生本人登入查看。" if parent else SCHOLARSHIP_PRIVACY) if names else ""
    groups = [{"key": k, "title": title, "count": count[k], "open": opened,
               **({"names": names, "links": links, "note": privacy}
                  if k == "ident" else {"items": items[k]})}
              for k, title, opened in SCHOLARSHIP_GROUPS if count[k]]
    # 純文字版 (沒有畫面分組時用)：一項一行，看身分只列名稱，隱私說明在最後一行
    lines = [f"〔{title}〕{x['name']}：{x['why']}" for k, title, _ in SCHOLARSHIP_GROUPS if k != "ident" for x in items[k]]
    if names:
        lines += ["〔看身分〕" + "、".join(names), privacy]
    return new_card(t, qtype, first, lines=lines, groups=groups, actions=page)


def _scholarship(qtype, ctx, q):
    t = TOPIC_BY_KEY["scholarship"]
    g = ctx.group
    named = _named_scholarship(qtype, ctx, q)
    if named:
        return named
    page = [{"label": "看全部比對", "url": "/#scholarship", "kind": "link"}]
    if qtype == "status":
        if g == "visitor":
            return need_login(t)
        mine = ctx.data("/api/scholarships/applications/mine") if g in ("student", "parent") else None
        if isinstance(mine, list):
            if not mine:
                return new_card(t, qtype, "目前沒有申請中的獎學金。", actions=page)
            x = mine[0]
            return new_card(t, qtype, f"「{x.get('scholarship_name') or x.get('name') or '獎學金'}」目前：{x.get('status', '')}。", actions=page)
        return None
    if g == "teacher" and qtype in ("only_topic", "eligibility"):
        counter = getattr(ctx.deps, "scholarship_class_count", None)
        n = counter() if counter else None
        if n is not None:
            first = f"你的導師班有 {n['sure']} 位學生確定符合至少一項獎學金"
            if n["confirm"]:
                what = "身分" if n["identity"] == n["confirm"] else "身分或成績" if n["identity"] else "成績"
                first += f"，另外 {n['confirm']} 位要先確認{what}"
            return new_card(t, qtype, first + "。",
                            lines=["「要先確認」是身分條件要學生自己勾選，或系統查不到成績紀錄，不算符合。", "這裡只列人數，不顯示是哪幾位，也看不到學生勾了什麼。"],
                            actions=[{"label": "我的導師班", "url": "/#my-class", "kind": "link"}])
    match = ctx.get("/api/scholarships/match") if g in ("student", "parent") else None
    who = "孩子" if g == "parent" else "你"
    if isinstance(match, dict) and match.get("status") == "success":
        # 12/29：跟獎助學金頁同一套分類 (平台不讀身分別)：符合 = 頁面「確定符合」(含學生自己勾過身分條件的)；
        # 成績符合但身分條件還沒勾的 → 看身分；其他要確認的 → 待確認。符合＋待確認＋看身分 = 頁面確定符合＋要確認
        has_ident = lambda s: any(c.get("identity") for c in s.get("self_checks") or [])  # noqa: E731
        eligible, near = list(match.get("eligible") or []), list(match.get("partial") or [])
        confirm = [s for s in match.get("confirm") or [] if not has_ident(s)]
        idents = sorted((s for s in match.get("confirm") or [] if has_ident(s)), key=lambda s: s["id"])
        n_ident = len(idents) or len(match.get("identity_hidden") or [])
        # 12/27：原本用「？」標示，上台被問看不懂；改成直接寫原因的文字標籤
        def detail(s):  # 12/27：寫出系統算出來的數字 (學期平均、排名以公告為準)；算不出來的照實說
            parts = [c.get("short") or c["reason"] for c in s.get("self_checks") or []]
            notes = list(s.get("notes") or [])  # 排名說明已經含學期平均，就不再重複列參考平均
            parts += notes or [c["ref"] for c in s.get("self_checks") or [] if c.get("ref")][:1]
            return "；".join(dict.fromkeys(parts))
        waiting = [f"〔待確認〕{s['name']}：{detail(s)}。請到獎助學金頁勾選確認" for s in confirm]
        hidden_note = waiting + [f"〔看身分〕{s['name']}：{s['identity_need']}" for s in idents]
        if not idents and n_ident:
            hidden_note.append(f"另有 {n_ident} 項要看身分別，請學生本人登入查看。")
        # 12/27：隱私說明一律放最後一行
        privacy = [f"〔看身分〕{SCHOLARSHIP_PRIVACY}"] if idents else []
        if qtype in ("eligibility", "only_topic"):
            return _scholarship_groups(t, qtype, who, g == "parent", eligible, near, confirm, idents
                                       or match.get("identity_hidden") or [], page)
        if not eligible and qtype in ("how", "when", "amount", "prepare"):
            return new_card(t, qtype, f"依{who}的成績，目前沒有確定符合的獎學金。", lines=hidden_note + privacy, actions=page)
        first_due = min(eligible, key=lambda s: s.get("deadline") or "9999", default=None)
        if qtype == "how":
            info = first_due.get("apply") or {}
            return new_card(t, qtype, f"共 {len(info.get('steps') or [])} 步。以最快截止的「{first_due['name']}」為例，要"
                            + ("在學校線上系統申請。" if info.get("mode") == "線上" else "交紙本申請表。"),
                            steps=info.get("steps") or [], actions=page)
        if qtype == "when" and first_due.get("deadline"):
            s = first_due
            return new_card(t, qtype, f"{who}確定符合的最快是「{s['name']}」{md(s['deadline'])}截止，還剩 {days_left(s['deadline'], ctx.today)} 天。",
                            lines=[f"{x['name']}：{md(x['deadline'])}" for x in eligible if x is not s and x.get("deadline")][:5], actions=page)
        paid = [s for s in eligible if s.get("amount")]
        if qtype == "amount" and paid:
            lo, hi = min(int(s["amount"]) for s in paid), max(int(s["amount"]) for s in paid)
            rng = f"{lo:,} 元" if lo == hi else f"{lo:,}～{hi:,} 元"
            return new_card(t, qtype, f"{who}確定符合的 {len(paid)} 項，金額是 {rng}。",
                            lines=[f"{s['name']}：{int(s['amount']):,} 元" for s in paid[:8]], actions=page)
        if qtype == "prepare":
            return new_card(t, qtype, f"每項不同。以最快截止的「{first_due['name']}」為例，要 {len(first_due.get('required_docs') or [])} 樣："
                            + "、".join(first_due.get("required_docs") or []) + "。",
                            lines=[f"{s['name']}：{'、'.join(s.get('required_docs') or [])}" for s in eligible if s is not first_due][:5],
                            actions=page)
    # 訪客、老師、行政人員：只用公開的獎學金清單
    if qtype in ("eligibility", "only_topic", "how", "when", "amount"):
        sch = [s for s in (ctx.deps.load_scholarships() if hasattr(ctx.deps, "load_scholarships") else []) or []
               if not s.get("deadline") or (days_left(s["deadline"], ctx.today) or 0) >= 0]
        if sch:
            login = [LOGIN] if g == "visitor" else []
            tail = "登入後系統會幫你比對。" if g == "visitor" else ""
            due = min(sch, key=lambda s: s.get("deadline") or "9999")
            if qtype == "when" and due.get("deadline"):
                return new_card(t, qtype, f"目前最快截止的是「{due['name']}」：{md(due['deadline'])}，還剩 {days_left(due['deadline'], ctx.today)} 天。",
                                lines=[f"{s['name']}：{md(s['deadline'])}" for s in sch if s is not due and s.get("deadline")][:6])
            if qtype == "amount":
                return new_card(t, qtype, f"各項不同，目前開放的 {len(sch)} 項金額如下。",
                                lines=[f"{s['name']}：{int(s['amount']):,} 元" for s in sch if s.get("amount")][:8])
            names = "、".join(s["name"] for s in sch[:3])
            lines = [f"{s['name']}：{first_sentence(s.get('description') or '', 50)}" for s in sch[:8]]
            return new_card(t, qtype, f"學校目前有 {len(sch)} 項獎助學金可以申請，例如{names}。{tail}", lines=lines, actions=login)
    return None


def _graduation(qtype, ctx, q):
    t = TOPIC_BY_KEY["graduation"]
    g = ctx.group
    totals = getattr(ctx.deps, "graduation_totals", None)
    tot = totals() if totals else None
    if g == "teacher" and qtype in ("only_topic", "status"):
        d = ctx.get("/api/teacher/class-summary")
        if isinstance(d, dict) and d.get("students") is not None:
            ok_n = sum(1 for s in d["students"] if s.get("overall_meets_graduation_requirement"))
            return new_card(t, qtype, f"導師班 {len(d['students'])} 位學生中，有 {ok_n} 位已達畢業門檻。",
                            actions=[{"label": "我的導師班", "url": "/#my-class", "kind": "link"}])
    if g in ("student", "parent") and qtype in ("status", "amount", "only_topic"):
        d = ctx.get("/api/student/graduation/dashboard")
        cr = (d or {}).get("credits") if isinstance(d, dict) else None
        if isinstance(cr, dict) and cr.get("threshold"):
            who = "孩子" if g == "parent" else "你"
            first = f"畢業要 {cr['threshold']} 學分，{who}已修過 {cr.get('earned', 0)} 學分，還差 {cr.get('remaining', 0)} 學分。"
            lines = [f"{b.get('category') or b.get('name', '')}：{b.get('earned', '')}／{b.get('required', '')}"
                     for b in cr.get("breakdown") or [] if isinstance(b, dict)]
            return new_card(t, qtype, first, lines=lines,
                            actions=[{"label": "看畢業門檻", "url": "/#graduation", "kind": "link"}])
    if qtype in ("amount", "only_topic", "what") and tot:
        first = f"五專資管科畢業要 {tot['total_credits']} 學分（必修 {tot['required_credits']}、選修 {tot['elective_credits']}）。"
        src = {"title": tot.get("title", ""), "doc": tot.get("title", ""), "url": tot.get("source_url", "")}
        lines = ["登入後可以看你自己還差幾學分。"] if g == "visitor" else []
        return new_card(t, qtype, first, lines=lines, source=src, actions=[LOGIN] if g == "visitor" else [])
    if qtype == "status" and g == "visitor":
        return need_login(t)
    return None


# 國際暨兩岸事務處官網「交換生資訊」→「康寧大學交換學生申請檢核表」(2026/12/24 查)；分機是官網「聯絡我們」寫的。
# 位置依 12/22 現場照片是行政大樓 6 樓 A609 (官網還寫 5 樓)；app.py 處室聯絡、campus/facilities.py 地圖要一致
EXCHANGE_URL = "https://oia.ukn.edu.tw/p/405-1006-41911,c3732.php?Lang=zh-tw"
EXCHANGE_CONTACT = {"office": "國際暨兩岸事務處", "location": "行政大樓 6 樓 A609", "phone": "02-2632-1181 分機 105", "hours": ""}
EXCHANGE_DOCS = ("交換學生申請表（導師、系科主任、院長簽章）", "身分證、學生證正反面影本", "中文歷年成績單", "英文歷年成績單",
                 "中文自傳（去英語或其他語系國家，另附該國語言自傳）", "中文讀書計畫書", "外文讀書計畫書", "外語能力證明（TOEFL、IELTS 或其他）",
                 "授課老師推薦函兩封", "家長同意書", "切結書", "交換學校要求的文件")


def _exchange(qtype, ctx, q):
    t = TOPIC_BY_KEY["exchange"]
    contact = dict(EXCHANGE_CONTACT)
    src = {"title": "康寧大學交換學生申請檢核表（國際暨兩岸事務處）", "doc": "交換學生申請檢核表", "url": EXCHANGE_URL}
    form = [{"label": "下載申請文件", "url": EXCHANGE_URL, "kind": "external"}]
    n = len(EXCHANGE_DOCS)
    if qtype in ("how", "only_topic"):
        return new_card(t, "how", f"備齊申請檢核表列的 {n} 項文件，向國際暨兩岸事務處申請。",
                        lines=list(EXCHANGE_DOCS) + ["申請時間和可以去的學校，本站沒有資料，請洽國際暨兩岸事務處。"],
                        actions=form, contact=contact, source=src)
    if qtype == "prepare":
        return new_card(t, qtype, f"要 {n} 項文件，都列在「交換學生申請檢核表」。", lines=list(EXCHANGE_DOCS), actions=form, contact=contact, source=src)
    if qtype == "form":
        return new_card(t, qtype, "在「交換學生申請檢核表」頁面下載，申請表、家長同意書、切結書都在同一份檔案。", actions=form, contact=contact, source=src)
    if qtype == "who":
        return new_card(t, qtype, f"找{contact['office']}，電話 {contact['phone']}。", contact=contact)
    return no_data(t, ctx, "這項資料", contact)


def _im_courses(ctx):
    """資管科修業科目表 (curriculum/CS_111.json) 的科目與學分；其他科系本站沒有科目表"""
    load = getattr(ctx.deps, "load_im_courses", None)
    return (load() if load else None) or []


def _curriculum_source(ctx):
    totals = getattr(ctx.deps, "graduation_totals", None)
    tot = (totals() if totals else None) or {}
    return {"title": tot["title"], "doc": tot["title"], "url": tot.get("source_url", "")} if tot.get("title") else None


def _school_rule(ctx, title):
    """資料庫裡這個標題的規章／常見問答"""
    return next((r for r in ctx.deps.load_rules() or [] if rule_title(r) == title and str(r.get("content") or "").strip()), None)


def _credits(qtype, ctx, q):
    """修課學分 (assistant/credits.py)：數字用資料庫原文，沒有的就說沒有"""
    t = TOPIC_BY_KEY["credits"]
    if qtype in ("who", "where", "when", "hours", "form"):
        return None
    kind = credits.credit_kind(q) or "term"

    def fact(title, fallback, url, doc):
        r = _school_rule(ctx, title)
        text = re.sub(r"（承辦：.*?）", "", str(r["content"])).strip() if r else fallback
        return text, {"title": doc, "doc": doc, "url": (r or {}).get("url") or url}
    if kind == "summer":
        text, src = fact("暑修可以修幾學分？", "每學年以 12 學分為限，應屆畢業生可加 6 學分。", credits.FAQ_URL, "教務處常見問答")
        return new_card(t, qtype, f"暑修{text}", source=src)
    if kind == "summer_fee":
        text, src = fact("暑修要繳費嗎？", "要，依授課時數計費，開課後原則不退費。", credits.FAQ_URL, "教務處常見問答")
        first = "暑修依授課時數計費，不是用學分算；本站沒有收費單價的資料，請洽教務處課程與教學組。" if "授課時數" in text else f"暑修{text}"
        return new_card(t, qtype, first, lines=["開課後原則不退費。"] if "不退費" in text else [], source=src)
    if kind == "fee":
        rule = _school_rule(ctx, "重補修與寒暑修規定")
        lines = [x for x in ("五專、日間學士班隨班重補修不另繳學分費。",) if rule and x.rstrip("。") in rule["content"]]
        return new_card(t, qtype, "本站沒有學分費金額的資料，請洽教務處課程與教學組。", lines=lines + ["暑修是依授課時數計費。"],
                        source=rule_source(rule) if lines else None)
    if kind == "general":
        text, src = fact("大學部要修哪些通識？", "六大領域修滿 14 學分，每科 2 學分。", credits.GENERAL_URL, "教務處常見問答")
        im = sum(int(c["credits"]) for c in _im_courses(ctx) if c.get("category") == "進階分類通識")
        college = f"大學部要在{text}"
        if not im:
            return new_card(t, qtype, college + "這是大學部的規定，五專不適用。", source=src)
        return new_card(t, qtype, f"{college}五專資管科：進階分類通識 {im} 學分（只適用資管科）。",
                        lines=[f"{im} 學分是資管科修業科目表裡的「進階分類通識」，不是五專全部的通識學分。",
                               "五專其他科，請看各科的修業科目表或洽教務處課程與教學組。"], source=src)
    if kind == "minor":
        return new_card(t, qtype, "輔系至少要修 20 學分，由各系從專業必修科目指定，而且要在主系的畢業學分以外加修。",
                        lines=["適用學士班四年制，二年級到四年級上學期可以申請；五專沒有輔系的資料。", "每個系指定的科目不同，實際學分看該系的輔系科目表。"],
                        source={"title": "學生修讀輔系辦法 (104.09.22)", "doc": "學生修讀輔系辦法", "url": credits.MINOR_URL})
    if kind == "term":
        limits = getattr(ctx.deps, "term_credits", None)
        info = limits(ctx.group) if limits else None
        if not info:
            return None
        mine, table = info["mine"], [f"{who}：每學期 {lo}～{hi} 學分" for who, lo, hi in info["table"]]
        table.append(f"有全學期實習的學期，至少 {info['internship_min']} 學分。")
        if mine:
            who = "孩子" if ctx.group == "parent" else "你"
            first = f"{who}的學制是{mine['who']}，每學期最少 {mine['min']} 學分、最多 {mine['max']} 學分。"
        else:
            first = "每學期可以修的學分看學制和年級：" + "；".join(
                f"{who} {lo}～{hi} 學分" for who, lo, hi in info["table"]) + "。"
        return new_card(t, qtype, first, lines=table + [f"資料來源：{info['source']}。"])
    name = credits.course_name(q)
    rows = credits.find_courses(name, _im_courses(ctx))
    if rows:
        if len(rows) == 1:
            first = f"「{rows[0][0]}」是 {rows[0][1]} 學分（資管科修業科目表）。"
        else:
            first = f"資管科修業科目表裡有 {len(rows)} 門：" + "、".join(f"「{n}」{c} 學分" for n, c in rows) + "。"
        return new_card(t, qtype, first, source=_curriculum_source(ctx))
    rule = next((r for r in ctx.deps.load_rules() or [] if not r.get("feature") and len(name) >= 2
                 and re.search(re.escape(name) + r".{0,6}\d+\s*學分", str(r.get("content")))), None)
    if rule:
        return new_card(t, qtype, first_sentence(re.sub(r"（承辦：.*?）", "", rule["content"]), 120), source=rule_source(rule))
    return no_data(t, ctx, f"這項資料（「{name}」的學分數）" if len(name) >= 2 else "這項資料")


def _retake(qtype, ctx, q):
    t = TOPIC_BY_KEY["retake"]
    g = ctx.group
    if qtype == "status" and g == "visitor":
        return need_login(t)
    if g == "teacher" and qtype in ("only_topic", "how", "status"):
        return new_card(t, qtype, "在「我的導師班」的學生名單按「選課輔導」，就能幫學生跑推薦選課（只看不存，不會改到學生的選課）。",
                        actions=[{"label": "我的導師班", "url": "/#my-class", "kind": "link"}])
    if g == "student" and qtype in ("status", "only_topic"):
        d = ctx.get("/api/student/retake-recommendations")
        rows = (d or {}).get("data") if isinstance(d, dict) else None
        if isinstance(rows, list):
            if not rows:
                return new_card(t, qtype, "你目前沒有要重補修的科目。")
            first = f"你有 {len(rows)} 門課要重補修：" + "、".join(f"{r['course_name']}（{r.get('status_label', '')}）" for r in rows[:3]) + "。"
            return new_card(t, qtype, first, lines=[r.get("message", "") for r in rows[:5]],
                            actions=[{"label": "重補修推薦", "url": "/#retake", "kind": "link"}])
    if qtype == "compare" and "重修" in q and "補修" in q:
        rule = next((r for _, r in ctx.found.get("rules", []) if "重補修" in rule_title(r) and not r.get("feature")), None)
        if rule:  # 規定裡兩個放在一起講，沒有分別定義：照實說，引用原句
            return new_card(t, qtype, "學校規定把重修和補修合稱「重補修」，辦法相同：" + first_sentence(rule["content"], 80), source=rule_source(rule))
    return None


def _line(qtype, ctx, q):
    t = TOPIC_BY_KEY["line"]
    g = ctx.group
    ttl = getattr(ctx.deps, "line_bind_minutes", None)
    steps = ["登入後到「全部功能」按「綁定 LINE」取得 6 位數代碼",
             "加入 LINE 官方帳號好友，打開選單的「設定常用功能」", "輸入代碼就完成綁定"]
    words = {"teacher": "我的通知（待簽核與提醒）、我的課表", "staff": "我的通知（待處理的案件）"}.get(
        g, "我的通知、還差幾學分、我的課表、我的申請")
    use = f"綁定後在 LINE 可以輸入：{words}"
    if re.search(r"指令|可以(問|查|輸入|做)|能(問|查|做)|怎麼用|輸入什麼|功能", q):
        return new_card(t, "how", use + "。",
                        actions=[LOGIN] if g == "visitor" else [{"label": "綁定 LINE", "js": "linebind", "kind": "action"}])
    if qtype == "status":
        if g == "visitor":
            return need_login(t)
        bound = getattr(ctx.deps, "line_is_bound", None)
        if bound:
            yes = bound(ctx.username)
            return new_card(t, qtype, "你的帳號已經綁定 LINE。" if yes else "你的帳號還沒綁定 LINE。",
                            actions=[] if yes else [{"label": "綁定 LINE", "js": "linebind", "kind": "action"}])
    if qtype in ("when", "amount") and ttl:
        return new_card(t, qtype, f"綁定代碼 {ttl} 分鐘內有效，過期請重新取得。")
    if qtype in ("change", "yesno") and re.search(r"換|改|別的", q):
        return new_card(t, "change", "可以，一個帳號只綁一個 LINE：用新的 LINE 再綁一次，就會改成綁到最新的那個。")
    if qtype in ("how", "only_topic"):
        if g == "visitor":
            return new_card(t, "how", "這是在校生、家長、老師的功能，請先登入：" + " → ".join(short_step(s, 20) for s in steps) + "。",
                            steps=steps, lines=[use], actions=[LOGIN])
        return new_card(t, "how", f"共 {len(steps)} 步：" + " → ".join(short_step(s, 20) for s in steps) + "。", steps=steps,
                        lines=[use], actions=[{"label": "綁定 LINE", "js": "linebind", "kind": "action"}])
    return None


def _place(qtype, ctx, q, places):
    t = TOPIC_BY_KEY["place"]
    if not places or qtype == "hours":  # 地圖資料沒有開放時間
        return None
    p = places[0]
    where, _, extra = str(p.get("where") or "").partition(" · ")
    if qtype == "who" and extra.strip():
        first = f"{p['name']}：{extra.strip()}。"
    elif p.get("type") in ("處室", "老師") and "分機" in extra:  # 處室、老師順便給分機 (12/22：「資管科辦公室在哪」→ 3 樓，分機 282)
        first = f"{p['name']}在{where}，{extra.strip()}。"
    else:
        first = f"{p['name']}在{where}。"
    return new_card(t, "who" if qtype == "who" else "where", first, lines=[f"{x['name']}：{x['where']}".rstrip(" ·") for x in places[1:5]],
                    actions=[{"label": "在地圖上看", "place": p, "kind": "place"}])


def _tuition(qtype, ctx, q):
    """就學貸款、低收入戶減免：資料來自本站線上申請的設定 (applications/forms.py)；其他減免身分交給通用規則"""
    t = TOPIC_BY_KEY["tuition"]
    if re.search(r"貸|對保", q):
        path, name, tab = "/api/applications/student-loan/config", "就學貸款", "/#student-loan"
    elif "低收" in q and "中低收" not in q:
        path, name, tab = "/api/applications/low-income/config", "低收入戶學雜費減免", "/#low-income"
    elif qtype in ("how", "only_topic", "what", "eligibility"):
        from .topics import TUITION_IDENTITIES, TUITION_OFFICIAL
        hit = next((x for x in TUITION_IDENTITIES if any(w in q for w in x[3])), None)
        if hit:
            return new_card(t, qtype, f"{hit[0]}：{hit[1]}。", actions=[official_link(TUITION_OFFICIAL)])
        return new_card(t, qtype, "分兩類：就學貸款是自己向銀行貸款、畢業後再還；學雜費減免是符合身分由政府補助、不用還。",
                        lines=[f"{x[0]}：{x[1]}" for x in TUITION_IDENTITIES], actions=[official_link(TUITION_OFFICIAL)])
    else:
        return None
    cfg = ctx.get(path, public=True)
    if not isinstance(cfg, dict) or cfg.get("status") != "success":
        return None
    contact = contact_for(cfg.get("office") or t["office"], ctx.deps)
    if contact and cfg.get("phone"):  # 業務專線 (就學貸款是課外組分機 422，不是課外組總分機)
        contact = {**contact, "phone": cfg["phone"]}
    go = [LOGIN] if ctx.group == "visitor" else ([{"label": f"{name}線上申請", "url": tab, "kind": "link"}] if ctx.group == "student" else [])
    if qtype == "status":
        if ctx.group == "visitor":
            return need_login(t)
        mine = cfg.get("applications") or []
        if ctx.group in ("student", "parent"):
            return new_card(t, qtype, f"你的{name}申請目前：{mine[0].get('status', '')}。" if mine else f"目前沒有{name}的申請。", actions=go)
        return None
    if qtype == "prepare":
        docs = cfg.get("attachments") or []
        return new_card(t, qtype, f"要 {len(docs)} 樣：" + "、".join(re.sub(r"（.*?）", "", d) for d in docs) + "。", lines=docs, contact=contact)
    if qtype == "who" and contact:
        return new_card(t, qtype, f"找{contact['office']}，電話 {contact['phone']}。",
                        lines=[x for x in [f"地點：{contact['location']}" if contact.get("location") else ""] + (cfg.get("notes") or [])[:1] if x],
                        contact=contact)
    if qtype in ("how", "only_topic", "what") and cfg.get("flow"):  # 學校實際流程 (就學貸款：銀行 → 對保 → 繳回課外組)
        flow = cfg["flow"]
        lead = "這是在校生的申請，" if ctx.group == "visitor" else ""
        return new_card(t, "how", f"{lead}共 {len(flow)} 步：" + " → ".join(flow) + "。", steps=flow,
                        lines=([cfg["intro"].split("。")[-2] + "。"] if "本系統" in cfg.get("intro", "") else []) + (cfg.get("notes") or []),
                        actions=go, contact=contact)
    if qtype in ("how", "only_topic", "what"):
        names = [x["name"] for x in cfg.get("stages") or [] if x.get("name") != "完成"]
        steps = [f"{x['name']}" + (f"（{x['role']}處理）" if x.get("role") else "") for x in cfg.get("stages") or [] if x.get("name") != "完成"]
        if ctx.group == "visitor":
            return new_card(t, "how", "這是在校生的申請，流程是：" + " → ".join(names) + "。", steps=steps, lines=cfg.get("notes"), actions=go, contact=contact)
        return new_card(t, "how", f"共 {len(names)} 步：" + " → ".join(names) + "。", steps=steps, lines=cfg.get("notes"), actions=go, contact=contact)
    if qtype in ("eligibility", "amount", "yesno"):
        note = next((n for n in cfg.get("notes") or [] if "年所得" in n), None)
        if note and qtype != "yesno":
            return new_card(t, qtype, note, lines=[n for n in cfg["notes"] if n is not note], contact=contact)
    return None


HANDLERS = {"tuition": _tuition, "leave": _leave, "internship": _internship, "project": _project, "scholarship": _scholarship,
            "graduation": _graduation, "credits": _credits, "exchange": _exchange, "retake": _retake, "line": _line}


# ---------- 通用規則 (主題沒有專門答案時，用資料庫的流程、規章、期限組回答) ----------
def generic(topic, qtype, ctx, q, flows, rules, dates, places):
    flow = flows[0] if flows else None
    # 承辦資訊：主題有指定承辦單位就用處室全名；沒有才用流程上的
    contact = (contact_for(topic["office"], ctx.deps, flows) if topic and topic.get("office") else None) or flow_contact(flow) \
        or (rule_contact(rules[0], ctx) if rules else None)
    content_rules = [r for r in rules if not r.get("feature") and str(r.get("content") or "").strip()]
    rule = content_rules[0] if content_rules else None
    g = ctx.group

    if qtype == "status":
        if g == "visitor":
            return need_login(topic)
        apps = ctx.data("/api/applications/mine") if g in ("student", "parent") else None
        if isinstance(apps, list) and topic:
            mine = [a for a in apps if any(w in str(a.get("business_name") or "") for w in topic["triggers"])]
            if mine:
                a = mine[0]
                return new_card(topic, qtype, f"「{a.get('business_name')}」目前：{a.get('status', '')}。",
                                actions=[{"label": "我的申請", "url": "/#checklist", "kind": "link"}])
            return new_card(topic, qtype, f"你目前沒有「{topic['title']}」的線上申請。")
        return None
    # 學生的說法在同義詞字典裡直接對到這一條 (例：「改名字」→「更改姓名或身分證字號」、「領件」→「註冊組領件時間」)：
    # 這條就是在回答這件事，直接引用整段 (不只第一句)；「什麼時候」「多少」類要內容有數字才算答到
    mapped = rule if rule and rule_title(rule) in (ctx.found.get("terms") or ()) else None
    if mapped and qtype in ("when", "amount", "change", "yesno", "eligibility") and not (qtype == "when" and dates) and \
            (qtype not in ("when", "amount") or re.search(r"\d", str(mapped.get("content")))):
        body = re.sub(r"\s+", " ", str(mapped["content"])).strip()
        return new_card(topic, qtype, body if len(body) <= 200 else body[:200] + "…", source=rule_source(mapped), contact=contact)
    if qtype == "when":
        if dates:
            d = dates[0]
            left = days_left(d["end_date"], ctx.today)
            tail = f"，還剩 {left} 天" if left is not None and left >= 0 else ("，已經截止" if left is not None else "")
            return new_card(topic, qtype, f"「{d['title']}」{md(d['end_date'])}截止{tail}。",
                            lines=[f"{x['title']}：{md(x['end_date'])}" for x in dates[1:5]], contact=contact)
        if flow and flow.get("deadline_week_info"):
            return new_card(topic, qtype, f"受理期間：{flow['deadline_week_info'].rstrip('。')}。", contact=contact)
        return not_announced(topic, ctx, contact)
    if qtype == "who":
        if contact:
            return new_card(topic, qtype, f"找{contact['office']}，電話 {contact['phone']}。" if contact.get("phone") else f"找{contact['office']}。",
                            lines=[x for x in (f"地點：{contact.get('location')}" if contact.get("location") else "",
                                               f"上班時間：{contact.get('hours')}" if contact.get("hours") else "") if x],
                            contact=contact)
        return no_data(topic, ctx, "承辦單位的資料")
    if qtype == "where":
        if places and (not topic or topic["key"] == "place"):
            return _place(qtype, ctx, q, places)
        if contact and contact.get("location"):
            return new_card(topic, qtype, f"在{contact['location']}（{contact['office']}）。", contact=contact)
        return no_data(topic, ctx, "這個地點的資料")
    if qtype == "hours":
        if "圖書館" in q:  # 流程上的時間是承辦人上班時間，不是開館時間，不能拿來回答
            from .topics import OFFICE_LINKS
            card = no_data(topic, ctx, "圖書館開放時間的資料", contact_for("圖書館", ctx.deps) or {"office": "圖書館", "location": "", "phone": "", "hours": ""})
            card["actions"] = [official_link(OFFICE_LINKS["圖書館"])]
            return card
        c = office_in(q, ctx) or contact
        if c and c.get("hours"):
            return new_card(topic, qtype, f"{c['office']}上班時間：{c['hours']}。", contact=c)
        return no_data(topic, ctx, "開放時間的資料", c)
    if qtype == "prepare":
        docs = split_docs((flow or {}).get("required_docs"))
        if docs:
            return new_card(topic, qtype, f"要 {len(docs)} 樣：" + "、".join(docs[:6]) + "。", contact=contact)
        if rule and re.search(r"[＋+]|申請書|照片|證明", str(rule.get("content"))):
            return new_card(topic, qtype, first_sentence(rule["content"]), source=rule_source(rule), contact=contact)
        return no_data(topic, ctx, "要準備哪些文件的資料", contact)
    if qtype == "form":
        with_form = [f for f in flows if f.get("form_download_url")]
        if with_form:
            f = with_form[0]
            if g == "visitor" and topic and topic.get("im_forms") and "資訊管理" in flow_office(f):
                return new_card(topic, qtype, "這張表單限在校生使用，請登入後下載。", actions=[LOGIN], contact=contact)
            where = f.get("office_location") or flow_office(f)
            return new_card(topic, qtype, f"點下方下載「{f['business_name']}」，填好送到{where}。",
                            actions=[{"label": f"下載：{x['business_name']}", "url": x["form_download_url"], "kind": "download"}
                                     for x in with_form[:4]],
                            contact=flow_contact(f))
        return no_data(topic, ctx, "這張表單", contact)
    if qtype in ("what", "compare", "consequence") and rule:
        steps_src = rule_source(rule)
        lead = {"consequence": f"依《{rule.get('doc_name') or rule_title(rule)}》：", "compare": "", "what": ""}[qtype]
        return new_card(topic, qtype, lead + first_sentence(rule["content"], 120),
                        lines=[first_sentence(r["content"], 100) for r in content_rules[1:3]],
                        source=steps_src, contact=contact)
    if qtype in ("what", "compare", "consequence", "yesno", "change", "eligibility", "amount"):
        # 資料庫沒有這條規定：不猜
        if rule and qtype in ("amount", "eligibility") and re.search(r"\d", str(rule.get("content"))):
            return new_card(topic, qtype, first_sentence(rule["content"], 120), source=rule_source(rule), contact=contact)
        return no_data(topic, ctx, "這項規定的資料", contact)
    if qtype == "trouble":
        fix = next((r for r in content_rules if re.search(r"補|換發|掛失|更正", rule_title(r) + str(r.get("content")))), None)
        if fix:
            c = rule_contact(fix, ctx) or contact
            office = (c or {}).get("office", "")
            return new_card(topic, qtype, (f"先到{office}申請補辦：" if office else "") + first_sentence(fix["content"], 100),
                            lines=[first_sentence(r["content"], 100) for r in content_rules if r is not fix][:2],
                            source=rule_source(fix), contact=c)
        qtype = "how"
    if qtype in ("how", "only_topic", "trouble"):
        if flow:
            sc = steps_card(flow)
            if sc:
                if g == "visitor" and topic and topic.get("student_only"):
                    return new_card(topic, "how", "這是在校生的申請，流程是：" + sc["first"].split("：", 1)[-1] + "登入後可以線上申請。",
                                    steps=sc["steps"], actions=[LOGIN], contact=contact)
                acts = []
                if flow.get("form_download_url"):
                    acts.append({"label": "下載表單", "url": flow["form_download_url"], "kind": "download"})
                if flow.get("system_url"):
                    acts.append(official_link(flow["system_url"]) | {"label": "線上系統"})
                return new_card(topic, "how", sc["first"], steps=sc["steps"], actions=acts, contact=contact)
        if rule:
            return new_card(topic, "how", first_sentence(rule["content"], 120), source=rule_source(rule), contact=contact)
    return None


def rule_office(rule):
    """規章內容寫的受理單位：「由教務處 註冊組受理」「承辦：教務處 註冊組」"""
    m = re.search(r"由([^，。由]{2,20}?)受理|承辦：(.+?)）|是([^，。]{2,20}?)的(?:規定|法規)", str((rule or {}).get("content") or ""))
    return next((g for g in m.groups() if g), "").replace(" ", "") if m else ""


def rule_contact(rule, ctx):
    office = rule_office(rule)
    return (contact_for(office, ctx.deps) or {"office": office, "location": "", "phone": "", "hours": ""}) if office else None


def link_only_card(flow, ctx):
    """對到項目但資料庫只有官網連結：說明公告在哪個網站的哪一頁，給前往按鈕"""
    office = flow_office(flow)
    url = flow.get("form_download_url") or flow.get("system_url") or ""
    m = re.search(r"來源：(\S+)", str(flow.get("required_docs") or ""))
    url = url or (m.group(1) if m else "")
    site = f"{office}網站" if is_ukn(url) else "外部網站"
    card = new_card(None, "link_only", f"這件事公告在{site}的「{flow['business_name']}」頁面，本站還沒整理詳細步驟。",
                    contact=flow_contact(flow))
    link = official_link(url)
    card["actions"] = [link] if link else []
    return card


def is_link_only(flow):
    steps = [s for s in flow.get("steps_json") or [] if str(s).strip()]
    return len(steps) <= 1 and (not steps or re.search(r"參閱|連結|官網|網頁", str(steps[0]))) and \
        bool(flow.get("form_download_url") or flow.get("system_url") or "來源：" in str(flow.get("required_docs") or ""))


def grams(text):
    t = re.sub(r"[\s（）()「」、，\-－]", "", str(text or ""))
    return {t[i:i + 2] for i in range(len(t) - 1)}


def relevance(core, title, terms=()):
    """主題詞有幾成出現在標題裡 (0～1)；第二個數字是標題有多貼近 (同分時短標題優先)"""
    g, tg = grams(core), grams(title)
    if not g:
        return (0, 0)
    cover = len(g & tg) / len(g)
    if cover < 0.5 and title in terms:  # 同義詞比對理解成這一條
        cover = 0.5
    return (cover, len(g & tg) / max(len(tg), 1))


MIN_RELEVANCE = 0.5  # 低於一半就不拿來回答，免得自信地答錯


def relevant(items, title_of, core, terms=()):
    scored = [(relevance(core, title_of(x), terms), -i, x) for i, x in enumerate(items)]
    return [x for sc, _, x in sorted(scored, key=lambda y: (y[0], y[1]), reverse=True) if sc[0] >= MIN_RELEVANCE]


def core_flows(question, deps, limit=3):
    """用主題詞比申辦流程名稱 (檢索沒找到時的備案，例：「兵役緩徵」→「兵役業務作業程序」)"""
    return relevant(_all_flows(deps), lambda f: str(f.get("business_name") or ""), core_words(question))[:limit]


# 老師問「某某的成績」：不在導師班就說看不到；學生、家長問別人的資料也一樣
# 常見姓氏開頭、3 個字以上才當成人名 (「實習的成績」「上學期的成績」不是人名)
SURNAMES = ("陳林黃張李王吳劉蔡楊許鄭謝郭洪曾邱廖賴周徐蘇葉莊呂江何蕭羅高潘簡朱鍾彭游詹胡施沈余盧梁趙顏柯翁魏孫戴范方宋鄧杜傅侯曹薛丁卓阮馬董唐溫藍蔣石古紀姚連馮歐程湯黎田康姜汪白鄒尤巫鐘涂龔嚴韓袁"
            "金童陸夏柳凃邵錢伍倪溥于譚駱熊任甘秦顧毛章史官萬俞雷粘饒闕")
OTHER_PERSON = re.compile(rf"^([{SURNAMES}][\u4e00-\u9fff]{{2,3}})(?:同學)?的(成績|資料|出缺勤|缺曠|曠課|請假|課表|操行|獎懲|學分|聯絡)")


# 12/24：「科主任是誰」「資管科主任」→ 依教師名錄職稱找主任／代理主任 (跟申辦流程科主任關卡同一套判斷，不寫死人名)
CHAIR_DEPTS = (("資管", "資訊管理科"), ("資訊管理", "資訊管理科"), ("護理", "護理科"), ("視光", "視光科"),
               ("數位影視", "數位影視動畫科"), ("動畫", "數位影視動畫科"), ("應外", "應用外語科"), ("應用外語", "應用外語科"),
               ("企管", "企業管理學系"), ("企業管理", "企業管理學系"), ("嬰保", "嬰幼兒保育學系"), ("幼保", "嬰幼兒保育學系"),
               ("長照", "長期照護學系"), ("長期照護", "長期照護學系"))
CHAIR_ASK = re.compile(r"(科|系)主任|主任是誰|主任分機|主任找誰")
NOT_CHAIR = ("副主任", "主任秘書", "中心主任", "處主任", "組主任", "室主任", "院長")


def chair_card(question, ctx):
    q = re.sub(r"\s+", "", str(question or ""))
    if "主任" not in q or any(w in q for w in NOT_CHAIR) or re.search(r"(中心|處|組|室)(的)?主任", q):
        return None
    dept = next((d for alias, d in CHAIR_DEPTS if alias in q), None)
    if not CHAIR_ASK.search(q) and not dept:
        return None
    dept = dept or "資訊管理科"  # 沒講哪一科：本站是資管科的
    short = {"資訊管理科": "資管科", "企業管理學系": "企管系", "嬰幼兒保育學系": "嬰保系", "長期照護學系": "長照系",
             "應用外語科": "應外科", "數位影視動畫科": "數位影視動畫科"}.get(dept, dept)
    try:
        import applications
        import faculty
        profiles = faculty.load_profiles()
        chair = applications.dept_chair_profile(dept, profiles)
    except Exception:
        chair = None
    where, phone = __import__("campus.official_map", fromlist=["office_location"]).office_location(dept)
    office = {"office": f"{short}辦公室", "location": where, "phone": phone, "hours": ""}
    if not chair:
        return new_card(None, "who", f"教師名錄查不到{short}主任，可以打{short}辦公室問。", contact=office)
    name = re.sub(r"\s*老師\s*$", "", str(chair.get("name") or "")).strip()
    acting = applications.chair_rank(chair.get("title")) == 1
    ext = ""
    try:
        from campus.facilities import published_teachers
        t = next((x for x in published_teachers() if re.sub(r"\s*老師\s*$", "", str(x.get("name") or "")) == name), None)
        ext = str((t or {}).get("ext") or "").strip()
    except Exception:
        pass
    note = "，".join(x for x in ("代理主任" if acting else "", ext) if x)
    first = f"{short}主任是{name}" + (f"（{note}）" if note else "") + "。"
    lines = [f"職稱：{chair.get('title')}"] if chair.get("title") else []
    lines.append("線上申辦的「科主任簽核」由主任簽；主任還沒有系統帳號時，由科辦代為送簽。")
    return new_card(None, "who", first, lines=lines, contact=office,
                    actions=[{"label": "老師辦公室與分機", "url": "/#map", "kind": "link"}])


def privacy_card(question, ctx):
    m = OTHER_PERSON.match(str(question or "").strip())
    if not m or m.group(1) in ("高中部", "高年級", "任課老師") or m.group(1) == ctx.full_name:
        return None
    name, what = m.group(1), m.group(2)
    if ctx.group == "teacher":
        names = getattr(ctx.deps, "advisee_names", None)
        mine = names() if names else []
        if name in mine:
            return new_card(None, "privacy", f"{name}在你的導師班，可以在「我的導師班」看{what}。",
                            actions=[{"label": "我的導師班", "url": "/#my-class", "kind": "link"}])
        return new_card(None, "privacy", "這位學生不在你的導師班，看不到他的資料。")
    if ctx.group == "visitor":
        return new_card(None, "privacy", "個人資料需要登入才能看，而且只能看自己的。", actions=[LOGIN])
    if ctx.group in ("student", "parent"):
        return new_card(None, "privacy", "只能看你自己的資料，看不到其他同學的。" if ctx.group == "student" else "只能看你綁定的孩子的資料。")
    return None


def suggest_topics(question, n=3):
    """對不到主題時：用字的重疊挑最接近的主題"""
    q = core_words(question) or str(question or "")
    scored = []
    for t in CARD_TOPICS:
        if t.get("needs_place"):
            continue
        words = t["triggers"] + (t["title"],)
        score = max((sum(1 for ch in set(w) if ch in q) / max(len(w), 1) for w in words), default=0)
        scored.append((score, t))
    scored.sort(key=lambda x: -x[0])
    return [t for s, t in scored[:n] if s > 0.5]  # 只有一個字一樣 (學生證、學費) 不算接近


# 本站功能直達 (常見搜尋的預設按鈕也會用到)：整句就是這些字才算
def _signing(ctx):
    """老師、行政人員：請假＋線上申辦有幾件等我簽"""
    if ctx.group not in ("teacher", "staff"):
        return None
    leave, apps = ctx.data("/api/leave-requests/review"), ctx.data("/api/applications/review")
    if not isinstance(leave, list) and not isinstance(apps, list):
        return None
    a, b = len(leave or []), len(apps or [])
    first = f"你有 {a + b} 件等你簽核：請假 {a} 件、線上申辦 {b} 件。" if a + b else "目前沒有等你簽核的案件。"
    return new_card(None, "status", first, actions=[{"label": "去簽核", "url": "/", "kind": "link"}] if a + b else [])


SITE_FEATURES = [  # (關鍵字, 第一句, 按鈕文字, 連結)
    (("校園地圖", "地圖"), "校園地圖可以查大樓、教室、處室和老師辦公室的位置。", "打開校園地圖", "/#map"),
    (("找老師", "老師辦公室"), "在搜尋框打老師姓名，或到校園地圖查老師辦公室和專長。", "打開校園地圖", "/#map"),
    (("預約參觀", "參觀"), "可以在首頁的「預約參觀」線上填時間和人數。", "預約參觀", "/#visit"),
    (("交通", "天氣", "公車"), "「天氣與交通」有上學路線、目前天氣和預報。", "看天氣與交通", "/#traffic"),
]


PASSWORD_Q = re.compile(r"忘記?(?:了|我的|登入|帳號){0,2}密碼|密碼.{0,3}忘|重設密碼|改密碼|密碼錯誤|登不進去|無法登入|登入失敗|帳號被鎖")


def feature_card(question, ctx):
    q = re.sub(r"(怎麼走|怎麼去|怎麼|在哪裡|在哪|資訊|？|\?)", "", str(question or "")).strip()
    if q in ("簽核", "待簽核", "我要簽核", "待辦"):
        return _signing(ctx)
    if PASSWORD_Q.search(q):
        return new_card(None, "trouble", "目前是示範系統，請用示範帳號登入；忘記密碼時，在登入頁按「忘記密碼？」通知網站管理員。",
                        lines=["學校系統的密碼請洽資訊暨圖書中心資訊組，分機 370、372～374，或來信 cc@ukn.edu.tw。"],
                        actions=[{"label": "前往登入頁", "url": "/login", "kind": "link"}])
    for words, first, label, url in SITE_FEATURES:
        if q in words:
            return new_card(None, "where" if url == "/#map" else "what", first, actions=[{"label": label, "url": url, "kind": "link"}])
    return None


def build_card(question, ctx, places=(), dates=(), depth=0):
    """回傳回答卡 dict；depth=1 是「猜你想知道」展開用的，不再往下產生追問"""
    q = str(question or "").strip()
    places, dates = list(places), list(dates)
    found = ctx.found
    fuzzy = bool(found.get("fallback"))  # 只是名字有點像的結果：不拿來回答
    flows = [] if fuzzy else [f for _, f in found.get("flows", [])]
    rules = [] if fuzzy else [r for _, r in found.get("rules", []) if not r.get("feature") and str(r.get("content") or "").strip()]
    types = classify(q)
    qtype = types[0] if types else "only_topic"
    done = lambda card: _finish(card, ctx, depth, types, q)

    direct = privacy_card(q, ctx) or chair_card(q, ctx) or feature_card(q, ctx)
    if direct:
        return done(direct)

    core = core_words(q)
    rules = relevant(rules, rule_title, core, found.get("terms") or ())
    topic = match_card_topic(q, places)
    if topic and topic["key"] == "place":
        return done(_place(qtype, ctx, q, places) or generic(topic, qtype, ctx, q, [], rules, dates, places))
    if topic:
        handler = HANDLERS.get(topic["key"])
        card = handler(qtype, ctx, q) if handler else None
        if card is None and handler and qtype == "only_topic":  # 只打主題：登入用「資格」類，沒登入用「怎麼辦」類
            card = handler("eligibility" if ctx.logged_in else "how", ctx, q) or handler("how", ctx, q)
        if card is None:
            tf = relevant(topic_flows(topic, ctx), lambda f: str(f.get("business_name") or ""), core) or topic_flows(topic, ctx)
            card = generic(topic, "how" if qtype == "only_topic" else qtype, ctx, q, tf, rules, dates, places)
        return done(card or no_data(topic, ctx))

    # 沒有對到固定主題：其他處室的事、只有連結，都對不到就列最接近的
    name_of = lambda f: str(f.get("business_name") or "")
    pool = relevant(flows, name_of, core, found.get("terms") or ()) if len(core) >= 2 else []
    pool += [f for f in core_flows(q, ctx.deps) if f not in pool]
    if types and core:
        best_flow = relevance(core, name_of(pool[0])) if pool else (0, 0)
        best_rule = relevance(core, rule_title(rules[0])) if rules else (0, 0)
        if pool and is_link_only(pool[0]) and best_flow >= best_rule:
            return done(link_only_card(pool[0], ctx))
        if not pool and not rules:  # 只指路、不下結論，所以主題詞對到開頭就可以 (「兵役緩徵」→「兵役業務作業程序」)
            head = next((f for f in _all_flows(ctx.deps) if len(core) >= 3 and core[:2] in name_of(f) and is_link_only(f)), None)
            if head:
                return done(link_only_card(head, ctx))
        use = pool if qtype == "form" or (pool and best_flow > best_rule) else []
        if use or rules or dates or office_in(q, ctx):
            if not use and not rules and office_in(q, ctx):  # 直接問處室：「註冊組電話」
                c = office_in(q, ctx)
                if qtype == "hours" and c.get("hours"):
                    return done(new_card(None, qtype, f"{c['office']}上班時間：{c['hours']}。", contact=c))
                if qtype == "where" and c.get("location"):
                    return done(new_card(None, qtype, f"{c['office']}在{c['location']}。", contact=c))
                if qtype == "who":
                    return done(new_card(None, qtype, f"{c['office']}電話：{c['phone']}。", contact=c))
            card = generic(None, qtype, ctx, q, use, rules, dates, places)
            if card:
                office = (card.get("contact") or {}).get("office") or ""
                if card["type"] == "how" and office and "資訊管理" not in office:
                    card["first"] = f"這件事由{office}辦理。" + card["first"]
                    card["type"], card["type_label"] = "other_office", TYPE_LABEL["other_office"]
                return done(card)
    if places:
        return done(_place("where", ctx, q, places))
    # 問法沒有類型詞 (「哪些課要紙本選課」)，但同義詞字典直接對到某一條規定：就用那條回答，不要只列「你可能想知道」
    if rules and rule_title(rules[0]) in (found.get("terms") or ()):
        r = rules[0]
        body = re.sub(r"\s+", " ", str(r["content"])).strip()
        return done(new_card(None, "how", body if len(body) <= 200 else body[:200] + "…", source=rule_source(r), contact=rule_contact(r, ctx)))
    near = [{"label": re.sub(r"^\d{1,2}[.-]\s*", "", x), "q": x} for x in  # 拿掉編號「1-」，保留學期「115-1」
            [rule_title(r) for r in rules[:2]] + [name_of(f) for f in (pool or flows)[:2]]]  # 下面有列結果，就不說「沒有這項資料」
    near += [{"label": t["title"], "q": "LINE" if t["key"] == "line" else t["triggers"][0]} for t in suggest_topics(q)]
    near = list({x["label"]: x for x in near}.values())[:3]
    card = new_card(None, "no_topic", "我不太確定你要查什麼，你可能想知道：" + "、".join(x["label"] for x in near) + "。" if near else
                    "本站沒有這項資料，可以換個說法再找一次。", suggest=near)
    return done(card)


def _finish(card, ctx, depth, types, q=""):
    card["asked"] = types[0] if types else "only_topic"
    if depth == 0:  # 問題帶到身體不舒服、受傷、家裡有事：先關心一句，再接答案 (assistant/care.py COMFORT)
        from .care import comfort_line
        line = comfort_line(q)
        if line:
            leave = card.get("topic") == "leave" or "請假" in str(card.get("first") or "")
            card["comfort"] = line + ("下面是請假的方式：" if leave else "下面是你問的資料：")
    card["also"] = [TYPE_LABEL[k] for k in types[1:]]
    card["lines"] = [x for x in card.get("lines") or [] if x]
    card["actions"] = [a for a in card.get("actions") or [] if a]
    card.setdefault("suggest", [])
    topic = TOPIC_BY_KEY.get(card.get("topic"))
    if not card.get("contact") and topic and topic.get("office"):
        card["contact"] = contact_for(topic["office"], ctx.deps)
    if depth == 0 and topic:
        card["followups"] = [{"label": lbl, "q": fq} for lbl, fq in followups_for(topic, ctx.group) if fq][:MAX_FOLLOWUPS]
    return card


def followups_for(topic, group):
    """各身分的追問；沒有專屬清單時：行政人員用老師的、家長和訪客用學生的但拿掉「我的…」這類個人問題"""
    f = topic.get("followups") or {}
    if group in f:
        return f[group]
    if group == "staff" and "teacher" in f:
        return f["teacher"]
    base = f.get("student") or []
    if group == "visitor":
        return [(lbl, q) for lbl, q in base if "我" not in lbl + q]
    return base


def popular_key(card):
    """常見搜尋的計次鍵：對到的主題＋問題類型；對不到主題、個人化 (我的…)、別人的資料、查不到的都不計"""
    if not card or not card.get("topic") or card["topic"] == "place":
        return None
    if card.get("asked") == "status" or card["type"] in ("status", "privacy", "no_topic", "no_data") and card.get("asked") != "only_topic":
        return None
    return f"{card['topic']}|{card.get('asked') or card['type']}"
