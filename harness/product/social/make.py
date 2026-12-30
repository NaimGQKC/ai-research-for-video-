"""Text to finished social video, one command.  musetalk python.   make.py DIR       (DIR/story.json: the lines and the shots; see example_story.json)
Graphics card: voice, then lips.  Processor at the same time: sound, captions and graphics (they need the words, not the lips) and pasting each face clip as soon as its lips are drawn; then one last pass that cuts and writes the file.
story["hooks"] = ["a", "a2", ...]: opening lines that replace each other; every one becomes its own finished video, the rest is shared.  Prints what each step took.  The lip program loads while the voice is being made and then waits for its job.  A step whose files exist is skipped, except the edit."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import tv_paths
import json, os, re, subprocess, sys, threading, time
import facetime
LOW = tv_paths.no_card()   # no graphics card (found by itself; LS_CPU=1 or 0 decides): one step at a time, so that only one model is in memory (doc 103)
R = tv_paths.REPO; W = tv_paths.WORK; H = R + "harness/product/social/"; D = os.path.abspath(sys.argv[1]).replace("\\", "/"); LP = tv_paths.LIPS_PY; ME = sys.executable; T0 = time.time(); LOG = []
E = dict(os.environ, PYTHONUTF8="1", PYTHONWARNINGS="ignore", LS_FACE=os.environ.get("LS_FACE", "free")); NULL = subprocess.DEVNULL
STEPS = LOW or os.environ.get("TV_LOW") == "1"   # one step at a time, also with a card: the second try of connector/run.py after a crash
if LOW: E["CUDA_VISIBLE_DEVICES"] = "-1"
if LOW and "LS_TINY" not in E and os.path.isdir(W + "small/taesd"): E["LS_TINY"] = W + "small/taesd"   # turning the drawing into pictures with the tiny picture maker, colour-matched to the normal one: 1 s a picture instead of 10 (doc 103); LS_TINY= (empty) turns it off
def start(name, cmd, log, **k):
    j = dict(name=name, t=time.time(), log=log, p=subprocess.Popen(cmd, stdin=NULL, stdout=open(log, "w", encoding="utf-8"), stderr=subprocess.STDOUT, **{"env": E, **k}))
    j["w"] = threading.Thread(target=lambda: (j["p"].wait(), j.update(e=time.time())), daemon=True); j["w"].start(); return j   # notes the real end, also when nobody is waiting for it yet
def end(j):
    j["w"].join(); rc = j["p"].returncode; LOG.append((j["name"], j["t"] - T0, j["e"] - T0)); print(f"{j['name']:28} {j['e'] - j['t']:6.0f} s", flush=True)
    if rc: job([]); sys.exit(f"{j['name']} failed, see {j['log']}:\n" + "\n".join(open(j["log"], encoding="utf-8", errors="replace").read().splitlines()[-12:]))
JOB = D + "/lips_now.json"
def job(c): json.dump(c, open(JOB + ".tmp", "w")); os.replace(JOB + ".tmp", JOB)   # an empty job lets the waiting lip program stop by itself
def lips_on(): return start("lips", [ME, R + "harness/overnight/guard.py", "--", LP, R + "harness/eval/profile_latentsync.py", JOB], D + "/log_lips.txt", cwd=W + "LatentSync16", env=dict(E, LS_WAIT="900", PYTHONPATH=W + "LatentSync16", LS_CONFIG="configs/unet/stage2_512.yaml", LS_CKPT="checkpoints/latentsync_unet.pt", LS_SMALL=W + "small/unet_q8.pt", LS_VAE=W + "small/vae16"))
S = json.load(open(D + "/story.json", encoding="utf-8")); ids = [s["id"] for s in S["scenes"]]; lips = None
if os.path.exists(JOB): os.remove(JOB)
SAID = D + "/said.json"; now = {s["id"]: s["say"] + (f"#{s['again']}" if s.get("again") else "") for s in S["scenes"] if s.get("say")}; old = json.load(open(SAID, encoding="utf-8")) if os.path.exists(SAID) else {}; how = json.dumps([S.get("voice", {"by": "ours"}), S.get("level", "normal")] + ([S["opening_sample"]] if S.get("opening_sample") else []), sort_keys=True); other = bool(old) and old.pop("_how", json.dumps([{"by": "ours"}, "normal"])) != how; made = {s["id"] for s in S["scenes"] if not s.get("voice")}; stale = [i for i in now if i in old and i in made and (other or old[i] != now[i])]   # another voice or level: all lines again
FACES = [[h["at"], h["show"] in ("face", "split")] for h in facetime.written(S)]; FACES = json.dumps([FACES, S["face_seconds"]] if S.get("face_seconds") else FACES); cut = bool(old) and old.pop("_faces", FACES) != FACES
if stale or cut:   # a line has other words, or "again" went up (same words, new takes), or the face is shown at other places: only that is made again; the other lines keep their voice, word times and drawn faces (doc 96)
    import glob; print("another voice or level, all made again" if other else "made again: " + (", ".join(stale) or "where the face is shown")); kill = lambda q: [os.remove(f) for f in q if os.path.exists(f)]
    for i in stale: kill([f"{D}/{i}.wav", f"{D}/{i}_long.wav"] + glob.glob(f"{D}/takes/{i}_*.wav"))
    if other: kill(glob.glob(D + "/*_face.mp4") + [D + "/words.json", D + "/plan_old.json"])
    else:
        if stale and os.path.exists(D + "/words.json"): w = json.load(open(D + "/words.json", encoding="utf-8")); json.dump({i: x for i, x in w.items() if i not in stale}, open(D + "/words.json", "w", encoding="utf-8"), indent=0)
        q = D + "/plan.json" if os.path.exists(D + "/plan.json") else D + "/plan_old.json"   # the second one: stopped halfway last time
        if os.path.exists(q): v = json.load(open(q)); json.dump({c: dict(x, parts=p) for c, x in v.items() for p in [[z for z in x["parts"] if z["line"] not in stale]] if p and os.path.exists(f"{D}/{c}_face.mp4")}, open(D + "/plan_old.json", "w"))
    kill([D + "/plan.json", D + "/lips.json"])
json.dump(dict(now, _how=how, _faces=FACES), open(SAID, "w", encoding="utf-8"), ensure_ascii=False)
if not os.path.exists(D + "/plan.json") and not STEPS: lips = lips_on()
if not all(os.path.exists(f"{D}/{i}.wav") for i in ids): end(start("voice", [LP, H + "voice_lines.py", D], D + "/log_voice.txt"))
if not os.path.exists(D + "/words.json") or set(now) - set(json.load(open(D + "/words.json", encoding="utf-8"))): end(start("word times", [LP, H + "word_times.py", D], D + "/log_words.txt"))
if not os.path.exists(D + "/plan.json"): end(start("shorten pauses", [ME, H + "pauses.py", D], D + "/log_pauses.txt")); end(start("trim line ends", [ME, H + "tails.py", D], D + "/log_tails.txt"))
if not os.path.exists(D + "/plan.json"): q = facetime.on_disk(D); q and print(q, flush=True)
if not os.path.exists(D + "/plan.json"): end(start("choose footage", [ME, H + "lips.py", "plan", D], D + "/log_plan.txt"))
HK = S.get("hooks") or [None]; tag = lambda h: f"_{h}" if h else ""; arg = lambda h: [h] if h else []; early = []
def edit():   # everything that does not need the lips
    for h in HK: early.append(start("sound" + tag(h), [ME, H + "build.py", D, "time", *arg(h)], f"{D}/log_time{tag(h)}.txt")); early[-1]["w"].join(); early.append(start("graphics" + tag(h), ["node", H + "overlay.mjs", D, f"{D}/ov{tag(h)}.mkv", *arg(h)], f"{D}/log_overlay{tag(h)}.txt")); early[-1]["w"].join()
ed = threading.Thread(target=edit); ed.start(); STEPS and ed.join(); C = json.load(open(D + "/lips.json")); left = [c["name"].rsplit("_", 1)[1] for c in C if not os.path.exists(f"{D}/{c['name'].rsplit('_', 1)[1]}_face.mp4")]
if left:
    job([c for c in C if c["name"].rsplit("_", 1)[1] in left]); log = D + "/log_lips.txt"; lips = lips or lips_on(); paste, todo = [], set(left)
    if LOW: end(lips); [end(start("paste " + l, [ME, H + "lips.py", "paste", D, l], f"{D}/log_paste_{l}.txt")) for l in sorted(todo)]; todo.clear()
    while todo:
        x = open(log, encoding="utf-8", errors="replace").read()
        for l in sorted(todo):
            if re.search(rf"PROFILE soc_{os.path.basename(D)}_{l} start_alloc", x): paste.append(start("paste " + l, [ME, H + "lips.py", "paste", D, l], f"{D}/log_paste_{l}.txt")); todo.discard(l)
        if todo and lips["p"].poll() is not None: sys.exit("lips failed, see " + log + "\n" + x[-900:])
        time.sleep(.5)
    end(lips); [end(j) for j in paste]
elif lips: job([])
ed.join(); [end(j) for j in early]
if any("into" in v for v in json.load(open(D + "/plan.json")).values()): end(start("patch redrawn face", [ME, H + "lips.py", "splice", D], D + "/log_splice.txt"))   # fix.py
base = f"{D}/{os.path.basename(D)}"
for h in HK: end(start("cut and export" + tag(h), [ME, H + "build.py", D, f"{base}{tag(h)}.mp4", *arg(h)], f"{D}/log_build{tag(h)}.txt")); os.remove(f"{D}/ov{tag(h)}.mkv")   # about 1 GB of see-through pictures
for h in HK: print(subprocess.run([ME, H + "check.py", D, *arg(h)], capture_output=True, text=True, env=E).stdout)
print(f"{'ALL':28} {time.time() - T0:6.0f} s  -> {base}*.mp4"); open(D + "/times.txt", "w").write("\n".join(f"{n},{a:.0f},{b:.0f}" for n, a, b in LOG) + f"\nall,0,{time.time() - T0:.0f}\n")
