"""智慧搜尋回答卡 (12/19 交辦二)：問題類型、登入／沒登入、跨身分、個人資料、自動完成、常見搜尋、👍👎、後台"""
from datetime import date, timedelta

import pytest

import assistant
from assistant import answer_card, search_stats

STUDENT, PARENT, TEACHER, STAFF, ADMIN = "S112001", "parent1", "teacher1", "staff_admin", "admin"


@pytest.fixture(autouse=True)
def _fresh():
    search_stats.clear_cache()
    yield
    search_stats.clear_cache()


def login(client, user):
    if user:
        assert client.post("/api/auth/login", json={"username": user, "password": "123456"}).status_code == 200
    return client


def ask(client, q, user=None):
    login(client, user)
    res = client.post("/api/assistant/ask", json={"question": q})
    assert res.status_code == 200, res.get_json()
    return res.get_json()["card"]


# ---------- 問題類型 ----------
@pytest.mark.parametrize("q,expected", [
    ("我的假單進度", "status"), ("學貸沒交會怎樣", "consequence"), ("學生證掉了怎麼辦", "trouble"),
    ("實習志願送出後可以改嗎", "change"), ("獎學金資格", "eligibility"), ("病假和事假差別", "compare"),
    ("學貸什麼時候截止", "when"), ("圖書館開到幾點", "hours"), ("學分費多少", "amount"), ("請假要準備什麼", "prepare"),
    ("休學申請書", "form"), ("請假找誰", "who"), ("資管科辦公室在哪", "where"), ("緩徵是什麼", "what"),
    ("請假可以事後補嗎", "yesno"), ("請假怎麼辦", "how"),
])
def test_classify(q, expected):
    assert answer_card.classify(q)[0] == expected


# 12/24 修正：換、超過、還是、可以申請幾… 不再誤判，並補口語說法 (試算表 A～G 欄、第 71～74 列)
@pytest.mark.parametrize("q,expected", [
    ("交換學生怎麼申請", "how"), ("請假還是要附證明嗎", "yesno"), ("請假超過 3 天要準備什麼", "prepare"),
    ("暑修可以申請幾學分", "amount"), ("重修還是補修", "compare"), ("畢業門檻是啥", "what"), ("學生證被我弄丟了", "trouble"),
    ("獎學金哪時候要交", "when"), ("就貸要跑哪一間", "where"), ("曠課太多有什麼後果", "consequence"),
    ("請病假需要哪些東西", "prepare"),
    # 相近的說法
    ("可以換班嗎", "change"), ("實習單位可以更換嗎", "change"), ("請假超過會怎麼處理", "consequence"),
    ("報名截止是啥時候", "when"), ("休學還是退學比較好", "compare"), ("我可以申請多少獎學金", "amount"),
    ("我可以申請哪些獎學金", "eligibility"), ("請假還是要請假單嗎", "yesno"),
])
def test_classify_1224(q, expected):
    assert answer_card.classify(q)[0] == expected


def test_classify_1224_words_that_must_not_count():
    assert "change" not in answer_card.classify("交換學生怎麼申請")
    assert "compare" not in answer_card.classify("請假還是要附證明嗎")
    assert "consequence" not in answer_card.classify("請假超過 3 天要準備什麼")
    assert "eligibility" not in answer_card.classify("暑修可以申請幾學分")
    assert "what" not in answer_card.classify("開學是啥時候")
    assert answer_card.core_words("交換學生怎麼申請") == "交換學生"


def test_classify_does_not_mix_up_similar_words():
    assert "where" not in answer_card.classify("差在哪")
    assert "change" not in answer_card.classify("改善計畫")
    assert answer_card.classify("獎學金") == []


# 每個類型登入、沒登入都要有一句直接的回答，不能是空白、也不能出現 AI 字樣
@pytest.mark.parametrize("user", [None, STUDENT])
@pytest.mark.parametrize("q", [
    "我的假單進度", "請假超過期限會怎樣", "假單被退件怎麼辦", "實習志願送出後可以改嗎", "獎學金資格", "就學貸款和減免差別",
    "獎學金什麼時候截止", "註冊組開放時間", "請假一次最多幾天", "請假要準備什麼", "請假表單下載", "請假找誰",
    "資管科辦公室在哪", "就學貸款是什麼", "請假可以事後補嗎", "請假怎麼申請"])
