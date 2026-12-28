"""③個人學習的計算 (純函式，不碰資料庫與 Flask，pytest 直接呼叫)：
- 學習指標：畢業進度 (依類別還差多少)、各學期平均趨勢、預警 (快被擋修、缺曠接近扣考)，每項附一句白話建議
- 落點分析：班上／科內 PR 與名次區間 (只給「前 25%」這類區間，不給其他人的姓名或分數)、各科成績相對班平均
- 二技升學建議：各校看什麼 → 你已具備什麼 → 還缺什麼 → 建議做什麼 (不預測錄取、不算機率)
"""
import math
import re

MIN_GROUP = 5          # 少於 5 人不算 PR
NO_DATA = "資料不足"
TOO_FEW = "人數不足"


# =====================================================================
# 共用：成績 → 學期平均、GPA
# =====================================================================

def score_to_point(score):
    """百分制 → 4.0 制 (80 以上 4、70-79 3、60-69 2、50-59 1、其他 0)"""
    if score is None:
        return None
    s = float(score)
    return 4.0 if s >= 80 else 3.0 if s >= 70 else 2.0 if s >= 60 else 1.0 if s >= 50 else 0.0


def scored_records(records, credits_of):
    """有分數、有學分的成績 (服務學習、勞作教育這類 0 學分不算進平均)"""
    return [r for r in records if r.get("score") is not None and (credits_of(r["course_id"]) or 0) > 0]


def gpa_from_records(records, credits_of):
    rows = scored_records(records, credits_of)
    total = sum(credits_of(r["course_id"]) for r in rows)
    if not total:
        return None
    return round(sum(score_to_point(r["score"]) * credits_of(r["course_id"]) for r in rows) / total, 2)


REGULAR_TERM = re.compile(r"^\d+-[12]$")  # 學年-1 上學期、-2 下學期；-3 是暑修，-4 以後是其他暑修／重補修期間


def term_label(semester):
    """學期代碼給人看的名稱：113-3 → 113 暑修；一般學期照原樣 (113-1)"""
    sem = str(semester)
    m = re.match(r"^(\d+)-(\d+)$", sem)
    if not m or REGULAR_TERM.match(sem):
        return sem
    return f"{m.group(1)} 暑修" if m.group(2) == "3" else f"{m.group(1)} 暑修／重補修（{sem}）"


def semester_averages(records, credits_of):
    """[{semester, label, average, credits}]：每學期學分加權平均 (百分制)
    12/27：只算上、下學期；暑修／重補修 (-3 以後) 不是一個學期，不算進學期平均，另外用 summer_terms 列出"""
    by_sem = {}
    for r in scored_records(records, credits_of):
        if not REGULAR_TERM.match(str(r["semester"])):
            continue
        c = credits_of(r["course_id"])
        s = by_sem.setdefault(r["semester"], [0.0, 0])
        s[0] += float(r["score"]) * c
        s[1] += c
    return [{"semester": k, "label": term_label(k), "average": round(v[0] / v[1], 1), "credits": v[1]}
            for k, v in sorted(by_sem.items(), key=lambda kv: _term_sort(kv[0]))]


def _term_sort(sem):
    m = re.match(r"^(\d+)-(\d+)$", str(sem))
    return (int(m.group(1)), int(m.group(2))) if m else (0, 0)


def summer_terms(records, credits_of, name_of=None):
    """暑修／重補修期間的成績 [{semester, label, courses:[{course_id, course_name, score, credits}]}]，
    不算進學期平均，在趨勢圖下面另外列出"""
    by_sem = {}
    for r in scored_records(records, credits_of):
        sem = str(r["semester"])
        if REGULAR_TERM.match(sem):
            continue
        name = (name_of(r["course_id"]) if name_of else None) or r.get("course_name") or r["course_id"]
        by_sem.setdefault(sem, []).append({"course_id": r["course_id"], "course_name": name,
                                           "score": float(r["score"]), "credits": credits_of(r["course_id"])})
    return [{"semester": k, "label": term_label(k), "courses": v} for k, v in sorted(by_sem.items(), key=lambda kv: _term_sort(kv[0]))]


# =====================================================================
# 學習指標
# =====================================================================

