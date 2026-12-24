"""學校信箱公告匯入 (12/24)：學校公告系統 (bbs3@g.ukn.edu.tw) 寄到學生信箱的公告信，
由 tools/gmail_announce_forwarder.gs 轉送過來，存進既有的「校園公告」(announcements)，不另開公告功能。

- POST /api/campus/announcements/ingest，Header X-Ingest-Token 要等於 .env 的 ANNOUNCE_INGEST_TOKEN，只收 JSON
- 解析內文的「公告單位、連絡電話、公告對象、公告標題、公告內容、附件連結」
- 去重：有 newsid (ec.ukn.edu.tw/News/down_check.aspx?newsid=XXXX) 用 newsid；沒有就用 標題+日期
- 公告對象含「全校學生」(或「全校師生」) 學生才看得到；只寫給教職員的 audience = 'staff'，只有老師和行政人員看得到
- 新公告進通知中心 (interaction.push，type = announcement)，不發 LINE 推播
原本抓官網的排程完全不動。
"""
import hashlib
import hmac
import os
import re
from datetime import date, datetime

from flask import Blueprint, request

from .common import deps, error, ok

bp = Blueprint("campus_announce_ingest", __name__)

SOURCE = "學校公告系統（信箱匯入）"
SENDER = "bbs3@g.ukn.edu.tw"
FIELD_NAMES = ("公告單位", "連絡電話", "聯絡電話", "公告對象", "公告標題", "公告內容", "附件連結", "附件")
NEWSID_RE = re.compile(r"(?:https?://)?ec\.ukn\.edu\.tw/News/down_check\.aspx\?newsid=(\d+)", re.I)
BODY_MAX = 20000
STUDENT_WORDS = ("全校學生", "全校師生")


def _token_ok():
    expected = os.getenv("ANNOUNCE_INGEST_TOKEN", "").strip()
    given = str(request.headers.get("X-Ingest-Token") or "").strip()
    return bool(expected) and hmac.compare_digest(expected.encode(), given.encode())


def parse_body(body):
    """把信件內文拆成欄位；「公告內容」可以跨很多行，到下一個欄位名稱為止"""
    text = str(body or "").replace("\r\n", "\n").replace("\r", "\n")
    pattern = re.compile(r"^[ \t　]*(%s)[ \t　]*[：:][ \t　]*" % "|".join(FIELD_NAMES), re.M)
    marks = list(pattern.finditer(text))
    fields = {}
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        name = "連絡電話" if m.group(1) == "聯絡電話" else ("附件連結" if m.group(1) == "附件" else m.group(1))
        value = text[m.end():end].strip()
        if value and name not in fields:
            fields[name] = value
    links = NEWSID_RE.findall(text)
    newsid = links[0] if links else ""
    attachment = f"https://ec.ukn.edu.tw/News/down_check.aspx?newsid={newsid}" if newsid else ""
    return {
        "office": fields.get("公告單位", "")[:50],
        "phone": " ".join(fields.get("連絡電話", "").split())[:60],
        "target_text": " ".join(fields.get("公告對象", "").split())[:200],
        "title": " ".join(fields.get("公告標題", "").split())[:200],
        "content": fields.get("公告內容", "")[:2000],
        "newsid": newsid,
        "attachment": attachment,
    }


def audience_for(target_text):
    """含「全校學生」→ 所有人 (None)；其餘 (例：只寫「全體教職員」) → 只給教職員"""
    return None if any(w in (target_text or "") for w in STUDENT_WORDS) else "staff"


def external_key(parsed, publish_date):
    if parsed["newsid"]:
        return f"newsid:{parsed['newsid']}"
    digest = hashlib.sha1(f"{parsed['title']}|{publish_date}".encode("utf-8")).hexdigest()[:32]
    return f"title:{digest}"


def _publish_date(value):
    raw = str(value or "").strip()
    for fmt in ("%Y-%m-%d", "%Y/%m/%d"):
        try:
            return datetime.strptime(raw[:10], fmt).date().isoformat()
        except ValueError:
            pass
    try:
        return datetime.fromisoformat(raw.replace("Z", "+00:00")).date().isoformat()
    except ValueError:
        return date.today().isoformat()


