"""資管科表單直接下載 (12/24)：17 張科網表單都附 PDF / Word / ODT 連結，表單下載清單 (/api/campus/forms) 帶出來"""
import json
import os

from applications.forms import IM_ONLINE
from campus.services import im_form_files

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = json.load(open(os.path.join(ROOT, "campus", "im_form_files.json"), encoding="utf-8"))


def test_every_official_form_has_files():
    assert set(DATA["forms"]) == set(IM_ONLINE)  # 跟科網 17 張一一對應，不多不少
    for name, form in DATA["forms"].items():
        assert form["page"].startswith("https://im.ukn.edu.tw/p/405-1028-"), name
        assert form["files"], name
        for f in form["files"]:
            assert f["name"] and f["pdf"].endswith(".pdf"), name  # 每份都有 PDF；Word、ODT 科網壞掉的就不列
            if "word" in f:
                assert f["word"].endswith((".doc", ".docx")), name
            assert all(f[k].startswith("https://im.ukn.edu.tw/var/file/") for k in ("pdf", "word", "odt") if k in f), name
            if "odt" in f:
                assert f["odt"].endswith(".odt"), name


def test_lookup_by_name():
    row = {"category_name": "資訊管理科", "business_name": "04.實習手冊"}
    assert [f["name"] for f in im_form_files(row)] == ["102 實習學生手冊", "學生實習請假單"]
    # 實習週記改連實習系統，一樣找得到附件；科網的錯字「書被」也對得到
    assert im_form_files({"category_name": "資訊管理科", "business_name": "08.實習週記"})
    assert im_form_files({"category_name": "資訊管理科", "business_name": "06.專題成果報告封面及書被格式"})
    # 其他處室同名也不給
    assert im_form_files({"category_name": "教務處 註冊組", "business_name": "04.實習手冊"}) == []
    assert im_form_files({"category_name": "資訊管理科", "business_name": "不存在的表單"}) == []


def test_forms_api_returns_files(client):
    forms = client.get("/api/campus/forms").get_json()["data"]
    im = [f for f in forms if "資訊管理" in f["office"]]
    for f in forms:
        assert isinstance(f["files"], list)
    if im:  # 示範資料有資管科時，每張都要有附件
        assert all(f["files"] for f in im), [f["title"] for f in im if not f["files"]]


def test_open_button_goes_straight_to_pdf(client):
    """「開啟 / 列印」直接開 PDF，不停在科網文章頁；實習週記改連學校系統的照舊"""
    forms = {f["business_name"]: f for f in client.get("/api/campus/forms").get_json()["data"] if "資訊管理" in f["office"]}
    if not forms:
        return
    for name, f in forms.items():
        assert not f["url"].startswith("https://im.ukn.edu.tw/p/"), name  # 不再是文章頁
        if f["url"].startswith("https://im.ukn.edu.tw/"):
            assert f["url"] == f["files"][0]["pdf"] and f["page_url"].startswith("https://im.ukn.edu.tw/p/405-1028-"), name
    assert forms["實習手冊"]["url"] == forms["實習手冊"]["files"][0]["pdf"]
    assert forms["實習週記"]["url"] == "https://oes3.ukn.edu.tw/~intern/" and forms["實習週記"]["files"]
