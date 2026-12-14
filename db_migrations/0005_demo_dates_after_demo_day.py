"""2026-12-12：示範資料的日期全部過期了，12/29 上台展示會看不到東西 → 把日期移到展示日之後。

待辦「【除錯・最急】示範資料的日期全部過期」：獎助學金截止日都在 9～11 月，「條件符合 → 線上申請」
按鈕不會出現、後端也回「已經截止」；首頁作業 (9 月) 是空的；重要期限 12/29 後只剩 1 筆。

1. assignments（首頁作業）：原本 9/22～9/30 截止 → 各往後 100 天 (12/31～1/8)，彼此先後順序不變
2. scholarships（獎助學金申請）：原本 9/15～11/30 截止 → 各往後 161 天 (23 週，2/23～5/10，下學期那一輪)
3. deadlines（重要期限）：換成 115 學年度行事曆上的真實日期，並補 115-2 開學前後要辦的事
4. events（活動報名）：MySQL 裡一筆活動都沒有 → 加一筆行事曆上的「康寧盃躲避球比賽」

全部都有條件：只改「還是舊示範日期」的列，管理員自己改過的不會被蓋掉；重跑也不會重複往後移。
"""

ASSIGNMENT_SHIFT_DAYS = 100
SCHOLARSHIP_SHIFT_DAYS = 161

ACADEMIC = "http://203.71.63.13/academic/"
CLASS_SYS = "http://talk.ukn.edu.tw/class_redi/class.php"
BADGE = "依 115 學年度行事曆"

# (deadline_id, 舊的 end_date) → 新內容；舊 end_date 對得上才改 (代表還是當初的示範資料)
DEADLINE_UPDATES = [
    (1, "2026-10-18", ("115-1 受理棄選（停修）", "教務處課程與教學組", 10, "2026-11-16", "2026-12-04", None, CLASS_SYS,
                       "五專前三年除外。每學期以 2 科為限，須完成任課教師、導師與科主任簽章。")),
    (2, "2026-10-20", ("115-1 期中考試", "教務處", 8, "2026-11-07", "2026-11-13", None, ACADEMIC,
                       "期中考成績於 11/9-11/23 上網登錄。")),
    (3, "2026-11-30", ("申請下學期轉系(科)、輔系及雙主修", "教務處註冊組", 9, "2026-11-09", "2027-01-08", None, ACADEMIC,
                       "1/08 同時為本學期申請休學、退學截止日。")),
    (4, "2026-09-15", ("115-1 期末考試", "教務處", 18, "2027-01-09", "2027-01-15", None, ACADEMIC,
                       "學期成績 1/13-1/25 上網登錄。")),
    (5, "2026-11-20", ("115-2 網路加退選及重補修課程", "教務處課程與教學組", 1, "2027-02-22", "2027-02-28", None, CLASS_SYS,
                       "下學期開學週辦理；先修科目不及格需重修者請在這週選課。")),
    (6, "2026-09-14", ("115-2 學分抵免申請", "教務處註冊組", 1, "2027-02-22", "2027-02-22", None, ACADEMIC,
                       "下學期開學日 2/22 截止。")),
    (7, "2026-10-01", ("學產基金、台北市清寒午餐補助申請", "學生事務處", 1, "2027-02-23", "2027-03-11", None, "",
                       "115 學年度第 2 學期申請期間。")),
]

DEADLINE_INSERTS = [
    ("就學貸款申請、學雜費減免收件截止", "學生事務處", 1, "2027-02-01", "2027-02-23", None, "",
     "115-2 就學貸款與學雜費減免都在 2/23 截止。"),
    ("大學部申請本學期提前畢業", "教務處註冊組", 1, "2027-02-22", "2027-03-05", None, ACADEMIC,
     "符合提前畢業資格者，於期限內向註冊組提出申請。"),
]

DEMO_EVENT = {
    "title": "康寧盃躲避球比賽",
    "description": "115 學年度第 2 學期康寧盃躲避球比賽 (預計 2 週)，以班級為單位報名。",
    "location": "體育館",
    "event_date": "2027-03-17",
    "event_time": "13:30",
    "registration_deadline": "2027-03-10",
    "capacity": 30,
}


def run(conn):
    cur = conn.cursor()

    cur.execute("UPDATE assignments SET due_at = DATE_ADD(due_at, INTERVAL %s DAY) "
                "WHERE due_at >= '2026-09-01' AND due_at < '2026-10-01'", (ASSIGNMENT_SHIFT_DAYS,))
    moved_assignments = cur.rowcount

    cur.execute("UPDATE scholarships SET deadline = DATE_ADD(deadline, INTERVAL %s DAY) "
                "WHERE deadline >= '2026-09-01' AND deadline < '2026-12-01'", (SCHOLARSHIP_SHIFT_DAYS,))
    moved_scholarships = cur.rowcount

    changed_deadlines = 0
    for deadline_id, old_end, (title, category, week, start, end, dept, url, desc) in DEADLINE_UPDATES:
        cur.execute("UPDATE deadlines SET title=%s, category=%s, semester_week=%s, start_date=%s, end_date=%s, "
                    "applies_to_role='學生', applies_to_dept=%s, related_system_url=%s, description=%s, status_badge=%s "
                    "WHERE deadline_id=%s AND end_date=%s",
                    (title, category, week, start, end, dept, url, desc, BADGE, deadline_id, old_end))
        changed_deadlines += cur.rowcount
    added_deadlines = 0
    for title, category, week, start, end, dept, url, desc in DEADLINE_INSERTS:
        cur.execute("SELECT COUNT(*) FROM deadlines WHERE title=%s", (title,))
        if cur.fetchone()[0]:
            continue
        cur.execute("INSERT INTO deadlines (title, category, semester_week, start_date, end_date, applies_to_role, "
                    "applies_to_dept, related_system_url, description, status_badge) VALUES (%s,%s,%s,%s,%s,'學生',%s,%s,%s,%s)",
                    (title, category, week, start, end, dept, url, desc, BADGE))
        added_deadlines += 1

    added_events = 0
    cur.execute("SHOW TABLES LIKE 'events'")
    if cur.fetchone():
        cur.execute("SELECT COUNT(*) FROM events WHERE title=%s", (DEMO_EVENT["title"],))
        if not cur.fetchone()[0]:
            e = DEMO_EVENT
            cur.execute("INSERT INTO events (title, description, location, event_date, event_time, registration_deadline, "
                        "capacity, cancelled, created_by, created_at) VALUES (%s,%s,%s,%s,%s,%s,%s,0,'系統管理員',NOW())",
                        (e["title"], e["description"], e["location"], e["event_date"], e["event_time"],
                         e["registration_deadline"], e["capacity"]))
            added_events = 1

    conn.commit()
    print(f"   示範日期往後移：作業 {moved_assignments} 筆、獎助學金 {moved_scholarships} 筆、"
          f"重要期限改 {changed_deadlines} 筆＋新增 {added_deadlines} 筆、活動新增 {added_events} 筆")
