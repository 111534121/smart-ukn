"""校園空間：教室租借、櫃子租借、校園地圖 (新生找教室)、老師辦公室與目前是否上課。

建築物、教室、辦公室與櫃子為示範資料；請依學校實際配置修改 CAMPUS_BUILDINGS / ROOMS / TEACHER_OFFICES。

教室租借與櫃子租借的預約紀錄交給 campus/facilities_store.py：有 MySQL 表時走資料庫，
連不上或還沒建表則退回 data/campus_store.json。
"""
import copy
import re
from datetime import datetime, date, timedelta

from . import official_map
from flask import Blueprint, request

from dashboard.demo_data import PERIOD_TIMES
from . import facilities_store as db
from . import teachers_store
from .common import deps, error, ok, require, store, now_str, current_user, user_key, SCHOOL_STAFF_AND_ADMIN_ROLES

bp = Blueprint("campus_facilities", __name__)
BOOKING_MAX_DAYS_AHEAD = 180  # 借教室最遠能借到半年後 (防呆：擋 5 年後這種打錯的日期)

# 節次時間與首頁課表共用 (康寧作息：08:30 第一節，每節 50 分鐘)
PERIODS = PERIOD_TIMES

# 校園地圖 (示意圖座標，畫布 100 x 72)；依「康寧大學台北校區 無障礙設施示意圖」實際配置繪製，
# 有教室的大樓沿用單一字母代碼 (配合教室代碼猜測規則，例如 A402 = 第一教學大樓 4 樓)，
# 廣場/戶外空間等非教學空間用較長代碼，避免跟教室代碼猜測規則混淆
# 2026-12-12 改成官方資料：大樓代碼、樓層數依試算表「大樓樓層數」(113 校舍建築物面積，校務資訊公開 1-3-4)。
# 第二教學大樓是 E 棟 (以前寫成 B)；宿舍與學生餐廳都在慈暉樓裡，不是獨立的大樓；圖書館是克明樓。
# 行政大樓官方面積表寫 5 層，但分機表與護理科手冊有 A6xx 房間，先照實際有房間的 6 層畫，待核對。
MAP_DATA_VERSION = 3  # 改了官方資料就 +1；v2→v3 只補欄位與新處室 (見 _upgrade_map_config)，後台改過的內容保留
CAMPUS_BUILDINGS = [

    {"code": "GRD", "map_id": "guardhouse", "name": "警衛室", "x": 7.4, "y": 30.2, "w": 7.6, "h": 5, "floors": 1, "desc": "校門口警衛室，門禁與訪客登記"},
    {"code": "A", "map_id": "building-admin", "name": "行政大樓", "x": 17.2, "y": 9.0, "w": 6.9, "h": 15.6, "poly": [[17.2, 10.3], [22.7, 9.0], [24.1, 23.3], [18.5, 24.6]], "vertical": True, "floors": 6, "basements": 1, "desc": "1F 學務處、總務處、軍訓室；2F 教務處、先雲廳；3F 會計室、人事室、康寧廳；5F 校長室、副校長室、秘書室；6F 護理科、研發處、通識教育中心、國際暨兩岸事務處"},
    {"code": "KNP", "map_id": "plaza-kangning", "name": "康寧廣場", "x": 24.3, "y": 13.8, "w": 7.6, "h": 9.6, "shape": "circle", "floors": 1, "desc": "戶外廣場，升旗台所在，校慶與社團活動常用場地"},
    {"code": "CIH", "map_id": "building-cih", "name": "慈暉樓", "x": 34.3, "y": 3.2, "w": 22.3, "h": 21.7, "floors": 5, "basements": 1, "desc": "企業管理科、學生宿舍、學生餐廳；B1 產學營運暨推廣教育處"},
    {"code": "PRK", "map_id": "parking", "name": "停車場（地下室）", "label": "停車場", "sub": "地下室", "x": 6.7, "y": 22.1, "w": 6.2, "h": 4.4, "floors": 1, "desc": "地下停車場，從校門口旁的入口往下；第二教學大樓地下二樓也有停車場"},
    {"code": "AGP", "map_id": "plaza-angel", "name": "天使廣場", "x": 15.1, "y": 28.5, "w": 8.4, "h": 9.6, "shape": "circle", "floors": 1, "desc": "戶外廣場，鄰近停車場與第二教學大樓入口"},
    {"code": "E", "map_id": "building-e", "name": "第二教學大樓", "x": 23.5, "y": 28.1, "w": 12.3, "h": 17.8, "poly": [[23.5, 29.4], [34.7, 28.1], [35.8, 44.6], [24.6, 45.9]], "floors": 5, "basements": 3, "desc": "應外科、長照系、嬰保系、數位影視動畫科；地下二樓停車場"},
    {"code": "D", "name": "克明樓（圖書館）", "x": 39.6, "y": 37.4, "w": 7.4, "h": 8.2, "vertical": False, "label": "圖書館", "label_at": [43.3, 41.2], "floors": 5, "desc": "1F 閱覽室、視聽中心；2F 閱覽室、自學室；3～5F 書庫及閱覽室", "hide_code": True},
    {"code": "YSP", "map_id": "plaza-east", "name": "于斆廣場", "x": 64.4, "y": 27.4, "w": 8.8, "h": 10, "shape": "circle", "floors": 1, "desc": "戶外廣場，鄰近野聲館"},
    {"code": "C", "map_id": "building-first", "name": "第一教學大樓", "x": 39.5, "y": 32.9, "w": 22, "h": 19.6, "poly": [[51.2, 32.9], [61.5, 33.8], [61.5, 52.5], [39.5, 52], [39.6, 46], [43.25, 46.2], [43, 49.1], [55.4, 49.1], [56.05, 37.7], [51.2, 37.5]], "label_at": [58.75, 43.4], "vertical": True, "floors": 6, "basements": 1, "desc": "教室、實驗室；2F 資圖中心；3F 資管科辦公室、視光科辦公室；5F 資管、視光、長照、護理教師研究室；6F 教室、企管科教師研究室"},
    {"code": "SAC", "map_id": "building-sac", "name": "野聲館", "x": 65.7, "y": 44.4, "w": 10.7, "h": 19.4, "floors": 2, "basements": 1, "desc": "體育組辦公室、舞蹈教室、體適能中心"},
    {"code": "BBC", "map_id": "sports-field", "name": "學生運動場", "x": 78.0, "y": 44.1, "w": 19.6, "h": 22.1, "shape": "tri", "floors": 1, "desc": "戶外空間，官方疏散圖標示為學生運動場"},

]
GATE = {"name": "大門 (康寧路三段七十五巷)", "x": 2.2, "y": 28.8}  # 疏散圖：停車場與警衛室旁
# 地圖上的生活點 (12/28)：外送取餐在第一教學大樓 (C) 與第二教學大樓 (E) 中間的通道旁。
# 座標跟大樓同一套 (viewBox 100 × 72)，存在地圖設定的 spots；label 是名稱放在圖示的哪一邊 (left / below)
SPOTS = [
    {"id": "delivery", "icon": "🛵", "name": "外送取餐", "x": 37.8, "y": 59.2, "r": 1.9, "label": "left",
     "detail": "外送員不能進校園：從第二教學大樓 (E 棟) 和第一教學大樓 (C 棟) 中間那條路走到底，在圍欄外面取餐。"},
    {"id": "delivery_gate", "icon": "🛵", "name": "外送取餐區", "x": 5.5, "y": 39.2, "r": 1.7,
     "detail": "警衛室旁的外送取餐區：在大門外、警衛室旁邊的圍欄外面取餐，外送員不能進校園。"},
    {"id": "familymart", "icon": "🏪", "name": "全家", "x": 37.3, "y": 38.6, "r": 1.5,
     "detail": "全家便利商店：在第一教學大樓 (C 棟) 和第二教學大樓 (E 棟) 中間。"},
]
# 12/28 照學校「校園安全及危險區域緊急疏散圖」重描大樓位置與形狀 (斜的、L 形用 poly，疏散空地用 circle，窄高的字直排 vertical)。本機已存的設定還是舊座標 (12/12 官方版或 12/28 中間版) 才換，後台改過的不動
OLD_LAYOUTS = {"GRD": [(3, 28, 8, 10), (3, 29, 8, 6), (9.8, 26.8, 6.7, 4.2), (9.6, 30.6, 5.2, 3.8)], "A": [(13, 5, 17, 15), (11.5, 9, 10, 17)], "KNP": [(32, 6, 13, 16), (22.5, 12, 9, 9), (21.3, 13.8, 8.4, 9.6)], "CIH": [(47, 3, 42, 18), (32.5, 5, 20, 20)], "PRK": [(3, 8, 8, 8), (3, 21.5, 8, 6)], "AGP": [(13, 26, 15, 16), (12, 28, 9.5, 8)], "E": [(30, 27, 16, 18), (30, 27, 16, 15), (22, 28, 12, 17)], "D": [(48, 23, 18, 19), (39.5, 29, 19, 10), (38.6, 32.9, 5.3, 15.8), (46, 40.4, 9, 9), (39.4, 46.8, 22.1, 5.1), (46.3, 42.8, 8.4, 8.4), (46.25, 42.8, 8.4, 8.4), (39.8, 37.2, 3.1, 6), (39.9, 38.3, 3.2, 4.5), (39.6, 37.6, 5.6, 6.8)], "YSP": [(68, 25, 10, 10), (60, 27, 10, 8), (62.9, 25.4, 7.6, 8.6)], "C": [(30, 47, 18, 15), (30, 50, 18, 12), (39.5, 41, 19, 11), (39.4, 32.2, 22.1, 19.7), (39.4, 32.2, 22.1, 14.3), (39.4, 32.2, 22.1, 20.3), (39.4, 32.2, 22.1, 20.3)], "SAC": [(50, 44, 20, 18), (62, 44, 10, 18)], "BBC": [(72, 44, 20, 18), (74, 44, 20, 18), (74, 42, 22, 21)]}
# 外圍、馬路、校內道路 (同一張疏散圖描的)：康寧路三段七十五巷是斜的，從大門往右下到側門
MAP_LAYOUT = {
    "street": [[0, 33.7], [59.6, 72], [43.2, 72], [0, 42.5]], "street_label": [13, 42.6, 32.7],
    "fence": "M16.1 2.1 L0.7 26.2 M1.4 31.5 L47 61.2 M51.3 63.8 L56.5 66.7 L97.9 66.7 L78 44 L77.2 29.4 L71.3 2.1 L60.8 2.1 M56.6 2.1 L16.1 2.1",
    "roads": [{"points": [[2.8, 29.8], [22.4, 26.8], [29.4, 26.2], [63.6, 26.5]], "label": "康寧大道", "label_at": [40.5, 27.1]},
              {"points": [[37.1, 26.5], [37.1, 52.4]]},
              {"points": [[63.6, 26.5], [63.6, 66.7]]},
              {"points": [[33.2, 3.2], [33.2, 26.2]]}],
    "trail": {"points": [[1.1, 23.3], [14, 3.7]], "label": "步道"},
    # 第一教學大樓手繪的其他部分：樓梯 (12/28 使用者：從康寧大道下到 C 棟；點了一樣看 C 棟)、左邊和上面的邊線
    # 12/28 晚：C 棟、E 棟一樓有通道連在一起，靠近圍欄那側 (E 棟下緣 → C 棟左下塊)
    "shapes": [{"code": "C", "label": "樓梯", "points": [[45.6, 27.3], [50.4, 27.3], [50.6, 32.5], [45.2, 32.4]]},
               {"code": "C", "label": "1F 通道", "points": [[31.8, 45.4], [35.8, 45.0], [39.6, 48.6], [39.6, 52.0], [35.6, 49.8]], "label_at": [35.7, 47.9], "angle": 42, "font": 1.4, "fill": "#f59e0b", "stroke": "#b45309", "text": "#78350f"}],
    "lines": [[[53.4, 32.5], [39.9, 32.2], [39.2, 43.9]]],
    # 第一教學大樓照使用者手繪 (12/28) 一模一樣：右上塊＋右側＋下排＋左下小塊是主體，左邊和上面只是邊線，中庭空的、左邊有通道開口；上面掛樓梯、左邊是圖書館小方塊
    # 電梯 (12/28 使用者確認：行政大樓、第一教學大樓、慈暉樓、克明樓有；行政大樓 2 樓電梯旁有繳費機)
    "elevators": [{"code": "A", "x": 21.3, "y": 22.7}, {"code": "C", "x": 59.8, "y": 50.6}, {"code": "CIH", "x": 37.2, "y": 6.2},
                  {"code": "D", "x": 45.8, "y": 44.4, "s": 1.6}],
}
# 安全圖層 (同一張疏散圖)：危險區域、戶外緊急按鈕、AED、疏散空地、出入口。座標同大樓 (viewBox 100 × 72)
SAFETY = {
    "source": "康寧大學校園安全及危險區域緊急疏散圖",
    "danger": [
        {"id": 1, "points": [[17.1, 2.1], [33.8, 2.1], [33.8, 8.4], [17.6, 8.4]], "label_at": [25.5, 6.2],
         "note": "草叢區，光線昏暗，人員出入少，易形成校園死角。"},
        {"id": 2, "points": [[56.6, 2.1], [65.7, 2.1], [73.0, 27.0], [56.9, 22.2]], "label_at": [62, 13],
         "note": "光線昏暗、階梯陡峭，人員出入少，形成校園死角。"},
        {"id": 3, "points": [[73.3, 28.1], [76.9, 29.4], [76.9, 41.7], [73.6, 40.8]], "label_at": [75.2, 35.5],
         "note": "後山為登山步道，該道路為開放空間，夜間出入人員難以掌握，亦為治安死角。"},
    ],
    "buttons": [[37.1, 6.8], [51.7, 7.5], [59.0, 5.6], [16.5, 13.5], [26.5, 10.8], [21.0, 25.0], [31.9, 30.7], [62.7, 24.3],
                [63, 37.5], [41.3, 48.6], [60.4, 51.2], [41.2, 31], [33.4, 47.3], [58.5, 53.6], [55.5, 55.1], [65.7, 58.4], [75.2, 59.0]],
    "aed": [[51.0, 22.5], [71.6, 46.6]],
    "evac": ["KNP", "AGP", "YSP"],
    "phones": [{"name": "公共電話", "x": 4.5, "y": 51}],  # 疏散圖上在康寧路三段七十五巷對面
    "exits": [{"name": "後門出口", "x": 58.7, "y": 2.1, "label": "above"}, {"name": "側門出口", "x": 49.2, "y": 62.6, "label": "right"}],
}

