"""扣考門檻預警：依 115/04 公告學則，非正式扣考名單。
專科班學則 (115.04.17 教育部備查) 原文：
  第十五條：經核准請假者為缺課，未請假或請假未准而未上課者為曠課。→ 病假、事假等核准的假是「缺課」
  第十七條：任一科目缺曠課時數達全學期上課總時數三分之一者，不得參加該科目學期考試；
           但缺課原因為公假、重大傷病假者，得累計至二分之一始得扣考；
           懷孕、分娩或撫育三歲以下子女之照顧經核准之事(病)假、產假者不在此限。
所以病假、事假照算進 1/3；公假、重大傷病假不排除，門檻放寬到 1/2；
同一科同時有公假和一般缺曠課時，原文沒寫怎麼合併，標「待核對」，保守用 1/3。
缺少實際時數或課程總時數時，沿用舊資料估算並明確標記，不當成正式判定。
"""
from collections import OrderedDict
from decimal import Decimal, InvalidOperation

SEMESTER_WEEKS = 18
EXAM_BAN_RATIO = 1 / 3
WARNING_RATIO = 2 / 3  # 系統提早提醒的產品設定，非校規門檻。
DEFAULT_WEEKLY_HOURS = 3
POLICY_SOURCE = 'https://daa.ukn.edu.tw/var/file/21/1021/img/593525586.pdf'  # 康寧大學專科班學則 (115.04.17 教育部備查)
HALF_THRESHOLD_TYPES = ('公假', '重大傷病假')  # 第十七條：累計至二分之一始得扣考
EXEMPT_TYPES = ('產假',)  # 第十七條：懷孕、分娩或撫育三歲以下子女經核准的假「不在此限」

# 沒有學分、沒有學期考試的時段 (自習、班週會、教師諮詢時間、證照輔導、校部週會、社團活動…)：
# 缺曠時數照算 (操行會用到)，但沒有考試可扣，不列入扣考門檻判斷
NON_EXAM_KEYWORDS = ('自習', '班週會', '週會', '教師諮詢', '證照輔導', '社團活動', '班會', '導師時間')


def is_non_exam_course(course_name):
    name = str(course_name or '')
    return any(k in name for k in NON_EXAM_KEYWORDS)


def _number(value):
    try:
        number = Decimal(str(value))
        return number if number.is_finite() and number > 0 else None
    except (InvalidOperation, ValueError, TypeError):
        return None


def _round(value):
    return int(value) if value == int(value) else round(float(value), 2)


def record_semester(record):
    if record.get('semester'): return record['semester']
    try:
        from datetime import date
        day = date.fromisoformat(str(record['date'])[:10])
        year = day.year - 1911 if day.month >= 8 else day.year - 1912
        return f"{year}-{1 if day.month >= 8 or day.month == 1 else 2}"
    except (ValueError, KeyError):
        return None


