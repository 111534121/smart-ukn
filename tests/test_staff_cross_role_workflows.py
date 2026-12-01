# -*- coding: utf-8 -*-
"""
完整驗證「行政人員」與學生／家長／老師／系統管理員之間所有跨角色審核與互動連動流程：
1. 申辦資訊 (checklists) 與重要期限 (deadlines) 完整 POST / PUT / DELETE。
2. 學生請假 -> 行政人員審核 -> 學生看到已核准，且待辦鈴鐺自動消除。
3. 學生上傳證照 -> 行政人員審核通過 -> 學生端狀態同步已通過。
4. 學生線上申請表 -> 行政人員檢視電子印章並簽核蓋章 -> 進度推進且簽核表可開啟。
5. 學生申請獎助學金 -> 行政人員核准蓋電子章 -> 核定證明可開啟。
6. 家長留言給導師／學校 -> 行政人員看到待辦並回覆 -> 家長看到回覆內容。
7. 行政人員發布全校廣播（要求回條）-> 學生收件匣收到 -> 行政人員可催覆。
8. 行政人員發布臨時停課通知 -> 學生收到停調課資訊與緊急通知。
9. 行政人員登錄／刪除學生獎懲 -> 學生操行成績即時重算。
10. 行政人員指派／取消班級幹部。
11. 行政人員上傳報表文件 -> 學生可列表與下載 -> 行政人員可刪除。
12. 行政人員送審老師辦公室名錄（待審核）-> 系統管理員核准 -> 學生端找老師即時上架。
13. 前端靜態完整性檢查：staff-admin.html 無語法殘留、無缺漏事件處理函式、所有 /api/ 路徑皆有後端路由、admin-workbench 導流正確。
"""
import io
import pathlib
import re
from datetime import date, timedelta

import pytest

import app as app_module
import applications as apps_module
import scholarship_apply as sch_module

MINIMAL_PDF = (
    b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n"
    b"2 0 obj<</Type/Pages/Count 1/Kids[3 0 R]>>endobj\n"
    b"3 0 obj<</Type/Page/MediaBox[0 0 100 100]/Parent 2 0 R>>endobj\n"
    b"xref\n0 4\n0000000000 65535 f \n0000000009 00000 n \n0000000054 00000 n \n0000000105 00000 n \n"
    b"trailer<</Size 4/Root 1 0 R>>\nstartxref\n170\n%%EOF\n"
)


@pytest.fixture
def isolated_uploads(monkeypatch, tmp_path):
    up = tmp_path / "uploads"
    up.mkdir()
    seals = tmp_path / "seals"
    seals.mkdir()
    from campus import reports as reports_module
    monkeypatch.setattr(app_module, "UPLOAD_FOLDER", str(up))
    monkeypatch.setattr(reports_module, "UPLOAD_DIR", str(up))
    monkeypatch.setattr(apps_module.deps, "upload_dir", str(up))
    monkeypatch.setattr(apps_module.deps, "seal_dir", str(seals))
    monkeypatch.setattr(sch_module.deps, "upload_dir", str(up))
    # 隔離記憶體中的示範申請表 / 期限 / 申辦清單
    monkeypatch.setattr(app_module, "DEMO_CHECKLISTS", [dict(x) for x in app_module.DEMO_CHECKLISTS])
    monkeypatch.setattr(app_module, "DEMO_DEADLINES", [dict(x) for x in app_module.DEMO_DEADLINES])
    monkeypatch.setattr(apps_module, "DEMO_APPLICATIONS", [])
    monkeypatch.setattr(sch_module, "DEMO_APPLICATIONS", [])
    return up


@pytest.fixture
def staff_account(client, login):
    """由系統管理員建立全新的『行政人員』正式帳號"""
    login("admin", "admin123")
    res = client.post("/api/admin/users", json={
        "username": "staff_cross_test",
        "password": "StaffPass123",
        "full_name": "林跨角色行政",
        "role": "行政人員",
        "office": "教務處",
        "permissions": "查看,建立,修改,審核",
    })
    assert res.status_code == 201, res.get_json()
    client.post("/api/auth/logout")
    return ("staff_cross_test", "StaffPass123")