# 教室：房間代碼與用途依試算表「校園地圖樓層」；容量與設備是示範值，開放借用與否以管理單位為準
ROOMS = [

    {"room_id": "C3080", "building": "C", "floor": 3, "name": "C3080 教室", "capacity": 48, "equipment": ["投影機"], "managed_by": "資管科辦公室", "apply_at": "第一教學大樓 3 樓 資管科辦公室（科辦）", "rentable": True, "desc": "一般教室（12/22 現場樓層牌；電腦教室是 C3050、C3060）"},
    {"room_id": "C4040", "building": "C", "floor": 4, "name": "C4040 電腦教室", "capacity": 48, "equipment": ["電腦", "投影機"], "managed_by": "資管科辦公室", "apply_at": "第一教學大樓 3 樓 資管科辦公室（科辦）", "rentable": True, "desc": "電腦教室"},
    {"room_id": "C4050", "building": "C", "floor": 4, "name": "C4050 資管科學生專題會議室", "capacity": 12, "equipment": ["白板", "大螢幕"], "managed_by": "資管科辦公室", "apply_at": "第一教學大樓 3 樓 資管科辦公室（科辦）", "rentable": True, "desc": "資管科學生專題討論、與指導老師開會"},
    {"room_id": "C5040", "building": "C", "floor": 5, "name": "C5040 磨片實驗室", "capacity": 60, "equipment": [], "managed_by": "視光科辦公室", "apply_at": "第一教學大樓 3 樓 視光科辦公室", "rentable": False, "desc": "視光科磨片實驗室（12/22 現場樓層牌），不開放借用"},
    {"room_id": "C5080", "building": "C", "floor": 5, "name": "C5080 教室", "capacity": 48, "equipment": ["投影機"], "managed_by": "資管科辦公室", "apply_at": "第一教學大樓 3 樓 資管科辦公室（科辦）", "rentable": True, "desc": "一般教室（12/22 現場樓層牌）"},
    {"room_id": "C3010", "building": "C", "floor": 3, "name": "C3010 自學中心", "capacity": 30, "equipment": ["電腦"], "managed_by": "資訊暨圖書中心", "apply_at": "第一教學大樓 2 樓 C2040 資圖中心", "rentable": False, "desc": "自學中心，開放自習"},
    {"room_id": "A2-先雲廳", "building": "A", "floor": 2, "name": "先雲廳", "capacity": 177, "equipment": ["視訊設備", "投影機", "音響"], "managed_by": "總務處", "apply_at": "行政大樓 1 樓 總務處", "rentable": True, "desc": "可容納 177 人，有視訊設備，適合講座、說明會"},
    {"room_id": "A3-康寧廳", "building": "A", "floor": 3, "name": "康寧廳", "capacity": 96, "equipment": ["視訊設備", "投影機"], "managed_by": "總務處", "apply_at": "行政大樓 1 樓 總務處", "rentable": True, "desc": "可容納 96 人，有視訊設備"},
    {"room_id": "A3-個案研討教室", "building": "A", "floor": 3, "name": "國際企業個案研討教室", "capacity": 44, "equipment": ["視訊設備"], "managed_by": "總務處", "apply_at": "行政大樓 1 樓 總務處", "rentable": True, "desc": "可容納 44 人，有視訊設備"},
    {"room_id": "E103", "building": "E", "floor": 1, "name": "E103 網咖教室", "capacity": 40, "equipment": ["電腦"], "managed_by": "第二教學大樓", "apply_at": "請洽使用科系", "rentable": False, "desc": "網咖教室"},
    {"room_id": "E203", "building": "E", "floor": 2, "name": "E203 應外舞台教室", "capacity": 50, "equipment": ["舞台", "音響"], "managed_by": "應外科", "apply_at": "第二教學大樓 2 樓 E203 應外科辦公室", "rentable": False, "desc": "應外科舞台教室"},
    {"room_id": "E304", "building": "E", "floor": 3, "name": "E304 音樂教室", "capacity": 40, "equipment": ["鋼琴", "音響"], "managed_by": "第二教學大樓", "apply_at": "請洽使用科系", "rentable": False, "desc": "音樂教室"},
    {"room_id": "E305", "building": "E", "floor": 3, "name": "E305 語言教室", "capacity": 40, "equipment": ["語言教學系統"], "managed_by": "應外科", "apply_at": "第二教學大樓 2 樓 E203 應外科辦公室", "rentable": False, "desc": "語言教學專用教室"},

]

# 處室：分機依總務處「臺北校區分機號碼表」(1140617)；位置依 114 學年度新生定向手冊 (教務處行政大樓 2 樓、學務處與學輔中心 1 樓)。
# 官網沒有公告位置的單位不放上地圖，聯絡方式見 app.py 的 CAMPUS_CONTACT_DIRECTORY
OFFICES = [

    {"id": 1, "name": "教務處課程與教學組 (課務組)", "building": "A", "location": "行政大樓 2 樓 教務處", "phone": "分機 323, 325"},
    {"id": 2, "name": "教務處註冊組", "building": "A", "location": "行政大樓 2 樓 教務處", "phone": "分機 324, 312, 313"},
    {"id": 3, "name": "學務處生活輔導組", "building": "A", "location": "行政大樓 1 樓 學務處", "phone": "分機 464, 412"},
    {"id": 4, "name": "學生輔導中心", "building": "A", "location": "行政大樓 1 樓", "phone": "分機 440～443（主任 440、心理師 432／442）；預約：學生資訊系統 → 學務系統 → 諮商申請系統"},
    {"id": 5, "name": "宿舍 (生輔組舍監)", "building": "CIH", "location": "慈暉樓 學生宿舍", "phone": "分機 480, 481"},
    {"id": 6, "name": "總務處", "building": "A", "location": "行政大樓 1 樓（出納組、事務組、保管組）", "phone": "總機 02-2632-1181"},
    {"id": 7, "name": "軍訓室", "building": "A", "location": "行政大樓 1 樓", "phone": "總機 02-2632-1181"},
    {"id": 8, "name": "會計室", "building": "A", "location": "行政大樓 3 樓", "phone": "總機 02-2632-1181"},
    {"id": 9, "name": "人事室", "building": "A", "location": "行政大樓 3 樓", "phone": "總機 02-2632-1181"},
    {"id": 10, "name": "秘書室", "building": "A", "location": "行政大樓 5 樓", "phone": "分機 104"},
    {"id": 11, "name": "資管科辦公室（科辦）", "building": "C", "location": "第一教學大樓 3 樓", "phone": "分機 282"},
    {"id": 12, "name": "資訊暨圖書中心", "building": "C", "location": "第一教學大樓 2 樓 C2040", "phone": "總機 02-2632-1181"},
    {"id": 13, "name": "圖書館（服務台、閱覽室、視聽中心）", "building": "D", "floor": 1, "location": "克明樓 1 樓", "phone": "總機 02-2632-1181"},
    {"id": 14, "name": "護理科辦公室", "building": "A", "location": "行政大樓 6 樓", "phone": "分機 200, 202"},
    {"id": 15, "name": "應用外語科辦公室（外語中心）", "building": "E", "location": "第二教學大樓 2 樓 E203", "phone": "分機 561, 566"},
    {"id": 16, "name": "長期照護學系辦公室", "building": "E", "location": "第二教學大樓 3 樓 E300", "phone": "分機 683, 685"},
    {"id": 17, "name": "數位影視動畫科辦公室", "building": "E", "location": "第二教學大樓 4 樓 E403", "phone": "分機 240, 241"},
    {"id": 18, "name": "視光科辦公室", "building": "C", "location": "第一教學大樓 3 樓", "phone": "分機 585, 587"},
    {"id": 19, "name": "嬰幼兒保育學系辦公室", "building": "CIH", "location": "慈暉樓（位置待核對）", "phone": "分機 220"},
    {"id": 20, "name": "企業管理科辦公室", "building": "CIH", "location": "慈暉樓（樓層待核對）", "phone": "分機 270, 272"},
    {"id": 21, "name": "產學營運暨推廣教育處", "building": "CIH", "floor": -1, "location": "慈暉樓 B1", "phone": "總機 02-2632-1181"},
    {"id": 22, "name": "體育組辦公室", "building": "SAC", "location": "野聲館（樓層待核對）", "phone": "分機 455, 457"},
    # 12/13 試算表「校園地圖樓層」：克明樓分層寫清楚 (以前整筆寫「1～5 樓」，地圖當成 5 樓)、野聲館與慈暉樓的空間
    {"id": 23, "name": "圖書館（閱覽室、自學室）", "building": "D", "floor": 2, "location": "克明樓 2 樓", "phone": ""},
    {"id": 24, "name": "圖書館（書庫及閱覽室）", "building": "D", "floor": 3, "location": "克明樓 3 樓", "phone": ""},
    {"id": 25, "name": "圖書館（書庫及閱覽室）", "building": "D", "floor": 4, "location": "克明樓 4 樓", "phone": ""},
    {"id": 26, "name": "圖書館（書庫及閱覽室）", "building": "D", "floor": 5, "location": "克明樓 5 樓", "phone": ""},
    {"id": 27, "name": "第一、第二舞蹈教室、體適能中心", "building": "SAC", "location": "野聲館（樓層待核對）", "phone": ""},
    {"id": 28, "name": "幼保資源中心（嬰保系）", "building": "CIH", "location": "慈暉樓（樓層待核對）", "phone": ""},
    # 12/22 試算表：A605 是通識教育中心 (行政單位分機表、現場平面圖)，不是應外科主任室
    {"id": 29, "name": "通識教育中心（華語中心）", "building": "A", "floor": 6, "location": "行政大樓 6 樓 A605", "phone": "分機 592（李威侃主任、曾瑞好）"},
    # 12/22 現場照片：A609 是國際暨兩岸事務處
    {"id": 30, "name": "國際暨兩岸事務處", "building": "A", "floor": 6, "location": "行政大樓 6 樓 A609", "phone": "分機 105"},

]

