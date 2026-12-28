"""資管科 03 期中進度審查申請表。每次簽名只對當次送件有效。"""
import hashlib
import io
import os
import secrets
import time

from flask import current_app, request, session, render_template, make_response, send_file
from PIL import Image
from applications import _qr_svg
from applications.seals import SealStore
from . import (bp, get_team, _store, _save, _ts, _ok, _error, _upload_dir,
               _is_advisor, _office_team)

TRACKS = {"software": "資訊軟體開發", "business": "商務網站經營"}
FIELDS = {
    "software": [("overview","專題概述與架構"), ("progress","分工及進度（已完成與進行中）"),
                 ("dictionary","資料字典（全部資料表）"), ("repository","Repository 更新紀錄")],
    "business": [("overview","專題概述與架構"), ("progress","本學期執行進度（方法、困難與解決途徑）"),
                 ("outputs","預期完成工作項目及成果（含甘特圖）"), ("references","參考文獻")],
}


def parse_form(team, data):
    track = data.get("track")
    if track not in TRACKS:
        raise ValueError("請選擇專題組別")
    year = data.get("year", "").strip()
    if not (year.isascii() and year.isdigit() and len(year) == 3):
        raise ValueError("請填寫三位數畢業級別")
    result = {"year": year, "track": track, "date": _ts()[:10]}
    fields = FIELDS[track] + [("member_"+sid, "每位組員的 GitHub 活動" if track=="software" else "每位組員的工作分配") for sid in (m["student_id"] for m in team["members"])]
    for key, label in fields:
        value = data.get(key, "").strip()
        if not value or len(value)>20000:
            raise ValueError(f"請填寫{label}，每欄限兩萬字")
        result[key] = value
    if len("".join(result["overview"].split())) < 600:
        raise ValueError("專題概述與架構至少 600 字（不含空白）")
    return result


def score(value):
    import decimal
    try:
        n = decimal.Decimal(str(value))
        if n.is_finite() and 0 <= n <= 100 and n.as_tuple().exponent >= -2:
            return float(n)
    except decimal.InvalidOperation:
        pass
    raise ValueError("請填寫 0 到 100 分，最多兩位小數")


def _signatures():
    return SealStore(os.path.join(_upload_dir(), "midterm-signatures"))


def _hash(token):
    return hashlib.sha256(token.encode()).hexdigest()


ROLES = {"審查中": "指導老師", "待科助審查": "科助", "待科主任複審": "科主任"}
KEYS = {"指導老師": "signature", "科助": "staff_signature", "科主任": "director_signature"}


def directors():
    from signing import configured
    return configured("IM_PROJECT_DIRECTORS") or configured("APPROVAL_DIRECTORS") or {"im"}


def director():
    if session.get("role") == "資管科主任":
        return session.get("username") in {"im", "imchair"} and session.get("username") in directors()
    if session.get("username") == "im":
        return False  # 簡稱只授權給資管科主任角色
    return session.get("role") in {"行政人員","教職員","處室承辦","內容管理人員","管理員","系統管理員"} and session.get("username") in directors()


def office():
    from campus.class_events import local_assistant
    from signing import configured
    return local_assistant() or (session.get("role") in {"科助","行政人員","處室承辦"} and
                                 session.get("username") in (configured("IM_PROJECT_STAFF") or {"cs"}))  # 沒設定時預設科助帳號 cs (跟 imchair 同樣做法)


def _can_log_in(username):
    """科主任帳號現在能不能登入：資料庫裡要有、沒停用、有設密碼 (! 開頭是「未設定密碼」記號)"""
    from admin_db import query_one
    try:
        row = query_one("SELECT password_hash, is_active, role FROM users WHERE username=%s", (username,))
    except Exception:
        return True  # 查不到資料庫就照舊等主任簽，不要擅自讓科辦代簽
    if not row:
        # 資料庫沒有 imchair 時，本機可以用 instance/imchair.hash 登入 (start_midterm_demo.py)
        return username == "imchair" and os.path.isfile(os.path.join(current_app.instance_path, "imchair.hash"))
    if username == "im" and row.get("role") != "資管科主任":
        return False
    if row.get("is_active") is not None and int(row["is_active"]) == 0:
        return False
    stored = str(row.get("password_hash") or "")
    return bool(stored) and not stored.startswith("!")


