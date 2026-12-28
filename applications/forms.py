"""
申辦表單範本：同一份定義同時產生
- 可列印 / 下載 Word 的空白表單與「填寫範例」(/forms/<code>)
- 線上申請要填的欄位 (欄位 example 也當成輸入框的提示)
- 線上申請的簽核關卡 (signers 依序簽核，最後一位核准即完成)

signers 的 role：老師 = 導師班老師可簽 (教職員/管理員也可代為處理)；教職員 = 處室承辦人
"""

# 每張表單都有的申請人基本資料 (線上申請時由登入帳號自動帶入，電話由學生填)
COMMON_FIELDS = [
    {"key": "student_id", "label": "學號", "example": "S112001", "auto": True},
    {"key": "full_name", "label": "姓名", "example": "王小明", "auto": True},
    {"key": "class_name", "label": "班級", "example": "資管四忠", "auto": True},
    {"key": "phone", "label": "聯絡電話", "example": "0912-345-678", "tip": "填自己的手機，處室有問題才找得到你"},
]

SUBMIT_STAGE = {"name": "線上送出", "icon": "📤", "role": "學生"}
DONE_STAGE = {"name": "完成", "icon": "✅", "role": None}

FORMS = {
    "course_withdraw_form": {
        "title": "學生課程停修申請單",
        "office": "教務處課務組",
        "intro": "依 115 學年度行事曆「受理棄選」期間辦理（115-1：11/16～12/4；115-2：4/26～5/14），五專前三年除外。每學期以 2 科為限，停修後學分不得低於該學期最低應修學分；須經任課教師、導師與科主任簽章。",
        "fields": [
            {"key": "semester", "label": "學年度 / 學期", "example": "115 學年度第 1 學期"},
            {"key": "course_code", "label": "停修科目代碼", "example": "CS201", "tip": "代碼在選課清單或課表最左欄"},
            {"key": "course_name", "label": "停修科目名稱", "example": "資料結構"},
            {"key": "credits", "label": "學分數", "example": "3"},
            {"key": "teacher", "label": "任課教師", "example": "林志明 老師"},
            {"key": "reason", "label": "停修原因", "example": "期中考後評估跟不上進度，擬於下學期重新修習，以免影響本學期其他科目。",
             "long": True, "tip": "寫具體原因與之後的修課計畫，空泛的原因 (例如「不想上」) 會被退件"},
        ],
        "signers": [
            {"name": "任課教師簽核", "icon": "👨‍🏫", "role": "老師"},
            {"name": "導師簽核", "icon": "🧑‍🏫", "role": "老師"},
            {"name": "科主任簽核", "icon": "🏫", "role": "老師"},
            {"name": "課務組核備", "icon": "🏢", "role": "行政人員"},
        ],
        "attachments": ["歷年成績單正本 1 份"],
        "notes": ["停修科目成績欄註記「停修」，不列入學期成績計算。", "已停修之科目不得申請撤回停修。"],
    },
    "leave_application_form": {
        "title": "學生請假單",
        "office": "學務處生活輔導組",
        "intro": "依《學生請假辦法》（生輔-07）：事假要事先請；突發或不可抗拒的情況，事後 5 日內（含假日）補請，夜間學生（含在職專班）7 日內。病假請附就醫證明或診斷書。請假天數較多時會多經過幾關核准，送出前會顯示。",
        "fields": [
            {"key": "leave_type", "label": "假別", "example": "病假", "tip": "病假、事假、公假、喪假、生理假擇一"},
            {"key": "dates", "label": "請假日期", "example": "2026-10-20 至 2026-10-21"},
            {"key": "periods", "label": "節次", "example": "第 1-4 節", "tip": "整天就寫「全天」"},
            {"key": "reason", "label": "事由", "example": "發燒 38.5 度，至診所就醫並在家休養。", "long": True},
            {"key": "proof", "label": "證明文件", "example": "診所就醫證明 1 張"},
        ],
        "signers": [
            {"name": "導師簽核", "icon": "🧑‍🏫", "role": "老師"},
            {"name": "生輔組登錄", "icon": "🏢", "role": "行政人員"},
        ],
        "attachments": ["健保特約就醫證明或就診收據影本"],
        "notes": ["逾期未請假者以曠課論。", "也可直接在首頁「線上請假」送出假單。"],
    },
    "english_waiver_form": {
        "title": "通識外語證照免修 / 學分抵免申請書",
        "office": "教務處註冊組",
        # 12/24：「證照學分抵免提醒」的「申請抵免」也用這張 (不另做一張)；簽核改成 導師 → 科主任 → 教務處
        "intro": "依《抵免學分辦法》（教務處 1-05）：行事曆上學分抵免申請於開學日截止（115-2：2/22）。線上送出後依序由導師、科主任、教務處註冊組簽核；外語檢定成績單正本請攜到通識教育中心查驗後歸還。",
        "fields": [
            {"key": "exam_name", "label": "檢定名稱", "example": "TOEIC 多益測驗", "tip": "全民英檢請寫級數，例如「全民英檢中級」"},
            {"key": "score", "label": "成績 / 級數", "example": "650 分"},
            {"key": "exam_date", "label": "測驗日期", "example": "2026-06-14"},
            {"key": "course_name", "label": "申請抵免科目", "example": "英文 (一)  EN101  2 學分"},
        ],
        "signers": [
            {"name": "導師簽核", "icon": "🧑‍🏫", "role": "老師"},
            {"name": "科主任簽核", "icon": "🏫", "role": "老師"},
            {"name": "教務處註冊組審核", "icon": "🏢", "role": "行政人員"},
        ],
        "attachments": ["檢定成績單正本 (通識教育中心查驗後歸還)", "檢定成績單影本 1 份"],
        "notes": ["檢定成績須為 2 年內有效。", "同一張成績單僅能抵免一次。"],
    },
    # 12/24 官網學生專區：停車證申請接在既有的「115-1 汽機車停車線上申請 (新／舊會員)」(申辦項目 162、163，更新檔 0033)，
    # 原本的 Google 表單連結留在 system_url；收費與規定依總務處官網 (https://ga.ukn.edu.tw/p/450-1022-3806,c1.php)
    "parking_permit_form": {
        "title": "汽機車停車證申請",
        "office": "總務處事務組",
        "intro": "依總務處公告：有駕照的學生可申請機車停車證，日間部學生不能申請汽車。線上送出後依序由導師確認、總務處事務組審核，核准後依通知繳清潔費 (學生機車每學期 200 元) 並領取停車證。",
        "fields": [
            {"key": "semester", "label": "申請學期", "example": "115 學年度第 2 學期"},
            {"key": "vehicle_type", "label": "車種", "example": "機車", "tip": "填「機車」或「汽車」；日間部學生只能申請機車"},
            {"key": "plate", "label": "車牌號碼", "example": "ABC-1234", "tip": "英文字母與數字，中間用 - 隔開"},
            {"key": "owner", "label": "行照車主姓名", "example": "王小明"},
            {"key": "owner_relation", "label": "與車主關係", "example": "本人", "tip": "例：本人、父、母"},
            {"key": "member_type", "label": "新／舊會員", "example": "新會員", "tip": "上學期已有停車證的填「舊會員」"},
        ],
        "signers": [
            {"name": "導師確認", "icon": "🧑‍🏫", "role": "老師"},
            {"name": "總務處事務組審核", "icon": "🏢", "role": "行政人員"},
        ],
        "attachments": ["駕照影本 (正反面)", "行照影本"],
        "notes": ["違規停放 B3 停車場每次另收清潔費 100 元。", "車牌或車輛異動請填「汽機車停車申請異動單」。"],
        "validate": "parking",
    },
    "graduation_audit_form": {
        "title": "畢業學分資格預審表",
        "office": "教務處註冊組",
        "intro": "依《畢業門檻實施辦法》（教務處 1-06）；請先登入畢業審查系統核對學分，受理時間依註冊組公告。",
        "fields": [
            {"key": "total_credits", "label": "已修及格總學分", "example": "196 學分", "tip": "看首頁「畢業門檻」就有"},
            {"key": "required_credits", "label": "專業必修學分", "example": "120 學分"},
            {"key": "elective_credits", "label": "專業選修學分", "example": "48 學分"},
            {"key": "general_credits", "label": "通識學分", "example": "28 學分"},
            {"key": "english", "label": "英文畢業門檻", "example": "已通過 (TOEIC 650 分)"},
            {"key": "project", "label": "畢業專題", "example": "已通過 (題目：校園服務平台)"},
        ],
        "signers": [
            {"name": "導師初審", "icon": "🧑‍🏫", "role": "老師"},
            {"name": "科主任簽核", "icon": "🏫", "role": "老師"},
            {"name": "註冊組決審", "icon": "🏢", "role": "行政人員"},
        ],
        "attachments": ["歷年成績單正本", "外語檢定通過證明影本"],
        "notes": ["學分不足者請於下學期補修，預審結果不代表已准予畢業。"],
    },
    "certificate_reward_form": {
        "title": "專業證照 / 競賽獲獎獎勵金申請表",
        "office": "研究發展處",
        "intro": "依《學生專業證照獎勵實施要點》（研發處）：每學期第 1-5 週受理，先送所屬科系初審，再由研發處審核；同一張證照僅能申請一次。",
        "fields": [
            {"key": "cert_name", "label": "證照 / 競賽名稱", "example": "網頁設計乙級技術士"},
            {"key": "cert_no", "label": "證書字號", "example": "113-012345"},
            {"key": "issuer", "label": "發證單位", "example": "勞動部勞動力發展署"},
            {"key": "issued_date", "label": "取得日期", "example": "2026-07-20"},
            {"key": "advisor", "label": "指導老師 (選填)", "example": "陳雅婷 老師", "optional": True},
            {"key": "account", "label": "郵局帳號", "example": "0001234-0567890", "tip": "須為申請人本人帳戶"},
        ],
        "signers": [
            {"name": "導師確認", "icon": "🧑‍🏫", "role": "老師"},
            {"name": "研發處審核", "icon": "🏢", "role": "行政人員"},
            {"name": "出納撥款", "icon": "💰", "role": "行政人員"},
        ],
        "attachments": ["證書正反面影本", "郵局存摺封面影本", "印領清冊 (親筆簽名)"],
        "notes": ["獎勵金額依「學生取得專業證照獎勵辦法」核定。"],
    },
    "low_income_waiver_form": {
        "title": "低收入戶學雜費減免暨免住宿申請書",
        "office": "學務處課外活動組",
        "intro": "依康寧大學《學雜費減免暨弱勢助學金》規定：每學期皆須重新申請，線上填報並檢附有效期限內低收入戶證明書及三個月內新式戶口名簿（含詳細記事）或全戶戶籍謄本；審查通過後請更換減免後繳費單再行繳費或辦理就學貸款。",
        "fields": [
            {"key": "semester", "label": "申請學年度 / 學期", "example": "115 學年度第 1 學期"},
            {"key": "waiver_category", "label": "減免身分別", "example": "低收入戶學生（全額減免學雜費）"},
            {"key": "cert_issuer", "label": "低收入戶證明核發機關", "example": "臺北市內湖區公所", "tip": "請填證明書上之鄉鎮市區公所或縣市政府社會局名稱"},
            {"key": "cert_no", "label": "證明書字號", "example": "北市內社字第 1150012345 號"},
            {"key": "cert_valid_until", "label": "證明書有效期限", "example": "2026-12-31"},
            {"key": "dorm_waiver", "label": "是否同時申請校內免住宿費", "example": "是（併同檢附免住宿切結書）"},
            {"key": "guardian_name", "label": "法定代理人 / 家長姓名", "example": "王大明"},
            {"key": "guardian_relation", "label": "與申請人關係", "example": "父親"},
            {"key": "guardian_phone", "label": "家長聯絡電話", "example": "0911-222-333"},
            {"key": "no_duplicate_aid", "label": "未重複請領切結", "example": "已確認未重複請領行政院學雜費減免或其他政府公費補助"},
            {"key": "note", "label": "補充說明", "example": "如有校內住宿床位或家庭特殊狀況可在此補充。", "long": True, "optional": True},
        ],
        "signers": [
            {"name": "導師初審確認", "icon": "🧑‍🏫", "role": "老師"},
            {"name": "課外活動組資格審查", "icon": "🏢", "role": "行政人員"},
            {"name": "出納組換發減免繳費單", "icon": "💰", "role": "行政人員"},
        ],
        "attachments": [
            "有效期限內低收入戶證明書（須載明學生本人姓名及身分證字號）",
            "三個月內新式戶口名簿（含詳細記事）或全戶戶籍謄本",
            "低收入戶學生免住宿費申請切結書（申請校內免住宿者檢附）",
        ],
        "notes": [
            "學雜費減免與行政院減免學雜費方案、弱勢學生助學計畫或其他政府公費補助僅能擇一申請，不得重複請領。",
            "依教育部規定家庭年所得總額不得超過新臺幣 220 萬元（經財稅勾稽不符者將取消減免資格）。",
            "核准完成後請務必更換減免後繳費單再行繳費或辦理就學貸款，每學期皆須重新提出申請。",
        ],
    },
    # 就學貸款：先到銀行對保，再把「對保單 (學校存執聯)」與「撥款通知書」上傳給學校沖銷學雜費。
    # 12/22 查證：承辦是學務處課外活動組 (分機 422)；台北富邦線上申請 → 指定分行對保 → 對保單繳回課外組，課外組改繳費單。
    # 會計室只管繳費單。來源：https://ukn05.ukn.edu.tw/p/412-1003-858.php
    "student_loan_form": {
        "title": "就學貸款申請（對保單線上繳交）",
        "office": "學務處課外活動組",
        "phone": "02-2632-1181 分機 422",
        "flow": ["到台北富邦銀行線上申請", "到指定分行對保", "對保單（學校存執聯）繳回學務處課外活動組", "課外組幫你改繳費單"],
        "intro": "流程：到台北富邦銀行線上申請 → 到指定分行對保 → 對保單（學校存執聯）繳回學務處課外活動組，由課外組幫你改繳費單。本系統可以線上填寫本表並上傳對保單與撥款通知書，不用跑一趟。對保單上有身分證字號、地址、帳號，上傳後自動遮蔽，審核只看遮蔽版。",
        "fields": [
            {"key": "semester", "label": "申請學年度 / 學期", "example": "115 學年度第 1 學期"},
            {"key": "loan_bank", "label": "承貸銀行", "example": "臺北富邦銀行"},
            {"key": "loan_amount", "label": "貸款金額（新臺幣元）", "example": "45000", "tip": "與對保單上的金額相同"},
            {"key": "loan_items", "label": "貸款項目", "example": "學雜費、住宿費"},
            {"key": "income_level", "label": "家庭年所得級距", "example": "120 萬元以下（全額補貼利息）"},
            {"key": "guardian_name", "label": "連帶保證人 / 家長姓名", "example": "王大明"},
            {"key": "guardian_relation", "label": "與申請人關係", "example": "父親"},
            {"key": "guardian_phone", "label": "家長聯絡電話", "example": "0911-222-333"},
            {"key": "data_confirm", "label": "資料相符切結", "example": "已確認對保單金額、項目與本表相同"},
            {"key": "note", "label": "補充說明", "example": "如有減免後金額或分次撥款可在此補充。", "long": True, "optional": True},
        ],
        "signers": [
            {"name": "課外活動組審核對保單、改繳費單", "icon": "🏢", "role": "行政人員"},
        ],
        "attachments": [
            "就學貸款對保單（學校存執聯，銀行對保後取得）",
            "撥款通知書（銀行對保時一併取得）",
        ],
        "notes": [
            "承辦：學務處課外活動組（行政大樓 1 樓，分機 422）。會計室只負責繳費單，就學貸款的問題請找課外組。",
            "每學期都要重新對保、重新繳交；已申請學雜費減免的人，貸款金額要用減免後的金額。",
            "家庭年所得 120 萬元以下全額補貼利息、120～148 萬元半額補貼；超過 148 萬元但家中有 2 位以上子女就讀高中以上，也可以申請（不補貼利息）。",
            "對保單、撥款通知書上傳後自動遮蔽身分證字號、地址、帳號；承辦人要看原件須填原因並輸入驗證碼，畫面加浮水印。",
        ],
    },
    # ---------- 資訊管理科 (欄位依科網官方表單：im.ukn.edu.tw 實習專區 c1193、專題專區 c1194) ----------
    # 12/28：專題、實習表單簽核不經過老師，送出直接到下一關 (家長或資管科辦公室)；
    # homeroom_notice → 送出時通知導師班老師「已繳交」，導師可以看內容但不用簽。
    # 「行政人員」= 資管科辦公室 (科助、科主任)。
    "im_intern_parent_consent": {
        "title": "資訊管理科 學生校外實習家長同意書",
        "office": "資訊管理科",
        "homeroom_notice": True,
        "intro": "校外實習前須取得家長同意。學生填好實習單位與期間送出後，家長登入家長帳號在「待我簽核」按同意即完成簽章，不用再把紙本帶回家簽名。",
        "fields": [
            {"key": "company", "label": "實習單位", "example": "百珈國際有限公司"},
            {"key": "period", "label": "實習期間", "example": "116 年 2 月 22 日至 116 年 6 月 25 日"},
            {"key": "guardian_name", "label": "家長姓名", "example": "王大明"},
            {"key": "guardian_phone", "label": "家長聯絡電話", "example": "0911-222-333"},
            {"key": "agree", "label": "實習說明確認", "example": "已了解：與資訊管理相關之專業實務工作、無給薪實習課程、實習期間學校統一投保意外險",
             "tip": "依官方同意書內容，學生與家長都要確認這三點"},
        ],
        "signers": [
            {"name": "家長同意簽章", "icon": "👪", "role": "家長"},
            {"name": "資管科辦公室收件", "icon": "🏢", "role": "行政人員"},
        ],
        "attachments": [],
        "notes": ["實習期間須配合學校實習規定，服從學校指導老師及實習單位指導人員之教導。",
                  "家長帳號要先綁定學生；家長按「退回」時請寫原因，學生可修改後重送。"],
    },
    "im_intern_weekly": {
        "title": "資訊管理科 實習週記",
        "repeatable": True,  # 每週一張，可以同時有好幾張在審
        "office": "資訊管理科",
        "homeroom_notice": True,
        "intro": "每週填一次，送出後直接到資管科辦公室收件 (不用老師簽核，導師會收到已繳交提醒並可查看)；學期末印出併入實習成果報告「柒、實習週記」。",
        "fields": [
            {"key": "company", "label": "實習機構", "example": "百珈國際有限公司"},
            {"key": "week", "label": "第幾週", "example": "3"},
            {"key": "dates", "label": "日期", "example": "116-03-08 ~ 116-03-12"},
            {"key": "work", "label": "本週實習工作內容", "example": "協助維護公司官網商品頁，新增 20 筆商品資料並修正手機版排版。", "long": True},
            {"key": "reflection", "label": "本週實習工作省思", "example": "學到商品資料要先跟業務確認規格，下週會先整理確認清單再上架。",
             "long": True, "tip": "寫對本週實習工作的省思、判斷或建議"},
        ],
        "signers": [
            {"name": "資管科辦公室收件", "icon": "🏢", "role": "行政人員"},
        ],
        "attachments": [],
        "notes": ["送出後不經過老師簽核；導師會收到「已繳交」提醒，可以在申辦審核看內容。"],
    },
    "im_intern_leave": {
        "title": "資訊管理科 學生實習請假單",
        "office": "資訊管理科",
        "homeroom_notice": True,
        "intro": "實習期間請假用 (表單在科網「04.實習手冊」頁)。紙本為三聯單 (實習單位、學生、指導老師各一聯)；線上送出前先請實習機構主管或實習老師核批，送出後直接到資管科辦公室，不用再經過老師簽核。",
        "fields": [
            {"key": "company", "label": "實習機構", "example": "百珈國際有限公司"},
            {"key": "leave_type", "label": "假別", "example": "病假"},
            {"key": "reason", "label": "事由", "example": "發燒就醫，醫囑休息一天。", "long": True},
            {"key": "proof", "label": "證件", "example": "診所就醫證明 1 張", "optional": True},
            {"key": "leave_time", "label": "請假時間", "example": "116-03-10 09 時起至 116-03-10 18 時止，共 1 日 0 時"},
            {"key": "makeup_time", "label": "補實習時間", "example": "116-03-14 09 時起至 116-03-14 18 時止，共 1 日 0 時"},
            {"key": "supervisor", "label": "實習機構主管或實習老師 (已口頭／書面核批)", "example": "陳經理"},
        ],
        "signers": [
            {"name": "資管科辦公室存查", "icon": "🏢", "role": "行政人員"},
        ],
        "attachments": ["證明文件 (病假附就醫證明)"],
        "notes": ["依實習紀錄本評分：事假每小時扣 0.2 分、一般病假 0.1 分、住院病假 0.03 分、遲到早退每次 0.2 分；曠職實習成績一律不及格。"],
    },
    "im_project_review_reply": {
        "title": "資訊管理科 專題審查意見回覆表",
        "office": "資訊管理科",
        "homeroom_notice": True,
        "intro": "專題審查後，針對評審意見逐條說明修改內容；線上送出後直接到專題召集人評審，不用再經過老師簽核。",
        "fields": [
            {"key": "project", "label": "專題名稱", "example": "校園失物招領 LINE Bot"},
            {"key": "group", "label": "組別", "example": "資訊軟體開發組", "tip": "資訊軟體開發組或商務網站經營組"},
            {"key": "members", "label": "小組成員 (班級、學號、姓名)", "example": "資管五忠 111534121 陳奕臻；資管五忠 111534130 ○○○", "long": True},
            {"key": "advisor", "label": "指導老師", "example": "彭賓鈺 老師"},
            {"key": "comments", "label": "評審意見", "example": "1. 系統架構圖不清楚。2. 缺少測試結果。", "long": True},
            {"key": "changes", "label": "修改說明 (不得少於 300 字)", "example": "1. 已重畫系統架構圖，補上資料流向……", "long": True},
        ],
        "signers": [
            {"name": "專題召集人評審結果", "icon": "🏫", "role": "行政人員"},
        ],
        "attachments": ["修改說明附件 (如修正後的圖表)"],
        "notes": ["修改說明官方規定不得少於 300 字。"],
    },
    "im_project_license": {
        "title": "資訊管理科 專題成果報告利用授權書",
        "office": "資訊管理科",
        "homeroom_notice": True,
        "intro": "授權資管科為教學、評鑑、學術研究等目的收錄與公開專題成果；線上送出後直接到資管科辦公室收件，不用再經過老師簽核。",
        "fields": [
            {"key": "project", "label": "專題名稱", "example": "校園失物招領 LINE Bot"},
            {"key": "authors", "label": "作者 (全部組員)", "example": "陳奕臻、王小明、林小華"},
            {"key": "advisor", "label": "指導老師", "example": "彭賓鈺 老師"},
            {"key": "consent", "label": "授權選擇", "example": "同意",
             "tip": "同意或不同意將專題成果報告、問卷、資料檔、程式等收錄於資管科網路公開傳播"},
        ],
        "signers": [
            {"name": "資管科辦公室收件", "icon": "🏢", "role": "行政人員"},
        ],
        "attachments": [],
        "notes": ["依本授權之發行權為非專屬性，收錄、重製、發行及學術研究利用均為無償。"],
    },
    "im_project_change": {
        "title": "資訊管理科 專題更換申請單",
        "office": "資訊管理科",
        "homeroom_notice": True,
        "intro": "官方表單分四種：指導老師變更、專題題目變更、組員異動 (新增)、組員異動 (退組)，填一種即可；送出後直接由資管科主任核定，不用再經過老師簽核。",
        "fields": [
            {"key": "change_type", "label": "變更類別", "example": "專題題目變更", "tip": "指導老師變更／專題題目變更／組員新增／組員退組 擇一"},
            {"key": "project", "label": "專題題目 (原)", "example": "校園失物招領 LINE Bot"},
            {"key": "new_value", "label": "變更後內容", "example": "新題目：校園失物招領與認領 LINE Bot",
             "tip": "換老師寫新指導老師；換題目寫新題目；新增或退組寫組員學號姓名"},
            {"key": "members", "label": "組員", "example": "陳奕臻、王小明、林小華"},
            {"key": "reason", "label": "變更原因", "example": "原題目與學長姐專題重複，經指導老師建議調整範圍。", "long": True},
        ],
        "signers": [
            {"name": "資管科主任核定", "icon": "🏫", "role": "行政人員"},
        ],
        "attachments": [],
        "notes": ["指導老師變更時，紙本需原、新指導老師都簽名；線上版不經過老師簽核，直接送科主任。"],
    },
    "im_project_borrow": {
        "title": "資訊管理科 專題借閱申請單",
        "office": "資訊管理科",
        "homeroom_notice": True,
        "intro": "借閱歷屆專題成果報告參考。線上送出後直接到資管科辦公室登記，不用老師簽名，就可以到科辦借書。",
        "fields": [
            {"key": "books", "label": "借閱專題 (學年度、類別、題目、指導老師)", "example": "113 學年度 資訊軟體開發組 智慧停車場管理系統 謝樹明 老師", "long": True,
             "tip": "每組最多 2 冊，寫兩行"},
            {"key": "borrow_date", "label": "借用日期", "example": "2026-12-20"},
            {"key": "members", "label": "全組組員 (學號、姓名)", "example": "111534121 陳奕臻；111534130 ○○○", "long": True},
        ],
        "signers": [
            {"name": "資管科辦公室借出登記", "icon": "🏢", "role": "行政人員"},
        ],
        "attachments": [],
        "notes": ["每組限借至多 2 冊；借期 14 天 (含假日)。", "遺失者依重大校規處理；逾期者取消本學期借閱資格。"],
    },
    "upload": {
        "title": "自行上傳申請表",
        "office": "各承辦單位",
        "intro": "自行上傳填妥之各項紙本掃描申請表或相關佐證附件。",
        "fields": [
            {"key": "file_url", "label": "檔案連結", "example": "/uploads/application_20261118_sample.pdf", "optional": True},
            {"key": "file_name", "label": "檔案名稱", "example": "申請表.pdf", "optional": True},
            {"key": "description", "label": "申請說明", "example": "已填妥申請表件並檢附相關佐證，敬請惠予審核。", "long": True, "optional": True},
        ],
        "signers": [
            {"name": "承辦審核", "icon": "🏢", "role": "行政人員"},
        ],
        "attachments": ["自行上傳之申請表及相關附件"],
        "notes": ["請確認上傳之 PDF 或圖檔清晰且簽章齊備。"],
    },
}

