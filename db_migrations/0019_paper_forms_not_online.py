"""2026-12-20：只有紙本的表單不再標成「線上系統」(checklist_items，13 筆)

試算表標「兩者（有線上系統）」但只給一個連結，匯入時同一個網址同時填進表單下載與線上系統，
學生點「線上系統」打開的其實是 PDF 或放 Word 檔的頁面。這些列：
1. system_url 清空 (畫面不再出現「線上系統」按鈕，「下載表單」照舊)
2. steps_json：登入線上系統申請 → 下載並列印表單、填寫後送至承辦單位 (一樣兩步，學生打過的勾不受影響)
3. required_docs：申請方式改成「紙本（下載列印）」
只改兩個網址還一樣、步驟還是匯入原文的列，後台改過的不覆蓋；重跑不會再變。
"""
import json

BOTH, PAPER = "申請方式：兩者（有線上系統）", "申請方式：紙本（下載列印）"
ONLINE_STEP, PAPER_STEP = "登入線上系統申請", "或下載紙本表單填寫後送至"


def fixed_steps(steps_json):
    """匯入原文的兩個步驟 → 紙本的兩個步驟；其他寫法回傳 None (不動)"""
    try:
        steps = json.loads(steps_json or "[]")
    except ValueError:
        return None
    if len(steps) == 2 and steps[0] == ONLINE_STEP and str(steps[1]).startswith(PAPER_STEP):
        return json.dumps(["下載並列印表單", "填寫後送至" + steps[1][len(PAPER_STEP):]], ensure_ascii=False)
    return None


def run(conn):
    cur = conn.cursor()
    try:
        cur.execute("SELECT item_id, steps_json, required_docs FROM checklist_items "
                    "WHERE system_url = form_download_url AND required_docs LIKE %s", (BOTH + "%",))
        n = 0
        for item_id, steps_json, docs in cur.fetchall():
            steps = fixed_steps(steps_json)
            if steps:
                cur.execute("UPDATE checklist_items SET system_url = NULL, steps_json = %s, required_docs = %s WHERE item_id = %s",
                            (steps, docs.replace(BOTH, PAPER, 1), item_id))
                n += cur.rowcount
        conn.commit()
        print(f"   紙本表單更正 {n} 筆")
    except Exception:
        conn.rollback()
        raise
