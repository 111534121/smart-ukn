"""tools/set_password.py：終端機重設密碼、照科助權限建立 cs (不碰真的資料庫)"""
import os
import sys

import pytest
from werkzeug.security import check_password_hash

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import set_password  # noqa: E402


class DB:
    def __init__(self, users):
        self.users, self.calls = users, []

    def query_one(self, sql, params):
        return next((u for u in self.users if u["username"] == params[0]), None)

    def execute_db(self, sql, params):
        self.calls.append((sql, params))


def answers(*values):
    it = iter(values)
    return lambda prompt="": next(it)


def test_create_assistant_stores_hash_only():
    db = DB([])
    set_password.run("cs", create=True, prompt=answers("12ab", "135792", "135792"), db=db)
    sql, params = db.calls[0]
    assert sql.startswith("INSERT INTO users") and params[0] == "cs" and params[2] == "科助"
    assert check_password_hash(params[1], "135792") and "135792" not in str(params[2:])


def test_reset_existing_and_refuse_missing_without_flag():
    db = DB([{"user_id": 7, "username": "cs", "role": "科助", "full_name": "科助", "is_active": 1}])
    set_password.run("cs", prompt=answers("246810", "246811", "246810", "246810"), db=db)
    sql, params = db.calls[0]
    assert sql.startswith("UPDATE users") and params[1] == 7 and check_password_hash(params[0], "246810")
    with pytest.raises(SystemExit):
        set_password.run("nobody", prompt=answers(), db=DB([]))


def test_three_bad_inputs_change_nothing():
    db = DB([{"user_id": 7, "username": "cs", "role": "科助", "full_name": "科助", "is_active": 1}])
    with pytest.raises(SystemExit):
        set_password.run("cs", prompt=answers("１２３４５６", "x", "1"), db=db)
    assert not db.calls


def test_db_cs_assistant_gets_assistant_workbench(client):
    with client.session_transaction() as s:
        s.update(username="cs", role="科助", full_name="資管科科助", user_id=999)
    import app
    with app.app.test_request_context():
        from flask import session
        session.update(username="cs", role="科助")
        from campus import class_events
        from im_projects import midterm
        assert app.staff_landing() == "/im-office.html" and class_events.scoped_role() and midterm.office()