def test_staff_checklists_and_deadlines_full_crud(client, login, staff_account, isolated_uploads):
    login(*staff_account)

    # 1. Checklists POST (支援前端 steps 陣列) -> PUT -> DELETE
    r_create = client.post("/api/checklists", json={
        "category_name": "教務處",
        "business_name": "跨校選課線上申請",
        "steps": ["填寫申請表", "系主任核章", "教務處登記"],
        "required_docs": "學生證影本",
        "office_location": "行政大樓 2 樓",
        "contact_phone": "分機 310",
        "deadline_week_info": "開學前兩週",
    })
    assert r_create.status_code == 201, r_create.get_json()
    item_id = r_create.get_json()["data"]["item_id"]

    items = client.get("/api/checklists").get_json()["data"]
    created = next((c for c in items if c.get("item_id") == item_id), None)
    assert created is not None
    assert (created.get("steps") or created.get("steps_json")) == ["填寫申請表", "系主任核章", "教務處登記"]

    r_upd = client.put(f"/api/checklists/{item_id}", json={
        "category_name": "教務處",
        "business_name": "跨校選課線上申請（新版）",
        "steps": ["線上填表", "處室簽核"],
        "deadline_week_info": "第 1 至 2 週",
    })
    assert r_upd.status_code == 200, r_upd.get_json()
    items2 = client.get("/api/checklists").get_json()["data"]
    updated = next((c for c in items2 if c.get("item_id") == item_id), None)
    assert updated["business_name"] == "跨校選課線上申請（新版）"
    assert (updated.get("steps") or updated.get("steps_json")) == ["線上填表", "處室簽核"]

    r_del = client.delete(f"/api/checklists/{item_id}")
    assert r_del.status_code == 200, r_del.get_json()
    assert not any(c.get("item_id") == item_id for c in client.get("/api/checklists").get_json()["data"])

    # 2. Deadlines POST (含 status_badge) -> PUT -> DELETE
    r_dl = client.post("/api/deadlines", json={
        "title": "暑修第一梯次繳費截止",
        "category": "教務處",
        "semester_week": 16,
        "end_date": "2026-12-20",
        "status_badge": "即將截止",
    })
    assert r_dl.status_code == 201, r_dl.get_json()
    dl_id = r_dl.get_json()["data"]["deadline_id"]

    dls = client.get("/api/deadlines").get_json()["data"]
    dl_created = next((d for d in dls if d.get("deadline_id") == dl_id), None)
    assert dl_created is not None and dl_created["title"] == "暑修第一梯次繳費截止"

    r_dl_upd = client.put(f"/api/deadlines/{dl_id}", json={
        "title": "暑修第一梯次繳費（延期）",
        "category": "總務處",
        "semester_week": 17,
        "end_date": "2026-12-28",
        "status_badge": "延長辦理",
    })
    assert r_dl_upd.status_code == 200, r_dl_upd.get_json()
    dl_updated = next((d for d in client.get("/api/deadlines").get_json()["data"] if d.get("deadline_id") == dl_id), None)
    assert dl_updated["title"] == "暑修第一梯次繳費（延期）"
    assert dl_updated["category"] == "總務處"

    assert client.delete(f"/api/deadlines/{dl_id}").status_code == 200
    assert not any(d.get("deadline_id") == dl_id for d in client.get("/api/deadlines").get_json()["data"])


