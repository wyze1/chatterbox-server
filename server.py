"""chatterbox-server: a small OpenAI-compatible speech server for pipeline.1 (Chatterbox TTS, MIT license).

Start:   run_cb_server.bat  (listens on http://127.0.0.1:8771)
Request: POST /v1/audio/speech  {"input": "...", "voice": "...", "speed": 1.0}
  voice: "default" uses Chatterbox's built-in voice. A path to a .wav file (or a name of a .wav in the
         voices\\ folder next to this file, without .wav) clones that voice. Only use voices you have rights to.
  speed: applied afterwards with ffmpeg atempo (Chatterbox itself has no speed control). 1.0 = unchanged.
Env: CB_EXAGGERATION (default 0.5), CB_CFG (default 0.5), CB_PORT (default 8771)
"""
import io, json, os, subprocess, sys, tempfile, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import torch

_orig_load = torch.load
torch.load = lambda *a, **k: _orig_load(*a, **{**k, "map_location": torch.device("cpu")})

import perth
if getattr(perth, "PerthImplicitWatermarker", None) is None:   # perth failed to import its native watermarker on this box
    perth.PerthImplicitWatermarker = perth.DummyWatermarker      # skip the inaudible watermark instead of crashing
from chatterbox.tts import ChatterboxTTS
import torchaudio

HERE = Path(__file__).parent
PORT = int(os.environ.get("CB_PORT", "8771"))
EXAG = float(os.environ.get("CB_EXAGGERATION", "0.5"))
CFG = float(os.environ.get("CB_CFG", "0.5"))
PITCH = float(os.environ.get("CB_PITCH", "0"))     # semitones, e.g. -2 for a deeper voice (length is kept)
LOCK = threading.Lock()

print("loading Chatterbox on CPU (first run downloads the model, a few GB)...", flush=True)
MODEL = ChatterboxTTS.from_pretrained(device="cpu")
print("ready on port", PORT, flush=True)


def resolve_voice(name):
    if not name or name == "default":
        return None
    p = Path(name)
    if p.suffix.lower() == ".wav" and p.exists():
        return str(p)
    q = HERE / "voices" / (name + ".wav")
    return str(q) if q.exists() else None   # unknown names (like Kokoro's am_eric) fall back to the default voice


def synth(text, voice, speed):
    wav = MODEL.generate(text, audio_prompt_path=resolve_voice(voice), exaggeration=EXAG, cfg_weight=CFG)
    buf = io.BytesIO()
    torchaudio.save(buf, wav.cpu(), MODEL.sr, format="wav")
    data = buf.getvalue()
    f = 2 ** (PITCH / 12.0)
    if abs(speed - 1.0) > 0.01 or abs(f - 1.0) > 0.001:
        sp = min(2.0, max(0.5, speed / f))   # asetrate changes pitch and length; atempo puts the length back, then applies speed
        af = (f"asetrate={int(MODEL.sr * f)},aresample={MODEL.sr}," if abs(f - 1.0) > 0.001 else "") + f"atempo={sp}"
        r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "wav", "-i", "pipe:0", "-af", af,
                            "-f", "wav", "pipe:1"], input=data, capture_output=True)
        if r.returncode == 0 and r.stdout:
            data = r.stdout
    return data


class H(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype="application/json"):
        self.send_response(code); self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)

    def do_GET(self):
        self._send(200, b"{}")   # pipeline doctor pings /openapi.json

    def do_POST(self):
        if not self.path.endswith("/audio/speech"):
            return self._send(404, b"{}")
        try:
            n = int(self.headers.get("Content-Length") or 0)
            req = json.loads(self.rfile.read(n) or b"{}")
            text = (req.get("input") or "").strip()
            if not text:
                return self._send(400, b'{"error":"empty input"}')
            with LOCK:
                data = synth(text, req.get("voice"), float(os.environ.get("CB_SPEED") or req.get("speed") or 1.0))
            self._send(200, data, "audio/wav")
        except Exception as e:
            print("error:", e, flush=True)
            self._send(500, json.dumps({"error": str(e)}).encode())

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
