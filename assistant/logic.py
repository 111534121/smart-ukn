"""
AI 申辦小幫手的檢索邏輯 (純函式，不碰資料庫、Flask、Claude)：
把學生的口語問題對應到申辦流程 (checklist_items) 與規章 (knowledge_base)。

中文沒有空白斷詞，所以用三種訊號加總：
1. 同義詞 / 情境詞擴充 (資料庫 synonym_dictionary + 下方 INTENT_HINTS)
2. 擴充後的詞出現在流程名稱、分類、步驟、應備文件的位置加權
3. 問題與流程文字的「兩字詞」重疊數 (去除「怎麼」「需要」這類無意義的詞)
"""
import re

# 學生描述情境的說法 → 學校的正式名稱 (資料庫的同義詞字典會再補充)
INTENT_HINTS = {
    "生病": ["病假", "請假"], "不舒服": ["病假", "請假"], "發燒": ["病假", "請假"], "看醫生": ["病假"],
    "不能來": ["請假"], "沒辦法上課": ["請假"], "缺課": ["請假"], "家裡有事": ["事假", "請假"],
    "不想修": ["停修"], "退選": ["停修"], "跟不上": ["停修"], "棄修": ["停修"],
    "多益": ["外語", "抵免"], "英檢": ["外語", "抵免"], "雅思": ["外語", "抵免"], "免修": ["抵免"],
    "畢業": ["畢業", "學分"], "學分夠不夠": ["畢業", "學分"],
    "證照": ["證照", "獎勵"], "比賽": ["競賽", "獎勵"], "得獎": ["競賽", "獎勵"], "獎金": ["獎勵"],
    # 「被當」是科目沒過：找重補修，不要用「不及格」(會配到「操行不及格自述書」)
    "被當": ["重補修", "重修", "學期成績不及格", "擋修"], "沒過": ["重補修", "重修"], "不及格": ["擋修"], "擋修": ["先修", "擋修"],
    "停車證": ["停車", "停車線上申請"], "就貸": ["就學貸款"], "學貸": ["就學貸款"], "助學貸款": ["就學貸款"],
    # 校園全面禁菸：抽菸查《菸害防制辦法》，違規記大過 (學生獎懲規定、宿舍管理辦法)
    "抽菸": ["菸害防制辦法", "抽菸"], "吸菸": ["菸害防制辦法", "抽菸"], "電子菸": ["菸害防制辦法", "抽菸"], "香菸": ["菸害防制辦法", "抽菸"],
    # 學校宿舍的申請表叫「住宿申請單」；不加這個，「宿舍申請」第一筆會是護理科實習醫院的宿舍申請表
    "宿舍申請": ["住宿申請單", "住宿申請"], "申請宿舍": ["住宿申請單", "住宿申請"], "住宿舍": ["住宿申請單"], "車位": ["停車"], "停機車": ["停車"], "停汽車": ["停車"],
}

STOP_BIGRAMS = {
    "怎麼", "麼辦", "要怎", "請問", "可以", "需要", "什麼", "如果", "我想", "想要", "應該", "一下",
    "要去", "哪裡", "辦理", "申請", "的話", "時候", "我要", "是不", "不是", "有沒", "沒有", "我的",
}

MAX_QUESTION_LEN = 200
MIN_SCORE = 20
STRONG_RULE, WEAK_FLOW = 90, 40  # 規章 90 分以上、流程不到 1/3 且低於 40 分：流程只是零星字詞對到
# 盡量把所有可能相關的都列出來：流程最多 5 筆、規章最多 5 筆、本站功能最多 5 筆
TOP_FLOWS, TOP_RULES, TOP_FEATURES = 5, 5, 5

# 問題裡沒意義的字詞；拿掉之後剩下 1-3 個字 (例如「申請獎」→「獎」) 就當成關鍵字的一部分去找
FILLER = ("請問", "我要", "我想", "想要", "如何", "怎麼辦", "怎麼", "怎樣", "要怎", "哪裡", "在哪", "申請", "辦理",
          "可以", "需要", "什麼", "的", "了", "嗎", "呢", "吧", "要", "辦", "去", "找")


