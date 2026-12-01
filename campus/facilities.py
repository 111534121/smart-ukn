"""校園空間：教室租借、櫃子租借、校園地圖 (新生找教室)、老師辦公室與目前是否上課。

建築物、教室、辦公室與櫃子為示範資料；請依學校實際配置修改 CAMPUS_BUILDINGS / ROOMS / TEACHER_OFFICES。

教室租借與櫃子租借的預約紀錄交給 campus/facilities_store.py：有 MySQL 表時走資料庫，
連不上或還沒建表則退回 data/campus_store.json。
"""
import re
from datetime import datetime, date, timedelta

from flask import Blueprint, request

from dashboard.demo_data import PERIOD_TIMES
from . import facilities_store as db
from . import teachers_store
from .common import deps, error, ok, require, store, now_str, current_user, user_key

bp = Blueprint("campus_facilities", __name__)

# 節次時間與首頁課表共用 (康寧作息：08:30 第一節，每節 50 分鐘)
PERIODS = PERIOD_TIMES

# 校園地圖 (示意圖座標，畫布 100 x 72)；依「康寧大學台北校區 無障礙設施示意圖」實際配置繪製，
# 有教室的大樓沿用單一字母代碼 (配合教室代碼猜測規則，例如 A402 = 第一教學大樓 4 樓)，
# 廣場/戶外空間等非教學空間用較長代碼，避免跟教室代碼猜測規則混淆
CAMPUS_BUILDINGS = [

    {"code": "GRD", "name": "警衛室", "x": 3, "y": 8, "w": 8, "h": 8, "floors": 1, "desc": "校門口警衛室，門禁與訪客登記"},
    {"code": "G", "name": "行政大樓", "x": 13, "y": 5, "w": 17, "h": 15, "floors": 3, "desc": "教務處課務組與註冊組、學務處生活輔導組、總務處"},
    {"code": "KNP", "name": "康寧廣場", "x": 32, "y": 6, "w": 13, "h": 16, "floors": 1, "desc": "戶外廣場，升旗台所在，校慶與社團活動常用場地"},
    {"code": "S", "name": "宿舍", "x": 47, "y": 4, "w": 14, "h": 17, "floors": 8, "desc": "男女宿舍、宿舍服務台"},
    {"code": "C", "name": "餐廳", "x": 63, "y": 4, "w": 14, "h": 17, "floors": 1, "desc": "學生餐廳"},
    {"code": "CIH", "name": "慈暉樓", "x": 79, "y": 3, "w": 10, "h": 22, "floors": 6, "desc": "多功能教學與活動空間"},
    {"code": "PRK", "name": "停車場", "x": 3, "y": 28, "w": 8, "h": 10, "floors": 1, "desc": "校門口旁停車場"},
    {"code": "AGP", "name": "天使廣場", "x": 13, "y": 26, "w": 15, "h": 16, "floors": 1, "desc": "戶外廣場，鄰近停車場與第二教學大樓入口"},
    {"code": "B", "name": "第二教學大樓", "x": 30, "y": 27, "w": 16, "h": 18, "floors": 4, "desc": "通識教育中心、應用外語科、護理科教室"},
    {"code": "D", "name": "圖書館", "x": 48, "y": 23, "w": 18, "h": 19, "floors": 5, "desc": "圖書館、研發處實習就業組、資圖討論室"},
    {"code": "YSP", "name": "于斆廣場", "x": 68, "y": 25, "w": 10, "h": 10, "floors": 1, "desc": "戶外廣場，鄰近野聲館"},
    {"code": "A", "name": "第一教學大樓", "x": 30, "y": 47, "w": 18, "h": 15, "floors": 5, "desc": "資訊管理科教室、電腦教室"},
    {"code": "SAC", "name": "野聲館", "x": 50, "y": 44, "w": 20, "h": 18, "floors": 3, "desc": "學生活動中心，社團活動、體育課使用"},
    {"code": "BBC", "name": "籃球場", "x": 72, "y": 44, "w": 20, "h": 18, "floors": 1, "desc": "戶外籃球場"},

]
GATE = {"name": "大門 (康寧路三段十五巷)", "x": 2, "y": 40}

