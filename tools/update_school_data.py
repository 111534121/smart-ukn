"""每週更新學校資料 (GitHub Actions：.github/workflows/update-school-data.yml)。

抓 campus/source_pages.json 裡的官方網頁，跟 repo 裡的資料比對，列出新增／修改／官網已找不到：
  1. 各處室的表單與法規 (名稱、連結)        → campus/school_data_snapshot.json 的 pages
  2. 資管科公告 (標題、日期、連結)          → campus/school_data_snapshot.json 的 announcements
  3. 學校行事曆重要日期                     → school_calendar.json
  4. 課表查詢出現新學期而且已經有課         → timetable/data/class_schedule_學期碼.json
  5. 二技平台的新學年度簡章                 → 只通知，不解析
抓到 0 筆、或比上次少一半以上，當成抓取失敗：那一頁不更新，標「疑似改版，請人工確認」。
這支只改資料檔，不碰資料庫；實際要不要改網站內容，由組員看 PR 決定。

用法：python tools/update_school_data.py --result out.json              抓取、比對、寫檔
      python tools/update_school_data.py --publish out.json --branch X  開 PR 與 issue (由 workflow 執行)
      python tools/update_school_data.py --timetable 1152               只抓某學期的全校課表 (在自己電腦執行用)
"""
import argparse
import html
import json
import os
import re
import sys
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "tools")]

import notify  # noqa: E402
from build_class_schedule import system_class_name  # noqa: E402
from campus.source_watch import extract_links, load_pages  # noqa: E402
from data_links import collect, describe  # noqa: E402
from school_http import Fetcher, FetchError  # noqa: E402

SNAPSHOT = os.path.join(ROOT, "campus", "school_data_snapshot.json")
CALENDAR = os.path.join(ROOT, "school_calendar.json")
TIMETABLE_DIR = os.path.join(ROOT, "timetable", "data")
SUSPECT = "疑似改版，請人工確認"
TIMETABLE_DOWN = "課表系統從 GitHub 連不上，需要在本機執行 tools/build_class_schedule.py（或 python tools/update_school_data.py --timetable 學期碼）"
ISSUE_MANUAL = "學校資料更新：需要人工確認"


class Suspect(Exception):
    """抓到的內容不合理 (0 筆或少一半以上)，不能拿來更新"""


# ---------- 比對 ----------
def check_count(old_count, new_count):
    """抓到 0 筆、或比上次少一半以上 → 視為抓取失敗。上次本來就是 0 筆的頁面 (只有介紹文字) 不算"""
    if old_count and (new_count == 0 or new_count * 2 < old_count):
        raise Suspect(f"上次 {old_count} 筆，這次只抓到 {new_count} 筆")


def same_text(a, b):
    """只差空格不算變動 (同一份 PDF 用不同版本的套件讀，「第 1 學期」和「第1學期」空格會不一樣)"""
    return re.sub(r"\s+", "", a) == re.sub(r"\s+", "", b)


def compare_links(old, new):
    """同一頁兩次的 {網址: 名稱} → [{kind, name, url, before}]"""
    changes = [{"kind": "修改", "name": new[u], "url": u, "before": f"名稱原本是「{old[u]}」"}
               for u in new if u in old and not same_text(new[u], old[u])]
    added = [u for u in new if u not in old]
    gone = [u for u in old if u not in new]
    for url in list(added):
        same = next((g for g in gone if same_text(old[g], new[url])), None)
        if same:  # 名稱一樣、連結換了 = 換了新檔案
            changes.append({"kind": "修改", "name": new[url], "url": url, "before": f"連結原本是 {same}", "old_url": same})
            added.remove(url)
            gone.remove(same)
    changes += [{"kind": "新增", "name": new[u], "url": u, "before": ""} for u in added]
    changes += [{"kind": "官網已找不到", "name": old[u], "url": u, "before": ""} for u in gone]
    return changes


def compare_events(old, new):
    """行事曆：標題一樣、日期不同 = 修改"""
    key = lambda e: (re.sub(r"\s+", "", e["title"]), e["start_date"], e["end_date"])
    span = lambda e: e["start_date"] + (f"～{e['end_date']}" if e["end_date"] != e["start_date"] else "")
    old_keys, new_keys = {key(e) for e in old}, {key(e) for e in new}
    gone, added = [e for e in old if key(e) not in new_keys], [e for e in new if key(e) not in old_keys]
    changes = []
    for e in list(added):
        same = next((g for g in gone if same_text(g["title"], e["title"])), None)
        if same:
            changes.append({"kind": "修改", "name": e["title"], "before": f"{span(same)} 改成 {span(e)}"})
            added.remove(e)
            gone.remove(same)
    changes += [{"kind": "新增", "name": e["title"], "before": span(e)} for e in added]
    changes += [{"kind": "官網已找不到", "name": e["title"], "before": span(e)} for e in gone]
    return changes