def test_every_type_answers_first(client, user, q):
    card = ask(client, q, user)
    assert card["first"].strip() and len(card["first"]) <= 160
    assert "AI" not in str(card) and "None" not in card["first"]
    assert len(card["followups"]) <= 5
    for f in card["followups"]:
        assert f["label"] and f["card"]["first"].strip()


def test_answer_card_comes_with_disclaimer(client):
    data = client.post("/api/assistant/ask", json={"question": "獎學金"}).get_json()
    assert data["disclaimer"] == "搜尋結果整理自學校公告與規章，實際規定以各處室最新公告為準。"


# ---------- 試算表的例子 ----------
def test_scholarship_only_topic_is_personal_when_logged_in(client):
    card = ask(client, "獎學金", STUDENT)
    assert card.get("groups")
    if card["first"].startswith("依成績暫無符合項目"):  # 12/28：0 項符合改說法，按鈕帶去獎助學金頁
        assert card["first"] == "依成績暫無符合項目，身分條件請到獎助學金頁確認"
        assert [a["url"] for a in card["actions"]] == ["/#scholarship"]
    else:
        assert card["first"].startswith("依你的成績：") and "項符合" in card["first"]


def test_leave_backfill_uses_the_real_limit(client):
    import app
    card = ask(client, "請假可以事後補嗎", STUDENT)
    assert card["first"].startswith("可以") and f"{app.LEAVE_BACKFILL_DAYS} 日內" in card["first"]


def test_internship_can_change(client):
    assert "可以" in ask(client, "實習志願送出後可以改嗎", STUDENT)["first"]


def _with_flows(monkeypatch, *flows):
    """正式資料庫有、示範資料沒有的流程：照正式資料的欄位格式補進來"""
    blank = {"category_id": 1, "required_docs": "", "office_hours": "", "contact_phone": "", "form_download_url": "",
             "system_url": "", "deadline_week_info": "", "related_kb_id": None, "audience": "學生"}
    rows = assistant.deps.load_checklists() + [{**blank, "item_id": 9000 + i, **f} for i, f in enumerate(flows)]
    monkeypatch.setattr(assistant.deps, "load_checklists", lambda: rows)


def test_student_card_lost(client, monkeypatch):
    _with_flows(monkeypatch, {"business_name": "學生證補發申請", "category_name": "註冊組", "office_location": "行政大樓 2 樓 教務處 (註冊組)",
                              "required_docs": "申請書、二吋照片一張", "steps_json": ["填學生證補發申請書", "繳費", "二週後領取"]})
    card = ask(client, "學生證掉了怎麼辦")
    assert "註冊組" in card["first"] + str(card["contact"])
    assert "停修" not in str(card)


def test_link_only_topic_is_honest(client, monkeypatch):
    _with_flows(monkeypatch, {"business_name": "兵役業務作業程序", "category_name": "軍訓室", "office_location": "學務處軍訓室",
                              "steps_json": ["參閱官網公告"], "form_download_url": "https://www.ukn.edu.tw/p/412-1000-1.php"})
    card = ask(client, "兵役緩徵怎麼辦")
    assert card["type"] == "link_only" and "還沒整理" in card["first"]
    assert any(answer_card.is_ukn(a["url"]) for a in card["actions"])


# ---------- 8 題跨身分 (試算表第 62～69 列) ----------
def test_cross_visitor_scholarship_ends_with_login_hint(client):
    card = ask(client, "我可以申請哪些獎學金")
    text = card["first"] + "".join(card["lines"])
    assert "登入後系統會幫你比對" in text and "依你的成績" not in text


def test_cross_visitor_own_progress_needs_login(client):
    card = ask(client, "我的實習志願審核到哪了")
    assert "需要登入" in card["first"]
    assert any(a.get("kind") == "login" for a in card["actions"])


def test_cross_visitor_leave(client):
    card = ask(client, "請假怎麼申請")
    assert "在校生" in card["first"] and "登入" in card["first"] + "".join(card["lines"])


def test_cross_visitor_place_is_public(client):
    card = ask(client, "資管科辦公室在哪")
    assert "登入" not in card["first"] and card["type"] == "where"


def test_cross_teacher_leave_counts(client):
    card = ask(client, "請假", TEACHER)
    assert "導師班" in card["first"] and "簽核" in card["first"]


def test_cross_teacher_scholarship_count_only(client):
    card = ask(client, "獎學金", TEACHER)
    assert card["first"].startswith("你的導師班有 ") and "位學生確定符合至少一項獎學金" in card["first"]
    assert "王小明" not in str(card)


