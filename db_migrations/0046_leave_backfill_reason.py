"""2026-12-24：leave_requests 加 backfill_reason (事假、公假事後補請時學生填的原因，簽核的老師看得到)；已有欄位就略過，可重跑"""


def run(conn):
    cur = conn.cursor()
    cur.execute("SHOW TABLES LIKE 'leave_requests'")
    if not cur.fetchone():
        return
    cur.execute("SHOW COLUMNS FROM `leave_requests` LIKE 'backfill_reason'")
    if not cur.fetchone():
        cur.execute("ALTER TABLE `leave_requests` ADD COLUMN `backfill_reason` varchar(255) DEFAULT NULL")
    conn.commit()
    print("   leave_requests 已有事後補請原因欄位 backfill_reason")
