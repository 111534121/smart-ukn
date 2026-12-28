"""②校務管理：決策建議規則。每張圖一條規則，輸入 stats.compute() 的結果，輸出一句白話建議。

要加新規則：寫一個 rule_xxx(stats) 回傳 advice(...) / insufficient(...) / None，加進 RULES 就好；
門檻都放在 THRESHOLDS，調整不用改程式邏輯。資料不夠 (樣本數低於門檻) 一律回「資料不足」，不硬算。
"""

THRESHOLDS = {
    "min_decided_per_type": 10,     # 某類型至少要有幾件審完 (核准＋退件)，才看它的退件原因
    "reason_share_pct": 30,         # 某個退件原因占該類型退件幾 % 以上才提醒
    "min_finished_per_type": 5,     # 算平均審核天數至少要幾件
    "slow_extra_days": 3,           # 比全部平均多幾天算慢
    "min_backlog_base": 5,          # 上週待審至少幾件才比較增減
    "backlog_change_pct": 30,       # 增減幾 % 以上才提醒
    "min_ratings": 10,              # 滿意度至少幾筆
    "low_rating": 3.5,
    "rating_drop": 0.5,             # 近 4 週比前 4 週下降多少
    "min_issues": 5,
    "issue_handled_pct": 60,
    "min_project_teams": 5,
    "project_done_pct": 80,
}

# 退件原因 → 建議怎麼改善
REASON_FIX = {
    "缺少附件": "在申請頁加附件檢查",
    "文件不清楚": "在上傳時提醒拍清楚並預覽",
    "資料填寫錯誤": "在表單加欄位格式檢查與填寫範例",
    "不符申請資格": "在申請前先讓學生做資格自我檢核",
    "逾期申請": "在截止前 3 天加發提醒",
    "其他": "整理常見退件原因並寫進申請說明",
}


def advice(chart, level, text):
    return {"chart": chart, "level": level, "text": text}


def insufficient(chart, need):
    return {"chart": chart, "level": "insufficient", "text": f"資料不足（{need}），先不下結論"}


def rule_reject_reason(stats, t=THRESHOLDS):
    candidates = []
    for row in stats["by_type"]:
        if row["decided"] < t["min_decided_per_type"] or not row["rejected"]:
            continue
        tag, count = next(iter(row["reject_tags"].items()))
        share = round(count / row["rejected"] * 100)
        if share >= t["reason_share_pct"]:
            candidates.append((row["rejected"], share, row["type"], tag))
    if not candidates:
        if not any(r["decided"] >= t["min_decided_per_type"] for r in stats["by_type"]):
            return insufficient("reject", f"每種申請至少要審完 {t['min_decided_per_type']} 件")
        return advice("reject", "good", "各類申請的退件原因沒有特別集中，維持目前做法")
    _, share, type_, tag = max(candidates)
    return advice("reject", "warn", f"「{type_}」退件有 {share}% 是「{tag}」，建議{REASON_FIX.get(tag, REASON_FIX['其他'])}")


def rule_slow_type(stats, t=THRESHOLDS):
    overall = stats["kpi"]["avg_days"]
    rows = [r for r in stats["by_type"] if r["finished_n"] >= t["min_finished_per_type"] and r["avg_days"] is not None]
    if overall is None or not rows:
        return insufficient("speed", f"至少要有一種申請審完 {t['min_finished_per_type']} 件")
    slow = max(rows, key=lambda r: r["avg_days"])
    diff = round(slow["avg_days"] - overall, 1)
    if diff >= t["slow_extra_days"]:
        return advice("speed", "warn", f"「{slow['type']}」平均審核 {slow['avg_days']:g} 天，比全部申請平均多 {diff:g} 天，建議檢查流程")
    return advice("speed", "good", f"各類申請平均 {overall:g} 天審完，沒有特別慢的類型")


def rule_backlog(stats, t=THRESHOLDS):
    b = stats["backlog"]
    overdue = stats["kpi"]["overdue"]
    if b["week_ago"] < t["min_backlog_base"]:
        return insufficient("backlog", f"上週待審少於 {t['min_backlog_base']} 件")
    change = b["change_pct"]
    tail = f"；其中 {overdue} 件超過 7 天未處理，建議優先處理" if overdue else ""
    if change >= t["backlog_change_pct"]:
        return advice("backlog", "warn", f"本週待審 {b['now']} 件，比上週多 {change}%{tail}")
    if change <= -t["backlog_change_pct"]:
        return advice("backlog", "good", f"本週待審 {b['now']} 件，比上週少 {-change}%{tail}")
    return advice("backlog", "warn" if overdue else "info", f"本週待審 {b['now']} 件，和上週差不多{tail}")


