"""12/24 推薦選課要把「以前沒通過的必修課」優先排進去：
重修課先排 (在選修之前)、挑不衝堂的班、同一天本來就有課的班優先 (不用多到校一天)，排不進去要列原因。
真實資料：111534130 沒通過「一年英文」上、下學期 (5341519、5341519B) 和化學；下學期開的「基礎英文(二)」= 一年英文下學期那門。"""
from campus.courses_ext import Passed, recommend_plan


def off(oid, cid, wd, a, b, credits=2, ctype="共同必修", req=1, name=None, blocked=None, off_term=None):
    return {"offering_id": oid, "course_id": cid, "weekday": wd, "period_start": a, "period_end": b, "credits": credits,
            "course_type": ctype, "is_required": req, "prerequisite_id": None, "prerequisite_name": None,
            "course_name": name or cid, "blocked": blocked, "off_term": off_term}


COURSE_MAP = [{"course_id": "5341519", "course_name": "一年英文"}, {"course_id": "5341519B", "course_name": "一年英文"},
              {"course_id": "5342508", "course_name": "化學"},
              {"course_id": "EN101", "course_name": "基礎英文(一)"}, {"course_id": "EN102", "course_name": "基礎英文(二)"},
              {"course_id": "EL1", "course_name": "雲端運算"}, {"course_id": "EL2", "course_name": "網頁設計"}]
FAILED = Passed({"5341519", "5341519B", "5342508"}, COURSE_MAP)


def test_retake_required_is_added_before_electives():
    """一年英文(下) 沒過 → 基礎英文(二) 排進去 (之前只補選修，重修的必修不會出現)"""
    offerings = [off("EN102-A", "EN102", 2, 1, 2, name="基礎英文(二)"),
                 off("E1", "EL1", 3, 1, 3, credits=3, ctype="專業選修", req=0),
                 off("E2", "EL2", 4, 1, 3, credits=3, ctype="專業選修", req=0)]
    r = recommend_plan(offerings, set(), [], cap=5, retake=FAILED)
    assert r["retake"] == ["EN102-A"]
    assert r["recommended"][0] == "EN102-A"  # 重修排第一個
    assert r["total"] == 5  # 重修 2 + 選修 3，剩下的選修超過上限


def test_retake_prefers_day_already_at_school():
    """不衝堂的班有好幾個：那天本來就有課的班優先 (週一沒課、週三有課 → 挑週三)"""
    offerings = [off("EN102-A", "EN102", 1, 1, 2, name="基礎英文(二)"),
                 off("EN102-B", "EN102", 3, 5, 6, name="基礎英文(二)")]
    r = recommend_plan(offerings, set(), [], cap=20, retake=FAILED, busy_days={3, 4})
    assert r["retake"] == ["EN102-B"]
    r = recommend_plan(offerings, set(), [], cap=20, retake=FAILED, busy_days={1})
    assert r["retake"] == ["EN102-A"]


def test_retake_skips_clashing_section():
    """跟已排的必修衝堂的班不選，挑另一班；每一班都衝堂就列原因"""
    req = off("R1", "REQ1", 2, 1, 3, credits=3, ctype="專業必修", name="演算法分析")
    offerings = [req, off("EN102-A", "EN102", 2, 1, 2, name="基礎英文(二)"), off("EN102-B", "EN102", 4, 1, 2, name="基礎英文(二)")]
    r = recommend_plan(offerings, set(), ["R1"], cap=20, retake=FAILED, busy_days={2})
    assert r["retake"] == ["EN102-B"]
    r = recommend_plan(offerings[:2], set(), ["R1"], cap=20, retake=FAILED)
    assert r["retake"] == [] and r["retake_skipped"] == [{"course_name": "基礎英文(二)", "reason": "每一班都跟「演算法分析」衝堂"}]
    assert "重修排不進去：基礎英文(二)（每一班都跟「演算法分析」衝堂）" in r["reason"]


def test_retake_skipped_reasons_listed():
    """上學期才開、跟本學期固定的課撞堂、超過學分上限、下學期沒開：都要列原因"""
    offerings = [off("EN101-A", "EN101", 1, 1, 2, name="基礎英文(一)", off_term="上學期才開的課，這次排的 115-2 下學期沒開")]
    r = recommend_plan(offerings, set(), [], cap=20, retake=FAILED, retake_missing=["化學"])
    reasons = {s["course_name"]: s["reason"] for s in r["retake_skipped"]}
    assert reasons["基礎英文(一)"].startswith("上學期才開") and reasons["化學"] == "下學期沒有開這門課"
    assert r["reason"].startswith("重修排不進去：")

    fixed = [off("EN102-A", "EN102", 2, 1, 2, name="基礎英文(二)", blocked="跟本學期的「投資管理」（週二 第 1-2 節）衝堂")]
    r = recommend_plan(fixed, set(), [], cap=20, retake=FAILED)
    assert r["retake_skipped"] == [{"course_name": "基礎英文(二)", "reason": "跟本學期的「投資管理」（週二 第 1-2 節）衝堂"}]

    r = recommend_plan([off("EN102-A", "EN102", 2, 1, 2, credits=3, name="基礎英文(二)")], set(), [], cap=2, retake=FAILED)
    assert r["retake_skipped"] == [{"course_name": "基礎英文(二)", "reason": "再加會超過學分上限"}]


def test_retake_already_in_current_plan_not_duplicated():
    offerings = [off("EN102-A", "EN102", 2, 1, 2, name="基礎英文(二)"), off("EN102-B", "EN102", 4, 1, 2, name="基礎英文(二)")]
    r = recommend_plan(offerings, set(), ["EN102-B"], cap=20, retake=FAILED)
    assert r["base"] == ["EN102-B"] and r["recommended"] == [] and r["retake"] == ["EN102-B"]


def test_passed_course_not_retaken_and_failed_elective_not_forced():
    offerings = [off("EN102-A", "EN102", 2, 1, 2, name="基礎英文(二)")]
    passed = Passed({"EN102"}, COURSE_MAP)
    assert recommend_plan(offerings, passed, [], cap=20, retake=FAILED)["retake"] == []
    # 沒有 retake 參數 (舊呼叫方式) 行為不變
    assert recommend_plan(offerings, set(), [], cap=20)["retake"] == []


def test_111534130_real_data_english_gets_in(client, login):
    """真實資料：111534130 按推薦選課 → 基礎英文(二) (一年英文下學期那門) 排進去；一年英文(一)、化學列原因"""
    import app as app_module
    from campus import courses_ext
    if not any(s.get("student_id") == "111534130" for s in app_module.DEMO_STUDENTS) and \
            not courses_ext.find_student("111534130"):
        import pytest
        pytest.skip("測試環境沒有 111534130 的資料")
    with app_module.app.test_request_context():
        r, msg = courses_ext.recommend_for("111534130", [])
    assert msg is None
    by_id = {o["offering_id"]: o for o in courses_ext.offerings_with_course()}
    assert any(by_id[i]["course_name"] == "基礎英文(二)" for i in r["retake"])
    assert r["recommended"][0] in r["retake"]
    names = [s["course_name"] for s in r["retake_skipped"]]
    assert "化學" in names and "重修排不進去" in r["reason"]