# 範本以外的申辦項目 (後台自行新增的) 用這份通用欄位
GENERIC_FIELDS = [
    {"key": "reason", "label": "申請事項與原因", "example": "因○○需要，申請辦理本項業務。", "long": True},
]


def form_code_from_url(url):
    """/forms/course_withdraw_form.pdf → course_withdraw_form；不是本站範本回傳 None"""
    name = str(url or "").rstrip("/").rsplit("/", 1)[-1]
    for ext in (".pdf", ".doc", ".docx"):
        if name.endswith(ext):
            name = name[: -len(ext)]
    return name if name in FORMS else None


# ---------- 申辦清單只顯示哪個單位 ----------
# 12/16 起申請與表單以資訊管理科為主：前台申辦清單、表單下載只列這個單位 (其他處室的資料仍在資料庫，智慧搜尋照常找得到)。
# 設成空字串 (環境變數 FORM_SCOPE_DEPT=) 就恢復顯示全部處室。
import os as _os
import re

FORM_SCOPE_DEPT = (_os.getenv("FORM_SCOPE_DEPT") or "資訊管理科")


# 不是資管科、但全校學生都會用到的線上表單，也列在前台清單 (12/24：停車證申請)
ALWAYS_IN_SCOPE_FORMS = {"parking_permit_form"}


