"""智慧搜尋「關懷轉介」(試算表「智慧搜尋回答規則」的關懷轉介那一列)

問題裡出現撐不下去、不想活這類字眼時，搜尋結果最上面先放學生輔導中心和安心專線：
- 比所有問題類型都先判斷，對不到主題也一樣顯示；訪客、學生、家長、老師都看得到
- 系統不做輔導、不追問，內容不送給任何 AI
- 完全不記錄：不寫搜尋紀錄、不寫對不到的詞、不計入常見搜尋；前端也不存最近搜尋 (static/js/search-card.js)
"""
import re

# 不用單獨的「心理」「壓力」，免得「心理學幾學分」也觸發。
# 改這兩份清單時，static/js/search-card.js 的 CARE_WORDS、CARE_EXCLUDES 要一起改 (tests/test_care.py 會比對)
CARE_WORDS = ("壓力很大", "壓力好大", "壓力太大", "壓力超大", "撐不下去", "撐不住", "不想活", "活不下去", "想死", "自殺", "輕生",
              "自殘", "自傷", "傷害自己", "結束生命", "想不開", "想放棄", "好難過")
# 先拿掉再比的字：「減輕生活負擔」「年輕生」不是「輕生」，「來自殘障家庭」不是「自殘」
CARE_EXCLUDES = ("減輕", "年輕", "來自")

CARE_CARD = {
    "first": "辛苦了。不管是你自己，還是你關心的人，都不用一個人撐著，可以找人聊聊。",
    "center": {"office": "學生輔導中心", "location": "行政大樓 1 樓", "phone": "(02)2632-1181 轉 440～443", "tel": "0226321181",
               "booking": "學生資訊系統 → 學務系統 → 諮商申請系統"},
    "hotline": {"name": "衛福部安心專線", "phone": "1925", "hours": "24 小時"},
}

# 拿掉觸發字後，只剩這些字就不算另外問了一件事
_CHATTER = re.compile(r"學生(?!證)|同學|孩子|小孩|朋友|家人|室友|有人|自己|睡不著|說|想|要|不|讓|被|人|跟|最近|真的|感覺|覺得|每天|一直|已經|有點|突然|現在|今天|我|你|好|很|快|都|就|也|又|會|到|不知道|該|[，。、；：…~～.,;:]")


def _compact(text):
    text = re.sub(r"\s", "", str(text or ""))
    for w in CARE_EXCLUDES:
        text = text.replace(w, "□")
    return text


def is_care(text):
    t = _compact(text)
    return any(w in t for w in CARE_WORDS)


def other_question(text):
    """拿掉觸發字後還有沒有另外問一件事 (例：「壓力很大，休學怎麼申請」→「，休學怎麼申請」)；沒有就回空字串"""
    from .answer_card import core_words
    t = re.sub(r"\s", "", str(text or ""))
    for w in sorted(CARE_WORDS, key=len, reverse=True):
        t = t.replace(w, "，")
    return t.strip("，。？?！!") if len(_CHATTER.sub("", core_words(t))) >= 2 else ""