def graduation_progress(audit, earned_fallback, threshold):
    """畢業進度：有修業科目表時依類別列出還差多少，沒有就只給總學分"""
    if not audit:
        if earned_fallback is None:
            return {"available": False, "advice": NO_DATA}
        remaining = max(0, threshold - earned_fallback)
        return {"available": True, "earned": earned_fallback, "threshold": threshold, "remaining": remaining,
                "categories": [], "category_note": "這一屆還沒有修業科目表，類別明細" + NO_DATA,
                "advice": f"已修 {earned_fallback} 學分，還差 {remaining} 學分。" if remaining else "總學分已達畢業門檻。"}
    cats = [{"category": c["category"], "required": c["credits"], "earned": c["earned"],
             "remaining": max(0, c["credits"] - c["earned"])} for c in audit["categories"]]
    el = audit["elective"]
    cats.append({"category": "選修", "required": el["required"], "earned": el["earned"], "remaining": max(0, el["required"] - el["earned"])})
    missing = [r for r in audit["requirements"] if r["status"] == "missing"]
    earned, total = audit["total"]["earned"], audit["total"]["required"]
    for c in cats:
        c["advice"] = category_advice(c, [r["name"] for r in missing if r["category"] == c["category"]])
    lacking = [c for c in cats if c["remaining"]]
    advice = ("各類別都修滿了，畢業學分沒問題。" if not lacking else
              "；".join(c["advice"] for c in sorted(lacking, key=lambda c: -c["remaining"])[:2]))
    return {"available": True, "earned": earned, "threshold": total, "remaining": max(0, total - earned),
            "categories": cats, "missing_courses": [r["name"] for r in missing], "advice": advice}


def category_advice(c, missing_names):
    r = c["remaining"]
    if not r:
        return f"{c['category']}已修滿"
    if c["category"] == "選修":
        return f"選修還差 {r} 學分，下學期建議至少選 {math.ceil(r / 3)} 門"
    if missing_names:
        return f"{c['category']}還差 {r} 學分，其中「{'、'.join(missing_names[:3])}」該修的學期已過，要安排重補修"
    return f"{c['category']}還差 {r} 學分，照修業科目表的學期修就會補齊"


def trend_summary(averages):
    if len(averages) < 2:
        return {"available": False, "points": averages, "advice": NO_DATA}
    last, prev = averages[-1], averages[-2]
    diff = round(last["average"] - prev["average"], 1)
    if diff >= 3:
        advice = f"{last['semester']} 平均 {last['average']} 分，比上學期進步 {diff} 分，保持下去。"
    elif diff <= -3:
        advice = f"{last['semester']} 平均 {last['average']} 分，比上學期退步 {-diff} 分，建議找導師或任課老師聊聊哪幾科卡住。"
    else:
        advice = f"{last['semester']} 平均 {last['average']} 分，跟上學期差不多。"
    return {"available": True, "points": averages, "diff": diff, "advice": advice}


def warnings_summary(early, attendance):
    """快被擋修的課 (先修沒過) + 這學期缺曠接近扣考的課"""
    blocked = (early or {}).get("blocked_courses") or []
    failed = (early or {}).get("failed_courses") or []
    att = [c for c in ((attendance or {}).get("courses") or []) if c.get("level") in ("warning", "banned")]
    items = []
    for b in blocked:
        items.append({"kind": "擋修", "title": f"{b['course_name']}：要先通過「{b['blocked_by']}」",
                      "advice": f"先把「{b['blocked_by']}」重補修過，才能修{b['course_name']}。"})
    for c in att:
        banned = c["level"] == "banned"
        items.append({"kind": "缺曠", "title": f"{c['course_name']}：已缺 {c['counted_hours']:g} / {c['exam_ban_threshold_hours']:g} 小時",
                      "advice": "已達扣考門檻，請馬上找導師與任課老師確認。" if banned
                      else f"再缺 {c['remaining_hours']:g} 小時就扣考，之後這門課盡量不要再請假。"})
    if early is None and attendance is None:
        return {"available": False, "items": [], "advice": NO_DATA}
    advice = "目前沒有擋修或扣考風險。" if not items else f"有 {len(items)} 項要注意，看下面每一項的建議。"
    if failed and not blocked:
        advice += f"另外有 {len(failed)} 科這學期沒過，記得規劃重補修。"
    return {"available": True, "items": items, "advice": advice}


# =====================================================================
# 落點分析
# =====================================================================

def percentile(value, values):
    """PR (百分等級)：贏過多少比例的人 (同分算一半)，0-99；values 含自己"""
    n = len(values)
    below = sum(1 for v in values if v < value)
    same = sum(1 for v in values if v == value) - 1
    return min(99, int((below + same / 2) / (n - 1) * 100)) if n > 1 else 0


def top_band(value, values):
    """名次區間：前 10% / 前 25% / 前 50% / 後 50%"""
    rank = 1 + sum(1 for v in values if v > value)
    pct = rank / len(values) * 100
    for limit in (10, 25, 50):
        if pct <= limit:
            return f"前 {limit}%"
    return "後 50%"


def pr_note(pr, where):
    """PR 旁邊的說明 (錄音17 老師意見)：跟 percentile() 的算法一致 → 贏過多少比例的人，同分算一半"""
    return f"在{where}贏過約 {pr}% 的人（同分算一半）"


