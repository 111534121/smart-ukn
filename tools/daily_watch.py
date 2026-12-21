"""每天檢查公告與獎學金 (GitHub Actions：.github/workflows/daily-watch.yml)。

只看最有時效的兩樣，跟上次看到的比對，有變動才發 Discord；只通知，不改系統資料：
  1. 資管科最新公告 (im.ukn.edu.tw 的最新消息完整列表)：新公告
  2. 學務處校內外獎助學金：新項目、申請期間改變、快截止的
上次看到的內容存在 watch-state 分支的 watch_state.json，不放 main，所以不會觸發部署。
同一個來源連續 3 天抓不到才通知一次，恢復後重新計算。

用法：python tools/daily_watch.py --state 檔案            比對、通知、更新紀錄檔
      python tools/daily_watch.py --state 檔案 --show     沒有變動也發一則目前狀況 (手動測試用)
      python tools/daily_watch.py --state 檔案 --dry-run  只印出會發什麼，不發送也不改紀錄檔
"""
import argparse
import calendar
import copy
import html
import json
import os
import re
import sys
import unicodedata
from datetime import date, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "tools")]

import notify  # noqa: E402
from campus.source_watch import extract_links, load_pages  # noqa: E402
from school_http import Fetcher, FetchError  # noqa: E402
from update_school_data import Suspect, check_count, parse_announcements, same_text  # noqa: E402

SCHOLARSHIP_URL = "https://sa.ukn.edu.tw/p/412-1003-4377.php?Lang=zh-tw"  # 跟 campus/services.py 的來源同一頁
DUE_DAYS = 14
FAIL_DAYS = 3
EARLY_DAYS = 7  # 校外獎助學金頁寫明「校內截止日為提前一個禮拜」
SECTION_LIMIT = 10
SOURCES = {"announcements": "資管科公告", "scholarships": "學務處獎助學金"}
URGENT_RE = re.compile(r"專題|實習|複評|繳交|獎學金|獎助學金|助學金|選課")


# ---------- 讀網頁 ----------
def to_text(fragment):
    """HTML → 文字；<br>、段落、表格列換行，其他標籤拿掉"""
    fragment = re.sub(r"<(script|style)\b.*?</\1\s*>|<!--.*?-->", "", fragment, flags=re.S | re.I)
    fragment = re.sub(r"\s+", " ", fragment)
    fragment = re.sub(r"<br\b[^>]*>|</(?:p|div|li|tr|h\d)\s*>", "\n", fragment, flags=re.I)
    lines = (re.sub(r"\s+", " ", x).strip() for x in html.unescape(re.sub(r"<[^>]+>", "", fragment)).split("\n"))
    return "\n".join(x for x in lines if x)


def table_rows(page):
    for row in re.findall(r"<tr\b.*?</tr\s*>", page, re.S | re.I):
        yield [to_text(c) for c in re.findall(r"<t[dh]\b[^>]*>(.*?)</t[dh]\s*>", row, re.S | re.I)]


def content_of(page):
    start = page.find('class="meditor"')
    return page[start:] if start >= 0 else page


def add_item(items, name, period, type_="期間"):
    name, period = re.sub(r"\s+", " ", name).strip(), period.strip()
    if not name:
        return
    old = items.setdefault(re.sub(r"\s+", "", name), {"name": name[:120], "period": "", "type": type_})
    if period and period not in old["period"].split("\n"):  # 同名的列兩次時，期間合在一起
        old["period"] = f"{old['period']}\n{period}".strip()


def parse_scholarships(page):
    """一頁獎助學金 → {去空白名稱: {name, period, type}}；看得懂直式表格、橫式表格、辦法清單三種寫法"""
    page, items = content_of(page), {}
    name_at = period_at = None
    across = []  # 橫式表格的「名稱」那一列
    for cells in table_rows(page):
        heads = [re.sub(r"\s+", "", c) for c in cells]
        if "獎助學金名稱" in heads and "申請時間" in heads:
            name_at, period_at = heads.index("獎助學金名稱"), heads.index("申請時間")
        elif heads[:1] == ["名稱"]:
            across = [c.split("\n")[0] for c in cells[1:]]
        elif heads[:1] == ["辦理時間"] and across:
            for name, period in zip(across, cells[1:]):
                add_item(items, name, re.sub(r"^申請期間\s*[:：]\s*", "", period))
            across = []
        elif name_at is not None and len(cells) > max(name_at, period_at):
            add_item(items, cells[name_at], cells[period_at])
    for line in to_text(re.sub(r"<table\b.*?</table\s*>", "", page, flags=re.S | re.I)).split("\n"):
        rule = re.match(r"\d{2}[.、]?\s*(\S.*?(?:要點|辦法|獎學金))\s*(?:\(\s*(\d{2,3}/\d{1,2}/\d{1,2}[^)]{0,6})\))?\s*(?:\(\s*PDF.*)?$", line)
        if rule:
            add_item(items, rule.group(1), rule.group(2) or "", "辦法")
    return items


