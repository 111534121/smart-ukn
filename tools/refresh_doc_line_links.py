"""把文件裡「[檔案:行號](路徑#L行號) `名稱`」這種連結的行號更新成現在程式的位置。

程式一直在改，文件裡寫死的行號會越來越不準；這支會照連結旁邊寫的函式名稱、id 或 API 路徑，
到現在的程式裡找出正確的行號再改回文件。找不到的會列出來，行號不動。

用法：python tools/refresh_doc_line_links.py docs/檔案位置總覽_依使用者分類.md
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LINK = re.compile(r"\[([^\]]*?):(\d+)\]\(([^)#\s]+)#L(\d+)\)")
NEAR = re.compile(r"`([^`]+)`")
ROUTE = re.compile(r"(/api/[\w\-/<>:]+|/[\w\-]+)")


def find_line(lines, hint):
    """依提示 (函式名、id、API 路徑) 找定義所在行號 (1 起算)；找不到回 None"""
    name = hint.strip().rstrip("()").strip()
    if not name:
        return None
    esc = re.escape(name)
    patterns = [
        rf"^\s*(async\s+)?def\s+{esc}\s*\(", rf"\b(async\s+)?function\s+{esc}\s*\(", rf"^\s*(const|let|var)\s+{esc}\s*=",
        rf"^\s*{esc}\s*=", rf"""id=["']{esc}["']""", rf"""@\w+\.route\(\s*["']{esc}["']""", rf"""["']{esc}["']""",
        rf"""@\w+\.route\(\s*["']{esc}""",  # API 路徑只寫到前半段 (例如 /api/student/graduation → .../dashboard)
        rf">\s*{esc}\s*<",  # 後台選單的文字 (例如「行政處室總覽」)
    ]
    for pat in patterns:
        rx = re.compile(pat)
        for i, line in enumerate(lines, 1):
            if rx.search(line):
                return i
    return None


def refresh(doc_path):
    doc_path = Path(doc_path)
    text = doc_path.read_text(encoding="utf-8")
    cache, changed, missing = {}, 0, []

    def lines_of(rel):
        p = (doc_path.parent / rel).resolve()
        if p not in cache:
            cache[p] = p.read_text(encoding="utf-8", errors="replace").splitlines() if p.exists() else None
        return cache[p]

    out = []
    for raw in text.splitlines(keepends=True):
        def fix(m):
            nonlocal changed
            label, _, rel, old = m.groups()
            lines = lines_of(rel)
            if lines is None:
                missing.append(f"{rel} (檔案不存在)")
                return m.group(0)
            after = raw[m.end():m.end() + 120]
            before_route = raw[max(0, m.start() - 160):m.start()]
            cell_before = before_route.split("|")[-1]
            # 名稱可能寫在連結後面 (`serve_index()`) 或前面 (`loadDashboard()` [index.html:2592])
            hints = (NEAR.findall(re.split(r"\||\[", after)[0])[:2] + NEAR.findall(cell_before)[-1:]
                     + ROUTE.findall(cell_before)[-1:])
            # 表格第一欄的功能名稱 (去掉表情符號)，用來找後台選單文字
            first_cell = raw.strip().strip("|").split("|")[0] if raw.lstrip().startswith("|") else ""
            label_text = re.sub(r"^[^\w\u4e00-\u9fff]+", "", first_cell.strip())
            if label_text:
                first = re.sub(r"[（(].*$", "", label_text.split("、")[0]).strip()
                hints += [label_text, first]
            new = next((n for n in (find_line(lines, h) for h in hints) if n), None)
            if not new:
                if int(old) > len(lines):
                    missing.append(f"{rel}#L{old} (超過檔案長度，旁邊沒有可以找的名稱)")
                else:
                    missing.append(f"{rel}#L{old} 「{(hints or [''])[0]}」")
                return m.group(0)
            if str(new) != old:
                changed += 1
            return f"[{label}:{new}]({rel}#L{new})"
        out.append(LINK.sub(fix, raw))
    doc_path.write_text("".join(out), encoding="utf-8")
    return changed, missing


if __name__ == "__main__":
    changed, missing = refresh(sys.argv[1] if len(sys.argv) > 1 else ROOT / "docs" / "檔案位置總覽_依使用者分類.md")
    print(f"更新 {changed} 個行號")
    for m in missing:
        print("  找不到：", m)