def core_keyword(question):
    """去掉「申請、怎麼、我想…」後剩下的短關鍵字；太長就回傳空字串 (交給一般比對)"""
    q = normalize(question)
    for w in FILLER:
        q = q.replace(w, "")
    return q if 1 <= len(q) <= 3 else ""


def normalize(text):
    return re.sub(r"[\s\W_]+", "", str(text or "").lower())


def bigrams(text):
    t = normalize(text)
    return {t[i:i + 2] for i in range(len(t) - 1)} - STOP_BIGRAMS


def fuzzy_in(kw, q):
    """kw 出現在 q 裡，或打錯一個字也算 (只對 3 個字以上的詞，避免「請假」「請家」這種兩字詞誤判太多)"""
    if kw in q:
        return True
    n = len(kw)
    if n < 3:
        return False
    for i in range(len(q) - n + 1):
        pairs = list(zip(kw, q[i:i + n]))
        # 對上的字至少要有 2 個不是「不、了、的…」這種虛字：「不修了」不能當成「不見了」打錯一個字
        if sum(a != b for a, b in pairs) <= 1 and sum(a == b and a not in WEAK_CHARS for a, b in pairs) >= 2:
            return True
    return False


WEAK_CHARS = set("不了的嗎呢吧啊我你他要是有在就也都很")


# 兩個字的詞打錯字時 fuzzy_in 不會比對 (太容易誤判)，常見的同音錯字直接改回來
TYPO_FIXES = {
    "休血": "休學", "宿社": "宿舍", "轉係": "轉系", "請家": "請假", "請價": "請假", "請駕": "請假",
    "獎學經": "獎學金", "學份": "學分", "選克": "選課", "畢頁": "畢業", "曠克": "曠課", "抵兔": "抵免",
    "重秀": "重修", "補秀": "補修", "成積": "成績", "證招": "證照", "操型": "操行", "門進": "門禁",
    # 12/13 補：展示會用到的項目常見同音錯字
    "停秀": "停修", "宿捨": "宿舍", "註策": "註冊", "住冊": "註冊", "貸欵": "貸款", "帶款": "貸款", "代款": "貸款",
    "學雜廢": "學雜費", "停車正": "停車證", "學生正": "學生證", "成績但": "成績單", "成績丹": "成績單",
    "兵疫": "兵役", "減兔": "減免", "實系": "實習", "時習": "實習", "專提": "專題",
    "圖書管": "圖書館", "抽煙": "抽菸", "吸煙": "吸菸", "香煙": "香菸", "電子煙": "電子菸", "教是": "教室", "置物貴": "置物櫃", "休學申情": "休學申請",
}


def fix_typos(text):
    for wrong, right in TYPO_FIXES.items():
        text = text.replace(wrong, right)
    return text


def expand_terms(question, synonyms):
    """問題中出現的情境詞 / 同義詞 → 正式名稱 list (保持順序、去重)。
    synonyms 的值可以是一個名稱，也可以是名稱 list (同一個說法對到好幾個地方)"""
    q = normalize(question)
    terms = []
    for hint, extra in INTENT_HINTS.items():
        if hint in q:
            terms.extend(extra)
    for user_kw, official in synonyms.items():
        kw = normalize(user_kw)
        if len(kw) >= 2 and fuzzy_in(kw, q):
            terms.extend(official if isinstance(official, (list, tuple)) else [official])
    # 只打了幾個字 (例如「申請獎」)：剩下的短關鍵字出現在哪些說法裡，就把那些全部列為可能
    core = core_keyword(question)
    if core:
        terms.append(core)
        for user_kw, official in synonyms.items():
            if core in normalize(user_kw):
                terms.extend(official if isinstance(official, (list, tuple)) else [official])
    return list(dict.fromkeys(t for t in terms if t))


def _steps_text(flow):
    steps = flow.get("steps_json") or []
    return " ".join(steps) if isinstance(steps, list) else str(steps)