# 【功能：缺曠扣考提醒】每科缺曠時數 ÷ 全學期時數：達 1/3 扣考 (公假、重大傷病 1/2)，達門檻的 2/3 先提醒
def summarize_attendance(records, weekly_hours_by_course, semester_hours_by_course=None, semester=None):
    semester_hours_by_course = semester_hours_by_course or {}
    courses = OrderedDict()
    if semester:
        records = [r for r in records if record_semester(r) == semester]
    for r in sorted(records, key=lambda x: x['course_name']):
        weekly = _number(weekly_hours_by_course.get(r['course_name'])) or Decimal(DEFAULT_WEEKLY_HOURS)
        total = _number(semester_hours_by_course.get(r['course_name']))
        c = courses.setdefault(r['course_name'], {
            'course_name': r['course_name'], 'weekly_hours': _round(weekly),
            'absent_count': 0, 'late_count': 0, 'sick_count': 0, 'leave_count': 0,
            '_absent': Decimal(0), '_counted': Decimal(0), '_half': Decimal(0), '_ordinary': Decimal(0),
            '_total': total or weekly * SEMESTER_WEEKS,
            'estimated': total is None, 'manual_review': False, 'type_hours': OrderedDict(), 'exempt_type_hours': OrderedDict(),
        })
        kind = r['type']
        if kind == '遲到':
            c['late_count'] += 1
            continue
        if kind == '曠課': c['absent_count'] += 1
        elif kind == '病假': c['sick_count'] += 1
        else: c['leave_count'] += 1
        hours = _number(r.get('hours'))
        if hours is None:
            hours = weekly; c['estimated'] = True
        policy = r.get('exam_policy') or 'ordinary'
        # 第十七條：懷孕、分娩或撫育三歲以下子女之照顧經核准之事(病)假、產假「不在此限」→ 產假自動排除；
        # 其他排除須由有權限資料提供者明確標 exempt，不從病名／文字推測。
        if policy == 'ordinary' and kind in EXEMPT_TYPES:
            policy = 'exempt'
        if policy == 'exempt':
            # 時數另外列出 (畫面寫「依學則不列入扣考」)，不算進扣考時數
            c['exempt_type_hours'][kind] = c['exempt_type_hours'].get(kind, Decimal(0)) + hours
            continue
        if policy == 'ordinary' and kind in HALF_THRESHOLD_TYPES:
            policy = 'half'   # 第十七條原文：公假、重大傷病假累計至二分之一
        if policy == 'manual':
            c['manual_review'] = True
        c['_counted'] += hours
        # 各假別時數：跟 counted_hours 同一套 (不算 exempt)，最上面的總數就是各科加總，兩邊對得起來
        c['type_hours'][kind] = c['type_hours'].get(kind, Decimal(0)) + hours
        if kind == '曠課': c['_absent'] += hours
        if policy == 'half': c['_half'] += hours
        else: c['_ordinary'] += hours
    rank = {'ok': 0, 'warning': 1, 'banned': 2}
    overall = 'ok'
    for c in courses.values():
        # 混合假別的適用方式交由校方確認；不擅自放寬所有缺曠課。
        if c['_half'] and c['_ordinary']: c['manual_review'] = True
        denominator = 2 if c['_half'] and not c['_ordinary'] else 3
        total, counted = c['_total'], c['_counted']
        threshold = total / Decimal(denominator)
        # 交叉相乘避免三分之一的浮點邊界誤判。
        exam_applicable = not is_non_exam_course(c['course_name'])
        if not exam_applicable: level = 'ok'; c['manual_review'] = False   # 沒有考試的時段：不判斷扣考
        elif counted * denominator >= total: level = 'banned'
        elif counted * denominator * 3 >= total * 2: level = 'warning'
        else: level = 'ok'
        c.update(absent_hours=_round(c['_absent']), counted_hours=_round(counted),
                 leave_hours=_round(counted-c['_absent']), semester_hours=_round(total),
                 exam_ban_threshold_hours=_round(threshold) if exam_applicable else None,
                 remaining_hours=_round(max(Decimal(0), threshold-counted)) if exam_applicable else None,
                 threshold_ratio=f'1/{denominator}' if exam_applicable else None, level=level,
                 exam_ban_applicable=exam_applicable,
                 calculation_basis='estimated' if c['estimated'] else 'recorded_hours',
                 official_decision=False, policy_source=POLICY_SOURCE)
        for key in [k for k in c if k.startswith('_')]: del c[key]
        c['type_hours'] = OrderedDict((k, _round(v)) for k, v in c['type_hours'].items())
        c['exempt_type_hours'] = OrderedDict((k, _round(v)) for k, v in c['exempt_type_hours'].items())
        if rank[level] > rank[overall]: overall=level
    hours_by_type = OrderedDict()
    for c in courses.values():
        for k, v in c['type_hours'].items():
            hours_by_type[k] = hours_by_type.get(k, 0) + v
    return {'overall_level': overall,
            # 時數 (小時)：各科 type_hours 加總；counted_hours_total = 各科 counted_hours 加總
            'hours_by_type': {k: _round(Decimal(str(v))) for k, v in hours_by_type.items()},
            'counted_hours_total': _round(sum((Decimal(str(c['counted_hours'])) for c in courses.values()), Decimal(0))),
            'late_total': sum(c['late_count'] for c in courses.values()),
            'totals': {'曠課': sum(c['absent_count'] for c in courses.values()),
                       '遲到': sum(c['late_count'] for c in courses.values()), '病假': sum(c['sick_count'] for c in courses.values())},
            'policy_source': POLICY_SOURCE, 'official_decision': False,
            'courses': sorted(courses.values(), key=lambda c: (-rank[c['level']], not c['exam_ban_applicable'], -c['counted_hours']))}