# ---------- 各來源 ----------
def update_pages(fetcher, pages, snapshot):
    """表單與法規頁。回傳 (變動, 疑似改版, 連不上)；snapshot 只更新抓取成功的頁"""
    changes, suspects, errors = [], [], []
    saved = snapshot.setdefault("pages", {})
    for done, page in enumerate(pages, 1):
        url, unit = page["url"], page.get("unit") or page.get("sheet", "")
        if done % 20 == 0:
            print(f"  {done}/{len(pages)}", flush=True)
        try:
            links = extract_links(fetcher.text(url), url)
            old = saved.get(url)
            if old is not None:
                check_count(len(old), len(links))
                changes += [{**c, "unit": unit, "source": url, "group": "表單與法規"} for c in compare_links(old, links)]
            saved[url] = links
        except Suspect as e:
            suspects.append({"unit": unit, "source": url, "reason": str(e)})
        except FetchError as e:
            errors.append({"unit": unit, "source": url, "reason": str(e)})
    return changes, suspects, errors


ANNOUNCE_RE = re.compile(r'<a\s[^>]*href="([^"]*/p/406-\d+-(\d+)[^"]*)"[^>]*>(.*?)</a>', re.S | re.I)
DATE_RE = re.compile(r"\b(20\d\d)[-/.](\d{1,2})[-/.](\d{1,2})\b")


def parse_announcements(page):
    """公告列表 → {編號: {title, url, date}}；官網列表沒有顯示日期時 date 是空字串"""
    page = page[page.find('id="pageptlist"'):] if 'id="pageptlist"' in page else page
    found = {}
    for m in ANNOUNCE_RE.finditer(page):
        title = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", m.group(3)))).strip()
        end = page.find("d-item", m.end())
        near = DATE_RE.search(page[m.end():end if end > 0 else m.end() + 400])
        if title:
            found[m.group(2)] = {"title": title[:200], "url": html.unescape(m.group(1)),
                                 "date": "{}-{:0>2}-{:0>2}".format(*near.groups()) if near else ""}
    return found


def update_announcements(fetcher, page, snapshot, today):
    """只看列表第一頁，所以「找不到」只算編號還在這一頁範圍內的；被擠到後面的舊公告不算"""
    new = parse_announcements(fetcher.text(page["url"]))
    old = snapshot.get("announcements") or {}
    check_count(min(len(old), 10), len(new))
    changes, first_time = [], not old
    meta = {"unit": page["unit"], "source": page["url"], "group": "資管科公告"}
    for number, item in new.items():
        before = old.get(number)
        if before is None:
            item["first_seen"] = today.isoformat()
            when = item["date"] or f"官網沒有標日期，{today:%Y/%m/%d} 抓到"
            if not first_time:
                changes.append({"kind": "新增", "name": item["title"], "url": item["url"], "before": when, **meta})
        else:
            item["first_seen"] = before.get("first_seen", "")
            if item["title"] != before["title"]:
                changes.append({"kind": "修改", "name": item["title"], "url": item["url"], "before": f"標題原本是「{before['title']}」", **meta})
    oldest = min((int(n) for n in new), default=0)
    merged = dict(new)
    for number, item in old.items():
        if number in new:
            continue
        if int(number) >= oldest:
            changes.append({"kind": "官網已找不到", "name": item["title"], "url": item["url"], "before": "", **meta})
        else:
            merged[number] = item
    snapshot["announcements"] = dict(sorted(merged.items(), key=lambda kv: -int(kv[0]))[:200])
    return changes


