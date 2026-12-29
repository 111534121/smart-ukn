import base64
import io
from PIL import Image
import app


def test_director_queue(client, login, monkeypatch, tmp_path):
    monkeypatch.setattr(app.app, "instance_path", str(tmp_path))
    monkeypatch.setenv("APPROVAL_DIRECTORS","head")
    monkeypatch.setenv("APPROVAL_DIRECT_FORMS","")
    login("student1")
    from datetime import date, timedelta
    # 測試簽核關卡，不依賴當天校曆是否放假。
    monkeypatch.setattr("campus.calendar_ext.is_no_class_day", lambda day: (False, None))
    day = (date.today()+timedelta(days=4)).isoformat()
    result = client.post("/api/student/leave-requests",json=dict(
        leave_type="事假",start_date=day,end_date=day,periods="3-4",reason="測試"))
    assert result.status_code in (200,201), result.get_json()
    num = result.get_json()["data"]["id"]
    path = f"/api/leave-requests/{num}/review"

    def queue(user):
        with client.session_transaction() as s:
            s.update(username=user,role="行政人員" if user=="head" else "科助",full_name="張主任" if user=="head" else "王科助")
        rows = client.get("/api/leave-requests/review?status=待審核&paper=1").get_json()["data"]
        return next((a for a in rows if a["id"]==num),None)

    page = io.BytesIO()
    Image.new("RGB",(1240,1754),"white").save(page,"JPEG")
    pos = dict(page=1,x=326,y=1492,width=248,height=158,pageWidth=1240,pageHeight=1754)
    body = dict(status="已核准",review_note="正本無誤",revision="initial",stamp_position=pos,
                pages=[base64.b64encode(page.getvalue()).decode()])
    assert not queue("head")
    assert client.post(path,json=body).status_code==409
    assert queue("staff")
    for retry in (True,False):
        response = client.post(path,json=body)
        assert response.status_code==200,response.get_json()
        assert not queue("staff")
        item = queue("head")
        assert item["signing"]["staff"]["note"]=="正本無誤"
        assert item["pages"]!=body["pages"]
        body["revision"]=item["signing"]["revision"]
        if retry:
            response=client.post(path,json=dict(status="已退回",target="staff",review_note="請再確認",revision=body["revision"]))
            assert response.status_code==200
            assert not queue("head")
            item=queue("staff")
            assert item["signing"]["recheck"]["note"]=="請再確認"
            body["revision"]=item["signing"]["revision"]
    body.pop("pages")
    assert client.post(path,json=body).status_code==400
    pos["x"]=896
    response=client.post(path,json=body)
    assert response.status_code==200,response.get_json()
    import hashlib, sqlite3, pytest, re
    from pypdf import PdfReader
    from pypdf.constants import UserAccessPermissions as P
    raw = client.get(response.get_json()["pdf_url"]).data
    pdf = PdfReader(io.BytesIO(raw))
    assert pdf.is_encrypted and not pdf.user_access_permissions & P.MODIFY
    assert not pdf.pages[0].extract_text()
    db=sqlite3.connect(tmp_path/"signatures.sqlite")
    entries=db.execute("SELECT action_type,signature_code,file_hash_sha256 FROM approval_audit_logs ORDER BY id").fetchall()
    assert [e[0] for e in entries]==["SIGN_STAFF","REJECT","SIGN_STAFF","SIGN_DIRECTOR","VIEW_ORIGINAL"]
    codes=[e[1] for e in entries if e[1]]
    assert len(set(codes))==3 and all(re.fullmatch("UKN-[0-9A-F]{8}",code) for code in codes)
    assert entries[-2][2]==hashlib.sha256(raw).hexdigest()
    token=db.execute("SELECT capability FROM approval_copies WHERE capability IS NOT NULL").fetchone()[0]
    for sql in ("DELETE FROM approval_audit_logs","UPDATE approval_audit_logs SET operator_id='other'"):
        with pytest.raises(sqlite3.IntegrityError):
            db.execute(sql)
        db.rollback()
    db.close()
    public=app.app.test_client()
    link="/approval/verify/"+token
    page=public.get(link).get_data(as_text=True)
    assert codes[-1] in page and codes[-2] in page and codes[0] not in page
    assert public.get(link+"/document.pdf").data==raw
    assert public.get(link+"bad").status_code==404
    assert not queue("head")
    assert client.post(path,json=body).status_code==409


def test_direct_return(client, login, monkeypatch, tmp_path):
    monkeypatch.setattr(app.app, "instance_path", str(tmp_path))
    monkeypatch.setenv("APPROVAL_DIRECTORS","head")
    monkeypatch.setenv("APPROVAL_DIRECT_FORMS","leaves")
    login("student1")
    from datetime import date, timedelta
    day = (date.today()+timedelta(days=6)).isoformat()
    response=client.post("/api/student/leave-requests",json=dict(
        leave_type="事假",start_date=day,end_date=day,periods="3-4",reason="測試"))
    num=response.get_json()["data"]["id"]
    with client.session_transaction() as s:
        s.update(username="head",role="行政人員",full_name="張主任")
    rows=client.get("/api/leave-requests/review?status=待審核").get_json()["data"]
    item=next(a for a in rows if a["id"]==num)
    assert item["signing"]["direct"]
    response=client.post(f"/api/leave-requests/{num}/review",json=dict(
        status="已退回",target="student",review_note="請補件",revision="initial"))
    assert response.get_json()["data"]["status"]=="已退回"


def test_original_pdf_layers(tmp_path):
    from types import SimpleNamespace
    from applications import pdf_stamp
    from reportlab.pdfgen.canvas import Canvas
    path = tmp_path / "form.pdf"
    canvas = Canvas(str(path),pagesize=(620,877))
    canvas.drawString(10,800,"Application")
    canvas.save()
    original=path.read_bytes()
    record={"fields":{"_files":[{"stored":path.name}]}}
    deps=SimpleNamespace(upload_dir=str(tmp_path),seal_dir=str(tmp_path))
    staff=dict(type="name",text="王科助",position=dict(x=326,y=1492,page=1))
    head=dict(type="name",text="張主任",position=dict(x=896,y=1492,page=1),initial=staff)
    pdf,count=pdf_stamp.build(record,[{"seal":head}],deps)
    assert count==1 and path.read_bytes()==original
    image=Image.open(io.BytesIO(pdf_stamp.preview(pdf,1))).convert("RGB")
    for left in (326,896):
        area=image.crop((left*image.width//1240,1492*image.height//1754,
                         (left+248)*image.width//1240,1650*image.height//1754))
        pixels = area.get_flattened_data() if hasattr(area,"get_flattened_data") else area.getdata()
        assert sum(r>g+50 for r,g,b in pixels)>100