def rule_satisfaction(stats, t=THRESHOLDS):
    k = stats["kpi"]
    if k["rating_n"] < t["min_ratings"]:
        return insufficient("satisfaction", f"評分少於 {t['min_ratings']} 筆")
    weeks = stats["weekly"]
    recent = [w for w in weeks[-4:] if w["rating_n"]]
    before = [w for w in weeks[:-4] if w["rating_n"]]
    avg = lambda ws: sum(w["rating_avg"] * w["rating_n"] for w in ws) / sum(w["rating_n"] for w in ws)
    if recent and before and avg(before) - avg(recent) >= t["rating_drop"]:
        return advice("satisfaction", "warn", f"近 4 週滿意度 {avg(recent):.1f} 分，比之前 {avg(before):.1f} 分下降，建議看看最近的意見")
    if k["rating_avg"] < t["low_rating"]:
        return advice("satisfaction", "warn", f"滿意度平均只有 {k['rating_avg']:g} 分，建議先從退件最多的申請改善")
    low = [r for r in stats["by_type"] if r["rating_n"] >= 5 and r["rating_avg"] is not None and r["rating_avg"] < t["low_rating"]]
    if low:
        worst = min(low, key=lambda r: r["rating_avg"])
        return advice("satisfaction", "warn", f"整體滿意度 {k['rating_avg']:g} 分，但「{worst['type']}」只有 {worst['rating_avg']:g} 分，建議優先改善")
    return advice("satisfaction", "good", f"滿意度平均 {k['rating_avg']:g} 分（{k['rating_n']} 筆），學生大致滿意")


def rule_issues(stats, t=THRESHOLDS):
    i = stats["issues"]
    if i["total"] < t["min_issues"]:
        return insufficient("issues", f"問題反映少於 {t['min_issues']} 件")
    if i["rate"] < t["issue_handled_pct"]:
        waiting = i["by_status"]["待處理"]
        return advice("issues", "warn", f"問題反映處理率 {i['rate']}%，還有 {waiting} 件沒人處理，建議指定負責人")
    return advice("issues", "good", f"問題反映處理率 {i['rate']}%（{i['handled']}/{i['total']} 件）")


def rule_projects(stats, t=THRESHOLDS):
    due = [s for s in stats["projects"] if s["is_due"] and s["total"] >= t["min_project_teams"]]
    if not due:
        return insufficient("projects", "還沒有到期的審查階段")
    worst = min(due, key=lambda s: s["rate"])
    if worst["rate"] < t["project_done_pct"]:
        return advice("projects", "warn", f"專題「{worst['stage']}」完成率 {worst['rate']}%（{worst['done']}/{worst['total']} 組），建議請指導老師追蹤未完成的組別")
    return advice("projects", "good", f"已到期的專題審查完成率都在 {t['project_done_pct']}% 以上")


def rule_volume(stats, t=THRESHOLDS):
    weeks = stats["weekly"]
    if sum(w["submitted"] for w in weeks[:-1]) < 10:
        return insufficient("volume", "近 8 週申請少於 10 件")
    prev = [w["submitted"] for w in weeks[:-1]]
    avg = sum(prev) / len(prev)
    now = weeks[-1]["submitted"]
    top = max(stats["by_type"], key=lambda r: r["submitted"], default=None)
    tail = f"；件數最多的是「{top['type']}」" if top and top["submitted"] else ""
    if avg and now >= avg * 1.3:
        return advice("volume", "warn", f"本週新收 {now} 件，比前幾週平均 {avg:.0f} 件多，建議預留審核人力{tail}")
    return advice("volume", "info", f"本週新收 {now} 件，前幾週平均 {avg:.0f} 件{tail}")


RULES = [rule_volume, rule_slow_type, rule_backlog, rule_reject_reason, rule_satisfaction, rule_issues, rule_projects]


def run(stats):
    out = {}
    for rule in RULES:
        res = rule(stats)
        if res:
            out[res["chart"]] = res
    return out
