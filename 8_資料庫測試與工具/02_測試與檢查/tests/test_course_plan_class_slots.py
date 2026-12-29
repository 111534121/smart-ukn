"""12/22 選課頁帶入班級課表、時段分三種：
- 可以被推薦覆蓋：自習／班週會／教師諮詢時間／證照輔導
- 固定、不能排：校部週會、社團活動、已經有的正式課程
- 完全空堂：照常可以排
"""
from campus import courses_ext as ce

SELF = "自習/班週會/教師諮詢時間/證照輔導"
CLASS = [
    {"weekday": 1, "period_start": 3, "period_end": 8, "course_name": SELF, "classroom": "C4110"},
    {"weekday": 3, "period_start": 1, "period_end": 4, "course_name": SELF, "classroom": "C4070"},
    {"weekday": 3, "period_start": 5, "period_end": 6, "course_name": "校部週會", "classroom": "C4110"},
    {"weekday": 3, "period_start": 7, "period_end": 8, "course_name": "社團活動", "classroom": "C4110"},
    {"weekday": 2, "period_start": 1, "period_end": 2, "course_name": "投資管理", "classroom": "C4110"},
    {"weekday": 6, "period_start": 1, "period_end": 1, "course_name": "實務專題", "classroom": "C2060"},
    {"weekday": 6, "period_start": 1, "period_end": 1, "course_name": "實務專題", "classroom": "C2060"},
]


def test_slot_kind():
    assert ce.slot_kind(SELF) == "flexible"
    assert ce.slot_kind("班週會") == "flexible" and ce.slot_kind("證照輔導") == "flexible"
    assert ce.slot_kind("教師諮詢時間") == "flexible"
    assert ce.slot_kind("校部週會") == "event" and ce.slot_kind("社團活動") == "event"
    assert ce.slot_kind("實務專題") == "course" and ce.slot_kind("投資管理") == "course"


def test_offerings_bring_whole_class_schedule(client, login, monkeypatch):
    from campus.common import deps
    monkeypatch.setattr(deps, "fixed_schedule", lambda sid: CLASS)
    assert client.get("/api/campus/course-plan/offerings").get_json()["class_schedule"] == []  # 未登入沒有
    login("student1")
    rows = client.get("/api/campus/course-plan/offerings").get_json()["class_schedule"]
    kinds = {(r["weekday"], r["period_start"]): r["kind"] for r in rows}
    assert kinds == {(1, 3): "flexible", (2, 1): "course", (3, 1): "flexible", (3, 5): "event", (3, 7): "event", (6, 1): "course"}
    assert len(rows) == 6  # 實務專題重複的列只留一筆


def test_clash_rules(client, login, monkeypatch):
    from campus.common import deps
    monkeypatch.setattr(deps, "fixed_schedule", lambda sid: CLASS)
    login("student1")
    off = {o["offering_id"]: o for o in client.get("/api/campus/course-plan/offerings").get_json()["data"]}
    assert off["CS102-A"]["blocked"] is None                                  # 週一 3-5 節：自習 → 可以排
    assert off["EN102-B"]["blocked"] is None                                  # 週三 3-4 節：自習 → 可以排
    assert off["EN102-A"]["blocked"] == "跟本學期的「投資管理」（週二 第 1-2 節）衝堂"  # 正式課程要擋
    empty = {"weekday": 3, "period_start": 9, "period_end": 9, "course_name": "測試選修"}  # 週三 9 節：空堂
    assert ce.fixed_clash(empty, [r for r in CLASS if ce.slot_kind(r["course_name"]) != "flexible"]) is None
    chk = client.post("/api/campus/course-plan/check", json={"offering_ids": ["CS102-A"]}).get_json()
    assert not [i for i in chk["issues"] if i["type"] == "fixed_conflict"]


def test_school_events_block(monkeypatch):
    o = {"weekday": 3, "period_start": 5, "period_end": 6, "course_name": "測試選修"}
    fixed = [r for r in CLASS if ce.slot_kind(r["course_name"]) != "flexible"]
    assert ce.fixed_clash(o, fixed)["course_name"] == "校部週會"
    o2 = {"weekday": 3, "period_start": 8, "period_end": 9, "course_name": "測試選修"}
    assert ce.fixed_clash(o2, fixed)["course_name"] == "社團活動"
    o3 = {"weekday": 1, "period_start": 3, "period_end": 5, "course_name": "測試選修"}
    assert ce.fixed_clash(o3, fixed) is None


def test_recommend_only_lands_on_flexible_or_empty(client, login, monkeypatch):
    from campus.common import deps
    monkeypatch.setattr(deps, "fixed_schedule", lambda sid: CLASS)
    login("student1")
    rec = client.post("/api/campus/course-plan/recommend", json={"offering_ids": []}).get_json()
    off = {o["offering_id"]: o for o in ce.offerings_with_course()}
    fixed = [r for r in CLASS if ce.slot_kind(r["course_name"]) != "flexible"]
    for oid in rec["offering_ids"]:
        assert ce.fixed_clash(off[oid], fixed) is None, oid


def test_teacher_view_also_gets_class_schedule(client, login, monkeypatch):
    from campus.common import deps
    monkeypatch.setattr(deps, "fixed_schedule", lambda sid: CLASS)
    login("teacher1")  # 12/24：管理員只看推薦選課進度，課表明細只有班導看得到
    d = client.get("/api/campus/course-plan/student/S112001").get_json()
    assert {r["kind"] for r in d["class_schedule"]} == {"flexible", "event", "course"}
