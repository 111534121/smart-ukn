# 組員待辦（2026/12/20）

給組員和組員電腦上的 AI 助理看。把這句話貼給 AI 就可以開始：

> 請讀專案根目錄的「組員待辦_AI請先讀.md」，從第一部分開始做，做完告訴我結果和我要自己動手的項目。

## 給 AI 的規則

1. 先問使用者的 GitHub 帳號。**第一部分每個人都做**；第二部分只有 **111534121**（repo 擁有者）做；第三部分看列出的帳號。
2. 標「AI 做」的直接執行；標「本人做」的要登入或要密鑰，請一步一步帶使用者操作。
3. 密鑰（Discord webhook、LINE Channel secret、token）只能由本人貼到指定位置。不要請使用者貼到對話裡，也不要寫進程式、文件或 commit。
4. 有還沒 commit 的修改時先停下來問使用者，不要自己 stash、還原或刪除。不要 force push，也不要自己推上 main。
5. 指令失敗時，把錯誤原文告訴使用者，不要跳過後說完成。

---

## 第一部分：每位組員

### 1-1 更新程式與套件（AI 做）

在專案資料夾依序執行：

```
git status
git fetch origin
git log --oneline HEAD..origin/main
```

- `git status` 有未存檔的修改：停下來問使用者。
- 人在 `main`：執行 `git pull --ff-only origin main`。
- 人在自己的分支：問使用者要不要把 main 合進來，同意才執行 `git merge origin/main`。有衝突時列出檔案給使用者看，不要自己選一邊蓋掉。

接著：

```
pip install -r requirements-dev.txt
```

### 1-2 更新資料庫（AI 做，MySQL 由本人開）

1. 請使用者打開 XAMPP，啟動 MySQL。
2. 先關掉舊的網站視窗，再執行 `python app.py`。會自動先備份資料庫，再套用還沒套用的更新。
3. 看啟動訊息：要出現「資料庫同步」完成，沒有錯誤。這次最新的兩個更新是：
   - `0018_dead_links.py`：換掉 25 個打不開的官網連結
   - `0019_paper_forms_not_online.py`：13 筆只有紙本的表單不再顯示「線上系統」按鈕
4. 打開 http://127.0.0.1:8080 ，確認首頁正常。

沒有開 MySQL 時網站會改用示範資料，看起來正常，但資料庫**沒有**更新。

### 1-3 檢查（AI 做）

```
python check_all.py
```

約 5～10 分鐘，最後出現「全部通過」就完成。有失敗時，把失敗的項目告訴使用者。

### 1-4 打開 Email 通知（本人做）

GitHub 右上角頭像 → **Settings → Notifications** → 「Participating, @mentions and custom」選 **Email**。沒設定的話，網站出問題時收不到信。

---

## 第二部分：只有 111534121（repo 擁有者）

詳細說明在 [docs/自動化說明.md](docs/自動化說明.md) 的「第一次設定」。

這部分會改 GitHub 的設定，AI 執行前先跟使用者說要改什麼，同意後再做。電腦有裝 GitHub CLI（`gh auth status` 顯示已登入 111534121）時，可以用下面的指令；沒有就照網頁步驟。

### 2-1 通知名單（AI 可做）

- 網頁：Settings → Secrets and variables → Actions → **Variables** → New repository variable，名稱 `NOTIFY_USERS`
- 指令：

```
gh variable set NOTIFY_USERS --repo 111534121/smart-ukn --body "111534121,111534123,111534117,111534130"
```

### 2-2 Discord 通知（本人做）

1. Discord 頻道設定 → 整合 → Webhook → 新增 Webhook → 複製網址。
2. GitHub：Settings → Secrets and variables → Actions → **Secrets** → New repository secret，名稱 `DISCORD_WEBHOOK_URL`，貼上網址。

這個網址等於發訊息的密碼，不要貼給 AI 或貼到聊天室。

### 2-3 允許自動開 PR（AI 可做）

- 網頁：Settings → Actions → General → Workflow permissions → 選 **Read and write permissions**，勾 **Allow GitHub Actions to create and approve pull requests**
- 指令：

```
gh api -X PUT repos/111534121/smart-ukn/actions/permissions/workflow -f default_workflow_permissions=write -F can_approve_pull_request_reviews=true
```

沒開的話，每週更新學校資料開不了 PR。

### 2-4 SITE_URL（AI 可做）

每天 07:30、18:30 檢查網站能不能打開，檢查的是 Render 網址。

- 網頁：和 2-1 同一頁的 **Variables** → New repository variable，名稱 `SITE_URL`，值 `https://smart-ukn-liff-demo.onrender.com`
- 指令：

```
gh variable set SITE_URL --repo 111534121/smart-ukn --body "https://smart-ukn-liff-demo.onrender.com"
```

不要填個人電腦的 ngrok 網址，電腦一關就會一直通報「網站連不上」。

### 2-5 測試（2-1 到 2-3 做完後，AI 可做）

先跑「測試通知」：Actions → 左邊選 **測試通知** → **Run workflow** → main。或：

```
gh workflow run test-notify.yml --repo 111534121/smart-ukn --ref main
```

確認四個人都收到 Email、Discord 頻道有訊息。成功後，其他的各跑一次：

| 名稱 | 檔案 | 說明 |
| --- | --- | --- |
| Dependabot 通知 | `dependabot-notify.yml` | 目前沒有更新 PR，顯示 0 個是正常的 |
| 每週更新學校資料 | `update-school-data.yml` | 有變動會開 PR |
| 官網連結檢查 | `link-check.yml` | 約 30 分鐘 |
| 每天自動測試 | `nightly-tests.yml` | |
| Lighthouse 網頁品質 | `lighthouse.yml` | |

紅色的把執行紀錄網址傳給 111534130。

### 2-6 建立開發看板（本人做）

照 [docs/自動化說明.md](docs/自動化說明.md) 的「建立 Smart UKN 開發看板」操作。

### 2-7 CodeQL 警示（本人做，可以晚點）

Security → Code scanning。已確認沒有問題的 10 項可以按 Dismiss，理由寫在 [docs/自動化說明.md](docs/自動化說明.md) 的「CodeQL 第一次掃描」。

---

## 第三部分：指定的人

### 3-1 111534117：處理 PR #13（本人決定）

PR #13「30 1126 local」從 11/30 開到現在，有 3 個 commit 還沒進 main，改了 160 個檔案。main 之後改了很多，**不要直接合併**。

AI 做：`git fetch origin` 後比較 `origin/main...origin/30-1126-local`，列出 main 還沒有、現在仍需要的內容。本人決定：都不需要就關閉 PR；有需要的，從最新的 main 開新分支補進去。

### 3-2 找 LINE Channel secret（有 LINE Developers 權限的人）

1. LINE Developers Console → Messaging API 頻道 → Basic settings → **Channel secret**。
2. 到**開網站的那台電腦**（111534130），由本人填進 `.env` 的 `LINE_CHANNEL_SECRET=`。填在自己電腦沒有用，也不要用聊天室傳。
3. 在 LINE Official Account Manager → 回應設定，把 **Webhook** 打開。

AI 不要執行 `setup_line_webhook.py --yes` 或 `setup_richmenu.py --yes`，這會改到正式的官方帳號，由 111534130 切換。

---

## 做完回報

傳給 111534130：帳號、做完的項目、`check_all.py` 的結果、卡住的地方。