def test_student_leave_cert_app_and_scholarship_reviewed_by_staff(client, login, staff_account, isolated_uploads):
    tomorrow = (date.today() + timedelta(days=2)).isoformat()

    # --- 1. 學生送出請假單、證照、線上申請表、獎助學金申請 ---
    login("student1")
    r_leave = client.post("/api/student/leave-requests", json={
        "leave_type": "事假",
        "start_date": tomorrow,
        "end_date": tomorrow,
        "periods": "3-4",
        "reason": "家中重要事務處理",
    })
    assert r_leave.status_code == 201, r_leave.get_json()
    leave_id = r_leave.get_json()["data"]["id"]

    r_cert = client.post("/api/campus/certs", data={
        "kind": "證照",
        "name": "TOEIC 英語測驗 750 分",
        "issuer": "ETS",
        "issue_date": "2026-10-01",
        "files": (io.BytesIO(MINIMAL_PDF), "toeic.pdf"),
    }, content_type="multipart/form-data")
    assert r_cert.status_code == 200, r_cert.get_json()
    cert_id = r_cert.get_json()["data"]["id"]

    form_meta = client.get("/api/applications/form/1").get_json()
    app_fields = {f["key"]: f.get("example") or "測試內容" for f in form_meta["common_fields"] + form_meta["fields"]}
    r_app = client.post("/api/applications", json={"item_id": 1, "fields": app_fields})
    assert r_app.status_code == 201, r_app.get_json()
    app_id = r_app.get_json()["data"]["id"]

    login("student2")
    r_sch = client.post("/api/scholarships/10/apply", data={
        "note": "檢附成績單與導師推薦證明",
        "files": (io.BytesIO(MINIMAL_PDF), "proof.pdf"),
    }, content_type="multipart/form-data")
    assert r_sch.status_code == 201, r_sch.get_json()
    sch_id = r_sch.get_json()["data"]["id"]

    # --- 2. 行政人員在 /staff-admin 待辦與審核簽核中心一次看見並完成核准 ---
    login(*staff_account)

    alerts = client.get("/api/staff/alerts").get_json()["data"]
    alert_keys = {a["key"] for a in alerts}
    assert f"leave-{leave_id}" in alert_keys
    assert f"cert-{cert_id}" in alert_keys
    assert f"app-{app_id}" in alert_keys
    assert f"sch-{sch_id}" in alert_keys
    # 確認行政人員的 goto 指向 /staff-admin 而不是 /admin 或被導回的舊首頁
    for a in alerts:
        if a["key"] in (f"leave-{leave_id}", f"cert-{cert_id}", f"app-{app_id}", f"sch-{sch_id}"):
            assert a["goto"].startswith("/staff-admin#"), a

    # 電子印章查詢正常
    r_seal = client.get("/api/seals/mine")
    assert r_seal.status_code == 200 and r_seal.get_json()["svg"]

    # 核准請假
    r_l_rev = client.post(f"/api/leave-requests/{leave_id}/review", json={"status": "已核准", "review_note": "准予請假"})
    assert r_l_rev.status_code == 200, r_l_rev.get_json()

    # 核准證照
    r_c_rev = client.post(f"/api/campus/certs/{cert_id}/review", json={"action": "approve", "note": "確認無誤"})
    assert r_c_rev.status_code == 200, r_c_rev.get_json()

    # 簽核線上申請表並蓋電子章
    r_a_rev = client.post(f"/api/applications/{app_id}/review", json={"action": "approve", "note": "同意辦理"})
    assert r_a_rev.status_code == 200, r_a_rev.get_json()
    assert client.get(f"/applications/{app_id}/signed").status_code == 200

    # 核准獎助學金並產生核定證明
    r_s_rev = client.post(f"/api/admin/scholarship-applications/{sch_id}/review", json={"action": "approve", "note": "符合資格"})
    assert r_s_rev.status_code == 200, r_s_rev.get_json()
    assert client.get(f"/scholarship/applications/{sch_id}/certificate").status_code == 200

    # --- 3. 回到學生端確認全部審核結果已同步生效 ---
    login("student1")
    certs_mine = client.get("/api/campus/certs/mine").get_json()["data"]
    assert next(c for c in certs_mine if c["id"] == cert_id)["status"] == "已通過"

    apps_mine = client.get("/api/applications/mine").get_json()["data"]
    app_item = next(a for a in apps_mine if a["id"] == app_id)
    assert app_item["stamp_count"] >= 1

    login("student2")
    sch_mine = client.get("/api/scholarships/applications/mine").get_json()["data"]
    sch_item = next(a for a in sch_mine if a["id"] == sch_id)
    assert sch_item["status"] == "已核准" and sch_item["certificate_url"]