def score_flow(flow, question, terms):
    name = normalize(flow.get("business_name"))
    category = normalize(flow.get("category_name"))
    steps = normalize(_steps_text(flow))
    docs = normalize(flow.get("required_docs"))
    q = normalize(question)
    score = 0
    for term in terms + ([q] if len(q) <= 6 else []):
        t = normalize(term)
        if not t:
            continue
        if t in name or (len(name) >= 2 and name in t):
            score += 50
        if t in category:
            score += 15
        if t in steps:
            score += 10
        if t in docs:
            score += 8
    overlap = bigrams(question) & bigrams(f"{flow.get('business_name')}{_steps_text(flow)}{flow.get('required_docs') or ''}")
    score += min(len(overlap), 10) * 4
    # 問題裡的詞直接出現在流程名稱 (例：「我要請假」的「請假」) 是很強的訊號
    score += min(len(bigrams(question) & bigrams(flow.get("business_name"))), 4) * 12
    return score


def score_rule(rule, question, terms):
    keyword = normalize(rule.get("keyword"))
    official = normalize(rule.get("official_term"))
    subcat = normalize(rule.get("subcategory"))
    content = normalize(rule.get("content"))
    q = normalize(question)
    score = 0
    for term in terms + [q]:
        t = normalize(term)
        if not t:
            continue
        if keyword and (keyword in t or t in keyword):
            score += 40
        if official and (official in t or t in official):
            score += 30
        if t in subcat:
            score += 15
        if len(t) <= 8 and t in content:
            score += 10
    overlap = bigrams(question) & bigrams(f"{rule.get('keyword')}{rule.get('subcategory')}{rule.get('content')}")
    score += min(len(overlap), 10) * 3
    # 問題裡的詞直接出現在規章名稱 (例：「休學要怎麼辦」→「休學與復學規定」)
    score += min(len(bigrams(question) & bigrams(f"{rule.get('keyword')}{rule.get('official_term')}")), 4) * 10
    return score


# 只打一兩個字 (「假」「獎學」) 也要找得到東西：名稱 / 內容「包含」這幾個字就算數，
# 全部都對不上時再退一步，看名稱裡有幾個字跟問題一樣，列出最接近的，不要只回「找不到」讓使用者自己找。
SHORT_QUERY_LEN = 4


def search_core(question):
    """拿掉「請問、怎麼、申請…」之後剩下的字；全部被拿掉 (例如只打「辦」) 就用原本的字"""
    q = normalize(question)
    core = q
    for w in FILLER:
        core = core.replace(w, "")
    return core or q


def _flow_text(f):
    return normalize(f.get("business_name")), normalize(f"{f.get('category_name') or ''}{_steps_text(f)}{f.get('required_docs') or ''}")


def _rule_text(r):
    return (normalize(f"{r.get('keyword') or ''}{r.get('official_term') or ''}{r.get('subcategory') or ''}"),
            normalize(f"{r.get('content') or ''}{r.get('doc_name') or ''}"))


def contains_bonus(title, body, core):
    """短關鍵字出現在名稱 → 一定列出且排前面；出現在內容 → 也列出"""
    if not core or len(core) > SHORT_QUERY_LEN:
        return 0
    if core in title:
        return MIN_SCORE + 30 - min(len(title), 20)  # 名稱越短越接近使用者要找的 (「請假」比「請假後補登」前面)
    if core in body:
        return MIN_SCORE
    return 0


def char_overlap(title, core):
    """名稱裡有幾個「問題裡的字」(最後一層備援用)"""
    return sum(1 for ch in set(core) if ch in title)


def is_internship_dorm(flow):
    """科系承辦的宿舍／住宿表單 (護理科實習醫院的宿舍申請)，不是學校宿舍"""
    name, category = str(flow.get("business_name") or ""), str(flow.get("category_name") or "")
    return bool(re.search(r"(科|系)$", category)) and ("宿舍" in name or "住宿" in name)


