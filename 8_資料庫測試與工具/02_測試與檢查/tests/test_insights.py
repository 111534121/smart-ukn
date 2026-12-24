"""②校務管理：統計數字 (固定測試資料)、決策建議 (資料不足不亂給)、權限範圍、CSV 匯出"""
import csv
import io
from datetime import date, timedelta

import pytest

from insights import demo, rules, stats

TODAY = date(2026, 12, 16)  # 星期三；本週從 12/14 開始，本月從 12/1 開始


def d(days_ago):
    return TODAY - timedelta(days=days_ago)


def rec(type_="獎助學金申請", office="學務處生活輔導組", sub=3, fin=None, status="pending", tag=None, rating=None, cls="資管五忠", wait=None):
    return {"type": type_, "office": office, "class": cls, "submitted": d(sub), "finished": d(fin) if fin is not None else None,
            "status": status, "reject_tag": tag, "waiting_since": d(wait if wait is not None else sub), "rating": rating}


def fixed_records():
    return [
        # 獎助學金：本月 5 件審完 (3 核准 2 退件)，1 件待審 10 天 (逾期)
        rec(sub=12, fin=10, status="approved", rating=5),        # 2 天
        rec(sub=11, fin=7, status="approved", rating=4),         # 4 天
        rec(sub=9, fin=3, status="approved"),                    # 6 天
        rec(sub=8, fin=5, status="rejected", tag="缺少附件", rating=2),   # 3 天
        rec(sub=6, fin=1, status="rejected", tag="缺少附件"),     # 5 天
        rec(sub=10, wait=10),                                    # 待審 10 天 → 逾期
        # 停修：本週 2 件，1 件審完 1 天、1 件待審
        rec("課程停修申請", "教務處課務組", sub=2, fin=1, status="approved", rating=3),
        rec("課程停修申請", "教務處課務組", sub=1),
        # 上個月的：不算進本月件數，但待審 / 逾期是現在的狀態
        rec("課程停修申請", "教務處課務組", sub=40, fin=30, status="rejected", tag="逾期申請"),
        rec(sub=20, status="withdrawn", fin=19),
    ]


ISSUES = [{"kind": "建議", "status": s, "created": d(n)} for s, n in
          [("已處理", 3), ("已處理", 5), ("處理中", 6), ("待處理", 1), ("已處理", 40)]]
PROJECTS = [{"team": i, "class": "資管五忠", "stages": {
    "初審": {"due": d(60), "done": True}, "期中": {"due": d(10), "done": i < 3}, "期末": {"due": TODAY + timedelta(days=30), "done": False}}}
    for i in range(6)]


# ---------- 統計數字 ----------

def test_counts_and_rates_for_month():
    s = stats.compute(fixed_records(), ISSUES, PROJECTS, TODAY, "month")
    k = s["kpi"]
    assert s["start"] == "2026-12-01"  # 固定日期
    assert k["submitted"] == 8                 # 12/1 之後送的 (40 天前、20 天前撤回的不算)
    assert k["pending"] == 2 and k["overdue"] == 1
    assert k["finished_n"] == 6 and k["rejected"] == 2
    assert k["reject_rate"] == 33              # 2 / 6
    assert k["avg_days"] == 3.5                # (2+4+6+3+5+1) / 6
    assert k["rating_avg"] == 3.5 and k["rating_n"] == 4   # (5+4+2+3)/4
    assert k["issues"] == 4 and k["issues_handled_rate"] == 50


def test_by_type_rows():
    rows = {r["type"]: r for r in stats.compute(fixed_records(), today=TODAY, period="month")["by_type"]}
    sch = rows["獎助學金申請"]
    assert (sch["submitted"], sch["approved"], sch["rejected"], sch["pending"], sch["overdue"]) == (6, 3, 2, 1, 1)
    assert sch["avg_days"] == 4.0 and sch["reject_rate"] == 40 and sch["reject_tags"] == {"缺少附件": 2}
    drop = rows["課程停修申請"]
    assert (drop["submitted"], drop["pending"], drop["avg_days"]) == (2, 1, 1.0)


