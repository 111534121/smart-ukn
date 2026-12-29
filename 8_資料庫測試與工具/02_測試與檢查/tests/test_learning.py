"""12/16 ③個人學習：學習指標、落點分析 (PR)、二技升學建議

- PR 計算正確、名次只給區間、少於 5 人顯示「人數不足」
- 只看得到自己的資料 (網址帶別人的學號沒用；老師只看導師班分布、沒有個人排名)
- 資料不足時不亂給建議；二技卡片跟設定檔一致；有乙級證照才出現技優甄審提示
"""
import json

import learning
from learning import logic


# ---------- 落點分析 ----------

def test_percentile_and_band():
    vals = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0]
    assert logic.percentile(10.0, vals) == 99          # 第一名封頂 99
    assert logic.percentile(1.0, vals) == 0
    assert logic.percentile(6.0, vals) == 55           # 贏 5 人 / 9 人
    assert logic.top_band(10.0, vals) == "前 10%"
    assert logic.top_band(8.0, vals) == "前 50%"        # 第 3 名 = 30%
    assert logic.top_band(9.0, vals) == "前 25%"        # 第 2 名 → 20%
    assert logic.top_band(6.0, vals) == "前 50%"        # 第 5 名 = 50%
    assert logic.top_band(5.0, vals) == "後 50%"
    assert logic.top_band(2.0, vals) == "後 50%"


def test_percentile_ties_count_half():
    assert logic.percentile(3.0, [3.0, 3.0, 3.0, 3.0, 3.0]) == 50


def test_placement_too_few_people():
    p = logic.placement(3.2, [3.2, 2.0, 1.0, 4.0], "班上")
    assert p == {"scope": "班上", "available": False, "status": "人數不足", "count": 4}
    p = logic.placement(3.2, [3.2, 2.0, 1.0, 4.0, None, None], "班上")  # 沒成績的人不算
    assert p["status"] == "人數不足"
    assert logic.placement(None, [1, 2, 3, 4, 5], "班上")["status"] == "資料不足"
    ok = logic.placement(3.2, [3.2, 2.0, 1.0, 4.0, 2.5], "班上")
    assert ok["available"] and ok["pr"] == 75 and ok["band"] == "前 50%"
    assert set(ok) == {"scope", "available", "count", "pr", "pr_note", "band"}  # 沒有別人的分數或名單 (pr_note 只是自己 PR 的說明)


def test_course_placement_hides_others():
    rows = logic.course_placements({"A": 80.0, "B": 70.0}, {"A": [80, 60, 70, 90, 50], "B": [70, 60, 80]}, lambda c: c)
    a = next(r for r in rows if r["course_id"] == "A")
    b = next(r for r in rows if r["course_id"] == "B")
    assert a["available"] and a["diff"] == 10.0
    assert b == {"course_id": "B", "course_name": "B", "score": 70.0, "available": False, "status": "人數不足"}


def test_distribution_only_counts():
    d = logic.distribution([0.5, 1.5, 2.5, 3.2, 3.8, 3.9])
    assert d["available"] and d["count"] == 6 and sum(b["count"] for b in d["buckets"]) == 6
    assert logic.distribution([3.0, 2.0])["state"] == "人數不足"


# ---------- 學習指標 ----------

def test_indicator_no_data_no_advice():
    assert logic.graduation_progress(None, None, 220) == {"available": False, "advice": "資料不足"}
    assert logic.trend_summary([{"semester": "114-1", "average": 80, "credits": 20}])["advice"] == "資料不足"
    assert logic.warnings_summary(None, None) == {"available": False, "items": [], "advice": "資料不足"}


def test_elective_advice_plain_language():
    audit = {"categories": [{"category": "專業必修", "credits": 10, "earned": 10}],
             "elective": {"required": 39, "earned": 33}, "requirements": [], "total": {"earned": 200, "required": 220}}
    g = logic.graduation_progress(audit, None, 220)
    el = next(c for c in g["categories"] if c["category"] == "選修")
    assert el["remaining"] == 6 and el["advice"] == "選修還差 6 學分，下學期建議至少選 2 門"