def retrieve(question, flows, rules, synonyms):
    """回傳 {terms, flows: [(score, flow)], rules: [(score, rule)], fallback}，皆已依分數排序並過濾。
    fallback=True 表示是「名稱有相同的字」找出來的最接近結果，不是很確定"""
    question = fix_typos(question)
    terms = expand_terms(question, synonyms)
    core = search_core(question)
    # 問題裡有情境詞 (例如「學校可以抽菸嗎」的「抽菸」)：規章內容提到這個詞的加分，句子長也不會被漏掉
    q_norm = normalize(question)
    hint_words = {w for k, v in INTENT_HINTS.items() if k in q_norm for w in [k, *v] if len(w) <= 4}
    def hint_bonus(r):
        content = normalize(r.get("content"))
        return 15 if any(w in content for w in hint_words) else 0
    scored_rules = sorted(((score_rule(r, question, terms) + contains_bonus(*_rule_text(r), core) + hint_bonus(r), r) for r in rules), key=lambda x: -x[0])
    scored_rules = [(s, r) for s, r in scored_rules if s >= MIN_SCORE]
    # 在找某一條規章 (打的字就是規章名稱的一段，例如「學生事務會議」) 時，本站功能不能只靠同義詞配進來：
    # 同義詞「會議 → 線上會議」會讓所有「XX會議」的規章都冒出「可以到本站線上會議辦理」
    if len(core) >= 4 and any(core in normalize(f"{r.get('keyword')}{r.get('official_term')}") for _, r in scored_rules if not r.get("feature")):
        scored_rules = [(s, r) for s, r in scored_rules if not r.get("feature") or score_rule(r, question, []) >= MIN_SCORE]
    # 規章與本站功能分開取，兩邊都盡量列出所有可能相關的
    scored_rules = ([x for x in scored_rules if not x[1].get("feature")][:TOP_RULES]
                    + [x for x in scored_rules if x[1].get("feature")][:TOP_FEATURES])
    matched_rule_ids = {r.get("id") for _, r in scored_rules}

    scored_flows = []
    for f in flows:
        s = score_flow(f, question, terms) + contains_bonus(*_flow_text(f), core)
        if f.get("related_kb_id") in matched_rule_ids:
            s += 30  # 命中的規章有對應的申辦流程
        if is_internship_dorm(f) and not any(k in question for k in ("實習", "醫院", "慈濟", "三軍", "新光", "恩主公", "雙和")):
            s -= 45  # 護理科實習醫院的宿舍表單：沒提到實習或醫院時，排在學校宿舍 (生輔組) 後面
        scored_flows.append((s, f))
    scored_flows = sorted(scored_flows, key=lambda x: -x[0])
    scored_flows = [(s, f) for s, f in scored_flows if s >= MIN_SCORE][:TOP_FLOWS]
    # 規章明顯更貼近 (例：「學生證不見了」→ 規章「補、換發學生證」96 分，流程只有「課程停修申請」30 分靠零星字詞對到)：
    # 只靠零星字詞的流程拿掉，回答才會先講那條規章，不會叫人去辦不相干的流程
    top_rule = max((s for s, r in scored_rules if not r.get("feature")), default=0)
    if scored_flows and top_rule >= STRONG_RULE and scored_flows[0][0] * 3 <= top_rule:
        scored_flows = [(s, f) for s, f in scored_flows if s >= WEAK_FLOW or f.get("related_kb_id") in matched_rule_ids]
    fallback = False
    if not scored_flows and not scored_rules and core and len(core) <= 3:
        # 最後一層 (只給 1～3 個字的短關鍵字)：名稱裡「每個字都有」就列出來，順序不用一樣。
        # 「停車」不能配到只有「停」的「停修」；長句子 (「學生證掉了怎麼辦」) 不走這層，
        # 改由呼叫端建議承辦處室，免得只因為都有「學生」兩個字就列出一堆不相關的
        need = len(set(core))
        near_flows = sorted(((char_overlap(_flow_text(f)[0], core), f) for f in flows), key=lambda x: -x[0])
        near_rules = sorted(((char_overlap(_rule_text(r)[0], core), r) for r in rules), key=lambda x: -x[0])
        scored_flows = [(n, f) for n, f in near_flows if n >= need][:TOP_FLOWS]
        scored_rules = [(n, r) for n, r in near_rules if n >= need][:TOP_RULES]
        fallback = bool(scored_flows or scored_rules)
    return {"terms": terms, "flows": scored_flows, "rules": scored_rules, "fallback": fallback}