def director_unavailable():
    """12/27：科主任 (imchair) 沒設密碼 / 沒帳號 → 科主任關卡交給科辦 cs 代簽，不要卡在待科主任複審"""
    return not any(_can_log_in(u) for u in directors())


def proxy_chair():
    return office() and not director() and director_unavailable()


def allowed(team):
    if not team or team.get("demo"):
        return False
    st = team["stages"]["midterm"]
    proxy = st["status"] == "待科主任複審" and proxy_chair()
    # 同一人不能簽兩關；科辦代簽主任關卡是例外 (簽名會註明「科辦代簽」)
    if not proxy and any((st.get(k) or {}).get("account") == session.get("username") for k in KEYS.values()):
        return False
    return {"審查中": _is_advisor(team), "待科助審查": office() and not director(),
            "待科主任複審": director() or proxy}.get(st["status"], False)


def progress(st):
    return [dict(role=role, by=st[key]["by"], at=st[key]["at"], comment=st[key].get("comment",""))
            for role,key in KEYS.items() if st.get(key)]


def _match(st, token):
    return st["status"] in ROLES and st.get("pending_stage")==st["status"] and st.get("pending_hash")==_hash(token)


@bp.post("/api/projects/teams/<int:team_id>/midterm/sign-link")
def sign_link(team_id):
    from campus.meetings import share_base
    team = get_team(team_id)
    data = request.get_json(silent=True) or {}
    with _store().lock:
        if not allowed(team):
            return _error("目前非您的簽核關卡",403)
        st = team["stages"]["midterm"]
        advisor = st["status"] == "審查中"
        try:
            points = score(data.get("score")) if advisor else None
        except ValueError as e:
            return _error(str(e))
        version = len(st.get("versions",[]))+1
        if data.get("version")!=version or not st.get("form"):
            return _error("請確認送件版本及申請表是否完整",409)
        os.makedirs(_signatures().folder,exist_ok=True)
        token, _ = _signatures().new_sign_token(session["username"], team["advisor"] if advisor else session.get("full_name") or session["username"], time.time(), minutes=5)
        st.update(pending_stage=st["status"], pending_hash=_hash(token), pending_score=points)
        st.pop("pending_image",None)
        _save()
    path=f"/projects/sign/{team_id}/{token}"
    link = share_base()+path
    if os.getenv("MIDTERM_DEMO_DIR"):
        tunnel = current_app.config.get("MIDTERM_TUNNEL")
        base = tunnel() if tunnel else None
        link = f"{base}/demo-midterm/{team_id}#{token}" if base else None
    return _ok({"token":token,"path":path,"qr":_qr_svg(link).decode() if link else None,"score":points})


@bp.route("/projects/sign/<int:team_id>/<token>",methods=["GET","POST"])
def sign_page(team_id,token):
    team=get_team(team_id)
    store=_signatures()
    with _store().lock:
        info=store.sign_token(token,time.time())
        st=team["stages"]["midterm"] if team else {}
        if not info or not team or not _match(st,token):
            return _error("連結已失效，請由簽核人重新產生",410)
        if request.method=="GET":
            context=f"{team['name']} · {team['topic']} · 第 {len(st.get('versions',[]))+1} 版 · {ROLES[st['status']]}"
            if st["pending_score"] is not None:
                context += f" · {st['pending_score']} 分"
            return render_template("seal_sign.html",valid=True,name=info["name"],project=context,token=token),200,{"Cache-Control":"no-store","Referrer-Policy":"no-referrer"}
        return receive_signature(st,store,token)


