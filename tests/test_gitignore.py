"""有真實資料、密鑰、舊網址的檔案不能被推上 GitHub (用 git check-ignore 實際確認)"""
import os
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MUST_IGNORE = (
    ".env",                                    # 密鑰
    "db_backups/before_sync_20261227.json.gz",  # 套用更新檔前的資料庫備份 (真實成績、帳號)
    "logs/start_public.log",                    # 看守程式紀錄 (有舊網址)
    "logs/start_public.log.1",                  # 不是 .log 結尾的也要擋：整個 logs/ 都不上傳
    "data/campus_store.json",                   # 本機資料
)


def test_private_files_are_ignored():
    for path in MUST_IGNORE:
        r = subprocess.run(["git", "check-ignore", "-q", "--no-index", path], cwd=ROOT)
        assert r.returncode == 0, f"{path} 沒有被 .gitignore 擋住"


def test_nothing_private_is_tracked():
    tracked = subprocess.check_output(["git", "ls-files", "logs", "db_backups", ".env"], cwd=ROOT, text=True)
    assert tracked.strip() == ""