def update_calendar(fetcher, path, now_text):
    """行事曆 PDF → 有變動才寫 school_calendar.json"""
    from school_calendar.parser import parse_calendar_text
    from school_calendar.sync import CALENDAR_PAGE_URL, find_latest_pdf, pdf_to_text
    with open(path, encoding="utf-8") as f:
        old = json.load(f)
    try:
        year, pdf_url = find_latest_pdf(fetch=fetcher.raw)
    except ValueError as e:
        raise Suspect(str(e))
    if year < old["academic_year"]:
        raise Suspect(f"只找到 {year} 學年度的行事曆，比現有的舊")
    events = parse_calendar_text(pdf_to_text(fetcher.raw(pdf_url)), year)
    meta = {"unit": "教務處", "source": CALENDAR_PAGE_URL, "url": pdf_url, "group": "學校行事曆"}
    check_count(len(old["events"]), len(events))
    if year > old["academic_year"]:
        changes = [{"kind": "新增", "name": f"{year} 學年度行事曆（{len(events)} 筆）", "before": "換成新學年度", **meta}]
    else:
        changes = [{**c, **meta} for c in compare_events(old["events"], events)]
    if changes:
        data = {"academic_year": year, "source_url": pdf_url, "source_page": CALENDAR_PAGE_URL, "fetched_at": now_text,
                "events": [{"id": i, **e} for i, e in enumerate(events, 1)]}
        write_json(path, data, indent=2)
    return changes


# ---------- 班級課表 ----------
HIDDEN_RE = re.compile(r'<input type="hidden" name="([^"]+)"[^>]*?value="([^"]*)"')
COURSE_PART_RE = re.compile(r"<a href='?(TPlanContent|RoomSchedule|TeacherSchedule)[^>]*>(.*?)</a>", re.S | re.I)


def clean(text):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", text)).replace("\xa0", " ")).strip()


def parse_select(page, name):
    m = re.search(rf'<select[^>]*name="{name}"[^>]*>(.*?)</select>', page, re.S)
    return [html.unescape(v) for v in re.findall(r'<option[^>]*value="([^"]*)"', m.group(1))] if m else []


def parse_class_table(page):
    """查詢結果 → (學期碼, 班級, [(星期, 節次, 課程, 教室, (老師…))])"""
    span = lambda i: clean((re.search(rf'id="{i}"[^>]*>(.*?)</span>', page, re.S) or [None, ""])[1])
    term = {"一": "1", "二": "2"}.get(span("LabSmtr"), "")
    label = re.sub(r"\s*課程表$", "", span("LabLclass"))
    m = re.search(r'id="TabClassSchedule".*?</table>', page, re.S)
    slots = []
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", m.group(0), re.S)[1:] if m else []:
        cells = re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)
        head = clean(cells[0]) if cells else ""
        if head != "M" and not head.isdigit():
            continue
        period = 0 if head == "M" else int(head)
        for weekday, cell in enumerate(cells[1:8], 1):
            course = None
            for kind, text in COURSE_PART_RE.findall(cell):
                kind, text = kind.lower(), clean(text)
                if kind == "tplancontent":
                    course = [weekday, period, text, "", []]
                    slots.append(course)
                elif course and kind == "roomschedule":
                    course[3] = text
                elif course and text:
                    course[4].append(text)
    return span("LabYear") + term, label, [(w, p, c, r, tuple(t)) for w, p, c, r, t in slots if c]


def merge_slots(slots, program, grade, section, label):
    """同一天連續節次、課程教室老師都一樣的合併成一段，格式跟 timetable/data 一樣"""
    from timetable import time_text
    rows = []
    for w, p, course, room, teachers in sorted(set(slots), key=lambda s: (s[0], s[2], s[3], s[4], s[1])):
        last = rows[-1] if rows else None
        if last and (last["weekday"], last["course_name"], last["classroom"], last["teachers"], last["period_end"] + 1) == (w, course, room, list(teachers), p):
            last["period_end"] = p
            continue
        rows.append({"program": program, "grade": grade, "section": section, "class_label": label,
                     "class_name": system_class_name(program, grade, section), "weekday": w, "period_start": p, "period_end": p,
                     "time": "", "course_name": course, "classroom": room, "teachers": list(teachers), "note": ""})
    for r in rows:
        r["time"] = time_text(r["weekday"], r["period_start"], r["period_end"])
    return sorted(rows, key=lambda r: (r["weekday"], r["period_start"]))


