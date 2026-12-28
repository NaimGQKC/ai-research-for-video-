"""Other voices for the social clip than our own model (doc 89).  Used by voice_lines.py.
"voice": {"by": "elevenlabs", "voice_id": "..."} in story.json: the person's own ElevenLabs account speaks the lines.  They make the clone on ElevenLabs' site; only the text of the lines goes there.
   optional: "model" (eleven_v4), "stability" (0 to 1, lower is livelier), "takes" (2; every take costs credits).  A scene may have "say_as": the line with stage directions such as [excited]; captions keep "say".
   The key is read from the environment variable ELEVENLABS_API_KEY and is never written to a file or a log.
"voice": {"by": "me", "file": "recording.m4a"}: the person reads the whole text once (at most 28 s); it is cut into the lines by itself.  Nothing is generated, so it is exactly their voice."""
import json, os, subprocess, sys, time, urllib.error, urllib.request, wave
import numpy as np
class ElevenLabs:
    def __init__(s, v, lang, base="https://api.elevenlabs.io"):
        s.v, s.lang, s.base, s.sent = v, lang, base, 0; s.key = os.environ.get("ELEVENLABS_API_KEY", "")
        if not s.key: sys.exit("ElevenLabs is chosen as the voice, but the environment variable ELEVENLABS_API_KEY is not set")
        if not v.get("voice_id"): sys.exit("ElevenLabs is chosen as the voice, but story.json has no voice_id")
    def __enter__(s): return s
    def __exit__(s, *_): print(f"ElevenLabs: {s.sent} characters sent", flush=True)
    def __call__(s, text, out, seed):
        m = s.v.get("model", "eleven_v4"); st = float(s.v.get("stability", .5))   # v3 and v4 speak through the dialogue address, the older models through the plain one
        if m.startswith(("eleven_v3", "eleven_v4")): path, b = "/v1/text-to-dialogue", {"inputs": [{"text": text, "voice_id": s.v["voice_id"]}], "settings": {"stability": st}, "language_code": s.lang}
        else: path, b = "/v1/text-to-speech/" + urllib.request.quote(s.v["voice_id"], safe=""), {"text": text, "voice_settings": {"stability": st}}
        b.update(model_id=m, seed=seed)
        for n in range(4):
            try: x = urllib.request.urlopen(urllib.request.Request(s.base + path + "?output_format=pcm_24000", json.dumps(b).encode(), {"Content-Type": "application/json", "xi-api-key": s.key}), timeout=120).read(); break
            except urllib.error.HTTPError as e:
                if e.code in (429, 500, 502, 503) and n < 3: time.sleep(2 ** n); continue
                sys.exit(f"ElevenLabs answered {e.code}: " + e.read().decode(errors="replace")[:400].replace(s.key, "***"))
            except urllib.error.URLError as e: sys.exit(f"ElevenLabs cannot be reached: {e.reason}")
        if len(x) < 4800: sys.exit("ElevenLabs sent back no sound")
        s.sent += len(text); w = wave.open(out, "wb"); w.setparams((1, 2, 24000, 0, "NONE", "")); w.writeframes(x[:len(x) // 2 * 2]); w.close()
def recording(K, v, scenes, D, lang):   # cuts one recording into the lines, at the quietest spot between two of them
    import word_times as X
    f = v["file"] if os.path.isabs(v["file"]) else os.path.join(D, v["file"]); t = os.path.join(D, "takes", "recording.wav"); subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f, "-vn", "-ac", "1", "-ar", "24000", "-c:a", "pcm_s16le", t], check=True, stdin=subprocess.DEVNULL)
    w = wave.open(t); y = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float); w.close(); sr = 24000
    if len(y) / sr > 28: sys.exit(f"the recording is {len(y) / sr:.0f} s long; at most 28 s fit")
    say = " ".join(s["say"] for s in scenes); ok, like, h = K(t, say); print("recording: words " + ("right" if ok else "differ from the script, heard: " + h), flush=True)
    a, b = K.N(h).split(), K.N(say).split(); import difflib; r = difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()
    if r < .85: sys.exit(f"the recording does not say the script (only {r:.0%} of the words agree)")
    T = X.times(K.P, K.M, t, say, lang); cut, k = [max(0, int((T[0][1] - .1) * sr))], 0; h = sr // 100
    for s in scenes[:-1]:
        k += len(s["say"].split()); p, q = int((T[k - 1][2] - .06) * sr), int((T[k][1] + .04) * sr); e = [(y[j:j + 2 * h] ** 2).mean() for j in range(p, max(p + 1, q - h), h)]; cut.append(p + int(np.argmin(e)) * h + h)
    cut.append(min(len(y), int((T[-1][2] + .4) * sr)))
    for s, p, q in zip(scenes, cut, cut[1:]):
        o = f"{D}/{s['id']}.wav"; w = wave.open(o, "wb"); w.setparams((1, 2, sr, 0, "NONE", "")); w.writeframes(y[p:q].round().astype(np.int16).tobytes()); w.close(); import voice_take as V; V.fade(o); print(s["id"], f"{(q - p) / sr:.2f} s", flush=True)
