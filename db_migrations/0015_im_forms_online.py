"""2026-12-17：申請與表單改以資訊管理科為主，科網 17 張實習／專題表單改成線上辦理

只改資管科這 17 筆申辦流程的「辦理步驟」(原本是「下載並列印表單 → 填寫後送至資訊管理科」)：
- 本站線上表單 (家長同意書、週記、實習請假單、審查意見回覆表、授權書、更換申請單、借閱申請單) → 線上填寫、逐關簽核
- 專題審查與實習系統已經做的 (指導申請、初審、期中、期末、志願序、履歷) → 到專題／實習系統辦
- 格式範本、說明文件 (封面書背、填寫說明、實習記錄本) → 下載照格式做
表單名稱、官方連結、「申請方式：紙本」(學校原本的辦法) 都不動。依名稱比對，重跑結果一樣。
"""
import importlib.util
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def _forms():
    spec = importlib.util.spec_from_file_location("im_forms", os.path.join(HERE, "..", "applications", "forms.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def steps_for(mod, name):
    mode, value = mod.IM_ONLINE[name]
    if mode == "form":
        tpl = mod.FORMS[value]
        chain = " → ".join(s["name"] for s in tpl["signers"])
        return ["按「📤 線上申請」填寫表單並送出", f"線上逐關簽核：{chain}", "全部簽完會通知你，可下載蓋好章的申請表"]
    if mode == "projects":
        return ["按「🧑‍💻 到專題／實習系統辦」", f"在系統裡完成：{value}", "老師線上審核、寫評語，結果會通知全組"]
    return ["按「📄 下載官方表單」取得格式範本", f"照格式製作：{value}", "依科辦公告的時間繳交"]


def run(conn):
    mod = _forms()
    cur = conn.cursor()
    try:
        cur.execute("SELECT item_id, business_name FROM checklist_items WHERE category_name LIKE %s", ("%資訊管理%",))
        changed = 0
        for item_id, business_name in cur.fetchall():
            key = mod._im_key(business_name)
            if key not in mod.IM_ONLINE:
                continue
            cur.execute("UPDATE checklist_items SET steps_json = %s WHERE item_id = %s",
                        (json.dumps(steps_for(mod, key), ensure_ascii=False), item_id))
            changed += 1
        conn.commit()
        print(f"   資管科表單改線上辦理步驟：{changed} 筆")
    except Exception:
        conn.rollback()
        raise
