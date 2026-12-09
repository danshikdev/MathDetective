@echo off
rem «Математикалық детектив» курсын осы компьютерде ашады (Windows).
rem Екі рет басыңыз. Кіру Firebase арқылы жүреді, сондықтан интернет керек.
cd /d "%~dp0"
chcp 65001 >nul
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\serve.ps1"
if errorlevel 1 pause
