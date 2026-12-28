"""Additional sign-off at each administrative review stage."""
import base64
import io
import json
import os
import sqlite3
import uuid
import approval_security as audit
from pypdf.errors import PdfReadError
from flask import current_app, g, jsonify, request, session, abort, Response
from PIL import Image

PATHS = {"/api/applications/review":"apps", "/api/admin/scholarship-applications":"scholarships",
         "/api/leave-requests/review":"leaves", "/api/campus/certs/review":"certs"}


def configured(key):
    return set(filter(None, map(str.strip, os.getenv(key, "").split(","))))


def director():
    return (session.get("role") in {"行政人員","教職員","處室承辦","內容管理人員","管理員","系統管理員"}
            and session.get("username") in configured("APPROVAL_DIRECTORS"))


def database():
    if "sign_db" not in g:
        os.makedirs(current_app.instance_path, exist_ok=True)
        db = g.sign_db = sqlite3.connect(os.path.join(current_app.instance_path, "signatures.sqlite"), timeout=20)
        db.execute("CREATE TABLE IF NOT EXISTS signatures (case_key TEXT PRIMARY KEY, meta TEXT, pages TEXT, pdf BLOB)")
        audit.init(db)
    return g.sign_db


def token(key, a):
    stage = a.get("current_stage", a.get("approval_stage", 1))
    return json.dumps([key, str(a["id"]), str(a["student_id"]), stage], ensure_ascii=False)


def lookup(key, a):
    row = database().execute("SELECT meta FROM signatures WHERE case_key=?", (token(key,a),)).fetchone()
    if row:
        return json.loads(row[0])
    direct = key in configured("APPROVAL_DIRECT_FORMS") or (
        key == "apps" and a.get("form_code") in configured("APPROVAL_DIRECT_FORMS"))
    return {"state":"pending_director" if direct else "pending_staff", "direct":direct, "revision":"initial"}


def install(app):
    audit.install(app,database)
    @app.teardown_request
    def close_sign_db(exc):
        db = g.pop("sign_db", None)
        if db is not None:
            db.close()

    @app.after_request
    def process(response):
        if not response.is_json or response.status_code != 200:
            return response
        if g.get("sign_pending"):
            if response.get_json().get("status") != "error":
                database().commit()
                if g.get("pdf_url"):
                    response.set_data(current_app.json.dumps(dict(response.get_json(),pdf_url=g.pdf_url,signature_code=g.approval_mark["code"])))
            return response
        key = PATHS.get(request.path)
        if session.get("role") == "老師" and key in ("apps","leaves"):
            return response
        if not key or request.method != "GET" or not configured("APPROVAL_DIRECTORS"):
            return response
        if request.args.get("status") not in ("pending","待審核","審核中",None):
            return response
        body = response.get_json()
        if not director() and session.get("role") != "科助" and session.get("username") not in configured("APPROVAL_STAFF"):
            body["data"] = []
        rows = []
        for a in body.get("data", []):
            meta = lookup(key,a)
            if meta["state"] != ("pending_director" if director() else "pending_staff"):
                continue
            a["signing"] = {k:v for k,v in meta.items() if k not in ("initial","signers")}
            if director() and meta.get("staff") and request.args.get("paper") == "1":
                a["pages"] = json.loads(database().execute("SELECT pages FROM signatures WHERE case_key=?",
                                                          (token(key,a),)).fetchone()[0])
            rows.append(a)
        body.update(data=rows, director=director())
        response.set_data(current_app.json.dumps(body))
        response.headers["Cache-Control"] = "no-store"
        return response

    @app.get("/api/approval-pdf/<revision>")
    def signed_document(revision):
        row = database().execute("SELECT meta,pdf,case_key FROM signatures WHERE json_extract(meta,'$.revision')=?",
                                 (revision,)).fetchone()
        if not row or not row[1] or session.get("username") not in json.loads(row[0])["signers"]:
            abort(404)
        db=database()
        audit.check_retention("-".join(json.loads(row[2])[:2]))
        expected=db.execute("SELECT file_hash_sha256 FROM approval_audit_logs WHERE revision=? AND signature_code IS NOT NULL",(revision,)).fetchone()
        if expected and expected[0]!=audit.digest(row[1]):
            abort(409)
        audit.log(db,"-".join(json.loads(row[2])[:2]),"VIEW_ORIGINAL",row[1],detail="下載簽核檔")
        db.commit()
        return Response(row[1], mimetype="application/pdf", headers={"Cache-Control":"no-store"})


