"""一鍵移除 12/29 報告用的示範資料：報告後執行

    python tools/remove_demo_identity.py

1. 示範用身分別 (db_migrations/0035)：只刪 demo_identity_overrides 表裡的示範資料；students.identity_type 的真實資料完全不動。
   刪完之後 111534130 的身分別會變回「沒登記」(獎學金身分條件顯示「系統查不到，請自己勾選」)。
2. 示範帳號 (db_migrations/0039 起，記在 demo_accounts 表)：例如示範家長 p111534130、示範科主任 imchair。
   刪掉帳號；刪不掉 (還有別的資料連到這個帳號) 就改成停用，一樣登不進去。
資料庫連線沿用網站的 .env 設定，不會印出任何密碼。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def remove_identities(db):
    rows = db.fetch_db_rows("SELECT student_id, identity_type, note FROM demo_identity_overrides")
    if rows is None:
        print("沒有 demo_identity_overrides 表 (或連不上資料庫)，沒有要移除的示範身分別")
        return
    if not rows:
        print("示範身分別已經是空的，不用移除")
        return
    db.db_execute("DELETE FROM demo_identity_overrides")
    for r in rows:
        print(f"已移除示範身分別：{r['student_id']}（{r['note']}）")


def remove_accounts(db):
    rows = db.fetch_db_rows("SELECT username, note FROM demo_accounts")
    if rows is None:
        print("沒有 demo_accounts 表 (或連不上資料庫)，沒有要移除的示範帳號")
        return
    if not rows:
        print("示範帳號已經是空的，不用移除")
        return
    for r in rows:
        try:
            db.db_execute("DELETE FROM users WHERE username = %s", (r["username"],))
            deleted = True
        except Exception:  # 還有別的資料表用外鍵連到這個帳號
            deleted = False
        if not deleted:
            db.db_execute("UPDATE users SET is_active = 0 WHERE username = %s", (r["username"],))
            print(f"示範帳號 {r['username']} 還有資料連到它，改成停用（{r['note']}）")
        else:
            print(f"已移除示範帳號：{r['username']}（{r['note']}）")
        db.db_execute("DELETE FROM demo_accounts WHERE username = %s", (r["username"],))


def main(db=None):
    if db is None:
        import app as db  # 沿用網站的資料庫設定
    remove_identities(db)
    remove_accounts(db)
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