def fetch_scholarships(fetcher):
    """→ {頁名: {url, early, items}}；子頁網址從總頁找，學校換網址也跟得上"""
    links = extract_links(fetcher.text(SCHOLARSHIP_URL), SCHOLARSHIP_URL)
    pages = {}
    for url, label in links.items():
        label = re.sub(r"[└┘\s]", "", label)
        if re.search(r"/p/405-1003-\d+", url) and "獎助學金" in label:
            page = fetcher.text(url)
            pages[label] = {"url": url, "early": "校內截止日為提前一個禮拜" in to_text(content_of(page)), "items": parse_scholarships(page)}
    if not pages or not all(p["items"] for p in pages.values()):
        raise Suspect("網頁打得開，但找不到獎助學金項目")
    return pages


# ---------- 截止日 ----------
CN_MONTH = {n: i for i, n in enumerate("一 二 三 四 五 六 七 八 九 十 十一 十二".split(), 1)}
WHEN_RE = re.compile(
    r"(?<!\d)(?P<y>20\d\d|1[01]\d)\s*[-/.年]\s*(?P<ym>\d{1,2})\s*[-/.月]\s*(?P<yd>\d{1,2})(?!\d)"
    r"|(?<!\d)(?P<m>\d{1,2})\s*[/月]\s*(?P<d>\d{1,2})(?!\d)"
    r"|(?<!\d)(?P<only_m>\d{1,2})\s*月"
    r"|(?P<cn>十[一二]?|[一二三四五六七八九])月"
    r"|(?<=[至~])\s*(?P<only_d>\d{1,2})\s*日")


def make_day(year, month, day):
    """月底以 0 表示；2/29 這種當年沒有的日子算月底"""
    if not 1 <= month <= 12 or not 0 <= day <= 31:
        return None
    last = calendar.monthrange(year, month)[1]
    return date(year, month, min(day or last, last))


def next_deadline(period, today):
    """申請期間的文字 → (今天以後最近的截止日, 官網有沒有寫年份)；看不出來是 (None, False)"""
    text = unicodedata.normalize("NFKC", period).replace("〜", "~").replace("～", "~")
    text = re.sub(r"(?=(?:第[一二]|[上下])學期)", "\n", text)
    found = []
    for part in re.split(r"[\n。;]", text):
        year = month = day = None
        start = None
        end = 0
        for m in WHEN_RE.finditer(part):
            g, end = m.groupdict(), m.end()
            if month is not None:
                start = (month, day)
            if g["y"]:
                year = int(g["y"]) + (1911 if len(g["y"]) == 3 else 0)
                month, day, start = int(g["ym"]), int(g["yd"]), None
            elif g["m"]:
                month, day = int(g["m"]), int(g["d"])
            elif g["only_m"] or g["cn"]:
                month, day = int(g["only_m"]) if g["only_m"] else CN_MONTH[g["cn"]], 0
            elif month is not None:
                day = int(g["only_d"])
        if month is None or re.match(r"\s*日?\s*(?:\([^)]*\))?\s*起", part[end:]):  # 只有開始日，沒有截止日
            continue
        if year:
            when = make_day(year + (1 if start and month < start[0] else 0), month, day)
        else:
            when = make_day(today.year, month, day)
            if when and when < today:
                when = make_day(today.year + 1, month, day)
        if when and when >= today:
            found.append((when, bool(year)))
    return min(found) if found else (None, False)


def due_soon(pages, today):
    """[{key, name, url, submit, deadline, known_year}]，照要交的日期排"""
    out = []
    for page in pages.values():
        for item in page["items"].values():
            if item["type"] != "期間":
                continue
            deadline, known_year = next_deadline(item["period"], today)
            if not deadline:
                continue
            submit = deadline - timedelta(days=EARLY_DAYS if page["early"] else 0)
            if submit <= today + timedelta(days=DUE_DAYS):
                out.append({"key": f"{deadline.isoformat()}|{item['name']}", "name": item["name"], "url": page["url"],
                            "submit": submit, "deadline": deadline, "known_year": known_year})
    return sorted(out, key=lambda x: (x["submit"], x["name"]))


