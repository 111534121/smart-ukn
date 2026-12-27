"""GitHub Actions 自動化：每週資料更新的比對、通知、上線檢查、連結檢查、測試日期檢查 (都不連外面的網站)"""
import io
import json
import os
import re
import sys
import urllib.error
from datetime import date, datetime

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import coverage_report  # noqa: E402
import data_links  # noqa: E402
import lighthouse_report  # noqa: E402
import link_check  # noqa: E402
import nightly_check  # noqa: E402
import notify  # noqa: E402
import school_http  # noqa: E402
import timetable  # noqa: E402
import update_school_data as usd  # noqa: E402
import uptime_check  # noqa: E402

FORMS = {"url": "https://a.ukn.edu.tw/p/412-1.php", "unit": "教務處"}
WEBHOOK = "https://discord.com/api/webhooks/123/abc-DEF"


@pytest.fixture(autouse=True)
def no_real_network(monkeypatch):
    for key in ("GITHUB_TOKEN", "GITHUB_REPOSITORY", "NOTIFY_USERS", "DISCORD_WEBHOOK_URL", "NOTIFY_STATE_FILE", "SITE_URL"):
        monkeypatch.delenv(key, raising=False)


def links_page(items):
    return "".join(f'<a href="/p/405-{n}.php">{name}</a>' for n, name in items.items())


class FakeFetcher:
    def __init__(self, pages):
        self.pages = pages

    def text(self, url, data=None):
        value = self.pages[url]
        if isinstance(value, Exception):
            raise value
        return value(data) if callable(value) else value

    def raw(self, url, data=None):
        return self.text(url, data).encode()


# ---------- 比對 ----------
def test_compare_links_added_modified_missing():
    old = {"u1": "停修申請表", "u2": "請假規則", "u3": "抵免申請表", "u4": "舊表單"}
    new = {"u1": "停修申請表", "u2": "請假規則（115 修訂）", "u3b": "抵免申請表", "u5": "新表單"}
    got = {(c["kind"], c["name"], c["url"]) for c in usd.compare_links(old, new)}
    assert got == {("修改", "請假規則（115 修訂）", "u2"), ("修改", "抵免申請表", "u3b"), ("新增", "新表單", "u5"), ("官網已找不到", "舊表單", "u4")}
    assert usd.compare_links(old, dict(old)) == []
    assert usd.compare_links({"u1": "第 1 學期 申請表"}, {"u1": "第1學期申請表"}) == []  # 只差空格不算


@pytest.mark.parametrize("old,new,bad", [(10, 0, True), (10, 4, True), (10, 5, False), (1, 0, True), (0, 0, False), (0, 3, False), (3, 2, False)])
def test_zero_or_less_than_half_counts_as_failure(old, new, bad):
    if bad:
        with pytest.raises(usd.Suspect):
            usd.check_count(old, new)
    else:
        usd.check_count(old, new)


def test_suspicious_page_is_not_updated_but_others_are():
    other = {"url": "https://b.ukn.edu.tw/p/412-2.php", "unit": "學務處"}
    down = {"url": "https://c.ukn.edu.tw/p/412-3.php", "unit": "總務處"}
    snapshot = {}
    full = {1: "A", 2: "B", 3: "C", 4: "D"}
    usd.update_pages(FakeFetcher({p["url"]: links_page(full) for p in (FORMS, other, down)}), [FORMS, other, down], snapshot)
    before = json.loads(json.dumps(snapshot))
    changes, suspects, errors = usd.update_pages(FakeFetcher({
        FORMS["url"]: "<p>網站改版了</p>", other["url"]: links_page({**full, 5: "E"}),
        down["url"]: school_http.FetchError("連不上")}), [FORMS, other, down], snapshot)
    assert [(c["kind"], c["name"], c["unit"], c["source"]) for c in changes] == [("新增", "E", "學務處", other["url"])]
    assert [s["source"] for s in suspects] == [FORMS["url"]] and [e["source"] for e in errors] == [down["url"]]
    assert snapshot["pages"][FORMS["url"]] == before["pages"][FORMS["url"]]
    assert snapshot["pages"][down["url"]] == before["pages"][down["url"]]
    assert len(snapshot["pages"][other["url"]]) == 5


def news(items):
    return '<div id="pageptlist">' + "".join(
        f'<div class="d-item"><a href="https://im.ukn.edu.tw/p/406-1028-{n},r16.php?Lang=zh-tw" title="">\n {t}\n</a>{d}</div>' for n, t, d in items) + "</div>"


