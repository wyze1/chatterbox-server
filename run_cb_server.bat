@echo off
cd /d "%~dp0chatterbox-server"
venv\Scripts\python -u server.py > "%~dp0cb_server_log.txt" 2>&1
echo exited %errorlevel% >> "%~dp0cb_server_log.txt"
