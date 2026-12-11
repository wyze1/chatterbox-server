# chatterbox-server

Voice option for pipeline.1 using Chatterbox TTS (MIT license). Same job as kokoro-server: an OpenAI-compatible
speech server, here on port 8771. It runs on the CPU unless you have an NVIDIA card, so expect minutes per video.

Setup (once): double-click run_cb_setup.bat in this folder. It makes venv here (Python 3.12)
and installs chatterbox-tts. The model (a few GB) downloads the first time the server starts.
Start: double-click run_cb_server.bat and leave the window open. It shows the server output live.
Use: set TTS_URL=http://127.0.0.1:8771 for one run, or put "url": "http://127.0.0.1:8771" in a channel's tts block in channels.json.
Optional cloning: drop a clean .wav of a voice you have rights to in voices\NAME.wav (in this folder) and set that channel's tts.voice to NAME.

Pitch: set CB_PITCH to a number of semitones before starting, e.g. set CB_PITCH=-2 for a deeper voice. The length stays the same.
