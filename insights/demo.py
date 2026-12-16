"""②校務管理的展示資料：近 3 個多月、多個單位、各種狀態的假申請紀錄，日期一律相對今天產生 (哪天打開都不會過期)。

全部虛構：學號用 D 開頭的展示學號，不對應任何真人；固定亂數種子，同一天打開數字都一樣。
CAMPUS_DEMO_DATA=0 可以關掉 (只看真實資料)。
"""
import random
from datetime import date, timedelta

# (申請類型, 承辦單位, 平均審核天數, 退件率, 退件原因分布)
DEMO_TYPES = [
    ("獎助學金申請", "學務處生活輔導組", 5, 0.28, {"缺少附件": 0.45, "不符申請資格": 0.25, "文件不清楚": 0.15, "資料填寫錯誤": 0.15}),
    ("低收入戶學雜費減免申請", "學務處課外活動組", 9, 0.18, {"缺少附件": 0.35, "文件不清楚": 0.3, "逾期申請": 0.2, "資料填寫錯誤": 0.15}),
    ("學生課程停修（棄修）申請", "教務處課務組", 3, 0.10, {"資料填寫錯誤": 0.5, "逾期申請": 0.3, "其他": 0.2}),
    ("在學證明 / 成績單申請", "教務處註冊組", 2, 0.05, {"資料填寫錯誤": 0.6, "其他": 0.4}),
    ("學生證補發申請", "教務處註冊組", 3, 0.12, {"缺少附件": 0.4, "文件不清楚": 0.4, "其他": 0.2}),
    ("校外實習申請", "研究發展處", 6, 0.15, {"缺少附件": 0.4, "資料填寫錯誤": 0.35, "不符申請資格": 0.25}),
    ("場地 / 器材借用申請", "總務處", 4, 0.12, {"逾期申請": 0.5, "資料填寫錯誤": 0.3, "其他": 0.2}),
    ("通識外語證照免修 / 學分抵免申請", "通識教育中心", 5, 0.18, {"不符申請資格": 0.5, "缺少附件": 0.3, "文件不清楚": 0.2}),
]
DEMO_CLASSES = ["資管五忠", "資管五孝", "護理五忠", "企管二甲", "幼保三乙"]
DAYS_BACK = 100


def _pick(rng, weights):
    r, acc = rng.random(), 0.0
    for k, w in weights.items():
        acc += w
        if r <= acc:
            return k
    return list(weights)[-1]


def demo_records(today=None):
    today = today or date.today()
    rng = random.Random(f"insights-{today.isoformat()}")
    out, n = [], 0
    for back in range(DAYS_BACK, -1, -1):
        day = today - timedelta(days=back)
        busy = 1.7 if back < 7 else 1.0  # 本週送件變多：讓「待審比上週多」的建議看得到
        for type_, office, base, reject_rate, reasons in DEMO_TYPES:
            weight = 0.55 if type_ in ("獎助學金申請", "在學證明 / 成績單申請") else 0.32
            if rng.random() > weight * busy:
                continue
            n += 1
            days = max(1, round(rng.gauss(base, base * 0.35)))
            finished = day + timedelta(days=days)
            rec = {"id": f"demo-{n}", "source": "demo", "demo": True, "type": type_, "office": office,
                   "class": rng.choice(DEMO_CLASSES), "student_id": f"D{1130000 + n:07d}", "submitted": day,
                   "finished": None, "status": "pending", "reject_tag": None, "waiting_since": day, "rating": None}
            stuck = type_ in ("低收入戶學雜費減免申請", "校外實習申請") and 8 <= back <= 24 and rng.random() < 0.6  # 幾件卡很久：逾 7 天未處理
            if finished <= today and not stuck:
                rejected = rng.random() < reject_rate
                rec.update(finished=finished, status="rejected" if rejected else "approved",
                           reject_tag=_pick(rng, reasons) if rejected else None)
                if rng.random() < 0.65:
                    mean = 3.0 if rejected else (4.4 if days <= base else 3.8)
                    rec["rating"] = max(1, min(5, round(rng.gauss(mean, 0.8))))
            elif stuck:
                rec["waiting_since"] = day  # 送出後一直沒人動
            elif rng.random() < 0.04:
                rec.update(status="withdrawn", finished=today)
            else:
                rec["waiting_since"] = day + timedelta(days=min(days // 2, max(0, back)))
            out.append(rec)
    return out


def demo_issues(today=None):
    today = today or date.today()
    rng = random.Random(f"issues-{today.isoformat()}")
    kinds = ["資料有誤", "資料過期", "功能壞掉", "建議"]
    items = []
    for i in range(38):
        back = rng.randint(0, 90)
        status = "已處理" if back > 14 and rng.random() < 0.85 else rng.choice(["待處理", "處理中", "已處理"])
        items.append({"id": f"demo-{i}", "kind": rng.choice(kinds), "status": status,
                      "created": today - timedelta(days=back), "demo": True})
    return items


def semester_start(today):
    if today.month >= 8:
        return date(today.year, 8, 1)
    if today.month >= 2:
        return date(today.year, 2, 1)
    return date(today.year - 1, 8, 1)


PROJECT_STAGES = (("初審", 4), ("期中", 10), ("期末", 20))  # (階段, 開學後第幾週截止)


def demo_projects(today=None):
    """畢業專題審查：24 組，三個階段；還沒到截止週的階段只算已完成的組數"""
    today = today or date.today()
    rng = random.Random(f"projects-{semester_start(today).isoformat()}")
    start = semester_start(today)
    rate = {"初審": 0.96, "期中": 0.72, "期末": 0.35}
    teams = []
    for i in range(24):
        stages = {}
        for name, week in PROJECT_STAGES:
            due = start + timedelta(weeks=week)
            done = rng.random() < (rate[name] if due <= today else rate[name] * 0.4)
            stages[name] = {"due": due, "done": done}
        teams.append({"team": f"第 {i + 1} 組", "class": DEMO_CLASSES[i % 2], "stages": stages, "demo": True})
    return teams
