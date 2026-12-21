"""每天檢查公告與獎學金 (tools/daily_watch.py)：不連外部網站，不真的發 Discord"""
import json
import os
import sys
from datetime import date, timedelta

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "tools")]

import daily_watch as watch  # noqa: E402
import notify  # noqa: E402
from school_http import FetchError  # noqa: E402

TODAY = date(2026, 12, 21)  # 固定日期
OUT = "https://sa.ukn.edu.tw/p/405-1003-1,c4377.php"
IN = "https://sa.ukn.edu.tw/p/405-1003-2,c4377.php"


class School:
    """假的學校網站：公告 {編號: 標題}、校外獎助學金 [(名稱, 期間)]"""

    def __init__(self):
        self.news = {n: f"公告{n}" for n in range(101, 107)}
        self.outside = [("甲獎學金", "115-12-31 止"), ("乙獎學金", "每年10月1日起至10月31日止"), ("丙獎學金", ""), ("丁獎學金", "依公告")]
        self.down = set()

    def text(self, url):
        source = "news" if "im.ukn.edu.tw" in url else "money"
        if source in self.down:
            raise FetchError("HTTP 503", 503)
        if source == "news":
            return '<div id="pageptlist">' + "".join(
                f'<div class="d-item"><a href="https://im.ukn.edu.tw/p/406-1028-{n},r16.php">{t}</a></div>' for n, t in self.news.items())
        if url == watch.SCHOLARSHIP_URL:
            return f'<a href="{OUT}">└ 校外獎助學金 ┘</a><a href="{IN}">└ 校內獎助學金 ┘</a>'
        if url == OUT:
            rows = "".join(f"<tr><td><span>{n}</span></td><td>{p}</td><td></td></tr>" for n, p in self.outside)
            return ('<nav>01.選單辦法</nav><div class="meditor"><p>※ 校內截止日為提前一個禮拜</p><table><tr><th>獎助學金名稱</th><th>申請時間</th>'
                    f'<th>申請資訊</th></tr><tr><td colspan="3">北北基</td></tr>{rows}</table>')
        return ('<div class="meditor"><table><tr><td>名稱</td><td>生活獎助金<br>(每月30小時)</td><td>清寒獎學金</td></tr>'
                "<tr><td>辦理<br>時間</td><td>申請期間：<br>開學一個月內</td><td>申請期間：<br>115年12月30日止</td></tr></table>"
                "<p>01.程式設計比賽獎學金辦法(106/09/22修正) ( <a>PDF</a> )</p>")


@pytest.fixture
def env(monkeypatch, tmp_path):
    school, sent = School(), []
    state = tmp_path / "watch.json"
    monkeypatch.setenv("DISCORD_WEBHOOK_URL", "https://discord.com/api/webhooks/1/x")
    monkeypatch.setattr(notify, "discord", lambda event, summary, lines=(), **k: sent.append("\n".join([event, summary, *lines])) or True)

    def run(days=0, **kw):
        sent.clear()
        watch.run(str(state), fetcher=school, today=TODAY + timedelta(days=days), **kw)
        return "\n----\n".join(sent)
    return school, run, state


@pytest.mark.parametrize("period, today, expected", [
    ("115-12-31止", TODAY, date(2026, 12, 31)),
    ("115年9月7日至115年10月6日止", TODAY, None),
    ("2026/05/25 至 2026/8/23(額滿為止)", date(2026, 8, 1), date(2026, 8, 23)),
    ("115年12月20日起至1月9日 止", TODAY, date(2027, 1, 9)),
    ("第一學期：10/1-10/15止。\n第二學期：3/15-3/31止。", TODAY, date(2027, 3, 31)),
    ("每年3、4月", TODAY, date(2027, 4, 30)),
    ("每年5月1日〜25日", TODAY, date(2027, 5, 25)),
    ("第一學期：六月底前 第二學期：3/10日前", date(2026, 4, 1), date(2026, 6, 30)),
    ("115年12月25日起", TODAY, None),
    ("每學年度開學一個月內", TODAY, None),
    ("115-13-40止", TODAY, None),
    ("", TODAY, None),
])
def test_deadline_formats(period, today, expected):
    assert watch.next_deadline(period, today)[0] == expected


