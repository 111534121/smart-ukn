# 把 LINE 切回 Render（12/29 展示用）

目的：展示時 LINE 和網站都由 Render 提供，不用開著 111534130 的家用電腦。

Render 網址：`https://smart-ukn-1210.onrender.com`（以下稱「Render 網址」）

## 目前狀態（2026/12/21 已切換）

- 已用 `smart-ukn-1210` 這個 Render 服務（main，`db53126`）。Webhook、5 個 LIFF、歡迎訊息、圖文選單都改成 Render 網址。另一個服務 `smart-ukn-liff-demo` 是組員的，不再使用。
- 下面第 1～5 步是當初切換的做法，之後要重新部署或換回時照著做。

## A/B 兩台互切（12/21 起）

| 代號 | 網址 | 誰的 |
| --- | --- | --- |
| LOCAL（12/21 起為主） | `https://cupped-friday-overdue.ngrok-free.dev` | 111534130 的筆電：網站 port 8080 + ngrok，筆電不能睡眠。切換：`python tools/switch_server.py --to local --yes`（`.env` 要先填 12/21 的 LINE_CHANNEL_SECRET 並重啟網站） |
| A | `https://smart-ukn-1210.onrender.com` | 我們的 Render |
| B（備援） | `https://smart-ukn-b.onrender.com` | 111534121 的 Render 帳號（Singapore、Free，12/21 開），main 推上後由 RENDER_DEPLOY_HOOK_B 自動部署 |

在 111534130 的電腦，專案資料夾執行：

```
python tools/switch_server.py              # 看目前指向哪台
python tools/switch_server.py --to b       # 預覽：列出要改的內容，並檢查 B 台準備好了沒
python tools/switch_server.py --to b --yes # 真的切到 B
```

試切 B 台再切回 A（照順序做）：

1. 先用瀏覽器打開 `https://smart-ukn-b.onrender.com/healthz` 喚醒 B 台（Free 方案閒置 15 分鐘會休眠，第一次約 30 秒）。
2. `python tools/switch_server.py --to b`：預覽，最後要顯示 B 台檢查全部通過。
3. `python tools/switch_server.py --to b --yes`：真的切到 B。
4. 手機 LINE 測：按選單「我的通知」有回覆、打開「設定常用功能」看得到頁面（網址列是 smart-ukn-b）。
5. 測完切回 A：`python tools/switch_server.py --to a --yes`，最後要印出「目前指向：A 台」。

注意：綁定 LINE 的代碼只在發代碼的那台有效，切到 B 時要到 B 台網站拿代碼；兩台的綁定資料也不互通。

`--yes` 會一次改好 5 個 LIFF Endpoint、Webhook（改完請 LINE 測試）、圖文選單。B 台不是新版、密鑰沒填、固定連結轉址沒作用時，會列出原因，什麼都不改。中途失敗就修好後再執行同一行。

`.env` 要多一個 `LINE_LOGIN_CHANNEL_SECRET`：LINE Developers → **LINE Login** 頻道（2012863681，LIFF 所在的那個，不是 Messaging API）→ Basic settings → Channel secret。只填在 `.env`，不要貼到聊天室。

### 固定連結

選單、機器人回覆裡的網站連結都改成 `https://liff.line.me/2012863681-oO7EUjem/go/...`，會跟著「設定常用功能」LIFF 的 Endpoint 開到目前那台，所以切換後舊訊息裡的連結也會開到對的那台。歡迎訊息請用：

| 要開 | 連結 |
| --- | --- |
| 首頁 | `https://liff.line.me/2012863681-oO7EUjem/go/` |
| 最新公告 | `https://liff.line.me/2012863681-oO7EUjem/go/announcements` |
| 智慧搜尋 | `https://liff.line.me/2012863681-oO7EUjem/go/#assistant` |
| 預約參觀 | `https://liff.line.me/2012863681-oO7EUjem/go/#visit` |
| 綁定 LINE | `https://liff.line.me/2012863681-oO7EUjem`（設定常用功能頁） |

網站要部署 12/21 以後的 main，固定連結才會轉到網站頁面。

