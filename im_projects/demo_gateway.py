"""Forward only one-time demonstration signatures through the existing public site."""
from http.client import HTTPConnection, HTTPException
import json
from pathlib import Path
import re
import secrets
from threading import Thread

from flask import Flask, Response, abort, request

PORT = 8024
PREFIX = "/demo-midterm"
LIMIT = 2200000
TOKEN = re.compile(r"[A-Za-z0-9_-]{24}")
# Fragments do not enter the public server's access log. Exchange the token in
# a header before showing any project or signer information.
START = """<!doctype html><html lang="zh-Hant"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>期中審查簽名</title><p id="msg">正在驗證簽名連結…</p>
<script>
(async()=>{
 const key=location.hash.slice(1);
 try{
   if(!/^[A-Za-z0-9_-]{24}$/.test(key)) throw Error();
   const response=await fetch(location.pathname,{headers:{'X-Demo-Sign':key},credentials:'omit',cache:'no-store'});
   if(!response.ok || !response.headers.get('Content-Type').startsWith('text/html'))throw Error();
   const html=await response.text();
   document.open();document.write(html);document.close();
 }catch(e){document.getElementById('msg').textContent='連結無效或已逾時，請回電腦重新產生簽名 QR Code。';}
})();
</script></html>"""


def guarded(response):
    response.headers.update({"Cache-Control":"private, no-store", "Referrer-Policy":"no-referrer",
        "X-Frame-Options":"DENY", "X-Content-Type-Options":"nosniff",
        "Content-Security-Policy":"default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'"})
    return response


def gateway(nonce):
    from . import get_team
    from .midterm import sign_page
    from .seed_midterm import TAG
    templates = Path(__file__).resolve().parents[1] / "applications" / "templates"
    site = Flask("midterm_sign_only", static_folder=None, template_folder=str(templates))
    site.config.update(MAX_CONTENT_LENGTH=LIMIT, MAX_FORM_PARTS=2)
    site.after_request(guarded)

    @site.get(PREFIX+"/check")
    def check():
        return Response(nonce,mimetype="text/plain")

    @site.route(PREFIX+"/<int:team_id>",methods=["GET","POST"])
    def sign(team_id):
        token=request.headers.get("X-Demo-Sign","")
        if not TOKEN.fullmatch(token) or team_id>2147483647:
            abort(404)
        if team_id == 0:
            from .placement import phone
            return phone(token)
        team=get_team(team_id)
        if not team or team.get("fixture")!=TAG:
            abort(404)
        return sign_page(team_id,token)
    return site


def register_relay(app):
    @app.get(PREFIX+"/check")
    @app.route(PREFIX+"/<int:team_id>",methods=["GET","POST"])
    def demo_relay(team_id=None):
        token=request.headers.get("X-Demo-Sign","")
        if team_id is not None:
            if request.method=="GET" and not token:
                return guarded(Response(START,mimetype="text/html"))
            if not TOKEN.fullmatch(token) or team_id>2147483647:
                abort(404)
        headers={"X-Demo-Sign":token}
        body=None
        if request.method=="POST":
            if request.mimetype!="multipart/form-data":
                abort(415)
            if not request.content_length or request.content_length>LIMIT:
                abort(413)
            body=request.get_data(cache=False)
            headers["Content-Type"]=request.content_type
        # No arbitrary destination, user-supplied path, cookies or redirects.
        path=PREFIX+("/check" if team_id is None else f"/{team_id}")
        conn=HTTPConnection("127.0.0.1",PORT,timeout=8)
        try:
            conn.request(request.method,path,body,headers)
            remote=conn.getresponse()
            mime=remote.getheader("Content-Type","").split(";")[0]
            if mime not in ("text/plain","text/html","application/json") or remote.status not in (200,400,404,410,413):
                abort(502)
            return guarded(Response(remote.read(128000),status=remote.status,mimetype=mime))
        except (OSError,HTTPException):
            abort(503)
        finally:
            conn.close()


def tunnel_url(nonce):
    """Only use a live ngrok agent forwarding to this laptop's port 8080."""
    for port,path in [(8080,PREFIX+"/check"),(4040,"/api/tunnels")]:
        conn=HTTPConnection("127.0.0.1",port,timeout=1)
        try:
            conn.request("GET",path)
            response=conn.getresponse()
            data=response.read(64000)
            if response.status!=200:
                return None
            if port==8080:
                if data!=nonce.encode():
                    return None
                continue
            for item in json.loads(data)["tunnels"]:
                addr=item["config"]["addr"].rstrip("/")
                url=item["public_url"].rstrip("/")
                if (addr in ("http://localhost:8080","http://127.0.0.1:8080","http://[::1]:8080")
                    and re.fullmatch(r"https://[a-zA-Z0-9.-]+",url)):
                    return url
        except (OSError,HTTPException,ValueError,KeyError,TypeError):
            return None
        finally:
            conn.close()


def serve(app):
    from werkzeug.serving import make_server, WSGIRequestHandler
    class Quiet(WSGIRequestHandler):
        def log_request(self,*args,**kwargs):
            pass

    nonce=secrets.token_hex(16)
    with make_server("127.0.0.1",8023,app,threaded=True,request_handler=Quiet) as local, \
            make_server("127.0.0.1",PORT,gateway(nonce),threaded=True,request_handler=Quiet) as public:
        Thread(target=public.serve_forever,daemon=True).start()
        try:
            app.config["MIDTERM_TUNNEL"]=lambda: tunnel_url(nonce)
            url=tunnel_url(nonce)
            print("手機簽名通道已就緒 "+url if url else "尚未偵測到通道，請確認 8080 已更新並啟動 ngrok。產生簽名時會重查。",flush=True)
            local.serve_forever()
        finally:
            public.shutdown()
