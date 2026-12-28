import pytest
from attendance.policy import summarize_attendance


def risk(hours, kind='曠課', policy='ordinary', total=54):
    return summarize_attendance([{'course_name':'校規測試課','type':kind,'hours':hours,'exam_policy':policy}], {'校規測試課':3}, {'校規測試課':total})['courses'][0]


@pytest.mark.parametrize('hours,level', [(11,'ok'),(12,'warning'),(17,'warning'),(18,'banned'),(19,'banned')])
def test_official_one_third_boundary(hours, level):
    item=risk(hours)
    assert item['level']==level and not item['estimated']
    assert item['exam_ban_threshold_hours']==18 and item['official_decision'] is False


def test_ordinary_sick_leave_counts_toward_threshold():
    assert risk(18,'病假')['level']=='banned'
    assert risk(18,'事假')['counted_hours']==18


@pytest.mark.parametrize('hours,level',[(26,'warning'),(27,'banned'),(28,'banned')])
def test_verified_half_threshold(hours,level):
    item=risk(hours,'公假','half')
    assert item['threshold_ratio']=='1/2' and item['level']==level


def test_explicit_approved_exemption_is_not_counted():
    assert risk(40,'產假','exempt')['counted_hours']==0
    # 第十七條「不在此限」：產假不用另外標 exempt 就自動排除，時數另列
    item=risk(40,'產假','ordinary')
    assert item['counted_hours']==0 and item['level']=='ok' and item['manual_review'] is False
    assert item['exempt_type_hours']=={'產假':40}


def test_mixed_special_and_ordinary_requires_review():
    result=summarize_attendance([{'course_name':'測試','type':'公假','hours':10,'exam_policy':'half'}, {'course_name':'測試','type':'曠課','hours':10}], {'測試':3},{'測試':54})['courses'][0]
    assert result['manual_review'] is True


def test_legacy_records_are_marked_estimated():
    item=summarize_attendance([{'course_name':'測試','type':'曠課'}],{'測試':3})['courses'][0]
    assert item['estimated'] is True and item['official_decision'] is False


def test_non_divisible_total_uses_exact_comparison():
    assert risk(18,total=55)['level']=='warning'
    assert risk(19,total=55)['level']=='banned'


def test_different_semesters_do_not_accumulate():
    rows=[{'course_name':'測試','type':'曠課','hours':18,'date':'2026-05-01'}, {'course_name':'測試','type':'曠課','hours':1,'date':'2026-10-20'}]
    item=summarize_attendance(rows,{'測試':3},{'測試':54},semester='115-1')['courses'][0]
    assert item['counted_hours']==1 and item['level']=='ok'


# ---- 12/27 專科班學則第十五、十七條原文 ----

def test_public_leave_uses_half_threshold_per_article_17():
    # 公假、重大傷病假不排除，累計到二分之一才扣考 (不用另外標 half)
    for kind in ('公假', '重大傷病假'):
        item = risk(27, kind)
        assert item['threshold_ratio'] == '1/2' and item['level'] == 'banned' and item['counted_hours'] == 27
        assert risk(26, kind)['level'] == 'warning'
        assert risk(18, kind)['level'] != 'banned'


def test_mixed_public_and_ordinary_stays_one_third_with_review():
    rows = [{'course_name': '測試', 'type': '公假', 'hours': 10}, {'course_name': '測試', 'type': '事假', 'hours': 8}]
    item = summarize_attendance(rows, {'測試': 3}, {'測試': 54})['courses'][0]
    assert item['manual_review'] is True and item['threshold_ratio'] == '1/3' and item['level'] == 'banned'


@pytest.mark.parametrize('name', ['自習/班週會/教師諮詢時間/證照輔導', '自習/班週會/教師諮詢時間', '校部週會', '社團活動'])
def test_non_exam_slots_count_hours_but_never_exam_ban(name):
    s = summarize_attendance([{'course_name': name, 'type': '病假', 'hours': 43}], {name: 1}, {name: 18})
    item = s['courses'][0]
    assert item['counted_hours'] == 43 and item['type_hours'] == {'病假': 43}   # 時數照算 (操行用)
    assert item['exam_ban_applicable'] is False and item['level'] == 'ok'
    assert item['exam_ban_threshold_hours'] is None and s['overall_level'] == 'ok'
    assert s['counted_hours_total'] == 43


def test_regular_course_still_exam_ban_applicable():
    item = risk(18, '病假')
    assert item['exam_ban_applicable'] is True and item['level'] == 'banned'
