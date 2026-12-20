@echo off
chcp 65001 >nul
python -B -X utf8 "%~dp0Sales.pyw"
if errorlevel 1 pause