class Timetable:
    """ec.ukn.edu.tw 班級課表查詢"""

    def __init__(self, fetcher, url):
        self.fetcher, self.url = fetcher, url
        self.page = fetcher.text(url)
        self.semesters = sorted((int(v) for v in parse_select(self.page, "DDListSmtr") if v.strip().isdigit()), reverse=True)
        self.programs = [v for v in parse_select(self.page, "DDListDept") if v.strip()]
        self.grades = [v for v in parse_select(self.page, "DDListDegree") if re.match(r"\d", v)]
        self.sections = [v for v in parse_select(self.page, "DDListClass") if v.strip()]
        if not (self.semesters and self.programs and self.grades and self.sections):
            raise Suspect("課表查詢頁找不到學期、科系、年級或班別選單")

    def query(self, semester, program, grade, section):
        form = {k: html.unescape(v) for k, v in HIDDEN_RE.findall(self.page)}
        form.update(DDListSmtr=str(semester), DDListDept=program, DDListDegree=grade, DDListClass=section, ButCS="查詢")
        got, label, slots = parse_class_table(self.fetcher.text(self.url, form))
        if slots and got != str(semester):
            raise Suspect(f"查 {semester}，課表系統卻回傳 {got or '不明'} 學期")
        number = int(re.match(r"\d+", grade).group())
        return merge_slots(slots, program.strip(), number, section.strip(), label)

    def has_courses(self, semester):
        """每個科系查一個班 (2 年級忠班，最多班級有開)，有 3 個以上科系排了課才算"""
        hits = 0
        for program in self.programs:
            grade = self.grades[1] if len(self.grades) > 1 else self.grades[0]
            hits += bool(self.query(semester, program, grade, self.sections[0]))
            if hits >= 3:
                return True
        return False

    def crawl(self, semester, programs=None):
        rows = []
        for program in programs or self.programs:
            before = len(rows)
            for grade in self.grades:
                for section in self.sections:
                    rows += self.query(semester, program, grade, section)
            print(f"  {program.strip()}：{len(rows) - before} 段課", flush=True)
        return rows


def semester_text(code):
    return f"{str(code)[:3]}-{str(code)[3]}"


def known_semesters(folder=TIMETABLE_DIR):
    return {int(m.group(1)) for m in (re.fullmatch(r"class_schedule_(\d{4})\.json", n) for n in os.listdir(folder)) if m}


def save_timetable(table, semester, folder, today):
    """抓全校課表並存檔；比上一份少一半以上就不存。回傳段數"""
    newest = max(known_semesters(folder))
    with open(os.path.join(folder, f"class_schedule_{newest}.json"), encoding="utf-8") as f:
        previous = len(json.load(f)["rows"])
    rows = table.crawl(semester)
    check_count(previous, len(rows))
    write_json(os.path.join(folder, f"class_schedule_{semester}.json"),
               {"updated_at": today.isoformat(), "semester": semester_text(semester), "source": "官網班級課表查詢 (每週自動更新)", "rows": rows}, indent=0)
    return len(rows)


def update_timetable(fetcher, page, folder, today):
    """回傳 (變動, 新公布的學期清單)。只處理比現有檔案新、而且已經有課的學期"""
    table = Timetable(fetcher, page["url"])
    changes, published = [], []
    for semester in sorted(s for s in table.semesters if s > max(known_semesters(folder))):
        if not table.has_courses(semester):
            print(f"  {semester_text(semester)} 已出現在選單，但還沒有排課")
            continue
        published.append(semester)
        count = save_timetable(table, semester, folder, today)
        changes.append({"kind": "新增", "name": f"{semester_text(semester)} 全校班級課表（{count} 段課）", "url": page["url"], "before": "",
                        "unit": "教務處", "source": page["url"], "group": "新學期課表"})
    return changes, published


# ---------- 二技簡章 ----------
def twotech_year(page):
    """二技平台顯示的學年度；「各校招生簡章」選單還是灰色 (disabled) 就代表還沒公告，回傳 0"""
    page = re.sub(r"\\u([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), page)
    year = re.search(r"id:'semester'[^}]*?value:'(\d{3})'", page)
    menu = re.search(r"\{[^{}]*label:'各校招生簡章\s*'[^{}]*\}", page)
    if not year or not menu:
        raise Suspect("二技平台找不到學年度或「各校招生簡章」選單")
    return 0 if "disabled:true" in menu.group(0) else int(year.group(1))


def known_twotech_year():
    names = os.listdir(os.path.join(ROOT, "learning", "data"))
    return max(int(m.group(1)) for m in (re.fullmatch(r"twotech_(\d{3})\.json", n) for n in names) if m)


# ---------- 主流程 ----------
def write_json(path, data, indent=1):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=indent)
        f.write("\n")


