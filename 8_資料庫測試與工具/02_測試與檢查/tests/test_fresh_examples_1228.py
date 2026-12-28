"""12/28：表單範例的日期與學期跟著今天走；自動檢測不寫死日期"""
from datetime import date
from pathlib import Path

from applications.forms import example_date_text, fresh_example, fresh_fields

ROOT = Path(__file__).resolve().parents[1]


def test_example_dates_follow_today():
    assert fresh_example("2026-10-20 至 2026-10-21", date(2026, 12, 28)) == "2026-12-27 至 2026-12-28"
    assert fresh_example("2026-10-20 至 2026-10-21", date(2027, 3, 5)) == "2027-03-04 至 2027-03-05"
    assert fresh_example("期中考 (2026-11-10)", date(2026, 10, 21)) == "期中考 (2026-11-10)"  # 撰寫當天不變


def test_example_terms_follow_today():
    assert fresh_example("115 學年度第 1 學期", date(2026, 12, 28)) == "115 學年度第 1 學期"
    assert fresh_example("115 學年度第 1 學期", date(2027, 3, 1)) == "115 學年度第 2 學期"
    assert fresh_example("115 學年度第 2 學期", date(2027, 3, 1)) == "116 學年度第 1 學期"  # 「下學期」範例維持下學期
    assert fresh_example("115 學年度第 1 學期", date(2027, 9, 1)) == "116 學年度第 1 學期"


def test_non_date_examples_untouched_and_definitions_not_mutated():
    fields = [{"key": "a", "example": "S112001"}, {"key": "b", "example": "2026-07-20"}]
    out = fresh_fields(fields, date(2026, 12, 28))
    assert out[0]["example"] == "S112001" and out[1]["example"] == "2026-09-26"
    assert fields[1]["example"] == "2026-07-20"
    assert example_date_text(date(2027, 1, 5)) == "2027 年 1 月 5 日"


def test_form_page_and_api_use_fresh_examples(client):
    html = client.get("/forms/course_withdraw_form?example=1").get_data(as_text=True)
    assert example_date_text() in html and "2026 年 10 月 21 日" not in html


def test_self_check_has_no_fixed_dates():
    import re
    src = (ROOT / "self_check.py").read_text(encoding="utf-8")
    assert not re.search(r'"20\d\d-\d\d-\d\d"', src), "self_check.py 不要寫死日期，用 _day(天數)"
