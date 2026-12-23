"""測試共用：挑請假日期 (Issue #28：測試寫死日期，跑的那天碰到假日就失敗)。

請假會擋行事曆上沒有課的日子 (app.py：is_no_class_day)。測試如果寫死「今天 + 2 天」，
跑的那天剛好碰到 12/25、元旦、寒假就會失敗。要請假的測試一律用這裡挑日期，不要各寫一套：
- next_school_day(n)：今天 + n 天起第一個上課日 (週一～五、不是國定假日或放假區間)
- next_school_day(n, unique=True, span=k)：同上，而且這天到後面 k 天都還沒被別的測試拿過
  (核准的假單是永久紀錄，不同測試的日期重疊會被擋成「不能重複請同樣的日期」)
- 補請、當天請假這種一定是「今天／過去幾天」的測試，日期不能換，用 conftest 的 no_calendar_block fixture 關掉假日檢查
跟 app 用同一個判斷 (campus.calendar_ext.is_no_class_day)，測試自己 monkeypatch 的行事曆也會照著算。
"""
from datetime import date, timedelta

_taken = set()  # unique=True 已經發出去的日期 (整個測試期間共用)


def next_school_day(days_ahead=1, unique=False, span=0, limit=150):
    """今天 + days_ahead 天起，第一個上課日 (回傳 YYYY-MM-DD)；span：假單要佔幾天 (結束日 = 開始日 + span)"""
    from campus.calendar_ext import is_no_class_day
    day = date.today() + timedelta(days=days_ahead)
    for _ in range(limit):
        covered = {(day + timedelta(days=i)).isoformat() for i in range(span + 1)}
        if day.isoweekday() <= 5 and not is_no_class_day(day.isoformat())[0] and not (unique and covered & _taken):
            if unique:
                _taken.update(covered)
            return day.isoformat()
        day += timedelta(days=1)
    raise AssertionError(f"今天 + {days_ahead} 天起 {limit} 天內找不到上課日，請檢查行事曆資料")


def leave_range(days_ahead, span, unique=True):
    """多天假單：(開始日, 結束日)；開始日是上課日，結束日 = 開始日 + span 天"""
    start = next_school_day(days_ahead, unique=unique, span=span)
    return start, (date.fromisoformat(start) + timedelta(days=span)).isoformat()