def placement(my_value, peer_values, label, where=None):
    """peer_values 含自己；人數不足或沒有成績回傳狀態，不算 PR。where：說明裡的範圍 (班上 / 科內同年級)"""
    values = [v for v in peer_values if v is not None]
    if my_value is None:
        return {"scope": label, "available": False, "status": NO_DATA}
    if len(values) < MIN_GROUP:
        return {"scope": label, "available": False, "status": TOO_FEW, "count": len(values)}
    pr = percentile(my_value, values)
    return {"scope": label, "available": True, "count": len(values), "pr": pr,
            "pr_note": pr_note(pr, where or label), "band": top_band(my_value, values)}


def course_placements(my_latest, peer_latest, course_name):
    """各科：我的分數相對班平均 (只給差多少，不給別人的分數)。peer_latest：{course_id: [班上每人分數 (含自己)]}"""
    out = []
    for cid, score in my_latest.items():
        scores = [s for s in peer_latest.get(cid, []) if s is not None]
        row = {"course_id": cid, "course_name": course_name(cid), "score": score}
        if len(scores) < MIN_GROUP:
            row.update(available=False, status=TOO_FEW)
        else:
            avg = sum(scores) / len(scores)
            diff = round(score - avg, 1)
            # 錄音17：分成高於 (綠，含剛好等於平均) / 低於 (紅) 兩塊
            row.update(available=True, diff=diff, count=len(scores), group="above" if diff >= 0 else "below")
        out.append(row)
    return sorted(out, key=lambda r: (not r["available"], -(r.get("diff") or 0)))


def distribution(values, buckets=((0, 1), (1, 2), (2, 3), (3, 3.5), (3.5, 4.01))):
    """導師班 GPA 分布 (只給人數，不給名字)"""
    vals = [v for v in values if v is not None]
    if len(vals) < MIN_GROUP:
        return {"available": False, "state": TOO_FEW, "count": len(vals)}
    rows = [{"range": f"{a:g}–{min(b, 4):g}", "count": sum(1 for v in vals if a <= v < b)} for a, b in buckets]
    return {"available": True, "count": len(vals), "average": round(sum(vals) / len(vals), 2), "buckets": rows}


# =====================================================================
# 二技升學建議
# =====================================================================

B_LEVEL_WORDS = ("乙級", "甲級")
ENGLISH_WORDS = ("多益", "TOEIC", "全民英檢", "GEPT", "托福", "TOEFL", "IELTS")
CADRE_WORDS = ("幹部", "會長", "社長", "股長", "班長", "幹事", "副會長", "學會")
CONTEST_WORDS = ("競賽", "比賽")
WIN_WORDS = ("獲", "名", "牌", "佳作", "優勝", "優等", "特優", "入選", "得獎")


def student_assets(certs, records, team, rank):
    """把系統裡的資料整理成「已具備什麼」。certs：已通過的證照／競賽／作品；records：獎懲與幹部；team：專題組別"""
    cert_names = [c["name"] for c in certs if c["kind"] == "證照"]
    b_certs = [n for n in cert_names if any(w in n for w in B_LEVEL_WORDS)]
    contests = [c["name"] + (f"（{c['award']}）" if c.get("award") else "") for c in certs if c["kind"] == "競賽"]
    contests += [r["reason"] for r in records if r.get("reason") and any(w in r["reason"] for w in CONTEST_WORDS)
                 and any(w in r["reason"] for w in WIN_WORDS)]
    cadres = [r["item"] if r["kind"] == "幹部" else r["reason"] for r in records
              if r["kind"] == "幹部" or (r.get("reason") and any(w in r["reason"] for w in CADRE_WORDS))]
    project = None
    if team:
        final = team["stages"]["final"]["status"] == "已通過"
        project = {"name": team.get("topic") or team.get("name"), "done": final}
    works = [c["name"] for c in certs if c["kind"] == "作品" and "專題" in c["name"]]
    if not project and works:
        project = {"name": works[0], "done": True}
    return {
        "rank": rank, "certs": cert_names, "b_certs": b_certs, "contests": contests, "cadres": cadres,
        "project": project, "english": [n for n in cert_names if any(w.upper() in n.upper() for w in ENGLISH_WORDS)],
    }