def test_warning_items_from_blocked_and_attendance():
    early = {"blocked_courses": [{"course_name": "演算法分析", "blocked_by": "資料結構"}], "failed_courses": []}
    att = {"courses": [{"course_name": "英文", "level": "warning", "counted_hours": 12, "exam_ban_threshold_hours": 18, "remaining_hours": 6}]}
    w = logic.warnings_summary(early, att)
    assert [i["kind"] for i in w["items"]] == ["擋修", "缺曠"]
    assert "再缺 6 小時就扣考" in w["items"][1]["advice"]


# ---------- 二技 ----------

def _cfg():
    return learning.twotech_config()


def test_cards_match_config():
    cfg = _cfg()
    assets = logic.student_assets([], [], None, {"available": False, "status": "人數不足"})
    cards = logic.school_cards(cfg, assets)
    assert [c["id"] for c in cards] == [s["id"] for s in cfg["schools"]]
    for card, s in zip(cards, cfg["schools"]):
        assert card["quota"] == s["quota"] and card["url"] == s["url"] and card["exam_share"] == s["exam_share"]
        assert card["must_submit"] == s["must_submit"]
    yuntech = next(c for c in cards if c["id"] == "yuntech-im")
    assert yuntech["exam_weights"] == "國文×1、英文×3" and yuntech["english_heavy"]


def test_rank_no_data_gives_no_rank_advice():
    assets = logic.student_assets([], [], None, {"available": False, "status": "資料不足"})
    row = logic.school_cards(_cfg(), assets)[0]["checks"][0]
    assert row["status"] == "資料不足" and row["have"] is None and "PR" not in row["todo"]


def test_skill_channel_only_with_b_level_or_contest():
    cfg = _cfg()
    c_level = [{"kind": "證照", "name": "丙級電腦軟體應用技術士"}]
    assert not logic.skill_channel_hint(cfg, logic.student_assets(c_level, [], None, None))["show"]
    b_level = [{"kind": "證照", "name": "乙級電腦軟體設計技術士"}]
    hint = logic.skill_channel_hint(cfg, logic.student_assets(b_level, [], None, None))
    assert hint["show"] and "技優甄審" in hint["text"]
    contest = [{"kind": "競賽", "name": "全國技專校院學生實務專題製作競賽", "award": "佳作"}]
    assert logic.skill_channel_hint(cfg, logic.student_assets(contest, [], None, None))["show"]


def test_skill_cards_only_for_b_level_or_contest():
    """12/16 修正：技優甄審校系卡只對有乙級以上證照或競賽得獎的學生顯示"""
    cfg = _cfg()
    c_level = [{"kind": "證照", "name": "丙級電腦軟體應用技術士"}]
    assert logic.skill_cards(cfg, logic.student_assets(c_level, [], None, None)) == []
    assert logic.skill_cards(cfg, logic.student_assets([], [], None, None)) == []
    b_level = [{"kind": "證照", "name": "乙級電腦軟體設計技術士"}]
    cards = logic.skill_cards(cfg, logic.student_assets(b_level, [], None, None))
    assert {c["id"]: c["quota"] for c in cards} == {
        "skill-nutc-im": "5", "skill-nutc-elite": "10", "skill-nutc-cs": "8", "skill-ntub-im": "4"}
    assert all(c["channel"] == "二技技優甄審" and c["checks"][0]["status"] == "已具備" for c in cards)
    contest = [{"kind": "競賽", "name": "全國技專校院學生實務專題製作競賽", "award": "佳作"}]
    assert len(logic.skill_cards(cfg, logic.student_assets(contest, [], None, None))) == 4


