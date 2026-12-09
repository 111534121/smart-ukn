"""找一個能跑 JavaScript 的執行檔：優先用 Node.js；沒裝的話借用 VS Code 內建的 Node (Electron)。

組員電腦大多沒裝 Node.js，但都有 VS Code，VS Code 的 Code.exe 設定 ELECTRON_RUN_AS_NODE=1
就等於一個 Node.js，可以拿來檢查 JS 語法、跑 tests/*.js。都找不到時回傳 None (呼叫端自己略過)。
"""
import glob
import os
import shutil


def find_node():
    node = shutil.which("node")
    if node:
        return node
    candidates = [
        os.path.expandvars(r"%LOCALAPPDATA%\Programs\Microsoft VS Code\Code.exe"),
        r"C:\Program Files\Microsoft VS Code\Code.exe",
        "/Applications/Visual Studio Code.app/Contents/MacOS/Electron",
        "/usr/share/code/code",
    ]
    candidates += glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\Programs\cursor\Cursor.exe"))
    for path in candidates:
        if os.path.isfile(path):
            os.environ["ELECTRON_RUN_AS_NODE"] = "1"  # 讓 Electron 當成 Node.js 跑
            return path
    return None