def test_announcements_new_changed_missing_and_pushed_out():
    page = {"url": "https://im.example/list", "unit": "資訊管理科"}
    snapshot = {}
    first = [(n, f"公告{n}", "") for n in range(109, 99, -1)]
    assert usd.update_announcements(FakeFetcher({page["url"]: news(first)}), page, snapshot, date(2026, 12, 14)) == []
    # 新增 110 與 111 (有日期)、105 改標題、104 不見了；100、101 被擠到第二頁，不算找不到
    second = [(111, "公告111", "<span>2026-12-18</span>"), (110, "公告110", "")] + [(n, "改過的標題" if n == 105 else f"公告{n}", "") for n in range(109, 101, -1) if n != 104]  # 固定日期
    changes = usd.update_announcements(FakeFetcher({page["url"]: news(second)}), page, snapshot, date(2026, 12, 21))
    assert sorted((c["kind"], c["name"]) for c in changes) == [("修改", "改過的標題"), ("官網已找不到", "公告104"), ("新增", "公告110"), ("新增", "公告111")]
    when = {c["name"]: c["before"] for c in changes}
    assert when["公告111"] == "2026-12-18" and "2026/12/21 抓到" in when["公告110"]  # 固定日期
    assert "104" not in snapshot["announcements"] and "100" in snapshot["announcements"]
    with pytest.raises(usd.Suspect):
        usd.update_announcements(FakeFetcher({page["url"]: "<p>改版</p>"}), page, snapshot, date(2026, 12, 28))


def test_calendar_compare():
    e = lambda t, a, b=None: {"title": t, "start_date": a, "end_date": b or a}
    old = [e("期中考", "2026-11-09", "2026-11-13"), e("校慶", "2026-11-01"), e("停修截止", "2026-12-04")]  # 固定日期
    new = [e("期中考", "2026-11-16", "2026-11-20"), e("校慶", "2026-11-01"), e("畢業考", "2027-05-10")]  # 固定日期：比較兩份行事曆內容
    got = [(c["kind"], c["name"]) for c in usd.compare_events(old, new)]
    assert usd.compare_events([e("115 學年度第 1 學期開始", "2026-08-01")], [e("115學年度第 1學期開始", "2026-08-01")]) == []
    assert got == [("修改", "期中考"), ("新增", "畢業考"), ("官網已找不到", "停修截止")]


# ---------- 課表 ----------
def class_page(term, cells):
    options = lambda name, values: f'<select name="{name}">' + "".join(f'<option value="{v}">{v}</option>' for v in values) + "</select>"
    head = ('<input type="hidden" name="__VIEWSTATE" id="__VIEWSTATE" value="abc&amp;d" />' + options("DDListSmtr", ["1152", "1151"])
            + options("DDListDept", ["534五專資管  ", "533五專護理", "532五專幼保"]) + options("DDListDegree", ["1年級", "2年級"]) + options("DDListClass", ["忠"]))
    if cells is None:
        return head
    rows = "".join(f"<tr><td><font>{p}</font></td>" + "".join(f"<td><font>{cells.get((w, p), '')}</font></td>" for w in range(1, 8)) + "</tr>" for p in ["M", *range(1, 15)])
    return (head + f'<span id="LabYear"><font>115</font></span><span id="LabSmtr"><font>{term}</font></span>'
            f'<span id="LabLclass"><font>五專資管1年級忠班    課程表</font></span><table id="TabClassSchedule"><tr><td></td></tr>{rows}</table>')


def lesson(course, room, *teachers):
    return (f"<a href='TPlanContent.aspx?x=1'><font>{course}</font></a><BR><a href='RoomSchedule.aspx?q={room}'>{room}</a><BR>"
            + "、".join(f"<a href='TeacherSchedule.aspx?t={t}'><font>{t}</font></a>" for t in teachers) + "<BR>")


def test_class_table_is_converted_to_existing_format():
    a, b = lesson("會計學", "C4110", "王小明"), lesson("英文", "", "陳大文", "林小美")
    term, label, slots = usd.parse_class_table(class_page("二", {(1, 1): a, (1, 2): a, (1, 4): a, (3, "M"): b, (1, 3): a.replace("王小明", "李四") + b}))
    assert (term, label) == ("1152", "五專資管1年級忠班")
    rows = usd.merge_slots(slots, "534五專資管", 1, "忠", label)
    short = [(r["weekday"], r["period_start"], r["period_end"], r["course_name"], r["classroom"], r["teachers"]) for r in rows]
    assert (1, 1, 2, "會計學", "C4110", ["王小明"]) in short and (1, 4, 4, "會計學", "C4110", ["王小明"]) in short  # 中間換老師就要分開
    assert (3, 0, 0, "英文", "", ["陳大文", "林小美"]) in short and len(rows) == 5
    assert rows[0]["time"] == "08:30–10:20" and rows[0]["class_name"] == "資管一忠"
    existing = json.load(open(os.path.join(ROOT, "timetable", "data", "class_schedule_1151.json"), encoding="utf-8"))["rows"][0]
    assert set(rows[0]) == set(existing)


