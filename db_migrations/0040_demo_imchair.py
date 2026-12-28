"""2026-12-24：示範科主任帳號 imchair (12/29 報告用，報告後要拿掉)

- users.role 的選項加上「資管科主任」(原本只有程式裡的本機備援帳號用這個角色，資料庫存不進去)
- 新增帳號 imchair：角色資管科主任、姓名周建羽 (資管科代理主任，官網 im.ukn.edu.tw)，專題期中審查「科主任複審」用
  專題系統沒設 IM_PROJECT_DIRECTORS / APPROVAL_DIRECTORS 時，科主任就是帳號 imchair (im_projects/midterm.py)
- 角色不是「老師」：線上申辦的科主任關卡照舊由科辦代為送簽，不受影響
- 記在 demo_accounts 表 (0039 建)，報告後 tools/remove_demo_identity.py 一併移除
- 不設密碼：要用時執行 python tools/set_password.py imchair 自己設 (半形數字 6～20 碼)
重跑不會再變 (帳號已經存在就不動，不會蓋掉已設好的密碼)。
"""
import importlib.util
import os
import re

USERNAME = "imchair"
ROLE = "資管科主任"
FULL_NAME = "周建羽"
NOTE = "示範資料：12/29 報告專題期中審查科主任複審用 (對應資管科代理主任周建羽)，報告後用 tools/remove_demo_identity.py 移除"


def _demo_parent_module():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "0039_demo_parent_111534130.py")
    spec = importlib.util.spec_from_file_location("m0039", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def enum_with(column_type, value):
    """enum('學生','家長',...) 加上 value；已經有就回 None"""
    values = re.findall(r"'((?:[^']|'')*)'", column_type or "")
    if not values or value in values:
        return None
    return "enum(" + ",".join("'" + v + "'" for v in values + [value]) + ")"


def run(conn):
    m0039 = _demo_parent_module()
    cur = conn.cursor()
    m0039.ensure_demo_accounts_table(cur)
    cur.execute("SHOW COLUMNS FROM `users` LIKE 'role'")
    row = cur.fetchone()
    new_type = enum_with(row[1] if row else "", ROLE)
    if new_type:
        cur.execute(f"ALTER TABLE `users` MODIFY `role` {new_type} NOT NULL")
    cur.execute("SELECT user_id FROM users WHERE username = %s", (USERNAME,))
    created = cur.fetchone() is None
    if created:
        cur.execute("INSERT INTO users (username, password_hash, role, student_id, full_name, permissions, is_active, default_password) "
                    "VALUES (%s, %s, %s, NULL, %s, '查看', 1, '')", (USERNAME, m0039.unusable_password(), ROLE, FULL_NAME))
    cur.execute("INSERT IGNORE INTO demo_accounts (username, note) VALUES (%s, %s)", (USERNAME, NOTE))
    conn.commit()
    print(f"   示範科主任帳號 {USERNAME}：{'已建立 (還沒設密碼)' if created else '已經存在，不動'}"
          + ("；users.role 加上「資管科主任」" if new_type else ""))
