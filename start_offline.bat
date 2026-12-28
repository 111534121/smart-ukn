@echo off
REM 離線展示版：筆電本機啟動 (不連外網)。步驟見 docs\離線展示版_筆電本機啟動.md
chcp 65001 >nul
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
where python >nul 2>nul || (echo 找不到 Python，請先安裝 Python 3.12 並勾選 Add to PATH & pause & exit /b 1)
python tools\offline_demo.py %*
pause
