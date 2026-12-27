"""獎助學金示範資料：app.py 離線示範模式與 seed_data.py 匯入 MySQL 共用同一份"""

# GPA、操行、身分別屬敏感個資，不放進 DEMO_STUDENTS (其他 API 會整筆回傳學生資料)，只在獎助學金比對中使用
DEMO_SCHOLARSHIP_PROFILES = {
    "S112001": {"grade_level": 4, "gpa": 3.35, "conduct_score": 86, "identity_type": "中低收入戶"},
    "S112002": {"grade_level": 4, "gpa": 3.62, "conduct_score": 88, "identity_type": None},
    "S112003": {"grade_level": 4, "gpa": 3.1, "conduct_score": 85, "identity_type": "原住民"},
    "S112004": {"grade_level": 4, "gpa": 3.85, "conduct_score": 90, "identity_type": None},
    "S112005": {"grade_level": 4, "gpa": 3.2, "conduct_score": 86, "identity_type": "低收入戶"}
}

# 網址取自學校官網「學生專區」(2026-09-24 查核)
SA_SCHOLARSHIP_NEWS = "https://sa.ukn.edu.tw/p/412-1003-4377.php?Lang=zh-tw"   # 學務處獎助學金訊息
REMIT_APPLY = "https://ec2.ukn.edu.tw/WebRemit/login.aspx"                      # 學雜費減免暨弱勢助學金申請
# 12/27 官網辦法 (試算表「獎助學金」分頁的連結，db_migrations/0050～0052)
ACADEMIC_RULES = "https://ukn05.ukn.edu.tw/var/file/3/1003/img/230284974.docx"   # 學業成績優良獎學金獎勵作業要點
CONDUCT_RULES = "https://ukn05.ukn.edu.tw/var/file/3/1003/img/615294833.docx"    # 操行成績優良獎學金頒發作業要點 (專科部)
IM_CONTEST_RULES = "https://ukn05.ukn.edu.tw/var/file/3/1003/img/1391/653212101.pdf"  # 資管科專題競賽獎學金獎勵要點