# 老師辦公室資料：參考康寧大學官網 (ukn.edu.tw / im.ukn.edu.tw 115 年師資結構與 2026/05 導師名單) 各系科公開師資與臺北校區分機表；
# teacher_directory 表 (或 JSON 示範模式) 第一次是空的時候灌入，之後由後台「老師辦公室」維護
TEACHER_OFFICES = [
    # 資訊管理科 — 專任教師（第一教學大樓 C 棟，科辦分機 282；12/24 依資管科官網首頁聯絡人：代理主任周建羽 280；益西曲珍 280 / 289 依官網導師名單）
    {"name": "彭賓鈺", "title": "副教授 / 資管五忠導師", "dept": "資訊管理科", "office": "資管科教師研究室", "building": "C", "floor": 4, "ext": "分機 284", "email": "yfpeng@ukn.edu.tw", "office_hours": [{"weekday": 2, "start": "13:20", "end": "15:10"}, {"weekday": 3, "start": "10:30", "end": "12:20"}]},
    {"name": "周建羽", "title": "講師兼資管科代理主任", "dept": "資訊管理科", "office": "資管科辦公室", "building": "C", "floor": 3, "ext": "分機 280", "email": "beckchou@ukn.edu.tw", "office_hours": [{"weekday": 2, "start": "10:30", "end": "12:20"}, {"weekday": 4, "start": "13:20", "end": "15:10"}]},
    {"name": "謝樹明", "title": "副教授 / 資管五孝導師", "dept": "資訊管理科", "office": "資管科教師研究室", "building": "C", "floor": 4, "ext": "分機 281 / 289", "email": "stanleyh@ukn.edu.tw", "office_hours": [{"weekday": 3, "start": "13:20", "end": "15:10"}, {"weekday": 5, "start": "10:30", "end": "12:20"}]},
    {"name": "嚴竹華", "title": "副教授", "dept": "資訊管理科", "office": "資管科辦公室", "building": "C", "floor": 3, "ext": "分機 286", "email": "echoyan@ukn.edu.tw", "office_hours": [{"weekday": 1, "start": "13:20", "end": "15:10"}]},
    {"name": "朱錦文", "title": "副教授", "dept": "資訊管理科", "office": "資管科教師研究室", "building": "C", "floor": 4, "ext": "分機 294", "email": "winnie@ukn.edu.tw", "office_hours": [{"weekday": 5, "start": "10:30", "end": "12:20"}]},
    {"name": "益西曲珍", "title": "助理教授級專業技術人員", "dept": "資訊管理科", "office": "資管科教師研究室", "building": "C", "floor": 4, "ext": "分機 280 / 289", "email": "amy0718@ukn.edu.tw", "office_hours": [{"weekday": 3, "start": "10:30", "end": "12:20"}]},
    {"name": "李栢松", "title": "專任教師兼資訊組組長", "dept": "資訊管理科", "unit": "資訊暨圖書中心", "office": "圖書館資訊組", "building": "D", "floor": 1, "ext": "分機 375", "email": "jacklee521@ukn.edu.tw", "office_hours": [{"weekday": 4, "start": "10:30", "end": "12:20"}]},
    {"name": "楊景琦", "title": "副教授", "dept": "資訊管理科", "office": "資管科教師研究室", "building": "C", "floor": 4, "ext": "分機 289", "email": "yang@ukn.edu.tw", "office_hours": [{"weekday": 2, "start": "10:30", "end": "12:20"}]},
    {"name": "李岳倫", "title": "講師", "dept": "資訊管理科", "office": "資管科教師研究室", "building": "C", "floor": 4, "ext": "分機 281", "email": "", "office_hours": []},
    # 資訊管理科 — 兼任教師（聯絡窗口：資管科辦公室，分機 282）
    {"name": "朱緯國", "title": "兼任副教授", "dept": "資訊管理科", "office": "資管科辦公室", "building": "C", "floor": 3, "ext": "科辦分機 282", "email": "", "office_hours": []},
    {"name": "吳宗杰", "title": "兼任講師", "dept": "資訊管理科", "office": "資管科辦公室", "building": "C", "floor": 3, "ext": "科辦分機 282", "email": "", "office_hours": []},
    {"name": "謝印展", "title": "兼任講師", "dept": "資訊管理科", "office": "資管科辦公室", "building": "C", "floor": 3, "ext": "科辦分機 282", "email": "", "office_hours": []},
    {"name": "洪湘圍", "title": "兼任講師", "dept": "資訊管理科", "office": "資管科辦公室", "building": "C", "floor": 3, "ext": "科辦分機 282", "email": "", "office_hours": []},
    {"name": "許惠雅", "title": "兼任講師", "dept": "資訊管理科", "office": "資管科辦公室", "building": "C", "floor": 3, "ext": "科辦分機 282", "email": "", "office_hours": []},
    {"name": "羅堅泰", "title": "兼任講師", "dept": "資訊管理科", "office": "資管科辦公室", "building": "C", "floor": 3, "ext": "科辦分機 282", "email": "", "office_hours": []},
    {"name": "張丕白", "title": "兼任講師", "dept": "資訊管理科", "office": "資管科辦公室", "building": "C", "floor": 3, "ext": "科辦分機 282", "email": "", "office_hours": []},
    {"name": "李春南", "title": "兼任講師", "dept": "資訊管理科", "office": "資管科辦公室", "building": "C", "floor": 3, "ext": "科辦分機 282", "email": "", "office_hours": []},
    {"name": "許巧諮", "title": "兼任講師", "dept": "資訊管理科", "office": "資管科辦公室", "building": "C", "floor": 3, "ext": "科辦分機 282", "email": "", "office_hours": []},
    {"name": "秦宥林", "title": "兼任講師", "dept": "資訊管理科", "office": "資管科辦公室", "building": "C", "floor": 3, "ext": "科辦分機 282", "email": "", "office_hours": []},
    {"name": "孫婉倩", "title": "兼任講師", "dept": "資訊管理科", "office": "資管科辦公室", "building": "C", "floor": 3, "ext": "科辦分機 282", "email": "", "office_hours": []},
    # 護理科（第二教學大樓 B 棟，科辦分機 200 / 202）
    {"name": "葉美玉", "title": "教授兼護理健康學院院長、護理科主任", "dept": "護理科", "office": "B3 護理科主任室", "building": "B", "floor": 3, "ext": "分機 200", "email": "yehdiana@g.ukn.edu.tw", "office_hours": [{"weekday": 2, "start": "13:20", "end": "15:10"}]},
    {"name": "劉璧瑜", "title": "副教授兼護理科副主任", "dept": "護理科", "office": "B3 護理科辦公室", "building": "B", "floor": 3, "ext": "分機 211", "email": "n4889159@g.ukn.edu.tw", "office_hours": [{"weekday": 3, "start": "13:20", "end": "15:10"}]},
    {"name": "呂莉婷", "title": "副教授", "dept": "護理科", "office": "B3 護理科研究室", "building": "B", "floor": 3, "ext": "分機 206", "email": "ltlu@ukn.edu.tw", "office_hours": [{"weekday": 5, "start": "13:20", "end": "15:10"}]},
    {"name": "嚴惠宇", "title": "副教授", "dept": "護理科", "office": "B3 護理科研究室", "building": "B", "floor": 3, "ext": "分機 207", "email": "hyan@ukn.edu.tw", "office_hours": [{"weekday": 4, "start": "13:20", "end": "15:10"}]},
    {"name": "林宛萱", "title": "助理教授兼護理科實習組長", "dept": "護理科", "office": "B3 護理科實習組", "building": "B", "floor": 3, "ext": "分機 201 / 205", "email": "manyaaqq@g.ukn.edu.tw", "office_hours": [{"weekday": 2, "start": "10:30", "end": "12:20"}]},
    {"name": "王凱立", "title": "副教授", "dept": "護理科", "office": "B3 護理科研究室", "building": "B", "floor": 3, "ext": "分機 215", "email": "kellywang@ukn.edu.tw", "office_hours": [{"weekday": 3, "start": "10:30", "end": "12:20"}]},
    # 應用外語科（第二教學大樓 B 棟，科辦分機 560 / 561）
    {"name": "李惠瀅", "title": "助理教授兼應外科主任、外語中心主任", "dept": "應用外語科", "office": "B1 應外科辦公室", "building": "B", "floor": 1, "ext": "分機 560 / 595", "email": "hylee@ukn.edu.tw", "office_hours": [{"weekday": 2, "start": "10:30", "end": "12:20"}]},
    {"name": "李智偉", "title": "講師兼應外科副主任", "dept": "應用外語科", "office": "B1 應外科辦公室", "building": "B", "floor": 1, "ext": "分機 569", "email": "albert@ukn.edu.tw", "office_hours": [{"weekday": 1, "start": "10:30", "end": "12:20"}]},
    {"name": "蔡明杰", "title": "助理教授兼海外實習組組長", "dept": "應用外語科", "office": "B1 應外科研究室", "building": "B", "floor": 1, "ext": "分機 565", "email": "jasonakira@ukn.edu.tw", "office_hours": [{"weekday": 4, "start": "10:30", "end": "12:20"}]},
    {"name": "陳琇娟", "title": "副教授", "dept": "應用外語科", "office": "B1 應外科研究室", "building": "B", "floor": 1, "ext": "分機 116", "email": "hcchen@ukn.edu.tw", "office_hours": [{"weekday": 3, "start": "13:20", "end": "15:10"}]},
    {"name": "洪信惠", "title": "助理教授", "dept": "應用外語科", "office": "B1 應外科研究室", "building": "B", "floor": 1, "ext": "分機 260", "email": "shinhye@g.ukn.edu.tw", "office_hours": [{"weekday": 5, "start": "10:30", "end": "12:20"}]},
    # 通識教育中心（第二教學大樓 B 棟，分機 593）
    {"name": "李金瑛", "title": "副教授兼通識教育中心主任", "dept": "應用外語科", "unit": "通識教育中心", "office": "B3 通識教育中心", "building": "B", "floor": 3, "ext": "分機 593 / 567", "email": "cylee@ukn.edu.tw", "office_hours": [{"weekday": 2, "start": "13:20", "end": "15:10"}]},
    {"name": "傅木龍", "title": "助理教授兼主任秘書", "dept": "通識教育中心", "office": "行政大樓秘書室", "building": "A", "floor": 2, "ext": "分機 103", "email": "", "office_hours": [{"weekday": 4, "start": "13:20", "end": "15:10"}]},
    {"name": "蔡維岳", "title": "專任教師", "dept": "通識教育中心", "office": "B3 通識教育中心", "building": "B", "floor": 3, "ext": "分機 593", "email": "", "office_hours": [{"weekday": 3, "start": "13:20", "end": "15:10"}]},
    # 企業管理學系（第一教學大樓 A 棟，科辦分機 270 / 272）
    {"name": "鍾珮珊", "title": "副教授兼企業管理科主任", "dept": "企業管理學系", "office": "企管科辦公室", "building": "C", "floor": 2, "ext": "分機 270", "email": "coral@ukn.edu.tw", "office_hours": [{"weekday": 2, "start": "10:30", "end": "12:20"}]},
    {"name": "連章宸", "title": "副教授", "dept": "企業管理學系", "office": "企管科教師研究室", "building": "C", "floor": 2, "ext": "分機 279", "email": "", "office_hours": [{"weekday": 4, "start": "10:30", "end": "12:20"}]},
    {"name": "陳乃禎", "title": "助理教授", "dept": "企業管理學系", "office": "企管科教師研究室", "building": "C", "floor": 2, "ext": "分機 104", "email": "", "office_hours": [{"weekday": 3, "start": "13:20", "end": "15:10"}]},
    # 數位影視動畫科（第一教學大樓 A 棟，科辦分機 240 / 241）
    {"name": "藍靜義", "title": "助理教授兼數位影視動畫科主任", "dept": "數位影視動畫科", "office": "動畫科辦公室", "building": "C", "floor": 2, "ext": "分機 240", "email": "chingyi@ukn.edu.tw", "office_hours": [{"weekday": 1, "start": "13:20", "end": "15:10"}]},
    {"name": "楊士央", "title": "副教授", "dept": "數位影視動畫科", "office": "動畫科教師研究室", "building": "C", "floor": 2, "ext": "分機 292", "email": "shihyang@ukn.edu.tw", "office_hours": [{"weekday": 4, "start": "13:20", "end": "15:10"}]},
    {"name": "王英龢", "title": "助理教授兼數位影視動畫科副主任", "dept": "數位影視動畫科", "office": "動畫科教師研究室", "building": "C", "floor": 2, "ext": "分機 243", "email": "", "office_hours": [{"weekday": 5, "start": "13:20", "end": "15:10"}]},
    # 嬰幼兒保育學系（第二教學大樓 B 棟，系辦分機 220 / 221）
    {"name": "陳慧玲", "title": "副教授兼嬰幼兒保育學系主任", "dept": "嬰幼兒保育學系", "office": "B2 幼保系辦公室", "building": "B", "floor": 2, "ext": "分機 220 / 230", "email": "hlchen@ukn.edu.tw", "office_hours": [{"weekday": 2, "start": "10:30", "end": "12:20"}]},
    {"name": "武藍蕙", "title": "副教授", "dept": "嬰幼兒保育學系", "office": "B2 幼保系研究室", "building": "B", "floor": 2, "ext": "分機 226", "email": "nicolewu@ukn.edu.tw", "office_hours": [{"weekday": 3, "start": "10:30", "end": "12:20"}]},
    # 視光科（第二教學大樓 B 棟，科辦分機 585 / 587）
    {"name": "林蔚荏", "title": "助理教授級專技兼視光科主任", "dept": "視光科", "office": "B2 視光科辦公室", "building": "B", "floor": 2, "ext": "分機 585", "email": "opt@ukn.edu.tw", "office_hours": [{"weekday": 2, "start": "13:20", "end": "15:10"}]},
    {"name": "江彥穎", "title": "助理教授", "dept": "視光科", "office": "B2 視光科研究室", "building": "B", "floor": 2, "ext": "分機 587", "email": "opt@ukn.edu.tw", "office_hours": [{"weekday": 4, "start": "10:30", "end": "12:20"}]},
    # 長期照護學系（第二教學大樓 B 棟，系辦分機 683 / 685）
    {"name": "陳秀珍", "title": "教授兼長照系主任、商業資訊學院院長", "dept": "長期照護學系", "office": "B3 長照系辦公室", "building": "B", "floor": 3, "ext": "分機 683", "email": "sjchen@ukn.edu.tw", "office_hours": [{"weekday": 1, "start": "10:30", "end": "12:20"}]},
    {"name": "李劭懷", "title": "助理教授", "dept": "長期照護學系", "office": "B3 長照系研究室", "building": "B", "floor": 3, "ext": "分機 685", "email": "ltc@ukn.edu.tw", "office_hours": [{"weekday": 5, "start": "10:30", "end": "12:20"}]},
]

# 官方位置 (試算表「校園地圖樓層」) 蓋過上面的示範位置，並補上官方資料有、上面沒有的老師
TEACHER_OFFICES = official_map.merged_teachers(TEACHER_OFFICES)

LOCKER_AREAS = [
    {"area": "第一教學大樓 1F 走廊", "building": "C", "rows": 4, "cols": 10, "fee": 300},
    {"area": "圖書館 B1", "building": "D", "rows": 3, "cols": 8, "fee": 200},
]
LOCKER_HOLD_DAYS = 3  # 線上保留後需在幾天內到現場繳費