def make_timetable_folder(tmp_path, count):
    (tmp_path / "class_schedule_1151.json").write_text(json.dumps({"rows": [{}] * count}), encoding="utf-8")
    return str(tmp_path)


def schedule_server(filled):
    def answer(data):
        if data is None:
            return class_page("", None)
        assert data["__VIEWSTATE"] == "abc&d" and data["ButCS"] == "查詢"
        return class_page("二", {(1, 1): lesson("會計學", "C1", "王小明")} if filled else {})
    return answer


def test_new_semester_with_courses_is_saved(tmp_path):
    folder, page = make_timetable_folder(tmp_path, 6), {"url": "https://ec.example/ClassSchedule.aspx"}
    changes, published = usd.update_timetable(FakeFetcher({page["url"]: schedule_server(True)}), page, folder, date(2027, 1, 18))
    saved = json.loads((tmp_path / "class_schedule_1152.json").read_text(encoding="utf-8"))
    assert published == [1152] and saved["semester"] == "115-2" and len(saved["rows"]) == 6
    assert usd.pr_title({"date": "2027-01-18", "changes": changes}).startswith("【新學期課表】")  # 固定日期：只看標題文字
    assert usd.update_timetable(FakeFetcher({page["url"]: schedule_server(True)}), page, folder, date(2027, 1, 25)) == ([], [])  # 已經有了不再抓


def test_new_semester_without_courses_or_too_few_is_not_saved(tmp_path):
    page = {"url": "https://ec.example/ClassSchedule.aspx"}
    folder = make_timetable_folder(tmp_path, 6)
    assert usd.update_timetable(FakeFetcher({page["url"]: schedule_server(False)}), page, folder, date(2027, 1, 18)) == ([], [])
    make_timetable_folder(tmp_path, 100)
    with pytest.raises(usd.Suspect):
        usd.update_timetable(FakeFetcher({page["url"]: schedule_server(True)}), page, folder, date(2027, 1, 18))
    assert not (tmp_path / "class_schedule_1152.json").exists()


def test_site_switches_to_new_semester_only_after_it_starts(monkeypatch, tmp_path):
    for code in (1151, 1152):
        (tmp_path / f"class_schedule_{code}.json").write_text("{}", encoding="utf-8")
    (tmp_path / "periods.json").write_text("{}", encoding="utf-8")
    monkeypatch.setattr(timetable, "DATA_DIR", str(tmp_path))
    pick = lambda *d: os.path.basename(timetable.data_file(date(*d)))
    assert pick(2026, 12, 20) == pick(2027, 1, 31) == "class_schedule_1151.json"
    assert pick(2027, 2, 1) == pick(2027, 7, 31) == pick(2027, 8, 1) == "class_schedule_1152.json"
    assert pick(2026, 7, 1) == "class_schedule_1151.json"  # 沒有更早的就用最舊的，不會壞掉
    assert timetable.semester_code(date(2027, 8, 1)) == 1161


def test_twotech_brochure_is_announced_only_when_menu_is_enabled():
    page = r"""['x',{id:'semester',style:'a',value:'116'},[]],['m',{id:'m3Lab',$onClick:true,label:'\u5404\u6821\u62db\u751f\u7c21\u7ae0'%s},[]]"""
    assert usd.twotech_year(page % ",disabled:true") == 0   # 平台先掛 116，但簡章選單還是灰色
    assert usd.twotech_year(page % "") == 116
    with pytest.raises(usd.Suspect):
        usd.twotech_year("<html>維護中</html>")


# ---------- 整體流程 ----------
def run_once(tmp_path, pages, today=date(2026, 12, 21)):
    conf = {"forms": [FORMS], "公告": {"url": "news", "unit": "資訊管理科"}, "課表": {"url": "class"}, "二技": {"url": "two"}}
    cal = tmp_path / "cal.json"
    if not cal.exists():
        cal.write_text(json.dumps({"academic_year": 115, "events": []}), encoding="utf-8")
    folder = tmp_path / "tt"
    folder.mkdir(exist_ok=True)
    make_timetable_folder(folder, 6)
    return usd.run(FakeFetcher(pages), today, "2026-12-21 08:00", str(tmp_path / "snap.json"), str(cal), str(folder), pages=conf,  # 固定日期：today 由參數傳入 (2026-12-21)，跟真正的今天無關
                   uses={"https://a.ukn.edu.tw/p/405-2.php": [{"file": "links.json", "where": "第 1 筆", "name": "B"}]})


