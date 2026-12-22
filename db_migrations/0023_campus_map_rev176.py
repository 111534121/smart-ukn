"""2026-12-22：校園地圖依試算表「校園地圖樓層」(rev 176) 更新老師辦公室名錄 (teacher_directory)

依總務處網站的行政單位分機表：
1. 蓋欣玉：第一教學大樓 C502 → 第二教學大樓（E）3 樓 視光科教師研究室（分機 589 不變）
2. 李惠澄（資料庫舊寫法「李惠瀅」）：A605 其實是通識中心教研室，李主任在哪還沒確認
   → 樓層改空白 (地圖放進「樓層待核對」格)，辦公室寫「應用外語科主任室（待核對）」
3. 新增 李威侃（通識中心教研室／華語中心主任，A605，分機 592）

只改「還是舊值」的列：後台改過的、或老師自己送出還在等審核 (pending_action) 的都不動；重跑不會再變。
"""
MOVES = [
    # (名字, 舊 building, 舊 office, 新欄位)
    (("蓋欣玉",), "C", "C502 視光科教師研究室",
     {"building": "E", "floor": 3, "office": "視光科教師研究室"}),
    (("李惠澄", "李惠瀅"), "A", "A605 應用外語科主任室",
     {"building": "A", "floor": None, "office": "應用外語科主任室（待核對）"}),
]
NEW_TEACHER = {"name": "李威侃", "title": "主任", "unit": "通識中心教研室（華語中心）",
               "office": "A605 通識中心教研室（華語中心）"[:20], "building": "A", "floor": 6, "ext": "分機 592"}


def run(conn):
    cur = conn.cursor()
    try:
        cur.execute("SHOW TABLES LIKE 'teacher_directory'")
        if not cur.fetchone():
            return
        moved = 0
        for names, old_building, old_office, fix in MOVES:
            marks = ", ".join(["%s"] * len(names))
            cols = ", ".join(f"{k} = %s" for k in fix)
            cur.execute(
                f"UPDATE teacher_directory SET {cols}, updated_at = NOW() "
                f"WHERE name IN ({marks}) AND building = %s AND office = %s "
                "AND (pending_action IS NULL OR pending_action = '')",
                (*fix.values(), *names, old_building, old_office))
            moved += cur.rowcount
        added = 0
        cur.execute("SELECT COUNT(*) FROM teacher_directory WHERE name = %s", (NEW_TEACHER["name"],))
        if not cur.fetchone()[0]:
            t = NEW_TEACHER
            cur.execute(
                "INSERT INTO teacher_directory (name, title, dept, unit, office, building, floor, ext, email, office_hours, "
                "photo_url, is_published, status, submitted_by, created_at, updated_at) "
                "VALUES (%s,%s,'',%s,%s,%s,%s,%s,'','[]','',1,'已核准','官方分機表與校園地圖',NOW(),NOW())",
                (t["name"], t["title"], t["unit"], t["office"], t["building"], t["floor"], t["ext"]))
            added = 1
        conn.commit()
        print(f"   校園地圖 rev176：老師位置更新 {moved} 位、新增 {added} 位")
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()
