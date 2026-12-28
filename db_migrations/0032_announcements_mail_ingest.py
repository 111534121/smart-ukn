"""2026-12-24：學校信箱公告匯入 (POST /api/campus/announcements/ingest) 存進既有的 announcements (校園公告)

不另開公告表，只在 announcements 加欄位：
- source        公告來源 (信箱匯入寫「學校公告系統（信箱匯入）」；舊資料與後台發布的是 NULL)
- audience      NULL = 所有人；'staff' = 只給老師和行政人員 (公告對象只寫「全體教職員」)
- target_text   原信的「公告對象」文字
- contact_phone 原信的「連絡電話」
- external_key  去重用：有 newsid 寫 newsid:XXXX，沒有就寫 title:標題|日期 的雜湊；UNIQUE
既有公告資料不改；欄位已經有了就跳過，重跑不會再變。
"""

COLUMNS = [
    ("source", "VARCHAR(60) DEFAULT NULL COMMENT '公告來源；NULL = 後台發布或舊資料'"),
    ("audience", "VARCHAR(20) DEFAULT NULL COMMENT 'NULL = 所有人；staff = 只給老師和行政人員'"),
    ("target_text", "VARCHAR(200) DEFAULT NULL COMMENT '原信的公告對象'"),
    ("contact_phone", "VARCHAR(60) DEFAULT NULL COMMENT '原信的連絡電話'"),
    ("external_key", "VARCHAR(120) DEFAULT NULL COMMENT '信箱匯入去重鍵 (newsid 或 標題+日期)'"),
]


def run(conn):
    cur = conn.cursor()
    cur.execute("SHOW TABLES LIKE 'announcements'")
    if not cur.fetchone():
        print("   沒有 announcements 表，略過")
        return
    added = []
    for name, ddl in COLUMNS:
        cur.execute("SELECT COUNT(*) FROM information_schema.columns WHERE table_schema = DATABASE() "
                    "AND table_name = 'announcements' AND column_name = %s", (name,))
        if not cur.fetchone()[0]:
            cur.execute(f"ALTER TABLE announcements ADD COLUMN {name} {ddl}")
            added.append(name)
    cur.execute("SELECT COUNT(*) FROM information_schema.statistics WHERE table_schema = DATABASE() "
                "AND table_name = 'announcements' AND index_name = 'uq_announcements_external_key'")
    if not cur.fetchone()[0]:
        cur.execute("ALTER TABLE announcements ADD UNIQUE KEY uq_announcements_external_key (external_key)")
        added.append("uq_announcements_external_key")
    conn.commit()
    print(f"   announcements 新增：{'、'.join(added) if added else '都已經有了'}")
