@echo off
rem One time setup: makes venv (Python 3.12) here and installs chatterbox-tts.
title Chatterbox setup
cd /d "%~dp0"
echo Making the Python 3.12 environment...
py -3.12 -m venv venv
venv\Scripts\python -m pip install --upgrade pip
echo Installing chatterbox-tts (this takes a while)...
venv\Scripts\python -m pip install -r requirements.txt
venv\Scripts\python -c "import torch, chatterbox; print('torch', torch.__version__, 'chatterbox ok')"
echo.
echo Setup finished.
pause
