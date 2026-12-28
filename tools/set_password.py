"""在終端機重設帳號密碼 (密碼自己輸入，畫面不顯示、不寫進 log、不存明文)。

    python tools/set_password.py cs                     重設 cs 的密碼
    python tools/set_password.py cs --create-assistant  cs 不存在時，照科助權限建立 (角色「科助」、資管科)

密碼規則跟登入頁一樣：只能用半形數字，6～20 碼。
寫進 MySQL 的 users 表 (MySQL 沒開時寫本機 SQLite)，存 werkzeug 雜湊。
"""
import argparse
import getpass
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

ASSISTANT = {"role": "科助", "full_name": "資管科科助", "office": ""}
PASSWORD_RE = re.compile(r"[0-9]{6,20}")


def ask_password(prompt=getpass.getpass):
    for _ in range(3):
        first = prompt("新密碼 (半形數字 6～20 碼，輸入時不會顯示)：")
        if not PASSWORD_RE.fullmatch(first):
            print("格式不對：只能用半形數字，6～20 碼")
            continue
        if prompt("再輸入一次：") != first:
            print("兩次不一樣，請重新輸入")
            continue
        return first
    sys.exit("輸入失敗 3 次，沒有改任何東西")


def run(username, create=False, prompt=getpass.getpass, db=None):
    from werkzeug.security import generate_password_hash
    if db is None:
        import admin_db as db
    username = username.strip()
    user = db.query_one("SELECT user_id, username, role, full_name, is_active FROM users WHERE username = %s", (username,))
    if not user and not create:
        sys.exit(f"找不到帳號 {username}；要照科助權限建立請加 --create-assistant")
    if user:
        print(f"帳號：{user['username']}（{user['full_name']}，角色 {user['role']}，{'啟用中' if user['is_active'] else '已停用'}）")
    else:
        print(f"帳號 {username} 不存在，將建立：角色 {ASSISTANT['role']}、名稱 {ASSISTANT['full_name']}")
    hashed = generate_password_hash(ask_password(prompt))
    if user:
        db.execute_db("UPDATE users SET password_hash = %s, default_password = '' WHERE user_id = %s", (hashed, user["user_id"]))
        print(f"✓ 已重設 {username} 的密碼" + ("" if user["is_active"] else "（這個帳號目前停用中，要到後台啟用才能登入）"))
    else:
        db.execute_db("INSERT INTO users (username, password_hash, role, full_name, office, permissions, can_manage_dorm, is_active, default_password) "
                      "VALUES (%s, %s, %s, %s, %s, '', 0, 1, '')", (username, hashed, ASSISTANT["role"], ASSISTANT["full_name"], ASSISTANT["office"]))
        print(f"✓ 已建立 {username}（科助）並設定密碼")
    print("網站不用重開，直接用新密碼登入。")


def main(argv=None):
    parser = argparse.ArgumentParser(description="重設帳號密碼")
    parser.add_argument("username")
    parser.add_argument("--create-assistant", action="store_true", help="帳號不存在時照科助權限建立")
    args = parser.parse_args(argv)
    run(args.username, args.create_assistant)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