def parse_now():
    try:
        if request.args.get("at"):
            return datetime.strptime(request.args["at"], "%Y-%m-%d %H:%M")
    except ValueError:
        pass  # ?at= 只是測試/模擬用的選填參數，格式錯就忽略、退回真實現在時間，不用記 log
    return datetime.now()


def _default_spaces():
    out = []
    for idx, r in enumerate(official_map.load().get("rooms", []), start=1):
        out.append({
            "id": idx,
            "building": str(r.get("building") or "").strip().upper(),
            "floor": r.get("floor"),
            "code": str(r.get("code") or "").strip(),
            "name": str(r.get("name") or "").strip(),
            "note": str(r.get("note") or "").strip(),
        })
    return out


def _default_map_config():
    return {
        "buildings": copy.deepcopy(CAMPUS_BUILDINGS),
        "gate": copy.deepcopy(GATE),
        "spots": copy.deepcopy(SPOTS),
        "rooms": copy.deepcopy(ROOMS),
        "offices": copy.deepcopy(OFFICES),
        "spaces": _default_spaces(),
    }


# 12/22 現場照片更新 (試算表「校園地圖樓層」「大樓樓層數」)：本機已經存好的地圖設定，還是舊值的欄位才換成新值，後台改過的不動
MAP_FIXES_1222 = [
    ('buildings', 'code', 'A', 'desc', "1F 學務處、總務處、軍訓室；2F 教務處、先雲廳；3F 會計室、人事室、康寧廳；5～6F 護理科、應外科教師研究室", "1F 學務處、總務處、軍訓室；2F 教務處、先雲廳；3F 會計室、人事室、康寧廳；5F 校長室、副校長室、秘書室；6F 護理科、研發處、通識教育中心、國際暨兩岸事務處"),
    ('buildings', 'code', 'C', 'desc', "教室、實驗室；2F 資管科辦公室 C2100、資圖中心；5F 資管、視光、長照、護理教師研究室", "教室、實驗室；2F 資圖中心；3F 資管科辦公室、視光科辦公室；5F 資管、視光、長照、護理教師研究室；6F 教室、企管科教師研究室"),
    ('buildings', 'code', 'C', 'floors', 5, 6),
    ('rooms', 'room_id', 'C3080', 'apply_at', "第一教學大樓 2 樓 C2100 資管科辦公室", "第一教學大樓 3 樓 資管科辦公室（科辦）"),
    ('rooms', 'room_id', 'C4040', 'apply_at', "第一教學大樓 2 樓 C2100 資管科辦公室", "第一教學大樓 3 樓 資管科辦公室（科辦）"),
    ('rooms', 'room_id', 'C4050', 'apply_at', "第一教學大樓 2 樓 C2100 資管科辦公室", "第一教學大樓 3 樓 資管科辦公室（科辦）"),
    ('rooms', 'room_id', 'C5040', 'apply_at', "第一教學大樓 2 樓 C2100 資管科辦公室", "第一教學大樓 3 樓 資管科辦公室（科辦）"),
    ('rooms', 'room_id', 'C5080', 'apply_at', "第一教學大樓 2 樓 C2100 資管科辦公室", "第一教學大樓 3 樓 資管科辦公室（科辦）"),
    ('rooms', 'room_id', 'C3080', 'name', "C3080 電腦教室", "C3080 教室"),
    ('rooms', 'room_id', 'C3080', 'equipment', ["電腦", "廣播教學系統"], ["投影機"]),
    ('rooms', 'room_id', 'C3080', 'desc', "電腦教室，資訊相關課程與體驗營上機", "一般教室（12/22 現場樓層牌；電腦教室是 C3050、C3060）"),
    ('rooms', 'room_id', 'C5080', 'name', "C5080 電腦教室", "C5080 教室"),
    ('rooms', 'room_id', 'C5080', 'equipment', ["電腦", "投影機"], ["投影機"]),
    ('rooms', 'room_id', 'C5080', 'desc', "電腦教室", "一般教室（12/22 現場樓層牌）"),
    ('rooms', 'room_id', 'C5040', 'name', "C5040 一般教室", "C5040 磨片實驗室"),
    ('rooms', 'room_id', 'C5040', 'equipment', ["投影機", "麥克風"], []),
    ('rooms', 'room_id', 'C5040', 'desc', "一般授課教室，可借用辦講座或小型活動", "視光科磨片實驗室（12/22 現場樓層牌），不開放借用"),
    ('rooms', 'room_id', 'C5040', 'managed_by', "資管科辦公室", "視光科辦公室"),
    ('rooms', 'room_id', 'C5040', 'rentable', True, False),
    ('offices', 'id', 10, 'location', "行政大樓（樓層待核對）", "行政大樓 5 樓"),
    ('offices', 'id', 11, 'name', "資管科辦公室", "資管科辦公室（科辦）"),
    ('offices', 'id', 11, 'location', "第一教學大樓 2 樓 C2100", "第一教學大樓 3 樓"),
    ('offices', 'id', 11, 'phone', "分機 282（科助 283）", "分機 282"),
    ('offices', 'id', 18, 'location', "第一教學大樓（樓層待核對）", "第一教學大樓 3 樓"),
    ('offices', 'id', 29, 'name', "通識中心教研室（華語中心）", "通識教育中心（華語中心）"),
]


def _apply_fixes_1222(cfg):
    """套用 MAP_FIXES_1222：(區塊, 鍵欄位, 鍵值, 欄位, 舊值, 新值)；只換還是舊值的"""
    changed = False
    for section, key, value, field, old, new in MAP_FIXES_1222:
        for item in cfg.get(section) or []:
            if item.get(key) == value and item.get(field) == old:
                item[field] = new
                changed = True
    return changed


def _upgrade_map_config(cfg):
    """v2 → v3 (12/13 待辦「校園地圖：慈暉樓、野聲館、克明樓樓層是空的／放錯層」)：只補資料，不蓋掉後台改過的內容
    - 大樓補上地下樓層數 (basements)，樓層剖面圖才畫得出 B1
    - 圖書館、產學營運處補上 floor；克明樓分層、野聲館與慈暉樓的空間補進處室清單 (同 id 已經有就不加)"""
    base_buildings = {b["code"]: b for b in CAMPUS_BUILDINGS}
    for b in cfg.get("buildings") or []:
        if "basements" not in b and base_buildings.get(b.get("code"), {}).get("basements"):
            b["basements"] = base_buildings[b["code"]]["basements"]
    base_offices = {o["id"]: o for o in OFFICES}
    offices = cfg.get("offices") or []
    have = {o.get("id") for o in offices}
    # 這三筆還是 v2 的原始文字 (後台沒改過) 才換成新版
    old_v2 = {13: "克明樓 1～5 樓（1 樓服務台）", 21: "慈暉樓 B1", 22: "野聲館"}
    for i, o in enumerate(offices):
        if o.get("id") in old_v2 and o.get("location") == old_v2[o["id"]]:
            offices[i] = copy.deepcopy(base_offices[o["id"]])
    offices.extend(copy.deepcopy(o) for o in OFFICES if o["id"] not in have)
    cfg["offices"] = offices


def _map_config():
    cfg = store.section("campus_map_config", _default_map_config)
    if cfg.get("data_version") == 2:
        _upgrade_map_config(cfg)
        cfg["data_version"] = MAP_DATA_VERSION
        store.save()
    elif cfg.get("data_version") != MAP_DATA_VERSION:
        # 地圖換成官方資料：本機存的是舊示範地圖 (第二教學大樓寫成 B、宿舍是獨立大樓…)，整份換新
        cfg.clear()
        cfg.update(_default_map_config(), data_version=MAP_DATA_VERSION)
        store.save()
    for key, factory in (("buildings", lambda: copy.deepcopy(CAMPUS_BUILDINGS)),
                         ("gate", lambda: copy.deepcopy(GATE)),
                         ("spots", lambda: copy.deepcopy(SPOTS)),
                         ("rooms", lambda: copy.deepcopy(ROOMS)),
                         ("offices", lambda: copy.deepcopy(OFFICES)),
                         ("spaces", _default_spaces)):
        if key not in cfg or cfg[key] is None:
            cfg[key] = factory()
            store.save()
    # 12/20：資管科辦公室電話是 282；已存檔的舊值才換，後台改過的不動
    for o in cfg["offices"]:
        if o.get("id") == 11 and o.get("phone") == "分機 280, 283":
            o["phone"] = next(x["phone"] for x in OFFICES if x["id"] == 11)
            store.save()
        # 12/22：學生輔導中心位置與分機 (學務處查證)；同樣只換舊值
        if o.get("id") == 4 and (o.get("location"), o.get("phone")) == ("行政大樓 1 樓 學務處", "分機 432, 442"):
            o.update({k: v for k, v in next(x for x in OFFICES if x["id"] == 4).items() if k in ("location", "phone")})
            store.save()
    # 12/22 現場照片：大樓樓層 (第一教學大樓 6 層)、資管科辦公室改 3 樓、秘書室 5 樓、視光科辦公室 3 樓…只換舊值、只做一次
    if not cfg.get("rev1222"):
        _apply_fixes_1222(cfg)
        cfg["rev1222"] = True
        store.save()
    # 12/22 試算表 rev176：補上 A605 通識中心教研室 (只補一次；之後後台刪掉就不會再冒出來)
    if not cfg.get("rev176"):
        if not any(o.get("id") == 29 for o in cfg["offices"]):
            cfg["offices"].append(copy.deepcopy(next(x for x in OFFICES if x["id"] == 29)))
        cfg["rev176"] = True
        store.save()
    # 12/24：補上 A609 國際暨兩岸事務處 (同樣只補一次；編號被後台新增的處室用掉就往後排)
    if not cfg.get("rev1224"):
        if not any(o.get("name") == "國際暨兩岸事務處" for o in cfg["offices"]):
            new = copy.deepcopy(next(x for x in OFFICES if x["id"] == 30))
            used = [o.get("id") or 0 for o in cfg["offices"]]
            if new["id"] in used:
                new["id"] = max(used) + 1
            cfg["offices"].append(new)
        cfg["rev1224"] = True
        store.save()
    if not cfg.get("rev1228n"):
        base = {b["code"]: b for b in CAMPUS_BUILDINGS}
        for item in cfg.get("buildings") or []:
            code = item.get("code")
            if code in base and tuple(item.get(k) for k in ("x", "y", "w", "h")) in OLD_LAYOUTS.get(code, []):
                for k in ("shape", "poly", "vertical", "label_at", "label"):
                    item.pop(k, None)
                item.update({k: base[code][k] for k in ("x", "y", "w", "h", "shape", "poly", "vertical", "label_at", "label") if k in base[code]})
        if cfg["gate"].get("name") == "大門 (康寧路三段十五巷)":
            cfg["gate"]["name"] = GATE["name"]
        if (cfg["gate"].get("x"), cfg["gate"].get("y")) in ((2, 40), (2, 22), (2.2, 27.6)):
            cfg["gate"].update(x=GATE["x"], y=GATE["y"])
        old = next((x for x in cfg["spots"] if x.get("id") == "delivery"), None)
        if old and (old.get("x"), old.get("y")) in ((7.5, 46), (33, 46), (36.5, 49), (37.1, 49.6)):
            old.update(copy.deepcopy(SPOTS[0]))
        cfg["rev1228n"] = True
        store.save()
    # 12/28 晚：圖書館、警衛室、于斆廣場放大，停車場標地下室，警衛室旁加外送取餐區；還是舊尺寸／舊名字的才換
    if not cfg.get("rev1228r"):
        base = {b["code"]: b for b in CAMPUS_BUILDINGS}
        for item in cfg.get("buildings") or []:
            code = item.get("code")
            if code in ("D", "GRD", "YSP") and tuple(item.get(k) for k in ("x", "y", "w", "h")) in OLD_LAYOUTS[code]:
                item.update({k: base[code][k] for k in ("x", "y", "w", "h", "vertical", "label_at", "label") if k in base[code]})
            if code == "PRK" and item.get("name") in ("停車場", "停車場（地下室）") and not item.get("sub"):
                item.update({k: base["PRK"][k] for k in ("name", "label", "sub", "desc")})
        for spot in SPOTS[1:]:
            if not any(x.get("id") == spot["id"] for x in cfg["spots"]):
                cfg["spots"].append(copy.deepcopy(spot))
        cfg["rev1228r"] = True
        store.save()
    # 12/28 生活點在新版 SVG 地圖上的位置 (map_x/map_y，viewBox -28 -45 1750 1080)：學生端、後台地圖都照這個畫
    if not cfg.get("rev1228spotxy"):
        pos = {k: v for k, v in SPOT_MAP_XY.items()}
        for sp in cfg.get("spots") or []:
            if sp.get("id") in pos and "map_x" not in sp:
                sp.update(pos[sp["id"]])
        cfg["rev1228spotxy"] = True
        store.save()
    # 12/28 新版 SVG 地圖：大樓對應到地圖上的形狀 (map_id)；後台可以改，學生端、後台都照這個畫
    if not cfg.get("rev1228mapid"):
        base = {b["code"]: b.get("map_id") for b in CAMPUS_BUILDINGS}
        taken = {b.get("map_id") for b in cfg.get("buildings") or [] if b.get("map_id")}
        for item in cfg.get("buildings") or []:
            mid = base.get(item.get("code"))
            if "map_id" not in item and mid and mid not in taken:
                item["map_id"] = mid
                taken.add(mid)
        cfg["rev1228mapid"] = True
        store.save()
    # 12/28 新版 SVG 地圖：官方疏散圖寫「學生運動場」，不推定為籃球場；還是舊名字的才換
    if not cfg.get("rev1228svg"):
        for item in cfg.get("buildings") or []:
            if item.get("code") == "BBC" and item.get("name") == "籃球場":
                item.update(name="學生運動場", desc="戶外空間，官方疏散圖標示為學生運動場")
        cfg["rev1228svg"] = True
        store.save()
    return cfg


