"""智慧搜尋的常見搜尋按鈕與回答卡 👍/👎 統計 (12/19 交辦二，試算表「常見搜尋」那幾列)

存在 JSON store 的 search_card_stats 區塊，只存「日期 → 主題|類型 → 次數」：
- 不存是誰搜的、原始搜尋字串 (所以不會有學號、姓名、不雅字)
- 對不到主題、個人化問題 (我的…)、別人的資料都不計 (answer_card.popular_key 回 None)
- 常見搜尋：最近 30 天、依身分 (學生／老師／訪客) 分開，取前 6 個、少於 3 次不列；不夠用預設清單補滿
- 每小時重算一次；管理員可以釘選或隱藏
"""
import threading
import time
from datetime import date, timedelta

from .answer_card import TOPIC_BY_KEY, TYPE_LABEL

WINDOW_DAYS = 30
KEEP_DAYS = 35
TOP_N = 6
MIN_COUNT = 3
CACHE_SECONDS = 3600
GROUPS = ("student", "teacher", "visitor")
GROUP_NAMES = {"student": "學生", "teacher": "老師", "visitor": "訪客"}
ADMIN_ROLES = ("管理員", "系統管理員")
MAX_PINNED, MAX_HIDDEN = TOP_N, 30

# 資料不夠時補滿用的預設按鈕 (試算表第 74 列)
DEFAULTS = {
    "student": ["獎學金", "請假", "實習志願", "推薦選課", "畢業學分", "找老師"],
    "teacher": ["簽核", "實習志願審核", "選課輔導"],
    "visitor": ["校園地圖", "預約參觀", "交通"],
}

# 按鈕文字：主題名稱＋類型 (「獎學金」和「獎學金有哪些」算同一個鍵，按鈕顯示成同一句)
PHRASE = {
    "only_topic": "{t}", "how": "{t}怎麼申請", "when": "{t}什麼時候截止", "prepare": "{t}要準備什麼", "who": "{t}找誰",
    "eligibility": "{t}", "amount": "{t}要多少", "form": "{t}表單下載", "yesno": "{t}", "change": "{t}可以修改嗎",
    "what": "{t}是什麼", "compare": "{t}的差別", "consequence": "{t}沒辦會怎樣", "trouble": "{t}出問題怎麼辦",
    "hours": "{t}開放時間", "where": "{t}在哪裡",
}

_lock = threading.Lock()
_cache = {}


def _store():
    from campus.common import store
    return store


def _data():
    d = _store().section("search_card_stats", dict)
    d.setdefault("counts", {})    # 日期 → 身分 → 主題|類型 → 次數
    d.setdefault("feedback", {})  # 日期 → 主題|類型 → [讚, 倒讚]
    d.setdefault("pinned", {})    # 身分 → [主題|類型]
    d.setdefault("hidden", {})
    return d


def popular_group(group):
    """家長併到學生、行政人員併到老師 (試算表只分學生、老師、訪客)"""
    return {"parent": "student", "staff": "teacher"}.get(group, group if group in GROUPS else "visitor")


def valid_key(key):
    if not isinstance(key, str) or key.count("|") != 1:
        return False
    topic, qtype = key.split("|")
    return topic in TOPIC_BY_KEY and qtype in TYPE_LABEL


def label_of(key):
    topic, qtype = key.split("|")
    t = TOPIC_BY_KEY[topic]
    title = "實習志願" if topic == "internship" else ("推薦選課" if topic == "retake" else t["title"])
    return PHRASE.get(qtype, "{t}").format(t=title)


def public_topic(topic):
    t = TOPIC_BY_KEY.get(topic) or {}
    return not t.get("student_only") and not t.get("login_needed")


def _prune(d, today):
    cut = (today - timedelta(days=KEEP_DAYS)).isoformat()
    for k in ("counts", "feedback"):
        for day in [x for x in d[k] if x < cut]:
            del d[k][day]


def record_search(card, group, today=None):
    from .answer_card import popular_key
    key = popular_key(card)
    if not key:
        return False
    group = popular_group(group)
    if group == "visitor" and not public_topic(key.split("|")[0]):
        return False
    today = today or date.today()
    s = _store()
    with s.lock:
        d = _data()
        day = d["counts"].setdefault(today.isoformat(), {}).setdefault(group, {})
        day[key] = int(day.get(key, 0)) + 1
        _prune(d, today)
        s.save()
    return True


def record_feedback(topic, qtype, vote, today=None):
    today = today or date.today()
    key = f"{topic}|{qtype}"
    s = _store()
    with s.lock:
        d = _data()
        row = d["feedback"].setdefault(today.isoformat(), {}).setdefault(key, [0, 0])
        row[0 if vote == "up" else 1] += 1
        _prune(d, today)
        s.save()


