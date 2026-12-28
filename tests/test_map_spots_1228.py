"""12/28 校園地圖照「校園安全及危險區域緊急疏散圖」：外送取餐點在 C、E 棟中間，生活點不壓到大樓"""
from campus import facilities


def test_map_api_has_delivery_spot(client):
    d = client.get("/api/campus/map").get_json()
    spot = next(s for s in d["spots"] if s["id"] == "delivery")
    assert spot["name"] == "外送取餐" and "C 棟" in spot["detail"] and "E 棟" in spot["detail"]
    # 圖示中心不落在任何大樓範圍裡
    for b in d["buildings"]:
        assert not (b["x"] < spot["x"] < b["x"] + b["w"] and b["y"] < spot["y"] < b["y"] + b["h"]), b["name"]
    by = {b["code"]: b for b in d["buildings"]}
    e, c = by["E"], by["C"]
    road = next(r for r in d["layout"]["roads"] if r["points"][0][0] == r["points"][-1][0] and e["x"] + e["w"] < r["points"][0][0] < c["x"])
    assert road  # E、C 中間有一條直的路
    assert d["gate"]["x"] < by["PRK"]["x"]  # 大門在停車場、警衛室左邊 (疏散圖的學校大門)

def test_spots_default_in_map_config():
    assert any(s["id"] == "delivery" for s in facilities.SPOTS)


def test_safety_layer_from_evacuation_map(client):
    d = client.get("/api/campus/map").get_json()
    sf = d["safety"]
    assert sf["source"] == "康寧大學校園安全及危險區域緊急疏散圖"
    assert [z["id"] for z in sf["danger"]] == [1, 2, 3] and all(z["note"] for z in sf["danger"])
    assert len(sf["aed"]) == 2 and len(sf["buttons"]) >= 10
    codes = {b["code"] for b in d["buildings"]}
    assert set(sf["evac"]) <= codes
    assert "七十五巷" in d["gate"]["name"]
    assert [p["name"] for p in sf["phones"]] == ["公共電話"]


def test_layout_traced_from_evacuation_map(client):
    d = client.get("/api/campus/map").get_json()
    L = d["layout"]
    assert L["fence"].startswith("M") and len(L["street"]) == 4 and L["trail"]["label"] == "步道"
    by = {b["code"]: b for b in d["buildings"]}
    assert {by[k].get("shape") for k in ("KNP", "AGP", "YSP")} == {"circle"} and by["BBC"]["shape"] == "tri"
    assert len(by["C"]["poly"]) == 10 and by["A"]["vertical"]  # 第一教學大樓照使用者手繪
    c, lib = by["C"], by["D"]  # 圖書館是左邊的小方塊
    assert lib["label"] == "圖書館" and lib["x"] + lib["w"] < 43.3 and lib["y"] + lib["h"] < 46
    assert any(sh["code"] == "C" and sh["label"] == "樓梯" for sh in L["shapes"]) and L["lines"]


def test_delivery_outside_fence_and_elevators(client):
    d = client.get("/api/campus/map").get_json()
    spot = next(s for s in d["spots"] if s["id"] == "delivery")
    assert "圍欄外" in spot["detail"] and "不能進校園" in spot["detail"]
    # 外圍左下那段：(1.4, 31.5) → (47, 61.2)；外送點要在線的下面 (校外)
    fy = 31.5 + (spot["x"] - 1.4) * (61.2 - 31.5) / (47 - 1.4)
    assert spot["y"] - spot["r"] > fy
    assert {e["code"] for e in d["layout"]["elevators"]} == {"A", "C", "CIH", "D"}
    assert [e["name"] for e in d["safety"]["exits"]] == ["後門出口", "側門出口"]
