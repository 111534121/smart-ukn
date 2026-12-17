"""全站 API 亂打測試：每種身分 × 每支 API × 各種錯誤格式的輸入，都不可以回 500。

實際的亂打程式在 tools/api_fuzz.py (說明也在那裡)。這裡用「另開一個 Python 行程」跑它，
因為亂打會改到記憶體裡的示範帳號 / 密碼，放在同一個行程會害後面的測試登入失敗。
"""
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_no_api_crashes_on_bad_input():
    p = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "api_fuzz.py"), "--json"], cwd=ROOT,
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)
    lines = (p.stdout or "").strip().splitlines()
    assert lines, f"tools/api_fuzz.py 沒有輸出：\n{(p.stderr or '')[-3000:]}"
    result = json.loads(lines[-1])
    assert result["calls"] > 10000, f"只打了 {result['calls']} 次，API 清單可能沒載入"
    crashes = result["crashes"]
    assert not crashes, f"{len(crashes)} 個 API 收到錯誤格式會當掉 (應該回 400 說明原因)：\n" + "\n".join(
        f"  {c['method']} {c['rule']}\n      {c['problem']}\n      例：{c['example']}" for c in crashes)
