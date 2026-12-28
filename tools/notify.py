"""自動化共用的通知工具：開 issue、開 PR、標記組員、發 Discord。

用到的環境變數 (都由 GitHub Actions 帶入；沒設定就略過那一項，不會讓 workflow 失敗)：
  GITHUB_TOKEN、GITHUB_REPOSITORY   GitHub 自動提供
  NOTIFY_USERS                      要標記的帳號，用逗號分隔 (repo 的 Variables，換人只改這裡)
  DISCORD_WEBHOOK_URL               Discord 頻道的 webhook 網址 (repo 的 Secrets；不會印出來)
  NOTIFY_STATE_FILE                 記錄發過什麼，同一件事 6 小時內不重發到 Discord

指令：python tools/notify.py test                 測試通知
      python tools/notify.py dependabot <PR 編號>   Dependabot 開了 PR (不給編號就檢查全部還開著的)
      python tools/notify.py failed <workflow 名稱> workflow 自己執行失敗
      python tools/notify.py labels               建立常用標籤 (.github/labels.json)
"""
import hashlib
import json
import os
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone

TAIPEI = timezone(timedelta(hours=8))
REPEAT_HOURS = 6
API = "https://api.github.com"
BODY_LIMIT = 60000  # GitHub 的 issue／PR 內文上限是 65536 字
DISCORD_RE = re.compile(r"^https://(?:\w+\.)?discord(?:app)?\.com/api/webhooks/\d+/[\w-]+/?$")


def taipei_now():
    return datetime.now(TAIPEI)


def time_text(now=None):
    return (now or taipei_now()).strftime("%Y/%m/%d %H:%M")


def users():
    found = []
    for name in re.split(r"[,，;\s]+", os.getenv("NOTIFY_USERS", "")):
        name = name.strip().lstrip("@")
        if re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})", name) and name not in found:
            found.append(name)
    return found


def with_mentions(body):
    """第一行標記名單上的每個人"""
    names = " ".join(f"@{u}" for u in users())
    text = f"{names}\n\n{body}" if names else body
    return text if len(text) <= BODY_LIMIT else text[:BODY_LIMIT] + "\n\n（內容太長，後面省略，完整清單請看 workflow 執行紀錄）"


# ---------- GitHub ----------
class GitHubError(Exception):
    def __init__(self, status, message):
        super().__init__(f"GitHub API {status}：{message}")
        self.status = status


def github_ready():
    return bool(os.getenv("GITHUB_TOKEN") and os.getenv("GITHUB_REPOSITORY"))


