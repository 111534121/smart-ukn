"""12/27：seed_report_demo.py 直接執行要拒絕，不能把「【示範】」缺曠資料建回來。"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_running_seed_report_demo_is_refused():
    proc = subprocess.run([sys.executable, str(ROOT / "seed_report_demo.py")], cwd=str(ROOT),
                          capture_output=True, text=True, encoding="utf-8", timeout=120,
                          env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8"})
    assert proc.returncode != 0
    assert "這支會建立示範缺曠資料，已停用" in proc.stdout
