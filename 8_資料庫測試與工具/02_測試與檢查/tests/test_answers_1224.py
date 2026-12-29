"""12/24 查官網補上的回答：請假要不要附證明 (學生請假辦法)、交換學生怎麼申請 (國際處申請檢核表)"""
import pytest

STUDENT = "S112001"


def ask(client, q, user=None):
    if user:
        assert client.post("/api/auth/login", json={"username": user, "password": "123456"}).status_code == 200
    return client.post("/api/assistant/ask", json={"question": q}).get_json()["card"]


@pytest.mark.parametrize("user", [None, STUDENT, "parent1", "teacher1"])
@pytest.mark.parametrize("q,first", [
    ("請假還是要附證明嗎", "要，線上請假時要上傳證明文件，缺證明會以曠課論；心理假每學期 5 日內不用附。"),
    ("病假要附證明嗎", "要，病假未滿 3 日附就醫證明，3 日以上或住院要附醫院診斷證明。"),
    ("生理假要附證明嗎", "請假辦法沒有寫生理假要附什麼證明（每月至多 1 日），請洽學務處生活輔導組。"),
    ("心理假要附證明嗎", "不用，心理假不用附證明，每學期 5 日為限。"),
])
def test_leave_proof(client, user, q, first):
    card = ask(client, q, user)
    assert card["first"] == first and card["type"] == "yesno"
    assert card["source"]["url"].startswith("https://ukn05.ukn.edu.tw/")


LONG = "病假 3 日以上或住院，要附醫院診斷證明；未滿 3 日附就醫證明。"
SHORT = "病假未滿 3 日附就醫證明，3 日以上或住院要附醫院診斷證明。"


@pytest.mark.parametrize("user", [None, STUDENT])
@pytest.mark.parametrize("q,first", [
    ("請假超過 3 天要準備什麼", LONG), ("請病假五天要準備什麼", LONG), ("住院請假要準備什麼", LONG), ("請假超過兩天要帶什麼", LONG),
    ("請假要準備什麼", SHORT), ("請病假需要哪些東西", SHORT), ("請病假 2 天要準備什麼", SHORT), ("請喪假要準備什麼", "喪假要附死亡證明書或訃聞。"),
])
def test_leave_documents(client, user, q, first):
    card = ask(client, q, user)
    assert card["first"] == first and card["type"] == "prepare"
    assert card["source"]["url"] == "https://ukn05.ukn.edu.tw/var/file/3/1003/img/340/246324739.pdf"


@pytest.mark.parametrize("user", [None, STUDENT])
def test_exchange_student(client, user):
    card = ask(client, "交換學生怎麼申請", user)
    assert card["first"] == "備齊申請檢核表列的 12 項文件，向國際暨兩岸事務處申請。"
    assert card["source"]["url"].startswith("https://oia.ukn.edu.tw/") and card["contact"]["phone"].endswith("分機 105")
    assert ask(client, "交換生要準備什麼")["first"] == "要 12 項文件，都列在「交換學生申請檢核表」。"
    assert ask(client, "交換學生什麼時候截止")["first"] == "本站沒有這項資料，請洽國際暨兩岸事務處。"


def test_international_office_is_the_same_everywhere(client):
    """回答卡、處室聯絡、地圖的國際處位置和分機要一致"""
    import app as app_module
    from campus import facilities
    card = ask(client, "交換學生怎麼申請")["contact"]
    row = next(c for c in app_module.CAMPUS_CONTACT_DIRECTORY if c["office"] == "國際暨兩岸事務處")
    office = next(o for o in facilities.OFFICES if o["name"] == "國際暨兩岸事務處")
    assert card["location"] == row["location"] == office["location"] == "行政大樓 6 樓 A609"
    assert card["phone"] == row["phone"] and row["phone"].endswith(office["phone"]) and office["phone"] == "分機 105"


def test_international_office_is_added_to_a_saved_map_once(client):
    from campus import facilities
    from campus.common import store
    cfg = facilities._map_config()
    saved = [dict(o) for o in cfg["offices"]]
    try:
        cfg["offices"][:] = [o for o in cfg["offices"] if o["name"] != "國際暨兩岸事務處"] + [{"id": 30, "name": "後台新增", "building": "A", "location": "", "phone": ""}]
        cfg.pop("rev1224")
        added = [o for o in facilities._map_config()["offices"] if o["name"] == "國際暨兩岸事務處"]
        assert len(added) == 1 and added[0]["id"] == 31  # 不蓋掉後台用掉的編號
        cfg["offices"].remove(added[0])
        assert not any(o["name"] == "國際暨兩岸事務處" for o in facilities._map_config()["offices"])  # 後台刪掉就不再補
    finally:
        cfg["offices"][:] = saved
        store.save()


def test_leave_proof_when_the_database_only_has_a_pointer(client, monkeypatch):
    """正式資料庫的「學生請假辦法」內容只有「全文請點原文」，一樣要答得出來"""
    import assistant
    rows = [{**r, "content": "「學生請假辦法」是學務處的規定。全文請點下方「原文」。"} if r.get("official_term") == "學生請假辦法" else r
            for r in assistant.deps.load_rules()]
    monkeypatch.setattr(assistant.deps, "load_rules", lambda: rows)
    assert ask(client, "請假還是要附證明嗎")["first"].startswith("要，線上請假時要上傳證明文件")


def test_leave_backfill_answer(client):
    assert ask(client, "請假可以事後補嗎", STUDENT)["first"] == "可以，突發或不可抗拒的情況，事後 5 日內（含假日）補請。"


@pytest.mark.parametrize("user", [None, STUDENT])
@pytest.mark.parametrize("q,first", [
    ("請假期限是幾天", "事假要事先請；突發或不可抗拒的情況，事後 5 日內（含假日）補請，夜間學生（含在職專班）7 日內。"),
    ("請假可以事後補嗎", "可以，突發或不可抗拒的情況，事後 5 日內（含假日）補請。"),
    ("事假可以事後補嗎", "原則上要事先請；突發或不可抗拒的情況，可以在事後 5 日內補請，要寫明原因。"),
    ("公假可以事後補嗎", "原則上要事先請；時間緊迫來不及事先辦理時，可以在事後 5 日內補請，要寫明原因並附公假證明。"),
])
def test_leave_deadline_questions(client, user, q, first):
    assert ask(client, q, user)["first"] == first
