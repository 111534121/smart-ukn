# 17-1229-1 科助／科主任變更（待整合）

基底：7b36946c75df433d09b16e01de754296c988a6bd。
補丁含 13 個既有檔案變更，另附 director-steps.js/css 兩個新檔。
內容：簽核步驟、科助／科主任介面、導師班進度唯讀、移除導師實習簽核操作。
不含資料庫、執行資料、備份、帳密與學生個資；app.py 僅提供差異，避免上傳其既有內嵌資料。

## 在同學的完整專案套用
先提交或備份自己的修改，再在專案根目錄執行（PACKAGE 指下載的本分支資料夾）：

    git apply --check PACKAGE/integration/17-1229-1/changes.patch
    git apply PACKAGE/integration/17-1229-1/changes.patch

把 PACKAGE/integration/17-1229-1/static/js/director-steps.js 複製到 static/js/，
把 PACKAGE/integration/17-1229-1/static/css/director-steps.css 複製到 static/css/。
若 check 失敗，先處理與同學版本的差異，不要強制覆寫。

## 驗證限制
本機實習測試執行結果 12 passed / 4 failed；失敗項目涉及舊導師簽核預期，另出現 pypdfium2 原生套件 access violation。
這是供審查整合的工作版本，尚未通過完整流程驗證。請先更新舊測試、修正 PDF 環境並驗證完整簽核權限後再合併部署。
