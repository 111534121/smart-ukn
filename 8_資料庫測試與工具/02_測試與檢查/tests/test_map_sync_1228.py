"""12/28 新版 SVG 地圖：大樓對應地圖形狀 (map_id)、生活點位置 (map_x/map_y) 都存在共用資料，學生端和後台看同一份"""
import re
from pathlib import Path

from campus import facilities

SVG = Path(__file__).resolve().parent.parent / "static" / "img" / "ukn-campus-map.svg"


def test_feature_ids_exist_in_svg():
    text = SVG.read_text(encoding="utf-8")
    for fid in facilities.MAP_FEATURE_IDS:
        assert f'id="{fid}"' in text, fid
    for b in facilities.CAMPUS_BUILDINGS:
        assert not b.get("map_id") or b["map_id"] in facilities.MAP_FEATURE_IDS


def test_stairs_and_elevators_name_their_building():
    text = SVG.read_text(encoding="utf-8")
    assert len(re.findall(r'class="stair" data-building="(A|E|C)"', text)) == 7
    assert len(re.findall(r'class="elevator" data-building="(A|CIH|E|C)"', text)) == 6


def test_public_map_has_map_ids_and_spot_positions(client):
    data = client.get("/api/campus/map").get_json()
    ids = {b["code"]: b.get("map_id") for b in data["buildings"]}
    assert ids["C"] == "building-first" and ids["BBC"] == "sports-field"
    names = {b["code"]: b["name"] for b in data["buildings"]}
    assert names["BBC"] == "學生運動場"
    spots = {s["id"]: s for s in data["spots"]}
    for sid in ("delivery", "delivery_gate", "familymart"):
        assert spots[sid]["map_x"] and spots[sid]["map_y"], sid


def test_admin_changes_map_position_and_public_map_follows(client, login):
    login("admin")
    res = client.get("/api/admin/campus-map").get_json()
    assert {f["id"] for f in res["map_features"]} == set(facilities.MAP_FEATURE_IDS)
    # 同一個形狀不能給兩棟
    bad = client.put("/api/admin/campus-map/buildings/D", json={"map_id": "building-first"})
    assert bad.status_code == 400 and "已經給" in bad.get_json()["message"]
    assert client.put("/api/admin/campus-map/buildings/D", json={"map_id": "nope"}).status_code == 400
    # 改了之後學生端讀到的一樣；沒送座標時原本的座標不會被改掉
    before = next(b for b in client.get("/api/campus/map").get_json()["buildings"] if b["code"] == "C")
    assert client.put("/api/admin/campus-map/buildings/C", json={"map_id": ""}).status_code == 200
    assert client.put("/api/admin/campus-map/buildings/D", json={"map_id": "building-first"}).status_code == 200
    pub = {b["code"]: b for b in client.get("/api/campus/map").get_json()["buildings"]}
    assert pub["D"]["map_id"] == "building-first" and pub["C"]["map_id"] == ""
    assert pub["C"]["x"] == before["x"]
