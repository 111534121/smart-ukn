"""學校法規與表單頁每週自動檢查 (待辦「學校法規與表單頁每週自動檢查」)。

規章、表單、申請流程都是從試算表匯入的，學校官網改了不會自己更新。這裡每週把試算表裡的「來源頁」
(campus/source_pages.json，143 頁) 重新抓一次，比對頁面上的檔案與連結清單：
- 第一次抓 = 建立基準，不提醒
- 之後有「新增」或「移除」的連結，就列在後台「官網異動」讓管理員確認；**不會直接改資料庫**
- 管理員按「已處理」或「忽略」後，那筆就不再提醒 (基準更新成目前的樣子)
跟行事曆一樣是「有人打開才檢查、過期才重抓」：管理員打開後台這一頁時，距離上次檢查超過 7 天就在背景重抓。
"""
import hashlib
import json
import os
import re
import threading
import urllib.request
from datetime import datetime, timedelta
from html import unescape
from urllib.parse import urljoin

from flask import Blueprint, current_app, request

from .common import error, ok, require, store, now_str, current_user, SCHOOL_STAFF_AND_ADMIN_ROLES

bp = Blueprint("campus_source_watch", __name__)

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK_EVERY_DAYS = 7
FETCH_TIMEOUT = 15
LINK_RE = re.compile(r'<a\s[^>]*href\s*=\s*["\']([^"\']+)["\'][^>]*>(.*?)</a>', re.I | re.S)
# 只看「內容」連結：檔案 (405-)、文章頁 (406-)、PDF/Word/ODT 等附件；選單、頁首頁尾的連結每頁都一樣，不比
CONTENT_LINK_RE = re.compile(r"/p/40[56]-|\.(pdf|docx?|odt|xlsx?|ods|pptx?)(\?|$)", re.I)
_run_lock = threading.Lock()


def load_pages(use=None):
    """法規／表單頁清單；use="公告"、"課表"、"二技" 取每週自動更新另外要看的頁面 (不跟法規／表單頁混在一起比)"""
    with open(os.path.join(HERE, "source_pages.json"), encoding="utf-8") as f:
        return [p for p in json.load(f) if p.get("use") == use]


def state():
    return store.section("source_watch", lambda: {"last_run": None, "running": False, "snapshots": {}, "changes": [], "errors": {}})


def extract_links(html, base_url):
    """頁面上的內容連結 → {完整網址: 連結文字}"""
    links = {}
    for href, text in LINK_RE.findall(html or ""):
        url = urljoin(base_url, unescape(href.strip()))
        if CONTENT_LINK_RE.search(url):
            label = re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", "", text))).strip()
            # 同一個網址出現好幾次時保留第一次的名稱：學校網頁的「English」語言切換連結跟頁面自己同網址，不能蓋掉選單上的名稱
            links.setdefault(url, label[:120] or url)
    return links


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "SmartUKN-SourceWatch/1.0"})
    with urllib.request.urlopen(req, timeout=FETCH_TIMEOUT) as res:
        return res.read().decode("utf-8", errors="replace")


def compare(page, old, new, found_at):
    """同一頁兩次的連結清單 → 異動列表"""
    changes = []
    for url in new.keys() - old.keys():
        changes.append({"kind": "新增", "href": url, "text": new[url]})
    for url in old.keys() - new.keys():
        changes.append({"kind": "移除", "href": url, "text": old[url]})
    for c in changes:
        c.update(page=page["url"], sheet=page.get("sheet", ""), unit=page.get("unit", ""), found_at=found_at, status="待確認",
                 id=hashlib.sha1(f"{page['url']}|{c['kind']}|{c['href']}".encode()).hexdigest()[:12])
    return changes


def run_check(fetcher=fetch, pages=None):
    """抓每一頁、跟上次比對；回傳這次新發現的異動筆數"""
    if not _run_lock.acquire(blocking=False):
        return 0
    try:
        st = state()
        st["running"] = True
        store.save()
        found_at, added = now_str(), 0
        for page in pages or load_pages():
            try:
                links = extract_links(fetcher(page["url"]), page["url"])
            except Exception as e:  # 學校網站連不上、逾時：記下來，下次再試，不當成「全部被移除」
                st["errors"][page["url"]] = f"{found_at} {type(e).__name__}"
                continue
            st["errors"].pop(page["url"], None)
            old = st["snapshots"].get(page["url"])
            if old is not None:
                known = {c["id"] for c in st["changes"]}
                for c in compare(page, old, links, found_at):
                    if c["id"] not in known:
                        st["changes"].append(c)
                        added += 1
            st["snapshots"][page["url"]] = links
        st["last_run"] = found_at
        return added
    finally:
        st = state()
        st["running"] = False
        store.save()
        _run_lock.release()


def due():
    last = state().get("last_run")
    if not last:
        return True
    try:
        return datetime.now() - datetime.strptime(last, "%Y-%m-%d %H:%M:%S") >= timedelta(days=CHECK_EVERY_DAYS)
    except ValueError:
        return True


def start_background_check():
    if state().get("running"):
        return False
    threading.Thread(target=run_check, daemon=True).start()
    return True


@bp.route("/api/admin/source-watch", methods=["GET"])
@require(*SCHOOL_STAFF_AND_ADMIN_ROLES)
def overview():
    # 自動測試時不真的連學校網站 (要測就直接呼叫 run_check 並傳入假的 fetcher)
    started = start_background_check() if due() and not current_app.config.get("TESTING") else False
    st = state()
    pending = [c for c in st["changes"] if c["status"] == "待確認"]
    return ok(last_run=st.get("last_run"), running=bool(st.get("running")) or started, checking_now=started,
              pages=len(load_pages()), baseline_pages=len(st["snapshots"]), error_pages=len(st["errors"]),
              pending_count=len(pending), data=sorted(pending, key=lambda c: c["found_at"], reverse=True)[:200])


@bp.route("/api/admin/source-watch/run", methods=["POST"])
@require(*SCHOOL_STAFF_AND_ADMIN_ROLES)
def run_now():
    if current_app.config.get("TESTING"):  # 自動測試不真的連學校網站，也不在背景留下執行緒
        return ok(message="測試模式：不實際檢查")
    if not start_background_check():
        return error("正在檢查中，請稍後再看結果", 409)
    return ok(message=f"開始檢查 {len(load_pages())} 個學校網頁，約需幾分鐘，完成後重新整理這一頁")


@bp.route("/api/admin/source-watch/<change_id>", methods=["PUT"])
@require(*SCHOOL_STAFF_AND_ADMIN_ROLES)
def resolve(change_id):
    status = str((request.get_json(silent=True) or {}).get("status") or "")
    if status not in ("已處理", "忽略"):
        return error("狀態只能是「已處理」或「忽略」")
    with store.lock:
        c = next((x for x in state()["changes"] if x["id"] == change_id), None)
        if not c:
            return error("找不到這筆異動", 404)
        c.update(status=status, resolved_by=(current_user() or {}).get("full_name", ""), resolved_at=now_str())
        store.save()
    return ok(message=f"已標記為「{status}」", data=c)