def _need_row(need, a, school, cfg):
    if need == "rank":
        r = a["rank"]
        if not r or not r.get("available"):
            return {"need": "歷年成績與排名百分比", "have": None, "status": (r or {}).get("status") or NO_DATA,
                    "todo": "成績資料不足，先跟導師確認歷年成績單與排名百分比。"}
        good = r["band"] in ("前 10%", "前 25%")
        return {"need": "歷年成績與排名百分比", "have": f"科內 PR {r['pr']}（{r['band']}）", "status": "已具備" if good else "可加強",
                "todo": "保持在校成績；書審會看排名百分比。" if good else "接下來每學期把平均拉高，排名百分比會直接放進書審。"}
    if need == "cert":
        if a["b_certs"]:
            return {"need": "專業證照", "have": "、".join(a["b_certs"]), "status": "已具備", "todo": "證照影本放進書審資料。"}
        if a["certs"]:
            return {"need": "專業證照", "have": "、".join(a["certs"][:3]), "status": "可加強", "todo": "有丙級了，建議再考乙級，還能報技優甄審。"}
        return {"need": "專業證照", "have": None, "status": "還缺", "todo": "建議先考電腦軟體應用丙級，再往乙級。"}
    if need == "contest":
        if a["contests"]:
            return {"need": "競賽成果", "have": "、".join(a["contests"][:2]), "status": "已具備", "todo": "得獎證明放進書審。"}
        todo = (f"專題可以參加{cfg['project_contest']}，得獎可走技優甄審加分。" if a["project"]
                else "可以找老師帶隊參加資訊類競賽，得獎也能走技優甄審。")
        return {"need": "競賽成果", "have": None, "status": "還缺", "todo": todo}
    if need == "project":
        p = a["project"]
        if p:
            return {"need": "專題成果", "have": p["name"] + ("" if p["done"] else "（進行中）"), "status": "已具備" if p["done"] else "進行中",
                    "todo": "海報、書面報告整理成 PDF 放進書審。" if p["done"] else "專題完成後把成果整理成 PDF。"}
        return {"need": "專題成果", "have": None, "status": "還缺", "todo": "到「專題審查」組隊送題目初審。"}
    if need == "cadre":
        required = school.get("cadre_required")
        if a["cadres"]:
            return {"need": "社團或幹部證明", "have": "、".join(a["cadres"][:2]), "status": "已具備", "todo": "向學務處申請幹部證明。"}
        return {"need": "社團或幹部證明" + ("（必繳）" if required else ""), "have": None, "status": "還缺",
                "todo": "這間必繳，建議擔任班級或社團幹部，學期末申請證明。" if required else "有擔任幹部或參加社團會加分。"}
    if need == "exam":
        return {"need": "二技統測（必考）", "have": None, "status": "要準備", "todo": "這間一定要考二技統測（國文、英文），任一科 0 分不錄取。"}
    return None


def school_cards(cfg, assets):
    cards = []
    for s in cfg["schools"]:
        rows = [r for r in (_need_row(n, assets, s, cfg) for n in s.get("needs", [])) if r]
        weights = "、".join(f"{k}×{v}" for k, v in s.get("exam_weights", {}).items())
        cards.append({**{k: s.get(k) for k in ("id", "school", "dept", "channel", "quota", "exam_share", "exam_required", "review_share",
                                                "review_focus", "must_submit", "limits", "tie_break", "url", "backup", "exam_weights_note")},
                      "exam_weights": weights, "checks": rows,
                      "english_heavy": s.get("exam_weights", {}).get("英文", 0) >= 2})
    return cards


def skill_channel_hint(cfg, assets):
    """有乙級以上證照或競賽得獎才提示可以報技優甄審"""
    if assets["b_certs"] or assets["contests"]:
        why = "、".join((assets["b_certs"] + assets["contests"])[:2])
        sc = cfg["skill_channel"]
        return {"show": True, "text": f"你有「{why}」，也可以報二技技優甄審（不考統測）。",
                **{k: v for k, v in sc.items() if k != "schools"}}
    if assets["project"]:
        return {"show": False, "text": f"專題可以參加{cfg['project_contest']}，得獎可走技優甄審加分。"}
    return {"show": False, "text": ""}


def skill_cards(cfg, assets):
    """技優甄審校系卡：只給有乙級以上證照或競賽得獎的學生；你有什麼 = 符合資格的證照／得獎"""
    if not (assets["b_certs"] or assets["contests"]):
        return []
    have = "、".join((assets["b_certs"] + assets["contests"])[:2])
    cards = []
    for s in cfg["skill_channel"]["schools"]:
        cards.append({**{k: s.get(k) for k in ("id", "school", "dept", "channel", "quota", "category", "exam_share", "exam_required",
                                                "requirement", "review_focus", "limits", "url")},
                      "checks": [{"need": "乙級以上證照或競賽得獎", "have": have, "status": "已具備",
                                  "todo": "證照或得獎證明在 4 月中前備齊，技優甄審報名約 4 月初。"}]})
    return cards


def timeline(cfg, today):
    from datetime import date
    out = []
    for t in cfg["timeline"]:
        d = date.fromisoformat(t["date"])
        out.append({**t, "days_left": (d - today).days, "past": d < today})
    return out