def test_full_run_baseline_then_changes_then_pr_text(tmp_path, monkeypatch):
    monkeypatch.setattr(usd, "update_calendar", lambda *a: [])
    two = "{id:'semester',value:'116'},{label:'各校招生簡章'}"
    pages = {FORMS["url"]: links_page({1: "A", 2: "B", 3: "C"}), "news": news([(101, "公告101", "")]), "class": lambda d: class_page("", None).replace("1152", "1151"), "two": two}
    first = run_once(tmp_path, pages)
    assert first["baseline"] and first["changes"] == [] and first["twotech_year"] == 116
    stamp = (tmp_path / "snap.json").read_bytes()
    again = run_once(tmp_path, pages, date(2026, 12, 28))
    assert again["changes"] == [] and not again["baseline"]
    assert (tmp_path / "snap.json").read_bytes() == stamp  # 沒變動就不改檔案，才不會每週都開 PR

    pages.update({FORMS["url"]: links_page({1: "A", 3: "C", 4: "D|D"}), "class": school_http.FetchError("連不上"), "news": "改版"})
    result = run_once(tmp_path, pages)
    assert {(c["kind"], c["name"]) for c in result["changes"]} == {("新增", "D|D"), ("官網已找不到", "B")}
    body = usd.pr_body(result)
    assert usd.SUSPECT in body and usd.TIMETABLE_DOWN in body and "tools/build_class_schedule.py" in body
    assert FORMS["url"] in body and "links.json（第 1 筆：B）" in body and "D／D" in body


def test_source_pages_only_and_automation_pages_are_separate():
    from campus.source_watch import load_pages
    urls = {p["url"] for p in json.load(open(os.path.join(ROOT, "campus", "source_pages.json"), encoding="utf-8"))}
    special = [load_pages(k)[0]["url"] for k in ("公告", "課表", "二技")]
    assert set(special) <= urls and not set(special) & {p["url"] for p in load_pages()}
    assert "https://daa.ukn.edu.tw/p/412-1021-846.php?Lang=zh-tw" in urls
    source = open(os.path.join(ROOT, "tools", "update_school_data.py"), encoding="utf-8").read()
    assert set(re.findall(r'"(https://[^"]+)"', source)) <= urls  # 程式裡不能出現清單以外的網址


# ---------- 通知 ----------
class FakeGitHub:
    def __init__(self, refuse=()):
        self.issues, self.comments, self.calls, self.refuse = [], {}, [], refuse

    def __call__(self, method, path, payload=None):
        self.calls.append((method, path, payload))
        m = re.match(r"/issues/(\d+)", path)
        if path.startswith("/issues?"):
            items = [i for i in self.issues if "state=all" in path or i["state"] == "open"]
            return items[::-1] if "page=1" in path else []
        if method == "POST" and path == "/issues":
            issue = {"number": len(self.issues) + 1, "state": "open", "html_url": f"https://github.com/x/y/issues/{len(self.issues) + 1}", **payload}
            self.issues.append(issue)
            return issue
        if path.endswith(("/assignees", "/requested_reviewers")):
            if list(payload.values())[0][0] in self.refuse:
                raise notify.GitHubError(422, "not a collaborator")
            return {}
        if m and "/comments" in path:
            box = self.comments.setdefault(int(m.group(1)), [])
            if method == "POST":
                box.append(payload)
            return list(box)
        if m and method == "PATCH":
            self.issues[int(m.group(1)) - 1].update(payload)
        if path == "/pulls":
            return {"number": 9, "html_url": "https://github.com/x/y/pull/9"}
        return {}


@pytest.fixture
def github(monkeypatch):
    fake = FakeGitHub(refuse=("outsider",))
    monkeypatch.setenv("GITHUB_TOKEN", "t")
    monkeypatch.setenv("GITHUB_REPOSITORY", "x/y")
    monkeypatch.setenv("NOTIFY_USERS", "111534121, outsider,@yoyo-cpu,壞名字,111534121")
    monkeypatch.setattr(notify, "gh", fake)
    return fake


def test_issue_is_opened_once_then_commented_and_mentions_everyone(github):
    assert notify.users() == ["111534121", "outsider", "yoyo-cpu"]
    notify.report_issue("標題", "內容一", "事件", "說明")
    notify.report_issue("標題", "內容一", "事件", "說明")   # 一模一樣：不洗版
    assert len(github.issues) == 1 and github.comments.get(1, []) == []
    notify.report_issue("標題", "內容二", "事件", "說明")
    notify.report_issue("標題", "內容二", "事件", "說明")
    assert len(github.issues) == 1 and len(github.comments[1]) == 1
    for text in (github.issues[0]["body"], github.comments[1][0]["body"]):
        assert text.splitlines()[0] == "@111534121 @outsider @yoyo-cpu"
    added = [p["assignees"][0] for m, path, p in github.calls if path.endswith("/assignees")]
    assert added == ["111534121", "outsider", "yoyo-cpu"]  # 中間有人加不進去，後面的人還是有加


