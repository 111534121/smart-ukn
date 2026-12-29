# 17-1229-1 科助／科主任功能及 PDF 修正

完整專案基底：7b36946c75df433d09b16e01de754296c988a6bd。
本分支保留獨立乾淨歷史；提供補丁避免上傳 app.py 等檔案既有的內嵌個資與歷史。

## 套用
將本分支下載到另一個資料夾。在同學完整 Smart UKN 專案根目錄，先提交或備份自己的修改，再執行：

    python PACKAGE/integration/17-1229-1/apply.py

PACKAGE 請換成本分支下載路徑。工具先檢查補丁和新增檔衝突，再套用；不會自動提交。
若有衝突，先比對同學後續更新，不要強制覆寫。
安裝專案 requirements.txt 指定的相依套件（包含 pypdfium2）。

## 變更
科助／科主任簽核步驟、學生進度、導師班唯讀、移除導師實習簽核操作。
更新四項過時測試：驗證導師禁止簽核且案件不變，CSV 注入防護繼續驗證。
PDF 上傳、預覽與簽核保護改在獨立程序處理；轉換失敗與 60 秒逾時會回報錯誤。
保留原有遮蔽、浮水印、簽章與加密流程。

## 驗證

    python -m pytest tests/test_internship_flow.py tests/test_internship_review.py tests/test_director_signing.py tests/test_secure_docs.py tests/test_pdf_worker_isolation.py -q

本機分兩次執行：63 passed + 2 passed，共 65 項通過，未出現原先 Windows 原生錯誤輸出。
這是上述測試範圍的結果，未宣稱全專案測試全部通過。
本機 Python/PDF 套件安裝目錄、資料庫與執行資料不在本分支內。