def test_first_run_is_baseline_then_silent_until_something_changes(env):
    school, run, state = env
    first = run()
    assert "開始每天檢查" in first and "資管科新公告" not in first
    assert "12/24（四）前交到學校：甲獎學金（主辦單位 12/31（四）截止）" in first  # 校外提前一週
    assert "12/30（三）截止：清寒獎學金" in first and "乙獎學金" not in first
    before = state.read_bytes()
    assert run(1) == "" and state.read_bytes() == before  # 沒變動：不發、紀錄檔也不變
    school.news = {108: "115學年專題複評繳交時間", 107: "校慶活動", **school.news}
    school.outside[1] = ("乙獎學金", "每年10月1日起至11月30日止")
    school.outside.append(("戊獎學金", "116-03-31止"))
    text = run(2)
    assert "資管科新公告 2 則、獎助學金 2 項有變動" in text
    assert "⚠️ 有期限｜115學年專題複評繳交時間" in text and "• 校慶活動" in text and "406-1028-108" in text
    assert "改了：乙獎學金" in text and "10月31日止 → 每年10月1日起至11月30日止" in text and "新增：戊獎學金" in text
    assert run(3) == ""
    assert "資管科最新公告" in run(3, show=True)


def test_deadline_is_reminded_once_when_it_enters_the_window(env):
    school, run, state = env
    school.outside.append(("己獎學金", "116-01-20止"))  # 1/13 前交到學校 → 12/30 進入 14 天
    run()
    assert run(8) == "" and "己獎學金" in run(9) and run(10) == ""


def test_old_announcement_moving_back_onto_the_page_is_not_new(env):
    school, run, _ = env
    run()
    school.news = {n: t for n, t in school.news.items() if n != 106} | {90: "很久以前的公告"}
    assert run(1) == ""


def test_three_failed_days_send_one_notice_and_other_source_still_works(env):
    school, run, state = env
    run()
    school.down = {"money"}
    school.news[107] = "選課公告"
    assert "選課公告" in run(1) and run(1) == ""  # 同一天重跑不多算
    assert run(2) == ""
    assert "學務處獎助學金：連續 3 天" in run(3)
    assert run(4) == "" and run(5) == ""
    school.down = set()
    assert run(6) == "" and json.loads(state.read_text(encoding="utf-8"))["failures"] == {}


def test_half_empty_page_is_ignored_until_it_stays_that_way(env):
    school, run, _ = env
    school.outside += [(f"獎學金{i}", "依公告") for i in range(20)]
    run()
    full, school.outside = school.outside, school.outside[:4] + [("新獎學金", "依公告")]
    assert run(1) == "" and run(2) == ""
    assert "新增：新獎學金" in run(3) and run(4) == ""  # 第 3 天採用新內容
    school.outside = []
    assert run(5) == ""  # 抓到 0 筆永遠不採用


def test_unsent_message_is_sent_again_next_day(env, monkeypatch):
    school, run, state = env
    run()
    school.news[107] = "新公告"
    ok = notify.discord
    monkeypatch.setattr(notify, "discord", lambda *a, **k: False)
    assert watch.run(str(state), fetcher=school, today=TODAY + timedelta(days=1)) == 1
    monkeypatch.setattr(notify, "discord", ok)
    assert "新公告" in run(2)


def test_dry_run_changes_nothing(env):
    _, run, state = env
    assert run(dry_run=True) == "" and not state.exists()


def test_long_message_is_split_and_keeps_lines(monkeypatch):
    monkeypatch.setenv("DISCORD_WEBHOOK_URL", "https://discord.com/api/webhooks/1/x")
    monkeypatch.delenv("NOTIFY_STATE_FILE", raising=False)
    sent = []
    lines = [f"• 第 {i} 項" + "字" * 90 for i in range(40)]
    assert notify.discord("事件", "摘要", lines=lines, send=lambda url, p: sent.append(p))
    assert len(sent) > 1 and all(len(p["content"]) <= 2000 and p["allowed_mentions"] == {"parse": []} for p in sent)
    assert "\n".join(p["content"] for p in sent).split("\n")[3:] == lines


def test_workflow_never_touches_main():
    yaml = pytest.importorskip("yaml")
    text = open(os.path.join(ROOT, ".github", "workflows", "daily-watch.yml"), encoding="utf-8").read()
    data = yaml.safe_load(text)
    assert data[True]["schedule"] == [{"cron": "30 23 * * *"}]
    assert text.count("git push") == 1 and 'refs/heads/$STATE_BRANCH"' in text and data["jobs"]["watch"]["env"]["STATE_BRANCH"] == "watch-state"
    assert ".env" not in text and text.count("secrets.") == 1