def test_cross_teacher_other_class_student_is_blocked(client):
    card = ask(client, "陳大華的成績", TEACHER)
    assert card["first"] == "這位學生不在你的導師班，看不到他的資料。"


def test_cross_parent_internship(client):
    card = ask(client, "實習", PARENT)
    assert card["first"] == "目前沒有要你簽名的實習文件。"  # 示範資料沒有待簽的


@pytest.mark.parametrize("user", [None, STUDENT, PARENT, STAFF])
def test_nobody_gets_another_students_data(client, user):
    card = ask(client, "陳大華的成績", user)
    assert card["type"] == "privacy" or "成績" not in card["first"] or "只能看" in card["first"]


def test_visitor_never_triggers_personal_apis(client, monkeypatch):
    called = []
    monkeypatch.setattr(assistant.deps, "internal_get", lambda p: called.append(p))
    for q in ("我的假單進度", "我還差幾學分", "請假", "實習志願"):
        ask(client, q)
    assert not [p for p in called if "leave-requests" in p or "graduation" in p or "/my" in p]


# ---------- 自動完成 ----------
def test_suggest(client):
    assert client.get("/api/assistant/suggest?q=").get_json()["data"] == []
    got = client.get("/api/assistant/suggest?q=請假").get_json()["data"]
    assert got[0] == "請假" and 1 < len(got) <= 6 and len(set(got)) == len(got)
    assert client.get("/api/assistant/suggest?q=" + "長" * 201).status_code == 400


# ---------- 常見搜尋 ----------
def labels(client):
    return [p["label"] for p in client.get("/api/assistant/popular").get_json()["data"]]


def test_popular_defaults_per_group(client):
    assert labels(client) == ["校園地圖", "預約參觀", "交通"]
    login(client, STUDENT)
    assert labels(client) == ["獎學金", "請假", "實習志願", "推薦選課", "畢業學分", "找老師"]


def test_every_default_button_has_an_answer(client):
    for user, group in ((None, "visitor"), (STUDENT, "student"), (TEACHER, "teacher")):
        login(client, user)
        for q in search_stats.DEFAULTS[group]:
            assert ask(client, q)["type"] != "no_topic", (group, q)


def test_popular_needs_three_and_30_days(client):
    card = {"topic": "tuition", "type": "when", "asked": "when"}
    today = date.today()
    for _ in range(2):
        search_stats.record_search(card, "student", today)
    assert "學雜費" not in str(search_stats.compute_popular("student")[0])
    n = len(search_stats.compute_popular("student"))
    search_stats.record_search(card, "student", today)
    top = search_stats.compute_popular("student")
    assert top[0]["key"] == "tuition|when" and len(top) == n == 6
    assert search_stats.compute_popular("visitor")[0]["key"] != "tuition|when"  # 身分分開算
    assert search_stats.compute_popular("student", today + timedelta(days=31))[0]["key"] == ""


def test_counts_store_no_text_or_person(client):
    from campus.common import store
    login(client, STUDENT)
    for q in ("獎學金", "我的假單進度", "王小明的成績", "S112001", "阿薩布魯"):
        ask(client, q)
    raw = str(store.section("search_card_stats", dict))
    assert "scholarship|" in raw
    for bad in ("S112001", "王小明", "阿薩布魯", "獎學金", "status"):
        assert bad not in raw


def test_same_topic_different_wording_counts_once_per_key(client):
    from campus.common import store
    ask(client, "獎學金")
    ask(client, "獎學金有哪些")
    day = store.section("search_card_stats", dict)["counts"][date.today().isoformat()]["visitor"]
    assert len(day) == 1 and list(day.values()) == [2]


# ---------- 👍👎 與後台 ----------
def test_feedback_validation_and_admin_list(client):
    url = "/api/assistant/card-feedback"
    assert client.post(url, json={"topic": "leave", "type": "how", "vote": "down"}).status_code == 200
    for bad in ({"topic": "x", "type": "how", "vote": "up"}, {"topic": "leave", "type": "x", "vote": "up"},
                {"topic": "leave", "type": "how", "vote": "meh"}, {}):
        assert client.post(url, json=bad).status_code == 400
    login(client, ADMIN)
    rows = client.get("/api/admin/search-card/feedback").get_json()["data"]
    assert rows[0]["topic"] == "請假" and (rows[0]["up"], rows[0]["down"]) == (0, 1)


