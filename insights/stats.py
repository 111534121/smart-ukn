"""②校務管理：統計 (純函式，不碰資料庫、Flask；測試用固定資料就能驗證數字)

一筆申請紀錄 record：
  {type, office, class, submitted: date, finished: date|None, status: pending|approved|rejected|withdrawn,
   reject_tag, waiting_since: date (目前這一關從哪天開始等), rating: 1~5|None}
"""
from collections import Counter, defaultdict
from datetime import date, timedelta

OVERDUE_DAYS = 7
PERIODS = {"week": "本週", "month": "本月", "semester": "本學期"}
TREND_WEEKS = 8


def period_start(period, today):
    if period == "week":
        return today - timedelta(days=today.weekday())
    if period == "month":
        return today.replace(day=1)
    from .demo import semester_start
    return semester_start(today)


def _avg(values, digits=1):
    values = [v for v in values if v is not None]
    return round(sum(values) / len(values), digits) if values else None


def _pct(part, whole):
    return round(part / whole * 100) if whole else None


def _monday(d):
    return d - timedelta(days=d.weekday())


def backlog_on(records, day):
    """某一天結束時還在等審核的件數"""
    return sum(1 for r in records if r["submitted"] <= day and r["status"] != "withdrawn"
               and (r["finished"] is None or r["finished"] > day))


def compute(records, issues=(), projects=(), today=None, period="month"):
    today = today or date.today()
    period = period if period in PERIODS else "month"
    start = period_start(period, today)
    in_period = [r for r in records if start <= r["submitted"] <= today]
    pending = [r for r in records if r["status"] == "pending"]
    overdue = [r for r in pending if (today - r["waiting_since"]).days > OVERDUE_DAYS]
    decided = [r for r in in_period if r["status"] in ("approved", "rejected")]
    rejected = [r for r in decided if r["status"] == "rejected"]
    durations = [(r["finished"] - r["submitted"]).days for r in decided]
    rated = [r for r in in_period if r.get("rating")]

    by_type = []
    groups = defaultdict(list)
    for r in records:
        groups[(r["type"], r["office"])].append(r)
    for (type_, office), rs in sorted(groups.items()):
        rp = [r for r in rs if start <= r["submitted"] <= today]
        dec = [r for r in rp if r["status"] in ("approved", "rejected")]
        rej = [r for r in dec if r["status"] == "rejected"]
        pend = [r for r in rs if r["status"] == "pending"]
        tags = Counter(r["reject_tag"] or "其他" for r in rej)
        by_type.append({
            "type": type_, "office": office, "submitted": len(rp), "decided": len(dec),
            "approved": len(dec) - len(rej), "rejected": len(rej), "reject_rate": _pct(len(rej), len(dec)),
            "pending": len(pend), "overdue": sum(1 for r in pend if (today - r["waiting_since"]).days > OVERDUE_DAYS),
            "avg_days": _avg([(r["finished"] - r["submitted"]).days for r in dec]),
            "finished_n": len(dec),
            "rating_avg": _avg([r["rating"] for r in rp if r.get("rating")]), "rating_n": sum(1 for r in rp if r.get("rating")),
            "reject_tags": dict(tags.most_common()),
        })
    by_type.sort(key=lambda x: (-x["submitted"], x["type"]))

    tags = Counter(r["reject_tag"] or "其他" for r in rejected)
    reasons = [{"tag": t, "count": c, "pct": _pct(c, len(rejected))} for t, c in tags.most_common(5)]

    this_monday = _monday(today)
    weekly = []
    for i in range(TREND_WEEKS - 1, -1, -1):
        ws = this_monday - timedelta(weeks=i)
        we = ws + timedelta(days=6)
        week_recs = [r for r in records if ws <= r["submitted"] <= we]
        ratings = [r["rating"] for r in records if r.get("rating") and r["finished"] and ws <= r["finished"] <= we]
        weekly.append({"week": ws.isoformat(), "label": f"{ws.month}/{ws.day}", "submitted": len(week_recs),
                       "rating_avg": _avg(ratings, 2), "rating_n": len(ratings)})

    week_ago = today - timedelta(days=7)
    backlog_now, backlog_before = len(pending), backlog_on(records, week_ago)

    issues = list(issues)
    issue_in = [i for i in issues if start <= i["created"] <= today]
    status_count = Counter(i["status"] for i in issue_in)
    handled = status_count.get("已處理", 0)

    stage_rows = []
    for name in ("初審", "期中", "期末"):
        teams = [p for p in projects if name in p["stages"]]
        done = sum(1 for p in teams if p["stages"][name]["done"])
        due = min((p["stages"][name]["due"] for p in teams), default=None)
        stage_rows.append({"stage": name, "total": len(teams), "done": done, "rate": _pct(done, len(teams)),
                           "due": due.isoformat() if due else None, "is_due": bool(due and due <= today)})

    return {
        "period": period, "period_label": PERIODS[period], "start": start.isoformat(), "today": today.isoformat(),
        "kpi": {
            "submitted": len(in_period), "pending": len(pending), "overdue": len(overdue),
            "avg_days": _avg(durations), "finished_n": len(decided),
            "reject_rate": _pct(len(rejected), len(decided)), "rejected": len(rejected),
            "rating_avg": _avg([r["rating"] for r in rated], 2), "rating_n": len(rated),
            "issues": len(issue_in), "issues_handled_rate": _pct(handled, len(issue_in)),
        },
        "by_type": by_type,
        "reject_reasons": reasons,
        "weekly": weekly,
        "backlog": {"now": backlog_now, "week_ago": backlog_before,
                    "change_pct": _pct(backlog_now - backlog_before, backlog_before)},
        "issues": {"total": len(issue_in), "handled": handled, "rate": _pct(handled, len(issue_in)),
                   "by_status": {s: status_count.get(s, 0) for s in ("待處理", "處理中", "已處理")}},
        "projects": stage_rows,
    }


CSV_HEADER = ["申請類型", "承辦單位", "件數", "已核准", "已退件", "退件率(%)", "平均審核天數", "待審", "逾 7 天未處理", "滿意度平均", "評分數", "最常見退件原因"]


def csv_rows(stats):
    rows = [CSV_HEADER]
    for t in stats["by_type"]:
        top = next(iter(t["reject_tags"]), "")
        rows.append([t["type"], t["office"], t["submitted"], t["approved"], t["rejected"],
                     "" if t["reject_rate"] is None else t["reject_rate"], "" if t["avg_days"] is None else t["avg_days"],
                     t["pending"], t["overdue"], "" if t["rating_avg"] is None else t["rating_avg"], t["rating_n"], top])
    k = stats["kpi"]
    rows.append(["合計", "", k["submitted"], k["finished_n"] - k["rejected"], k["rejected"],
                 "" if k["reject_rate"] is None else k["reject_rate"], "" if k["avg_days"] is None else k["avg_days"],
                 k["pending"], k["overdue"], "" if k["rating_avg"] is None else k["rating_avg"], k["rating_n"], ""])
    return rows