def in_form_scope(item):
    """這筆申辦項目要不要出現在前台清單 (0 號「自行上傳申請表」一律保留)"""
    if not FORM_SCOPE_DEPT or str(item.get("item_id", "")) == "0":
        return True
    if form_code_from_url(item.get("form_download_url")) in ALWAYS_IN_SCOPE_FORMS:
        return True
    return FORM_SCOPE_DEPT in str(item.get("category_name") or "")


def validate_fields(tpl, fields):
    """個別表單的欄位格式檢查；沒問題回傳 None，否則回傳錯誤訊息"""
    import re
    if tpl.get("validate") == "parking":
        if fields.get("vehicle_type") not in ("機車", "汽車"):
            return "車種請填「機車」或「汽車」"
        plate = str(fields.get("plate") or "").upper().replace(" ", "")
        if not re.fullmatch(r"[A-Z0-9]{2,4}-[A-Z0-9]{2,4}", plate):
            return "車牌號碼格式不對，例：ABC-1234"
        fields["plate"] = plate
        if fields.get("member_type") not in ("新會員", "舊會員"):
            return "新／舊會員請填「新會員」或「舊會員」"
    return None


# 資管科科網 17 張表單 (名稱去掉前面的 01. 02.) → 線上怎麼辦
#   form       用本檔的線上表單逐關簽核
#   projects   已經做在「專題審查」「實習志願與履歷」(im_projects)：分組、初審、期中、期末、志願序、履歷
#   reference  格式範本或說明文件，下載照著做，不用送審
IM_ONLINE = {
    "學生實習志願序": ("projects", "實習志願序 (最多 5 個)"),
    "學生實習履歷": ("projects", "履歷上傳 (個資自動遮蔽)"),
    "實習成果封面及側標": ("reference", "實習成果報告封面、書背格式"),
    "實習手冊": ("form", "im_intern_leave"),
    "實習申請表填寫說明": ("reference", "實習申請表、履歷、自傳的填寫說明"),
    "實習家長同意書": ("form", "im_intern_parent_consent"),
    "實習記錄本": ("reference", "實習單位評分用，實習結束交回"),
    "實習週記": ("form", "im_intern_weekly"),
    "專題指導申請單": ("projects", "送分組名單、選指導老師"),
    "專題初審申請單": ("projects", "題目初審"),
    "期中進度審查申請表": ("projects", "期中審查 (PPT＋Word)"),
    "專題審查申請單": ("projects", "期末審查 (報告、簡報、海報、程式、授權書)"),
    "專題審查意見回覆表": ("form", "im_project_review_reply"),
    "專題成果報告封面及書背格式": ("reference", "專題成果報告封面、書背格式"),
    "專題著作授權書": ("form", "im_project_license"),
    "專題更換申請單": ("form", "im_project_change"),
    "專題借閱申請書": ("form", "im_project_borrow"),
}