def _window_counts(group, today):
    start = (today - timedelta(days=WINDOW_DAYS - 1)).isoformat()
    total = {}
    with _store().lock:
        for day, groups in _data()["counts"].items():
            if day < start:
                continue
            for key, n in (groups.get(group) or {}).items():
                total[key] = total.get(key, 0) + int(n)
    return total


def compute_popular(group, today=None):
    """[{label, q, key}]：釘選 → 次數多的 (≥3 次、沒被隱藏) → 預設清單補滿 6 個"""
    today = today or date.today()
    d = _data()
    hidden = set(d["hidden"].get(group) or [])
    out, labels = [], set()

    def add(label, key=""):
        if label not in labels and len(out) < TOP_N:
            labels.add(label)
            out.append({"label": label, "q": label, "key": key})
    for key in d["pinned"].get(group) or []:
        if valid_key(key) and key not in hidden:
            add(label_of(key), key)
    counts = _window_counts(group, today)
    for key, n in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0])):
        if n < MIN_COUNT or key in hidden or not valid_key(key):
            continue
        if group == "visitor" and not public_topic(key.split("|")[0]):
            continue
        add(label_of(key), key)
    for label in DEFAULTS[group]:
        if f"default|{label}" not in hidden:
            add(label)
    return out


def popular(group, today=None):
    now = time.time()
    with _lock:
        hit = _cache.get(group)
        if hit and now - hit[0] < CACHE_SECONDS and not today:
            return hit[1]
    result = compute_popular(group, today)
    with _lock:
        _cache[group] = (now, result)
    return result


def clear_cache():
    with _lock:
        _cache.clear()


def set_overrides(group, pinned, hidden):
    if group not in GROUPS:
        raise ValueError("身分要是 student、teacher 或 visitor")
    pinned = list(pinned or [])
    hidden = list(hidden or [])
    if len(pinned) > MAX_PINNED:
        raise ValueError(f"釘選最多 {MAX_PINNED} 個")
    if len(hidden) > MAX_HIDDEN:
        raise ValueError(f"隱藏最多 {MAX_HIDDEN} 個")
    for key in pinned:
        if not valid_key(key):
            raise ValueError("釘選的項目不正確")
    for key in hidden:
        if not (valid_key(key) or (isinstance(key, str) and key.startswith("default|") and key[8:] in DEFAULTS[group])):
            raise ValueError("隱藏的項目不正確")
    s = _store()
    with s.lock:
        d = _data()
        d["pinned"][group] = list(dict.fromkeys(pinned))
        d["hidden"][group] = list(dict.fromkeys(hidden))
        s.save()
    clear_cache()


def feedback_summary(today=None):
    """最近 30 天每個主題＋類型的讚／倒讚，倒讚多的排前面"""
    today = today or date.today()
    start = (today - timedelta(days=WINDOW_DAYS - 1)).isoformat()
    total = {}
    with _store().lock:
        for day, rows in _data()["feedback"].items():
            if day < start:
                continue
            for key, (up, down) in rows.items():
                t = total.setdefault(key, [0, 0])
                t[0] += int(up)
                t[1] += int(down)
    out = []
    for key, (up, down) in total.items():
        topic, qtype = key.split("|") if "|" in key else ("", key)
        out.append({"key": key, "topic": (TOPIC_BY_KEY.get(topic) or {}).get("title", "（沒有主題）"),
                    "type": TYPE_LABEL.get(qtype, qtype), "up": up, "down": down})
    out.sort(key=lambda r: (-r["down"], r["up"], r["key"]))
    return out


def admin_view(today=None):
    today = today or date.today()
    d = _data()
    groups = []
    for g in GROUPS:
        counts = _window_counts(g, today)
        groups.append({
            "group": g, "name": GROUP_NAMES[g],
            "buttons": compute_popular(g, today),
            "candidates": [{"key": k, "label": label_of(k), "count": n}
                           for k, n in sorted(counts.items(), key=lambda kv: -kv[1]) if valid_key(k)][:20],
            "defaults": [{"key": f"default|{x}", "label": x} for x in DEFAULTS[g]],
            "pinned": d["pinned"].get(g) or [], "hidden": d["hidden"].get(g) or [],
        })
    pinnable = [{"key": f"{k}|only_topic", "label": label_of(f"{k}|only_topic"), "public": public_topic(k)}
                for k, t in TOPIC_BY_KEY.items() if not t.get("needs_place")]
    return {"groups": groups, "pinnable": pinnable, "min_count": MIN_COUNT, "window_days": WINDOW_DAYS, "top_n": TOP_N}