def test_skill_cards_come_from_config():
    cfg = _cfg()
    schools = cfg["skill_channel"]["schools"]
    assert [x["school"] for x in schools].count("國立臺中科技大學") == 3
    names = {(x["dept"], x["quota"]) for x in schools}
    assert any("菁英" in d and q == "10" for d, q in names)
    assert any("資訊工程" in d and q == "8" for d, q in names)


def test_project_done_no_contest_suggests_project_contest():
    team = {"topic": "校園選課小幫手", "name": "A 組", "stages": {"final": {"status": "已通過"}}}
    assets = logic.student_assets([], [], team, None)
    cfg = _cfg()
    assert not logic.skill_channel_hint(cfg, assets)["show"]
    contest_row = next(r for r in logic.school_cards(cfg, assets)[1]["checks"] if r["need"] == "競賽成果")
    assert "全國技專校院學生實務專題製作競賽" in contest_row["todo"]


def test_ntub_reminds_cadre_required():
    assets = logic.student_assets([], [], None, None)
    ntub = logic.school_cards(_cfg(), assets)[0]
    cadre = next(r for r in ntub["checks"] if r["need"].startswith("社團或幹部"))
    assert "必繳" in cadre["need"] and cadre["status"] == "還缺"


# ---------- API 權限：只看得到自己的 ----------

def test_learning_apis_need_student_or_parent(client, login):
    for url in ("/api/learning/indicators", "/api/learning/placement", "/api/learning/twotech"):
        assert client.get(url).status_code == 401
    login("teacher1")
    for url in ("/api/learning/indicators", "/api/learning/placement", "/api/learning/twotech"):
        assert client.get(url).status_code == 403


def test_student_cannot_view_others_by_query(client, login):
    login("student1")
    r = client.get("/api/learning/placement?student_id=S112002").get_json()
    assert r["student"]["student_id"] == "S112001"
    body = json.dumps(r, ensure_ascii=False)
    assert "S112002" not in body and "李美華" not in body


def test_parent_sees_bound_child(client, login):
    login("parent1")
    r = client.get("/api/learning/indicators?student_id=S112002").get_json()
    assert r["status"] == "success" and r["student"]["student_id"] == "S112001"


def test_teacher_sees_only_distribution(client, login):
    login("student1")
    assert client.get("/api/learning/placement/class").status_code == 403
    client.post("/api/auth/logout")
    login("teacher1")
    r = client.get("/api/learning/placement/class").get_json()
    assert r["status"] == "success" and r["class_name"] == "資管五忠"
    body = json.dumps(r, ensure_ascii=False)
    assert "S112" not in body and "王小明" not in body


def test_twotech_deadlines_only_for_cs_grade_4_5(monkeypatch):
    monkeypatch.setattr(learning.deps, "load_student", lambda sid: {"student_id": sid, "dept_id": "CS", "grade_level": 5})
    rows = learning.twotech_deadlines({"role": "學生", "student_id": "X"})
    assert {r["end_date"] for r in rows} == {t["date"] for t in _cfg()["timeline"]}
    monkeypatch.setattr(learning.deps, "load_student", lambda sid: {"student_id": sid, "dept_id": "CS", "grade_level": 2})
    assert learning.twotech_deadlines({"role": "學生", "student_id": "X"}) == []
    assert learning.twotech_deadlines({"role": "家長", "student_id": "X"}) == []


def test_notification_center_shows_twotech_within_window():
    from datetime import date, timedelta
    import interaction
    end = date.today() + timedelta(days=10)
    src = lambda who, today: [{"title": "二技統測考試（二技升學）", "end_date": end.isoformat(), "office": "", "link": {"tab": "tab-twotech"}, "remind_days": 14}]
    interaction.register_deadline_source(src)
    try:
        items = interaction.deadline_items(date.today(), {"role": "學生", "key": "X", "student_id": "X"})
        assert any("二技統測考試" in i["title"] for i in items)
        assert not any("二技統測考試" in i["title"] for i in interaction.deadline_items(date.today() - timedelta(days=10), {"role": "學生", "key": "X"}))
    finally:
        interaction._deadline_sources.remove(src)
