"""
個資比對 (純函式，不碰檔案、Flask)：輸入一行一行的字與每個字的位置，找出要塗黑的範圍。

一行 = [(字, (左, 上, 右, 下)), ...]，空白已經拿掉 (OCR 常把「A123 456789」切開，拿掉空白才比得到)。
回傳 [{"kind": 類別, "box": (左, 上, 右, 下)}]；**不回傳比對到的文字本身**，
呼叫端 (存檔、寫 log) 拿不到個資明文，從源頭避免外洩。

比對順序有意義：先比格式最明確的 (Email、身分證)，後面的規則不會再蓋到前面已經比到的字。
"""
import re

ID = "身分證字號"
BIRTH = "出生日期"
PHONE = "電話"
ADDRESS = "地址"
ACCOUNT = "帳號"
EMAIL = "Email"
KINDS = (ID, BIRTH, PHONE, ADDRESS, ACCOUNT, EMAIL)

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
# 身分證：英文字母 + 1/2 + 8 碼；新式居留證第二碼是 8/9，舊式是 A-D
ID_RE = re.compile(r"(?<![A-Za-z0-9])[A-Z][12ABCD89]\d{8}(?!\d)")
MOBILE_RE = re.compile(r"(?<![\d-])(?:\+?886-?|0)9\d{2}-?\d{3}-?\d{3}(?![\d-])")
LANDLINE_RE = re.compile(r"(?<![\d-])(?:\(0\d{1,2}\)|0\d{1,2}-)\d{3,4}-?\d{4}(?:#\d{1,5})?(?![\d-])")
# 有標籤的帳號：帳號、存摺、局號… 後面的數字 (6 碼以上，可夾 -)
ACCOUNT_LABEL_RE = re.compile(r"(?:帳號|帳戶|存摺|戶號|局號|局帳號|Account(?:No\.?)?)[:：]?([0-9][0-9-]{4,28}[0-9])", re.I)
# 沒標籤但很長的數字 (11 碼以上)：銀行、郵局帳號；比電話、學號都長，不會誤抓
LONG_DIGITS_RE = re.compile(r"(?<![\d-])\d[\d-]{9,30}\d(?![\d-])")
DATE_RE = re.compile(r"(?:民國)?\d{2,4}[年./-]\d{1,2}[月./-]\d{1,2}日?")
BIRTH_LABEL_RE = re.compile(r"出生|生日|Birth|DOB", re.I)
ADDRESS_LABEL_RE = re.compile(r"(?:戶籍地址|通訊地址|聯絡地址|居住地址|戶籍地|地址|住址|住所|Address)[:：]?(.{4,})", re.I)
CITY = r"(?:[臺台][北中南東]|新北|桃園|新竹|苗栗|彰化|南投|雲林|嘉義|屏東|宜蘭|花蓮|基隆|高雄|澎湖|金門|連江)[市縣]"
ADDRESS_RE = re.compile(CITY + r"[一-鿿0-9\-之]{2,40}?(?:號(?:[0-9之\-]+樓(?:之\d+)?)?|樓)")
ADDRESS_HINT = re.compile(r"[路街段巷弄號里村]")


def _digits(s):
    return sum(c.isdigit() for c in s)


def find_spans(text):
    """一行文字 → [(開始, 結束, 類別)]，不重疊"""
    taken = [False] * len(text)
    spans = []

    def add(start, end, kind):
        if start >= end or any(taken[start:end]):
            return
        for i in range(start, end):
            taken[i] = True
        spans.append((start, end, kind))

    for m in EMAIL_RE.finditer(text):
        add(m.start(), m.end(), EMAIL)
    for m in ID_RE.finditer(text):
        add(m.start(), m.end(), ID)
    for m in ACCOUNT_LABEL_RE.finditer(text):
        add(m.start(1), m.end(1), ACCOUNT)
    for m in MOBILE_RE.finditer(text):
        add(m.start(), m.end(), PHONE)
    for m in LANDLINE_RE.finditer(text):
        add(m.start(), m.end(), PHONE)
    for m in LONG_DIGITS_RE.finditer(text):
        if _digits(m.group()) >= 11:
            add(m.start(), m.end(), ACCOUNT)
    # 出生日期：同一行有「出生、生日」的日期，或日期後面緊接「生」(例：民國90年1月1日生)
    birth_line = bool(BIRTH_LABEL_RE.search(text))
    for m in DATE_RE.finditer(text):
        if birth_line or text[m.end():m.end() + 1] == "生":
            add(m.start(), m.end(), BIRTH)
    # 地址：有「地址、住址」標籤就遮後面整段；沒有標籤則找「縣市＋路街…號」
    for m in ADDRESS_LABEL_RE.finditer(text):
        add(m.start(1), m.end(1), ADDRESS)
    for m in ADDRESS_RE.finditer(text):
        if ADDRESS_HINT.search(m.group()):
            add(m.start(), m.end(), ADDRESS)
    return sorted(spans)


def find_boxes(lines, pad=2):
    """lines：[[(字, (左, 上, 右, 下)), ...], ...] → [{"kind", "box"}]，box 是比對到的字合起來的外框 (外擴 pad)"""
    found = []
    for line in lines:
        if not line:
            continue
        text = "".join(ch for ch, _ in line)
        for start, end, kind in find_spans(text):
            boxes = [b for _, b in line[start:end]]
            found.append({"kind": kind, "box": (min(b[0] for b in boxes) - pad, min(b[1] for b in boxes) - pad,
                                                max(b[2] for b in boxes) + pad, max(b[3] for b in boxes) + pad)})
    return found