def load_buildings():
    return _map_config()["buildings"]


def load_rooms():
    return _map_config()["rooms"]


def load_offices():
    return _map_config()["offices"]


def load_gate():
    return _map_config()["gate"]


def load_spots():
    return _map_config()["spots"]


def load_spaces():
    spaces = _map_config()["spaces"]
    changed = False
    next_sid = max((int(s.get("id") or 0) for s in spaces), default=0) + 1
    for s in spaces:
        if not s.get("id"):
            s["id"] = next_sid
            next_sid += 1
            changed = True
    if changed:
        store.save()
    return spaces


def _default_schedule():
    rows = []
    for idx, s in enumerate(getattr(deps, "class_schedule", []) or [], start=1):
        item = dict(s)
        item.setdefault("id", idx)
        rows.append(item)
    return rows


def load_schedule():
    rows = deps.fetch_db_rows("SELECT * FROM class_schedule ORDER BY weekday, period_start, id")
    if rows is not None:
        return rows
    return store.section("class_schedule", _default_schedule)


def period_at(t):
    hm = t.strftime("%H:%M")
    for p, (s, e) in PERIODS.items():
        if s <= hm <= e:
            return p
    return None


def room_code(classroom):
    return str(classroom).split(" ")[0]


# 【功能：老師辦公室與目前狀態】已核准的老師名錄 + 課表上有課但還沒登錄的老師，學生才看得到全部老師（依姓名正規化去重）
def _norm_teacher_name(name):
    raw = str(name or "").strip()
    return raw.replace("老師", "").strip() or raw


def published_teachers(schedule=None):
    """學生看得到的老師：已核准的名錄資料，加上課表有排課、但名錄還沒登錄的老師 (registered = False)，不重複"""
    listed, seen = [], set()
    for t in teachers_store.all_teachers(TEACHER_OFFICES):
        if not t["is_published"]:
            continue
        raw = str(t.get("name") or "").strip()
        key = _norm_teacher_name(raw)
        if not raw or key in seen:
            continue
        seen.add(key)
        listed.append({**t, "name": raw, "registered": True})
    for raw_name in sorted({s["teacher"] for s in (schedule if schedule is not None else load_schedule()) if s.get("teacher")}):
        raw = str(raw_name).strip()
        key = _norm_teacher_name(raw)
        if raw and key not in seen:
            seen.add(key)
            listed.append({"id": None, "name": raw, "title": "", "dept": "", "unit": "", "office": "", "building": "",
                           "floor": None, "ext": "", "email": "", "office_hours": [], "photo_url": "", "registered": False})
    return listed


# ---------- 校園地圖 ----------

@bp.route("/api/campus/map", methods=["GET"])
def campus_map():
    buildings = load_buildings()
    rooms = load_rooms()
    offices = load_offices()
    gate = load_gate()
    schedule = load_schedule()
    map_teachers = []
    for t in published_teachers(schedule):
        if not t["building"]:
            continue
        tkey = _norm_teacher_name(t["name"])
        t_sched = [s for s in schedule if _norm_teacher_name(s.get("teacher")) == tkey]
        map_teachers.append({
            "name": t["name"],
            "title": t.get("title") or "",
            "office": t.get("office") or "",
            "building": t["building"],
            "floor": t.get("floor"),
            "dept": t.get("dept") or "",
            "unit": t.get("unit") or "",
            "ext": t.get("ext") or "",
            "email": t.get("email") or "",
            "classes": sorted({s["class_name"] for s in t_sched if s.get("class_name")}),
            "classrooms": sorted({s["classroom"] for s in t_sched if s.get("classroom")}),
            "courses": sorted({s["course_name"] for s in t_sched if s.get("course_name")}),
        })
    return ok(buildings=buildings, gate=gate, rooms=rooms, offices=offices, teachers=map_teachers,
              spaces=map_spaces(offices, rooms), spots=load_spots(), safety=SAFETY, layout=MAP_LAYOUT)


def _core_name(text):
    """比對用：去掉括號說明與空白 (「通識教育中心（華語中心）」→「通識教育中心」)"""
    return re.sub(r"[（(][^）)]*[）)]", "", str(text or "")).replace(" ", "")


def map_spaces(offices, rooms):
    """試算表「校園地圖樓層」與後台動態維護的其他空間 (教室、實驗室、處室…) 放上樓層剖面圖。
    處室清單、可借用教室已經有的不重複列（後台手動新增或編修標記 custom 的一律保留顯示）；
    floor 為 None 的空間在地圖放「樓層待確認」格。"""
    office_names = [_core_name(o.get("name")) for o in offices]
    office_text = " ".join(f"{o.get('name', '')} {o.get('location', '')}" for o in offices)
    room_ids = {str(r.get("room_id") or "") for r in rooms}
    out = []
    for r in load_spaces():
        name, code = str(r.get("name") or ""), str(r.get("code") or "")
        if not r.get("custom"):
            core = _core_name(name)
            if core and any(core == n or (len(core) >= 4 and core in n) for n in office_names):
                continue
            codes = [c for c in code.split("/") if c]
            if codes and (all(c in room_ids for c in codes) or any(c in office_text for c in codes if len(codes) == 1)):
                continue
        out.append({
            "id": r.get("id"),
            "building": r["building"],
            "floor": r.get("floor"),
            "code": code,
            "name": name,
            "note": r.get("note") or "",
            "custom": bool(r.get("custom")),
        })
    return out


@bp.route("/api/campus/map/find", methods=["GET"])
def find_place():
    """輸入教室代碼 (A301)、處室、班級或老師名字，回傳在哪棟幾樓"""
    q = request.args.get("q", "").strip().upper()
    if not q:
        return error("請輸入教室、處室或老師")
    buildings = load_buildings()
    rooms = load_rooms()
    offices = load_offices()
    schedule = load_schedule()
    b = {x["code"]: x for x in buildings}
    results = []
    seen_keys = set()

    def _add(item):
        key = (item["type"], item["name"], item["building"])
        if key not in seen_keys:
            seen_keys.add(key)
            results.append(item)

    for r in rooms:
        if q in r["room_id"].upper() or q in r["name"].upper():
            bname = b[r["building"]]["name"] if r["building"] in b else r["building"]
            _add({"type": "教室", "name": r["name"], "where": f"{bname} {r['floor']} 樓", "building": r["building"]})
    for o in offices:
        if q in o["name"].upper() or q in str(o.get("location") or "").upper():
            _add({"type": "處室", "name": o["name"], "where": o["location"], "building": o["building"]})
    for sp in map_spaces(offices, rooms):
        if sp["building"] in b and (q in str(sp.get("code") or "").upper() or q in str(sp.get("name") or "").upper()):
            fl = _floor_text(sp.get("floor")) or "樓層待確認"
            label = f"{sp['code']} {sp['name']}".strip() if sp.get("code") else sp["name"]
            _add({"type": "空間", "name": label, "where": f"{b[sp['building']]['name']} {fl}", "building": sp["building"]})
    for t in published_teachers(schedule):
        if t["building"] in b and (q in t["name"].upper() or q in str(t.get("office") or "").upper()):
            # 辦公室沒有房號 (例：研究發展處、資管科辦公室) 時補上樓層，房號本身已經看得出樓層 (C501) 就不重複
            floor = t.get("floor")
            at = f"{floor} 樓 " if floor and not re.match(r"[A-Z]\d", str(t.get("office") or "")) else ""
            _add({"type": "老師", "name": f"{t['name']} 老師", "where": f"{b[t['building']]['name']} {at}{t['office']}", "building": t["building"]})
    for s in schedule:
        cname = str(s.get("class_name") or "").upper()
        course = str(s.get("course_name") or "").upper()
        croom = str(s.get("classroom") or "").upper()
        if q in cname or q in course:
            rc = room_code(croom)
            matched_room = next((r for r in rooms if r["room_id"].upper() == rc), None)
            bcode = matched_room["building"] if matched_room else (rc[0] if rc and rc[0] in b else "")
            if bcode in b:
                where = f"{b[bcode]['name']} {matched_room['floor']} 樓 {rc}" if matched_room else f"{b[bcode]['name']} {croom}"
                label = f"{s.get('class_name') or ''} {s.get('course_name') or ''}（{s.get('teacher') or ''}）".strip()
                _add({"type": "上課教室", "name": label, "where": where, "building": bcode})
    if not results and len(q) >= 2 and q[0] in b and q[1:].isdigit():
        # 沒登錄的教室代碼，以『A402 = A 棟 4 樓』規則推算
        _add({"type": "教室", "name": q, "where": f"{b[q[0]]['name']} {q[1]} 樓 (依教室代碼推算)", "building": q[0]})
    return ok(data=results)


# 處室常見簡稱 → OFFICES 的名稱
OFFICE_ALIASES = {"課務組": "教務處課程與教學組 (課務組)", "註冊組": "教務處註冊組", "教務處": "教務處註冊組",
                  "生輔組": "學務處生活輔導組", "學務處": "學務處生活輔導組", "生活輔導組": "學務處生活輔導組",
                  "學輔中心": "學生輔導中心", "輔導中心": "學生輔導中心", "諮商": "學生輔導中心", "舍監": "宿舍 (生輔組舍監)",
                  "宿舍": "宿舍 (生輔組舍監)", "資管科": "資管科辦公室", "資訊管理科": "資管科辦公室",
                  "資圖中心": "資訊暨圖書中心", "護理科": "護理科辦公室", "應外科": "應用外語科辦公室（外語中心）",
                  "外語中心": "應用外語科辦公室（外語中心）", "長照系": "長期照護學系辦公室", "動畫科": "數位影視動畫科辦公室",
                  "視光科": "視光科辦公室", "嬰保系": "嬰幼兒保育學系辦公室", "幼保系": "嬰幼兒保育學系辦公室",
                  "企管科": "企業管理科辦公室", "國際處": "國際暨兩岸事務處", "推廣教育": "產學營運暨推廣教育處", "體育組": "體育組辦公室"}
PLACE_CUES = ("在哪", "哪裡", "哪棟", "幾樓", "位置", "怎麼去", "怎麼走", "辦公室", "研究室", "教室", "地圖", "找老師")


def _floor_text(floor):
    """樓層 → 「3 樓」「B1」；官方資料沒寫樓層的回傳空字串"""
    if floor is None or floor == "":
        return ""
    try:
        f = int(floor)
    except (TypeError, ValueError):
        return str(floor)
    return f"B{-f}" if f < 0 else f"{f} 樓"


def _where(bname, floor, extra=""):
    return " ".join(x for x in (bname, _floor_text(floor), extra) if x)


def _teacher_where(b, t):
    """智慧搜尋的老師位置；有分機就接在後面 (12/22：分機照官網全部顯示，例：益西曲珍 分機 280 / 289)"""
    where = _where(b[t["building"]]["name"], t.get("floor"), t.get("office") or "")
    return f"{where} · {t['ext']}" if t.get("ext") else where


