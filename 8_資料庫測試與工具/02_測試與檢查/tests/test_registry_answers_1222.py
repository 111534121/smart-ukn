"""db_migrations/0025 與智慧搜尋：12/22 交辦「智慧搜尋補上註冊組的回答」"""
import importlib.util
import os
import sqlite3
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from assistant.answer_card import classify  # noqa: E402
from assistant.logic import fuzzy_in, local_answer, retrieve  # noqa: E402

OFFICE = "承辦：教務處註冊組（行政大樓 2F）"


class Conn:
    def __init__(self):
        self.db = sqlite3.connect(":memory:")

    def cursor(self):
        db = self.db

        class Cur:
            rowcount = 0
            _rows = []

            def execute(self, sql, params=()):
                if sql.startswith("SHOW TABLES LIKE"):
                    self._rows = db.execute("SELECT name FROM sqlite_master WHERE name = ?", (sql.split("'")[1],)).fetchall()
                    return
                c = db.execute(sql.replace("%s", "?"), params)
                self.rowcount = c.rowcount
                self._rows = c.fetchall()

            def fetchone(self):
                return self._rows[0] if self._rows else None
        return Cur()

    def commit(self):
        self.db.commit()


def load():
    spec = importlib.util.spec_from_file_location("m0025", os.path.join(ROOT, "db_migrations", "0025_registry_answers_1222.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def make_db(m):
    conn = Conn()
    conn.db.execute("""CREATE TABLE knowledge_base (id INTEGER PRIMARY KEY, category_id INTEGER, subcategory TEXT, keyword TEXT,
        official_term TEXT, content TEXT, doc_name TEXT, page INTEGER, url TEXT)""")
    conn.db.execute("CREATE TABLE synonym_dictionary (synonym_id INTEGER PRIMARY KEY, category_id INTEGER, user_keyword TEXT, official_term TEXT)")
    for i, (kw, old, _) in enumerate(m.UPDATES, 1):
        conn.db.execute("INSERT INTO knowledge_base VALUES (?,1,'證明文件',?,?,?,?,1,'u')", (i, kw, kw, old, kw))
    conn.db.execute("INSERT INTO knowledge_base VALUES (99,1,'x','更改地址','更改地址','後台自己寫的','x',1,'u')")  # 已經有：不重複加
    conn.db.execute("INSERT INTO synonym_dictionary VALUES (1,1,'改地址','別的')")
    return conn


def kb(conn):
    cols = ("id", "category_id", "subcategory", "keyword", "official_term", "content", "doc_name", "page", "url")
    return [dict(zip(cols, r)) for r in conn.db.execute("SELECT * FROM knowledge_base ORDER BY id")]


def test_migration_updates_inserts_and_is_idempotent():
    m = load()
    conn = make_db(m)
    m.run(conn)
    rows = {r["keyword"]: r for r in kb(conn)}
    for kw in ("在學證明書", "補、換發學生證", "修業、休學證明書", "如何申請在學證明？", "註冊組領件時間", "更改姓名或身分證字號", "紙本選課"):
        assert OFFICE in rows[kw]["content"], kw
    assert "11:20～14:00" in rows["註冊組領件時間"]["content"] and "10:30" in rows["註冊組領件時間"]["content"]
    assert "電梯旁的繳費機" in rows["在學證明書"]["content"] and "戳章" in rows["在學證明書"]["content"]
    assert "200 元" in rows["補、換發學生證"]["content"] and "臨時證" in rows["補、換發學生證"]["content"]
    assert "英文每份 100 元" in rows["修業、休學證明書"]["content"] and "7 個工作天" in rows["修業、休學證明書"]["content"]
    assert rows["更改地址"]["content"] == "後台自己寫的"
    assert "網路選課系統" in rows["紙本選課"]["content"] and "延修生" in rows["紙本選課"]["content"]
    syn = dict(conn.db.execute("SELECT user_keyword, official_term FROM synonym_dictionary").fetchall())
    assert syn["改地址"] == "別的" and syn["改名字"] == "更改姓名或身分證字號"
    before = kb(conn), conn.db.execute("SELECT COUNT(*) FROM synonym_dictionary").fetchone()
    m.run(conn)
    assert (kb(conn), conn.db.execute("SELECT COUNT(*) FROM synonym_dictionary").fetchone()) == before


def _rules_and_synonyms():
    m = load()
    conn = make_db(m)
    conn.db.execute("DELETE FROM knowledge_base WHERE id = 99")
    conn.db.execute("DELETE FROM synonym_dictionary")
    m.run(conn)
    rules = kb(conn) + [{"id": 200, "keyword": "休學", "official_term": "休學與復學規定", "subcategory": "學籍",
                         "content": "因重病可申請休學一學期、一學年或二學年，要向註冊組申請。", "doc_name": "學則"}]
    syn = dict(conn.db.execute("SELECT user_keyword, official_term FROM synonym_dictionary").fetchall())
    syn.update({"休學": "休學與復學規定", "不修了": "課程棄選(停修)規定"})
    return rules, syn


def test_questions_find_registry_answers():
    rules, syn = _rules_and_synonyms()
    flows = [{"business_name": "課程停修申請", "category_name": "課務組", "steps_json": ["填停修單"], "related_kb_id": 0}]
    cases = {"註冊組什麼時候可以領件": "註冊組領件時間", "改名字要怎麼辦": "更改姓名或身分證字號",
             "哪些課要紙本選課": "紙本選課", "學生證不見了怎麼辦": "補、換發學生證", "休學證明書要多久": "修業、休學證明書"}
    for q, kw in cases.items():
        found = retrieve(q, flows, rules, syn)
        f = [x for _, x in found["flows"]]
        r = [x for _, x in found["rules"]]
        ans = local_answer(f, r, q)
        lead = ans.split("。", 1)[1] if ans.startswith("找到") else ans   # 拿掉「找到 N 項可能相關的資訊。」
        assert lead.startswith(f"相關規定是「{kw}」"), (q, ans)
    # 「學生證不見了」不能只因為「不…了」配到「不修了」→ 叫人去辦課程停修
    assert not retrieve("學生證不見了怎麼辦", flows, rules, syn)["flows"]


def test_typo_match_needs_two_real_chars():
    assert not fuzzy_in("不修了", "學生證不見了怎麼辦")
    assert fuzzy_in("學生證", "學生正不見")   # 打錯一個字還是找得到
    assert fuzzy_in("停車證", "停車正")


def test_question_types():
    assert classify("學生證不見了")[0] == "trouble"
    assert "amount" in classify("休學證明書要多久")
    assert classify("獎學金有哪些") == []   # 「哪些」不算類型詞 (只打主題)
