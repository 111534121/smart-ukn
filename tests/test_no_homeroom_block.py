"""12/24 學生班級沒有設定班導時，送出有導師關卡的申請直接擋下：「你的班級還沒設定班導，請洽科辦」
(不然導師關卡沒有人能簽，申請會一直卡住；老師關卡只有老師本人能簽，處室不能代簽)
示範資料：student1 = S112001 資管五忠，班導 teacher1。這裡把「資管五忠的班導」換成查不到來模擬沒設定。"""
import copy
import io
import os

import pytest

import applications
from doc_samples import PDF

MSG = "你的班級還沒設定班導，請洽科辦"
WITHDRAW = {"phone": "0912-000-000", "semester": "115-1", "course_code": "CS201", "course_name": "資料結構",
            "credits": "3", "teacher": "林老師", "reason": "跟不上進度"}


@pytest.fixture(autouse=True)
def fresh_apps(monkeypatch, tmp_path):
    monkeypatch.setattr(applications, "DEMO_APPLICATIONS", copy.deepcopy(applications.DEMO_APPLICATIONS))
    monkeypatch.setattr(applications.deps, "upload_dir", str(tmp_path / "uploads"))
    monkeypatch.setattr(applications.deps, "seal_dir", str(tmp_path / "seals"))


@pytest.fixture
def no_homeroom(monkeypatch):
    monkeypatch.setattr(applications.deps, "class_advisor", lambda class_name: None)


def upload(client, kind="transfer"):  # 12/28 校外實習不經導師，改用仍有導師關卡的轉科
    data = {"type": kind, "phone": "0912-000-000", "reason": "寒假實習", "form": [(io.BytesIO(PDF), "申請表.pdf")]}
    return client.post("/api/applications/upload", data=data, content_type="multipart/form-data")


def count():
    return len(applications.DEMO_APPLICATIONS)


def test_upload_blocked_before_saving_files(client, login, no_homeroom):
    login("student1")
    before = count()
    res = upload(client)
    assert res.status_code == 400 and res.get_json()["message"] == MSG
    assert count() == before
    up = applications.deps.upload_dir
    assert not os.path.isdir(up) or not os.listdir(up)  # 檔案還沒存就擋下


def test_form_application_blocked(client, login, no_homeroom):
    """停修單有「導師簽核」關卡"""
    login("student1")
    before = count()
    res = client.post("/api/applications", json={"item_id": 1, "fields": WITHDRAW})
    assert res.status_code in (400, 409)
    if res.status_code == 400:
        assert res.get_json()["message"] == MSG
    assert count() == before


def test_with_homeroom_still_works(client, login):
    login("student1")
    res = upload(client)
    assert res.status_code == 201, res.get_json()


def test_only_homeroom_stages_count(monkeypatch):
    assert applications.is_homeroom_stage({"name": "導師簽章", "role": "老師"})
    assert applications.is_homeroom_stage({"name": "導師初審確認", "role": "老師"})
    assert not applications.is_homeroom_stage({"name": "專題指導老師簽核", "role": "老師"})
    assert not applications.is_homeroom_stage({"name": "科主任簽章", "role": "老師"})
    assert not applications.is_homeroom_stage({"name": "導師室", "role": "行政人員"})
    monkeypatch.setattr(applications.deps, "class_advisor", lambda class_name: None)
    monkeypatch.setattr(applications.deps, "load_student", lambda sid: {"class_name": "資管五忠"})
    assert applications.homeroom_missing("S1", [{"name": "研究發展處", "role": "行政人員"}]) is None  # 沒有導師關卡不擋
    assert applications.homeroom_missing("S1", [{"name": "導師簽章", "role": "老師"}]) == MSG
    monkeypatch.setattr(applications.deps, "load_student", lambda sid: {})  # 查不到班級也擋
    assert applications.homeroom_missing("S1", [{"name": "導師簽章", "role": "老師"}]) == MSG


def test_real_advisor_lookup_wired():
    """app.py 把 find_class_advisor 接給線上申辦：資管五忠查得到 teacher1 (彭賓鈺)"""
    assert applications.deps.class_advisor("資管五忠")
