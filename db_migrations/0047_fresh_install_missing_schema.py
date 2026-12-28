"""2026-12-27：全新安裝 (匯入 smart_ukn.sql + 自動更新) 少的結構，補齊；已有就略過，可重跑

組員實測從 GitHub 全新安裝時發現：這兩樣只寫在 init_db.py，沒有更新檔也沒進 smart_ukn.sql，
沒跑 init_db.py 的人首頁、老師提醒、請假審核、行事曆都會 500 (Unknown column 'approval_stage')，忘記密碼也存不進去。
  - leave_requests.approval_stage、stage_history：請假逐級簽核目前在第幾關、每一關的紀錄
  - password_reset_requests：登入頁「忘記密碼」的請求 (通知系統管理員處理)
欄位定義跟 init_db.py 一致。
"""

LEAVE_COLUMNS = (
    ("approval_stage", "int(11) NOT NULL DEFAULT 1 COMMENT '目前卡在第幾關 (依請假天數逐級核准)'"),
    ("stage_history", "text DEFAULT NULL COMMENT '每一關誰、何時、核准或退回、意見 (JSON 陣列，NULL 視為空清單)'"),
)

RESET_TABLE = """
CREATE TABLE IF NOT EXISTS `password_reset_requests` (
  `request_id` int(11) NOT NULL AUTO_INCREMENT,
  `account` varchar(50) NOT NULL COMMENT '使用者在登入頁輸入的帳號文字',
  `matched_user_id` int(11) DEFAULT NULL,
  `status` varchar(20) NOT NULL DEFAULT 'pending' COMMENT 'pending∕resolved',
  `ip_address` varchar(50) DEFAULT '127.0.0.1',
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `resolved_at` timestamp NULL DEFAULT NULL,
  `resolved_by` varchar(50) DEFAULT NULL,
  PRIMARY KEY (`request_id`),
  KEY `fk_reset_req_user` (`matched_user_id`),
  CONSTRAINT `fk_reset_req_user` FOREIGN KEY (`matched_user_id`) REFERENCES `users` (`user_id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
"""


def run(conn):
    cur = conn.cursor()
    added = []
    cur.execute("SHOW TABLES LIKE 'leave_requests'")
    if cur.fetchone():
        for column, definition in LEAVE_COLUMNS:
            cur.execute(f"SHOW COLUMNS FROM `leave_requests` LIKE '{column}'")  # column 是上面寫死的名稱
            if not cur.fetchone():
                cur.execute(f"ALTER TABLE `leave_requests` ADD COLUMN `{column}` {definition}")
                added.append(f"leave_requests.{column}")
    cur.execute("SHOW TABLES LIKE 'password_reset_requests'")
    if not cur.fetchone():
        cur.execute("SHOW TABLES LIKE 'users'")
        if cur.fetchone():
            cur.execute(RESET_TABLE)
            added.append("password_reset_requests 表")
    conn.commit()
    print("   全新安裝缺的結構：" + ("新增 " + "、".join(added) if added else "都已經有了"))
