"""12/22 交辦：智慧選課「每學期學分上下限」依課務組公告，超過上限或低於下限只提示、不擋儲存"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from campus.courses_ext import credit_limits, limit_basis, program_of  # noqa: E402


def test_limits_by_program_and_grade():
    assert [credit_limits(g, "五專") for g in (1, 2, 3, 4, 5)] == [(20, 32)] * 3 + [(12, 28)] * 2
    assert [credit_limits(g, "二專在職專班") for g in (1, 2)] == [(9, 28)] * 2
    assert [credit_limits(g, "大學部") for g in (1, 2, 3, 4)] == [(15, 25)] * 3 + [(9, 25)]
    assert [credit_limits(g, "進修學士班暨二年制在職專班") for g in (1, 2, 3, 4)] == [(9, 25)] * 4
    assert credit_limits(None) == (12, 28)          # 未登入
    assert credit_limits(6, "五專") == (12, 28)       # 延修：用最高年級
    assert credit_limits(3) == (20, 32)              # 預設五專


def test_program_from_class_name():
    assert program_of("資管五忠") == "五專"
    assert program_of("護理四忠") == "五專"
    assert program_of("二專護理在職專班一甲") == "二專在職專班"
    assert program_of("進修學士班企管系二甲") == "進修學士班暨二年制在職專班"
    assert program_of("資管系一甲") == "大學部"
    assert program_of("") == "五專"


def test_basis_text_names_the_rule():
    assert limit_basis(4, "五專") == "五專 4 年級每學期 12～28 學分（課務組公告）"
    assert "15～25" in limit_basis(2, "大學部")


def test_over_and_under_are_warnings_not_errors(monkeypatch):
    import app  # noqa: F401  (初始化 deps)
    from campus import courses_ext as ce
    o = ce.offerings_with_course()[0]
    res, msg = ce.evaluate_plan([o["offering_id"]], set(), set(), (o["credits"] + 5, o["credits"] - 1 if o["credits"] > 1 else 0, "測試"))
    assert msg is None
    kinds = {i["type"]: i["level"] for i in res["issues"]}
    assert kinds.get("under_min") == "warn" and kinds.get("over_max") == "warn"
    assert res["credits"]["limit_basis"] == "測試"


def test_full_semester_internship_min_9(monkeypatch):
    import app  # noqa: F401
    from campus import courses_ext as ce
    base = ce.offerings_with_course()[0]
    fake = {**base, "offering_id": "INT-A", "course_id": "INT", "course_name": "全學期實習", "credits": 9,
            "prerequisite_id": None, "off_term": None}
    monkeypatch.setattr(ce, "offerings_with_course", lambda: [fake])
    res, _ = ce.evaluate_plan(["INT-A"], set(), set(), (20, 32, "五專 3 年級"))
    assert res["credits"]["min"] == 9 and not any(i["type"] == "under_min" for i in res["issues"])
    assert "全學期實習" in res["credits"]["limit_basis"]
