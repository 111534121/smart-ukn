"""依使用者分類的檔案資料夾：把每種使用者 (學生、家長、老師…) 用到的程式「複製」到各自的資料夾，方便查看與報告。

資料來源是 docs/檔案位置總覽_依使用者分類.md：每一章 (## 1. 學生 …) 是一個使用者資料夾，
章裡表格的每一列 (一個功能) 是使用者資料夾下的一個功能資料夾，例如 1_學生/05_選課檢查/。
功能資料夾裡放那一列連到的程式副本 + 說明.md (連結指向資料夾裡的副本，點了會跳到那一行)。
第 9 章 (資料庫、測試、工具、文件) 依小標題分資料夾。

只是副本，專案本身不會被搬動；同一個檔案若好幾種使用者都會用到，每個資料夾都會放一份。
輸出資料夾每次都整個重建 (只會刪除自己產生過、裡面有 .build_role_folders 標記的資料夾)。

用法：python tools/build_role_folders.py "<輸出資料夾>"
"""
import os
import re
import shutil
import stat
import time
import subprocess
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "檔案位置總覽_依使用者分類.md"
MARKER = ".build_role_folders"

# 文件的章節編號 → 資料夾名稱；0 (架構) 與 9 (老師常問) 放在最外層的「總覽.md」
# 「教職員」原本是獨立的第 4 章，因為跟行政人員是同一套權限/同一批身分，已經併進第 4 章「行政人員後台」裡
FOLDERS = {
    "1": "1_學生",
    "2": "2_家長",
    "3": "3_老師",
    "4": "4_行政人員後台",
    "5": "5_系統管理員",
    "6": "6_訪客",
    "7": "7_所有人共用",
    "8": "8_資料庫測試與工具",
}
LINK = re.compile(r"\]\((?!https?:)([^)#\s]+)(#L\d+)?\)")


def tracked_files():
    """只複製有進版控的檔案 (不含 data/ 的學生資料、上傳檔案)"""
    out = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, check=True).stdout
    return {p for p in out.decode("utf-8").split("\0") if p}


def split_sections(text):
    """回傳 {章節編號: 章節內容}，以 '## 數字.' 開頭切開"""
    parts = re.split(r"(?m)^(?=## \d+\.)", text)
    sections = {}
    for part in parts:
        m = re.match(r"## (\d+)\.", part)
        if m:
            sections[m[1]] = part.strip() + "\n"
    return sections


def doc_link_to_repo_path(link):
    """文件裡的連結是相對於 docs/ 的 (例如 ../static/js/x.js)，轉成專案內路徑"""
    link = link.replace("\\_", "_")
    return (DOC.parent / link).resolve().relative_to(ROOT).as_posix()


def copy_into(dest_root, repo_path, tracked):
    """把專案內的一個檔案或資料夾 (只取有進版控的) 複製到功能資料夾。
    檔案直接放在功能資料夾裡 (同名時用完整路徑當檔名，例如兩個 __init__.py → 第二個叫 retake___init__.py)；
    資料夾 (例如 tests/) 整個放成子資料夾。回傳 {專案路徑: 功能資料夾裡的相對位置}"""
    placed = {}
    if repo_path in tracked:
        name = Path(repo_path).name
        if (dest_root / name).exists():
            name = repo_path.replace("/", "_")
        shutil.copy2(ROOT / repo_path, dest_root / name)
        placed[repo_path] = name
        return placed
    prefix = repo_path.rstrip("/") + "/"
    base = Path(repo_path.rstrip("/")).name
    for f in sorted(tracked):
        if f.startswith(prefix):
            rel = f"{base}/{f[len(prefix):]}"
            target = dest_root / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / f, target)
            placed[f] = rel
    if placed:
        placed[repo_path] = base
    return placed


def clean_name(text):
    """表格第一欄 → 資料夾名稱：去掉連結、反引號、emoji 與 Windows 不能用的字元"""
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"[`*]", "", text)
    # 中文保留；emoji、emoji 的變體選擇字元 (FE0F)、零寬連接字 (200D) 等看不見的字元去掉
    text = "".join(ch for ch in text if (ord(ch) < 0x2190 or 0x2E80 <= ord(ch) < 0x1F000)
                   and not 0xFE00 <= ord(ch) <= 0xFE0F and unicodedata.category(ch) != "Cf")
    text = re.sub(r'[\\/]', " ", text)
    text = re.sub(r'[:*?"<>|]', "", text)
    text = re.sub(r"\s+", " ", text).replace(" 、", "、").replace("、 ", "、").strip(" 、")
    if len(text) > 24 and "（" in text:  # 太長就去掉括號裡的補充說明
        text = text.split("（")[0]
    return text[:40].rstrip(" 、（(") or "其他"


def table_rows(body):
    """章節裡的表格列 (略過表頭與分隔線)，連同它上面最近的 ### 小標題：[(小標題, 欄位list, 原始列), ...]"""
    rows, sub, header_seen = [], "", False
    for line in body.splitlines():
        if line.startswith("### "):
            sub, header_seen = line[4:].strip(), False
        elif line.startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if set(line.replace("|", "").strip()) <= set("-: "):
                header_seen = True
                continue
            if header_seen:
                rows.append((sub, cells, line))
        else:
            header_seen = False if not line.strip() else header_seen
    return rows


