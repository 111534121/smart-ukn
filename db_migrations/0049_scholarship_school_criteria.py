"""2026-12-27：獎學金條件改照學校寫法，拿掉示範 GPA；可重跑

學校成績是百分制，原本 11 項獎學金的 GPA 門檻 (min_gpa) 是 9/24 做資格比對時放的示範值，學校沒有公開
分數換 GPA 的對照表，所以全部清掉。條件照「獎助學金」頁清單 (campus/services.py SCHOLARSHIPS) 與試算表
「獎助學金」分頁 (campus/scholarship_offices.json) 的學校寫法改：

1. scholarships 新增欄位
   - min_avg              前一學期學業平均 (百分制、依學分加權) 最低分
   - min_credits          前一學期修習學分下限
   - no_demerit_required  前一學期未受記過以上處分
   - self_check_items     系統查不到、請學生自己勾選的條件 (｜分隔)
   - self_check_private   自己勾選的條件屬隱私 (家庭所得等)：比照身分別，家長、智慧搜尋看不到結果
   - academic_note        學業標準沒有明確數字時的說明 (例：學業標準依承辦單位公告)
2. 書卷獎（學業優異獎學金）→ 校內學業優秀獎學金：學業平均 80 分以上、未受記過以上處分、修習 12 學分以上
   (原本的 GPA 3.5、操行 80、2～5 年級、前學期無不及格、依排名核發都沒有學校出處，拿掉)
3. 清寒助學金：學業平均 60 分以上 (系統判斷)；家庭年所得 70 萬元以下、本學期未領取其他政府助學金由學生勾選
   (原本的操行 70、低收／中低收身分沒有學校出處，拿掉)
4. 學海飛颺：學校寫「學業成績達一定標準」沒有數字 → 學業標準依承辦單位公告 (歸在要確認)
5. 其他項目只清 min_gpa，操行、年級、科系、身分先不動
名稱用比對 (id 在各組員資料庫不一定一樣)；已經改過的不會重複改。
"""
COLUMNS = [
    ("min_avg", "decimal(5,2) DEFAULT NULL COMMENT '前一學期學業平均 (百分制，依學分加權) 最低分'"),
    ("min_credits", "tinyint(4) DEFAULT NULL COMMENT '前一學期修習學分下限'"),
    ("no_demerit_required", "tinyint(1) NOT NULL DEFAULT 0 COMMENT '前一學期未受記過以上處分'"),
    ("self_check_items", "varchar(300) DEFAULT NULL COMMENT '系統查不到、請學生自己勾選的條件，｜分隔'"),
    ("self_check_private", "tinyint(1) NOT NULL DEFAULT 0 COMMENT '自己勾選的條件屬隱私 (家庭所得等)，比照身分別'"),
    ("academic_note", "varchar(200) DEFAULT NULL COMMENT '學業標準沒有明確數字時的說明'"),
]

OLD_ACADEMIC = "書卷獎（學業優異獎學金）"
NEW_ACADEMIC = "校內學業優秀獎學金"
ACADEMIC_DESC = "前一學期學業平均 80 分以上、未受記過以上處分、修習 12 學分以上。"
NEEDY = "清寒助學金"
NEEDY_DESC = "前一學期學業平均 60 分以上、家庭年所得 70 萬元以下、本學期未領取其他政府助學金。"
NEEDY_SELF = "家庭年所得 70 萬元以下｜本學期未領取其他政府助學金"
STUDY_ABROAD = "學海飛颺（出國研修）"
ABROAD_NOTE = "學業標準依承辦單位公告"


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

    cur.execute("UPDATE scholarships SET min_gpa = NULL WHERE min_gpa IS NOT NULL")
    print(f"   清掉示範 GPA 門檻 {cur.rowcount} 筆")

    cur.execute(
        "UPDATE scholarships SET name = %s, description = %s, min_grade = NULL, max_grade = NULL, min_conduct = NULL, "
        "no_fail_required = 0, min_avg = 80, min_credits = 12, no_demerit_required = 1 WHERE name = %s",
        (NEW_ACADEMIC, ACADEMIC_DESC, OLD_ACADEMIC))
    print(f"   {OLD_ACADEMIC} → {NEW_ACADEMIC}：{cur.rowcount} 筆")

    cur.execute(
        "UPDATE scholarships SET description = %s, min_conduct = NULL, identity_required = NULL, min_avg = 60, "
        "self_check_items = %s, self_check_private = 1 WHERE name = %s AND min_avg IS NULL",
        (NEEDY_DESC, NEEDY_SELF, NEEDY))
    print(f"   {NEEDY} 改照學校條件：{cur.rowcount} 筆")

    cur.execute("UPDATE scholarships SET academic_note = %s WHERE name = %s AND academic_note IS NULL",
                (ABROAD_NOTE, STUDY_ABROAD))
    print(f"   {STUDY_ABROAD} 學業標準依承辦單位公告：{cur.rowcount} 筆")
    conn.commit()
