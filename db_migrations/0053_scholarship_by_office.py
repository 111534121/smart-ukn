"""2026-12-27：產學合作企業獎學金、護理科實習獎學金的條件改寫「條件依承辦單位公告」；可重跑

試算表「獎助學金」分頁與「獎助學金」頁清單都沒有這兩項的辦法，原本的操行分數 (85、80)、年級 (1～5、2～5)、
前學期無不及格都是 9/24 的示範值 → 拿掉，改成要確認「條件依承辦單位公告」。項目保留，科系限制 (名稱就是該科的獎學金) 保留。
"""
BY_OFFICE = "條件依承辦單位公告"

UPDATES = [
    ("UPDATE scholarships SET min_conduct = NULL, no_fail_required = 0, min_grade = NULL, max_grade = NULL, academic_note = %s "
     "WHERE name IN ('產學合作企業獎學金', '護理科實習獎學金') AND academic_note IS NULL",
     (BY_OFFICE,), "產學合作、護理科實習改「條件依承辦單位公告」"),
]


def run(conn):
    cur = conn.cursor()
    cur.execute("SHOW TABLES LIKE 'scholarships'")
    if not cur.fetchone():
        print("   沒有 scholarships 表，略過")
        return
    cur.execute("SHOW COLUMNS FROM scholarships LIKE 'academic_note'")
    if not cur.fetchone():
        print("   還沒套用 0049，略過")
        return
    for sql, params, label in UPDATES:
        cur.execute(sql, params)
        print(f"   {label}：{cur.rowcount} 筆")
    conn.commit()