def title_closeness(title, core):
    """關鍵字佔名稱的比例：「成績單」對「中文成績單」0.6、對「役期折抵-成績單」0.375；名稱裡沒有關鍵字回 0"""
    t = normalize(title)
    return len(core) / len(t) if core and t and core in t else 0


def keyword_sentence(content, question):
    """規章內容裡提到問題關鍵字的那一句 (以「。；」斷句)；問題太長或找不到回空字串"""
    q = normalize(fix_typos(question or ""))
    if not q or len(q) > 12 or not content:
        return ""
    keys = [w for k, v in INTENT_HINTS.items() if k in q for w in [k, *v] if len(w) <= 4] or [search_core(fix_typos(question)) or q]
    for sentence in re.split(r"(?<=[。；])", content):
        if any(k and k in normalize(sentence) for k in keys):
            text = sentence.strip()
            return text if len(text) <= 120 else text[:120] + "…"
    return ""


def rule_name(r):
    return str(r.get("official_term") or r.get("keyword") or "")


def common_run(a, b):
    """a、b 最長的連續相同字數"""
    best = 0
    for i in range(len(a)):
        for j in range(i + best + 1, len(a) + 1):
            if a[i:j] in b:
                best = j - i
            else:
                break
    return best


def local_answer(flows, rules, question=""):
    """沒有 Claude 時的回答：直接整理檢索結果"""
    if not flows and not rules:
        return "資料庫裡沒有找到相符的申辦流程。可以換個說法再問一次，或直接洽詢下方處室。"
    # 規章名稱比流程名稱更貼近打的字 (例如「成績單」→ 規章「中文成績單」比流程「役期折抵-成績單」貼近)：先講規章
    core = search_core(fix_typos(question)) if question else ""
    regs_only = [r for r in rules if not r.get("feature")]
    reg_close = title_closeness(regs_only[0].get("official_term") or regs_only[0].get("keyword") or "", core) if regs_only else 0
    # 只有規章名稱幾乎就是打的字 (佔一半以上) 才改成先講規章；「請假」對「學生請假辦法」不算，仍先講線上請假申請
    if flows and core and reg_close >= 0.5 and reg_close > title_closeness(flows[0].get("business_name") or "", core):
        lead = local_answer([], rules)
        lead = lead.replace("詳細內容請看下方。", "")
        return lead + "另外也可能和這些申辦有關：" + "、".join(f"「{f['business_name']}」" for f in flows[:3]) + "。詳細內容請看下方。"
    parts = []
    if len(flows) + len(rules) > 2:
        parts.append(f"找到 {len(flows) + len(rules)} 項可能相關的資訊。")
    if flows:
        main = flows[0]
        where = "，".join(str(x) for x in (main.get("office_location"), main.get("contact_phone")) if x)
        parts.append(f"你可能要辦理「{main['business_name']}」，由{main.get('category_name') or '承辦單位'}受理"
                     + (f"（{where}）。" if where else "。"))
        if main.get("deadline_week_info"):
            parts.append(f"受理期間：{str(main['deadline_week_info']).rstrip('。')}。")
        if len(flows) > 1:
            parts.append("另外也可能和這些有關：" + "、".join(f"「{f['business_name']}」" for f in flows[1:]) + "。")
    regs = [r for r in rules if not r.get("feature")]
    features = [r for r in rules if r.get("feature")]
    if not flows and regs:
        # 沒有對應的申辦流程時，直接把最相關的規定講出來；前三條裡名稱跟問題連續相同 4 個字以上、而且比第一條長的先講
        # (「休學證明書要多久」→「修業、休學證明書」，不是「休學與復學規定」)
        qn = normalize(fix_typos(question)) if question else ""
        best = max(regs[:3], key=lambda r: common_run(qn, normalize(rule_name(r))))
        if common_run(qn, normalize(rule_name(best))) >= 4 and \
                common_run(qn, normalize(rule_name(best))) > common_run(qn, normalize(rule_name(regs[0]))):
            regs = [best] + [r for r in regs if r is not best]
        main = regs[0]
        content = str(main.get("content") or "")
        title = main.get("official_term") or main.get("keyword") or ""
        # 規章內容有提到問的那個詞 (例如「抽菸」→「考試作弊、抽菸喝酒記大過」)，就引用那一句，不是一律引用開頭
        hit = keyword_sentence(content, question)
        body = hit or f"{content[:150]}{'…' if len(content) > 150 else ''}"
        # 內容本身已經是「「就學貸款」由學務處負責…」這種完整句子時，不要再加「相關規定是「就學貸款」：」重複一次
        head = "" if f"「{title}」" in content[:len(title) + 4] else f"相關規定是「{title}」："
        source = "" if main.get("doc_name") in (None, "", title) else f"（出處《{main.get('doc_name')}》）"
        parts.append(f"{head}{body}{source}")
        # 其他規章也有提到這個詞的，各補一句 (最多 2 條)
        for r in regs[1:3]:
            other = keyword_sentence(str(r.get("content") or ""), question)
            if other:
                parts.append(f"另外「{r.get('official_term') or r.get('keyword')}」：{other}")
    elif regs:
        parts.append(f"相關規定可參考《{regs[0].get('doc_name')}》。")
    said = "".join(parts)
    features = [f for f in features if f"「{f['official_term']}」" not in said]  # 規章內容已經提過的功能不再講一次
    if features:
        names = "、".join(f"「{f['official_term']}」" for f in features)
        parts.append(f"也可以直接到本站的{names}辦理或查看。" if (flows or regs) else
                     f"可以直接到本站的{names}：{features[0].get('content')}")
    if flows:
        parts.append("詳細步驟與要準備的文件請看下方。")
    elif "請點下方" not in "".join(parts):  # 規章內容已經說了「請點下方「原文」」就不再重複
        parts.append("詳細內容請看下方。")
    return "".join(parts)