def stamp(pages, pos):
    import applications
    if not isinstance(pages,list) or not 1 <= pos["page"] <= len(pages) <= 24:
        raise ValueError
    result = []
    for raw in pages:
        img = Image.open(io.BytesIO(base64.b64decode(raw,validate=True)), formats=["JPEG"])
        if img.size != (1240,1754):
            raise ValueError
        result.append(img.convert("RGB"))
    seal = dict(applications.current_seal(),audit=g.approval_mark)
    mark = Image.open(io.BytesIO(applications.pdf_stamp.seal_png(seal,applications.deps.seal_dir)))
    mark.thumbnail((248,158))
    page = result[pos["page"]-1]
    page.paste(mark,(pos["x"]+(248-mark.width)//2,pos["y"]+(158-mark.height)//2),mark)
    pdf = io.BytesIO()
    result[0].save(pdf,"PDF",save_all=True,append_images=result[1:],quality=95)
    out = []
    for img in result:
        buf = io.BytesIO()
        img.save(buf,"JPEG",quality=95)
        out.append(base64.b64encode(buf.getvalue()).decode())
    return json.dumps(out), pdf.getvalue()


def gate(key, a, approve, note):
    teacher = session.get("role") == "老師" and key in ("apps","leaves")
    single = not configured("APPROVAL_DIRECTORS") or teacher
    if teacher and configured("APPROVAL_DIRECTORS"):
        if lookup(key,a)["state"] != "pending_staff":
            return jsonify(status="error",message="案件已送主任簽核"),409
    if not single and not director() and session.get("role") != "科助" and session.get("username") not in configured("APPROVAL_STAFF"):
        return jsonify(status="error",message="僅限科助初審"),403
    db = database()
    db.execute("BEGIN IMMEDIATE")
    meta = {} if single else lookup(key,a)
    document = key+"-"+str(a["id"])
    data = request.get_json()
    is_head = director()
    user = session["username"]
    if not single and (meta["state"] != ("pending_director" if is_head else "pending_staff")
            or user in meta.get("signers",[]) or data.get("revision") != meta["revision"]):
        return jsonify(status="error",message="案件或簽核關卡已變更，請重新整理"),409
    revision = uuid.uuid4().hex
    meta["revision"] = revision
    record = dict(name=session.get("full_name") or user,at=audit.now(),note=note)
    pages = pdf = None
    import applications
    original = key == "apps" and applications.pdf_stamp.form_file(a)
    if approve:
        pos = data.get("stamp_position")
        if not pos and not single:
            return jsonify(status="error",message="請從簽核中心預覽蓋章"),400
        if not pos:
            offset = len(applications.stamps_of(a)) if original else 0
            pos = dict(x=896-(offset%4)*264,y=1492-(offset//4)*170,page=1)
        g.approval_mark = audit.identity(db)
        g.approval_mark["name"]=record["name"]
        if key=="apps":
            g.prior_approval_stamps=list(reversed(list(applications.stamps_of(a).values())))
        record.update(g.approval_mark)
        g.audit_seal = dict(applications.current_seal(),audit=g.approval_mark)
        if data.get("stamp_position"):
            g.audit_seal["position"]=pos
        raw = data.get("pages")
        if single and not original and not raw:
            raw = audit.summary(document,a)
        if meta.get("staff"):
            p = meta["staff"]["position"]
            if pos["page"] == p["page"] and abs(pos["x"]-p["x"])<248 and abs(pos["y"]-p["y"])<158:
                return jsonify(status="error",message="請避開科助印章"),400
            raw = json.loads(db.execute("SELECT pages FROM signatures WHERE case_key=?",(token(key,a),)).fetchone()[0])
        try:
            if original:
                seal = dict(applications.current_seal(),position=pos,audit=g.approval_mark)
                if meta.get("initial"):
                    g.initial_seal = seal["initial"] = meta["initial"]
                if not is_head and not single:
                    meta["initial"] = seal
                pdf,_ = applications.pdf_stamp.build(a,[*applications.stamps_of(a).values(),{"seal":seal}],applications.deps)
                pages = "null"
            else:
                pages,pdf = stamp(raw,pos)
        except (TypeError,ValueError,OSError,IndexError,PdfReadError):
            return jsonify(status="error",message="無法產生簽核文件，請確認頁面、字型與印章"),422 if original else 400
        meta.setdefault("signers",[]).append(user)
        role = "single" if single else "director" if is_head else "staff"
        meta[role] = dict(record,position=pos)
        meta["state"] = "approved" if is_head or single else "pending_director"
        final = meta["state"] == "approved"
        if key=="apps":
            final = final and a["current_stage"] >= len(a["stages"])-2
        if teacher and key=="leaves":
            final = a["start_date"]==a["end_date"]
        action = {"single":"SIGN_STAFF","director":"SIGN_DIRECTOR","staff":"SIGN_STAFF"}[role]
        pdf = audit.archive(db,document,revision,pdf,meta,final,action)
    elif is_head and data.get("target") == "staff":
        meta = dict(state="pending_staff",revision=revision,recheck=record)
    elif not is_head or data.get("target") == "student":
        meta.update(state="returned",returned=record)
    else:
        return jsonify(status="error",message="請選擇退回對象"),400
    if not approve:
        previous=db.execute("SELECT pdf FROM signatures WHERE case_key=?",(token(key,a),)).fetchone()
        audit.log(db,document,"REJECT",previous[0] if previous else None,revision=revision,
                  detail="退回科助" if meta["state"]=="pending_staff" else "退回學生")
    db.execute("INSERT OR REPLACE INTO signatures VALUES (?,?,?,?)",
               (token(key,a),json.dumps(meta),pages,pdf))
    g.sign_pending = True
    g.sign_state = meta["state"]
    if meta["state"].startswith("pending"):
        return jsonify(status="success",signature_code=g.approval_mark["code"] if approve else None,message="初審完成，已送科主任" if approve else "已退回科助重審",
                       pdf_url="/api/approval-pdf/"+revision if approve else None)
    g.pdf_url = "/api/approval-pdf/"+revision if approve else None
