"""一鍵移除示範用身分別 (db_migrations/0035)：12/29 報告後執行

    python tools/remove_demo_identity.py

只刪 demo_identity_overrides 表裡的示範資料；students.identity_type 的真實資料完全不動。
刪完之後 111534130 的身分別會變回「沒登記」(獎學金身分條件顯示「系統查不到，請自己勾選」)。
資料庫連線沿用網站的 .env 設定，不會印出任何密碼。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def main():
    import app  # 沿用網站的資料庫設定
    rows = app.fetch_db_rows("SELECT student_id, identity_type, note FROM demo_identity_overrides")
    if rows is None:
        print("連不上資料庫或沒有 demo_identity_overrides 表，沒有要移除的示範身分別")
        return 1
    if not rows:
        print("示範身分別已經是空的，不用移除")
        return 0
    app.db_execute("DELETE FROM demo_identity_overrides")
    for r in rows:
        print(f"已移除示範身分別：{r['student_id']}（{r['note']}）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