def test_week_period_and_top_reasons():
    s = stats.compute(fixed_records(), today=TODAY, period="week")
    assert s["start"] == "2026-12-14" and s["kpi"]["submitted"] == 2  # 固定日期
    semester = stats.compute(fixed_records(), today=TODAY, period="semester")
    assert semester["start"] == "2026-08-01"
    assert semester["reject_reasons"] == [{"tag": "缺少附件", "count": 2, "pct": 67}, {"tag": "逾期申請", "count": 1, "pct": 33}]


def test_backlog_compared_with_last_week():
    s = stats.compute(fixed_records(), today=TODAY)
    # 7 天前 (12/9) 還在等的：9 天前送 6 天前審完、10 天前送的待審、8 天前送 5 天前退件、11 天前送 7 天前核准 (7 天前當天已審完不算)
    assert s["backlog"] == {"now": 2, "week_ago": 3, "change_pct": -33}


def test_issue_and_project_rates():
    s = stats.compute([], ISSUES, PROJECTS, TODAY, "month")
    assert s["issues"]["by_status"] == {"待處理": 1, "處理中": 1, "已處理": 2}
    stages = {p["stage"]: p for p in s["projects"]}
    assert (stages["初審"]["rate"], stages["期中"]["rate"], stages["期中"]["is_due"]) == (100, 50, True)
    assert stages["期末"]["is_due"] is False


# ---------- 決策建議 ----------

def test_rules_say_insufficient_when_no_data():
    advice = rules.run(stats.compute([], [], [], TODAY))
    assert set(advice) == {"volume", "speed", "backlog", "reject", "satisfaction", "issues", "projects"}
    assert all(a["level"] == "insufficient" and a["text"].startswith("資料不足") for a in advice.values())


def test_rules_do_not_guess_with_small_samples():
    advice = rules.run(stats.compute(fixed_records(), ISSUES, PROJECTS, TODAY))
    # 獎助學金只審完 5 件 (< 10)、評分 4 筆 (< 10)、上週待審 3 件 (< 5)：都不下結論
    for chart in ("reject", "satisfaction", "backlog"):
        assert advice[chart]["level"] == "insufficient", chart
    assert advice["projects"]["text"].startswith("專題「期中」完成率 50%")   # 6 組、期中已到期：可以下結論


def _many(type_, office, n, days, status="approved", tag=None, rating=None):
    return [rec(type_, office, sub=days + 2 + i % 5, fin=2 + i % 5, status=status, tag=tag, rating=rating) for i in range(n)]


def test_rule_examples_from_spec():
    records = (_many("獎助學金申請", "學務處生活輔導組", 12, 3)
               + _many("獎助學金申請", "學務處生活輔導組", 4, 3, "rejected", "缺少附件")
               + _many("獎助學金申請", "學務處生活輔導組", 2, 3, "rejected", "不符申請資格")
               + _many("低收入戶學雜費減免申請", "學務處課外活動組", 6, 9)
               + _many("在學證明 / 成績單申請", "教務處註冊組", 10, 2))
    advice = rules.run(stats.compute(records, today=TODAY, period="month"))
    assert advice["reject"]["text"] == "「獎助學金申請」退件有 67% 是「缺少附件」，建議在申請頁加附件檢查"
    assert advice["speed"]["text"].startswith("「低收入戶學雜費減免申請」平均審核 9 天，比全部申請平均多")
    assert advice["speed"]["text"].endswith("天，建議檢查流程")


def test_backlog_rule_reports_increase():
    records = [rec(sub=10, wait=2) for _ in range(5)] + [rec(sub=3) for _ in range(3)]
    advice = rules.run(stats.compute(records, today=TODAY))
    assert advice["backlog"]["text"] == "本週待審 8 件，比上週多 60%"
    records[0]["waiting_since"] = d(9)  # 有一件卡在同一關 9 天
    advice = rules.run(stats.compute(records, today=TODAY))
    assert advice["backlog"]["text"] == "本週待審 8 件，比上週多 60%；其中 1 件超過 7 天未處理，建議優先處理"


