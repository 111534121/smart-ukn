"""Server-side approval copies and append-only event history."""
import hashlib
import io
import json
import os
import re
import secrets
from datetime import datetime, timedelta, timezone
from functools import lru_cache

from flask import abort, g, jsonify, render_template_string, request, Response, session
from PIL import Image, ImageDraw, ImageFont

TAIPEI = timezone(timedelta(hours=8))


def now():
    return datetime.now(TAIPEI).isoformat(timespec="seconds")


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def init(db):
    db.execute("""CREATE TABLE IF NOT EXISTS approval_audit_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT, document_id TEXT NOT NULL,
        action_type TEXT NOT NULL, operator_id TEXT NOT NULL, operator_name TEXT NOT NULL,
        client_ip TEXT NOT NULL, signed_at TEXT NOT NULL, signature_code TEXT UNIQUE,
        file_hash_sha256 TEXT, content_hash TEXT, revision TEXT, detail TEXT, seal TEXT)""")
    for operation in ("UPDATE","DELETE"):
        db.execute(f"""CREATE TRIGGER IF NOT EXISTS approval_no_{operation}
            BEFORE {operation} ON approval_audit_logs
            BEGIN SELECT RAISE(ABORT,'append only'); END""")
    db.execute("PRAGMA recursive_triggers=ON")
    db.execute("CREATE INDEX IF NOT EXISTS audit_hash ON approval_audit_logs(document_id,file_hash_sha256)")
    db.execute("CREATE INDEX IF NOT EXISTS audit_revision ON approval_audit_logs(revision)")
    db.execute("""CREATE TABLE IF NOT EXISTS approval_copies(
        revision TEXT PRIMARY KEY, document_id TEXT, capability TEXT UNIQUE,
        history TEXT, pdf BLOB NOT NULL)""")


def identity(db):
    while True:
        code = "UKN-" + secrets.token_hex(4).upper()
        if not db.execute("SELECT 1 FROM approval_audit_logs WHERE signature_code=?", (code,)).fetchone():
            return dict(code=code, at=now())


def log(db, document, action, raw=None, mark=None, revision=None, content=None, detail=""):
    mark = mark or {}
    db.execute("""INSERT INTO approval_audit_logs
        (document_id,action_type,operator_id,operator_name,client_ip,signed_at,
         signature_code,file_hash_sha256,content_hash,revision,detail,seal)
        VALUES(?,?,?,?,?,?,?,?,?,?,?,?)""",
        (document,action,session.get("username") or "anonymous",session.get("full_name") or "",
         request.remote_addr or "",mark.get("at") or now(),mark.get("code"),
         digest(raw) if raw is not None else None,content,revision,detail,json.dumps(g.get("audit_seal")) if mark else None))


@lru_cache(maxsize=32)
def font(size):
    for name in ("msjh.ttc","msjhbd.ttc","NotoSansCJK-Regular.ttc","NotoSerifCJK-Regular.ttc","kaiu.ttf"):
        try:
            return ImageFont.truetype(name,size)
        except OSError:
            continue
    raise ValueError("需要中文字型")