- 閒置後第一次打開要等約 30 秒。LINE 不會等這麼久，所以展示前要先叫醒網站。
- 在電腦上用 Render 的條件（沒有 MySQL）試過新版：網站、LINE 綁定、四個指令都能用，成績、課表等個人資料是示範資料。校規、表單讀專案裡的 `campus/offline_data.json`，智慧搜尋答得出跟平常一樣的內容，**不用另外架資料庫**。
- 綁定資料存在各自的網站，**切到 Render 後每個人都要重新綁定 LINE**，做法見下面「重新綁定 LINE」。

## 誰做什麼

| 步驟 | 誰 |
| --- | --- |
| 1、2 部署與檢查 | 負責 Render 的組員 |
| 3 改 LIFF 網址 | LINE Developers 的管理員 |
| 4、5 切換 Webhook 與選單 | 111534130（電腦的 `.env` 有 token） |
| 6、7 測試與展示當天 | 全部 |

前一天（12/28）以前做完第 1～6 步，留時間修正。

## 1. 部署最新程式

Render → 這個服務 → **Settings**：

| 欄位 | 填 |
| --- | --- |
| Branch | `main` |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `gunicorn wsgi:app --bind 0.0.0.0:$PORT --workers 1 --threads 4 --timeout 120` |
| Health Check Path | `/healthz` |

workers 一定要是 1，不然資料會分散在不同程序，綁定代碼會找不到。

**Environment** 加這些變數。密鑰由本人貼進 Render，不要傳到聊天室或寫進程式：

| 變數 | 內容 |
| --- | --- |
| `LINE_CHANNEL_SECRET` | Messaging API 頻道 → Basic settings |
| `LINE_CHANNEL_ACCESS_TOKEN` | 跟 111534130 電腦 `.env` 的一樣 |
| `LINE_LIFF_ID`、`LINE_LIFF_ID_SCHEDULE`、`LINE_LIFF_ID_FAVORITES`、`LINE_LIFF_ID_NOTICES`、`LINE_LIFF_ID_TODO` | 跟 `.env` 一樣（不是密鑰） |
| `LINE_OA_ID` | 跟 `.env` 一樣 |
| `PUBLIC_SITE_URL` | Render 網址 |
| `SECRET_KEY`、`SECURE_DOC_KEY` | 各填一串很長的亂碼，設好後不要再改 |
| `SESSION_COOKIE_SECURE` | `1` |
| `TZ` | `Asia/Taipei` |
| `PERSISTENT_ROOT` | 有掛磁碟才填 `/var/data`；沒有磁碟就不要加 |
| `DB_HOST` 等資料庫變數 | 不要加。沒有資料庫時會讀專案裡整理好的資料 |

存檔後按 **Manual Deploy → Deploy latest commit**，等到顯示 Live。

## 2. 確認是新版

1. 打開 Render 網址的 `/login`，要看到「目前為示範系統，請使用示範帳號登入」。
2. 打開 `/liff/todo`，不能是 404。
3. 在電腦執行：

   ```
   curl -s -o NUL -w "%{http_code}" -X POST https://smart-ukn-1210.onrender.com/api/line/webhook
   ```

   | 結果 | 意思 |
   | --- | --- |
   | 401 | 正確，可以往下做 |
   | 503 | 兩個 LINE 變數沒填好 |
   | 404 | 還是舊版，回第 1 步 |

## 3. 改 LIFF 的網址

LINE Developers Console → **LINE Login** 頻道 → **LIFF**，把 5 個 LIFF app 的 **Endpoint URL** 改成 Render 網址。先把原本的網址抄下來，要換回時用。

| 變數 | Endpoint URL 的結尾 |
| --- | --- |
| `LINE_LIFF_ID`（設定常用功能） | `/liff/menu` |
| `LINE_LIFF_ID_SCHEDULE`（我的課表） | `/liff/schedule` |
| `LINE_LIFF_ID_FAVORITES`（我的常用功能） | `/liff/favorites` |
| `LINE_LIFF_ID_NOTICES`（我的公告） | `/liff/notices` |
| `LINE_LIFF_ID_TODO`（待辦通知） | `/liff/todo` |

沒改的話，選單上這幾顆按鈕還是會開到家用電腦。

## 4. 切換 Webhook

在 111534130 的電腦，專案資料夾執行：