def test_once_issue_is_not_reopened_after_closing(github):
    notify.report_issue("二技 116 簡章已公告", "x", "e", "s", once=True)
    github.issues[0]["state"] = "closed"
    notify.report_issue("二技 116 簡章已公告", "y", "e", "s", once=True)
    assert len(github.issues) == 1


def test_pull_request_gets_reviewers(github):
    assert notify.open_pull("t", "b", "data-update-1", "main", "e", "s").endswith("/pull/9")
    assert [p["reviewers"][0] for m, path, p in github.calls if path.endswith("requested_reviewers")] == ["111534121", "outsider", "yoyo-cpu"]


def test_same_changes_do_not_open_second_pull(github, monkeypatch):
    change = {"kind": "新增", "name": "表單", "url": "https://a.ukn.edu.tw/1", "before": "", "unit": "教務處", "source": "s", "group": "表單與法規"}
    result = {"date": "2026-12-21", "changes": [change], "suspects": [], "errors": [], "timetable_down": False, "new_semesters": [], "twotech_year": 0}  # 固定日期：結果的日期只是標籤
    opened = []
    monkeypatch.setattr(notify, "open_pull", lambda *a, tag="", **k: opened.append(tag) or "link")
    monkeypatch.setattr(notify, "list_all", lambda path: [])
    usd.publish(result, "data-update-20261221", "main")
    monkeypatch.setattr(notify, "list_all", lambda path: [{"number": 5, "html_url": "u", "body": "x" + opened[0], "head": {"ref": "data-update-20261221"}}] if "pulls" in path else [])
    usd.publish({**result, "date": "2026-12-28"}, "data-update-20261228", "main")  # 固定日期
    assert len(opened) == 1 and ("DELETE", "/git/refs/heads/data-update-20261228", None) in github.calls


def test_discord_skips_dedupes_and_never_prints_url(monkeypatch, tmp_path, capsys):
    sent = []
    send = lambda url, payload: sent.append(payload)
    assert notify.discord("事件", "說明", send=send) is False  # 沒設定：略過
    monkeypatch.setenv("DISCORD_WEBHOOK_URL", "https://evil.example/abc")
    assert notify.discord("事件", "說明", send=send) is False and not sent
    monkeypatch.setenv("DISCORD_WEBHOOK_URL", WEBHOOK)
    monkeypatch.setenv("NOTIFY_STATE_FILE", str(tmp_path / "s" / "n.json"))
    at = lambda h, m=0: datetime(2026, 12, 21, h, m, tzinfo=notify.TAIPEI)
    assert notify.discord("上線檢查", "網站\n連不上", "https://github.com/x/y/issues/1", now=at(8), send=send) is True
    assert notify.discord("上線檢查", "網站\n連不上", now=at(13, 59), send=send) is False
    assert notify.discord("別的事", "說明", now=at(9), send=send) is True
    assert notify.discord("上線檢查", "網站\n連不上", now=at(14, 1), send=send) is True
    assert sent[0]["content"].splitlines() == ["**【上線檢查】**", "時間：2026/12/21 08:00", "網站 連不上", "https://github.com/x/y/issues/1"]
    assert sent[0]["allowed_mentions"] == {"parse": []}

    def broken(url, payload):
        raise ValueError(f"bad {url}")
    assert notify.discord("會失敗", "x", send=broken) is False
    out = capsys.readouterr()
    assert "abc-DEF" not in out.out + out.err


# ---------- 上線、連結、日期 ----------
def test_uptime_retries_then_opens_and_closes_issue(github, monkeypatch):
    slept = []
    flaky = iter([(0, 60.0), (200, 0.2), (200, 1.0), (200, 0.2)])
    assert uptime_check.check("https://site.example/", lambda u: next(flaky), slept.append) == [] and len(slept) == 1
    slow = uptime_check.check("https://site.example", lambda u: (200, 4.2) if u.endswith("/") else (500, 0.1), slept.append)
    assert slow == ["/：花了 4.2 秒（超過 3 秒）", "/api/assistant/status：回應 500"]

    monkeypatch.setenv("SITE_URL", "https://site.example")
    monkeypatch.setattr(uptime_check, "check", lambda site: ["/：連不上"])
    uptime_check.main()
    uptime_check.main()
    assert len(github.issues) == 1 and re.fullmatch(r"網站連不上 \d{4}/\d\d/\d\d", github.issues[0]["title"])
    monkeypatch.setattr(uptime_check, "check", lambda site: [])
    uptime_check.main()
    assert github.issues[0]["state"] == "closed" and "恢復" in github.comments[1][-1]["body"]


