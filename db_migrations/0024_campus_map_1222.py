"""2026-12-22：校園地圖依現場照片更新 (試算表「校園地圖樓層」第 155～186 列與備註寫 12/22 的列)

1. teacher_directory (老師辦公室名錄)：依 db_migrations/data/0024_campus_map_1222.json 的前後對照更新位置
   - A503～A506 護理科老師、A502 林宛萱、A609 洪信惠、A612 陳建智：現場平面圖沒有標 → 樓層空白 (地圖放「樓層待確認」)，
     房號保留並標「（待核對）」，先不要刪
   - 連章宸、胡珮高、杜崇勇：第一教學大樓 6F C6100；秘書室陳乃禎：行政大樓 5F；視光科林蔚荏：第一教學大樓 3F
2. 資管科辦公室在第一教學大樓 3 樓、沒有房號 (以前寫的 C2100 是錯的)：
   - teacher_directory 寫「C2100 資管科辦公室」的老師 → 3 樓「資管科辦公室（科辦）」
   - checklist_items (申辦流程) 承辦地點「第一教學大樓 2 樓 C2100 資管科辦公室」→「第一教學大樓 3 樓 資管科辦公室（科辦）」；
     聯絡電話「02-2632-1181 分機 283」(周建羽老師個人分機) → 資管科辦公室總機「02-2632-1181 分機 282」
只改還是舊值的列 (後台改過、老師送出還在等審核的不動)；重跑不會再變。
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from campus import official_map  # noqa: E402

OLD_IM_OFFICE = "C2100 資管科辦公室"
NEW_IM_OFFICE = "資管科辦公室（科辦）"
OLD_IM_LOCATION = "第一教學大樓 2 樓 C2100 資管科辦公室"
NEW_IM_LOCATION = "第一教學大樓 3 樓 資管科辦公室（科辦）"
OLD_IM_PHONE = "02-2632-1181 分機 283"
NEW_IM_PHONE = "02-2632-1181 分機 282"  # 12/22 交辦：資管科辦公室分機 282


def load_moves():
    with open(os.path.join(HERE, "data", "0024_campus_map_1222.json"), encoding="utf-8") as f:
        return json.load(f)["teacher_moves"]


def _same(a, b):
    return (a is None and b is None) or (a is not None and b is not None and str(a) == str(b))


def run(conn):
    cur = conn.cursor(dictionary=True)
    moved = im_rows = flows = 0
    cur.execute("SHOW TABLES LIKE 'teacher_directory'")
    if cur.fetchone():
        cur.execute("SELECT id, name, building, floor, office, pending_action FROM teacher_directory")
        rows = cur.fetchall()
        for m in load_moves():
            for r in rows:
                if r["pending_action"] or not official_map.same_person(r["name"], m["name"]):
                    continue
                if all(_same(r[k], m["old"][k]) for k in ("building", "floor", "office")):
                    cur.execute("UPDATE teacher_directory SET building = %s, floor = %s, office = %s, updated_at = NOW() WHERE id = %s",
                                (m["new"]["building"], m["new"]["floor"], m["new"]["office"], r["id"]))
                    moved += cur.rowcount
        cur.execute("UPDATE teacher_directory SET floor = 3, office = %s, updated_at = NOW() "
                    "WHERE office = %s AND building = 'C' AND (pending_action IS NULL OR pending_action = '')",
                    (NEW_IM_OFFICE, OLD_IM_OFFICE))
        im_rows = cur.rowcount
    cur.execute("SHOW TABLES LIKE 'checklist_items'")
    if cur.fetchone():
        cur.execute("UPDATE checklist_items SET office_location = %s WHERE office_location = %s", (NEW_IM_LOCATION, OLD_IM_LOCATION))
        flows = cur.rowcount
        cur.execute("UPDATE checklist_items SET contact_phone = %s WHERE office_location = %s AND contact_phone = %s",
                    (NEW_IM_PHONE, NEW_IM_LOCATION, OLD_IM_PHONE))
        flows = max(flows, cur.rowcount)
    conn.commit()
    print(f"   校園地圖 12/22：老師位置更新 {moved} 位、資管科辦公室改 3 樓 {im_rows} 位；申辦流程地點 {flows} 筆")
