"""2026-12-24：證照學分抵免改線上逐關簽核 (導師 → 科主任 → 教務處註冊組)

「證照學分抵免提醒」加「申請抵免」，用既有的申辦項目「外語證照免修與學分抵免」(/forms/english_waiver_form)，
不另開一張表、一套流程。這裡只更新那一筆的辦理步驟文字，跟線上表單的簽核關卡一致。
只改還是舊步驟 (「送交通識教育中心辦公室查驗正本」那版) 的列；後台改過的不動，重跑不會再變。
"""
import json

FORM_URL = "/forms/english_waiver_form"
OLD_MARK = "送交通識教育中心辦公室查驗正本"
NEW_STEPS = ["在「證照與競賽成果」按「申請抵免」或在申辦清單按「📤 線上申請」，帶入證照資料後送出",
             "線上逐關簽核：導師 → 科主任 → 教務處註冊組",
             "成績單正本攜到通識教育中心查驗後歸還",
             "全部簽完會通知你；次學期初於歷年成績單確認抵免註記"]


def run(conn):
    cur = conn.cursor()
    cur.execute("SHOW TABLES LIKE 'checklist_items'")
    fixed = 0
    if cur.fetchone():
        cur.execute("SELECT item_id, steps_json FROM checklist_items WHERE form_download_url = %s", (FORM_URL,))
        for item_id, steps in cur.fetchall():
            if OLD_MARK not in str(steps or ""):
                continue
            cur.execute("UPDATE checklist_items SET steps_json = %s WHERE item_id = %s",
                        (json.dumps(NEW_STEPS, ensure_ascii=False), item_id))
            fixed += cur.rowcount
    conn.commit()
    print(f"   證照學分抵免改線上逐關簽核：辦理步驟 {fixed} 筆")