def test_uptime_ignores_cloudflare_challenge_only_when_api_is_ok(monkeypatch):
    page = b'<!DOCTYPE html><html><head><title>Just a moment...</title>'

    def answer(code, body, headers):
        def fail(req, timeout):
            raise urllib.error.HTTPError("https://x.example/", code, "x", headers, io.BytesIO(body))
        monkeypatch.setattr(uptime_check.urllib.request, "urlopen", fail)
        return uptime_check.get("https://x.example/")[0]
    blocked = uptime_check.CHALLENGE
    assert answer(429, page, {"Server": "cloudflare"}) == blocked
    assert answer(403, b"", {"cf-mitigated": "challenge"}) == blocked
    assert answer(429, b"too many", {"Server": "cloudflare"}) == 429  # 網站自己回的錯誤照樣通報
    assert answer(502, page, {"Server": "cloudflare"}) == 502

    def run(home, api):
        return uptime_check.check("https://x.example", lambda u: (home if u.endswith("/") else api, 0.1), lambda s: None)
    assert run(blocked, 200) == []
    assert run(blocked, 500) == ["/api/assistant/status：回應 500"]
    assert len(run(blocked, blocked)) == 2


def test_uptime_without_site_url_is_skipped(monkeypatch):
    monkeypatch.setattr(uptime_check, "check", lambda site: pytest.fail("不該檢查"))
    assert uptime_check.main() == 0


def http_error(code):
    return urllib.error.HTTPError("https://x.example/", code, "x", {}, io.BytesIO(b""))


@pytest.mark.parametrize("answers,calls,expected", [
    ([http_error(404)], 1, "HTTP 404"),                                   # 明確不存在：不重試
    ([http_error(503), TimeoutError(), b"ok"], 3, None),                  # 暫時沒回應：第 3 次成功就算正常
    ([ConnectionResetError()] * 3, 3, "連不上 (ConnectionResetError)"),
    ([http_error(403)], 1, "需要登入"),
])
def test_link_check_retries_temporary_failures(answers, calls, expected):
    made = []

    class Opener:
        def open(self, req, timeout):
            made.append(req)
            a = answers[len(made) - 1]
            if isinstance(a, Exception):
                raise a
            return io.BytesIO(a)
    fetcher = school_http.Fetcher(interval=0, sleep=lambda s: None, opener=Opener())
    assert link_check.check_one(fetcher, "https://x.example/a") == expected and len(made) == calls
    assert "StudentProject" in made[0].get_header("User-agent")


def test_fetcher_waits_between_requests_to_same_site():
    waits = []
    opener = type("O", (), {"open": lambda self, req, timeout: io.BytesIO(b"x")})()
    fetcher = school_http.Fetcher(sleep=waits.append, opener=opener)
    for url in ("https://a.example/1", "https://b.example/1", "https://a.example/2"):
        fetcher.raw(url)
    assert len(waits) == 1 and 1 <= waits[0] <= 1.1
    for url in ("https://daa.ukn.edu.tw/1", "https://im.ukn.edu.tw/1"):  # 學校各處室共用主機，也要排隊
        fetcher.raw(url)
    assert len(waits) == 2
    assert school_http.site_of("https://ukn.edu.tw.evil.example/") == "ukn.edu.tw.evil.example"


def test_links_report_tells_file_and_record():
    uses = {"https://ok.example/1": [{"file": "links.json", "where": "第 1 筆", "name": "甲"}],
            "https://bad.example/1": [{"file": "links.json", "where": "第 2 筆", "name": "乙"}]}
    maker = lambda: type("F", (), {"raw": lambda self, url, limit: (_ for _ in ()).throw(school_http.FetchError("HTTP 404", 404)) if "bad" in url else b""})()
    broken, login = link_check.check_all(uses, maker)
    text = link_check.report(broken, 2, login)
    assert [b["url"] for b in broken] == ["https://bad.example/1"] and "第 2 筆：乙" in text and "links.json" in text
    down = [{"reason": "連不上 (TimeoutError)"}] * 30
    assert link_check.is_outage(down, 100) and not link_check.is_outage(down, 1000) and not link_check.is_outage([{"reason": "HTTP 404"}] * 30, 100)
    found = data_links.collect()
    assert len(found) > 1000 and all(u.startswith("http") for u in found)


def test_expired_dates_only_flags_dates_that_were_in_the_future_when_written():
    today, wrote = date(2026, 12, 20), date(2026, 12, 1)
    lines = [("t.py", 1, wrote, "d = '2026-12-10'"), ("t.py", 2, wrote, "d = '2026-11-10'"), ("t.py", 3, wrote, "d = '2027-01-10'"),  # 固定日期：測 expired() 本身，today 固定 12/20
             ("t.py", 4, wrote, "d = '2026-12-10'  # 固定日期"), ("t.py", 5, wrote, "d = '2026-13-40'")]
    assert [f["line"] for f in nightly_check.expired(lines, today)] == [1]