def remove_tree(path, tries=10):
    """刪掉舊的輸出。桌面在 OneDrive 裡，同步中或資料夾正在檔案總管 / VS Code 開著時會暫時被鎖住，
    所以拿掉唯讀屬性、等一下再試；試完還刪不掉就停下來，請使用者關掉那個資料夾再跑"""
    def retry(func, p, _exc):
        os.chmod(p, stat.S_IWRITE)
        for _ in range(tries):
            try:
                return func(p)
            except PermissionError:
                time.sleep(0.5)
        raise
    for attempt in range(3):
        try:
            shutil.rmtree(path, onexc=retry) if sys.version_info >= (3, 12) else shutil.rmtree(path, onerror=retry)
            return
        except PermissionError as e:
            if attempt == 2:
                sys.exit(f"刪不掉舊的 {e.filename}：請先關掉檔案總管 / VS Code 裡開著的這個資料夾，再重跑一次")
            time.sleep(2)


def build(out_dir):
    out_dir = Path(out_dir)
    if out_dir.exists():
        if not (out_dir / MARKER).exists():
            sys.exit(f"{out_dir} 已存在但不是本工具產生的，為了安全不刪除，請換一個資料夾")
        remove_tree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / MARKER).write_text("由 tools/build_role_folders.py 產生，每次重建時整個資料夾會被刪掉重做\n", encoding="utf-8")

    text = DOC.read_text(encoding="utf-8")
    tracked = tracked_files()
    sections = split_sections(text)
    # 總覽.md 在最外層，旁邊沒有程式副本：連結改成純文字 (檔名還在，要找就到各資料夾或原專案)
    unlink = lambda s: re.sub(r"\[([^\]]+)\]\((?!https?:)[^)]+\)", r"\1", s)
    head = unlink(text.split("\n## 1.")[0])
    summary = [head.rstrip(), "", "## 資料夾", ""]
    for num, folder in FOLDERS.items():
        body = sections.get(num)
        if not body:
            continue
        dest = out_dir / folder
        dest.mkdir()
        title = body.splitlines()[0].lstrip("# ").strip()
        # 第 9 章 (資料庫、測試、工具、文件) 用小標題分資料夾；其他章每一列 (一個功能) 一個資料夾
        groups = {}
        for sub, cells, line in table_rows(body):
            key = sub if num == "8" else clean_name(cells[0])
            groups.setdefault(key, {"cells": [], "lines": [], "header": None})
            groups[key]["lines"].append(line)
            groups[key]["cells"].append(cells)
        header = next((l for l in body.splitlines() if l.startswith("|")), "")
        sep = "|" + "---|" * (header.count("|") - 1)
        index, total = [], 0
        for i, (name, g) in enumerate(groups.items(), 1):
            fdir = dest / f"{i:02d}_{clean_name(name)}"
            fdir.mkdir()
            placed = {}
            for line in g["lines"]:
                for link, _ in LINK.findall(line):
                    try:
                        p = doc_link_to_repo_path(link)
                    except ValueError:
                        continue
                    if p not in placed:
                        placed.update(copy_into(fdir, p, tracked))
            total += sum(1 for k in placed if k in tracked)

            def relink(m):
                p = doc_link_to_repo_path(m[1])
                return f"]({placed[p]}{m[2] or ''})" if p in placed else f"](#{m[1]})"
            note = [f"# {title} › {name}", "",
                    "> 這個資料夾裡的程式檔是副本，點下面的連結會打開副本並跳到那一行。原本的位置寫在連結文字裡。", "",
                    header, sep, *[LINK.sub(relink, l) for l in g["lines"]], ""]
            if not placed:
                note += ["這個功能跟學生共用同一套程式，請看 `1_學生` 資料夾裡同名的功能。", ""]
            if placed:
                note += ["## 原本在專案裡的位置", "", *[f"- `{k}`" for k in placed if k in tracked], ""]
            (fdir / "說明.md").write_text("\n".join(note), encoding="utf-8")
            index.append(f"- [{fdir.name}]({fdir.name}/說明.md)")
        # 使用者資料夾的說明.md：功能清單 + 這一章原本的內容 (連結改成純文字，檔案在各功能資料夾裡)
        (dest / "說明.md").write_text("\n".join([f"# {title}", "", "## 功能資料夾", "", *index, "", "---", "",
                                                  unlink(body)]), encoding="utf-8")
        summary.append(f"- [{folder}]({folder}/說明.md)：{title}（{len(groups)} 個功能、{total} 個檔案）")
        print(f"{folder}: {len(groups)} 個功能、{total} 個檔案")
    if "9" in sections:
        summary += ["", unlink(sections["9"])]
    summary += ["", "> 這些都是副本，只是方便查看。要改程式請改原本專案資料夾裡的檔案。"]
    (out_dir / "總覽.md").write_text("\n".join(summary) + "\n", encoding="utf-8")
    print(f"完成：{out_dir}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    build(sys.argv[1])
