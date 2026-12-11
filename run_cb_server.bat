@echo off
rem Starts the Chatterbox speech server on http://127.0.0.1:8771. Leave this window open.
title Chatterbox voice server (port 8771)
cd /d "%~dp0"
echo Starting Chatterbox on port 8771. The first start downloads the model, which can take a while.
venv\Scripts\python -u server.py
echo.
echo Server stopped (code %errorlevel%).
pause