def load_snapshot(path=SNAPSHOT):
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def run(fetcher, today, now_text, snapshot_path=SNAPSHOT, calendar_path=CALENDAR, timetable_dir=TIMETABLE_DIR, uses=None, pages=None):
    """抓全部來源、寫入資料檔，回傳結果。單一來源失敗不影響其他來源"""
    snapshot = load_snapshot(snapshot_path)
    baseline = not snapshot
    result = {"date": today.isoformat(), "baseline": baseline, "changes": [], "suspects": [], "errors": [], "timetable_down": False,
              "new_semesters": [], "twotech_year": 0}
    print("表單與法規頁…", flush=True)
    pages = pages or {"forms": load_pages(), **{k: load_pages(k)[0] for k in ("公告", "課表", "二技")}}
    changes, suspects, errors = update_pages(fetcher, pages["forms"], snapshot)
    result["changes"] += changes
    result["suspects"] += suspects
    result["errors"] += errors

    def step(name, page, job):
        print(f"{name}…", flush=True)
        try:
            return job()
        except Suspect as e:
            result["suspects"].append({"unit": name, "source": page["url"], "reason": str(e)})
        except FetchError as e:
            result["errors"].append({"unit": name, "source": page["url"], "reason": str(e)})
            if name == "班級課表查詢":
                result["timetable_down"] = True

    result["changes"] += step("資管科公告", pages["公告"], lambda: update_announcements(fetcher, pages["公告"], snapshot, today)) or []
    calendar_page = {"url": "https://daa.ukn.edu.tw/p/412-1021-846.php?Lang=zh-tw"}
    result["changes"] += step("學校行事曆", calendar_page, lambda: update_calendar(fetcher, calendar_path, now_text)) or []

    def timetable_job():
        changes, published = update_timetable(fetcher, pages["課表"], timetable_dir, today)
        result["changes"] += changes
        result["new_semesters"] = [semester_text(s) for s in published]
    step("班級課表查詢", pages["課表"], timetable_job)
    year = step("二技平台", pages["二技"], lambda: twotech_year(fetcher.text(pages["二技"]["url"])))
    if year and year > known_twotech_year():
        result["twotech_year"] = year

    uses = collect() if uses is None else uses
    for c in result["changes"]:  # 這個連結網站資料哪裡有用到 → 組員知道要不要跟著改
        c["used_in"] = [describe(u) for u in uses.get(c.get("old_url") or c.get("url", ""), []) if u["file"] != "campus/source_pages.json"][:3]
    if baseline or result["changes"]:
        snapshot["updated_at"] = today.isoformat()
        write_json(snapshot_path, snapshot)
    return result


def cell(text):
    return re.sub(r"\s+", " ", str(text)).replace("|", "／").strip()


def pr_title(result):
    prefix = "【新學期課表】" if any(c["group"] == "新學期課表" for c in result["changes"]) else ""
    count = len(result["changes"])
    return f"{prefix}學校資料更新 {result['date'].replace('-', '/')}（{count} 項變動）"


def problem_lines(result):
    lines = []
    if result["suspects"]:
        lines += [f"### {SUSPECT}", "", "這些來源抓到 0 筆或比上次少一半以上，這次沒有更新：", ""]
        lines += [f"- {cell(s['unit'])}：{s['reason']} {s['source']}" for s in result["suspects"]] + [""]
    if result["timetable_down"]:
        lines += ["### 課表系統", "", TIMETABLE_DOWN, ""]
    if result["errors"]:
        lines += ["### 這次連不上的網頁", "", "重試 2 次仍失敗，沒有更新，下週會再試：", ""]
        lines += [f"- {cell(s['unit'])}：{s['reason']} {s['source']}" for s in result["errors"]] + [""]
    return lines


def pr_body(result):
    counts = {}
    for c in result["changes"]:
        counts[c["kind"]] = counts.get(c["kind"], 0) + 1
    lines = [f"每週自動比對學校官網，{result['date'].replace('-', '/')} 找到 {len(result['changes'])} 項變動"
             f"（{'、'.join(f'{k} {v}' for k, v in counts.items())}）。", "",
             "合併只會更新資料檔，**不會改資料庫**。「網站用到的地方」有寫的，請一起確認要不要改。", ""]
    for group in ("新學期課表", "學校行事曆", "資管科公告", "表單與法規"):
        items = [c for c in result["changes"] if c["group"] == group]
        if not items:
            continue
        lines += [f"### {group}（{len(items)}）", "", "| 變動 | 名稱 | 說明 | 處室 | 來源網址 | 網站用到的地方 |", "| --- | --- | --- | --- | --- | --- |"]
        for c in items:
            name = f"[{cell(c['name'])}]({c['url']})" if c.get("url") and c["kind"] != "官網已找不到" else cell(c["name"])
            lines.append(f"| {c['kind']} | {name} | {cell(c['before'])} | {cell(c['unit'])} | {c['source']} | {cell('；'.join(c.get('used_in', [])))} |")
        lines.append("")
    if any(c["group"] == "新學期課表" for c in result["changes"]):
        lines += ["新學期課表可以先合併，網站會在新學期開始（第 2 學期 2/1、第 1 學期 8/1）後自動換過去。", ""]
    return "\n".join(lines + problem_lines(result))