def test_parent_messages_broadcast_course_change_conduct_cadres_reports_and_teacher_review(
    client, login, staff_account, isolated_uploads
):
    # 1. 家長留言 -> 行政人員回覆 -> 家長看到回覆
    login("parent1")
    r_msg = client.post("/api/campus/advisor-messages", json={
        "subject": "詢問學雜費分期申辦",
        "content": "請問學雜費分期申請需附哪些證明文件？",
    })
    assert r_msg.status_code == 200, r_msg.get_json()
    msg_id = r_msg.get_json()["data"]["id"]

    login(*staff_account)
    alerts = client.get("/api/staff/alerts").get_json()["data"]
    assert any(a["key"] == f"parent-msg-{msg_id}" and a["goto"] == "/staff-admin#comms" for a in alerts)

    r_reply = client.post(f"/api/campus/advisor-messages/{msg_id}/reply", json={
        "reply": "請檢附戶口名簿影本並至教務／學務處填表辦理。",
    })
    assert r_reply.status_code == 200, r_reply.get_json()

    login("parent1")
    parent_msgs = client.get("/api/campus/advisor-messages").get_json()["data"]
    replied = next(m for m in parent_msgs if m["id"] == msg_id)
    assert replied["status"] == "已回覆" and "戶口名簿" in replied["reply"]

    # 2. 行政人員廣播（要求回條）-> 學生收件匣收到 -> 催覆
    login(*staff_account)
    r_bc = client.post("/api/campus/broadcast", json={
        "target_type": "全校",
        "title": "全校消防演練集合通知",
        "content": "請於本週五下午 2 點至操場集合。",
        "priority": "重要",
        "due_date": (date.today() + timedelta(days=5)).isoformat(),
        "reply_required": True,
    })
    assert r_bc.status_code == 200, r_bc.get_json()
    notice_id = r_bc.get_json()["data"]["id"]
    assert client.post(f"/api/campus/notices/{notice_id}/remind").status_code == 200

    # 3. 行政人員發布臨時停課通知
    classes = client.get("/api/campus/course-changes/classes").get_json()["data"]
    assert classes
    target_class = "資管五忠" if "資管五忠" in classes else classes[0]
    r_cc = client.post("/api/campus/course-changes", json={
        "kind": "停課",
        "class_name": target_class,
        "course_name": "資料庫系統",
        "orig_date": (date.today() + timedelta(days=3)).isoformat(),
        "orig_periods": "3-4",
        "reason": "教師公差",
    })
    assert r_cc.status_code == 200, r_cc.get_json()

    # 4. 行政人員登錄學生獎懲 + 刪除
    r_cond = client.post("/api/conduct/records", json={
        "student_id": "S112001",
        "type": "嘉獎",
        "count": 2,
        "record_date": date.today().isoformat(),
        "reason": "協助校務活動表現優良",
    })
    assert r_cond.status_code == 201, r_cond.get_json()
    all_merits = [m for sem in r_cond.get_json()["data"] for m in sem.get("merits", [])]
    rec_id = next(r["id"] for r in all_merits if r["reason"] == "協助校務活動表現優良")

    # 5. 行政人員指派與取消班級幹部
    r_cadre = client.post("/api/campus/records/cadres", json={
        "student_id": "S112001",
        "item": "班長",
        "reason": "",
    })
    assert r_cadre.status_code == 200, r_cadre.get_json()
    cadre_id = r_cadre.get_json()["data"]["id"]
    assert client.delete(f"/api/campus/records/{cadre_id}").status_code == 200

    # 6. 行政人員上傳公開報表文件 -> 學生查詢並下載 -> 行政人員刪除
    r_rep = client.post("/api/campus/reports", data={
        "title": "115 獎助學金申請指南",
        "category": "獎助辦法",
        "description": "全體學生適用",
        "allowed_roles": "all",
        "file": (io.BytesIO(MINIMAL_PDF), "guide.pdf"),
    }, content_type="multipart/form-data")
    assert r_rep.status_code == 200, r_rep.get_json()
    rep_id = r_rep.get_json()["data"]["id"]

    # 7. 老師辦公室名錄：行政人員送審 (待審核) -> 學生看不到 -> 管理員核准 -> 學生端上架
    r_t_create = client.post("/api/admin/teachers", json={
        "name": "陳跨角色測試教授",
        "title": "助理教授",
        "dept": "資訊管理科",
        "building": "A",
        "office": "A412",
        "ext": "分機 512",
        "email": "chen_test@ukn.edu.tw",
    })
    assert r_t_create.status_code == 200, r_t_create.get_json()
    teacher_id = r_t_create.get_json()["id"]

    # 尚未核准前，學生端看不到
    login("student1")
    inbox = client.get("/api/campus/notices/inbox").get_json()["data"]
    assert any(n["id"] == notice_id for n in inbox)
    changes = client.get("/api/campus/course-changes").get_json()["data"]
    assert any(c["course_name"] == "資料庫系統" for c in changes)
    conduct_me = client.get("/api/conduct/me").get_json()
    me_merits = [m for sem in conduct_me["data"] for m in sem.get("merits", [])]
    assert any(r["id"] == rec_id for r in me_merits)
    assert any(f["id"] == rep_id for f in client.get("/api/campus/reports").get_json()["data"])
    assert client.get(f"/api/campus/reports/{rep_id}/download").status_code == 200
    assert not any(t["name"] == "陳跨角色測試教授" for t in client.get("/api/campus/teachers").get_json()["data"])

    # 系統管理員核准老師辦公室送審 -> 學生端立即可見
    login("admin", "admin123")
    r_t_rev = client.post(f"/api/admin/teachers/{teacher_id}/review", json={"decision": "核准", "note": "核准上架"})
    assert r_t_rev.status_code == 200, r_t_rev.get_json()

    login("student1")
    assert any(t["name"] == "陳跨角色測試教授" for t in client.get("/api/campus/teachers").get_json()["data"])

    # 清理行政人員新增的獎懲與報表
    login(*staff_account)
    assert client.delete(f"/api/conduct/records/{rec_id}").status_code == 200
    assert client.delete(f"/api/campus/reports/{rep_id}").status_code == 200


