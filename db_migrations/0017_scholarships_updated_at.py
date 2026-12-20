"""2026-12-20：scholarships 加 updated_at (最後更新時間)，獎學金頁才標得出「資料更新：YYYY/MM/DD」。

之後改任何一筆，MySQL 會自動更新這個時間。既有的資料填「資料表建立的時間」，不會全部變成今天。
不改獎學金內容；欄位已經有了就跳過。
"""


def run(conn):
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM information_schema.columns WHERE table_schema = DATABASE() "
                "AND table_name = 'scholarships' AND column_name = 'updated_at'")
    if cur.fetchone()[0]:
        print("   已經有 updated_at，略過")
        return
    # 先記下建立時間：ALTER TABLE 會重建資料表，建立時間就變成現在了
    cur.execute("SELECT create_time FROM information_schema.tables WHERE table_schema = DATABASE() AND table_name = 'scholarships'")
    created = cur.fetchone()[0]
    cur.execute("ALTER TABLE scholarships ADD COLUMN updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP "
                "ON UPDATE CURRENT_TIMESTAMP COMMENT '最後更新時間 (頁面標示資料更新日期)'")
    if created:
        cur.execute("UPDATE scholarships SET updated_at = %s", (created,))
    conn.commit()
    print(f"   獎學金 {cur.rowcount} 筆補上更新時間 {str(created)[:10]}")