```
python tools/setup_line_webhook.py
python tools/setup_line_webhook.py --yes --url https://smart-ukn-1210.onrender.com/api/line/webhook
```

第一行只看狀態，**記下「目前指到」的網址**。第二行才會切換，最後要顯示「LINE 測試連線：成功」。失敗時先打開 Render 網址叫醒網站，再執行一次。

LINE Official Account Manager → 回應設定：Webhook 開、自動回應訊息關、歡迎訊息開。

## 5. 重做圖文選單

選單按鈕裡有網站網址，所以要用 Render 網址重做一次。在同一台電腦開 PowerShell：

```
$env:PUBLIC_SITE_URL = "https://smart-ukn-1210.onrender.com"
python tools/setup_richmenu.py
python tools/setup_richmenu.py --yes
Remove-Item Env:PUBLIC_SITE_URL
```

第二行只是預覽，確認網址都是 Render 再執行第三行。不用改 `.env`。

最後到 LINE 後台，把歡迎訊息裡的網站網址也改成 Render 網址。

## 6. 用手機測試

1. 關掉 111534130 電腦上的網站，確認 LINE 不靠它也會回。
2. 每個人照下面「重新綁定 LINE」做一次，都收到綁定完成的訊息。
3. 按「我的通知」「還差幾學分」「我的課表」「我的申請」，都有回覆。
4. 打開「我的常用功能」「設定常用功能」「待辦通知」「我的公告」，網址都是 Render。
5. 用另一個 LINE 帳號加好友，只收到一則歡迎訊息。

## 重新綁定 LINE（每個人都要做）

什麼時候要做：切到 Render 之後一次。網站休眠、重啟或重新部署後，綁定可能會消失，LINE 回「請先到網站綁定」時就再做一次。

1. 確認已經加官方帳號好友。之前加過的不用重加。
2. 用瀏覽器打開 Render 網址，用自己要示範的帳號登入。
3. 上方「全部功能」→「綁定 LINE」，會出現 6 位數代碼，5 分鐘內有效。
4. 在官方帳號的聊天室把這 6 個數字傳出去。
5. 收到「LINE 綁定完成」，再按選單的「我的通知」，有回覆就完成。

- 一個帳號只能綁一個 LINE。**每個人用不同的示範帳號**，用同一個的話，後綁的會把前一個人換掉。
- 代碼過期就回網站再按一次「綁定 LINE」，拿新的代碼。

## 7. 展示當天（12/29）

1. **開始前 15 分鐘打開 Render 網址**，等首頁出現，第一次約要 30 秒。A 台 <https://smart-ukn-1210.onrender.com>、B 台 <https://smart-ukn-b.onrender.com> 都打開一次。
2. 打開自動叫醒：GitHub → **Actions** → 左邊 **展示當天叫醒網站** → **Run workflow** → 選幾小時 → **Run workflow**。之後每 10 分鐘 **A、B 兩台各叫醒一次** (打 `/healthz`)，時間到自動停。B 台是備援，A 台出問題時用 `python tools/switch_server.py --to b --yes` 切過去就不用再等它醒。
3. 點進那一次執行，每一輪會印兩行「A 台 … 回應 200」「B 台 … 回應 200」就是成功。哪一台沒回應會出黃色警告「A 台沒有回應」或「B 台沒有回應」，打開那一台的網址看看；最後一輪還有沒回應的，這次執行會標成失敗 (紅色)。
4. 要示範 LINE 的人按「我的通知」確認會回；沒回就重新綁定。
5. 展示完提早關掉：點進執行中的那一次 → **Cancel workflow**。

這個自動叫醒平常不會自己跑，只有手動打開才會執行。檔案進 main 之後，Actions 才看得到它。只打 Render 兩台，不會打筆電的 ngrok 公開網址 (那邊流量留給展示)。

備案：網路或 Render 出問題時，用筆電跑離線展示版，見 [離線展示版](離線展示版_筆電本機啟動.md)。離線時不能示範 LINE。

## 換回家用電腦

1. 打開家用電腦的網站。
2. `python tools/setup_line_webhook.py --yes`（不加 `--url` 就是切回 `.env` 的網址）
3. `python tools/setup_richmenu.py --yes`
4. 把 5 個 LIFF 的 Endpoint URL 和歡迎訊息的網址改回來。
