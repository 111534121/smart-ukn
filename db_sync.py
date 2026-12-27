"""
資料庫自動同步：讓每個組員的本機 MySQL 都有別人新增的資料表與共用資料

做法 (migration)：
- 每次改資料庫結構或共用資料，就在 db_migrations/ 新增一個「編號_說明」的更新檔，跟程式一起 commit：
    0001_online_systems.sql        純 SQL，可以有多個敘述 (每個敘述以分號結尾)
    0002_campus_data.py            Python，裡面寫 def run(conn)，適合大量資料或要判斷的情況
- 資料庫裡的 schema_migrations 表記錄每個更新檔套用過沒；套用過的不會再跑
- 執行 python app.py 時自動呼叫 sync()：有沒套用的更新檔 → 先把整個資料庫備份到 db_backups/ → 依編號套用
- 也可以手動：python db_sync.py          (套用)
             python db_sync.py --status (只看哪些還沒套用)

更新檔要寫成「重跑也不會出事」(CREATE TABLE IF NOT EXISTS、INSERT IGNORE、ON DUPLICATE KEY UPDATE)，
因為組員可能已經用別的方式 (例如重新匯入 smart_ukn.sql) 拿到同樣的東西。
MySQL 沒開時安靜略過，不影響網站用示範資料啟動。
"""
import gzip
import hashlib
import importlib.util
import json
import os
import re
import sys
from datetime import datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
MIGRATIONS_DIR = os.path.join(ROOT, "db_migrations")
BACKUP_DIR = os.path.join(ROOT, "db_backups")
NAME_RE = re.compile(r"^(\d{4})_[\w\-]+\.(sql|py)$")


def migration_files():
    """db_migrations/ 底下依編號排序的更新檔 (檔名不符「4 位數編號_說明.sql/.py」的會被略過)"""
    if not os.path.isdir(MIGRATIONS_DIR):
        return []
    return sorted(f for f in os.listdir(MIGRATIONS_DIR) if NAME_RE.match(f))


def split_sql(text):
    """把 .sql 檔拆成一個個敘述：去掉 -- 註解，以行尾分號為界 (字串裡的分號不會被誤切)"""
    statements, buf = [], []
    for line in text.splitlines():
        if line.strip().startswith("--") or not line.strip():
            continue
        buf.append(line)
        if line.rstrip().endswith(";"):
            statements.append("\n".join(buf).rstrip().rstrip(";"))
            buf = []
    if "".join(buf).strip():
        statements.append("\n".join(buf))
    return statements


def checksum(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()[:16]


def connect():
    try:
        from dotenv import load_dotenv
        load_dotenv(os.path.join(ROOT, ".env"))
    except ImportError:
        pass
    import mysql.connector
    return mysql.connector.connect(host=(os.getenv("DB_HOST") or "127.0.0.1"), user=(os.getenv("DB_USER") or "root"),
                                   password=os.getenv("DB_PASSWORD", ""), database=(os.getenv("DB_NAME") or "smart_ukn"),
                                   port=int(os.getenv("DB_PORT") or 3306), charset="utf8mb4", connection_timeout=3)


def applied(conn):
    cur = conn.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS schema_migrations ("
                " filename VARCHAR(150) NOT NULL PRIMARY KEY,"
                " checksum VARCHAR(16) NOT NULL DEFAULT '',"
                " applied_at DATETIME NOT NULL"
                ") ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='db_sync.py 已套用的資料庫更新檔'")
    cur.execute("SELECT filename FROM schema_migrations")
    return {r[0] for r in cur.fetchall()}


def backup(conn):
    """套用前把整個資料庫的每張表倒成 JSON (gzip) 放 db_backups/，出事可以對照還原；不依賴 mysqldump 有沒有裝"""
    os.makedirs(BACKUP_DIR, exist_ok=True)
    cur = conn.cursor(dictionary=True)
    cur.execute("SHOW TABLES")
    tables = [list(r.values())[0] for r in cur.fetchall()]
    dump = {}
    for t in tables:
        cur.execute(f"SELECT * FROM `{t}`")
        dump[t] = cur.fetchall()
    path = os.path.join(BACKUP_DIR, f"before_sync_{datetime.now():%Y%m%d_%H%M%S}.json.gz")
    with gzip.open(path, "wt", encoding="utf-8") as f:
        json.dump(dump, f, ensure_ascii=False, default=str)
    return path


def run_one(conn, filename):
    path = os.path.join(MIGRATIONS_DIR, filename)
    if filename.endswith(".sql"):
        cur = conn.cursor()
        with open(path, encoding="utf-8-sig") as f:
            for stmt in split_sql(f.read()):
                cur.execute(stmt)
        conn.commit()
    else:
        spec = importlib.util.spec_from_file_location(f"migration_{filename[:4]}", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        module.run(conn)  # 由更新檔自己 commit / rollback
    cur = conn.cursor()
    cur.execute("INSERT INTO schema_migrations (filename, checksum, applied_at) VALUES (%s, %s, %s) "
                "ON DUPLICATE KEY UPDATE checksum=VALUES(checksum), applied_at=VALUES(applied_at)",
                (filename, checksum(path), datetime.now()))
    conn.commit()


def pending(conn=None):
    own = conn is None
    conn = conn or connect()
    try:
        done = applied(conn)
        return [f for f in migration_files() if f not in done]
    finally:
        if own:
            conn.close()


def sync(log=print):
    """套用所有還沒套用的更新檔；回傳 (套用了哪些, 備份檔路徑)。MySQL 連不上回傳 None"""
    try:
        conn = connect()
    except Exception:
        log("ℹ️ 資料庫同步：MySQL 沒開，略過 (開好 MySQL 後重開網站就會自動補上)")
        return None
    try:
        todo = pending(conn)
        if not todo:
            log(f"✅ 資料庫同步：已是最新 (共 {len(migration_files())} 個更新檔都套用過)")
            return [], None
        log(f"🔄 資料庫同步：有 {len(todo)} 個更新要套用：{', '.join(todo)}")
        path = backup(conn)
        log(f"   已先備份目前資料庫 → {os.path.relpath(path, ROOT)}")
        for f in todo:
            try:
                run_one(conn, f)
            except Exception as e:
                conn.rollback()
                log(f"❌ 資料庫同步：{f} 套用失敗，停在這裡 (前面的已套用，之後重開會從這個再試)：{e}")
                return todo[:todo.index(f)], path
            log(f"   ✔ {f}")
        log(f"✅ 資料庫同步：已更新 {len(todo)} 項")
        return todo, path
    finally:
        conn.close()


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if "--status" in sys.argv:
        try:
            todo = pending()
        except Exception as e:
            sys.exit(f"連不上 MySQL：{e}")
        print("全部都套用過了" if not todo else "還沒套用：\n  " + "\n  ".join(todo))
    else:
        sync()
