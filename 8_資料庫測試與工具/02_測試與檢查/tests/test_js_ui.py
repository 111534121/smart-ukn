"""跑 tests/ 底下的前端 JS 測試 (test_*.js)。

以前這些只能手動 `node tests/xxx.js`，組員電腦沒裝 Node.js 就一直沒人跑，結果測試裡的假 DOM 過期了都沒發現。
現在接進 pytest：有 Node.js 用 Node.js，沒有就借 VS Code 內建的；兩個都沒有才略過。
"""
import glob
import os
import subprocess

import pytest

from js_runtime import find_node

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JS_TESTS = sorted(glob.glob(os.path.join(ROOT, "tests", "test_*.js")))


@pytest.mark.parametrize("path", JS_TESTS, ids=[os.path.basename(p) for p in JS_TESTS])
def test_frontend_js(path):
    node = find_node()
    if not node:
        pytest.skip("沒有 Node.js 也沒有 VS Code，無法執行前端 JS 測試")
    p = subprocess.run([node, path], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
    assert p.returncode == 0, (p.stdout + p.stderr)[-3000:]
