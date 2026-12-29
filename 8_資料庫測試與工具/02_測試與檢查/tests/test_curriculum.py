"""課程地圖與課程大綱：資料對得上資管科官網 111 學年度入學修業科目表；課名比對；沒公開的欄位標待補"""
from collections import Counter

from campus import curriculum as cur


def test_matches_official_table_totals():
    req = [c for c in cur.COURSES if c["required"]]
    assert sum(c["credits"] for c in req) == cur.REQUIRED_CREDITS == 181
    per = Counter()
    for c in req:
        for s, v in c["semesters"].items():
            per[s] += v
    # 修業科目表「各學期必修學分數」
    assert [per[s] for s in cur.SEMESTERS] == [29, 28, 28, 24, 22, 23, 13, 0, 8, 6]
    for c in cur.COURSES:  # 每門課各學期學分加起來等於總學分
        assert not c["semesters"] or sum(c["semesters"].values()) == c["credits"], c["name"]


def test_name_matching():
    f = lambda n: (cur.find_course(n) or {}).get("plain_name")
    assert f("一年國文") == "國文"
    assert f("體育─球類運動") == "體育"
    assert f("本土語文") == "本土語文/台灣手語"
    assert f("生涯規劃") == "生涯規畫"
    assert f("進階分類通識課程-國文藝術類(文學與人生)") == "進階分類通識課程國文藝術類"
    assert f("進階分類通識數學類") == "進階分類通識課程數學類"
    assert f("程式設計(一)") == "程式設計"
    assert f("資料庫管理實務(SQL)") == "資料庫管理實務(SQL)"
    assert f("臨床檢查報告判讀與應用") is None


def test_syllabus_api(client):
    assert client.get("/api/courses/syllabus").status_code == 400
    d = client.get("/api/courses/syllabus?name=會計學").get_json()["data"]
    assert d["found"] and d["credits"] == 6 and d["note"] == "會計丙級" and d["grading"] == cur.TODO
    assert "2年級上學期" in d["semesters"]
    d = client.get("/api/courses/syllabus?name=沒有這門課").get_json()["data"]
    assert not d["found"] and d["category"] == cur.TODO
    elective = next(c for c in cur.COURSES if c["name"] == "微電影製作 (選修)")
    d = client.get(f"/api/courses/syllabus?name=微電影製作&map_id={elective['id']}").get_json()["data"]
    assert d["credits"] == 3 and d["required"] is False


def test_map_personalized(client, login):
    res = client.get("/api/courses/curriculum-map").get_json()
    assert not res["personalized"] and len(res["data"]) == len(cur.COURSES)
    assert all(c["status"] == "" for c in res["data"])
    login("student1")
    res = client.get("/api/courses/curriculum-map").get_json()
    assert res["personalized"] and res["totals"]["total"] == 220