def publish(result, branch, base):
    """開 PR (有變動) 與 issue (新學期、新簡章、需要人工確認)"""
    link = ""
    if result["changes"] and branch:
        old = [p for p in notify.list_all("/pulls?state=open") if p["head"]["ref"].startswith("data-update-")] if notify.github_ready() else []
        tag = notify.marker(sorted([c["kind"], c["name"], c.get("url", "")] for c in result["changes"]))
        same = next((p for p in old if tag in (p.get("body") or "")), None)
        if same:  # 上週的 PR 還沒合併、內容也沒變：不再開一個一樣的
            print(f"跟還開著的 PR #{same['number']} 內容一樣，不重開")
            notify.gh("DELETE", f"/git/refs/heads/{branch}")
            link, old = same["html_url"], []
        else:
            link = notify.open_pull(pr_title(result), pr_body(result), branch, base, "學校資料更新", f"{pr_title(result)}，請確認後合併。", tag=tag, labels=["資料更新"])
        for p in old:  # 新的 PR 從主分支重新比對，已包含舊 PR 的變動
            notify.gh("POST", f"/issues/{p['number']}/comments", {"body": notify.with_mentions(f"已有較新的資料更新 PR：{link}，包含這個 PR 的變動，確認後可以關閉這一個。")})
    if result["twotech_year"]:
        y = result["twotech_year"]
        page = load_pages("二技")[0]["url"]
        notify.report_issue(f"二技 {y} 簡章已公告", f"二技申請入學平台已開放 {y} 學年度「各校招生簡章」：{page}\n\n請下載簡章，更新 learning/data 的二技資料（不會自動解析 PDF）。",
                            "二技新簡章", f"二技 {y} 學年度簡章已公告。", once=True)
    for s in result["new_semesters"]:
        notify.report_issue(f"{s} 課表已公布", f"課表查詢已出現 {s} 學期，而且已經有課：{load_pages('課表')[0]['url']}\n\n{'全校課表在這個 PR：' + link if link else '請看 Actions 執行紀錄。'}",
                            "新學期課表", f"{s} 課表已公布。", once=True)
    problems = problem_lines(result)
    if problems and (result["suspects"] or result["timetable_down"] or not result["changes"]):
        notify.report_issue(ISSUE_MANUAL, "\n".join(problems), "學校資料更新", f"疑似改版 {len(result['suspects'])} 頁、連不上 {len(result['errors'])} 頁，請人工確認。",
                            fingerprint=sorted(x["source"] for x in result["suspects"] + result["errors"]))
    elif not problems:
        notify.resolve_issue(ISSUE_MANUAL, "這次所有來源都正常抓到，自動關閉。", "學校資料更新", "先前抓不到的網頁已恢復正常。")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--result", default="")
    ap.add_argument("--publish", default="")
    ap.add_argument("--branch", default="")
    ap.add_argument("--base", default="main")
    ap.add_argument("--timetable", type=int, default=0)
    args = ap.parse_args()
    now = notify.taipei_now()
    if args.publish:
        with open(args.publish, encoding="utf-8") as f:
            publish(json.load(f), args.branch, args.base)
        return 0
    if args.timetable:
        if not re.fullmatch(r"1\d\d[12]", str(args.timetable)):
            ap.error("學期碼是 4 碼數字，例如 1152")
        table = Timetable(Fetcher(), load_pages("課表")[0]["url"])
        if args.timetable not in table.semesters:
            ap.error(f"課表查詢還沒有 {args.timetable} 學期")
        print(f"已存 {save_timetable(table, args.timetable, TIMETABLE_DIR, now.date())} 段課")
        return 0
    result = run(Fetcher(), now.date(), now.strftime("%Y-%m-%d %H:%M"))
    if args.result:
        write_json(args.result, result)
    print("\n" + (pr_body(result) if result["changes"] else "沒有變動\n" + "\n".join(problem_lines(result))))
    if os.getenv("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.write(f"changed={'true' if result['changes'] else 'false'}\n")
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
