@echo off
chcp 65001 >nul
title StreamBot - Twitch & YouTube Monitor
color 0A

echo ============================================================
echo           СТРИМ-БОТ ДЛЯ TWITCH ^& YOUTUBE
echo ============================================================
echo.

:: Проверка Python
where python >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Python не найден! Установи Python с python.org
    pause
    exit /b 1
)

:: Проверка наличия main.py
if not exist "main.py" (
    echo [ERROR] main.py не найден!
    pause
    exit /b 1
)

:: Установка зависимостей
echo [*] Проверка зависимостей...
python -m pip install -r requirements.txt --quiet
if %ERRORLEVEL% NEQ 0 (
    echo [WARN] Не удалось установить зависимости, пробую продолжить...
)

:: Запуск
echo [*] Запуск бота...
echo.
python main.py

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] Бот завершился с ошибкой!
    pause
)
