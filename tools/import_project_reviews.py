"""抓資管科網站的「專題初審結果」「專題複評結果」公告，整理成 im_projects/review_results.json

公告內文只寫「詳如附件」，結果在附件 PDF (一個組別一份)。這支程式下載公告頁 → 抓 PDF 附件 → 拆成一列一組：
題目、組員 (只留遮蔽後的姓名，不存學號)、結果、審查意見，分成「初審」「複評」兩份資料。

用法：python tools/import_project_reviews.py            抓 ANNOUNCEMENTS 裡的公告，重寫 review_results.json
新的公告出來時，把網址加進 ANNOUNCEMENTS 再跑一次。
"""
import html
import io
import json
import os
import re
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "im_projects", "review_results.json")
BASE = "https://im.ukn.edu.tw"
# (種類, 公告標題, 公告網址)
ANNOUNCEMENTS = [
    ("初審", "115學年度專題初審結果", f"{BASE}/p/406-1028-43074,r16.php?Lang=zh-tw"),
    ("複評", "114學年專題二次複評結果公告", f"{BASE}/p/406-1028-42718,r16.php?Lang=zh-tw"),
]
RESULTS = ("修改後通過", "不通過", "通過")  # 長的先比對
STUDENT = re.compile(r"(\d{9})\s*([\u4e00-\u9fff]{2,4})")


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (smart-ukn importer)"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read()


def mask(name):
    """王博慶 → 王○慶；兩個字 → 王○"""
    return name[0] + "○" * max(len(name) - 2, 1) + (name[-1] if len(name) > 2 else "")


def attachments(page_html):
    """公告頁的 PDF 附件：[(檔名, 網址)]"""
    out = []
    for href, text in re.findall(r'<a[^>]+href="(/app/index\.php\?Action=downloadfile[^"]+)"[^>]*>(.*?)</a>', page_html, re.S):
        name = html.unescape(re.sub(r"<[^>]+>|\s+", "", text))
        if name.lower().endswith(".pdf"):
            out.append((name, BASE + html.unescape(href)))
    return out


def notice(page_html):
    """公告內文 (例：請「不通過」組別於 8 月 31 日前繳交…)，去掉「詳如附件」這種沒資訊的字"""
    m = re.search(r'<div class="mpgdetail">(.*?)</div>', page_html, re.S)
    text = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", m.group(1) if m else ""))).strip()
    return re.sub(r"^.*?(詳如附件|如附件)\s*", "", text).strip()


def parse_pdf(data):
    """一份結果 PDF → (組別, 學期, 各組列表)"""
    from pypdf import PdfReader
    text = "\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(data)).pages)
    group = next((g for g in ("資訊軟體開發組", "商務網站經營組") if g in text), "")
    term = (re.search(r"(\d{4})\s*學期", text) or [None, ""])[1]
    # 每一頁開頭重複的表頭拿掉
    text = re.sub(rf"{group}\s*\n\s*\d{{4}}\s*學期專題[^\n]*\n|序號[^\n]*\n", "\n", text)
    rows = []
    # 一組 = 「序號 題目」開頭，到下一個「序號」為止；序號後面一定接著組員學號 (中間可能夾題目)
    starts = [m for m in re.finditer(r"(?m)^\s*(\d{1,2})\s+(?=\S|\n)", text)
              if STUDENT.search(text[m.end():m.end() + 120])]
    for i, m in enumerate(starts):
        block = text[m.end(): starts[i + 1].start() if i + 1 < len(starts) else len(text)]
        first = STUDENT.search(block)
        title = re.sub(r"\s+", " ", block[:first.start()]).strip()
        members = [mask(n) for _, n in STUDENT.findall(block)]
        rest = block[[*STUDENT.finditer(block)][-1].end():]
        result = next((r for r in RESULTS if r in rest), "")
        comment = rest.replace(result, " ", 1) if result else rest
        comment = re.sub(r"\s*\n\s*", "", comment)  # PDF 換行斷在句子中間，接回來
        comment = re.sub(r"\s*(\d+)\.\s*", r"\n\1. ", comment).strip()  # 1. 2. 3. 分行
        rows.append({"no": int(m.group(1)), "title": title or "(未填題目)", "members": members,
                     "result": result, "comment": re.sub(r"[ \t]+", " ", comment)})
    return group, term, rows


def build():
    data = {"_comment": "tools/import_project_reviews.py 產生；組員只留遮蔽後姓名，不存學號", "初審": [], "複評": []}
    for kind, title, url in ANNOUNCEMENTS:
        page = fetch(url).decode("utf-8", errors="replace")
        for name, file_url in attachments(page):
            group, term, rows = parse_pdf(fetch(file_url))
            data[kind].append({"announcement": title, "url": url, "notice": notice(page), "file": name,
                               "group": group, "term": term, "teams": rows})
            print(f"{kind} {group} {term}：{len(rows)} 組")
    return data


if __name__ == "__main__":
    result = build()
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(result, fh, ensure_ascii=False, indent=1)
    print("已寫入", os.path.relpath(OUT, ROOT))
    sys.exit(0)
