"""One film of a person in, everything the video maker needs out.  latentsync16 python, processor; the voice test at the end uses the graphics card if there is one.
person_add.py DIR            DIR/ask.json: {"id", "film", "name", "of": id of a stored person who only gets a voice in another language, or ""}
person_add.py DIR            with "energy": true in ask.json: a short second recording, excited; it becomes the sample of the opening lines (trial 49, doc 106: that trick made the openings strong)
person_add.py DIR again      "that's not me": the voice from the next best part of the film
DIR/state.json: {"state": "working" | "ready" | "failed", "step": ..., "why": code of the reason, "tips": [codes]}.  A reason stops it, a tip does not.  The person hears the result and says yes before anything is stored as theirs (app.py)."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import tv_paths
import contextlib, json, msvcrt, shutil, subprocess, threading, time, wave, numpy as np
D = os.path.abspath(sys.argv[1]).replace("\\", "/"); W = tv_paths.WORK; R = tv_paths.REPO + "harness/"; ASK = json.load(open(D + "/ask.json", encoding="utf-8")); I = ASK["id"]; SR = 24000
if ASK.get("path"): os.environ["PATH"] = ASK["path"] + os.pathsep + os.environ["PATH"]; os.environ["PYTHONWARNINGS"] = "ignore"; L = open(D + "/log.txt", "a", encoding="utf-8", buffering=1); os.dup2(L.fileno(), 1); os.dup2(L.fileno(), 2); sys.stdout = sys.stderr = L   # started by the app: no window, no PATH of its own
TEST = dict(en="Hi, this is my copy talking. I never said these words out loud.", es="Hola, esta es mi copia. Yo nunca he dicho estas palabras en voz alta.")
def state(**k):
    with ONE: keep(k)
def beat():   # "still alive": a long film on a slow computer can take many minutes in one step
    while True: time.sleep(20); state()
def keep(k):
    f = D + "/state.json"; s = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {}; s.update(k, t=time.time())
    with open(f + ".tmp", "w", encoding="utf-8") as o: json.dump(s, o, ensure_ascii=False)
    for _ in range(20):
        try: return os.replace(f + ".tmp", f)
        except PermissionError: time.sleep(.1)
ONE = threading.Lock()
class No(Exception): pass   # No("code")
def ff(*a): return subprocess.run(["ffmpeg", "-y", "-v", "error", *a], stdin=subprocess.DEVNULL, capture_output=True)
def look(f):   # the file: seconds, sound, kind of colour
    r = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", f], stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8")
    try: J = json.loads(r.stdout); V = next(s for s in J["streams"] if s["codec_type"] == "video" and not s.get("disposition", {}).get("attached_pic"))
    except (ValueError, KeyError, StopIteration): raise No("not_a_film")
    return V, any(s["codec_type"] == "audio" for s in J["streams"])
def sdr(V):   # phones film in a brighter kind of colour (HLG or PQ); shown as it is, it looks grey.  A table made here turns it into the usual kind
    k = V.get("color_transfer")
    if k not in ("arib-std-b67", "smpte2084"): return ""
    n = 33; g = np.linspace(0, 1, n); f = D + "/colour.cube"
    if k == "arib-std-b67": lin = np.where(g <= .5, g ** 2 / 3, (np.exp((g - .55991073) / .17883277) + .28466892) / 12); gain = 1000 ** .2 * 1000 / 1000
    else: q = np.maximum(g, 0) ** (1 / 78.84375); lin = (np.maximum(q - .8359375, 0) / (18.8515625 - 18.6875 * q)) ** (1 / .1593017578125) * 10
    B, G, Q = np.meshgrid(lin, lin, lin, indexing="ij"); X = np.stack([Q, G, B], -1).reshape(-1, 3)   # red runs fastest in this kind of file
    if k == "arib-std-b67": X = X * np.maximum(X @ [.2627, .678, .0593], 1e-6)[:, None] ** .2
    X = X @ np.array([[1.6605, -.5876, -.0728], [-.1246, 1.1329, -.0083], [-.0182, -.1006, 1.1187]]).T; X = np.maximum(X * 1000 / 203, 0)   # 203 = the brightness of white paper in such films
    m = np.maximum(X.max(1, keepdims=True), 1e-6); t = np.where(m <= .7, m, .7 + .3 * (1 - np.exp(-(m - .7) / .3))); X = X * t / m; X = np.where(X < .018, 4.5 * X, 1.099 * np.maximum(X, 1e-9) ** .45 - .099).clip(0, 1)
    open(f, "w").write(f"LUT_3D_SIZE {n}\n" + "\n".join("%.5f %.5f %.5f" % tuple(x) for x in X)); return "lut3d=file='" + f.replace(":", "\\:") + "',"
def bars(ims):   # black strips round a film (a camera that sends another shape, a film out of an editing app): the part that holds a picture, as (x0, x1, y0, y1)
    M = np.max([im.max(2) for im in ims], 0); h, w = M.shape; out = []
    for n, v in ((w, np.percentile(M, 98, 0)), (h, np.percentile(M, 98, 1))):
        lit = np.flatnonzero(v > 24); a, b = (int(lit[0]), int(lit[-1]) + 1) if len(lit) else (0, n); a, b = (a + 2 if a else 0), (b - 2 if b < n else n); out += [a, b] if b - a > .3 * n else [0, n]
    return out
def picture(film, V):
    """Upright, 720 x 1280, 25 pictures a second, cut to the longest stretch in which the face is seen."""
    import cv2; sys.path.insert(0, R + "product"); from landmarks_mp import LandmarksMP
    state(step="light"); col = sdr(V); s = D + "/look_%03d.jpg"; ff("-t", "120", "-i", film, "-vf", f"fps=1,{col}scale=-2:'min(960,ih)'", s); F = sorted(x for x in os.listdir(D) if x.startswith("look_")); P, tips = [], []
    if len(F) < 12: raise No("too_short")
    with LandmarksMP(static=True) as det:
        for x in F: im = cv2.imread(f"{D}/{x}"); P.append((im, det(im)))
    [os.remove(f"{D}/{x}") for x in F]; ok = [(im, p) for im, p in P if p is not None]; print("face in", len(ok), "of", len(P), "looks")
    if len(ok) < max(10, .3 * len(P)): raise No("no_face")
    H, W0 = ok[0][0].shape[:2]; l, r_, t_, b_ = bars([im for im, _ in P]); w, h = r_ - l, b_ - t_; (l, t_) != (0, 0) or (w, h) != (W0, H) and print("black strips cut off:", l, W0 - r_, t_, H - b_); wide = np.median([np.linalg.norm(p[0] - p[16]) for _, p in ok]); cx, cy = np.median([p[:, 0].mean() for _, p in ok]), np.median([p[:, 1].mean() for _, p in ok])
    light = np.median([im[max(0, int(p[:, 1].min())):int(p[:, 1].max()), max(0, int(p[:, 0].min())):int(p[:, 0].max())].mean() for im, p in ok]); cw, ch = (h * 9 / 16, h) if w / h > 9 / 16 else (w, w * 16 / 9)
    if light < 45: raise No("dark")
    if light < 75: tips.append("dark")
    if wide / cw < .16: raise No("far")
    if wide / cw > .85: raise No("near")   # ear to ear hardly fits into an upright picture
    if wide / cw > .65: tips.append("near")
    if wide / cw < .24: tips.append("far")
    x0, y0 = min(max(cx - cw / 2, l), r_ - cw) / W0, min(max(cy - ch * .42, t_), b_ - ch) / H; print("light", round(light), "face", round(wide / cw, 2), "of the width; cut at", round(x0, 2), round(y0, 2))
    state(step="picture"); c = f"{W}store/{I}_all.mp4"; os.makedirs(W + "store", exist_ok=True)
    r = ff("-t", "120", "-i", film, "-map", "0:v:0", "-vf", f"{col}crop=iw*{cw / W0:.5f}:ih*{ch / H:.5f}:iw*{x0:.5f}:ih*{y0:.5f},scale=720:1280:flags=lanczos,setsar=1,fps=25,format=yuv420p", "-an", "-c:v", "libx264", "-preset", "fast", "-crf", "10", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", c)
    if r.returncode: print(r.stderr[-800:]); raise No("not_a_film")
    state(step="face"); cap = cv2.VideoCapture(c); L, t = [], time.time()
    with LandmarksMP() as det:
        while True:
            g, f = cap.read()
            if not g: break
            L.append(det(f))
            if len(L) % 50 == 0 and time.time() - t > 5: t = time.time(); state(step="face")
    cap.release(); has = np.array([p is not None for p in L]); e = np.flatnonzero(np.diff(np.r_[False, ~has, False].astype(int))); hole = has.copy()
    for a, b in zip(e[::2], e[1::2]):   # a few lost pictures are filled with the one before
        if b - a <= 6 and a > 0 and b < len(L): hole[a:b] = True
    e = np.flatnonzero(np.diff(np.r_[False, hole, False].astype(int))); a, b = max(zip(e[::2], e[1::2]), key=lambda x: x[1] - x[0]) if len(e) else (0, 0); a, b = int(a), int(b); print("longest stretch with a face", a, b, "of", len(L))
    if b - a < 15 * 25: raise No("face_lost" if len(L) >= 20 * 25 else "too_short")
    b = min(b, a + 90 * 25); out = f"{W}store/{I}_film.mp4"; Q = L[a:b]
    for k in range(1, len(Q)): Q[k] = Q[k] if Q[k] is not None else Q[k - 1]
    if ff("-i", c, "-vf", f"select=between(n\\,{a}\\,{b - 1}),setpts=N/25/TB", "-an", "-r", "25", "-c:v", "libx264", "-preset", "fast", "-crf", "10", "-pix_fmt", "yuv420p", out).returncode: raise RuntimeError("cut")
    os.remove(c); n = int(cv2.VideoCapture(out).get(7)); assert n == len(Q), (n, len(Q)); os.makedirs(W + "seam/dump", exist_ok=True); np.savez(f"{W}seam/dump/{I}.npz", real_lm=np.array(Q).round().astype(np.int32), start=0, fps=25.0, video=out); ff("-ss", "2", "-i", out, "-vf", "scale=540:-2", "-frames:v", "1", D + "/still.jpg"); return out, n / 25, tips
def put(f, y):
    with wave.open(f, "wb") as w: w.setparams((1, 2, SR, 0, "NONE", "")); w.writeframes((y.clip(-1, 1) * 32767).astype(np.int16).tobytes())
def sound(film):
    """The parts of the film that could stand for the voice, best first: 9 to 17 seconds between two pauses."""
    state(step="sound"); r = subprocess.run(["ffmpeg", "-v", "error", "-t", "180", "-i", film, "-map", "0:a:0", "-af", "highpass=f=60", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], stdin=subprocess.DEVNULL, capture_output=True); y = np.frombuffer(r.stdout, np.float32).copy(); h = SR // 50; n = len(y) // h; tips = []
    if n < 50 * (6 if ASK.get("energy") else 10): raise No("too_short")
    db = 20 * np.log10(np.sqrt((y[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-7); top = np.quantile(db, .95); low = np.quantile(db, .05); print(f"loud {top:.0f} dB, quiet {low:.0f} dB")
    if top < -55: raise No("no_sound")
    if top - low < 12: raise No("noisy")
    if top - low < 24: tips.append("noisy")
    if (abs(y) > .985).mean() > .0005: tips.append("too_loud")
    y *= min(10 ** ((-17 - top) / 20), .97 / max(1e-6, float(np.quantile(abs(y), .9999)))); talk = db > max(top - 26, low + 6); e = np.flatnonzero(np.diff(np.r_[False, ~talk, False].astype(int))); G = [(int(a), int(b)) for a, b in zip(e[::2], e[1::2]) if b - a >= 9]   # pauses from 0.18 s
    talk_s = talk.sum() / 50; print("speech", round(talk_s), "s,", len(G), "pauses")
    X = ASK.get("energy"); lo, hi, want = (5, 17, 15) if X else (9, 17, 13)
    if talk_s < (5 if X else 12): raise No("little_speech")
    a, b = np.flatnonzero(talk)[[0, -1]]; put(f"{W}voice/ref/{I}_all.wav", y[max(0, a - 5) * h:(b + 6) * h]); ed = [(max(0, a - 5), a)] + G + [(b, b + 5)]; C = []
    for i, (_, s) in enumerate(ed[:-1]):   # from the end of a pause to the start of another one
        for q, _ in ed[i + 1:]:
            if lo * 50 <= q - s <= hi * 50: C.append((max(0, s - 4), q + 5))
    if not C: C = [(s, s + 14 * 50) for s in range(int(a), max(int(a) + 1, int(b) - 14 * 50), 6 * 50)]   # somebody who never pauses
    C.sort(key=lambda c: abs(c[1] - c[0] - want * 50)); keep = []
    for c in C:   # up to six that overlap little
        if all(min(c[1], k[1]) - max(c[0], k[0]) < .55 * (c[1] - c[0]) for k in keep): keep.append(c)
        if len(keep) == 6: break
    for k, (s, q) in enumerate(keep): put(f"{D}/part{k}.wav", y[s * h:q * h])
    return len(keep), tips
def listen(n):
    """What is said in each part, and in which language; the liveliest first (docs 58, 90: the copy talks the way its sample does)."""
    state(step="listen"); sys.path[:0] = [R + "eval", R + "product", R + "product/social"]; import torch, voice_cam as C, shrink_whisper as S, voice_lines as V; from transformers import WhisperProcessor
    P = WhisperProcessor.from_pretrained(S.SRC); M = S.load(W + "small/whisper_small_q8.pt").float(); T, votes = [], []; G = M.generation_config.lang_to_id
    for k in range(n):
        x = P(C.wav(f"{D}/part{k}.wav"), sampling_rate=16000, return_tensors="pt").input_features.to(M.device, M.dtype)
        with torch.no_grad():
            z = M(x, decoder_input_ids=torch.tensor([[M.generation_config.decoder_start_token_id]])).logits[0, -1]; best = max(G, key=lambda q: float(z[G[q]]))[2:-2]; votes.append(best); l = "es" if float(z[G["<|es|>"]]) > float(z[G["<|en|>"]]) else "en"; T.append((l, P.batch_decode(M.generate(x, task="transcribe", language=l), skip_special_tokens=True)[0].strip()))
        state(step="listen"); print(k, best, len(T[-1][1].split()), "words")
    if sum(v in ("en", "es") for v in votes) * 2 < n: raise No("language")
    lang = max(("en", "es"), key=votes.count); ok = [k for k in range(n) if T[k][0] == lang and len(T[k][1].split()) >= (9 if ASK.get("energy") else 14)]
    if not ok: raise No("little_speech")
    Z = V.lively([f"{D}/part{k}.wav" for k in ok]); ok.sort(key=lambda k: -Z[f"{D}/part{k}.wav"][1]); print("liveliness", {k: round(Z[f"{D}/part{k}.wav"][1], 1) for k in ok}); return lang, [dict(part=k, text=T[k][1]) for k in ok]
@contextlib.contextmanager
def card():
    """One thing at a time on the graphics card: the lock of connector/run.py.  A video that is being made goes first."""
    with open(os.path.dirname(os.path.dirname(D)) + "/card.lock", "a+") as f:
        while True:
            try: f.seek(0); msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1); break
            except OSError: state(step="queue"); time.sleep(3)
        try: yield
        finally: f.seek(0); msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)
def speak(lang, parts):
    x = D + "/energy/state.json"; hot = {}
    for _ in range(120):   # the excited recording is being read at the same time by another run of this program
        s = json.load(open(x, encoding="utf-8")) if os.path.exists(x) else {}
        if s.get("state") != "working": break
        time.sleep(1); state(step="voice")
    if s.get("state") == "ready" and s.get("lang") == lang: hot = dict(opening_sample=s["sample"])
    with card(): return speak_now(lang, parts, hot)   # after the wait above, never before it: both could wait for ever
def speak_now(lang, parts, hot):
    """The first sentence of the copy.  A part whose copy cannot say the test clearly is passed over."""
    for i, p in enumerate(parts):
        state(step="voice"); ref = f"{I}_{lang}"; shutil.copy(f"{D}/part{p['part']}.wav", f"{W}voice/ref/{ref}.wav"); open(f"{W}voice/ref/{ref}.txt", "w", encoding="utf-8").write(p["text"]); os.path.exists(f"{W}voice/ref/{I}_all.wav") and shutil.copy(f"{W}voice/ref/{I}_all.wav", f"{W}voice/ref/{ref}_full.wav"); t = D + "/try"
        if os.path.isdir(t): shutil.rmtree(t)   # the test sentence of the part before, made by this program
        os.makedirs(t); json.dump(dict(scenes=[dict(id="a", say=TEST[lang])], sample=ref, lang=lang, level="light", kind="own", **hot), open(t + "/story.json", "w", encoding="utf-8")); tv_paths.no_card()
        fam = tv_paths.Family().__enter__(); go = fam.add(subprocess.Popen([sys.executable, R + "product/social/voice_lines.py", t], stdin=subprocess.DEVNULL, stdout=open(t + "/log.txt", "w", encoding="utf-8"), stderr=subprocess.STDOUT, env=dict(os.environ, PYTHONUTF8="1", PYTHONWARNINGS="ignore"), creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))); s = time.time()
        while go.poll() is None:
            time.sleep(1)
            if int(time.time() - s) % 20 == 0: state(step="voice")
        fam.__exit__()
        print(open(t + "/log.txt", encoding="utf-8", errors="replace").read()[-1500:])
        if os.path.exists(t + "/a.wav"): return ref, parts[i + 1:]
    raise No("voice")
if __name__ == "__main__":
    threading.Thread(target=beat, daemon=True).start()
    try:
        if sys.argv[2:] == ["again"]: s = json.load(open(D + "/state.json", encoding="utf-8")); ref, rest = speak(s["lang"], s["rest"]); state(state="ready", sample=ref, rest=rest, left=len(rest)); sys.exit()
        film = ASK["film"]; state(state="working", step="open", why=None, tips=[]); V, talks = look(film)
        if not talks: raise No("no_sound")
        out, sec, tips = (None, None, []) if ASK.get("of") or ASK.get("energy") else picture(film, V); state(tips=tips); n, more = sound(film); lang, parts = listen(n); state(tips=tips + more, lang=lang)
        if ASK.get("energy"):   # nothing to listen to: it is heard in the first sentence of every video
            ref = f"{I}_{lang}"; shutil.copy(f"{D}/part{parts[0]['part']}.wav", f"{W}voice/ref/{ref}.wav"); open(f"{W}voice/ref/{ref}.txt", "w", encoding="utf-8").write(parts[0]["text"]); os.remove(f"{W}voice/ref/{I}_all.wav"); os.path.exists(film) and os.remove(film); state(state="ready", sample=ref); print("ready"); sys.exit()
        ref, rest = speak(lang, parts)
        state(state="ready", sample=ref, rest=rest, left=len(rest), film=out, seconds=sec); os.path.exists(film) and os.remove(film); print("ready")   # their film is stored in the form that is used; the copy handed in is not kept
    except No as e: print("NO:", e); state(state="failed", why=str(e))
    except Exception: import traceback; traceback.print_exc(); state(state="failed", why="fault"); sys.exit(1)
