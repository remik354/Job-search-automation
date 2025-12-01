@echo off
TITLE Local Job search automation

echo =================================================
echo STARTING AUTOMATION STACK
echo =================================================

echo [1/4] n8n starting...
cd n8n

:: Run the line below manually once if you have permission errors:
:: docker run --rm -v "%CD%\n8n_data:/data" alpine chown -R 1000:1000 /data
docker-compose up -d
cd ..
echo    -> n8n is booting up (database initialization)...

echo [2/4] LM Studio starting...
start /MIN "LM Server" cmd /k "lms server start"
timeout /t 5 /nobreak >nul
echo    -> Loading Model qwen3-vl-8b...
call lms load qwen/qwen3-vl-8b

echo [3/4] Python scraper starting...
start /MIN "Python Scraper" cmd /k "python scraper/main.py"

echo [4/4] Waiting for n8n Web UI...

:: --- CHECKING LOOP ---
:CHECK_N8N
:: Test if response
curl -s -f http://localhost:5678 >nul 2>&1

if errorlevel 1 (
    echo    ... n8n unavailable yet, retrying in 2s ...
    timeout /t 2 /nobreak >nul
    goto CHECK_N8N
)
:: ---------------------

echo    -> n8n is READY! Opening Chrome...
start chrome "http://localhost:5678"

echo =================================================
echo SYSTEM RUNNING!
echo Check your taskbar for minimized Python/LMS windows.
echo =================================================

timeout /t 5