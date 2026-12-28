"""沿用主任的原 user_id 與密碼。未設定密碼時請用 tools/set_password.py im。"""


def run(conn):
    cur = conn.cursor()
    try:
        cur.execute("SELECT username, role FROM users WHERE username IN (%s, %s)", ("imchair", "im"))
        users = dict(cur.fetchall())
        if users.get("imchair") != "資管科主任":
            return
        if "im" in users:
            raise RuntimeError("im 已存在，未變更主任帳號")
        cur.execute("UPDATE users SET username=%s WHERE username=%s AND role=%s",
                    ("im", "imchair", "資管科主任"))
        conn.commit()
    finally:
        cur.close()
