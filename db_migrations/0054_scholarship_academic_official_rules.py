"""2026-12-27：學業成績優良獎學金條件照官網原文；可重跑

出處：學業成績優良獎學金獎勵作業要點 https://ukn05.ukn.edu.tw/var/file/3/1003/img/230284974.docx
原文：學生當學年度上、下學期學業成績平均分數前三至五名 (班級 51 人以上 5 名、41～50 人 4 名、41 人以下 3 名)，
且學年度上、下學期操行成績平均在 80 分以上、所修科目均及格；獎學金第 1 名 3,000 元為上限 (2,000、1,000、800、500)

1. scholarships 新增欄位
   - min_year_conduct  學年上、下學期操行平均最低分
   - year_all_pass     學年所修科目全部及格
2. 學業成績優良獎學金：班上排名系統算不出來 → 要確認「班上學業平均前 3～5 名，排名請以學校公告為準」；
   學年操行平均 80、所修科目全部及格由系統判斷；拿掉 0049 照清單寫的平均 80／未受記過／修 12 學分；金額 3,000
"""
COLUMNS = [
    ("min_year_conduct", "decimal(5,2) DEFAULT NULL COMMENT '學年上、下學期操行平均最低分'"),
    ("year_all_pass", "tinyint(1) NOT NULL DEFAULT 0 COMMENT '學年所修科目全部及格'"),
]
NAME = "學業成績優良獎學金"
RANK_NOTE = "班上學業平均前 3～5 名（依班級人數），排名請以學校公告為準"
DESC = ("當學年度上、下學期學業成績平均分數前三至五名（班級 51 人以上 5 名、41～50 人 4 名、41 人以下 3 名），"
        "且學年度上、下學期操行成績平均 80 分以上、所修科目均及格：第 1 名 3,000 元、第 2 名 2,000 元、"
        "第 3 名 1,000 元、第 4 名 800 元、第 5 名 500 元為上限。")


def run(conn):
    cur = conn.cursor()
    cur.execute("SHOW TABLES LIKE 'scholarships'")
    if not cur.fetchone():
        print("   沒有 scholarships 表，略過")
        return
    for name, ddl in COLUMNS:
        cur.execute(f"SHOW COLUMNS FROM scholarships LIKE '{name}'")
        if not cur.fetchone():
            cur.execute(f"ALTER TABLE scholarships ADD COLUMN `{name}` {ddl}")
            print(f"   scholarships 新增欄位 {name}")
    cur.execute(
        "UPDATE scholarships SET description = %s, amount = 3000, min_avg = NULL, min_credits = NULL, no_demerit_required = 0, "
        "no_fail_required = 0, min_conduct = NULL, min_year_conduct = 80, year_all_pass = 1, academic_note = %s "
        "WHERE name = %s AND min_year_conduct IS NULL", (DESC, RANK_NOTE, NAME))
    print(f"   {NAME} 照官網原文：{cur.rowcount} 筆")
    conn.commit()