def receive_signature(st,store,token):
    """Store a single hand-drawn signature while the caller holds the case lock."""
    upload=request.files.get("signature")
    if not upload:
        return _error("請先手寫簽名")
    try:
        image=Image.open(io.BytesIO(upload.read(2*1024*1024+1)))
        if image.format!="PNG" or image.width*image.height>5000000:
            raise ValueError()
        image=image.convert("RGBA")
        paper=Image.new("RGB",image.size,"white")
        paper.paste(image,mask=image.getchannel("A"))
        lo,hi=paper.convert("L").getextrema()
        if hi-lo<40 or min(image.size)<4:
            raise ValueError()
        buf=io.BytesIO()
        paper.save(buf,format="PNG")
    except (ValueError,OSError,Image.DecompressionBombError):
        return _error("簽名空白或格式錯誤，請重新簽名")
    filename="mid-"+secrets.token_hex(16)+".png"
    with open(os.path.join(_upload_dir(),filename),"xb") as f:
        f.write(buf.getvalue())
    store.use_sign_token(token)
    st["pending_image"]=filename
    _save()
    return _ok(message="已簽名，請返回審查頁確認送出")


def confirm_signature(st, data):
    token=data.get("signature_token")
    if not isinstance(token,str) or not _match(st,token):
        raise ValueError("請先為本版申請表手寫簽名")
    info=_signatures().token_info(token)
    if not info or not info["used"] or info["expires"]<=time.time() or info["username"]!=session["username"] or not st.get("pending_image"):
        raise ValueError("尚未簽名或連結已逾時，請重新簽名")
    if st["status"]=="審查中" and score(data.get("score"))!=st["pending_score"]:
        raise ValueError("評分變更後請重新簽名")
    key = KEYS[ROLES[st["status"]]]
    proxy = st["status"] == "待科主任複審" and not director()
    st[key]=dict(account=session["username"], comment=str(data.get("comment") or "").strip(), score=st.pop("pending_score"),
                 by=info["name"] + ("（科辦代簽）" if proxy else ""),at=_ts(),image=st.pop("pending_image"))
    if proxy:
        st[key]["proxy"] = True
    st.pop("pending_hash")
    st.pop("pending_stage")


@bp.get("/api/projects/teams/<int:team_id>/midterm/sign-status/<token>")
def sign_status(team_id,token):
    team=get_team(team_id)
    if not allowed(team):
        return _error("無權查看",403)
    st=team["stages"]["midterm"]
    info=_signatures().token_info(token)
    if not info or info["username"]!=session["username"] or not _match(st,token) or info["expires"]<=time.time():
        return _error("連結已失效",410)
    return _ok(bool(st.get("pending_image")))


@bp.get("/projects/<int:team_id>/midterm/<int:version>")
def print_form(team_id,version):
    team=get_team(team_id)
    from . import _is_member
    if not team or not (_is_member(team) or _is_advisor(team) or _office_team(team)):
        return _error("無權查看",403)
    current=team["stages"]["midterm"]
    versions=current.get("versions",[])+[current]
    if not 1<=version<=len(versions) or not versions[version-1].get("form"):
        return _error("此版沒有線上表單",404)
    st=versions[version-1]
    form=st["form"]
    if request.args.get("pdf"):
        if not st.get("office_approved") or len(progress(st)) != 3:
            return _error("尚未完成三方簽核",409)
        from .midterm_pdf import render
        response=send_file(render(team,st,version),mimetype="application/pdf",as_attachment=True,
                           download_name=f"midterm-{team_id}-v{version}.pdf")
    elif request.args.get("signature"):
        key={"1":"signature","staff":"staff_signature","director":"director_signature"}.get(request.args["signature"])
        if not key or not st.get(key):
            return _error("尚未簽名",404)
        response=send_file(os.path.join(_upload_dir(),st[key]["image"]),mimetype="image/png")
    else:
        response=make_response(render_template("midterm.html",team=team,version=version,st=st,form=form,
            fields=FIELDS[form["track"]],track=TRACKS[form["track"]]))
    response.headers["Cache-Control"]="private, no-store"
    return response