def _im_key(name):
    return str(name or "").split(".", 1)[-1].strip() if str(name or "")[:2].isdigit() else str(name or "").strip()


def display_name(name):
    """畫面上顯示的名稱：拿掉科網編號「01.」(資料庫保留原名，排序照編號)"""
    return re.sub(r"^\s*\d+\s*[.．、]\s*", "", str(name or ""))


def online_mode(item):
    """前台按鈕用：{"mode": "form"/"projects"/"reference", "label": …}；不是資管科這 17 張回傳 None (照舊用通用線上申請)"""
    if "資訊管理" not in str(item.get("category_name") or ""):
        return None
    hit = IM_ONLINE.get(_im_key(item.get("business_name")))
    if not hit:
        return None
    mode, value = hit
    # 科網分「實習」「專題」兩組 (期中進度審查申請表名稱裡沒有「專題」，所以用「實習」判斷)
    group = "實習" if "實習" in _im_key(item.get("business_name")) else "專題"
    if mode == "form":
        return {"mode": "form", "code": value, "label": FORMS[value]["title"], "group": group}
    return {"mode": mode, "label": value, "group": group}


def template_for_item(item):
    """申辦項目 (checklist_items 一列) 對應的表單範本；沒有對應範本時以處室名稱產生通用版"""
    if str(item.get("item_id", "")) == "0" or item.get("form_download_url") == "#upload":
        return "upload", FORMS["upload"]
    code = form_code_from_url(item.get("form_download_url"))
    if code:
        return code, FORMS[code]
    im = online_mode(item)
    if im and im["mode"] == "form":
        return im["code"], FORMS[im["code"]]
    office = item.get("category_name") or "承辦單位"
    return None, {
        "title": item.get("business_name") or "申請表",
        "office": office,
        "intro": "",
        "fields": GENERIC_FIELDS,
        "signers": [{"name": f"{office}審核", "icon": "🏢", "role": "行政人員"}],
        "attachments": [],
        "notes": [],
    }


