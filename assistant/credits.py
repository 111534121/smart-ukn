"""智慧搜尋回答卡：修課學分 (暑修、每學期上下限、通識、輔系、學分費、單一科目)

「學分」不等於「畢業學分」：只有問到畢業，或「我還差幾學分」這類個人累計，才是 graduation 主題；其他學分問題在這裡分。
數字先用資料庫的常見問答／規章原文，資料庫沒有那一條才用下面抄自官網的句子 (附來源網址)；都沒有就說本站沒有這項資料。
"""
import re

FAQ_URL = "https://daa.ukn.edu.tw/p/412-1021-566.php?Lang=zh-tw"        # 教務處 課程與教學組 常見問答
GENERAL_URL = "https://cge.ukn.edu.tw/var/file/14/1014/img/560/941506352.pdf"  # 一般通識課程修習原則 (108.12.18)
MINOR_URL = "https://daa.ukn.edu.tw/var/file/21/1021/img/172/467748935.pdf"    # 學生修讀輔系辦法 (104.09.22)

SUMMER = re.compile(r"暑修|暑期|寒修|暑假")
MONEY = re.compile(r"錢|費|元|貴")
CREDIT = re.compile(r"學分(?!抵免|費)")
# 問畢業，或問自己累計了多少
GRADUATION = re.compile(r"畢業(?!證|生|校友|典禮|照|專題)|還差|還缺|差(?:幾|多少)|(?:已|總共|目前|累計|累積|修了|修過|拿了|拿到).{0,6}學分|"
                        r"學分.{0,3}(?:夠|審查|進度)|^我.{0,2}有(?:幾|多少)學分|^(?:總)?學分$")
TERM = re.compile(r"學期|最多|最少|至少|上限|下限|超修|修課學分|^(?:我)?(?:可以|能|要)?(?:修|選)(?:幾|多少)個?學分")
OTHER_TOPICS = re.compile(r"實習|專題|重補修|重修|補修|擋修|交換|獎學金")  # 這些主題自己回答


def credit_kind(question):
    """summer / summer_fee / fee / general / minor / term / course；不是修課學分的問題回 None"""
    q = re.sub(r"\s", "", str(question or ""))
    if SUMMER.search(q) and "獎" not in q:
        if MONEY.search(q):
            return "summer_fee"
        return "summer" if CREDIT.search(q) else None
    if "抵免" in q or OTHER_TOPICS.search(q):
        return None
    if "學分費" in q:
        return "fee"
    if not CREDIT.search(q):
        return None
    if "通識" in q:
        return "general"
    if re.search(r"輔系|輔學程", q):
        return "minor"
    if GRADUATION.search(q):
        return None
    return "term" if TERM.search(q) else "course"


def is_graduation(question):
    q = re.sub(r"\s", "", str(question or ""))
    if credit_kind(q):
        return False
    return bool(re.search(r"畢業(?!證|生|校友|典禮|照|專題)", q) or (CREDIT.search(q) and GRADUATION.search(q)))


def course_name(question):
    """「心理學是幾學分」→「心理學」"""
    q = re.sub(r"\s|[？?。!！]", "", str(question or ""))
    q = re.split(r"一共|總共|這門|這堂|這科|(?:幾|多少)個?學分", q)[0]
    return re.sub(r"(?:是|有|要|修|算|的|課|需要|可以)+$", "", q)


def find_courses(name, courses):
    """科目名稱完全一樣的；沒有才找名稱裡有這幾個字的 (最多 5 門)"""
    norm = lambda s: re.sub(r"[\s（）()]", "", str(s or "")).lower()
    key = norm(name)
    if len(key) < 2:
        return []
    rows = {(c["course_name"], int(c["credits"])) for c in courses if c.get("credits")}
    exact = sorted(r for r in rows if norm(r[0]) == key)
    return exact or sorted(r for r in rows if key in norm(r[0]))[:5]