def gh(method, path, payload=None):
    url = f"{API}/repos/{os.environ['GITHUB_REPOSITORY']}{path}"
    req = urllib.request.Request(url, json.dumps(payload).encode() if payload is not None else None, method=method, headers={
        "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "smart-ukn-automation", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as res:
            raw = res.read()
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")[:300]
        raise GitHubError(e.code, detail) from None


def list_all(path, max_pages=10):
    out = []
    for page in range(1, max_pages + 1):
        part = gh("GET", f"{path}{'&' if '?' in path else '?'}per_page=100&page={page}")
        out += part
        if len(part) < 100:
            break
    return out


def find_issue(title, state="open", prefix=False, skip=()):
    """同名 issue (最新的一個)；prefix=True 時標題開頭相同就算；skip = 不要的 issue 編號"""
    for issue in list_all(f"/issues?state={state}&sort=created&direction=desc"):
        if "pull_request" in issue or issue["number"] in skip:
            continue
        if issue["title"] == title or (prefix and issue["title"].startswith(title)):
            return issue
    return None


def _each_user(method, path, key):
    """一個一個加：有人不是 collaborator 加不進去時，不影響其他人，也不讓 workflow 失敗"""
    for name in users():
        try:
            gh(method, path, {key: [name]})
        except GitHubError as e:
            print(f"  {name} 加不進去 (HTTP {e.status})，只在內文標記")


def marker(fingerprint):
    return f"<!-- smart-ukn:{hashlib.sha1(str(fingerprint).encode()).hexdigest()[:16]} -->"


def report_issue(title, body, event, summary, fingerprint=None, once=False, prefix=None):
    """有問題時呼叫：已有同名 issue 就留言，沒有才新開；回傳 issue 網址。

    fingerprint：問題內容的代表值，跟上一次完全一樣就不再留言，避免每天洗版
    once：只公告一次的事 (例如新簡章)，曾經開過 (含已關閉) 就不再開
    prefix：用標題開頭找既有 issue (標題含日期時用)
    """
    if not github_ready():
        print(f"[沒有 GITHUB_TOKEN，只顯示不開 issue] {title}\n{body}")
        return ""
    if once:
        old = find_issue(title, state="all")
        if old:
            print(f"已經公告過：#{old['number']}")
            return old["html_url"]
    tag = marker(fingerprint if fingerprint is not None else body)
    text = with_mentions(body) + f"\n\n{tag}"
    issue = find_issue(prefix or title, prefix=bool(prefix))
    if issue:
        seen = [issue.get("body") or ""] + [c.get("body") or "" for c in list_all(f"/issues/{issue['number']}/comments")][-1:]
        if tag in seen[-1]:
            print(f"#{issue['number']} 內容跟上次一樣，不重複留言")
        else:
            gh("POST", f"/issues/{issue['number']}/comments", {"body": text})
            print(f"已在 #{issue['number']} 留言")
    else:
        issue = gh("POST", "/issues", {"title": title, "body": text})
        print(f"已開 issue #{issue['number']}")
        _each_user("POST", f"/issues/{issue['number']}/assignees", "assignees")
    discord(event, summary, issue["html_url"], key=f"{title}|{tag}")
    return issue["html_url"]


def resolve_issue(title, body, event, summary, prefix=False):
    """恢復正常：在還開著的同名 issue 留言並關閉；本來就沒有 issue 就什麼都不做"""
    if not github_ready():
        return 0
    closed = 0
    done = set()  # 12/27：剛關掉的 issue，GitHub 清單可能還列成開著 → 同一句留言貼了 4 次 (#38)；處理過的不再碰
    while closed < 10:
        issue = find_issue(title, prefix=prefix, skip=done)
        if not issue:
            break
        done.add(issue["number"])
        gh("POST", f"/issues/{issue['number']}/comments", {"body": with_mentions(body)})
        gh("PATCH", f"/issues/{issue['number']}", {"state": "closed", "state_reason": "completed"})
        print(f"已關閉 #{issue['number']}")
        discord(event, summary, issue["html_url"], key=f"resolved|{issue['number']}")
        closed += 1
    return closed


def open_pull(title, body, head, base, event, summary, tag="", labels=()):
    """開 PR 並把名單加成 reviewer；回傳 PR 網址"""
    if not github_ready():
        print(f"[沒有 GITHUB_TOKEN，只顯示不開 PR] {title}\n{body}")
        return ""
    pr = gh("POST", "/pulls", {"title": title, "body": with_mentions(body) + f"\n\n{tag}", "head": head, "base": base})
    print(f"已開 PR #{pr['number']}")
    _each_user("POST", f"/pulls/{pr['number']}/requested_reviewers", "reviewers")
    if labels:
        add_labels(pr["number"], list(labels))
    discord(event, summary, pr["html_url"], key=f"pr|{pr['number']}")
    return pr["html_url"]


def comment_pull(number, name, body):
    """在 PR 留言；同一種報告 (name) 只留一則，之後更新同一則。沒有權限 (Dependabot、fork) 就略過"""
    if not (github_ready() and str(number or "").isdigit()):
        return False
    tag = marker(name)
    try:
        old = next((c for c in list_all(f"/issues/{number}/comments") if tag in (c.get("body") or "")), None)
        payload = {"body": f"{body[:BODY_LIMIT]}\n\n{tag}"}
        gh("PATCH", f"/issues/comments/{old['id']}", payload) if old else gh("POST", f"/issues/{number}/comments", payload)
        return True
    except GitHubError as e:
        print(f"不能在 PR 留言 (HTTP {e.status})，略過")
        return False


def write_summary(text):
    """寫進 Actions 的執行摘要"""
    path = os.getenv("GITHUB_STEP_SUMMARY")
    if path:
        with open(path, "a", encoding="utf-8") as f:
            f.write(text + "\n")


def add_labels(number, names):
    try:
        gh("POST", f"/issues/{number}/labels", {"labels": names})
    except GitHubError as e:
        print(f"標籤貼不上去 (HTTP {e.status})")


def sync_labels():
    """依 .github/labels.json 建立標籤；已經有的不動"""
    with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".github", "labels.json"), encoding="utf-8") as f:
        wanted = json.load(f)
    have = {x["name"] for x in list_all("/labels")}
    for label in wanted:
        if label["name"] not in have:
            gh("POST", "/labels", label)
            print(f"已建立標籤：{label['name']}")


# ---------- Discord ----------
def _state_path():
    return os.getenv("NOTIFY_STATE_FILE", "")