def test_workflows_can_be_started_by_hand_and_do_not_contain_secrets():
    yaml = pytest.importorskip("yaml")
    folder = os.path.join(ROOT, ".github", "workflows")
    for name in ("update-school-data", "uptime", "link-check", "nightly-tests", "test-notify", "dependabot-notify", "daily-watch"):
        text = open(os.path.join(folder, name + ".yml"), encoding="utf-8").read()
        data = yaml.safe_load(text)
        assert "workflow_dispatch" in data[True], name  # YAML 把 on 讀成 True
        assert data["permissions"] and "discord.com" not in text
        assert "secrets.DISCORD_WEBHOOK_URL" in text


def test_dependabot_pr_is_announced_only_once(monkeypatch):
    """定時檢查：新的 PR 通知一次，之後每次檢查都不再留言、不再發 Discord；別人開的 PR 不通知"""
    text = open(os.path.join(ROOT, ".github", "workflows", "dependabot-notify.yml"), encoding="utf-8").read()
    assert "schedule:" in text and "pull_request_target:" not in text  # GitHub 預設停用這種觸發
    pulls = [{"number": 1, "title": "deps", "html_url": "u1", "user": {"login": "dependabot[bot]"}},
             {"number": 2, "title": "別人的", "html_url": "u2", "user": {"login": "someone"}}]
    comments, sent = {1: [], 2: []}, []
    monkeypatch.setattr(notify, "list_all", lambda path: pulls if path.startswith("/pulls") else comments[int(path.split("/")[2])])
    monkeypatch.setattr(notify, "gh", lambda m, path, payload=None: comments[int(path.split("/")[2])].append(payload))
    monkeypatch.setattr(notify, "_each_user", lambda *a: None)
    monkeypatch.setattr(notify, "discord", lambda *a, **k: sent.append(a))
    notify.notify_dependabot()
    notify.notify_dependabot()
    assert len(comments[1]) == 1 and not comments[2] and len(sent) == 1


# ---------- 覆蓋率、Lighthouse、範本 ----------
def test_coverage_report_groups_by_module(tmp_path):
    info = lambda c, n: {"summary": {"covered_lines": c, "num_statements": n}}
    data = {"files": {"app.py": info(50, 100), "campus/a.py": info(90, 100), "campus\\b.py": info(100, 100), "empty/__init__.py": info(0, 0)}}
    assert coverage_report.by_module(data) == [("campus/", 190, 200), ("app.py", 50, 100)]
    text, value = coverage_report.to_markdown(data)
    assert value == 80 and "80.0%" in text and "| campus/ | 95% | 190／200 |" in text and "empty" not in text
    assert "80%" in coverage_report.badge(value)


def lighthouse_result(accessibility):
    return {"categories": {c: {"score": accessibility if c == "accessibility" else 0.95, "auditRefs": [{"id": "x", "weight": 1}]} for c, _ in lighthouse_report.CATEGORIES},
            "audits": {"x": {"title": "對比不足", "score": 0, "details": {"items": [1, 2]}}}}


def test_lighthouse_report_warns_only_when_accessibility_is_low():
    good = lighthouse_report.to_markdown([("首頁", lighthouse_result(0.9))])
    assert "| 首頁 | 95 | 90 | 95 | 95 |" in good and "⚠️" not in good
    bad = lighthouse_report.to_markdown([("首頁", lighthouse_result(0.89))])
    assert "89 ⚠️" in bad and "對比不足（2 處）" in bad


def test_pull_comment_updates_the_same_comment(github, monkeypatch):
    box = []

    def fake(method, path, payload=None):
        if method == "GET":
            return list(box)
        if method == "POST":
            box.append({"id": 7, **payload})
        else:
            assert path == "/issues/comments/7"
            box[0].update(payload)
        return {}
    monkeypatch.setattr(notify, "gh", fake)
    assert notify.comment_pull("12", "coverage", "第一次") and notify.comment_pull("12", "coverage", "第二次")
    assert len(box) == 1 and box[0]["body"].startswith("第二次")
    assert notify.comment_pull("", "coverage", "x") is False

    def denied(method, path, payload=None):
        raise notify.GitHubError(403, "read only")
    monkeypatch.setattr(notify, "gh", denied)
    assert notify.comment_pull("12", "coverage", "x") is False  # Dependabot 的 PR 沒有寫入權限，不能讓檢查失敗


def test_labels_templates_and_release_notes_match():
    yaml = pytest.importorskip("yaml")
    read = lambda *p: open(os.path.join(ROOT, ".github", *p), encoding="utf-8").read()
    labels = {x["name"] for x in json.loads(read("labels.json"))}
    drafter = yaml.safe_load(read("release-drafter.yml"))
    assert {c["when"]["label"] for c in drafter["categories"]} == labels == {"新功能", "修正", "資料更新", "文件", "依賴更新"}
    assert {a["label"] for a in drafter["autolabeler"]} <= labels
    assert all(set(u["labels"]) <= labels for u in yaml.safe_load(read("dependabot.yml"))["updates"])
    for name, words in (("01-bug.yml", ("問題描述", "重現步驟", "預期結果", "實際結果", "截圖", "身分")), ("02-feature.yml", ("想做什麼", "為什麼", "誰會用"))):
        form = yaml.safe_load(read("ISSUE_TEMPLATE", name))
        text = "".join(b["attributes"].get("label", "") for b in form["body"])
        assert form["name"] and form["description"] and all(w in text for w in words)
    assert all(w in read("pull_request_template.md") for w in ("改了什麼", "怎麼測", "截圖", "有沒有改資料庫", "對應 issue"))