ROOMS = [

    {"room_id": "A301", "building": "A", "floor": 3, "name": "A301 普通教室", "capacity": 60, "equipment": ["投影機", "麥克風"], "managed_by": "資管科辦公室", "apply_at": "第一教學大樓 3 樓 A310 科辦", "rentable": True, "desc": "一般授課教室，可借用辦講座或小型活動"},
    {"room_id": "A302", "building": "A", "floor": 3, "name": "A302 普通教室", "capacity": 50, "equipment": ["投影機"], "managed_by": "資管科辦公室", "apply_at": "第一教學大樓 3 樓 A310 科辦", "rentable": True, "desc": "一般授課教室"},
    {"room_id": "A303", "building": "A", "floor": 3, "name": "A303 普通教室", "capacity": 45, "equipment": ["投影機"], "managed_by": "資管科辦公室", "apply_at": "第一教學大樓 3 樓 A310 科辦", "rentable": True, "desc": "一般授課教室"},
    {"room_id": "A305", "building": "A", "floor": 3, "name": "A305 電腦教室", "capacity": 48, "equipment": ["電腦 48 台", "廣播教學系統"], "managed_by": "資管科辦公室", "apply_at": "第一教學大樓 3 樓 A310 科辦", "rentable": True, "desc": "資訊相關課程與體驗營上機教室"},
    {"room_id": "A402", "building": "A", "floor": 4, "name": "A402 階梯教室", "capacity": 120, "equipment": ["投影機", "音響"], "managed_by": "教務處課務組", "apply_at": "行政大樓 2 樓 A201 課務組", "rentable": True, "desc": "大型階梯教室，適合講座、說明會與體驗營開幕"},
    {"room_id": "D201", "building": "D", "floor": 2, "name": "資圖 D201 討論室", "capacity": 8, "equipment": ["白板", "大螢幕"], "managed_by": "圖資中心", "apply_at": "圖書館 1 樓服務台", "rentable": True, "desc": "小型討論室，適合分組報告"},
    {"room_id": "D202", "building": "D", "floor": 2, "name": "資圖 D202 討論室", "capacity": 8, "equipment": ["白板"], "managed_by": "圖資中心", "apply_at": "圖書館 1 樓服務台", "rentable": True, "desc": "小型討論室"},
    {"room_id": "D301", "building": "D", "floor": 3, "name": "資圖 D301 多媒體室", "capacity": 30, "equipment": ["投影機", "錄影設備"], "managed_by": "圖資中心", "apply_at": "圖書館 1 樓服務台", "rentable": True, "desc": "多媒體製作與放映空間"},
    {"room_id": "B101", "building": "B", "floor": 1, "name": "B101 通識教室", "capacity": 80, "equipment": ["投影機"], "managed_by": "通識教育中心", "apply_at": "第二教學大樓 3 樓 B305", "rentable": True, "desc": "通識課程教室，可借用辦大型活動"},
    {"room_id": "B102", "building": "B", "floor": 1, "name": "B102 語言教室", "capacity": 40, "equipment": ["語言教學系統"], "managed_by": "應外科", "apply_at": "第二教學大樓 1 樓應外科辦", "rentable": False, "desc": "語言教學專用教室"},
    {"room_id": "B201", "building": "B", "floor": 2, "name": "B201 通識教室", "capacity": 60, "equipment": ["投影機"], "managed_by": "通識教育中心", "apply_at": "第二教學大樓 3 樓 B305", "rentable": True, "desc": "通識課程教室"},
    {"room_id": "B301", "building": "B", "floor": 3, "name": "B301 護理教室", "capacity": 60, "equipment": ["投影機"], "managed_by": "護理科", "apply_at": "第二教學大樓 3 樓護理科辦", "rentable": False, "desc": "護理科專用教室"},
    {"room_id": "B302", "building": "B", "floor": 3, "name": "B302 技術教室", "capacity": 30, "equipment": ["模擬病床"], "managed_by": "護理科", "apply_at": "第二教學大樓 3 樓護理科辦", "rentable": False, "desc": "護理技術實習教室，有模擬病床設備"},

]