def compound(image, mark):
    block = Image.new("RGBA",(744,474))
    image = image.convert("RGBA")
    image.thumbnail((730,332))
    block.alpha_composite(image,((744-image.width)//2,(332-image.height)//2))
    draw = ImageDraw.Draw(block)
    for y,line in ((366,datetime.fromisoformat(mark["at"]).strftime("%Y.%m.%d %H:%M")),
                   (433,mark["code"])):
        draw.text((372,y),line,font=font(54),fill="#ac1717",anchor="mm")
    return block


def decorate(page, document, fingerprint, url, qr):
    # Reserve a new strip so the footer cannot obscure a stamp or existing text.
    w,h = page.size
    height = max(140,qr.height+16)
    canvas = Image.new("RGB",(w,h+height),"white")
    canvas.paste(page)
    label = "康寧大學資管科 電子簽核核定本 • 單號 #"+document
    size = max(14,int(w*1.05/len(label)))
    face = font(size)
    layer = Image.new("RGBA",(int(face.getlength(label))+20,size*2))
    ImageDraw.Draw(layer).text((8,size),label,font=face,fill=(55,65,78,24),anchor="lm")
    layer = layer.rotate(33,expand=True,resample=Image.Resampling.BICUBIC)
    canvas.paste(layer,((w-layer.width)//2,(h-layer.height)//2),layer)
    draw = ImageDraw.Draw(canvas)
    draw.line((22,h,w-22,h),fill="#99a7b2",width=2)
    lines = ["康寧大學資管科智慧服務平台電子簽核核定本  #"+document,
             "簽核內容指紋 SHA-256 前 12 碼  "+fingerprint[:12]+"   ｜   掃碼查驗完整檔案",
             url]
    for i,line in enumerate(lines):
        face = font(25 if i<2 else 19)
        if face.getlength(line)>w-qr.width-60:
            face=font(max(9,int(face.size*(w-qr.width-60)/face.getlength(line))))
        draw.text((24,h+height*(i+1)//4),line,fill="#334155",font=face,anchor="lm")
    canvas.paste(qr,(w-qr.width-10,h+8))
    return canvas


def protect(raw, document, capability):
    from applications.pdf_stamp import _render_lock
    from contextlib import closing
    import qrcode
    from pypdf import PdfReader, PdfWriter
    from pypdf.constants import UserAccessPermissions as P
    fingerprint = digest(raw)
    if capability:
        base = os.getenv("PUBLIC_SITE_URL","").strip().rstrip("/")
        if not base:
            import socket
            try:
                host=socket.gethostbyname(socket.gethostname())
            except OSError:
                host="127.0.0.1"
            base = "http://"+host+":"+str(request.environ.get("SERVER_PORT","80"))
        url = base+"/approval/verify/"+capability
        code = qrcode.QRCode(box_size=4,border=4)
        code.add_data(url)
        qr = code.make_image().convert("RGB")
    writer = PdfWriter()
    import subprocess
    import sys
    import base64
    from pathlib import Path
    worker = Path(__file__).resolve().parent / "secure_docs" / "pdf_worker.py"
    try:
        rendered = subprocess.run([sys.executable,str(worker),"protect"],input=raw,
                                  capture_output=True,timeout=60,check=True)
        rows = json.loads(rendered.stdout)
    except (subprocess.SubprocessError, ValueError, OSError):
        raise ValueError("PDF 保護轉換失敗，請重新匯出後再試") from None
    for encoded, scale in rows:
            image = Image.open(io.BytesIO(base64.b64decode(encoded))).convert("RGB")
            if capability:
                image = decorate(image,document,fingerprint,url,qr)
            stream = io.BytesIO()
            image.save(stream,"PDF",resolution=scale*72,quality=95)
            writer.add_page(PdfReader(stream).pages[0])
    writer.encrypt("",secrets.token_urlsafe(32),algorithm="AES-256",
                   permissions_flag=P.PRINT | P.PRINT_TO_REPRESENTATION)
    output = io.BytesIO()
    writer.write(output)
    return output.getvalue(),fingerprint


def archive(db, document, revision, raw, meta, final, action):
    capability = secrets.token_urlsafe(32) if final else None
    pdf,content = protect(raw,document,capability)
    history = [{k:meta[role].get(k) for k in ("name","at","code")} | {"role":label}
               for role,label in (("staff","科助"),("director","科主任"),("single","簽核人")) if role in meta]
    if document.startswith("apps-"):
        for prior in g.get("prior_approval_stamps",[]):
            mark=prior["seal"].get("audit")
            if mark:
                history.insert(0,dict(mark,role=prior["name"],name=prior["by"]))
                initial=prior["seal"].get("initial",{}).get("audit")
                if initial:
                    history.insert(0,dict(initial,role="科助",name=initial.get("name","")))
    db.execute("INSERT INTO approval_copies VALUES(?,?,?,?,?)",
               (revision,document,capability,json.dumps(history),pdf))
    log(db,document,action,pdf,g.approval_mark,revision,content)
    return pdf


def check_retention(document):
    if document.startswith("apps-"):
        import applications
        item = applications.get_application(int(document[5:]))
        if not item or applications.is_past_retention(item):
            abort(410)


def install(app, database):
    @app.get("/approval/verify/<capability>")
    @app.get("/approval/verify/<capability>/document.pdf")
    def verify_approval(capability):
        row = database().execute("""SELECT c.document_id,c.history,c.pdf,l.file_hash_sha256,l.content_hash
            FROM approval_copies c JOIN approval_audit_logs l ON c.revision=l.revision
            WHERE c.capability=? AND l.signature_code IS NOT NULL""",(capability,)).fetchone()
        if not row:
            abort(404)
        doc,history,pdf,expected,content = row
        check_retention(doc)
        if digest(pdf)!=expected:
            return "檔案指紋不符，請聯絡承辦單位",409
        headers={"Cache-Control":"private, no-store","Referrer-Policy":"no-referrer","X-Robots-Tag":"noindex, nofollow"}
        if request.path.endswith(".pdf"):
            db=database()
            log(db,doc,"VIEW_ORIGINAL",pdf,detail="查驗核定本")
            db.commit()
            return Response(pdf,mimetype="application/pdf",headers=headers)
        return Response(render_template_string(VERIFY,doc=doc,history=json.loads(history),expected=expected,
                                               content=content[:12],path=request.path),headers=headers)

    @app.after_request
    def view_log(response):
        if request.method!="GET" or response.status_code!=200:
            return response
        path=request.path
        match=re.fullmatch(r"/api/(applications|scholarships/applications|secure-docs)/([^/]+)/(files/\d+|original/\d+|redacted/\d+|file|stamped\.pdf)",path)
        if match and not (match[3]=="stamped.pdf" and request.args.get("seal") and response.mimetype=="image/png" and not g.get("approval_original")):
            document={"applications":"apps","scholarships/applications":"scholarships","secure-docs":"secure"}[match[1]]+"-"+match[2]
            detail=match[3]
            if match[1]=="secure-docs":
                import secure_docs
                doc=secure_docs.get_doc(match[2]) or {}
                context=doc.get("context") or {}
                key={"application":"apps","scholarship":"scholarships","leave":"leaves"}.get(context.get("kind"))
                if key:
                    document=key+"-"+str(context["id"])
                detail="調閱原件" if detail.startswith("original/") else "檢視遮罩附件"
            elif detail.startswith("files/"):
                detail="檢視附件 "+detail.split("/")[-1]
            else:
                detail="簽核檔預覽"
        elif path.startswith("/uploads/cert_"):
            from campus.certificates import submissions
            document=next(("certs-"+str(a["id"]) for a in submissions()
                           if any(isinstance(f,dict) and f.get("url")==path for f in a.get("files") or [])),None)
            if not document:
                return response
            detail="證照附件"
        elif re.fullmatch(r"/applications/\d+/signed",path):
            document="apps-"+path.split("/")[2]
            detail="申請表原件"
        else:
            return response
        response.direct_passthrough=False
        db=database()
        log(db,document,"VIEW_ORIGINAL",g.get("approval_original") or response.get_data(),detail=detail)
        db.commit()
        response.headers["Cache-Control"]="private, no-store"
        return response


VERIFY = """<!doctype html><html lang="zh-Hant"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>康寧大學｜核定本查驗</title>
<style>body{margin:6vh auto;max-width:680px;padding:24px;color:#14304b;font:16px/1.7 system-ui}
article{padding:20px;border:1px solid #ccd9df;border-radius:12px}code{overflow-wrap:anywhere}
a{color:#00675e;font-weight:bold}h2{font-size:18px}output{display:block;font-weight:bold}</style>
康寧大學 · 資訊管理科<h1>核定本查驗</h1><article>單號 #{{doc}} · 系統留存檔指紋相符
<h2>簽核歷程</h2>{% for s in history %}<p>{{s.role}}　{{s.name}}<br>{{s.at}}　<code>{{s.code}}</code></p>{% endfor %}
<p>頁尾內容指紋　<code>{{content}}</code></p>核定檔 SHA-256<br><code>{{expected}}</code>
<p><a href="{{path}}/document.pdf">開啟系統留存的核定 PDF</a></p></article>
<h2>比對手上的 PDF</h2>檔案只在本機計算，不會上傳。<p><input type="file" accept="application/pdf"></p><output></output>
<script>document.querySelector('input').onchange=async e=>{
const out=document.querySelector('output');out.textContent='';
try{const hash=await crypto.subtle.digest('SHA-256',await e.target.files[0].arrayBuffer());
out.textContent=Array.from(new Uint8Array(hash),x=>x.toString(16).padStart(2,'0')).join('')==='{{expected}}'?'檔案完全相符':'檔案與核定本不符';}
catch{out.textContent='無法比對，請使用 HTTPS 開啟並選取 PDF。'}}</script></html>"""


def summary(document, item):
    import base64
    page=Image.new("RGB",(1240,1754),"white")
    draw=ImageDraw.Draw(page)
    draw.text((70,70),"康寧大學　簽核紀錄　#"+document,font=font(38),fill="#12345a")
    y=190
    for key,label in (("student_id","學號"),("business_name","申請事項"),("scholarship_name","獎助學金"),
                      ("name","名稱"),("leave_type","假別"),("start_date","起日"),("end_date","迄日"),
                      ("reason","事由"),("note","說明")):
        if item.get(key):
            text=label+"　"+str(item[key])
            for i in range(0,len(text),33):
                if y>1390:
                    break
                draw.text((70,y),text[i:i+33],font=font(31),fill="#12345a")
                y+=54
    buf=io.BytesIO()
    page.save(buf,"JPEG",quality=95)
    return [base64.b64encode(buf.getvalue()).decode()]
