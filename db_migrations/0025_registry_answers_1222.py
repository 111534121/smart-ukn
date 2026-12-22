"""12/22 交辦「智慧搜尋補上註冊組的回答」：每一筆都附「承辦：教務處註冊組（行政大樓 2F）」

knowledge_base (智慧搜尋的規章／常見問答)：
- 改內容 (只改還是舊文字的；後台改過的不動)：在學證明書、補、換發學生證、修業、休學證明書、常見問答「如何申請在學證明？」
- 新增 (同關鍵字已經有就不加)：註冊組領件時間、更改姓名或身分證字號、更改地址、哪些課要用紙本選課
synonym_dictionary：補幾個學生常打的說法 (領件、改名字、改地址、紙本選課、補學生證…)，同一個說法已經有就不加
重跑不會再變。
"""

OFFICE = "（承辦：教務處註冊組（行政大樓 2F））"
REGISTRY_URL = "https://daa.ukn.edu.tw/p/412-1021-565.php?Lang=zh-tw"
CERT_URL = "https://daa.ukn.edu.tw/p/405-1021-1343,c533.php?Lang=zh-tw"
PICKUP = "領件時間每天 11:20～14:00 (假日不開放)；10:30 前投件當天可領，10:30 後投件隔天領。"

# (關鍵字, 舊內容, 新內容)
UPDATES = [
    ("在學證明書",
     "每份10元，持收據至註冊組，現場領。「在學證明書」由教務處 註冊組受理，適用在校生。",
     "要先完成當學期註冊。紙本每份 10 元：先到行政大樓 2 樓電梯旁的繳費機繳費，再把申請單和收據投進申請文件投遞箱；"
     "也可以拿學生證影本請註冊組加蓋戳章，免費。" + PICKUP + OFFICE),
    ("補、換發學生證",
     "每份200元，收據＋申請書＋二吋照片一張，二週後領。紙本辦理（學生專區沒有線上補發系統）「補、換發學生證」由教務處 註冊組受理，適用在校生。",
     "學生證補發 200 元：填 2 號表單，帶 2 吋相片 1 張和繳費收據；新證做好前可以先換一張臨時證。"
     "紙本辦理（學生專區沒有線上補發系統）。" + OFFICE),
    ("修業、休學證明書",
     "首次免費，補發每份50元，附身分證正反影本，一週後領。「修業、休學證明書」由教務處 註冊組受理，適用休退學生。",
     "休學／修業證明書：中文首次免費，之後每份 50 元；英文每份 100 元；約 7 個工作天。" + OFFICE),
    ("如何申請在學證明？",
     "須先完成當學期註冊繳費，再投件並依時間領件。（承辦：教務處 註冊組）",
     "要先完成註冊。紙本每份 10 元，先到行政大樓 2 樓電梯旁的繳費機繳費，再投進申請文件投遞箱；"
     "也可以拿學生證影本請註冊組加蓋戳章，免費。" + PICKUP + OFFICE),
]

# (關鍵字, 子分類, 內容, 文件名稱, 網址)
INSERTS = [
    ("註冊組領件時間", "證明文件",
     "註冊組" + PICKUP + OFFICE, "常見問答：註冊組什麼時候可以領件？", REGISTRY_URL),
    ("更改姓名或身分證字號", "學籍資料",
     "改姓名或身分證字號：填 3 號表單，附戶籍謄本和身分證影本，免費。" + OFFICE, "常見問答：改姓名、身分證字號怎麼辦？", REGISTRY_URL),
    ("更改地址", "學籍資料",
     "改地址：填 4 號表單，要家長和導師簽名，免費。" + OFFICE, "常見問答：改地址怎麼辦？", REGISTRY_URL),
    ("紙本選課", "選課",
     "一定要用紙本選課的：三、四年級體育選項、跨科及跨學制課程、護理科分級英文課程、延修生。"
     "其他都用網路選課（學校網頁 → 學生專區 → 學生資訊系統 → 網路選課系統）。" + OFFICE,
     "常見問答：哪些課要用紙本選課？", REGISTRY_URL),
]

# (學生常打的說法, 對應的關鍵字)
SYNONYMS = [
    ("領件", "註冊組領件時間"), ("領件時間", "註冊組領件時間"), ("什麼時候可以領", "註冊組領件時間"),
    ("在學證明", "在學證明書"),
    ("補學生證", "補、換發學生證"), ("學生證補發", "補、換發學生證"), ("學生證不見", "補、換發學生證"), ("臨時證", "補、換發學生證"),
    ("休學證明", "修業、休學證明書"), ("修業證明", "修業、休學證明書"),
    ("改名字", "更改姓名或身分證字號"), ("改姓名", "更改姓名或身分證字號"), ("改身分證字號", "更改姓名或身分證字號"),
    ("改地址", "更改地址"), ("搬家改地址", "更改地址"),
    ("紙本選課", "紙本選課"), ("人工選課", "紙本選課"), ("體育選項選課", "紙本選課"), ("延修生選課", "紙本選課"),
]


def _has_table(cur, name):
    cur.execute(f"SHOW TABLES LIKE '{name}'")
    return cur.fetchone() is not None


def run(conn):
    cur = conn.cursor()
    changed = added = syn = 0
    if _has_table(cur, "knowledge_base"):
        for keyword, old, new in UPDATES:
            cur.execute("UPDATE knowledge_base SET content = %s WHERE keyword = %s AND content = %s", (new, keyword, old))
            changed += cur.rowcount
        for keyword, sub, content, doc, url in INSERTS:
            cur.execute("SELECT 1 FROM knowledge_base WHERE keyword = %s", (keyword,))
            if cur.fetchone():
                continue
            cur.execute("INSERT INTO knowledge_base (category_id, subcategory, keyword, official_term, content, doc_name, page, url) "
                        "VALUES (1, %s, %s, %s, %s, %s, 1, %s)", (sub, keyword, keyword, content, doc, url))
            added += 1
    if _has_table(cur, "synonym_dictionary"):
        for word, term in SYNONYMS:
            cur.execute("SELECT 1 FROM synonym_dictionary WHERE user_keyword = %s", (word,))
            if cur.fetchone():
                continue
            cur.execute("INSERT INTO synonym_dictionary (category_id, user_keyword, official_term) VALUES (1, %s, %s)", (word, term))
            syn += 1
    conn.commit()
    print(f"   註冊組回答 12/22：改內容 {changed} 筆、新增 {added} 筆、同義詞 {syn} 個")
