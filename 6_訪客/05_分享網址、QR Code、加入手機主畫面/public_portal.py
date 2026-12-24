"""Public homepage sharing: encode only the configured canonical URL, never user/session data."""
import ipaddress
import os
from io import BytesIO
from urllib.parse import urlsplit, urlunsplit, quote

from flask import Blueprint, jsonify, Response
import qrcode
from qrcode.image.svg import SvgPathFillImage

bp = Blueprint('public_portal', __name__)


def public_site_url():
    raw = (os.getenv('PUBLIC_SITE_URL') or os.getenv('RENDER_EXTERNAL_URL') or '').strip(' ')
    if len(raw) > 2048:
        return None
    try:
        parsed = urlsplit(raw)
        host = (parsed.hostname or '').lower().rstrip('.')
        if parsed.scheme != 'https' or not host or parsed.username or parsed.password:
            return None
        if parsed.port not in (None, 443) or parsed.path not in ('', '/') or parsed.query or parsed.fragment:
            return None
        if host in ('localhost', 'localhost.localdomain') or host.endswith(('.localhost', '.local', '.internal')) or '.' not in host:
            return None
        try:
            if not ipaddress.ip_address(host).is_global:
                return None
        except ValueError:
            pass
        # Require a DNS hostname or a valid IPv6 literal and reject whitespace/control characters.
        if any(c.isspace() or ord(c) < 32 for c in raw) or '\\' in raw:
            return None
        return urlunsplit(('https', parsed.netloc, '/', '', ''))
    except ValueError:
        return None


def offline_site_url():
    """離線展示 (start_offline.bat 會設 OFFLINE_DEMO=1、SHARE_HOST=熱點 IP)：沒有公開網址時，
    首頁「網站分享 QR」改給熱點網址 http://熱點IP:port/，連同一個熱點的手機掃了就打得開"""
    if os.getenv('OFFLINE_DEMO') != '1':
        return None
    from lan_address import lan_host
    host = lan_host()
    port = str(os.getenv('PORT') or '8080').strip()
    if not host or not port.isdigit() or not 0 < int(port) < 65536:
        return None
    return f"http://{host}{'' if port == '80' else ':' + port}/"


def share_url():
    return public_site_url() or offline_site_url()


@bp.route('/api/public-site', methods=['GET'])
def public_site():
    url = share_url()
    text = '康寧大學資管科智慧校園服務平台\n' + (url or '')
    response = jsonify(status='success', title='康寧大學資管科智慧校園服務平台', public_url=url,
                       ready=bool(url), qr_url='/api/public-site/qr.svg' if url else None,
                       line_url='https://line.me/R/share?text=' + quote(text, safe='') if url else None)
    response.headers['Cache-Control'] = 'no-store'
    return response


@bp.route('/api/public-site/qr.svg', methods=['GET'])
def public_site_qr():
    url = share_url()
    if not url:
        return jsonify(status='error', message='公開網址尚未設定，請先完成網站上線。'), 409
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=8, border=4)
    qr.add_data(url)
    qr.make(fit=True)
    output = BytesIO()
    qr.make_image(image_factory=SvgPathFillImage).save(output)
    response = Response(output.getvalue(), mimetype='image/svg+xml')
    response.headers['Cache-Control'] = 'no-store'
    response.headers['Content-Disposition'] = 'inline; filename="smart-ukn-qr.svg"'
    response.headers['X-Content-Type-Options'] = 'nosniff'
    return response


@bp.get('/healthz')
def healthz():
    # A deployment health probe must not depend on MySQL or expose a session account.
    return jsonify(status='ok'), 200
