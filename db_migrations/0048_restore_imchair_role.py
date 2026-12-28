"""2026-12-27：imchair 的角色被清成空白，改回「資管科主任」；可重跑

原因：admin_db.init_mysql_schema() 每次開網站都用固定清單 MODIFY users.role，清單裡沒有 0040 加的「資管科主任」，
MariaDB 就把 imchair 的角色默默改成空白 (專題期中「科主任複審」因此簽不了)。程式已改成只補選項不刪，這裡把資料修回來。
只動 imchair 且角色是空白的那一筆，其他帳號、已設好的密碼都不動。
"""
import importlib.util
import os

USERNAME = "imchair"
ROLE = "資管科主任"


def _m0040():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "0040_demo_imchair.py")
    spec = importlib.util.spec_from_file_location("m0040", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def run(conn):
    cur = conn.cursor()
    cur.execute("SHOW TABLES LIKE 'users'")
    if not cur.fetchone():
        return
    cur.execute("SHOW COLUMNS FROM `users` LIKE 'role'")
    row = cur.fetchone()
    role_type = row[1] if row else ""
    if isinstance(role_type, (bytes, bytearray)):
        role_type = role_type.decode("utf-8")
    new_type = _m0040().enum_with(role_type, ROLE)
    if new_type:
        cur.execute(f"ALTER TABLE `users` MODIFY `role` {new_type} NOT NULL")
    cur.execute("UPDATE users SET role = %s WHERE username = %s AND (role = '' OR role IS NULL)", (ROLE, USERNAME))
    fixed = cur.rowcount
    conn.commit()
    print(f"   {USERNAME} 角色：" + ("改回「資管科主任」" if fixed else "不用改 (沒有這個帳號或角色本來就有值)"))