# ---------- 比對 ----------
def new_announcements(old, new):
    """編號沒看過、而且不是「前面的公告被刪掉才遞補上來」的舊公告"""
    oldest = min((int(n) for n in old), default=0)
    return [item for number, item in new.items() if number not in old and int(number) > oldest]


def scholarship_changes(old_pages, pages):
    changes = []
    for label, page in pages.items():
        old = (old_pages.get(label) or {}).get("items")
        if old is None:
            continue  # 第一次看到這一頁：只記下來
        for key, item in page["items"].items():
            before = old.get(key)
            if before is None:
                changes.append({"kind": "新增", "url": page["url"], **item, "before": ""})
            elif not same_text(before["period"], item["period"]):
                changes.append({"kind": "修改", "url": page["url"], **item, "before": before["period"]})
    return changes


def count_items(pages):
    return sum(len(p["items"]) for p in pages.values())


def record_failure(failures, source, reason, today):
    """記一天的失敗 (同一天手動重跑不多算)；回傳現在是不是該通知"""
    entry = failures.setdefault(source, {"days": 0, "last": "", "reason": "", "notified": False})
    if entry["last"] != today.isoformat():
        entry["days"] += 1
        entry["last"] = today.isoformat()
    entry["reason"] = reason
    return entry["days"] >= FAIL_DAYS and not entry["notified"]


def check(fetcher, state, today):
    """抓兩個來源並跟 state 比對 → (新的 state, 結果)；一個來源抓不到不影響另一個"""
    new_state = copy.deepcopy(state)
    failures = new_state.setdefault("failures", {})
    result = {"first": not state.get("announcements") and not state.get("scholarships"),
              "news": [], "latest": [], "changes": [], "due": [], "new_due": [], "failed": [], "alerts": [], "counts": {}}
    # 內容少一半以上先當成沒抓完整；第 3 天還是一樣就當成學校真的整理過，照新內容繼續
    trusted = lambda source: (failures.get(source) or {}).get("days", 0) >= FAIL_DAYS - 1 and failures[source]["last"] != today.isoformat()

    def announcements():
        new = parse_announcements(fetcher.text(load_pages("公告")[0]["url"]))
        old = state.get("announcements") or {}
        if not new:
            raise Suspect("網頁打得開，但找不到公告")
        if not trusted("announcements"):
            check_count(min(len(old), 10), len(new))  # 紀錄會累積，列表一頁只有十幾則
        result["news"] = new_announcements(old, new) if old else []
        result["latest"] = list(new.values())
        result["counts"]["announcements"] = len(new)
        # 看過的編號要留著：公告被擠到第二頁又回來時才不會重報
        merged = {**old, **{n: x["title"] for n, x in new.items()}}
        new_state["announcements"] = {n: merged[n] for n in sorted(merged, key=int, reverse=True)[:60]}

    def scholarships():
        pages = fetch_scholarships(fetcher)
        old = state.get("scholarships") or {}
        if not trusted("scholarships"):
            check_count(count_items(old), count_items(pages))
        result["changes"] = scholarship_changes(old, pages)
        result["due"] = due_soon(pages, today)
        reminded = [k for k in state.get("reminded") or [] if k[:10] >= today.isoformat()]
        result["new_due"] = [x for x in result["due"] if x["key"] not in reminded]
        result["counts"]["scholarships"] = count_items(pages)
        new_state["scholarships"] = pages
        new_state["reminded"] = sorted({*reminded, *(x["key"] for x in result["due"])})

    for source, run in (("announcements", announcements), ("scholarships", scholarships)):
        try:
            run()
            failures.pop(source, None)
        except (FetchError, Suspect) as e:
            print(f"{SOURCES[source]}：這次沒抓到 ({e})")
            result["failed"].append(source)
            if record_failure(failures, source, str(e), today):
                result["alerts"].append(source)
    return new_state, result


# ---------- 訊息 ----------
def day_text(day):
    return f"{day.month}/{day.day}（{'一二三四五六日'[day.weekday()]}）"


def section(title, items, more_url):
    if not items:
        return []
    lines = ["", f"**{title}**"] + items[:SECTION_LIMIT]
    if len(items) > SECTION_LIMIT:
        lines.append(f"…還有 {len(items) - SECTION_LIMIT} 項，請看 <{more_url}>")
    return lines


def announcement_line(item, today, found=True):
    mark = "⚠️ 有期限｜" if URGENT_RE.search(item["title"]) else ""
    when = item["date"].replace("-", "/") if item["date"] else (f"官網沒標日期，{today.month}/{today.day} 發現" if found else "")
    return f"• {mark}{item['title']}{f'（{when}）' if when else ''}\n<{item['url']}>"


