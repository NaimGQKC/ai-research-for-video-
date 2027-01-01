"""Makes one video in the background and keeps DIR/state.json up to date.  Started by server.py; goes on when the AI program is closed.   run.py DIR SETTINGS.json
One video at a time: the graphics card is locked by a file; the next one waits in line."""
import ctypes, glob, json, os, shutil, subprocess, sys, threading, time
sys.path.append(os.path.dirname(os.path.abspath(__file__))); import mail, night
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import tv_paths
ONE = threading.Lock()
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/social/"
def learn(folder, r):   # real time against the time on the laptop where it was measured: the next video on this computer gets an honest time (server.py pace)
    try: P = json.load(open(folder + "/pace.json", encoding="utf-8"))
    except (OSError, ValueError): P = {}
    k = "nocard" if tv_paths.no_card() else "card"; P[k] = (P.get(k, []) + [round(r, 2)])[-20:] if .05 < r < 40 else P.get(k, [])
    try: open(folder + "/pace.tmp", "w", encoding="utf-8").write(json.dumps(P)); os.replace(folder + "/pace.tmp", folder + "/pace.json")
    except OSError: pass
def note(d, **k):
    with ONE:
        f = d + "/state.json"; s = {}
        for i in range(6):
            try: s = json.load(open(f, encoding="utf-8")); break
            except (OSError, ValueError): time.sleep(.05)
        s.update(k)
        with open(f + ".tmp", "w", encoding="utf-8") as o: json.dump(s, o, ensure_ascii=False); o.flush(); os.fsync(o.fileno())   # on the disk before it takes the old one's place: a power cut leaves the old or the new, not half
        for i in range(20):   # somebody may be reading it at this moment
            try: os.replace(f + ".tmp", f); return
            except PermissionError: time.sleep(.1)
