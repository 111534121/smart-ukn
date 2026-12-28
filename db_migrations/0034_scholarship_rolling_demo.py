"""2026-12-24：獎學金「長期受理」與示範用校內獎學金

1. scholarships.deadline 改成可以是 NULL：NULL = 長期受理 (沒有截止日)，畫面顯示「長期受理」。
2. 新增一筆示範用的校內獎學金「康寧關懷助學金（示範）」：限低收入戶、中低收入戶，長期受理，
   走本系統線上申請 (上傳證明文件 → 學務處審核 → 核定蓋電子章)。名稱已存在就不重複新增。
   名稱不寫身分別，避免通知、LINE 從獎學金名稱看出學生的身分別。
"""
NAME = "康寧關懷助學金（示範）"
DESCRIPTION = ("示範資料：校內急難與經濟關懷助學金，長期受理、隨時可以線上申請。"
               "上傳低收入戶或中低收入戶證明 → 學務處審核 → 核定後發給電子章核定通知。")


def run(conn):
    cur = conn.cursor()
    cur.execute("SHOW TABLES LIKE 'scholarships'")
    if not cur.fetchone():
        print("   沒有 scholarships 表，略過")
        return
    cur.execute("SHOW COLUMNS FROM scholarships LIKE 'deadline'")
    col = cur.fetchone()
    if col and str(col[2]).upper() == "NO":
        cur.execute("ALTER TABLE scholarships MODIFY deadline date DEFAULT NULL COMMENT '截止日；NULL = 長期受理'")
        print("   scholarships.deadline 改成可以是 NULL (長期受理)")
    cur.execute("SELECT id FROM scholarships WHERE name = %s", (NAME,))
    row = cur.fetchone()
    if row:
        print(f"   示範獎學金已存在 (id {row[0]})")
    else:
        cur.execute(
            "INSERT INTO scholarships (name, provider, amount, deadline, apply_url, announcement_url, description, "
            "min_grade, max_grade, departments, min_gpa, min_conduct, identity_required, no_fail_required) "
            "VALUES (%s, '校內', 5000, NULL, NULL, NULL, %s, NULL, NULL, NULL, NULL, NULL, '低收入戶,中低收入戶', 0)",
            (NAME, DESCRIPTION))
        print(f"   新增示範獎學金「{NAME}」(id {cur.lastrowid})")
    conn.commit()