def change_line(item):
    flat = lambda t: re.sub(r"\s*\n\s*", "；", t) or "沒寫"
    label = "辦法版本" if item["type"] == "辦法" else "申請期間"
    if item["kind"] == "新增":
        return f"• 新增：{item['name']}\n　{label}：{flat(item['period'])}"
    return f"• 改了：{item['name']}\n　{label}：{flat(item['before'])} → {flat(item['period'])}"


def due_line(item, today):
    note = "" if item["known_year"] else "，官網沒寫年份，請再確認"
    if item["submit"] == item["deadline"]:
        return f"• {day_text(item['deadline'])}截止：{item['name']}{f'（{note[1:]}）' if note else ''}"
    if item["submit"] < today:
        return f"• 校內收件日 {day_text(item['submit'])}已過，主辦單位 {day_text(item['deadline'])}截止：{item['name']}（請先問課外活動組{note}）"
    return f"• {day_text(item['submit'])}前交到學校：{item['name']}（主辦單位 {day_text(item['deadline'])}截止{note}）"


def message(result, today, show=False):
    """→ (摘要, 內文每一行)；沒有要通知的事回傳 None"""
    full = show or result["first"]
    if not (full or result["news"] or result["changes"] or result["new_due"]):
        return None
    if not result["counts"]:
        return None  # 兩邊都沒抓到，沒有內容可以講
    news_url = load_pages("公告")[0]["url"]
    summary = "、".join(x for x in (
        f"資管科新公告 {len(result['news'])} 則" if result["news"] else "",
        f"獎助學金 {len(result['changes'])} 項有變動" if result["changes"] else "",
        f"{DUE_DAYS} 天內要交件的獎助學金 {len(result['due'])} 項" if result["due"] else "") if x) or "沒有新的變動"
    if result["first"]:
        summary = "開始每天檢查，之後有變動才會通知。" + summary
    lines = []
    if result["news"]:
        lines += section("資管科新公告", [announcement_line(x, today) for x in result["news"]], news_url)
    elif full:
        lines += section("資管科最新公告（之前就有的）", [announcement_line(x, today, found=False) for x in result["latest"][:3]], news_url)
    lines += section("獎助學金有變動", [change_line(c) for c in result["changes"]], SCHOLARSHIP_URL)
    lines += section(f"{DUE_DAYS} 天內要交件的獎助學金", [due_line(x, today) for x in result["due"]], SCHOLARSHIP_URL)
    if result["changes"] or result["due"]:
        lines += ["", f"獎助學金頁：<{SCHOLARSHIP_URL}>"]
    for source in result["failed"]:
        lines += ["", f"（{SOURCES[source]}這次沒抓到，明天會再試）"]
    return summary, lines


def alert_message(new_state, sources):
    entries = [(SOURCES[s], new_state["failures"][s]) for s in sources]
    lines = [f"• {name}：連續 {e['days']} 天，{e['reason']}" for name, e in entries]
    return "公告檢查連續幾天抓不到資料，恢復前不會再發這則。可能是學校網站故障或改版，請先自己上官網看公告。", lines


# ---------- 執行 ----------
def load_state(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


def save_state(path, state):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(state, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")


def run(path, show=False, dry_run=False, fetcher=None, today=None):
    today = today or notify.taipei_now().date()
    old = load_state(path)
    new, result = check(fetcher or Fetcher(), old, today)
    print("抓到：" + ("、".join(f"{SOURCES[s]} {n} 筆" for s, n in result["counts"].items()) or "都沒抓到"))

    def send(event, content):
        summary, lines = content
        text = "\n".join([f"【{event}】", summary, *lines])
        print(text)
        if dry_run:
            return True
        notify.write_summary(text)
        return notify.discord(event, summary, lines=lines)

    ok = True
    content = message(result, today, show)
    if content is None:
        print("沒有變動，不發通知")
    elif not send("公告與獎學金", content):
        ok = False  # 沒送出去就不記「看過了」，明天會再通知一次；失敗天數照記
        new = {**old, "failures": new["failures"]}
    if result["alerts"] and send("公告檢查連不上", alert_message(new, result["alerts"])):
        for source in result["alerts"]:
            new["failures"][source]["notified"] = True
    if not dry_run and new != old:
        save_state(path, new)
        print("紀錄檔已更新")
    return 0 if ok or not os.getenv("DISCORD_WEBHOOK_URL") else 1


def main(argv=None):
    parser = argparse.ArgumentParser(description="每天檢查公告與獎學金")
    parser.add_argument("--state", required=True)
    parser.add_argument("--show", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    return run(args.state, args.show, args.dry_run)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
