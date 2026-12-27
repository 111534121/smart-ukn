"""獎學金比對分「確定符合／要確認／不符合」：老師人數、學生搜尋、信件用同一套"""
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
    assert status("A") == {1: "確定符合", 2: "不符合"}
    assert status("B") == {1: "要確認", 2: "不符合"}  # 沒有成績紀錄
    assert status("C") == {1: "不符合", 2: "要確認"}  # 沒登記身分別
    assert status("D") == {1: "不符合", 2: "不符合"}
    assert status("E") == {1: "不符合", 2: "確定符合"}


@pytest.mark.parametrize("kids,text", [
    ("AE", "你的導師班有 2 位學生確定符合至少一項獎學金。"),
    ("ACDE", "你的導師班有 2 位學生確定符合至少一項獎學金，另外 1 位要先確認身分。"),
    ("ABD", "你的導師班有 1 位學生確定符合至少一項獎學金，另外 1 位要先確認成績。"),
    ("ABCDE", "你的導師班有 2 位學生確定符合至少一項獎學金，另外 2 位要先確認身分或成績。"),
])
def test_teacher_count_is_live(client, world, kids, text):
    world[:] = list(kids)
    assert first(client) == text


def test_student_search_never_says_identity_scholarship_can_be_applied(client, login):
    login("student1")
    card = client.post("/api/assistant/ask", json={"question": "獎學金"}).get_json()["card"]
    assert "可以申請" not in card["first"]
    assert any(x.endswith("身分才能申請") for x in card["lines"])


def test_search_counts_match_listed_lines_and_privacy_last(client, login):
    """12/27：第一行的件數 = 下面列出的項目數 (+「其餘 N 項」)；隱私說明放最後一行"""
    import re
    for user in ("student1", "S112004", "S112005"):
        login(user)
        card = client.post("/api/assistant/ask", json={"question": "獎學金"}).get_json()["card"]
        nums = {k: int(v) for v, k in re.findall(r"(\d+) 項(確定符合|要先確認|差一點)", card["first"])}
        ident = re.search(r"另外 (\d+) 項要符合特定身分", card["first"])
        tags = {"確定符合": "〔符合〕", "要先確認": "〔待確認〕", "差一點": "〔差一點〕"}
        rest = re.search(r"其餘 (\d+) 項", "".join(card["lines"]))
        listed = {k: sum(x.startswith(tag) for x in card["lines"]) for k, tag in tags.items()}
        missing = sum(nums.get(k, 0) - listed[k] for k in tags)
        assert missing == (int(rest.group(1)) if rest else 0), (user, card["first"], card["lines"])
        # 12/27：清寒助學金的家庭所得等條件比照身分別，也列在〔看身分〕
        idents = [x for x in card["lines"] if x.startswith("〔看身分〕") and not x.startswith("〔看身分〕的項目")]
        if ident:
            assert len(idents) == int(ident.group(1))
            assert card["lines"][-1].startswith("〔看身分〕的項目為了保護隱私")
