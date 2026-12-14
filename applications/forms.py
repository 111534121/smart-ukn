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
        "intro": "依《學生請假辦法》（生輔-07）：請於請假日起 3 日內（含例假日）完成；病假請附就醫證明或診斷書。請假天數較多時會多經過幾關核准，送出前會顯示。",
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
        "office": "通識教育中心",
        "intro": "依《抵免學分辦法》（教務處 1-05）：行事曆上學分抵免申請於開學日截止（115-2：2/22）。外語檢定抵免請攜帶成績單正本到通識教育中心查驗。",
        "fields": [
            {"key": "exam_name", "label": "檢定名稱", "example": "TOEIC 多益測驗", "tip": "全民英檢請寫級數，例如「全民英檢中級」"},
            {"key": "score", "label": "成績 / 級數", "example": "650 分"},
            {"key": "exam_date", "label": "測驗日期", "example": "2026-06-14"},
            {"key": "course_name", "label": "申請抵免科目", "example": "英文 (一)  EN101  2 學分"},
        ],
        "signers": [
            {"name": "通識中心查驗", "icon": "🏫", "role": "行政人員"},
            {"name": "課務組複審", "icon": "🏢", "role": "行政人員"},
        ],
        "attachments": ["檢定成績單正本 (查驗後歸還)", "檢定成績單影本 1 份"],
        "notes": ["檢定成績須為 2 年內有效。", "同一張成績單僅能抵免一次。"],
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
    # 承辦單位先依學校知識庫寫學務處課外活動組 (12/14：老師提到申請單在會計室網頁右側，使用者會去學務處確認後再改)
    "student_loan_form": {
        "title": "就學貸款申請（對保單線上繳交）",
        "office": "學務處課外活動組",
        "intro": "先到承貸銀行完成對保，再線上填寫本表並上傳「就學貸款對保單（學校存執聯）」與「撥款通知書」；學校審核後由出納組以貸款金額沖銷學雜費。對保單上有身分證字號、地址、帳號，上傳後自動遮蔽，審核只看遮蔽版。",
        "fields": [
            {"key": "semester", "label": "申請學年度 / 學期", "example": "115 學年度第 1 學期"},
            {"key": "loan_bank", "label": "承貸銀行", "example": "臺灣銀行"},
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
            {"name": "課外活動組審核對保單", "icon": "🏢", "role": "行政人員"},
            {"name": "出納組沖銷學雜費", "icon": "💰", "role": "行政人員"},
        ],
        "attachments": [
            "就學貸款對保單（學校存執聯，銀行對保後取得）",
            "撥款通知書（銀行對保時一併取得）",
        ],
        "notes": [
            "每學期都要重新對保、重新繳交；已申請學雜費減免的人，貸款金額要用減免後的金額。",
            "家庭年所得 120 萬元以下全額補貼利息、120～148 萬元半額補貼；超過 148 萬元但家中有 2 位以上子女就讀高中以上，也可以申請（不補貼利息）。",
            "對保單、撥款通知書上傳後自動遮蔽身分證字號、地址、帳號；承辦人要看原件須填原因並輸入驗證碼，畫面加浮水印。",
        ],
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


def template_for_item(item):
    """申辦項目 (checklist_items 一列) 對應的表單範本；沒有對應範本時以處室名稱產生通用版"""
    if str(item.get("item_id", "")) == "0" or item.get("form_download_url") == "#upload":
        return "upload", FORMS["upload"]
    code = form_code_from_url(item.get("form_download_url"))
    if code:
        return code, FORMS[code]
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