def stages_for(template):
    """線上申請的完整關卡：送出 → 各簽核 → 完成"""
    return [SUBMIT_STAGE, *template["signers"], DONE_STAGE]


# 12/28：範例裡的日期與學期跟著今天走 (範例是 2026-10-21、115 學年度第 1 學期時寫的)。
# 顯示時日期依「跟那天差幾天」平移、學期依「跟那學期差幾學期」換算，範例永遠看起來是最近的，不會出現已經過去很久的日期。
# 正式公告的申請期限、校曆不在這裡，不會被改。
from datetime import date as _date, timedelta as _timedelta

EXAMPLE_WRITTEN_ON = _date(2026, 10, 21)  # 固定日期：範例撰寫基準日，只用來算平移天數
EXAMPLE_WRITTEN_TERM = (115, 1)
_EXAMPLE_DATE_RE = re.compile(r"(?<!\d)(20\d{2})-(\d{2})-(\d{2})(?!\d)")
_EXAMPLE_TERM_RE = re.compile(r"(\d{3}) 學年度第 ([12]) 學期")


def _term_of(day):
    """民國學年度與學期：8 月起上學期、1 月仍屬上學期、2~7 月下學期 (跟 app.current_academic_term 同規則)"""
    if day.month >= 8:
        return day.year - 1911, 1
    if day.month == 1:
        return day.year - 1912, 1
    return day.year - 1912, 2


