"""2026-12-12：校園地圖、老師辦公室、申辦流程的地點換成官方資料。

待辦「校園地圖資料換成官方資料」「地點搜尋只有 5 個處室」：
1. teacher_directory（老師辦公室名錄）：依試算表「校園地圖樓層」更新每位老師在哪棟、幾樓、哪間、分機
   (第二教學大樓是 E 不是 B；護理、應外、視光、動畫、嬰保、長照老師的位置都改)，並新增官方名單有、這裡還沒有的老師。
   只改位置相關欄位 (building/floor/office/ext)；職稱、Email、可以找老師的時間不動。
   教職員送出還在等審核 (pending_action 不是空的) 的那幾筆先不改，免得蓋掉他們要改的內容。
2. checklist_items（申辦流程）：以前匯入時沒有填地點，全部吃到欄位預設值「康寧樓 2 樓 A201 (教務處)、分機 310」，
   連人事室、總務處的表單都說在教務處。改成依承辦單位填 (查不到的單位留空白，畫面上就不顯示)。
   只改「還是那些假地點」的列，管理員在後台自己填過的不動。
3. checklist_items 欄位預設值拿掉 (以後新增沒填地點就是空白，不會再冒出假的 A201)。

資料在 db_migrations/data/0006_official_campus_map.json (由 tools/build_official_map.py 從試算表產生)。
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from campus import official_map  # noqa: E402


def run(conn):
    data = official_map.load(os.path.join(HERE, "data", "0006_official_campus_map.json"))
    official = data["teachers"]
    cur = conn.cursor(dictionary=True)

    moved = added = 0
    cur.execute("SHOW TABLES LIKE 'teacher_directory'")
    if cur.fetchone():
        cur.execute("SELECT id, name, dept, building, office, pending_action FROM teacher_directory")
        rows = cur.fetchall()
        used = set()
        for r in rows:
            hit = official_map.find_official(r["name"], official, r["dept"])
            if hit:
                used.add(hit["name"])
                fix = official_map.location_fields(hit)
            else:
                fix = official_map.leftover_fix(r)
            if not fix or r["pending_action"]:
                continue
            cols = ", ".join(f"{k} = %s" for k in fix)
            cur.execute(f"UPDATE teacher_directory SET {cols}, updated_at = NOW() WHERE id = %s", (*fix.values(), r["id"]))
            moved += cur.rowcount
        known = [r["name"] for r in rows]
        for t in official:
            if t["name"] in used or any(official_map.same_person(n, t["name"]) for n in known):
                continue
            name = official_map._bare(t["name"])
            is_dept = bool(t["dept"])
            cur.execute(
                "INSERT INTO teacher_directory (name, title, dept, unit, office, building, floor, ext, email, office_hours, "
                "photo_url, is_published, status, submitted_by, created_at, updated_at) "
                "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,'','[]','',1,'已核准','官方分機表與校園地圖',NOW(),NOW())",
                (name, t["title"][:50], t["dept"] if is_dept else "", (t["dept"] or t["unit"])[:100],
                 t["office"], t["building"], t["floor"], t["ext"]))
            added += 1

    fixed_flows = 0
    cur.execute("SELECT item_id, category_name, office_location, contact_phone FROM checklist_items")
    for r in cur.fetchall():
        if r["office_location"] not in official_map.OLD_FAKE_LOCATIONS:
            continue
        where, phone = official_map.office_location(r["category_name"])
        new_phone = phone if r["contact_phone"] in official_map.OLD_FAKE_PHONES else r["contact_phone"]
        cur.execute("UPDATE checklist_items SET office_location = %s, contact_phone = %s WHERE item_id = %s",
                    (where, new_phone, r["item_id"]))
        fixed_flows += cur.rowcount
    cur.execute("ALTER TABLE checklist_items ALTER COLUMN office_location SET DEFAULT ''")
    cur.execute("ALTER TABLE checklist_items ALTER COLUMN contact_phone SET DEFAULT '02-2632-1181'")

    conn.commit()
    print(f"   官方校園地圖：老師位置更新 {moved} 位、新增 {added} 位；申辦流程地點改正 {fixed_flows} 筆")
