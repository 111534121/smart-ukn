"""Short lived, opt-in phone sign pad for a loopback-only workstation."""
import ipaddress
import secrets
import time
from pathlib import Path
from threading import Thread, Event
from flask import Flask, abort, request
from werkzeug.serving import make_server
from lan_address import lan_host
from .demo_gateway import LIMIT
from .placement import phone_entry


def temporary_url(token):
    host = lan_host()
    try:
        address = ipaddress.IPv4Address(host)
    except ValueError:
        return None
    if not address.is_private or address.is_loopback or address.is_unspecified or address.is_link_local:
        return None
    site = Flask("internship_pad", static_folder=None,
                 template_folder=str(Path(__file__).resolve().parents[1] / "applications" / "templates"))
    site.config.update(MAX_CONTENT_LENGTH=LIMIT, MAX_FORM_PARTS=2)
    finished = Event()

    @site.route("/internship/sign", methods=["GET", "POST"])
    def sign():
        key = request.headers.get("X-Demo-Sign", "")
        if (key or request.method == "POST") and not secrets.compare_digest(key.encode(), token.encode()):
            abort(404)
        response = site.make_response(phone_entry())
        if response.status_code == 410 or (request.method == "POST" and response.status_code == 200):
            finished.set()
        return response

    try:
        server = make_server(host, 0, site, threaded=True)
    except (OSError, SystemExit):
        return None
    server.timeout = 1

    def listen():
        end = time.monotonic() + 300
        with server:
            while not finished.is_set() and time.monotonic() < end:
                server.handle_request()

    Thread(target=listen, daemon=True).start()
    return f"http://{host}:{server.server_port}/internship/sign#{token}"
