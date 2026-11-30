@echo off
chcp 65001 >nul
title Dimasik Client Web Launcher
cd /d "%~dp0"

echo ===================================================
echo     Запуск локального сайта Dimasik Client
echo ===================================================
echo.

where node >nul 2>nul
if %ERRORLEVEL% equ 0 (
    echo [INFO] Найден Node.js. Запускаем сервер через Node.js...
    start http://localhost:3000
    node server.js
    goto :eof
)

where python >nul 2>nul
if %ERRORLEVEL% equ 0 (
    echo [INFO] Найден Python. Запускаем сервер через Python...
    start http://localhost:3000
    python server.py
    goto :eof
)

echo [INFO] Запускаем сервер через встроенный PowerShell...
start http://localhost:3000
powershell -NoProfile -ExecutionPolicy Bypass -Command "& { python server.py }"

pause
