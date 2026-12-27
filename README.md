# 檔案位置總覽：依使用者分類

## 第一次在自己電腦跑起來（組員看這段）

完整步驟、示範帳號、沒有密鑰時哪些功能不能用：**[docs/組員啟動說明.md](docs/組員啟動說明.md)**。最短版 (Windows PowerShell)：

```powershell
git clone https://github.com/111534121/smart-ukn.git
cd smart-ukn
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python app.py
```

打開 <http://127.0.0.1:8080>，用 `S112001`／`123456` 登入 (其他示範帳號見 `demo_accounts.txt`)。
不用 MySQL、不用 `.env` 就能開 (自動用示範資料)；要用 XAMPP MySQL 見說明第四段。

---

> 2026-11-29 整理（分支 `21-1129`，已合併到 `30-1128`）。
> 用途：老師問「這個功能的程式在哪裡？」時，先找**是哪種使用者在用**，再找**功能**，就能看到畫面、前端程式、後端程式各在哪個檔案。
> 表格裡的連結可以在 VS Code 直接點開，`:數字` 是行號。之後改程式行號會往下移，**找不到時用函式名稱搜尋最準**（Ctrl+Shift+F）。

---

## 0. 先看懂整體架構（三句話）

```
① 畫面：static/index.html（一頁式網站，每個功能是一個 <div id="tab-xxx"> 分頁）
         + static/js/*.js（每個分頁的畫面邏輯）
② 後端：app.py（主程式，登入、首頁、課程等）＋ 各功能資料夾（campus/、applications/、retake/…）
         前端用 fetch('/api/...') 呼叫後端
③ 資料：MySQL 資料庫 smart_ukn（結構在 smart_ukn.sql、init_db.py）
         MySQL 沒開時自動改用示範資料；部分新功能存在 data/campus_store.json
         組員改的資料庫放 db_migrations/，開 app.py 時自動補進自己的 MySQL
         （改資料庫一定要加更新檔，見 docs/資料庫示範匯入說明.md）
```

**怎麼從畫面追到程式**：
1. 在 `static/index.html` 找到分頁 `id="tab-xxx"`（例如選課檢查是 `tab-plan`）。
2. 這個分頁一打開就會呼叫一個「載入函式」（例如 `loadPlan`），表格裡有寫在哪個 JS 檔。
3. 載入函式裡 `api('/api/...')` 的網址，就是後端 API，表格裡有寫在哪個 Python 檔。

**登入後各身分會被帶到哪裡**（app.py:899 `serve_index()`）：

| 身分 | 登入後的頁面 | 頁面檔案 |
|---|---|---|
| 學生、家長、老師、教職員 | 網站首頁 | static/index.html |
| 系統管理員、管理員 | 系統管理員後台 `/admin` | static/admin.html |
| 內容管理人員、處室承辦、科助（行政人員） | 行政人員後台 `/staff-admin` | static/staff-admin.html |
| 訪客（沒登入） | 網站首頁（完整入口頁） | static/index.html |

登入頁：static/login.html；登入 API：app.py 的 `/api/auth/login`。
每個身分能看到哪些功能：static/js/campus-shell.js:7 的 `FEATURES` 清單（`onlyRoles`、`staff` 欄位決定誰看得到）。

---

## 資料夾

- [1_學生](1_學生/說明.md)：1. 學生（26 個功能、93 個檔案）
- [2_家長](2_家長/說明.md)：2. 家長（6 個功能、6 個檔案）
- [3_老師](3_老師/說明.md)：3. 老師（12 個功能、28 個檔案）
- [4_行政人員後台](4_行政人員後台/說明.md)：4. 行政人員後台（內容管理人員、處室承辦、科助、教職員）（16 個功能、25 個檔案）
- [5_系統管理員](5_系統管理員/說明.md)：5. 系統管理員（管理員）（8 個功能、18 個檔案）
- [6_訪客](6_訪客/說明.md)：6. 訪客（沒登入的人）（6 個功能、13 個檔案）
- [7_所有人共用](7_所有人共用/說明.md)：7. 所有人共用的部分（11 個功能、14 個檔案）
- [8_資料庫測試與工具](8_資料庫測試與工具/說明.md)：8. 資料夾裡其他檔案是做什麼的（4 個功能、99 個檔案）

## 9. 老師常問的問題，快速對照

| 老師問 | 回答在哪 |
|---|---|
| 「學生登入怎麼驗證？」 | app.py 搜尋 `/api/auth/login`；密碼用 `generate_password_hash` 雜湊存放 |
| 「怎麼知道哪個身分能用哪個功能？」 | 前端 campus-shell.js:7 `FEATURES`；後端每支 API 上面的 `@require("學生", ...)`；總表 tests/permission_matrix.csv |
| 「擋修怎麼判斷？」 | 選課檢查 campus/courses_ext.py 的 `block_reason()`、`evaluate_plan()`；修業進度 app.py:2110 一帶 |
| 「資料存在哪？」 | MySQL `smart_ukn`（smart_ukn.sql）；新功能部分存 `data/campus_store.json`（campus/common.py 的 `store`） |
| 「MySQL 沒開為什麼還能用？」 | 各功能有示範資料：app.py 的 `DEMO_*`、dashboard/demo_data.py、scholarship_demo.py |
| 「有沒有測試？」 | tests/ 共 3000 多個測試，`python -m pytest` 全部通過 |
| 「某個功能用了哪些資料表？」 | 用管理員登入開 `/admin/feature-map`，會自動列出功能 → API → 程式行號 → 資料表 |


> 這些都是副本，只是方便查看。要改程式請改原本專案資料夾裡的檔案。

---

## 10. 開發工具與自動化

[![一鍵檢查](https://github.com/111534121/smart-ukn/actions/workflows/check.yml/badge.svg?branch=main)](https://github.com/111534121/smart-ukn/actions/workflows/check.yml)
[![CodeQL 掃描](https://github.com/111534121/smart-ukn/actions/workflows/codeql.yml/badge.svg?branch=main)](https://github.com/111534121/smart-ukn/actions/workflows/codeql.yml)
[![測試覆蓋率](https://raw.githubusercontent.com/111534121/smart-ukn/badges/coverage.svg)](https://github.com/111534121/smart-ukn/actions/workflows/coverage.yml)
[![Lighthouse](https://github.com/111534121/smart-ukn/actions/workflows/lighthouse.yml/badge.svg)](https://github.com/111534121/smart-ukn/actions/workflows/lighthouse.yml)
![Dependabot](https://img.shields.io/badge/Dependabot-每週一檢查-025E8C?logo=dependabot)

| 工具 | 做什麼 | 什麼時候跑 |
|---|---|---|
| GitHub Actions | 自動測試、每週更新學校資料、上線檢查、連結檢查，有問題開 issue | 見 [自動化說明](docs/自動化說明.md) |
| CodeQL | 找程式裡的安全漏洞 | 每次 PR、推到 main、每週三 |
| Lighthouse | 量網頁的效能、無障礙、最佳做法、SEO | 每次 PR，分數貼在留言 |
| 測試覆蓋率 | 測試有執行到多少程式 | 每次 PR、推到 main |
| Dependabot | 檢查套件新版本與安全性修補 | 每週一 |
| Release Drafter | 依 PR 標籤整理版本紀錄草稿 | 合併到 main 時 |
