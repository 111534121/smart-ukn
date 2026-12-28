"""2026-12-24：示範用身分別 (12/29 報告用，報告後要拿掉)

建一張 demo_identity_overrides 表，放「只為了示範」的身分別，不改 students.identity_type 的真實資料：
- 學生 111534130 加身分別「低收入戶」，備註標成示範資料
- 系統比對獎學金時：students.identity_type 有登記就用真實資料；沒有才看這張表 (畫面標「示範資料」)
- 身分別只有學生本人和獎助學金承辦人看得到；LINE 回覆、通知、智慧搜尋都不顯示

報告後一鍵移除：python tools/remove_demo_identity.py (刪掉這張表的資料；表留著不影響任何功能)
"""
ROWS = [("111534130", "低收入戶", "示範資料：12/29 報告展示獎學金自動判斷用，報告後用 tools/remove_demo_identity.py 移除")]


def run(conn):
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS `demo_identity_overrides` (
          `student_id` varchar(20) NOT NULL,
          `identity_type` varchar(100) NOT NULL COMMENT '示範用身分別，逗號分隔',
          `note` varchar(200) NOT NULL DEFAULT '示範資料',
          `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
          PRIMARY KEY (`student_id`)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='示範用身分別 (不是真實資料，報告後移除)'
    """)
    for sid, identity, note in ROWS:
        cur.execute("INSERT IGNORE INTO demo_identity_overrides (student_id, identity_type, note) VALUES (%s, %s, %s)",
                    (sid, identity, note))
    conn.commit()
    print(f"   示範身分別：{len(ROWS)} 筆 (報告後執行 tools/remove_demo_identity.py 移除)")
