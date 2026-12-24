"""Smart UKN 校園生活新功能 (行事曆、選課檢查、證照審核、科上通知、租借、地圖、天氣…)。

app.py 最後呼叫 campus.init_app(app, deps) 註冊所有 blueprint；deps 為 app.py 既有的資料與函式。
"""
from . import calendar_ext, certificates, counseling, courses_ext, events, facilities, info, messaging, records, reports, rules_ext, services, visits
from .common import deps as _deps
from . import admin_cases
from . import line_notifications
from . import line_binding
from . import line_bot
from . import teacher_admin
from . import meetings
from . import course_changes
from . import issue_reports
from . import source_watch
from . import site_pages
from . import office_hours
from . import announce_ingest
from . import lost_found
from . import class_meetings
from . import curriculum


def init_app(app, deps):
    _deps.__dict__.update(deps.__dict__)
    for module in (calendar_ext, courses_ext, rules_ext, certificates, messaging, counseling,
                   facilities, info, services, reports, records, visits, admin_cases, events, line_notifications,
                   line_binding, line_bot, teacher_admin, meetings, course_changes, issue_reports, source_watch, site_pages, office_hours, announce_ingest, lost_found, class_meetings, curriculum):
        app.register_blueprint(module.bp)
    site_pages.init_app(app)
    with app.app_context():
        certificates.init_sync()