def photos(d, P):
    """Here and not in the connector: the library can take minutes, and a chat program cuts a call after one."""
    if not P: json.dump({}, open(d + "/art/sources.json", "w")); return
    here = lambda n: next((f"art/{n}.{e}" for e in ("jpg", "png") if os.path.exists(f"{d}/art/{n}.{e}")), None); left = [n for n in P if not here(n)]
    for wait in (0, 10):   # one at a time, so that one missing photo does not cost the others
        time.sleep(wait if left else 0)
        for n in list(left):
            try: subprocess.run([sys.executable, H + "photos.py", "get", d, f"{n}={P[n]}"], stdin=subprocess.DEVNULL, capture_output=True, timeout=150, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            except subprocess.TimeoutExpired: pass
            here(n) and left.remove(n)
    S = json.load(open(d + "/story.json", encoding="utf-8")); S["images"] = {k: v if k.startswith("icon_") else here(k) for k, v in S["images"].items() if k.startswith("icon_") or here(k)}
    if left: print("without these photos:", left, flush=True); without(S, set(left))   # their cards stay plain; a video is never lost over a photo (30 December)
    if not os.path.exists(d + "/art/sources.json"): json.dump({}, open(d + "/art/sources.json", "w"))
    json.dump(S, open(d + "/story.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
def unfetched(d):   # also true when the computer stopped halfway through them
    return not os.path.exists(d + "/art/sources.json") or any(not k.startswith("icon_") and not v.startswith("art/") for k, v in json.load(open(d + "/story.json", encoding="utf-8")).get("images", {}).items())
def without(S, gone):
    S["spare"] = [x for x in S.get("spare", []) if x["back"] not in gone]
    for h in [h for k in ("shots", "shots_full", "face_made") for h in S.get(k) or []]:
        if h.get("back") in gone: del h["back"]
        if set(h.get("files") or []) & gone: h["files"] = [f for f in h["files"] if f not in gone]
ES = {"Please plug in the charger": "Conecta el cargador, por favor", "Your video is ready": "Tu vídeo está listo", "The change did not work": "El cambio no ha funcionado", "Your video stopped": "Tu vídeo se ha parado",
      "Your video is still there, as it was before.": "Tu vídeo sigue ahí, como estaba antes.", "Not your fault. Open it again and let it go on.": "No es culpa tuya. Ábrelo otra vez y deja que siga."}
def worded(t):   # in the language the person uses the app in
    try: return ES.get(t, t) if json.load(open(sys.argv[2], encoding="utf-8")).get("lang") == "es" else t
    except (OSError, ValueError, IndexError): return t
def tell(title, text, open_=None):
    """A message from Windows itself, so nobody has to wait or ask."""
    e = lambda x: x.replace("&", "&amp;").replace("<", "&lt;").replace('"', "&quot;"); act = f' activationType="protocol" launch="file:///{e(open_)}"' if open_ else ""
    x = f"<toast{act}><visual><binding template='ToastGeneric'><text>{e(title)}</text><text>{e(text)}</text></binding></visual></toast>"
    if not tv_paths.WIN: return
    ps = "[void][Windows.UI.Notifications.ToastNotificationManager,Windows.UI.Notifications,ContentType=WindowsRuntime];[void][Windows.Data.Xml.Dom.XmlDocument,Windows.Data.Xml.Dom,ContentType=WindowsRuntime];$x=New-Object Windows.Data.Xml.Dom.XmlDocument;$x.LoadXml($env:TV_X);[Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier('{1AC14E77-02E7-4E5D-B744-2EB1AE5198B7}\\WindowsPowerShell\\v1.0\\powershell.exe').Show([Windows.UI.Notifications.ToastNotification]::new($x))"
    try: subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", ps], env=dict(os.environ, TV_X=x), stdin=subprocess.DEVNULL, capture_output=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0), timeout=30)
    except Exception: pass   # a missing message must not spoil a finished video
def undo(d):
    """A change that failed must not leave the person without the video they had: the version before comes back."""
    b = d + "/before"; n = sorted(map(int, os.listdir(b))) if os.path.isdir(b) else []; name = os.path.basename(d)
    if not n or not os.path.exists(f"{b}/{n[-1]}/{name}.mp4") or os.path.exists(f"{d}/{name}.mp4"): return False
    if os.path.exists(d + "/plan_old.json"): os.remove(d + "/plan_old.json")
    for f in os.listdir(f"{b}/{n[-1]}"): shutil.copy(f"{b}/{n[-1]}/{f}", f"{d}/{f}")
    return True
def awake(on):
    """Asks Windows not to fall asleep while a video is made, as a film player does; the screen may go dark. Ends by itself with this program; no setting is changed."""
    if not tv_paths.WIN: return
    return ctypes.windll.kernel32.SetThreadExecutionState(ctypes.c_uint(0x80000001 if on else 0x80000000))
def to_phone(d, out):
    """When the person asked for it: a copy in their own OneDrive folder, which their phone shows.  Read now, because they may have changed it while the video was made."""
    try:
        p = json.load(open(sys.argv[2], encoding="utf-8")).get("phone")
        if p: os.makedirs(p, exist_ok=True); shutil.copy2(out, p)
    except (OSError, ValueError): pass   # the video itself is fine
def email_it(d, out, ok, C, topic):
    """When the person set it up: a letter to themselves, with the film in it if it is small enough."""
    try:
        J = json.load(open(C, encoding="utf-8")); m = J.get("mail")
        if not m: return
        es = json.load(open(d + "/story.json", encoding="utf-8")).get("lang") == "es"
        subject = ("Tu vídeo está listo" if es else "Your video is ready") if ok else ("Tu vídeo se ha parado" if es else "Your video stopped")
        text = (topic + "\n\n" if topic else "") + (("Ábrelo en Videos of you." if es else "Open Videos of you to watch it.") if ok else ("Abre Videos of you para ver qué ha pasado." if es else "Open Videos of you to see what happened."))
        mail.send(m["to"], None if J.get("dry") else mail.unlock(m["secret"]), subject, text, out if ok else None, dry=os.path.dirname(os.path.abspath(C)) + "/mail.eml" if J.get("dry") else None)
        note(d, mail="sent")
    except Exception as e: note(d, mail="failed: " + type(e).__name__)   # the video itself is fine
def my_turn(d, mine):
    """Several videos are waiting: the one asked for first goes first.  One whose program is gone does not hold up the others."""
    up = os.path.dirname(d)
    for x in os.listdir(up):
        try: s = json.load(open(f"{up}/{x}/state.json", encoding="utf-8")); earlier = s.get("state") == "waiting" and (s.get("asked", 0), x) < (mine, os.path.basename(d))
        except (OSError, ValueError, AttributeError): continue
        if not earlier: continue
        try:
            with open(f"{up}/{x}/run.lock", "a+") as f: tv_paths.lock(f); tv_paths.unlock(f)
        except OSError: return False   # its program lives
    return True
def tidy(d):   # a finished video leaves about 0.3 GB behind that nothing reads again: the mouth as it was drawn, before it was pasted.  And of the older versions the last three stay (31 December: 66 GB of drawings had piled up)
    for f in glob.glob(f"{tv_paths.WORK}runs/soc_{os.path.basename(d)}_*/raw.npz"):
        try: os.remove(f)
        except OSError: pass
    V = sorted((x for x in os.listdir(d + "/before") if x.isdigit()), key=int) if os.path.isdir(d + "/before") else []
    for x in V[:-3]: shutil.rmtree(f"{d}/before/{x}", ignore_errors=True)
if __name__ == "__main__":
    d = os.path.abspath(sys.argv[1]).replace("\\", "/"); C = json.load(open(sys.argv[2], encoding="utf-8")); os.environ["PATH"] = C["path"] + os.pathsep + os.environ["PATH"]
    me = open(d + "/run.lock", "a+"); me.seek(0)
    for n in range(8):   # says "alive"; a second runner for the same video leaves.  Tried a few times, because the others look at this lock for a moment
        try: tv_paths.lock(me); break
        except OSError: time.sleep(.2)
    else: sys.exit()
    lock = open(os.path.dirname(d) + "/card.lock", "a+"); mine = json.load(open(d + "/state.json", encoding="utf-8")).get("asked") or time.time(); note(d, state="waiting", asked=mine, pid=os.getpid(), error=None)
    while True:
        try:
            if not my_turn(d, mine): raise OSError
            tv_paths.lock(lock); break
        except OSError: time.sleep(3)
    old = json.load(open(d + "/state.json", encoding="utf-8")); note(d, state="making", started=time.time()); awake(True)
    beat = night.Beat(lambda **k: note(d, **k), old.get("worked", 0), lambda b: tell(worded("Please plug in the charger"), f"Se está haciendo tu vídeo y queda un {b} % de batería. Se va guardando poco a poco, pero un ordenador apagado no puede seguir." if worded("Your video is ready") != "Your video is ready" else f"Your video is being made and the battery has {b} % left. It is saved bit by bit, but a computer that switches off cannot go on.")); beat.start()
    try:
        if shutil.disk_usage(d).free < 1.2e9: raise OSError("the disk is full")
        if os.path.exists(d + "/photos.json") and unfetched(d): photos(d, json.load(open(d + "/photos.json", encoding="utf-8")))
        for low in ("", "1"):   # a crash (the card was full, a driver fault) gets one more try, one step at a time; what is done is kept
            with open(d + "/log_make.txt", "w", encoding="utf-8") as log, tv_paths.Family() as f: rc = f.add(subprocess.Popen([sys.executable, "-u", H + "make.py", d], stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, env=dict(os.environ, PYTHONUTF8="1", PYTHONWARNINGS="ignore", **({"TV_LOW": low} if low else {})), creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0), **tv_paths.tied())).wait()
            if not rc or "no good take" in open(d + "/log_make.txt", encoding="utf-8", errors="replace").read(): break
            shutil.copy(d + "/log_make.txt", d + "/log_make_first.txt")
        out = f"{d}/{os.path.basename(d)}.mp4"; ok = rc == 0 and os.path.exists(out); back = not ok and undo(d)
        ok and old.get("base") and learn(os.path.dirname(d), (old.get("worked", 0) + time.time() - json.load(open(d + "/state.json", encoding="utf-8"))["started"]) / old["base"])
        ok and tidy(d); ok and to_phone(d, out); note(d, state="finished" if ok or back else "failed", undone=back, ended=time.time(), error=None if ok else open(d + "/log_make.txt", encoding="utf-8", errors="replace").read()[-600:]); t = json.load(open(d + "/state.json", encoding="utf-8")).get("topic", ""); email_it(d, out, ok, sys.argv[2], t) if not back else None; tell(worded("Your video is ready" if ok else "The change did not work" if back else "Your video stopped"), t if ok else worded("Your video is still there, as it was before." if back else "Not your fault. Open it again and let it go on."), out if ok or back else None)
        if ok or back:   # the finished video goes to cloud storage, if there is one.  After the state says finished: the stored copy must say so too
            clip = json.load(open(d + "/story.json", encoding="utf-8")).get("person"); who = next((k for k, p in C.get("people", {}).items() if clip in (k, p.get("clip"))), None); who and tv_paths.in_store("keep", who)
    except BaseException as e: note(d, state="failed", ended=time.time(), error=repr(e)); raise
    finally: beat.stop(); awake(False); tv_paths.unlock(lock)
