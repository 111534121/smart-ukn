@echo off
REM 筆電當公開網站：網站 (port 8080) + ngrok 固定網域，掛掉自動重開，定時檢查首頁和 LINE Webhook
REM 開機登入時由「啟動」資料夾的捷徑執行 (最小化)；手動雙擊也可以，重複開只會留一個
chcp 65001 >nul
cd /d "%~dp0"
title 智慧校園公開網站：啟動中
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\start_public.ps1"
pause
