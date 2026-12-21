"""Local six-case walkthrough. Run with python start_midterm_demo.py."""
import os
import secrets
from pathlib import Path


def main():
    from werkzeug.security import generate_password_hash
    root = Path(__file__).resolve().parent / "instance" / "midterm-demo"
    root.mkdir(exist_ok=True, parents=True)
    os.environ.update(
        MIDTERM_DEMO_DIR=str(root), CAMPUS_DATA_DIR=str(root / "campus"),
        PROJECT_UPLOAD_DIR=str(root / "uploads"), CAMPUS_DEMO_DATA="0",
        IM_PROJECT_DIRECTORS="imchair", APPROVAL_DIRECTORS="", IM_PROJECT_STAFF="",
        PYTHON_DOTENV_DISABLED="1", SECRET_KEY=secrets.token_hex(32),
        SESSION_COOKIE_SECURE="0", PUBLIC_SITE_URL="http://127.0.0.1:8023",
        LINE_CHANNEL_ACCESS_TOKEN="", SMTP_HOST="", LINE_DEMO_ENABLED="0"
    )
    from app import app
    from im_projects.seed_midterm import seed
    from flask import request, abort
    app.instance_path = str(root)
    app.config["SESSION_COOKIE_NAME"] = "midterm_demo_session"

    @app.before_request
    def local_only():
        if (request.remote_addr != "127.0.0.1" or request.host != "127.0.0.1:8023"
                or request.headers.get("X-Forwarded-For") or request.headers.get("Forwarded")):
            abort(403)

    ids = seed()
    password = str(10**9 + secrets.randbelow(9*10**9))
    (root / "imchair.hash").write_text(generate_password_hash(password), encoding="utf-8")
    print("期中審查展示案件", ids)
    print("登入 http://127.0.0.1:8023/login")
    print("學生 student1 / 指導老師 teacher1 / 科助 cs，測試密碼 123456")
    print("主任 imchair 本次密碼", password, flush=True)
    import sys
    if "--ngrok" in sys.argv:
        from im_projects.demo_gateway import serve
        return serve(app)
    app.run(host="127.0.0.1", port=8023, debug=False, use_reloader=False)


if __name__ == "__main__":
    main()
