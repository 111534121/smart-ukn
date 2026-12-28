"""自動化腳本共用的「抓學校網頁」工具：只用 Python 內建套件。

- User-Agent 標明是學生專題
- 兩次請求至少間隔 1 秒。學校各處室網站 (*.ukn.edu.tw) 共用同一台主機，算同一個網站、一次只開一條連線，
  不造成學校負擔
- 斷線、逾時、伺服器忙碌 (5xx、429) 會再試 2 次；404 這類明確的回答不重試
- 憑證一律照常驗證。課表系統 (ec.ukn.edu.tw) 只支援較舊的加密方式、二技平台的憑證少一個選用欄位，
  Python 預設都會直接斷線，所以把可接受的加密方式放寬到跟一般瀏覽器相同
"""
import http.cookiejar
import ssl
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

USER_AGENT = "SmartUKN-StudentProject/1.0 (UKN student project; weekly data check)"
MIN_INTERVAL = 1.1
RETRIES = 2
MAX_BYTES = 20 * 1024 * 1024


class FetchError(Exception):
    """抓不到網頁；status 是 HTTP 狀態碼，連不上時是 None"""

    def __init__(self, message, status=None):
        super().__init__(message)
        self.status = status


def ssl_context():
    ctx = ssl.create_default_context()
    ctx.set_ciphers("DEFAULT:ECDHE-RSA-AES256-SHA:ECDHE-RSA-AES128-SHA")
    ctx.verify_flags &= ~getattr(ssl, "VERIFY_X509_STRICT", 0)
    return ctx


def site_of(url):
    """要一起排隊的單位：學校各處室算同一個，其他網站看主機名稱"""
    host = (urllib.parse.urlsplit(url).hostname or "").lower()
    return "ukn.edu.tw" if host == "ukn.edu.tw" or host.endswith(".ukn.edu.tw") else host


class Fetcher:
    """fetcher.text(網址)、fetcher.raw(網址)；同一個 Fetcher 會記住 cookie (課表系統需要)"""

    def __init__(self, interval=MIN_INTERVAL, retries=RETRIES, timeout=25, sleep=time.sleep, opener=None):
        self.interval, self.retries, self.timeout, self.sleep = interval, retries, timeout, sleep
        self.opener = opener or urllib.request.build_opener(
            urllib.request.HTTPSHandler(context=ssl_context()),
            urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
        self._last, self._lock = {}, threading.Lock()

    def _wait(self, site):
        with self._lock:
            now = time.monotonic()
            due = max(now, self._last.get(site, 0) + self.interval)
            self._last[site] = due
        if due > now:
            self.sleep(due - now)

    def raw(self, url, data=None, limit=MAX_BYTES):
        parts = urllib.parse.urlsplit(url)
        if parts.scheme not in ("http", "https") or not parts.hostname:
            raise FetchError("網址格式不對")
        url = urllib.parse.quote(url, safe="%/:=&?~#+!$,;'@()*[]")  # 網址裡有中文檔名也能抓
        body = urllib.parse.urlencode(data).encode() if data is not None else None
        error = None
        for attempt in range(self.retries + 1):
            if attempt:
                self.sleep(5 * attempt)
            self._wait(site_of(url))
            try:
                req = urllib.request.Request(url, body, {"User-Agent": USER_AGENT, "Accept": "*/*"})
                with self.opener.open(req, timeout=self.timeout) as res:
                    return res.read(limit)
            except urllib.error.HTTPError as e:
                error = FetchError(f"HTTP {e.code}", e.code)
                e.close()
                if e.code < 500 and e.code != 429:
                    break
            except Exception as e:  # 斷線、逾時、憑證問題
                reason = getattr(e, "reason", e)
                error = FetchError(f"連不上 ({type(reason).__name__})")
        raise error

    def text(self, url, data=None):
        return self.raw(url, data).decode("utf-8", errors="replace")