def search_places(text, cue_required=True):
    """智慧搜尋用：從一句話找出提到的地點 (大樓、教室、處室、老師)，回傳所有可能的結果。
    直接講到大樓、處室、教室的名字 (例如只打「停車」「總務處」「圖書館」) 不用加「在哪」也會找；
    只有用姓氏找老師這種比較模糊的，才要問題裡有「在哪、幾樓、辦公室…」這類問位置的詞"""
    q = str(text or "").strip()
    qu = q.upper()
    has_cue = any(c in q for c in PLACE_CUES)
    core = q
    for c in PLACE_CUES + ("怎麼", "請問", "？", "?", "的"):
        core = core.replace(c, "")
    core = core.strip()
    buildings, rooms, offices = load_buildings(), load_rooms(), load_offices()
    b = {x["code"]: x for x in buildings}
    found = []

    def add(kind, name, where, building, query):
        if building in b and not any(f["name"] == name for f in found):
            found.append({"type": kind, "name": name, "where": where, "building": building,
                          "building_name": b[building]["name"], "query": query})

    def named(full):
        """問題裡有這個名字，或問題 (去掉「在哪」等字) 就是這個名字的一部分，例如「停車」→ 停車場"""
        full = str(full or "")
        return bool(full) and (full in q or (len(core) >= 2 and core in full))

    for code in re.findall(r"\b([A-Z])(\d)(\d{2,3})\b", qu):
        room_id = "".join(code)
        r = next((r for r in rooms if r["room_id"] == room_id), None)
        if r:
            add("教室", r["name"], _where(b.get(r["building"], {}).get("name", ""), r["floor"]), r["building"], room_id)
        elif code[0] in b and 1 <= int(code[1]) <= b[code[0]]["floors"]:
            add("教室", room_id, f"{b[code[0]]['name']} {code[1]} 樓 (依教室代碼推算)", code[0], room_id)
    teachers = [t for t in published_teachers() if t.get("building") in b]
    # 12/17：只打名字的一部分也要找得到老師 (「謝」「樹」「明」「謝樹」→ 謝樹明)；只看 1～3 個中文字的短查詢，長句照舊要整個名字
    # 英文名字 (例如 MARTIN（黃霆陽）) 打 2 個字母以上、不分大小寫也算
    name_part = re.sub(r"老師|教授", "", core)
    partial = name_part if re.fullmatch(r"[\u4e00-\u9fff]{1,3}|[A-Za-z]{2,20}", name_part or "") else ""
    for t in teachers:
        if t["name"] in q or (partial and partial.upper() in t["name"].upper()):
            add("老師", f"{t['name']} 老師", _teacher_where(b, t), t["building"], t["name"])
    for x in buildings:
        if named(re.sub(r"[（(].*", "", x["name"])) or named(x["name"]):
            add("建築物", x["name"], x["desc"], x["code"], x["name"])
    for alias, full in OFFICE_ALIASES.items():
        o = next((o for o in offices if o["name"] == full), None)
        # 簡稱 (宿舍、資管科…) 也常出現在「宿舍怎麼申請」這種不是問地點的問題：要有問位置的詞、或整句就是這個簡稱才算
        if o and ((alias in q and has_cue) or core == alias or (len(core) >= 2 and core in alias) or o["name"] in q):
            add("處室", o["name"], f"{o['location']} · {o['phone']}", o["building"], o["name"])
    for o in offices:
        short = re.sub(r"\s*[(（].*", "", o["name"])
        if named(short) and (len(short) > 2 or has_cue or core == short):  # 「宿舍」這種兩個字的名字同簡稱規則
            add("處室", o["name"], f"{o['location']} · {o['phone']}", o["building"], o["name"])
    for r in rooms:
        if r["room_id"] in qu or named(r["name"].split(" ", 1)[-1]):
            add("教室", r["name"], _where(b.get(r["building"], {}).get("name", ""), r["floor"]), r["building"], r["room_id"])
    for sp in map_spaces(offices, rooms):
        sp_code = str(sp.get("code") or "").strip().upper()
        sp_name = str(sp.get("name") or "").strip()
        if sp.get("building") in b and ((sp_code and sp_code in qu and len(sp_code) >= 3) or (len(sp_name) > 2 and named(sp_name))):
            label = f"{sp['code']} {sp_name}".strip() if sp.get("code") else sp_name
            add("空間", label, _where(b.get(sp["building"], {}).get("name", ""), sp.get("floor"), sp.get("note") or ""), sp["building"], sp.get("code") or sp_name)
    if not (has_cue or found) and cue_required:
        return []
    # 「彭老師在哪」：只有姓氏時，列出所有同姓的老師
    for surname in re.findall(r"(.)老師", q):
        for t in teachers:
            if t["name"].startswith(surname):
                add("老師", f"{t['name']} 老師", _teacher_where(b, t), t["building"], t["name"])
    return found


# ---------- 老師辦公室與目前狀態 ----------

# 【功能：老師辦公室與目前狀態】用現在時間比對老師課表與可以找老師的時間：上課中 / 可以找老師 / 沒有課 / 非上班時間
def teacher_status(t, schedule, now):
    wd = now.isoweekday()
    p = period_at(now)
    tkey = _norm_teacher_name(t["name"])
    classes = sorted([s for s in schedule if _norm_teacher_name(s.get("teacher")) == tkey and s["weekday"] == wd],
                     key=lambda s: s["period_start"])
    hm = now.strftime("%H:%M")
    if p:
        cur = next((s for s in classes if s["period_start"] <= p <= s["period_end"]), None)
        if cur:
            cls_tag = f"（{cur['class_name']}）" if cur.get("class_name") else ""
            end = (PERIODS.get(cur["period_end"]) or ("", ""))[1]
            return {"state": "上課中", "detail": f"{cur['course_name']}{cls_tag} @ {cur['classroom'] or '教室未定'}" + (f"，{end} 下課" if end else "")}
    for oh in t.get("office_hours") or []:
        if oh["weekday"] == wd and oh["start"] <= hm <= oh["end"]:
            return {"state": "可以找老師", "detail": f"在 {t['office'] or '辦公室'}，到 {oh['end']}"}
    # 還沒有上課時間的節次 (第 10～15 節) 不列為「下一堂」
    nxt = next((s for s in classes if (PERIODS.get(s["period_start"]) or ("",))[0] > hm), None)
    if wd > 5 or hm > "18:00" or hm < "08:00":
        return {"state": "非上班時間", "detail": "可以先寄信預約"}
    if nxt:
        cls_tag = f"（{nxt['class_name']}）" if nxt.get("class_name") else ""
        return {"state": "沒有課", "detail": f"下一堂 {PERIODS[nxt['period_start']][0]} {nxt['course_name']}{cls_tag} @ {nxt['classroom'] or '教室未定'}"}
    return {"state": "沒有課", "detail": "今天已沒有課，可能在辦公室"}


@bp.route("/api/campus/teachers", methods=["GET"])
def teachers():
    now = parse_now()
    schedule = load_schedule()
    b = {x["code"]: x["name"] for x in load_buildings()}
    result = []
    for t in published_teachers(schedule):
        tkey = _norm_teacher_name(t["name"])
        t_sched = [s for s in schedule if _norm_teacher_name(s.get("teacher")) == tkey]
        timetable = sorted(({"weekday": s["weekday"], "period_start": s["period_start"], "period_end": s["period_end"],
                             "course_name": s["course_name"], "classroom": s["classroom"],
                             "class_name": s.get("class_name") or "重補修"}
                            for s in t_sched),
                           key=lambda s: (s["weekday"], s["period_start"]))
        classes_list = sorted({s["class_name"] for s in t_sched if s.get("class_name")})
        classrooms_list = sorted({s["classroom"] for s in t_sched if s.get("classroom")})
        result.append({**t, "building_name": b.get(t["building"], ""), "status": teacher_status(t, schedule, now),
                       "timetable": timetable, "classes": classes_list, "classrooms": classrooms_list})
    result.sort(key=lambda t: (not t["registered"], t["unit"] or t["dept"], t["name"]))
    return ok(now=now.strftime("%Y-%m-%d %H:%M"), data=result, periods=PERIODS,
              units=sorted({t["unit"] for t in result if t["unit"]}), depts=sorted({t["dept"] for t in result if t["dept"]}))


# ---------- 教室租借 ----------

def bookings():
    return db.all_bookings()


@bp.route("/api/campus/rooms", methods=["GET"])
def rooms_availability():
    """某天每間教室每一節的狀態：class (排課) / booked (已借) / pending (審核中) / free"""
    try:
        day = datetime.strptime(request.args.get("date", ""), "%Y-%m-%d").date()
    except ValueError:
        day = date.today()
    schedule = load_schedule()
    wd = day.isoweekday()
    result = []
    for r in load_rooms():
        slots = {}
        for p in PERIODS:
            slots[p] = {"state": "free"}
        for s in schedule:
            if room_code(s["classroom"]) == r["room_id"] and s["weekday"] == wd:
                for p in range(s["period_start"], s["period_end"] + 1):
                    slots[p] = {"state": "class", "label": s["course_name"]}
        for bk in bookings():
            if bk["room_id"] == r["room_id"] and bk["date"] == day.isoformat() and bk["status"] in ("審核中", "已核准"):
                for p in range(bk["period_start"], bk["period_end"] + 1):
                    slots[p] = {"state": "booked" if bk["status"] == "已核准" else "pending", "label": bk["purpose"]}
        if wd > 5:
            slots = {p: {"state": "closed"} for p in PERIODS}
        result.append({**r, "slots": slots})
    return ok(date=day.isoformat(), weekday=wd, periods=PERIODS, data=result)


@bp.route("/api/campus/rooms/book", methods=["POST"])
@require()
def book_room():
    u = current_user()
    data = request.get_json(silent=True) or {}
    room = next((r for r in load_rooms() if r["room_id"] == data.get("room_id")), None)
    if not room:
        return error("找不到教室", 404)
    if not room["rentable"]:
        return error(f"這間教室不開放線上借用，請洽 {room['managed_by']}（{room['apply_at']}）")
    try:
        day = datetime.strptime(str(data.get("date", "")), "%Y-%m-%d").date()
        ps, pe = int(data.get("period_start")), int(data.get("period_end", data.get("period_start")))
        people = int(data.get("people", 1))
    except (TypeError, ValueError):
        return error("請選擇日期與節次，人數請填數字")
    if day < date.today():
        return error("不能借過去的日期")
    if day > date.today() + timedelta(days=BOOKING_MAX_DAYS_AHEAD):
        return error(f"最多只能預約 {BOOKING_MAX_DAYS_AHEAD} 天內的教室")
    if people < 1:
        return error("人數至少 1 人")
    if ps not in PERIODS or pe not in PERIODS or pe < ps:
        return error("節次錯誤")
    purpose = str(data.get("purpose", "")).strip()[:80]
    if not purpose:
        return error("請填寫借用用途")
    if people > room["capacity"]:
        return error(f"人數超過教室容量 ({room['capacity']} 人)")
    wd = day.isoweekday()
    if wd > 5:
        return error("週末不開放借用")
    for s in load_schedule():
        if room_code(s["classroom"]) == room["room_id"] and s["weekday"] == wd and s["period_start"] <= pe and ps <= s["period_end"]:
            return error(f"該時段有排課：{s['course_name']}")
    with store.lock:
        items = bookings()
        for bk in items:
            if bk["room_id"] == room["room_id"] and bk["date"] == day.isoformat() and bk["status"] in ("審核中", "已核准") \
                    and bk["period_start"] <= pe and ps <= bk["period_end"]:
                return error("該時段已被借用或正在審核中", 409)
        item = db.insert_booking({
            "room_id": room["room_id"], "room_name": room["name"], "date": day.isoformat(),
            "period_start": ps, "period_end": pe, "purpose": purpose, "people": people,
            "applicant": u["full_name"], "applicant_key": user_key(), "contact": str(data.get("contact", ""))[:60],
            "status": "審核中", "managed_by": room["managed_by"], "review_note": "", "created_at": now_str(),
        })
    return ok(message=f"已送出借用申請，{room['managed_by']}審核後會通知你", data=item)


@bp.route("/api/campus/rooms/bookings", methods=["GET"])
@require()
def my_bookings():
    u = current_user()
    if request.args.get("scope") == "all" and u["role"] in SCHOOL_STAFF_AND_ADMIN_ROLES:
        from .admin_cases import is_dorm_staff
        if is_dorm_staff(u):
            return error("住宿管理帳號不能查看全校教室借用", 403)
        items = bookings()
    else:
        items = [b for b in bookings() if b["applicant_key"] == user_key()]
    return ok(data=sorted(items, key=lambda x: (x["date"], x["period_start"]), reverse=True))


@bp.route("/api/campus/rooms/bookings/<int:booking_id>", methods=["POST"])
@require()
def update_booking(booking_id):
    u = current_user()
    action = (request.get_json(silent=True) or {}).get("action")
    with store.lock:
        bk = next((b for b in bookings() if b["id"] == booking_id), None)
        if not bk:
            return error("找不到申請", 404)
        before = {"room_name": bk.get("room_name"), "date": bk.get("date"), "applicant": bk.get("applicant"), "status": bk.get("status")}
        if action == "cancel" and bk["applicant_key"] == user_key():
            patch = {"status": "已取消"}
        elif action in ("approve", "reject") and u["role"] in SCHOOL_STAFF_AND_ADMIN_ROLES:
            from .admin_cases import is_dorm_staff
            if is_dorm_staff(u):
                return error("住宿管理帳號不能審核教室借用", 403)
            patch = {"status": "已核准" if action == "approve" else "未核准",
                     "review_note": str((request.get_json(silent=True) or {}).get("note", ""))[:100]}
        else:
            return error("沒有權限", 403)
        bk = db.update_booking(booking_id, patch)
    deps.write_audit_log("room_bookings", booking_id, "修改", before=before,
                         after={**before, "status": bk["status"], "review_note": bk.get("review_note", "")})
    return ok(message=f"狀態已更新為「{bk['status']}」", data=bk)


# ---------- 櫃子租借 ----------

def lockers():
    return db.all_lockers(LOCKER_AREAS)


def expire_holds(items):
    """過期的保留中格位釋放；items 是已經抓到的清單，過期的會立刻寫回儲存層並同步更新這份清單"""
    changed = False
    limit = (datetime.now() - timedelta(days=LOCKER_HOLD_DAYS)).strftime("%Y-%m-%d %H:%M:%S")
    for lk in items:
        if lk["status"] == "保留中" and lk["reserved_at"] and lk["reserved_at"] < limit:
            db.update_locker(lk["locker_id"], {"status": "可租借", "holder_key": None, "reserved_at": None})
            lk.update(status="可租借", holder_key=None, reserved_at=None)
            changed = True
    return changed