def _load_state():
    try:
        with open(_state_path(), encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def recently_sent(key, now=None):
    now = now or taipei_now()
    try:
        return now - datetime.fromisoformat(_load_state()[key]) < timedelta(hours=REPEAT_HOURS)
    except (KeyError, ValueError, TypeError):
        return False


def remember(key, now=None):
    if not _state_path():
        return
    now = now or taipei_now()
    state = {}
    for k, v in _load_state().items():
        try:
            if now - datetime.fromisoformat(v) < timedelta(hours=REPEAT_HOURS):
                state[k] = v
        except (ValueError, TypeError):
            pass
    state[key] = now.isoformat()
    folder = os.path.dirname(_state_path())
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(_state_path(), "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False)


def discord_text(event, summary, link, now=None):
    summary = re.sub(r"\s+", " ", str(summary)).strip()[:500]
    lines = [f"**【{event}】**", f"時間：{time_text(now)}", summary]
    if link:
        lines.append(link)
    return "\n".join(lines)


def discord_parts(text, limit=1900):
    """Discord 一則最多 2000 字，太長就從換行處分成幾則"""
    parts = [""]
    for line in text.split("\n"):
        if parts[-1] and len(parts[-1]) + len(line) + 1 > limit:
            parts.append("")
        parts[-1] = f"{parts[-1]}\n{line[:limit]}" if parts[-1] else line[:limit]
    return parts


def discord(event, summary, link="", key=None, now=None, send=None, lines=()):
    """發到 Discord；lines 是摘要下面要保留換行的內文。回傳 True = 有送出。任何失敗都只印一行，不讓 workflow 失敗，也不印出 webhook 網址"""
    url = os.getenv("DISCORD_WEBHOOK_URL", "").strip()
    if not url:
        print("Discord：沒有設定 DISCORD_WEBHOOK_URL，略過")
        return False
    if not DISCORD_RE.match(url):
        print("Discord：DISCORD_WEBHOOK_URL 不是 Discord webhook 網址，略過")
        return False
    key = hashlib.sha1(str(key or f"{event}|{summary}").encode()).hexdigest()[:16]
    if recently_sent(key, now):
        print("Discord：同一件事 6 小時內發過，不重發")
        return False
    text = "\n".join([discord_text(event, summary, link, now), *lines])
    try:
        for part in discord_parts(text):
            (send or _post_discord)(url, {"content": part, "allowed_mentions": {"parse": []}})
    except urllib.error.HTTPError as e:
        print(f"Discord：送不出去 (HTTP {e.code})")
        return False
    except Exception as e:  # 錯誤訊息可能含網址，只印類型
        print(f"Discord：送不出去 ({type(e).__name__})")
        return False
    remember(key, now)
    print("Discord：已送出")
    return True


def _post_discord(url, payload):
    req = urllib.request.Request(url, json.dumps(payload).encode(), {"Content-Type": "application/json", "User-Agent": "smart-ukn-automation"})
    with urllib.request.urlopen(req, timeout=15) as res:
        res.read()


def run_link():
    """這次 workflow 執行紀錄的網址"""
    repo, run_id = os.getenv("GITHUB_REPOSITORY"), os.getenv("GITHUB_RUN_ID")
    return f"https://github.com/{repo}/actions/runs/{run_id}" if repo and run_id else ""


# ---------- 指令 ----------
def send_test():
    names = users()
    print("會標記的帳號：" + ("、".join(names) if names else "沒有設定 NOTIFY_USERS"))
    link = run_link()
    if github_ready():  # 開一個測試 issue 標記大家，馬上關閉
        body = f"這是手動觸發的測試通知（{time_text()}）。收到 Email 就代表設定好了，這個 issue 已自動關閉，不用處理。\n\n執行紀錄：{link}"
        issue = gh("POST", "/issues", {"title": "【測試】自動通知", "body": with_mentions(body)})
        _each_user("POST", f"/issues/{issue['number']}/assignees", "assignees")
        gh("PATCH", f"/issues/{issue['number']}", {"state": "closed", "state_reason": "completed"})
        link = issue["html_url"]
        print(f"測試 issue：{link}")
    discord("測試通知", "這是測試訊息，看到就代表 Discord 通知設定好了。", link, key=f"test|{link or time_text()}")


def notify_dependabot(number=None):
    pulls = [gh("GET", f"/pulls/{int(number)}")] if number else list_all("/pulls?state=open")
    pulls = [p for p in pulls if (p.get("user") or {}).get("login") == "dependabot[bot]"]
    print(f"Dependabot 的 PR：{len(pulls)} 個")
    for pr in pulls:
        tag = marker("dependabot")
        if any(tag in (c.get("body") or "") for c in list_all(f"/issues/{pr['number']}/comments")):
            continue  # 通知過了
        gh("POST", f"/issues/{pr['number']}/comments", {"body": with_mentions("Dependabot 開了套件更新 PR，請確認檢查都通過再合併。") + f"\n\n{tag}"})
        _each_user("POST", f"/pulls/{pr['number']}/requested_reviewers", "reviewers")
        discord("Dependabot 套件更新", pr["title"], pr["html_url"], key=f"pr|{pr['number']}")


def main(argv):
    if argv[:1] == ["test"]:
        send_test()
    elif argv[:1] == ["dependabot"]:
        if github_ready():
            notify_dependabot(argv[1] if len(argv) > 1 and argv[1] else None)
        else:
            print("沒有 GITHUB_TOKEN，略過")
    elif argv[:1] == ["labels"]:
        if github_ready():
            sync_labels()
    elif argv[:1] == ["failed"] and len(argv) > 1:
        report_issue(f"自動化執行失敗：{argv[1]}", f"「{argv[1]}」在 {time_text()} 執行失敗，請看執行紀錄：{run_link()}",
                     "自動化失敗", f"「{argv[1]}」執行失敗，請看執行紀錄。")
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
