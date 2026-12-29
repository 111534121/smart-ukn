import io
import pytest
from PIL import Image, ImageDraw
from doc_samples import PDF
import im_projects as im

SID = "S112001"
API = "/api/internship/process/" + SID


@pytest.fixture
def case(client, login, monkeypatch, tmp_path):
    import app
    monkeypatch.setattr(app, "_department_students", lambda: [dict(id=SID,name="甲",room="資五忠")])
    monkeypatch.setattr(im.deps, "upload_dir", str(tmp_path))
    monkeypatch.setenv("IM_PROJECT_DIRECTORS","im")
    im._store().data.pop("im_internship",None)
    login("student1")
    assert client.put("/api/internship/choices",json={"choices":["IM02","IM03"]}).status_code==200
    assert client.post("/api/internship/submit").status_code==400  # 12/29：沒上傳履歷不能送出
    upload(client)
    assert client.post("/api/internship/submit").status_code==200
    # 12/28 (21-1228-2)：送出直接到科助，不經導師
    assert im._intern()["choices"][SID]["status"]=="已送科助"
    login("cs")
    yield im._intern()["choices"][SID]
    im._store().data.pop("im_internship",None)


def act(client, rec, action, **kw):
    w=im.placement.public(rec)
    return client.post(API,json=dict(action=action,stage=w["stage"],version=w["version"],**kw))


def upload(client):
    r=client.post("/api/internship/resume",data={"file":(io.BytesIO(PDF),"resume.pdf")})
    assert r.status_code==200,r.json


def chair(client):
    with client.session_transaction() as sess:
        sess.update(username="im",role="資管科主任",full_name="主任")


def sign(client, rec):
    link=act(client,rec,"sign-link")
    assert link.status_code==200,link.json
    data=link.json["data"]
    phone=client.application.test_client()
    path=data["path"].split("#")[0]
    headers={"X-Demo-Sign":data["token"]}
    assert phone.get(path,headers=headers).status_code==200
    assert not act(client,rec,"poll",signature_token=data["token"]).json["data"]
    buf=io.BytesIO()
    img=Image.new("RGB",(100,60),"white")
    ImageDraw.Draw(img).line((4,4,80,50),fill="black",width=4)
    img.save(buf,format="PNG")
    buf.seek(0)
    assert phone.post(path,headers=headers,data={"signature":(buf,"s.png")}).status_code==200
    assert phone.get(path,headers=headers).status_code==410
    assert act(client,rec,"poll",signature_token=data["token"]).json["data"]
    assert act(client,rec,"approve",signature_token=data["token"],comment="核對完成").status_code==200
    return data["token"]


def test_review_flow(client,login,case):
    assert act(client,case,"supplement",comment="請補履歷").status_code==200
    login("student2")
    assert act(client,case,"comment",comment="X").status_code==403
    login("student1")
    assert act(client,case,"resubmit").status_code==400
    assert act(client,case,"comment",comment="收到").status_code==200
    upload(client)
    assert act(client,case,"resubmit").status_code==200
    assert client.delete("/api/internship/resume").status_code==409
    assert act(client,case,"approve").status_code==403
    login("cs")
    token=sign(client,case)
    assert act(client,case,"approve",signature_token=token).status_code==403
    chair(client)
    assert act(client,case,"back",comment="請再核對").status_code==200
    login("cs")
    assert act(client,case,"approve",signature_token=token).status_code==409
    sign(client,case)
    chair(client)
    sign(client,case)
    login("cs")
    assert act(client,case,"assign",site="IM01").status_code==400
    next(x for x in im._sites() if x["id"]=="IM02")["slots"]=1
    im._intern()["choices"]["other"]={"workflow":{"allocation":{"id":"IM02"}}}
    assert act(client,case,"assign",site="IM02").status_code==409
    assert act(client,case,"assign",site="IM03").status_code==200
    assert act(client,case,"confirm").status_code==403
    login("student1")
    w=client.get("/api/internship/mine").json["data"]["workflow"]
    assert w["allocation"]["rank"]==2 and w["signed"]==["科助","科主任"]
    assert w["events"][0]["note"]=="請補履歷" and "image" not in str(w)
    assert act(client,case,"confirm").json["data"]["stage"]=="已完成"
    assert act(client,case,"confirm").status_code==403


def test_revise_choices(client,login,case):
    assert act(client,case,"revise").status_code==400
    assert act(client,case,"revise",comment="志願調整").status_code==200
    login("student1")
    assert client.put("/api/internship/choices",json={"choices":["IM04"]}).status_code==200
    assert client.post("/api/internship/submit").status_code==200
    # 12/28 (21-1228-2)：重送也不經導師，直接回到科助審查 (新的一輪)
    assert im.placement.stage(case)=="待科助審查"
    assert case["status"]=="已送科助"


def test_lan_signature_isolated(client,case,login,monkeypatch):
    from http.client import HTTPConnection
    from urllib.parse import urlsplit
    from im_projects import placement_lan, placement
    from werkzeug.serving import make_server
    login("cs")  # 履歷在 case 送出前已經上傳
    monkeypatch.setattr(placement,"public_site_url",lambda: None)
    monkeypatch.delenv("MIDTERM_DEMO_DIR",raising=False)
    monkeypatch.setattr(placement_lan,"lan_host",lambda:"192.168.1.1")
    monkeypatch.setattr(placement_lan,"make_server",
                        lambda host,port,site,**kw:make_server("127.0.0.1",port,site,**kw))
    monkeypatch.setattr(im.midterm,"_qr_svg",lambda url:url.encode())
    link=act(client,case,"sign-link",lan=True).json["data"]
    url=urlsplit(link["qr"])
    assert url.fragment==link["token"]
    def get(path,token):
        conn=HTTPConnection("127.0.0.1",url.port,timeout=3)
        try:
            conn.request("GET",path,headers={"X-Demo-Sign":token})
            resp=conn.getresponse()
            return resp.status,resp.read()
        finally:
            conn.close()
    assert get("/api/im-office/internships",url.fragment)[0]==404
    assert get(url.path,"invalid")[0]==404
    assert b'id="pad"' in get(url.path,url.fragment)[1]
    assert act(client,case,"revise",comment="重新確認志願").status_code==200
    assert get(url.path,url.fragment)[0]==410