# 示範資料 (與 seed_data.py 一致)。apply_url 為 None 代表沒有線上申請系統，依公告方式申請
DEMO_SCHOLARSHIPS = [
    {"id": 1, "name": "學業成績優良獎學金", "provider": "校內", "amount": 3000, "deadline": "2027-03-26",
     "apply_url": None, "announcement_url": ACADEMIC_RULES,
     "description": "當學年度上、下學期學業成績平均分數前三至五名（班級 51 人以上 5 名、41～50 人 4 名、41 人以下 3 名），且學年度上、下學期操行成績平均 80 分以上、所修科目均及格：第 1 名 3,000 元、第 2 名 2,000 元、第 3 名 1,000 元、第 4 名 800 元、第 5 名 500 元為上限。",
     "min_grade": None, "max_grade": None, "departments": None,
     "min_conduct": None, "identity_required": None, "no_fail_required": 0,
     "min_year_conduct": 80, "year_all_pass": 1, "academic_note": "班上學業平均前 3～5 名（依班級人數），排名請以學校公告為準"},
    {"id": 2, "name": "清寒助學金", "provider": "校內", "amount": 10000, "deadline": "2027-03-26",
     "apply_url": REMIT_APPLY, "announcement_url": SA_SCHOLARSHIP_NEWS,
     "description": "前一學期學業平均 60 分以上、家庭年所得 70 萬元以下、本學期未領取其他政府助學金。", "min_grade": None, "max_grade": None, "departments": None,
     "min_conduct": None, "identity_required": None, "no_fail_required": 0,
     "min_avg": 60, "self_check_items": "家庭年所得 70 萬元以下｜本學期未領取其他政府助學金", "self_check_private": 1},
    {"id": 3, "name": "原住民族學生獎助學金", "provider": "校外", "amount": 15000, "deadline": "2027-04-10",
     "apply_url": None, "announcement_url": SA_SCHOLARSHIP_NEWS,
     "description": "原住民族委員會補助原住民族學生就學。", "min_grade": None, "max_grade": None, "departments": None,
     "min_conduct": None, "identity_required": "原住民", "no_fail_required": 0},
    {"id": 4, "name": "身心障礙學生獎助學金", "provider": "校外", "amount": 12000, "deadline": "2027-04-25",
     "apply_url": None, "announcement_url": SA_SCHOLARSHIP_NEWS,
     "description": "教育部補助持有身心障礙證明之學生。", "min_grade": None, "max_grade": None, "departments": None,
     "min_conduct": None, "identity_required": "身心障礙", "no_fail_required": 0},
    {"id": 5, "name": "資管科專題競賽獎學金", "provider": "校內", "amount": 900, "deadline": "2027-03-15",
     "apply_url": None, "announcement_url": IM_CONTEST_RULES,
     "description": "資管科在學學生參加本科指導辦理之「資管科專題競賽」並獲優勝的隊伍：軟體開發組、軟體應用組各頒第一名 900 元、第二名 800 元、第三名 600 元、佳作 300 元，依資管科公告由得獎學生領取。",
     "min_grade": None, "max_grade": None, "departments": "CS",
     "min_conduct": None, "identity_required": None, "no_fail_required": 0,
     "self_check_items": "參加資管科專題競賽並獲優勝（第一～三名或佳作）"},
    {"id": 6, "name": "產學合作企業獎學金", "provider": "校外", "amount": 20000, "deadline": "2027-03-10",
     "apply_url": None, "announcement_url": SA_SCHOLARSHIP_NEWS,
     "description": "產學合作企業提供資訊管理科學生申請，錄取者可優先參加企業實習。", "min_grade": None, "max_grade": None, "departments": "CS",
     "min_conduct": None, "identity_required": None, "no_fail_required": 0, "academic_note": "條件依承辦單位公告"},
    {"id": 7, "name": "弱勢學生助學金", "provider": "校外", "amount": 8000, "deadline": "2027-03-30",
     "apply_url": REMIT_APPLY, "announcement_url": SA_SCHOLARSHIP_NEWS,
     "description": "教育部大專校院弱勢學生助學計畫，符合任一身分即可申請。", "min_grade": None, "max_grade": None, "departments": None,
     "min_conduct": None, "identity_required": "低收入戶,中低收入戶,原住民,身心障礙", "no_fail_required": 0},
    {"id": 8, "name": "護理科實習獎學金", "provider": "校內", "amount": 5000, "deadline": "2027-03-20",
     "apply_url": None, "announcement_url": SA_SCHOLARSHIP_NEWS,
     "description": "補助護理科學生臨床實習期間交通與生活支出。", "min_grade": None, "max_grade": None, "departments": "NUR",
     "min_conduct": None, "identity_required": None, "no_fail_required": 0, "academic_note": "條件依承辦單位公告"},
    {"id": 9, "name": "學海飛颺（出國研修）", "provider": "校外", "amount": 50000, "deadline": "2027-02-23",
     "apply_url": None, "announcement_url": SA_SCHOLARSHIP_NEWS,
     "description": "教育部補助學生赴國外研修一學期。", "min_grade": 2, "max_grade": 5, "departments": None,
     "min_conduct": None, "identity_required": None, "no_fail_required": 0,
     "academic_note": "學業標準依承辦單位公告"},
    {"id": 10, "name": "操行成績優良獎學金", "provider": "校內", "amount": 3000, "deadline": "2027-05-10",
     "apply_url": None, "announcement_url": CONDUCT_RULES,
     "description": "當學年度上、下學期各班操行成績前三至五名（班級 51 人以上 5 名、41～50 人 4 名、41 人以下 3 名），頒發獎狀及獎學金：第 1 名 3,000 元、第 2 名 2,000 元、第 3 名 1,000 元、第 4 名 800 元、第 5 名 500 元為上限。",
     "min_grade": None, "max_grade": None, "departments": None,
     "min_conduct": None, "identity_required": None, "no_fail_required": 0,
     "academic_note": "各班操行成績前 3～5 名（依班級人數），排名請以學校公告為準"},
    {"id": 11, "name": "康寧關懷助學金（示範）", "provider": "校內", "amount": 5000, "deadline": None,
     "apply_url": None, "announcement_url": None,
     "description": "示範資料：校內急難與經濟關懷助學金，長期受理、隨時可以線上申請。上傳低收入戶或中低收入戶證明 → 學務處審核 → 核定後發給電子章核定通知。",
     "min_grade": None, "max_grade": None, "departments": None,
     "min_conduct": None, "identity_required": "低收入戶,中低收入戶", "no_fail_required": 0}
]

# 12/27 (db_migrations/0049)：條件照學校寫法 (百分制學業平均、修習學分、記過處分、學生自己勾選的條件)，不再用示範 GPA
SCHOLARSHIP_CRITERIA_DEFAULTS = {"min_avg": None, "min_credits": None, "no_demerit_required": 0,
                                 "self_check_items": None, "self_check_private": 0, "academic_note": None,
                                 "min_year_conduct": None, "year_all_pass": 0}  # 學年操行平均、學年全部及格 (0054)
for _s in DEMO_SCHOLARSHIPS:
    for _k, _v in SCHOLARSHIP_CRITERIA_DEFAULTS.items():
        _s.setdefault(_k, _v)
