"""Read-only department inbox for the existing internship workflow."""
import os
from flask import jsonify
import secure_docs
from campus.class_events import ROOMS, room_name
from . import _intern, _flow_status, _sites, deps


def _resume(data, sid):
    ref = data["resumes"].get(sid)
    doc = secure_docs.get_doc(ref["doc"]) if ref else None
    if (doc and doc.get("status") == secure_docs.ATTACHED
            and str(doc.get("owner_student_id")) == sid
            and doc.get("context") == {"kind": "internship", "id": sid}):
        return doc


def dashboard(roster, sid):
    data = _intern()
    people = {str(r["id"]): (r["name"], room_name(r["room"])) for r in roster
              if room_name(r["room"]) in ROOMS}
    # A local roster file can contain only one class. Resolve other applicants
    # against the student record, never the submitted form or client input.
    if not os.getenv("MIDTERM_DEMO_DIR"):
        for key in (data["choices"].keys() | data["resumes"].keys()) - people.keys():
            student = deps.load_student(key) or {}
            room = room_name(student.get("class_name"))
            if room in ROOMS:
                people[key] = (student.get("full_name"), room)
    if sid is not None:
        if sid in people and _flow_status(data["choices"].get(sid)) == "已送科助":
            doc = _resume(data, sid)
            if doc:
                return secure_docs.redacted_response(doc["id"], "履歷")
        return jsonify(error="無可查看的履歷"), 404

    sites = {s["id"]: s for s in _sites()}
    rows = []
    for key, (name, room) in sorted(people.items()):
        rec = data["choices"].get(key) or {}
        status = _flow_status(rec) or "尚未填寫"
        row = dict(id=key, name=name, room=room, status=status, uploaded=key in data["resumes"],
                   choices=[], submitted_at=rec.get("submitted_at") if status != "草稿" else "")
        if status == "已送科助":
            row.update(choices=[dict(name=sites.get(c, {}).get("name", "已下架單位"),
                                     role=sites.get(c, {}).get("role")) for c in rec["choices"]],
                       advisor=rec.get("advisor_name"), comment=rec.get("advisor_comment"),
                       forwarded_at=rec.get("forwarded_at"), preview=bool(_resume(data, key)))
        rows.append(row)
    return jsonify(students=rows, sites=[dict(name=s["name"], role=s.get("role"))
                                        for s in sites.values() if not s.get("retired")]), 200, {"Cache-Control": "private, no-store"}