# ---------- 相關期限：問到的事情在「重要期限」或校曆裡有還沒過的日期，就一起列出來 ----------
# 例：「就學貸款」→ 115-2 就學貸款申請、學雜費減免收件 2/1～2/23；查到就知道什麼時候要辦，不用再去翻行事曆
DATE_GENERIC = {"申請", "辦理", "截止", "收件", "行事曆", "期限", "日期", "時間", "學期", "開始", "結束", "規定", "辦法"}
TOP_DATES = 3


def date_keys(question, terms):
    """拿來比對期限標題的詞：問題本身 (去掉「怎麼、申請…」) 與擴充後的正式名稱"""
    q = normalize(fix_typos(question))
    for w in FILLER:
        q = q.replace(w, "")
    keys = {q} | {normalize(t) for t in terms}
    return {k for k in keys if len(k) >= 2 and k not in DATE_GENERIC}


def match_dates(question, terms, items, today):
    """items：[{title, start_date, end_date, ...}]，日期為 YYYY-MM-DD；回傳還沒結束、標題含關鍵字的，依截止日排序"""
    keys = date_keys(question, terms)
    if not keys:
        return []
    today_s = today.isoformat()
    seen, found = set(), []
    for it in items:
        title = str(it.get("title") or "")
        end = str(it.get("end_date") or it.get("start_date") or "")[:10]
        if not title or not end or end < today_s or title in seen:
            continue
        t = normalize(title)
        if any(k in t for k in keys):
            seen.add(title)
            found.append(it)
    found.sort(key=lambda it: str(it.get("end_date") or it.get("start_date")))
    return found[:TOP_DATES]


def date_status(start, end, today):
    """尚未開放 / 進行中 / 今天截止 (跟首頁「重要期限」同一套說法)"""
    from datetime import date
    s, e = date.fromisoformat(start[:10]), date.fromisoformat(end[:10])
    if today < s:
        return f"尚未開放，{(s - today).days} 天後開始"
    left = (e - today).days
    return "今天截止" if left == 0 else f"進行中，剩 {left} 天"


def date_sentence(dates, today):
    def md(d):
        return f"{int(d[5:7])}/{int(d[8:10])}"
    parts = []
    for it in dates:
        start, end = str(it.get("start_date") or it["end_date"])[:10], str(it["end_date"])[:10]
        span = md(end) if start == end else f"{md(start)}～{md(end)}"
        parts.append(f"「{it['title']}」{span}（{date_status(start, end, today)}）")
    return "📅 近期相關期限：" + "；".join(parts) + "。"
