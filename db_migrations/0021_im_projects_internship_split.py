"""2026-12-21：「專題審查與實習」分成「專題審查」「實習志願與履歷」兩個功能，資管科 6 筆表單的辦理步驟跟著改

0015 寫的第一步「按「🧑‍💻 到專題／實習系統辦」」改成跟按鈕一樣的「到專題系統辦」或「到實習系統辦」；
實習 2 筆 (志願序、履歷) 的第三步改成實際流程「導師線上審核，同意後傳給科助彙整」(原本寫成專題的「結果會通知全組」)。
步驟數不變 (學生打過的勾不受影響)。只改步驟還是 0015 原文的列，後台改過的不覆蓋；重跑不會再變。
"""
import json

OLD_FIRST = "按「🧑‍💻 到專題／實習系統辦」"
OLD_LAST = "老師線上審核、寫評語，結果會通知全組"


def new_steps(business_name, steps_json):
    """0015 原文的三個步驟 → 分開後的寫法；其他寫法回傳 None (不動)"""
    try:
        steps = json.loads(steps_json or "[]")
    except ValueError:
        return None
    if len(steps) != 3 or steps[0] != OLD_FIRST or steps[2] != OLD_LAST:
        return None
    # 跟 applications/forms.py online_mode 的分組一樣：名稱有「實習」就是實習
    if "實習" in str(business_name or ""):
        return json.dumps(["按「🧑‍💻 到實習系統辦」", steps[1], "導師線上審核，同意後傳給科助彙整"], ensure_ascii=False)
    return json.dumps(["按「🧑‍💻 到專題系統辦」", steps[1], OLD_LAST], ensure_ascii=False)


def run(conn):
    cur = conn.cursor()
    try:
        cur.execute("SELECT item_id, business_name, steps_json FROM checklist_items WHERE category_name LIKE %s", ("%資訊管理%",))
        changed = 0
        for item_id, business_name, steps_json in cur.fetchall():
            fixed = new_steps(business_name, steps_json)
            if fixed:
                cur.execute("UPDATE checklist_items SET steps_json = %s WHERE item_id = %s", (fixed, item_id))
                changed += 1
        conn.commit()
        print(f"   資管科專題／實習表單辦理步驟分開：{changed} 筆")
    except Exception:
        conn.rollback()
        raise