def _use_db():
    return deps.fetch_db_rows("SELECT COUNT(*) AS n FROM announcements") is not None


def _exists(key):
    if _use_db():
        return bool(deps.fetch_db_rows("SELECT id FROM announcements WHERE external_key = %s", (key,)))
    from dashboard import demo_data
    return any(a.get("external_key") == key for a in demo_data.DEMO_ANNOUNCEMENTS)


def _insert(item):
    if _use_db():
        res = deps.db_execute(
            "INSERT INTO announcements (title, content, office, publish_date, target_class, url, source, audience, target_text, contact_phone, external_key) "
            "VALUES (%s, %s, %s, %s, NULL, %s, %s, %s, %s, %s, %s)",
            (item["title"], item["content"], item["office"], item["publish_date"], item["url"], SOURCE,
             item["audience"], item["target_text"], item["contact_phone"], item["external_key"]))
        if res is None:
            raise ConnectionError("公告寫入資料庫失敗")
        return int(res["lastrowid"])
    from dashboard import demo_data
    new_id = max((int(a.get("id") or 0) for a in demo_data.DEMO_ANNOUNCEMENTS), default=0) + 1
    demo_data.DEMO_ANNOUNCEMENTS.append({"id": new_id, "target_class": None, "source": SOURCE, **item})
    return new_id


def _notify(item):
    try:
        import interaction
        targets = [{"role": "老師"}, {"role": "行政人員"}]
        if item["audience"] != "staff":
            targets.append({"role": "學生"})
        interaction.push(targets, "announcement", f"學校公告：{item['title']}", f"{item['office']} · {item['publish_date']}",
                         {"href": "/announcements"}, f"ann-mail:{item['external_key']}", actor="system:mail-ingest")
    except Exception:
        pass


@bp.route("/api/campus/announcements/ingest", methods=["POST"])
def ingest():
    if not os.getenv("ANNOUNCE_INGEST_TOKEN", "").strip():
        return error("伺服器還沒設定 ANNOUNCE_INGEST_TOKEN", 503)
    if not _token_ok():
        return error("匯入金鑰不正確", 401)
    if not request.is_json:
        return error("只收 JSON (Content-Type: application/json)", 415)
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return error("請提供 JSON 物件")
    sender = str(data.get("from") or "").lower()
    if SENDER not in sender:
        return error(f"只收 {SENDER} 寄出的公告信", 400)
    body = str(data.get("body") or "")
    if not body.strip() or len(body) > BODY_MAX:
        return error(f"信件內文是空的或超過 {BODY_MAX} 字")
    parsed = parse_body(body)
    if not parsed["title"]:
        subject = " ".join(str(data.get("subject") or "").split())
        parsed["title"] = re.sub(r"^\s*(\[[^\]]*\]|【[^】]*】)\s*", "", subject)[:200]
    if not parsed["title"]:
        return error("信件裡找不到公告標題")
    publish_date = _publish_date(data.get("date"))
    key = external_key(parsed, publish_date)
    if _exists(key):
        return ok(message="這則公告已經匯入過了", duplicate=True, external_key=key)
    content = parsed["content"]
    if parsed["phone"]:
        content = (content + f"\n\n連絡電話：{parsed['phone']}").strip()
    item = {"title": parsed["title"], "content": content[:2000], "office": parsed["office"] or "學校公告系統",
            "publish_date": publish_date, "url": parsed["attachment"] or "#", "audience": audience_for(parsed["target_text"]),
            "target_text": parsed["target_text"], "contact_phone": parsed["phone"], "external_key": key}
    try:
        item["id"] = _insert(item)
    except ConnectionError as exc:
        return error(str(exc), 500)
    except Exception as exc:  # UNIQUE 衝突 = 同時送了兩次
        if getattr(exc, "errno", None) == 1062:
            return ok(message="這則公告已經匯入過了", duplicate=True, external_key=key)
        raise
    deps.write_audit_log("announcements", item["id"], "新增", after={"title": item["title"], "source": SOURCE, "external_key": key})
    _notify(item)
    return ok(message=f"已匯入公告：{item['title']}", duplicate=False, data={**item, "source": SOURCE})[0], 201
