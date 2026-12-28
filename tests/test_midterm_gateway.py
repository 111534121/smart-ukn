"""Exercise public relay with a separate, temporary signature-only listener."""
import io
from threading import Thread

from flask import Flask
from PIL import Image, ImageDraw
from werkzeug.serving import make_server

from im_projects import demo_gateway, midterm
from im_projects.seed_midterm import seed


def test_phone_demo_gateway(client,login,monkeypatch,tmp_path):
    monkeypatch.setenv("CAMPUS_DEMO_DATA","0")
    monkeypatch.setenv("MIDTERM_DEMO_DIR",str(tmp_path))
    _,tid,*_=seed()
    login("cs")
    base=f"/api/projects/teams/{tid}/midterm"
    local=client.post(base+"/sign-link",json={"version":1}).json["data"]
    assert local["qr"] is None
    monkeypatch.setitem(client.application.config,"MIDTERM_TUNNEL",lambda:"https://example.invalid")
    monkeypatch.setattr(midterm,"_qr_svg",lambda url:url.encode())
    data=client.post(base+"/sign-link",json={"version":1}).json["data"]
    path=f"/demo-midterm/{tid}"
    assert data["qr"]=="https://example.invalid"+path+"#"+data["token"]
    assert data["path"].startswith("/projects/sign/")
    inside=demo_gateway.gateway("test")
    assert inside.test_client().get("/login").status_code==404
    assert inside.test_client().get("/api/projects/midterms").status_code==404
    public=Flask(__name__)
    demo_gateway.register_relay(public)
    phone=public.test_client()
    with make_server("127.0.0.1",0,inside,threaded=True) as server:
        monkeypatch.setattr(demo_gateway,"PORT",server.server_port)
        Thread(target=server.serve_forever,daemon=True).start()
        try:
            assert phone.get("/demo-midterm/check").data==b"test"
            assert b"location.hash" in phone.get(path).data
            assert phone.get(path,headers={"X-Demo-Sign":local["token"]}).status_code==410
            headers={"X-Demo-Sign":data["token"]}
            page=phone.get(path,headers=headers)
            assert page.status_code==200 and b'id="pad"' in page.data
            assert "Set-Cookie" not in page.headers
            assert phone.post(path).status_code==404
            assert phone.post(path,headers=headers,json={}).status_code==415
            def submit():
                file=io.BytesIO()
                image=Image.new("RGB",(110,80),"white")
                ImageDraw.Draw(image).line((5,3,80,60),fill="black",width=5)
                image.save(file,"PNG")
                file.seek(0)
                return phone.post(path,headers=headers,data={"signature":(file,"sig.png")})
            assert submit().status_code==200
            assert submit().status_code==410
            assert client.get(base+"/sign-status/"+data["token"]).json["data"] is True
            assert client.post(base+"/office",json=dict(action="approve",version=1,
                               signature_token=data["token"],comment="測試")).status_code==200
        finally:
            server.shutdown()


def test_find_existing_site_only(monkeypatch):
    import json
    from io import BytesIO
    addr = "http://localhost:8080"
    public_url = "https://demo.ngrok-free.dev"
    class Agent:
        def __init__(self,host,port,timeout):
            assert host=="127.0.0.1"
            self.port=port

        def request(self,method,path):
            assert path=={8080:"/demo-midterm/check",4040:"/api/tunnels"}[self.port]

        def getresponse(self):
            data={"tunnels":[{"config":{"addr":addr},"public_url":public_url}]}
            response=BytesIO(b"demo" if self.port==8080 else json.dumps(data).encode())
            response.status=200
            return response

        def close(self):
            pass

    monkeypatch.setattr(demo_gateway,"HTTPConnection",Agent)
    assert demo_gateway.tunnel_url("demo")==public_url
    assert demo_gateway.tunnel_url("wrong") is None
    addr="http://localhost:8023"
    assert demo_gateway.tunnel_url("demo") is None
    addr="http://127.0.0.1:8080"
    public_url="http://demo.invalid"
    assert demo_gateway.tunnel_url("demo") is None
