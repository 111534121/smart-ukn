"""學習指標「各學期平均」：暑修／重補修 (-3 以後) 不算進學期平均，另外列出並顯示成「113 暑修」"""
from learning import logic

CREDITS = {"JAVA": 3, "DB": 3, "SVC": 0}
credits_of = lambda cid: CREDITS.get(cid, 0)

RECORDS = [
    {"course_id": "DB", "semester": "113-1", "score": 70},
    {"course_id": "JAVA", "semester": "113-2", "score": 53},
    {"course_id": "DB", "semester": "113-2", "score": 77},
    {"course_id": "JAVA", "semester": "113-3", "score": 85},
    {"course_id": "DB", "semester": "113-5", "score": 60},
    {"course_id": "DB", "semester": "114-1", "score": 80},
]


def test_term_label():
    assert logic.term_label("113-3") == "113 暑修"
    assert logic.term_label("113-1") == "113-1"
    assert logic.term_label("113-5") == "113 暑修／重補修（113-5）"


def test_summer_not_in_semester_average():
    pts = logic.semester_averages(RECORDS, credits_of)
    assert [p["semester"] for p in pts] == ["113-1", "113-2", "114-1"]
    assert pts[1]["average"] == 65.0  # 113-2 只算 53、77，不混進暑修的 85


def test_summer_terms_listed_separately():
    summer = logic.summer_terms(RECORDS, credits_of, {"JAVA": "JAVA程式語言"}.get)
    assert [s["label"] for s in summer] == ["113 暑修", "113 暑修／重補修（113-5）"]
    assert summer[0]["courses"][0]["course_name"] == "JAVA程式語言"
    assert summer[0]["courses"][0]["score"] == 85.0


def test_trend_compares_regular_terms_only():
    t = logic.trend_summary(logic.semester_averages(RECORDS, credits_of))
    assert t["advice"].startswith("114-1 平均 80.0 分")