# 處室：分機依總務處「臺北校區分機號碼表」(1140617)；位置依 114 學年度新生定向手冊 (教務處行政大樓 2 樓、學務處與學輔中心 1 樓)。
# 官網沒有公告位置的單位不放上地圖，聯絡方式見 app.py 的 CAMPUS_CONTACT_DIRECTORY
OFFICES = [

    {"name": "教務處課程與教學組 (課務組)", "building": "G", "location": "行政大樓 2 樓 教務處", "phone": "分機 323, 325"},
    {"name": "教務處註冊組", "building": "G", "location": "行政大樓 2 樓 教務處", "phone": "分機 324, 312, 313"},
    {"name": "學務處生活輔導組", "building": "G", "location": "行政大樓 1 樓 學務處", "phone": "分機 464, 412"},
    {"name": "學生輔導中心", "building": "G", "location": "行政大樓 1 樓", "phone": "分機 432, 442"},
    {"name": "宿舍 (生輔組舍監)", "building": "S", "location": "學生宿舍", "phone": "分機 480, 481"},

]

# 老師辦公室資料：參考康寧大學官網 (ukn.edu.tw / im.ukn.edu.tw 115 年師資結構與 2026/05 導師名單) 各系科公開師資與臺北校區分機表；
# teacher_directory 表 (或 JSON 示範模式) 第一次是空的時候灌入，之後由後台「老師辦公室」維護
TEACHER_OFFICES = [
    # 資訊管理科 — 專任教師（第一教學大樓 A 棟，科辦分機 280 / 281 / 282 / 283）
    {"name": "彭賓鈺", "title": "副教授 / 資管五忠導師", "dept": "資訊管理科", "office": "資管科教師研究室", "building": "A", "floor": 4, "ext": "分機 284", "email": "yfpeng@ukn.edu.tw", "office_hours": [{"weekday": 2, "start": "13:20", "end": "15:10"}, {"weekday": 3, "start": "10:30", "end": "12:20"}]},
    {"name": "周建羽", "title": "講師兼科副主任", "dept": "資訊管理科", "office": "資管科辦公室", "building": "A", "floor": 3, "ext": "分機 283", "email": "beckchou@ukn.edu.tw", "office_hours": [{"weekday": 2, "start": "10:30", "end": "12:20"}, {"weekday": 4, "start": "13:20", "end": "15:10"}]},
    {"name": "謝樹明", "title": "副教授 / 資管五孝導師", "dept": "資訊管理科", "office": "資管科教師研究室", "building": "A", "floor": 4, "ext": "分機 281 / 289", "email": "stanleyh@ukn.edu.tw", "office_hours": [{"weekday": 3, "start": "13:20", "end": "15:10"}, {"weekday": 5, "start": "10:30", "end": "12:20"}]},
    {"name": "嚴竹華", "title": "副教授兼科主任", "dept": "資訊管理科", "office": "資管科辦公室", "building": "A", "floor": 3, "ext": "分機 280 / 286", "email": "echoyan@ukn.edu.tw", "office_hours": [{"weekday": 1, "start": "13:20", "end": "15:10"}]},
    {"name": "朱錦文", "title": "副教授", "dept": "資訊管理科", "office": "資管科教師研究室", "building": "A", "floor": 4, "ext": "分機 294", "email": "winnie@ukn.edu.tw", "office_hours": [{"weekday": 5, "start": "10:30", "end": "12:20"}]},
    {"name": "益西曲珍", "title": "助理教授級專業技術人員", "dept": "資訊管理科", "office": "資管科教師研究室", "building": "A", "floor": 4, "ext": "分機 280 / 289", "email": "amy0718@ukn.edu.tw", "office_hours": [{"weekday": 3, "start": "10:30", "end": "12:20"}]},
    {"name": "李栢松", "title": "專任教師兼資訊組組長", "dept": "資訊管理科", "unit": "資訊暨圖書中心", "office": "圖書館資訊組", "building": "D", "floor": 1, "ext": "分機 375", "email": "jacklee521@ukn.edu.tw", "office_hours": [{"weekday": 4, "start": "10:30", "end": "12:20"}]},
    {"name": "楊景琦", "title": "副教授", "dept": "資訊管理科", "office": "資管科教師研究室", "building": "A", "floor": 4, "ext": "分機 289", "email": "yang@ukn.edu.tw", "office_hours": [{"weekday": 2, "start": "10:30", "end": "12:20"}]},
    {"name": "李岳倫", "title": "講師", "dept": "資訊管理科", "office": "資管科教師研究室", "building": "A", "floor": 4, "ext": "分機 281", "email": "", "office_hours": []},
    # 資訊管理科 — 兼任教師（聯絡窗口：資管科辦公室，分機 282）
    {"name": "朱緯國", "title": "兼任副教授", "dept": "資訊管理科", "office": "資管科辦公室", "building": "A", "floor": 3, "ext": "科辦分機 282", "email": "", "office_hours": []},
    {"name": "吳宗杰", "title": "兼任講師", "dept": "資訊管理科", "office": "資管科辦公室", "building": "A", "floor": 3, "ext": "科辦分機 282", "email": "", "office_hours": []},
    {"name": "謝印展", "title": "兼任講師", "dept": "資訊管理科", "office": "資管科辦公室", "building": "A", "floor": 3, "ext": "科辦分機 282", "email": "", "office_hours": []},
    {"name": "洪湘圍", "title": "兼任講師", "dept": "資訊管理科", "office": "資管科辦公室", "building": "A", "floor": 3, "ext": "科辦分機 282", "email": "", "office_hours": []},
    {"name": "許惠雅", "title": "兼任講師", "dept": "資訊管理科", "office": "資管科辦公室", "building": "A", "floor": 3, "ext": "科辦分機 282", "email": "", "office_hours": []},
    {"name": "羅堅泰", "title": "兼任講師", "dept": "資訊管理科", "office": "資管科辦公室", "building": "A", "floor": 3, "ext": "科辦分機 282", "email": "", "office_hours": []},
    {"name": "張丕白", "title": "兼任講師", "dept": "資訊管理科", "office": "資管科辦公室", "building": "A", "floor": 3, "ext": "科辦分機 282", "email": "", "office_hours": []},
    {"name": "李春南", "title": "兼任講師", "dept": "資訊管理科", "office": "資管科辦公室", "building": "A", "floor": 3, "ext": "科辦分機 282", "email": "", "office_hours": []},
    {"name": "許巧諮", "title": "兼任講師", "dept": "資訊管理科", "office": "資管科辦公室", "building": "A", "floor": 3, "ext": "科辦分機 282", "email": "", "office_hours": []},
    {"name": "秦宥林", "title": "兼任講師", "dept": "資訊管理科", "office": "資管科辦公室", "building": "A", "floor": 3, "ext": "科辦分機 282", "email": "", "office_hours": []},
    {"name": "孫婉倩", "title": "兼任講師", "dept": "資訊管理科", "office": "資管科辦公室", "building": "A", "floor": 3, "ext": "科辦分機 282", "email": "", "office_hours": []},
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
    {"name": "傅木龍", "title": "助理教授兼主任秘書", "dept": "通識教育中心", "office": "行政大樓秘書室", "building": "G", "floor": 2, "ext": "分機 103", "email": "", "office_hours": [{"weekday": 4, "start": "13:20", "end": "15:10"}]},
    {"name": "蔡維岳", "title": "專任教師", "dept": "通識教育中心", "office": "B3 通識教育中心", "building": "B", "floor": 3, "ext": "分機 593", "email": "", "office_hours": [{"weekday": 3, "start": "13:20", "end": "15:10"}]},
    # 企業管理學系（第一教學大樓 A 棟，科辦分機 270 / 272）
    {"name": "鍾珮珊", "title": "副教授兼企業管理科主任", "dept": "企業管理學系", "office": "企管科辦公室", "building": "A", "floor": 2, "ext": "分機 270", "email": "coral@ukn.edu.tw", "office_hours": [{"weekday": 2, "start": "10:30", "end": "12:20"}]},
    {"name": "連章宸", "title": "副教授", "dept": "企業管理學系", "office": "企管科教師研究室", "building": "A", "floor": 2, "ext": "分機 279", "email": "", "office_hours": [{"weekday": 4, "start": "10:30", "end": "12:20"}]},
    {"name": "陳乃禎", "title": "助理教授", "dept": "企業管理學系", "office": "企管科教師研究室", "building": "A", "floor": 2, "ext": "分機 104", "email": "", "office_hours": [{"weekday": 3, "start": "13:20", "end": "15:10"}]},
    # 數位影視動畫科（第一教學大樓 A 棟，科辦分機 240 / 241）
    {"name": "藍靜義", "title": "助理教授兼數位影視動畫科主任", "dept": "數位影視動畫科", "office": "動畫科辦公室", "building": "A", "floor": 2, "ext": "分機 240", "email": "chingyi@ukn.edu.tw", "office_hours": [{"weekday": 1, "start": "13:20", "end": "15:10"}]},
    {"name": "楊士央", "title": "副教授", "dept": "數位影視動畫科", "office": "動畫科教師研究室", "building": "A", "floor": 2, "ext": "分機 292", "email": "shihyang@ukn.edu.tw", "office_hours": [{"weekday": 4, "start": "13:20", "end": "15:10"}]},
    {"name": "王英龢", "title": "助理教授兼數位影視動畫科副主任", "dept": "數位影視動畫科", "office": "動畫科教師研究室", "building": "A", "floor": 2, "ext": "分機 243", "email": "", "office_hours": [{"weekday": 5, "start": "13:20", "end": "15:10"}]},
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

LOCKER_AREAS = [
    {"area": "第一教學大樓 1F 走廊", "building": "A", "rows": 4, "cols": 10, "fee": 300},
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


def load_schedule():
    rows = deps.fetch_db_rows("SELECT * FROM class_schedule")
    return rows if rows else deps.class_schedule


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
    return ok(buildings=CAMPUS_BUILDINGS, gate=GATE, rooms=ROOMS, offices=OFFICES,
              teachers=[{k: t[k] for k in ("name", "office", "building", "floor", "dept", "unit")}
                        for t in published_teachers() if t["building"]])


@bp.route("/api/campus/map/find", methods=["GET"])
def find_place():
    """輸入教室代碼 (A301)、處室或老師名字，回傳在哪棟幾樓"""
    q = request.args.get("q", "").strip().upper()
    if not q:
        return error("請輸入教室、處室或老師")
    b = {x["code"]: x for x in CAMPUS_BUILDINGS}
    results = []
    for r in ROOMS:
        if q in r["room_id"].upper() or q in r["name"].upper():
            results.append({"type": "教室", "name": r["name"], "where": f"{b[r['building']]['name']} {r['floor']} 樓", "building": r["building"]})
    for o in OFFICES:
        if q in o["name"].upper():
            results.append({"type": "處室", "name": o["name"], "where": o["location"], "building": o["building"]})
    for t in published_teachers():
        if q in t["name"].upper() and t["building"] in b:
            results.append({"type": "老師", "name": f"{t['name']} 老師", "where": f"{b[t['building']]['name']} {t['office']}", "building": t["building"]})
    if not results and len(q) >= 2 and q[0] in b and q[1:].isdigit():
        # 沒登錄的教室代碼，以『A402 = A 棟 4 樓』規則推算
        results.append({"type": "教室", "name": q, "where": f"{b[q[0]]['name']} {q[1]} 樓 (依教室代碼推算)", "building": q[0]})
    return ok(data=results)


# 處室常見簡稱 → OFFICES 的名稱
OFFICE_ALIASES = {"課務組": "教務處課程與教學組 (課務組)", "註冊組": "教務處註冊組", "教務處": "教務處註冊組",
                  "生輔組": "學務處生活輔導組", "學務處": "學務處生活輔導組", "生活輔導組": "學務處生活輔導組",
                  "學輔中心": "學生輔導中心", "輔導中心": "學生輔導中心", "諮商": "學生輔導中心", "舍監": "宿舍 (生輔組舍監)"}
PLACE_CUES = ("在哪", "哪裡", "哪棟", "幾樓", "位置", "怎麼去", "怎麼走", "辦公室", "研究室", "教室", "地圖", "找老師")


def search_places(text, cue_required=True):
    """智慧搜尋用：從一句話找出提到的地點 (大樓、教室、處室、老師)，回傳所有可能的結果。
    cue_required=True 時，問題裡要有「在哪、幾樓、辦公室…」這類問位置的詞，或直接是教室代碼 / 老師全名，才回傳"""
    q = str(text or "").strip()
    qu = q.upper()
    has_cue = any(c in q for c in PLACE_CUES)
    b = {x["code"]: x for x in CAMPUS_BUILDINGS}
    found = []

    def add(kind, name, where, building, query):
        if building in b and not any(f["name"] == name for f in found):
            found.append({"type": kind, "name": name, "where": where, "building": building,
                          "building_name": b[building]["name"], "query": query})

    for code in re.findall(r"\b([A-Z])(\d)(\d{2})\b", qu):
        room_id = "".join(code)
        r = next((r for r in ROOMS if r["room_id"] == room_id), None)
        if r:
            add("教室", r["name"], f"{b[r['building']]['name']} {r['floor']} 樓", r["building"], room_id)
        elif code[0] in b and 1 <= int(code[1]) <= b[code[0]]["floors"]:
            add("教室", room_id, f"{b[code[0]]['name']} {code[1]} 樓 (依教室代碼推算)", code[0], room_id)
    teachers = [t for t in published_teachers() if t.get("building") in b]
    for t in teachers:
        if t["name"] in q:
            add("老師", f"{t['name']} 老師", f"{b[t['building']]['name']} {t['floor']} 樓 {t['office']}", t["building"], t["name"])
    if not (has_cue or found) and cue_required:
        return []
    for x in CAMPUS_BUILDINGS:
        if x["name"] in q:
            add("建築物", x["name"], x["desc"], x["code"], x["name"])
    for alias, full in OFFICE_ALIASES.items():
        o = next((o for o in OFFICES if o["name"] == full), None)
        if o and (alias in q or o["name"] in q):
            add("處室", o["name"], f"{o['location']} · {o['phone']}", o["building"], o["name"])
    for o in OFFICES:
        if o["name"].split(" ")[0] in q:
            add("處室", o["name"], f"{o['location']} · {o['phone']}", o["building"], o["name"])
    for r in ROOMS:
        if r["room_id"] in qu or r["name"].split(" ", 1)[-1] in q:
            add("教室", r["name"], f"{b[r['building']]['name']} {r['floor']} 樓", r["building"], r["room_id"])
    # 「彭老師在哪」：只有姓氏時，列出所有同姓的老師
    for surname in re.findall(r"(.)老師", q):
        for t in teachers:
            if t["name"].startswith(surname):
                add("老師", f"{t['name']} 老師", f"{b[t['building']]['name']} {t['floor']} 樓 {t['office']}", t["building"], t["name"])
    return found


# ---------- 老師辦公室與目前狀態 ----------

# 【功能：老師辦公室與目前狀態】用現在時間比對老師課表與可以找老師的時間：上課中 / 可以找老師 / 沒有課 / 非上班時間
def teacher_status(t, schedule, now):
    wd = now.isoweekday()
    p = period_at(now)
    classes = sorted([s for s in schedule if s["teacher"] == t["name"] and s["weekday"] == wd],
                     key=lambda s: s["period_start"])
    hm = now.strftime("%H:%M")
    if p:
        cur = next((s for s in classes if s["period_start"] <= p <= s["period_end"]), None)
        if cur:
            return {"state": "上課中", "detail": f"{cur['course_name']} @ {cur['classroom']}，{PERIODS[cur['period_end']][1]} 下課"}
    for oh in t["office_hours"]:
        if oh["weekday"] == wd and oh["start"] <= hm <= oh["end"]:
            return {"state": "可以找老師", "detail": f"在 {t['office'] or '辦公室'}，到 {oh['end']}"}
    nxt = next((s for s in classes if PERIODS[s["period_start"]][0] > hm), None)
    if wd > 5 or hm > "18:00" or hm < "08:00":
        return {"state": "非上班時間", "detail": "可以先寄信預約"}
    if nxt:
        return {"state": "沒有課", "detail": f"下一堂 {PERIODS[nxt['period_start']][0]} {nxt['course_name']} @ {nxt['classroom']}"}
    return {"state": "沒有課", "detail": "今天已沒有課，可能在辦公室"}


@bp.route("/api/campus/teachers", methods=["GET"])
def teachers():
    now = parse_now()
    schedule = load_schedule()
    b = {x["code"]: x["name"] for x in CAMPUS_BUILDINGS}
    result = []
    for t in published_teachers(schedule):
        timetable = sorted(({"weekday": s["weekday"], "period_start": s["period_start"], "period_end": s["period_end"],
                             "course_name": s["course_name"], "classroom": s["classroom"],
                             "class_name": s.get("class_name") or "重補修"}
                            for s in schedule if s["teacher"] == t["name"]),
                           key=lambda s: (s["weekday"], s["period_start"]))
        result.append({**t, "building_name": b.get(t["building"], ""), "status": teacher_status(t, schedule, now),
                       "timetable": timetable})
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
    for r in ROOMS:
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
    room = next((r for r in ROOMS if r["room_id"] == data.get("room_id")), None)
    if not room:
        return error("找不到教室", 404)
    if not room["rentable"]:
        return error(f"這間教室不開放線上借用，請洽 {room['managed_by']}（{room['apply_at']}）")
    try:
        day = datetime.strptime(str(data.get("date", "")), "%Y-%m-%d").date()
        ps, pe = int(data.get("period_start")), int(data.get("period_end", data.get("period_start")))
        people = int(data.get("people") or 1)
    except (TypeError, ValueError):
        return error("請選擇日期與節次，人數請填數字")
    if day < date.today():
        return error("不能借過去的日期")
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
    if request.args.get("scope") == "all" and u["role"] == "教職員":
        from .admin_cases import is_dorm_staff
        if is_dorm_staff(u):
            return error("住宿管理帳號不能查看全校教室借用", 403)
    if request.args.get("scope") == "all" and u["role"] in ("管理員", "系統管理員", "教職員"):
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
        elif action in ("approve", "reject") and u["role"] in ("管理員", "系統管理員", "教職員"):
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
@require("管理員", "教職員")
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
@require("管理員", "教職員")
def locker_paid(locker_id):
    with store.lock:
        lk = next((x for x in lockers() if x["locker_id"] == locker_id), None)
        if not lk or lk["status"] != "保留中":
            return error("這一格不是保留中", 404)
        before = {"locker_id": locker_id, "holder": lk.get("holder_key"), "status": lk["status"]}
        db.update_locker(locker_id, {"status": "已租用", "reserved_at": None})
    deps.write_audit_log("lockers", locker_id, "修改", before=before, after={**before, "status": "已租用"})
    return ok(message=f"{locker_id} 已完成繳費")