@bp.route("/api/campus/lockers", methods=["GET"])
def list_lockers():
    key = user_key()
    with store.lock:
        items = lockers()
        expire_holds(items)
    areas = []
    for a in LOCKER_AREAS:
        cells = [{"locker_id": lk["locker_id"], "row": lk["row"], "col": lk["col"],
                  "status": "我的" if key and lk["holder_key"] == key else lk["status"]}
                 for lk in items if lk["area"] == a["area"]]
        areas.append({**a, "cells": cells, "free": sum(1 for c in cells if c["status"] == "可租借")})
    mine = next((lk for lk in items if key and lk["holder_key"] == key), None)
    if mine:
        deadline = (datetime.strptime(mine["reserved_at"], "%Y-%m-%d %H:%M:%S") + timedelta(days=LOCKER_HOLD_DAYS)).strftime("%m/%d %H:%M") if mine["reserved_at"] else ""
        mine = {**mine, "pay_deadline": deadline, "pay_at": "總務處出納組（行政大樓 2 樓）"}
    return ok(areas=areas, mine=mine, hold_days=LOCKER_HOLD_DAYS)


@bp.route("/api/campus/lockers/<locker_id>/reserve", methods=["POST"])
@require("學生")
def reserve_locker(locker_id):
    key = user_key()
    with store.lock:
        items = lockers()
        expire_holds(items)
        if any(lk["holder_key"] == key for lk in items):
            return error("每人限租一格，請先取消原本的格子", 409)
        lk = next((x for x in items if x["locker_id"] == locker_id), None)
        if not lk:
            return error("找不到這一格", 404)
        if lk["status"] != "可租借":
            return error("這一格已經被租走了，請選別格", 409)
        db.update_locker(locker_id, {"status": "保留中", "holder_key": key, "reserved_at": now_str()})
    return ok(message=f"已幫你保留 {locker_id}，請在 {LOCKER_HOLD_DAYS} 天內到總務處出納組繳費 {lk['fee']} 元完成租借")


@bp.route("/api/campus/lockers/<locker_id>/cancel", methods=["POST"])
@require("學生")
def cancel_locker(locker_id):
    key = user_key()
    with store.lock:
        lk = next((x for x in lockers() if x["locker_id"] == locker_id and x["holder_key"] == key), None)
        if not lk:
            return error("找不到你的保留", 404)
        if lk["status"] == "已租用":
            return error("已繳費的櫃子請到總務處辦理退租", 403)
        db.update_locker(locker_id, {"status": "可租借", "holder_key": None, "reserved_at": None})
    return ok(message="已取消保留")


@bp.route("/api/campus/lockers/admin", methods=["GET"])
@require("管理員", "行政人員")
def lockers_admin():
    """保留中 (待繳費) 與租用中的櫃子，含保留人學號，供總務處現場收費時確認"""
    with store.lock:
        items = lockers()
        expire_holds(items)
    rows = []
    for lk in items:
        if lk["holder_key"]:
            deadline = ""
            if lk["reserved_at"]:
                deadline = (datetime.strptime(lk["reserved_at"], "%Y-%m-%d %H:%M:%S") + timedelta(days=LOCKER_HOLD_DAYS)).strftime("%Y-%m-%d %H:%M")
            rows.append({"locker_id": lk["locker_id"], "area": lk["area"], "fee": lk["fee"], "status": lk["status"],
                         "holder": lk["holder_key"], "reserved_at": lk["reserved_at"], "pay_deadline": deadline})
    rows.sort(key=lambda r: (r["status"] != "保留中", r["locker_id"]))
    return ok(data=rows, hold_days=LOCKER_HOLD_DAYS)


@bp.route("/api/campus/lockers/<locker_id>/paid", methods=["POST"])
@require("管理員", "行政人員")
def locker_paid(locker_id):
    with store.lock:
        lk = next((x for x in lockers() if x["locker_id"] == locker_id), None)
        if not lk or lk["status"] != "保留中":
            return error("這一格不是保留中", 404)
        before = {"locker_id": locker_id, "holder": lk.get("holder_key"), "status": lk["status"]}
        db.update_locker(locker_id, {"status": "已租用", "reserved_at": None})
    deps.write_audit_log("lockers", locker_id, "修改", before=before, after={**before, "status": "已租用"})
    return ok(message=f"{locker_id} 已完成繳費")


# ---------- 後台動態維護：校園地圖大樓、教室與行政處室 ----------

def _deny_dorm_only_map():
    from .admin_cases import is_dorm_staff
    if is_dorm_staff(current_user()):
        return error("住宿管理帳號無法修改全校校園地圖配置", 403)
    return None


SPOT_MAP_XY = {
    "delivery": {"map_x": 655, "map_y": 792, "map_label": "right"},       # E棟和C棟中間那條路走到底的圍欄外
    "delivery_gate": {"map_x": 250, "map_y": 582, "map_label": "right"},  # 大門旁、警衛室外的圍欄外
    "familymart": {"map_x": 622, "map_y": 600, "map_label": "below"},     # C棟和E棟中間
}
# 12/28 新版 SVG 地圖 (static/img/ukn-campus-map.svg) 上可以點的形狀；大樓的 map_id 指到其中一個，學生端、後台都照這個對應
MAP_FEATURE_IDS = {
    "building-admin": "行政大樓的形狀", "building-cih": "慈暉樓的形狀", "building-first": "第一教學大樓的形狀",
    "building-e": "第二教學大樓的形狀", "building-sac": "野聲館的形狀", "sports-field": "學生運動場的形狀",
    "parking": "停車場的形狀", "guardhouse": "警衛室的形狀", "plaza-kangning": "康寧廣場的圓圈",
    "plaza-angel": "天使廣場的圓圈", "plaza-east": "于斆廣場的圓圈",
}


def _parse_map_id(val, buildings, own_code=""):
    """地圖上的位置：空白 = 新圖沒畫 (地圖下方選單照樣看得到)；同一個形狀只能給一棟"""
    mid = str(val or "").strip()
    if not mid:
        return "", None
    if mid not in MAP_FEATURE_IDS:
        return None, "地圖上的位置不正確"
    used = next((b for b in buildings if b.get("map_id") == mid and b["code"].upper() != own_code), None)
    if used:
        return None, f"「{MAP_FEATURE_IDS[mid]}」已經給「{used['name']}」用了，請先把那棟改成別的位置"
    return mid, None


def _parse_int(val, default, lo, hi, label):
    if val in (None, ""):
        return default, None
    try:
        num = int(val)
    except (TypeError, ValueError):
        return None, f"{label}請填寫整數"
    if not (lo <= num <= hi):
        return None, f"{label}須介於 {lo}～{hi}"
    return num, None


@bp.route("/api/admin/campus-map", methods=["GET"])
@require("管理員", "教職員")
def admin_get_campus_map():
    denied = _deny_dorm_only_map()
    if denied:
        return denied
    buildings = load_buildings()
    rooms = load_rooms()
    offices = load_offices()
    spaces = map_spaces(offices, rooms)
    all_spaces = load_spaces()
    schedule = load_schedule()
    raw_teachers = teachers_store.all_teachers(TEACHER_OFFICES)
    listed_keys = set()
    admin_teachers = []
    for t in raw_teachers:
        tkey = _norm_teacher_name(t.get("name"))
        if tkey:
            listed_keys.add(tkey)
        eff = {**t, **(t.get("pending_data") or {})} if (t.get("status") == "待審核" and t.get("pending_data")) else dict(t)
        t_sched = [s for s in schedule if _norm_teacher_name(s.get("teacher")) == tkey]
        admin_teachers.append({
            **t,
            "effective_building": eff.get("building") or "",
            "effective_floor": eff.get("floor"),
            "effective_office": eff.get("office") or "",
            "effective_ext": eff.get("ext") or "",
            "classes": sorted({s["class_name"] for s in t_sched if s.get("class_name")}),
            "classrooms": sorted({s["classroom"] for s in t_sched if s.get("classroom")}),
            "courses": sorted({s["course_name"] for s in t_sched if s.get("course_name")}),
            "registered": True,
        })
    unlisted = []
    for raw_name in sorted({s["teacher"] for s in schedule if s.get("teacher")}):
        raw = str(raw_name).strip()
        tkey = _norm_teacher_name(raw)
        if raw and tkey not in listed_keys:
            listed_keys.add(tkey)
            unlisted.append(raw)
    return ok(
        buildings=buildings,
        rooms=rooms,
        offices=offices,
        spaces=spaces,
        all_spaces=all_spaces,
        gate=load_gate(),
        spots=load_spots(),
        teachers=admin_teachers,
        unlisted_teachers=unlisted,
        map_features=[{"id": k, "name": v} for k, v in MAP_FEATURE_IDS.items()],
    )


@bp.route("/api/admin/campus-map/buildings", methods=["POST"])
@require("管理員", "教職員")
def admin_create_building():
    denied = _deny_dorm_only_map()
    if denied:
        return denied
    data = request.get_json(silent=True) or {}
    code = str(data.get("code") or "").strip().upper()[:10]
    name = str(data.get("name") or "").strip()[:50]
    desc = str(data.get("desc") or "").strip()[:200]
    if not code or not re.fullmatch(r"[A-Z0-9_-]{1,10}", code):
        return error("大樓代碼僅限 1～10 碼英文字母或數字（例如 A、B、G、LIB）")
    if not name:
        return error("請填寫大樓名稱")
    floors, err = _parse_int(data.get("floors"), 1, 1, 30, "樓層數")
    if err:
        return error(err)
    basements, err = _parse_int(data.get("basements"), 0, 0, 5, "地下樓層數")
    if err:
        return error(err)
    x, err = _parse_int(data.get("x"), 10, 0, 95, "地圖 X 座標")
    if err:
        return error(err)
    y, err = _parse_int(data.get("y"), 10, 0, 62, "地圖 Y 座標")
    if err:
        return error(err)
    w, err = _parse_int(data.get("w"), 12, 4, 50, "寬度")
    if err:
        return error(err)
    h, err = _parse_int(data.get("h"), 12, 4, 35, "高度")
    if err:
        return error(err)
    hide_code = data.get("hide_code", False) in (True, 1, "1", "true", "True", "yes")
    item = {"code": code, "name": name, "floors": floors, "basements": basements, "desc": desc, "x": x, "y": y, "w": w, "h": h}
    if hide_code:
        item["hide_code"] = True
    with store.lock:
        buildings = load_buildings()
        if any(b["code"].upper() == code for b in buildings):
            return error(f"大樓代碼「{code}」已存在", 409)
        map_id, err = _parse_map_id(data.get("map_id"), buildings, code)
        if err:
            return error(err)
        item["map_id"] = map_id
        buildings.append(item)
        store.save()
    deps.write_audit_log("campus_map_buildings", code, "新增", after=item)
    return ok(message=f"已新增大樓「{name} ({code})」", data=item)


@bp.route("/api/admin/campus-map/buildings/<code>", methods=["PUT"])
@require("管理員", "教職員")
def admin_update_building(code):
    denied = _deny_dorm_only_map()
    if denied:
        return denied
    code_up = str(code or "").strip().upper()
    data = request.get_json(silent=True) or {}
    with store.lock:
        buildings = load_buildings()
        target = next((b for b in buildings if b["code"].upper() == code_up), None)
        if not target:
            return error("找不到該大樓", 404)
        before = dict(target)
        name = str(data.get("name", target["name"]) or "").strip()[:50]
        if not name:
            return error("大樓名稱不可為空")
        desc = str(data.get("desc", target.get("desc", "")) or "").strip()[:200]
        floors, err = _parse_int(data.get("floors", target["floors"]), target["floors"], 1, 30, "樓層數")
        if err:
            return error(err)
        cur_base = int(target.get("basements") or 0)
        basements, err = _parse_int(data.get("basements", cur_base), cur_base, 0, 5, "地下樓層數")
        if err:
            return error(err)
        x, err = (target["x"], None) if "x" not in data else _parse_int(data.get("x"), target["x"], 0, 95, "地圖 X 座標")
        if err:
            return error(err)
        y, err = (target["y"], None) if "y" not in data else _parse_int(data.get("y"), target["y"], 0, 62, "地圖 Y 座標")
        if err:
            return error(err)
        w, err = (target["w"], None) if "w" not in data else _parse_int(data.get("w"), target["w"], 4, 50, "寬度")
        if err:
            return error(err)
        h, err = (target["h"], None) if "h" not in data else _parse_int(data.get("h"), target["h"], 4, 35, "高度")
        if err:
            return error(err)
        map_id = target.get("map_id", "")
        if "map_id" in data:
            map_id, err = _parse_map_id(data.get("map_id"), buildings, code_up)
            if err:
                return error(err)
        target.update(name=name, desc=desc, floors=floors, basements=basements, x=x, y=y, w=w, h=h, map_id=map_id)
        if "hide_code" in data:
            if data.get("hide_code") in (True, 1, "1", "true", "True", "yes"):
                target["hide_code"] = True
            else:
                target.pop("hide_code", None)
        after = dict(target)
        store.save()
    deps.write_audit_log("campus_map_buildings", code_up, "修改", before=before, after=after)
    return ok(message=f"已更新大樓「{name}」資訊，校園地圖已同步", data=after)