def test_replaced_links_are_not_checked_again_and_update_only_old_values():
    import importlib.util
    with open(os.path.join(ROOT, "db_migrations/data/0018_link_replacements.json"), encoding="utf-8") as f:
        links = json.load(f)["links"]
    old, new = {x["_old"] for x in links}, {x["new"] for x in links}
    assert len(old) == len(links) == 25 and not old & new and all(len(u) <= 300 for u in new)
    found = data_links.collect()
    assert not old & set(found) and new <= set(found)

    spec = importlib.util.spec_from_file_location("m0018", os.path.join(ROOT, "db_migrations/0018_dead_links.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    rows = {("knowledge_base", "url"): [links[-1]["_old"], "https://admin.example/changed"]}

    class Conn:
        rowcount = 0

        def cursor(self):
            return self

        def execute(self, sql, args):
            words = sql.split()
            values = rows.setdefault((words[1], words[3]), [])
            self.rowcount = values.count(args[1])
            values[:] = [args[0] if v == args[1] else v for v in values]

        def commit(self):
            pass
    m.run(Conn())
    m.run(Conn())
    assert rows[("knowledge_base", "url")] == [links[-1]["new"], "https://admin.example/changed"]


def test_render_deploy_runs_only_after_main_checks_pass():
    """main 推上去、一鍵檢查通過才呼叫 Render Deploy Hook；網址只從 Secrets 讀、不印出"""
    yaml = pytest.importorskip("yaml")  # GitHub 上沒裝 PyYAML，跟其他讀 YAML 的測試一樣略過
    text = open(os.path.join(ROOT, ".github", "workflows", "render-deploy.yml"), encoding="utf-8").read()
    data = yaml.safe_load(text)
    run = data[True]["workflow_run"]
    assert run["workflows"] == ["一鍵檢查"] and run["branches"] == ["main"] and "workflow_dispatch" in data[True]
    cond = data["jobs"]["deploy"]["if"]
    assert "conclusion == 'success'" in cond and "event == 'push'" in cond and "head_branch == 'main'" in cond
    assert "secrets.RENDER_DEPLOY_HOOK_A" in text and "api.render.com/deploy/srv" not in text
    assert "echo \"$hook" not in text and "echo $hook" not in text


def test_workflows_running_tests_install_chinese_font():
    """簽核蓋章要中文字型，GitHub 的 Linux 主機預設沒有"""
    for name in ("check", "coverage", "nightly-tests"):
        assert "fonts-noto-cjk" in open(os.path.join(ROOT, ".github", "workflows", name + ".yml"), encoding="utf-8").read(), name


def test_uptime_blocked_waits_longer_and_says_site_may_be_up(github, monkeypatch):
    """12/27 (#38)：首頁 429、狀態 API 被真人驗證頁擋住 → 等 2 分鐘再試；都一樣就通報，但寫明網站不一定有掛"""
    blocked = uptime_check.CHALLENGE
    slept = []
    problems = uptime_check.check("https://x.example", lambda u: (429 if u.endswith("/") else blocked, 0.1), slept.append)
    assert slept == [uptime_check.BLOCKED_WAIT] * 2
    assert uptime_check.only_blocked(problems)
    assert not uptime_check.only_blocked(["/：連不上"]) and not uptime_check.only_blocked([])
    monkeypatch.setenv("SITE_URL", "https://x.example")
    monkeypatch.setattr(uptime_check, "check", lambda site: problems)
    uptime_check.main()
    assert "網站不一定有掛" in github.issues[0]["body"]


def test_resolve_comments_once_even_if_list_still_shows_closed_issue(github, monkeypatch):
    """12/27 (#38)：剛關掉的 issue，GitHub 清單可能還列成開著 → 以前同一句「已恢復」貼了 4 次"""
    notify.report_issue("網站連不上 2026/12/27", "內容", "事件", "說明", prefix="網站連不上")
    stale = list(github.issues)
    monkeypatch.setattr(notify, "list_all", lambda path: stale if path.startswith("/issues?") else [])  # 清單一直是舊的
    assert notify.resolve_issue("網站連不上", "已恢復", "事件", "說明", prefix=True) == 1
    assert len(github.comments[1]) == 1