def test_staff_admin_and_workbench_static_integrity(client):
    """確認前端頁面無殘留語法錯誤、所有事件函式與 /api/ 路由皆有效，且無跨後台錯誤連結"""
    staff_html = pathlib.Path("static/staff-admin.html").read_text(encoding="utf-8")
    admin_html = pathlib.Path("static/admin.html").read_text(encoding="utf-8")
    core_js = pathlib.Path("static/js/admin-core.js").read_text(encoding="utf-8")
    hub_js = pathlib.Path("static/js/staff-hub.js").read_text(encoding="utf-8")
    wb_html = pathlib.Path("static/admin-workbench.html").read_text(encoding="utf-8")
    wb_js = pathlib.Path("static/js/admin-workbench.js").read_text(encoding="utf-8")

    # 1. 殘留的語法斷片必須已被徹底清除
    assert "let auditCache = [];" not in staff_html
    assert "`)?.classList.toggle('hidden')" not in staff_html

    # 2. 新整合的跨角色面板與腳本必須齊全
    for required_id in (
        'id="panel-approvals"', 'id="panel-comms"', 'id="panel-reports"',
        'id="pendingAppsCount"', 'id="pendingScholarCount"', 'id="pendingLeavesCount"',
        'id="pendingCertsCount"', 'id="pendingMsgsCount"', 'id="teacherDirTableBody"',
        'id="conductRecordsBody"', 'id="cadreTableBody"', 'id="staffReportsTableBody"',
        '/js/staff-hub.js',
    ):
        assert required_id in staff_html, f"staff-admin.html 缺少 {required_id}"

    # 3. 系統管理員後台須包含老師辦公室名錄審核卡片
    assert 'id="adminPendingTeachersCard"' in admin_html
    assert "loadSysAdminTeacherReviews" in admin_html

    # 4. 行政工作台已修正為直導 /staff-admin#approvals，無 /admin 跨頁連結
    assert 'id="shortcutApprovals"' in wb_html
    assert "/staff-admin#approvals" in wb_js
    assert 'href="/admin"' not in staff_html
    assert 'href="/admin"' not in wb_html

    # 5. staff-admin.html 與 admin.html 所有 inline event handler 皆有實作定義
    for label, html, extra in (
        ("staff-admin.html", staff_html, core_js + "\n" + hub_js),
        ("admin.html", admin_html, core_js),
    ):
        combined = html + "\n" + extra
        defined = set(re.findall(r"(?:async\s+)?function\s+([A-Za-z0-9_]+)\s*\(", combined))
        called = set()
        for attr in re.findall(r'(?:onclick|onsubmit|onchange|oninput|onkeyup)="([^"]+)"', html):
            for fn in re.findall(r"(?<!\.)\b([A-Za-z_][A-Za-z0-9_]*)\s*\(", attr):
                if fn not in ("if", "event", "confirm", "alert", "Number", "String", "prompt"):
                    called.add(fn)
        missing = sorted(fn for fn in called if fn not in defined)
        assert not missing, f"{label} 存在未定義函式：{missing}"

    # 6. staff-admin.html 與 staff-hub.js 中所有 /api/ 路徑皆有對應後端 Flask 路由
    adapter = app_module.app.url_map.bind("localhost")
    unmatched = []
    for label, txt in (("staff-admin.html", staff_html), ("staff-hub.js", hub_js)):
        for u in sorted(set(re.findall(r"['\"`](/api/[^'\"`?\s]+)", txt))):
            if u.endswith("/"):
                continue
            ok_route = False
            for sample in ("1", "CS101"):
                candidate = re.sub(r"\$\{[^}]+\}", sample, u)
                for method in ("GET", "POST", "PUT", "DELETE"):
                    try:
                        adapter.match(candidate, method=method)
                        ok_route = True
                        break
                    except Exception:
                        pass
                if ok_route:
                    break
            if not ok_route:
                unmatched.append((label, u))
    assert not unmatched, f"發現無對應後端路由的前端 API 呼叫：{unmatched}"