@pytest.mark.parametrize("user,code", [(None, 401), (STUDENT, 403), (PARENT, 403), (TEACHER, 403), (STAFF, 403), (ADMIN, 200)])
def test_admin_only(client, user, code):
    login(client, user)
    assert client.get("/api/admin/search-card/feedback").status_code == code
    assert client.get("/api/admin/search-card/popular").status_code == code
    assert client.put("/api/admin/search-card/popular", json={"group": "student", "pinned": [], "hidden": []}).status_code == code


def test_admin_pin_hide_and_undo(client):
    login(client, ADMIN)
    url = "/api/admin/search-card/popular"
    put = lambda **kw: client.put(url, json={"group": "visitor", "pinned": [], "hidden": [], **kw})
    res = put(pinned=["scholarship|only_topic"], hidden=["default|交通"])
    assert res.status_code == 200
    visitor = next(g for g in res.get_json()["data"]["groups"] if g["group"] == "visitor")
    assert [b["label"] for b in visitor["buttons"]] == ["獎學金", "校園地圖", "預約參觀"]
    client.post("/api/auth/logout")
    assert labels(client) == ["獎學金", "校園地圖", "預約參觀"]
    login(client, ADMIN)
    assert put().status_code == 200
    assert put(pinned=["亂寫"]).status_code == 400
    assert put(pinned=["leave|how"] * 7).status_code == 400
    assert put(hidden=["default|沒有這個"]).status_code == 400
    assert client.put(url, json={"group": "x"}).status_code == 400
    client.post("/api/auth/logout")
    assert labels(client) == ["校園地圖", "預約參觀", "交通"]


def test_parent_is_told_when_a_consent_form_waits(client, monkeypatch):
    real = assistant.deps.internal_get
    rows = {"status": "success", "data": [{"can_review": True, "business_name": "校外實習家長同意書"}]}
    monkeypatch.setattr(assistant.deps, "internal_get", lambda p: rows if p == "/api/applications/review" else real(p))
    assert ask(client, "實習", PARENT)["first"] == "孩子的實習同意書等你線上簽名。"


def test_unrelated_topics_are_not_suggested(client):
    """只有一個字一樣不算接近：學生證查不到時不要建議「學雜費減免」"""
    card = ask(client, "學生證掉了怎麼辦")
    assert "學雜費" not in card["first"] and "畢業學分" not in card["first"]


# ---------- 12/20：忘記密碼、有找到結果就不說沒有資料 ----------
@pytest.mark.parametrize("user", [None, STUDENT])
@pytest.mark.parametrize("q", ["忘記密碼", "忘記密碼怎麼辦", "我忘了密碼", "登不進去"])
def test_forgot_password_has_a_direct_answer(client, user, q):
    card = ask(client, q, user)
    assert card["first"].startswith("目前是示範系統，請用示範帳號登入") and "資訊組" in card["lines"][0]
    assert card["actions"][0]["url"] == "/login"


def test_card_points_to_results_below_instead_of_saying_no_data(monkeypatch):
    """字面對不上 (停車證 → 汽機車停車) 但下面有列結果時，列出那幾項；學期「115-1」不能被當成編號砍掉"""
    flows = [(116, {"business_name": "115-1 汽機車停車線上申請（新會員）"}), (90, {"business_name": "3-汽機車停車申請異動單"})]
    monkeypatch.setattr(answer_card, "_all_flows", lambda deps: [f for _, f in flows])
    ctx = answer_card.Ctx(None, None, {"flows": flows, "rules": [], "terms": []})
    card = answer_card.build_card("停車證怎麼辦", ctx)
    assert [x["label"] for x in card["suggest"]] == ["115-1 汽機車停車線上申請（新會員）", "汽機車停車申請異動單"]
    assert card["first"].startswith("我不太確定你要查什麼，你可能想知道：") and "沒有這項資料" not in card["first"]


def test_student_loan_who_and_flow_follow_verified_info(client):
    """12/22 學務處查證：承辦課外組分機 422；台北富邦線上申請 → 對保 → 對保單繳回課外組改繳費單"""
    who = ask(client, "就學貸款找誰", STUDENT)
    assert "課外活動組" in who["first"] and "分機 422" in who["first"]
    how = ask(client, "就學貸款怎麼申請", STUDENT)
    assert how["first"].startswith("共 4 步") and "台北富邦" in how["first"] and "改繳費單" in how["first"]
    assert any("會計室只負責繳費單" in x for x in how["lines"])


def test_counseling_center_location_and_phone(client):
    card = ask(client, "學生輔導中心在哪", STUDENT)
    assert "行政大樓 1 樓" in card["first"] and "學務處" not in card["first"]