def fresh_example(text, today=None):
    """把範例文字裡的日期、學年度學期換成以今天為準的值"""
    if not isinstance(text, str) or not text:
        return text
    today = today or _date.today()
    shift = today - EXAMPLE_WRITTEN_ON

    def move_date(m):
        try:
            return (_date(int(m.group(1)), int(m.group(2)), int(m.group(3))) + shift).isoformat()
        except ValueError:
            return m.group(0)

    now_year, now_sem = _term_of(today)
    base = EXAMPLE_WRITTEN_TERM[0] * 2 + EXAMPLE_WRITTEN_TERM[1] - 1
    now = now_year * 2 + now_sem - 1

    def move_term(m):
        idx = int(m.group(1)) * 2 + int(m.group(2)) - 1 - base + now
        return f"{idx // 2} 學年度第 {idx % 2 + 1} 學期"

    return _EXAMPLE_TERM_RE.sub(move_term, _EXAMPLE_DATE_RE.sub(move_date, text))


def fresh_fields(fields, today=None):
    """欄位清單的 example 換成以今天為準 (回傳新的清單，原本的定義不動)"""
    return [{**f, "example": fresh_example(f.get("example", ""), today)} for f in fields]


def example_date_text(today=None):
    """紙本範例下方的填表日期：今天"""
    today = today or _date.today()
    return f"{today.year} 年 {today.month} 月 {today.day} 日"
