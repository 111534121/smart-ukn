"""2026-12-22：依資管科與各科系官網師資頁修正老師姓名、科系、分機 (官網為準)

1. 姓名 (整格就是舊名字才換，「王詩鳳 老師」這種也換)：李惠澄→李惠瀅、王詩鳳→王詩嵐、梁可蕙→梁可憲
   (帳號、教師名錄、教師專長、課表、會議、證照審核、輔導紀錄；資料庫原本已經是李惠瀅的不會變)
2. 徐鵬翔：企管系副教授兼研發長，分機 273 / 107 (以前教師名錄沒有他，老師查詢顯示「科別尚未登錄」)。
   名錄沒有就新增 (研發處在行政大樓，座位還沒確認 → 樓層空白、標待核對)；已經有就只改科系、職稱、分機。
3. 教師名錄分機 (資管科官網導師名單)：周建羽 分機 280 → 283、益西曲珍 分機 289 → 280 / 289
4. 資管科 17 個申辦項目 (checklist_items) 的聯絡電話：0026 改成的「分機 283」→ 科辦「02-2632-1181 分機 282」
   (283 是周建羽主任個人分機；申辦項目統一打科辦)
規則：只改還是舊內容的資料；教師名錄有人送出修改還在等審核 (pending_action) 或後台已經改成別的值的，都不動；重跑不會再變。
蘇渝婷 (科助) 的分機這次不動 (待核對)。
"""

RENAMES = {}
for _old, _new in (("李惠澄", "李惠瀅"), ("王詩鳳", "王詩嵐"), ("梁可蕙", "梁可憲")):
    RENAMES.update({_old: _new, f"{_old} 老師": f"{_new} 老師", f"{_old}老師": f"{_new}老師"})

NAME_FIELDS = [
    ("users", "full_name"),
    ("teacher_directory", "name"),
    ("faculty_profiles", "name"),
    ("class_schedule", "teacher"),
    ("meeting_members", "display_name"),
    ("meeting_attendance", "display_name"),
    ("certificates", "reviewer"),
    ("counseling_records", "counselor_name"),
]

# (姓名, 舊分機, 新分機)
EXT_FIXES = [("周建羽", "分機 280", "分機 283"), ("益西曲珍", "分機 289", "分機 280 / 289")]

HSU = {"name": "徐鵬翔", "title": "副教授兼研發長", "dept": "企業管理學系", "unit": "研發處",
       "office": "研發處（待核對）", "building": "A", "floor": None, "ext": "分機 273 / 107"}

IM_LOCATION = "第一教學大樓 3 樓 資管科辦公室（科辦）"
OLD_IM_PHONE = "02-2632-1181 分機 283"
IM_OFFICE_PHONE = "02-2632-1181 分機 282"


def _has_column(cur, table, column):
    cur.execute(f"SHOW TABLES LIKE '{table}'")
    if not cur.fetchone():
        return False
    cur.execute(f"SHOW COLUMNS FROM `{table}` LIKE '{column}'")
    return cur.fetchone() is not None


def run(conn):
    cur = conn.cursor()
    renamed = 0
    for table, column in NAME_FIELDS:
        if not _has_column(cur, table, column):
            continue
        for old, new in RENAMES.items():
            extra = " AND pending_action IS NULL" if table == "teacher_directory" else ""
            cur.execute(f"UPDATE `{table}` SET `{column}` = %s WHERE `{column}` = %s{extra}", (new, old))
            renamed += cur.rowcount

    exts = hsu = 0
    if _has_column(cur, "teacher_directory", "ext"):
        for name, old, new in EXT_FIXES:
            cur.execute("UPDATE teacher_directory SET ext = %s, updated_at = NOW() "
                        "WHERE name = %s AND ext = %s AND pending_action IS NULL", (new, name, old))
            exts += cur.rowcount
        cur.execute("SELECT id, dept, title, ext, pending_action FROM teacher_directory WHERE name = %s", (HSU["name"],))
        rows = cur.fetchall()
        if not rows:
            cur.execute(
                "INSERT INTO teacher_directory (name, title, dept, unit, office, building, floor, ext, email, office_hours, "
                "photo_url, is_published, status, submitted_by, created_at, updated_at) "
                "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,'','[]','',1,'已核准','康寧大學官網師資同步',NOW(),NOW())",
                (HSU["name"], HSU["title"], HSU["dept"], HSU["unit"], HSU["office"], HSU["building"], HSU["floor"], HSU["ext"]))
            hsu = 1
        else:
            for r in rows:
                row_id, dept, pending = r[0], r[1], r[4]
                if pending or dept not in (None, "", "長期照護學系"):
                    continue  # 後台已經改成別的科系、或有人送出修改在等審核：不動
                cur.execute("UPDATE teacher_directory SET dept = %s, title = %s, ext = %s, updated_at = NOW() WHERE id = %s",
                            (HSU["dept"], HSU["title"], HSU["ext"], row_id))
                hsu += cur.rowcount

    phones = 0
    if _has_column(cur, "checklist_items", "contact_phone"):
        cur.execute("UPDATE checklist_items SET contact_phone = %s WHERE office_location = %s AND contact_phone = %s",
                    (IM_OFFICE_PHONE, IM_LOCATION, OLD_IM_PHONE))
        phones = cur.rowcount
    conn.commit()
    print(f"   官網師資修正：姓名 {renamed} 筆、分機 {exts} 筆、徐鵬翔 {hsu} 筆、資管科申辦電話改回科辦 282 {phones} 筆")
