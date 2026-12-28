@echo off
chcp 65001 >nul
cd /d "%~dp0"
python set_ingest_token.py copy
pause