def test_satisfaction_rule_needs_ten_ratings():
    few = [rec(sub=5, fin=2, status="approved", rating=1) for _ in range(9)]
    assert rules.run(stats.compute(few, today=TODAY))["satisfaction"]["level"] == "insufficient"
    enough = few + [rec(sub=5, fin=2, status="approved", rating=2)]
    assert rules.run(stats.compute(enough, today=TODAY))["satisfaction"]["level"] == "warn"


def test_demo_data_is_relative_to_today_and_fake():
    for today in (TODAY, TODAY + timedelta(days=200)):
        records = demo.demo_records(today)
        assert len(records) > 150 and min(r["submitted"] for r in records) >= today - timedelta(days=demo.DAYS_BACK)
        assert max(r["submitted"] for r in records) <= today
        assert {r["status"] for r in records} >= {"pending", "approved", "rejected"}
        assert len({r["office"] for r in records}) >= 5 and all(r["student_id"].startswith("D") for r in records)
        advice = rules.run(stats.compute(records, demo.demo_issues(today), demo.demo_projects(today), today, "semester"))
        assert sum(a["level"] != "insufficient" for a in advice.values()) >= 5


# ---------- API：權限、範圍、匯出 ----------

def summary(client, **params):
    return client.get("/api/insights/summary", query_string=params)


def test_api_permissions(client, login):
    assert summary(client).status_code == 401
    for user in ("student1", "parent1"):
        login(user)
        assert summary(client).status_code == 403
        assert client.get("/api/insights/export.csv").status_code == 403
        client.post("/api/auth/logout")
    login("staff1")
    assert summary(client, period="year").status_code == 400
    data = summary(client, period="week").get_json()["data"]
    assert data["scope"] == "全校" and data["demo"] and data["stats"]["period"] == "week"
    assert set(data["advice"]) == {"volume", "speed", "backlog", "reject", "satisfaction", "issues", "projects"}


def test_teacher_only_sees_own_class(client, login):
    login("teacher1")
    data = summary(client, period="semester").get_json()["data"]
    assert data["scope"] == "導師班 資管五忠"
    assert data["stats"]["issues"]["total"] == 0   # 老師不看問題反映
    assert all(p["total"] <= 12 for p in data["stats"]["projects"])


def test_staff_with_office_only_sees_own_office(client, login):
    login("staff_admin")  # 教務處
    data = summary(client, period="semester").get_json()["data"]
    assert data["scope"] == "教務處" and data["options"]["offices"]
    assert all(o.startswith("教務處") for o in data["options"]["offices"])
    one = data["options"]["types"][0]
    filtered = summary(client, period="semester", type=one).get_json()["data"]["stats"]["by_type"]
    assert {r["type"] for r in filtered} == {one}


def test_admin_sees_everything(client, login):
    login("admin")
    data = summary(client, period="semester").get_json()["data"]
    assert data["scope"] == "全校" and len(data["options"]["offices"]) >= 5


def test_csv_export_utf8_bom(client, login):
    login("staff1")
    res = client.get("/api/insights/export.csv?period=semester")
    assert res.status_code == 200 and res.mimetype == "text/csv"
    assert res.data.startswith(b"\xef\xbb\xbf")  # BOM：Excel 打開中文不會亂碼
    assert "filename*=UTF-8''" in res.headers["Content-Disposition"]
    rows = list(csv.reader(io.StringIO(res.data.decode("utf-8-sig"))))
    assert rows[1] == stats.CSV_HEADER
    assert any(r and r[0] == "獎助學金申請" for r in rows) and any(r and r[0] == "合計" for r in rows)
    assert "決策建議" in [r[0] for r in rows if r]
