"""12/24 查官網補上的回答：請假要不要附證明 (學生請假辦法)、交換學生怎麼申請 (國際處申請檢核表)"""
import pytest

STUDENT = "S112001"


def ask(client, q, user=None):
    if user:
        assert client.post("/api/auth/login", json={"username": user, "password": "123456"}).status_code == 200
    return client.post("/api/assistant/ask", json={"question": q}).get_json()["card"]


@pytest.mark.parametrize("user", [None, STUDENT, "parent1", "teacher1"])
@pytest.mark.parametrize("q,first", [
    ("請假還是要附證明嗎", "要，線上請假時要上傳證明文件，缺證明會以曠課論；心理假不用附。"),
    ("病假要附證明嗎", "要，病假要附就醫證明，3 日以上或住院要附醫院診斷證明。"),
    ("生理假要附證明嗎", "請假辦法沒有寫生理假要附什麼證明（每月至多 1 日），請洽學務處生活輔導組。"),
    ("心理假要附證明嗎", "不用，心理假不用附證明，每學期 5 日為限。"),
])
def test_leave_proof(client, user, q, first):
    card = ask(client, q, user)
    assert card["first"] == first and card["type"] == "yesno"
    assert card["source"]["url"].startswith("https://ukn05.ukn.edu.tw/")


@pytest.mark.parametrize("user", [None, STUDENT])
def test_exchange_student(client, user):
    card = ask(client, "交換學生怎麼申請", user)
    assert card["first"] == "備齊申請檢核表列的 12 項文件，向國際暨兩岸事務處申請。"
    assert card["source"]["url"].startswith("https://oia.ukn.edu.tw/") and card["contact"]["phone"].endswith("分機 105")
    assert ask(client, "交換生要準備什麼")["first"] == "要 12 項文件，都列在「交換學生申請檢核表」。"
    assert ask(client, "交換學生什麼時候截止")["first"] == "本站沒有這項資料，請洽國際暨兩岸事務處。"


def test_leave_backfill_answer_is_unchanged(client):
    assert ask(client, "請假可以事後補嗎", STUDENT)["first"].startswith("可以，但要在請假日起")
