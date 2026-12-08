# chatterbox-server

Voice option for pipeline.1 using Chatterbox TTS (MIT license). Same job as kokoro-server: an OpenAI-compatible
speech server, here on port 8771. It runs on the CPU unless you have an NVIDIA card, so expect minutes per video.

Setup (once): double-click run_cb_setup.bat in the pipeline.1 folder. It makes chatterbox-server\venv (Python 3.12)
and installs chatterbox-tts. The model (a few GB) downloads the first time the server starts.
Start: double-click run_cb_server.bat and leave the window open.
Use: set TTS_URL=http://127.0.0.1:8771 for one run, or put "url": "http://127.0.0.1:8771" in a channel's tts block in channels.json.
Optional cloning: drop a clean .wav of a voice you have rights to in chatterbox-server\voices\NAME.wav and set that channel's tts.voice to NAME.
