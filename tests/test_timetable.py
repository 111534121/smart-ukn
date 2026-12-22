"""12/16 全校班級課表：補課找時間 (多班級共同空堂、跨年級、老師本身有課要排除) 與課表查詢"""
import pytest

import timetable


def row(label, wd, a, b, teachers=("某老師",), course="課", room="C1", note=""):
    return {"program": "534五專資管", "grade": 1, "section": "忠", "class_label": label, "class_name": label,
            "weekday": wd, "period_start": a, "period_end": b, "time": "", "course_name": course,
            "classroom": room, "teachers": list(teachers), "note": note}


@pytest.fixture
def fake_rows(monkeypatch):
    data = [
        row("一年級忠班", 1, 1, 4),                                   # 週一 1-4 有課
        row("三年級忠班", 1, 3, 6),                                   # 跨年級：週一 3-6 有課
        row("三年級忠班", 2, 1, 2, course="自習/班週會/教師諮詢時間/證照輔導"),  # 自習：另外標，需跟導師確認
        row("別班", 2, 5, 6, teachers=("王老師",), room="C2"),          # 老師本人週二 5-6 在別班上課
        row("別班", 3, 1, 10, room="C1"),                             # 週三 C1 整天有人用
    ]
    monkeypatch.setattr(timetable, "rows", lambda: data)
    return data


def slots(*args, **kw):
    return {(s["weekday"], s["period"]) for s in timetable.common_free_slots(*args, weekdays=(1, 2, 3), day_periods=list(range(1, 11)), **kw)}


def test_common_free_slots_multi_class_cross_grade(fake_rows):
    free = slots(["一年級忠班", "三年級忠班"])
    for p in range(1, 7):
        assert (1, p) not in free                 # 兩班週一 1-6 合起來都有課
    assert (1, 7) in free and (1, 10) in free
    assert (2, 1) in free and (2, 2) in free      # 三年級自習時段列出來 (標成 soft)
    only_one = slots(["一年級忠班"])
    assert (1, 5) in only_one                     # 只選一年級時週一 5 節是空的


def test_soft_slots_are_marked(fake_rows):
    s = next(x for x in timetable.common_free_slots(["三年級忠班"], weekdays=(2,), day_periods=[1]))
    assert s["soft_classes"] == ["三年級忠班"]
    assert s["kind"] == "soft" and "自習" in s["soft_courses"][0]


def test_only_free_excludes_soft_slots(fake_rows):
    """12/16 修正：自習／班週會不直接當空堂，勾「只看完全空堂」要排除"""
    assert (2, 1) not in slots(["三年級忠班"], only_free=True)
    assert (2, 3) in slots(["三年級忠班"], only_free=True)
    plain = next(x for x in timetable.common_free_slots(["三年級忠班"], weekdays=(2,), day_periods=[3]))
    assert plain["kind"] == "free" and plain["soft_classes"] == []


def test_teacher_own_soft_row_marks_soft(fake_rows):
    fake_rows.append(row("別班", 4, 1, 1, teachers=("王老師",), course="教師諮詢時間"))
    s = next(x for x in timetable.common_free_slots(["一年級忠班"], teacher="王老師", weekdays=(4,), day_periods=[1]))
    assert s["kind"] == "soft" and s["soft_teacher"]
    assert (4, 1) not in slots(["一年級忠班"], teacher="王老師", only_free=True)


def test_teacher_own_classes_excluded(fake_rows):
    free = slots(["一年級忠班"], teacher="王老師")
    assert (2, 5) not in free and (2, 6) not in free
    assert (2, 5) in slots(["一年級忠班"])


def test_need_room_filters_slots(fake_rows):
    s = timetable.common_free_slots(["一年級忠班"], need_room=True, weekdays=(3,), day_periods=[2])
    assert s and s[0]["free_rooms"] == ["C2"]     # C1 被佔用


def test_real_data_loaded():
    data = timetable.rows()
    assert len(data) == 1901 and len({r["class_label"] for r in data}) == 205
    c = timetable.find_class("資管五忠")
    assert c and c["label"] == "五專資管5年級忠班"


def test_period_times():
    assert timetable.time_text(1, 9, 9) == "17:20–18:10"
    assert timetable.time_text(1, 10, 10) == "18:20–19:10"
    assert timetable.time_text(2, 11, 14) == "18:30–21:40"
    assert timetable.time_text(6, 1, 2) == "08:40–10:10"
    assert timetable.time_text(1, 15, 15) == "時間待確認"


def test_note_hints():
    assert timetable.note_hints("開課單位（通識、體育等），不是一般班級") == ["這是開課單位（通識、體育等），不是一般班級"]
    h = timetable.note_hints("課很少，可能是分組或選修用的班別；跟同年級 仁班、愛班 課表完全一樣")
    assert "課很少，可能是分組或選修用的班別" in h and "跟同年級 仁班、愛班 課表完全一樣" in h


def test_query_api(client):
    r = client.get("/api/timetable/query?type=class&q=資管五忠").get_json()
    assert r["status"] == "success" and r["target"]["label"] == "五專資管5年級忠班" and r["data"]
    assert client.get("/api/timetable/query?type=class&q=").status_code == 400
    assert client.get("/api/timetable/query?type=bad&q=x").status_code == 400
    assert client.get("/api/timetable/query?type=class&q=" + "很" * 41).status_code == 400
    assert client.get("/api/timetable/query?type=class&q=不存在的班").status_code == 404
    t = client.get("/api/timetable/query?type=teacher&q=彭賓鈺").get_json()
    assert all("彭賓鈺" in x["teachers"] for x in t["data"])


def test_makeup_api_permissions_and_validation(client, login):
    assert client.post("/api/timetable/makeup-slots", json={"classes": ["資管五忠"]}).status_code == 401
    login("student1")
    assert client.post("/api/timetable/makeup-slots", json={"classes": ["資管五忠"]}).status_code == 403
    client.post("/api/auth/logout")
    login("teacher1")
    assert client.post("/api/timetable/makeup-slots", json={"classes": []}).status_code == 400
    assert client.post("/api/timetable/makeup-slots", json={"classes": "資管五忠"}).status_code == 400
    assert client.post("/api/timetable/makeup-slots", json={"classes": ["沒有這班"]}).status_code == 400
    assert client.post("/api/timetable/makeup-slots", json={"classes": ["資管五忠"] * 13}).status_code == 400
    r = client.post("/api/timetable/makeup-slots", json={"classes": ["資管五忠", "五專資管3年級忠班"], "teacher": "別人"}).get_json()
    assert r["status"] == "success" and r["teacher"] == "彭賓鈺"   # 老師只能用自己的課表，帶別人的名字沒用
    busy = {(x["weekday"], p) for x in r["teacher_rows"] if not x["soft"] for p in range(x["period_start"], x["period_end"] + 1)}
    assert busy and not busy & {(s["weekday"], s["period"]) for s in r["slots"]}
