"""2026-12-24：停車證線上申請 (官網學生專區第 5 項)

不新增申辦項目，接在既有的「115-1 汽機車停車線上申請（新會員）／（舊會員）」上：
form_download_url 從 Google 表單改成本站線上表單 /forms/parking_permit_form (導師確認 → 總務處事務組審核)，
原本的 Google 表單連結保留在 system_url (原本就是同一個網址，空的才補)，步驟改成線上流程。
只改 form_download_url 還是 forms.gle 的列；後台改過的不動，重跑不會再變。
"""
import json

NAMES = ("115-1 汽機車停車線上申請（新會員）", "115-1 汽機車停車線上申請（舊會員）")
FORM_URL = "/forms/parking_permit_form"
NEW_STEPS = ["在申辦清單按「📤 線上申請」，填車種、車牌、行照車主並上傳駕照與行照影本",
             "線上逐關簽核：導師確認 → 總務處事務組審核",
             "核准後依通知繳清潔費 (繳費機在行政大樓 2 樓教務處外)，繳費單送總務處",
             "到總務處事務組 (行政大樓 1 樓) 領取停車證"]


def run(conn):
    cur = conn.cursor()
    cur.execute("SHOW TABLES LIKE 'checklist_items'")
    if not cur.fetchone():
        print("   沒有 checklist_items 表，略過")
        return
    fixed = []
    for name in NAMES:
        cur.execute("SELECT item_id, form_download_url, system_url FROM checklist_items WHERE business_name = %s", (name,))
        for item_id, form_url, system_url in cur.fetchall():
            if not str(form_url or "").startswith("https://forms.gle/"):
                continue
            cur.execute("UPDATE checklist_items SET form_download_url = %s, system_url = %s, steps_json = %s WHERE item_id = %s",
                        (FORM_URL, system_url or form_url, json.dumps(NEW_STEPS, ensure_ascii=False), item_id))
            fixed.append(str(item_id))
    conn.commit()
    print(f"   停車申請接上線上表單：{'、'.join(fixed) if fixed else '沒有要改的'}")
