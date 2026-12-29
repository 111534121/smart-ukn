"""獎學金比對分「確定符合／要確認／不符合」：老師人數、學生搜尋、信件用同一套"""
import re

import pytest

import app as app_module

SCHS = [{"id": 1, "name": "成績獎學金", "min_avg": 80, "no_fail_required": 1, "deadline": None},
        {"id": 2, "name": "身分助學金", "identity_required": "低收入戶", "deadline": None},
        {"id": 3, "name": "過期獎學金", "deadline": "2020-01-01"}]
# 學號: (前一學期學業平均, 身分別, 有沒有成績紀錄)；12/27 起比百分制學業平均，不比 GPA
KIDS = {"A": (85, "原住民", True), "B": (85, "原住民", False), "C": (60, "", True), "D": (60, "原住民", True), "E": (60, "低收入戶", True)}


@pytest.fixture()
def world(monkeypatch):
    monkeypatch.setattr(app_module, "load_scholarships", lambda: [dict(s) for s in SCHS])
    monkeypatch.setattr(app_module, "load_scholarship_profile", lambda sid, today: {
        "student_id": sid, "grade_level": 4, "conduct_score": 80.0, "identity_type": KIDS[sid][1] or None,
        "term_stats": {"term": "114-2", "avg": KIDS[sid][0], "credits": 18, "fails": 0, "demerits": 0} if KIDS[sid][2]
        else {"term": None, "avg": None, "credits": None, "fails": None, "demerits": None}})
    monkeypatch.setattr(app_module, "latest_semester_fails", lambda sid: ("114-2", 0) if KIDS[sid][2] else (None, 0))
    kids = list(KIDS)
    monkeypatch.setattr(app_module, "_get_class_student_ids", lambda cls: kids)
    return kids


def first(client):
    with client.session_transaction() as s:
        s.update(user_id=9, username="teacher1", role="老師", full_name="老師", advised_class="資管五忠")
    return client.post("/api/assistant/ask", json={"question": "獎學金"}).get_json()["card"]["first"]


def test_status_of_each_student(world):
    status = lambda sid: {i: r["status"] for i, r in app_module.scholarship_match_for(sid).items() if i != 3}  # noqa: E731
    # 12/29 個資：身分別一律不讀 (KIDS 的身分別不影響結果)，身分助學金全部「要確認」，學生自己勾選才算符合
    assert status("A") == {1: "確定符合", 2: "要確認"}
    assert status("B") == {1: "要確認", 2: "要確認"}  # 沒有成績紀錄
    assert status("C") == {1: "不符合", 2: "要確認"}
    assert status("D") == {1: "不符合", 2: "要確認"}
    assert status("E") == {1: "不符合", 2: "要確認"}


@pytest.mark.parametrize("kids,text", [
    ("AE", "你的導師班有 1 位學生確定符合至少一項獎學金，另外 1 位要先確認身分。"),
    ("ACDE", "你的導師班有 1 位學生確定符合至少一項獎學金，另外 3 位要先確認身分。"),
    ("ABD", "你的導師班有 1 位學生確定符合至少一項獎學金，另外 2 位要先確認身分。"),
    ("ABCDE", "你的導師班有 1 位學生確定符合至少一項獎學金，另外 4 位要先確認身分。"),
])
def test_teacher_count_is_live(client, world, kids, text):
    world[:] = list(kids)
    assert first(client) == text


def ask(client):
    return client.post("/api/assistant/ask", json={"question": "獎學金"}).get_json()["card"]


def test_student_search_never_says_identity_scholarship_can_be_applied(client, login):
    login("student1")
    card = ask(client)
    assert "可以申請" not in card["first"]
    ident = next(g for g in card["groups"] if g["key"] == "ident")
    # 看身分那組只列名稱，用頓號連在同一行；不寫符不符合、也不寫是哪種身分
    assert ident["names"] and not any(w in "".join(ident["names"]) for w in ("符合", "低收入", "原住民身分"))
    assert card["lines"][-2] == "〔看身分〕" + "、".join(ident["names"])
    # 每個名稱都連到「獎助學金」頁的那一項
    assert [x["name"] for x in ident["links"]] == ident["names"]
    assert all(re.fullmatch(r"/#scholarship-\d+", x["url"]) for x in ident["links"])


@pytest.mark.parametrize("user", ["student1", "student2", "S112004", "S112005", "parent1"])
def test_search_counts_match_groups_and_privacy_last(client, login, user):
    """12/27 精簡版：第一行四個數字 = 四組項數 = 下面列出的項目；符合、差一點預設展開，待確認、看身分預設收起；
    每項一行 (簡稱：還差什麼) 都有「去申請」；隱私說明放最後一行；跟「獎助學金」頁同一份比對結果"""
    import re
    login(user)
    card = ask(client)
    groups = {g["title"]: g for g in card["groups"]}
    if card["first"] == "依成績暫無符合項目，身分條件請到獎助學金頁確認":
        # 12/28：0 項符合只改說法 (第一行不列數字)，其餘分組照舊；按鈕帶去獎助學金頁
        assert "符合" not in groups and [a["url"] for a in card["actions"]] == ["/#scholarship"]
        nums = {t: (groups[t]["count"] if t in groups else 0) for t in ("符合", "差一點", "待確認", "看身分")}
    else:
        nums = {k: int(v) for v, k in re.findall(r"(\d+) 項(符合|差一點|待確認|看身分)", card["first"])}
    assert list(nums) == ["符合", "差一點", "待確認", "看身分"], card["first"]
    for title, n in nums.items():
        g = groups.get(title)
        assert (g["count"] if g else 0) == n
        if g:
            listed = len(g["names"]) if g["key"] == "ident" else len(g["items"])
            assert listed == n and g["open"] == (g["key"] in ("ok", "near"))
            for x in g.get("items", []):
                assert x["apply"]["label"] == "去申請" and re.match(r"^(https?://|/)", x["apply"]["url"])
                assert "\n" not in x["why"] and len(x["name"]) <= 8 and len(x["why"]) <= 12 and x["full"]
    assert sum(not x.startswith("〔看身分〕") for x in card["lines"][:-1]) == nums["符合"] + nums["差一點"] + nums["待確認"]
    if nums["看身分"]:
        last = card["lines"][-1]
        assert groups["看身分"]["note"] == last and ("個資" in last or "學生本人看得到" in last)
    match = client.get("/api/scholarships/match").get_json()
    # 12/29：跟獎助學金頁同一套 —— 看身分 = 要確認裡身分條件還沒勾的；待確認 = 要確認裡其他的
    ident = lambda r: any(c.get("identity") for c in r["self_checks"])  # noqa: E731
    assert nums["符合"] == len(match["eligible"])
    assert nums["待確認"] == len([r for r in match["confirm"] if not ident(r)])
    assert nums["看身分"] == len([r for r in match["confirm"] if ident(r)] or match.get("identity_hidden", []))
