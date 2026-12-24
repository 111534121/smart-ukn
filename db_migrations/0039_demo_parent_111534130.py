"""2026-12-24：示範家長帳號 (12/29 報告用，報告後要拿掉)

- 新增 demo_accounts 表：記下「只為了示範」建的帳號，報告後 tools/remove_demo_identity.py 會一併移除
- 新增家長帳號 p111534130 (呂泑禎家長（示範）)，綁定學生 111534130，用來示範家長看得到申請目前在哪一關
- 不設密碼：password_hash 放一組隨機、不是數字的值，任何密碼都登不進去；
  要用時自己在終端機執行 python tools/set_password.py p111534130 設定 (半形數字 6～20 碼)
重跑不會再變 (帳號已經存在就不動，不會蓋掉已設好的密碼)。
"""
import secrets

USERNAME = "p111534130"
STUDENT_ID = "111534130"
FULL_NAME = "呂泑禎家長（示範）"
NOTE = "示範資料：12/29 報告示範家長查看申請進度用，報告後用 tools/remove_demo_identity.py 移除"


def ensure_demo_accounts_table(cur):
    cur.execute("""
        CREATE TABLE IF NOT EXISTS `demo_accounts` (
          `username` varchar(50) NOT NULL,
          `note` varchar(200) NOT NULL DEFAULT '示範資料',
          `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
          PRIMARY KEY (`username`)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='示範用帳號 (不是真實帳號，報告後移除)'
    """)


def unusable_password():
    """不是 werkzeug 雜湊、也不是數字：登入頁只收數字密碼，比對永遠不會成功"""
    return "!未設定密碼:" + secrets.token_hex(16)


def run(conn):
    cur = conn.cursor()
    ensure_demo_accounts_table(cur)
    cur.execute("SELECT student_id FROM students WHERE student_id = %s", (STUDENT_ID,))
    if cur.fetchone() is None:
        print(f"   示範家長帳號：找不到學生 {STUDENT_ID}，略過")
        conn.commit()
        return
    cur.execute("SELECT user_id FROM users WHERE username = %s", (USERNAME,))
    created = cur.fetchone() is None
    if created:
        cur.execute("INSERT INTO users (username, password_hash, role, student_id, full_name, permissions, is_active, default_password) "
                    "VALUES (%s, %s, '家長', %s, %s, '查看', 1, '')", (USERNAME, unusable_password(), STUDENT_ID, FULL_NAME))
    cur.execute("INSERT IGNORE INTO demo_accounts (username, note) VALUES (%s, %s)", (USERNAME, NOTE))
    conn.commit()
    print(f"   示範家長帳號 {USERNAME}：{'已建立 (還沒設密碼)' if created else '已經存在，不動'}")
