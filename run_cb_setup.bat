@echo off
cd /d "%~dp0chatterbox-server"
set LOG=%~dp0cb_setup_log.txt
del %LOG% %~dp0cb_setup_done.txt 2>nul
py -3.12 -m venv venv >> %LOG% 2>&1
venv\Scripts\python -m pip install --upgrade pip >> %LOG% 2>&1
venv\Scripts\python -m pip install -r requirements.txt >> %LOG% 2>&1
venv\Scripts\python -c "import torch, chatterbox; print('torch', torch.__version__, 'chatterbox ok')" >> %LOG% 2>&1
echo done> %~dp0cb_setup_done.txt