@bp.route("/api/admin/campus-map/buildings/<code>", methods=["DELETE"])
@require("管理員", "教職員")
def admin_delete_building(code):
    denied = _deny_dorm_only_map()
    if denied:
        return denied
    code_up = str(code or "").strip().upper()
    with store.lock:
        buildings = load_buildings()
        target = next((b for b in buildings if b["code"].upper() == code_up), None)
        if not target:
            return error("找不到該大樓", 404)
        if any(r["building"].upper() == code_up for r in load_rooms()):
            return error("此大樓底下尚有登錄教室，請先移除或改派教室所在大樓", 409)
        if any(o["building"].upper() == code_up for o in load_offices()):
            return error("此大樓底下尚有登錄處室，請先移除或改派處室所在大樓", 409)
        if any(s["building"].upper() == code_up for s in map_spaces(load_offices(), load_rooms())):
            return error("此大樓底下尚有登錄其他樓層空間，請先移除或改派所在大樓", 409)
        before = dict(target)
        buildings[:] = [b for b in buildings if b["code"].upper() != code_up]
        store.save()
    deps.write_audit_log("campus_map_buildings", code_up, "刪除", before=before)
    return ok(message=f"已刪除大樓「{before['name']}」")


def _parse_room_payload(data, building_codes, existing_room_id=None):
    room_id = str(data.get("room_id", existing_room_id or "") or "").strip().upper()[:20]
    if not room_id or not re.fullmatch(r"[A-Z0-9_-]{2,20}", room_id):
        return None, "教室代碼須為 2～20 碼英數字（例如 A301、D201）"
    building = str(data.get("building") or "").strip().upper()[:10]
    if building not in building_codes:
        return None, "請選擇有效的所在大樓"
    name = str(data.get("name") or "").strip()[:60]
    if not name:
        return None, "請填寫教室名稱"
    floor, err = _parse_int(data.get("floor"), 1, -3, 30, "樓層")
    if err:
        return None, err
    capacity, err = _parse_int(data.get("capacity"), 40, 1, 1000, "容納人數")
    if err:
        return None, err
    eq_raw = data.get("equipment")
    if isinstance(eq_raw, list):
        equipment = [str(x).strip()[:40] for x in eq_raw if str(x).strip()][:12]
    else:
        equipment = [x.strip()[:40] for x in re.split(r"[,，、;；]+", str(eq_raw or "")) if x.strip()][:12]
    rentable = data.get("rentable", True) in (True, 1, "1", "true", "True", "yes")
    return {
        "room_id": room_id,
        "building": building,
        "floor": floor,
        "name": name,
        "capacity": capacity,
        "equipment": equipment,
        "managed_by": str(data.get("managed_by") or "").strip()[:60] or "教務處課務組",
        "apply_at": str(data.get("apply_at") or "").strip()[:100] or "行政大樓 2 樓",
        "rentable": rentable,
        "desc": str(data.get("desc") or "").strip()[:200],
    }, None


@bp.route("/api/admin/campus-map/rooms", methods=["POST"])
@require("管理員", "教職員")
def admin_create_room():
    denied = _deny_dorm_only_map()
    if denied:
        return denied
    data = request.get_json(silent=True) or {}
    with store.lock:
        bcodes = {b["code"].upper() for b in load_buildings()}
        item, err = _parse_room_payload(data, bcodes)
        if err:
            return error(err)
        rooms = load_rooms()
        if any(r["room_id"].upper() == item["room_id"] for r in rooms):
            return error(f"教室代碼「{item['room_id']}」已存在", 409)
        rooms.append(item)
        store.save()
    deps.write_audit_log("campus_map_rooms", item["room_id"], "新增", after=item)
    return ok(message=f"已新增教室「{item['name']}」，校園地圖與教室借用已同步", data=item)


@bp.route("/api/admin/campus-map/rooms/<room_id>", methods=["PUT"])
@require("管理員", "教職員")
def admin_update_room(room_id):
    denied = _deny_dorm_only_map()
    if denied:
        return denied
    rid = str(room_id or "").strip().upper()
    data = request.get_json(silent=True) or {}
    with store.lock:
        rooms = load_rooms()
        target = next((r for r in rooms if r["room_id"].upper() == rid), None)
        if not target:
            return error("找不到該教室", 404)
        bcodes = {b["code"].upper() for b in load_buildings()}
        merged = {**target, **data}
        item, err = _parse_room_payload(merged, bcodes, existing_room_id=target["room_id"])
        if err:
            return error(err)
        if item["room_id"] != rid and any(r["room_id"].upper() == item["room_id"] for r in rooms):
            return error(f"教室代碼「{item['room_id']}」已存在", 409)
        before = dict(target)
        target.clear()
        target.update(item)
        store.save()
    deps.write_audit_log("campus_map_rooms", item["room_id"], "修改", before=before, after=item)
    return ok(message=f"已更新教室「{item['name']}」，校園地圖已同步", data=item)


@bp.route("/api/admin/campus-map/rooms/<room_id>", methods=["DELETE"])
@require("管理員", "教職員")
def admin_delete_room(room_id):
    denied = _deny_dorm_only_map()
    if denied:
        return denied
    rid = str(room_id or "").strip().upper()
    with store.lock:
        rooms = load_rooms()
        target = next((r for r in rooms if r["room_id"].upper() == rid), None)
        if not target:
            return error("找不到該教室", 404)
        before = dict(target)
        rooms[:] = [r for r in rooms if r["room_id"].upper() != rid]
        store.save()
    deps.write_audit_log("campus_map_rooms", rid, "刪除", before=before)
    return ok(message=f"已刪除教室「{before['name']}」")


def _parse_optional_floor(val):
    if val in (None, "", "null"):
        return None, None
    try:
        num = int(val)
    except (TypeError, ValueError):
        return None, "樓層請填寫整數（地下室填負數，如 -1 代表 B1；待確認請留空）"
    if not (-5 <= num <= 30) or num == 0:
        return None, "樓層須介於 -5（B5）～30，且不可為 0（待確認請留空）"
    return num, None


@bp.route("/api/admin/campus-map/offices", methods=["POST"])
@require("管理員", "教職員")
def admin_create_office():
    denied = _deny_dorm_only_map()
    if denied:
        return denied
    data = request.get_json(silent=True) or {}
    name = str(data.get("name") or "").strip()[:80]
    building = str(data.get("building") or "").strip().upper()[:10]
    location = str(data.get("location") or "").strip()[:100]
    phone = str(data.get("phone") or "").strip()[:60]
    floor, ferr = _parse_optional_floor(data.get("floor"))
    if ferr:
        return error(ferr)
    if not name:
        return error("請填寫處室名稱")
    with store.lock:
        bcodes = {b["code"].upper() for b in load_buildings()}
        if building not in bcodes:
            return error("請選擇有效的所在大樓")
        offices = load_offices()
        office_id = max((o.get("id", 0) for o in offices), default=0) + 1
        item = {"id": office_id, "name": name, "building": building, "location": location or f"{building} 棟", "phone": phone}
        if floor is not None:
            item["floor"] = floor
        offices.append(item)
        store.save()
    deps.write_audit_log("campus_map_offices", str(office_id), "新增", after=item)
    return ok(message=f"已新增地圖處室「{name}」", data=item)


@bp.route("/api/admin/campus-map/offices/<int:office_id>", methods=["PUT"])
@require("管理員", "教職員")
def admin_update_office(office_id):
    denied = _deny_dorm_only_map()
    if denied:
        return denied
    data = request.get_json(silent=True) or {}
    with store.lock:
        offices = load_offices()
        target = next((o for o in offices if o.get("id") == office_id), None)
        if not target:
            return error("找不到該筆處室資料", 404)
        bcodes = {b["code"].upper() for b in load_buildings()}
        before = dict(target)
        name = str(data.get("name", target["name"]) or "").strip()[:80]
        building = str(data.get("building", target["building"]) or "").strip().upper()[:10]
        location = str(data.get("location", target["location"]) or "").strip()[:100]
        phone = str(data.get("phone", target["phone"]) or "").strip()[:60]
        if not name:
            return error("處室名稱不可為空")
        if building not in bcodes:
            return error("請選擇有效的所在大樓")
        if "floor" in data:
            floor, ferr = _parse_optional_floor(data.get("floor"))
            if ferr:
                return error(ferr)
            if floor is None:
                target.pop("floor", None)
            else:
                target["floor"] = floor
        target.update(name=name, building=building, location=location, phone=phone)
        after = dict(target)
        store.save()
    deps.write_audit_log("campus_map_offices", str(office_id), "修改", before=before, after=after)
    return ok(message=f"已更新地圖處室「{name}」", data=after)


@bp.route("/api/admin/campus-map/offices/<int:office_id>", methods=["DELETE"])
@require("管理員", "教職員")
def admin_delete_office(office_id):
    denied = _deny_dorm_only_map()
    if denied:
        return denied
    with store.lock:
        offices = load_offices()
        target = next((o for o in offices if o.get("id") == office_id), None)
        if not target:
            return error("找不到該筆處室資料", 404)
        before = dict(target)
        offices[:] = [o for o in offices if o.get("id") != office_id]
        store.save()
    deps.write_audit_log("campus_map_offices", str(office_id), "刪除", before=before)
    return ok(message=f"已刪除地圖處室「{before['name']}」")


@bp.route("/api/admin/campus-map/spaces", methods=["POST"])
@require("管理員", "教職員")
def admin_create_space():
    denied = _deny_dorm_only_map()
    if denied:
        return denied
    data = request.get_json(silent=True) or {}
    name = str(data.get("name") or "").strip()[:100]
    code = str(data.get("code") or "").strip()[:60]
    building = str(data.get("building") or "").strip().upper()[:10]
    note = str(data.get("note") or "").strip()[:200]
    floor, ferr = _parse_optional_floor(data.get("floor"))
    if ferr:
        return error(ferr)
    if not name:
        return error("請填寫空間名稱")
    with store.lock:
        bcodes = {b["code"].upper() for b in load_buildings()}
        if building not in bcodes:
            return error("請選擇有效的所在大樓")
        spaces = load_spaces()
        sid = max((int(s.get("id") or 0) for s in spaces), default=0) + 1
        item = {"id": sid, "building": building, "floor": floor, "code": code, "name": name, "note": note, "custom": True}
        spaces.append(item)
        store.save()
    deps.write_audit_log("campus_map_spaces", str(sid), "新增", after=item)
    return ok(message=f"已新增樓層空間「{name}」，校園地圖已即時同步", data=item)


@bp.route("/api/admin/campus-map/spaces/<int:space_id>", methods=["PUT"])
@require("管理員", "教職員")
def admin_update_space(space_id):
    denied = _deny_dorm_only_map()
    if denied:
        return denied
    data = request.get_json(silent=True) or {}
    with store.lock:
        spaces = load_spaces()
        target = next((s for s in spaces if int(s.get("id") or 0) == space_id), None)
        if not target:
            return error("找不到該筆樓層空間", 404)
        bcodes = {b["code"].upper() for b in load_buildings()}
        before = dict(target)
        name = str(data.get("name", target.get("name", "")) or "").strip()[:100]
        code = str(data.get("code", target.get("code", "")) or "").strip()[:60]
        building = str(data.get("building", target.get("building", "")) or "").strip().upper()[:10]
        note = str(data.get("note", target.get("note", "")) or "").strip()[:200]
        if not name:
            return error("空間名稱不可為空")
        if building not in bcodes:
            return error("請選擇有效的所在大樓")
        floor = target.get("floor")
        if "floor" in data:
            floor, ferr = _parse_optional_floor(data.get("floor"))
            if ferr:
                return error(ferr)
        target.update(building=building, floor=floor, code=code, name=name, note=note, custom=True)
        after = dict(target)
        store.save()
    deps.write_audit_log("campus_map_spaces", str(space_id), "修改", before=before, after=after)
    return ok(message=f"已更新樓層空間「{name}」，校園地圖已即時同步", data=after)


@bp.route("/api/admin/campus-map/spaces/<int:space_id>", methods=["DELETE"])
@require("管理員", "教職員")
def admin_delete_space(space_id):
    denied = _deny_dorm_only_map()
    if denied:
        return denied
    with store.lock:
        spaces = load_spaces()
        target = next((s for s in spaces if int(s.get("id") or 0) == space_id), None)
        if not target:
            return error("找不到該筆樓層空間", 404)
        before = dict(target)
        spaces[:] = [s for s in spaces if int(s.get("id") or 0) != space_id]
        store.save()
    deps.write_audit_log("campus_map_spaces", str(space_id), "刪除", before=before)
    return ok(message=f"已移除樓層空間「{before.get('name', space_id)}」")


@bp.route("/api/admin/campus-map/gate", methods=["PUT"])
@require("管理員", "教職員")
def admin_update_gate():
    denied = _deny_dorm_only_map()
    if denied:
        return denied
    data = request.get_json(silent=True) or {}
    with store.lock:
        gate = load_gate()
        before = dict(gate)
        name = str(data.get("name", gate.get("name", "")) or "").strip()[:60]
        if not name:
            return error("校門名稱不可為空")
        x, err = _parse_int(data.get("x", gate.get("x", 2)), gate.get("x", 2), 0, 98, "校門 X 座標")
        if err:
            return error(err)
        y, err = _parse_int(data.get("y", gate.get("y", 40)), gate.get("y", 40), 0, 70, "校門 Y 座標")
        if err:
            return error(err)
        gate.update(name=name, x=x, y=y)
        after = dict(gate)
        store.save()
    deps.write_audit_log("campus_map_gate", "gate", "修改", before=before, after=after)
    return ok(message="已更新校門標示位置，校園地圖已同步", data=after)

