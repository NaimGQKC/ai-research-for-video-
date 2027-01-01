"""The app: a window on the person's own computer.  Film yourself once, type, get a video.   app.py [--no-window] [--port 8717]      needs the same Python as connector/server.py
It is a small web page served to this computer only (127.0.0.1).  All the work is done by the parts that exist already: connector/server.py plans, starts and changes videos, person_add.py turns a film into a stored person.
People: SETTINGS.json (the same file as the connector's).  A film being checked: VIDEOS/people/ID/state.json."""
import os, sys; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(H), os.path.dirname(H) + "/connector"]; import tv_paths
from concurrent import futures
import difflib, filecmp, glob, hashlib, json, mimetypes, re, secrets, shutil, smtplib, socket, subprocess, threading, time, urllib.parse, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import mail, night, server as S, writer; facetime = S.facetime
os.environ["PATH"] = S.ENV["PATH"]   # Windows looks for ffmpeg on our own path, not on the one handed to the child
from mcp.server.fastmcp.exceptions import ToolError
OUT = S.OUT; PEOPLE = OUT + "/people"; PICS = OUT + "/pictures"; TOKEN = secrets.token_urlsafe(16); DRY = S.C.get("dry"); ONE = threading.RLock()
WEIGHTS = dict(feather=dict(quality="light", mouth_passes=1, face_seconds=6), middle=dict(quality="normal"), heavy=dict(quality="best", mouth_passes=4))
class Stop(Exception): pass   # Stop("code"): the page has the sentence for it, in the person's language
def read(f, other=None):
    try:
        with open(f, encoding="utf-8") as x: return json.load(x)
    except (OSError, ValueError): return other
def write(f, x):
    os.makedirs(os.path.dirname(f), exist_ok=True)
    t = f"{f}.{threading.get_ident()}.tmp"
    with open(t, "w", encoding="utf-8") as o: json.dump(x, o, indent=1, ensure_ascii=False); o.flush(); os.fsync(o.fileno())
    for _ in range(20):
        try: return os.replace(t, f)
        except PermissionError: time.sleep(.1)
    raise OSError("busy: " + f)
def folder(i):
    if not re.fullmatch(r"[a-z0-9-]{3,90}", i or "") or not os.path.isfile(f"{OUT}/{i}/state.json"): raise Stop("no_video")
    return f"{OUT}/{i}"
def ffmpeg(*a): return subprocess.run(["ffmpeg", "-y", "-v", "error", *a], env=S.ENV, stdin=subprocess.DEVNULL, capture_output=True, creationflags=S.HIDE, timeout=90).returncode == 0
def bin_(*paths):   # to the Windows bin, never deleted for good
    P = [p for p in paths if os.path.exists(p)]
    if not P: return
    if not tv_paths.WIN: return [shutil.rmtree(p) if os.path.isdir(p) else os.remove(p) for p in P]   # a server has no bin: "forget me" means gone
    ps = "Add-Type -AssemblyName Microsoft.VisualBasic; foreach ($p in ($env:TV_P -split '\\|')) { if (Test-Path -LiteralPath $p -PathType Container) { [Microsoft.VisualBasic.FileIO.FileSystem]::DeleteDirectory($p,'OnlyErrorDialogs','SendToRecycleBin') } elseif (Test-Path -LiteralPath $p) { [Microsoft.VisualBasic.FileIO.FileSystem]::DeleteFile($p,'OnlyErrorDialogs','SendToRecycleBin') } }"
    subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", ps], env=dict(os.environ, TV_P="|".join(p.replace("/", "\\") for p in P)), stdin=subprocess.DEVNULL, capture_output=True, creationflags=S.HIDE, timeout=120)
    if any(os.path.exists(p) for p in P): raise Stop("in_use")

# ---- people
def settings(change):
    with ONE: J = read(S.CF); change(J["people"]); write(S.CF, J); S.fresh()
def person_dir(i):
    if not re.fullmatch(r"p-[a-z0-9-]{1,40}", i or "") or not os.path.isdir(f"{PEOPLE}/{i}"): raise Stop("no_person")
    return f"{PEOPLE}/{i}"
def poster(k, p):   # one still of the person, made once
    f = f"{PEOPLE}/{p['clip']}.jpg"
    if not os.path.exists(f):
        v = film_of(p); os.makedirs(PEOPLE, exist_ok=True); os.path.exists(v) and ffmpeg("-ss", "2", "-i", v, "-vf", "scale=540:-2", "-frames:v", "1", f)
    return f
def add(D, ask): write(D + "/ask.json", dict(ask, path=S.C["path"])); write(D + "/state.json", dict(state="working", step="open", t=time.time())); go_person(D)
def go_person(D, *a): return DRY or S.start(tv_paths.LIPS_PY, "-X", "utf8", H + "/person_add.py", D, *a)   # it goes on when the app is closed
def take(f, body, n):
    try:
        with open(f, "wb") as o:
            while n > 0:
                b = body.read(min(n, 1 << 20))
                if not b: break
                o.write(b); n -= len(b)
    except OSError: pass   # the page was closed or refreshed
    if n:   # our own half file of a moment ago; nothing of a face stays behind, not even an empty folder
        os.remove(f)
        try: os.rmdir(os.path.dirname(f))
        except OSError: pass
        raise Stop("film_broken")
def film_in(q, body, n):
    if q.get("yes") != "1": raise Stop("no_consent")
    if not 0 < n < 3e9: raise Stop("film_size")
    if shutil.disk_usage(tv_paths.WORK).free < n * 2 + 2e9: raise Stop("disk")
    if q.get("energy"):   # the excited recording of somebody whose film was just handed in, or who is stored
        i = q["energy"]; D = person_dir(i) + "/energy"
        if read(D + "/state.json", {}).get("state") == "working": raise Stop("in_use")
        os.makedirs(D, exist_ok=True); take(D + "/film_in", body, n); add(D, dict(id=i + "_x", film=D + "/film_in", energy=True)); return dict(id=i)
    of = q.get("of", ""); name = re.sub(r"\s+", " ", q.get("name", "")).strip()[:30] or "Me"
    if of and of not in S.fresh(): raise Stop("no_person")
    i = "p-" + (re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")[:16] or "me").strip("-") + "-" + secrets.token_hex(3); D = f"{PEOPLE}/{i}"; os.makedirs(D); f = D + "/film_in"; take(f, body, n)
    add(D, dict(id=i, film=f, name=name, of=of)); return dict(id=i)
def person_state(i):
    D = person_dir(i); s = read(D + "/state.json", {}); f = D + "/try/a.wav"
    if s.get("state") == "working" and time.time() - s.get("t", 0) > 90:   # it writes its time every 20 seconds, so it was cut off: the computer was switched off, for example
        a = read(D + "/ask.json", {}); n = s.get("again", 0) + 1
        if n < 3: s.update(again=n, t=time.time()); write(D + "/state.json", s); go_person(D, *([] if os.path.exists(a.get("film", "")) else ["again"]))
        else: s = dict(s, state="failed", why="fault")
    x = read(D + "/energy/state.json", {})
    if x.get("state") == "ready" and s.get("state") == "stored" and i in S.fresh() and S.fresh()[i].get("opening", {}).get(x["lang"]) != x["sample"]: settings(lambda P: P[i].setdefault("opening", {}).update({x["lang"]: x["sample"]}))
    return dict(s, energy={k: x.get(k) for k in ("state", "why")}, id=i, name=read(D + "/ask.json", {}).get("name"), sound=f"/m/try/{i}?{os.path.getmtime(f):.0f}" if s.get("state") == "ready" and os.path.exists(f) else None)
def person_yes(i):
    D = person_dir(i); s = read(D + "/state.json", {}); a = read(D + "/ask.json")
    if s.get("state") not in ("ready", "stored"): raise Stop("not_ready")
    if a["of"] and a["of"] not in S.fresh(): raise Stop("no_person")
    def put(P):
        if a["of"]: P[a["of"]]["samples"][s["lang"]] = s["sample"]
        else: P[i] = dict(clip=i, samples={s["lang"]: s["sample"]}, name=a["name"], seconds=s["seconds"], film=s["film"])
    settings(put); write(D + "/state.json", dict(s, state="stored")); person_state(i); threading.Thread(target=tv_paths.in_store, args=("keep", a["of"] or i), daemon=True).start(); return dict(id=a["of"] or i, lang=s["lang"])
def person_again(i):   # "that's not me": the voice from another part of the film
    D = person_dir(i); s = read(D + "/state.json", {})
    if s.get("state") != "ready" or s.get("left", 0) < 1: raise Stop("no_more")
    write(D + "/state.json", dict(s, state="working", step="voice", t=time.time())); go_person(D, "again"); return {}
def person_away(i):   # forget somebody: film, face points, voice
    if i in S.fresh() and not i.startswith("p-"): raise Stop("by_hand")   # set up by hand before this app existed
    D = person_dir(i); W = tv_paths.WORK; more = [x for x in os.listdir(PEOPLE) if x.startswith("p-") and read(f"{PEOPLE}/{x}/ask.json", {}).get("of") == i]   # the films for another language have a folder and a voice of their own
    if any(read(f"{PEOPLE}/{x}/{e}state.json", {}).get("state") == "working" and time.time() - read(f"{PEOPLE}/{x}/{e}state.json", {}).get("t", 0) < 90 for x in [i, *more] for e in ("", "energy/")): raise Stop("in_use_person")
    if any(read(f"{OUT}/{v}/state.json", {}).get("state") in ("waiting", "making") and read(f"{OUT}/{v}/story.json", {}).get("person") in (i, S.fresh().get(i, {}).get("clip")) for v in os.listdir(OUT)): raise Stop("in_use")
    if not tv_paths.in_store("forget", i): raise Stop("fault")   # the cloud copy goes first: if that fails, nothing here is deleted and they can press again
    settings(lambda P: P.pop(i, None)); bin_(*[f"{PEOPLE}/{x}" for x in [i, *more]], f"{PEOPLE}/{i}.jpg", *glob.glob(f"{W}seam/dump/{i}.npz"), *glob.glob(f"{W}store/{i}[._]*"), *[f for x in [i, *more] for f in glob.glob(f"{W}voice/ref/{x}_*")]); return {}

# ---- words and pictures
def script(k):
    f = f"{S.KEEP}/{k}.json"
    if not re.fullmatch(r"[a-z0-9-]{3,60}", k or "") or not os.path.isfile(f): raise Stop("no_script")
    return read(f)
def whose(clip): return next((k for k, p in S.fresh().items() if clip in (k, p["clip"])), "")   # a story names the film, the page the person: for somebody set up by hand these are two names
def film_of(p): return p.get("film") or tv_paths.WORK + "store/" + p["clip"] + "_learn.mp4"
def plan(k):
    K = script(k); Y = K["story"]; say = {x["id"]: x["say"].split() for x in Y["scenes"]}; L = []
    for a, b in zip(Y["shots"], Y["shots"][1:] + [None]):
        l, w = a["at"]; end = b["at"][1] if b and b["at"][0] == l else len(say[l]); pic = a.get("back") or (a.get("files") or [None])[0]; pic = pic if pic in K["photos"] else None
        L.append(dict(show="face" if a["show"] == "face" else "card", say=" ".join(say[l][w:end]), text=S.ACT.label(a), picture=K.get("small", {}).get(pic) if pic else None, can=a["show"] == "art" and a["art"] not in S.ACT.PLAIN, acted=a.get("art") if a["show"] == "art" and a.get("art") in S.ACT.KINDS - {"photo"} else ""))
    n = sum(map(len, say.values())); return dict(script=k, who=whose(Y.get("person", "")), seconds=round(n / 3.3), title=next((h["title"] if isinstance(h["title"], str) else " ".join(h["title"]) for h in Y["shots"] if h.get("title")), ""), shots=L, face=round(S.face_time(Y)), minutes={w: S.estimate(Y, a["quality"], a.get("face_seconds"), a.get("mouth_passes")) for w, a in WEIGHTS.items()})
def save_script(K):   # a script that was changed gets a name of its own, so its video is a new one too
    k = re.sub(r"-[0-9a-f]{5}$", "", re.sub(r"[^a-z0-9]+", "-", K["topic"].lower()).strip("-")[:30].strip("-") or "video") + "-" + hashlib.sha1(json.dumps([K["story"], K["photos"]], sort_keys=True).encode()).hexdigest()[:5]; write(f"{S.KEEP}/{k}.json", K); return k
def carry(k, like):   # other words or a headline: a sentence that stayed the same keeps its picture
    O = script(like); old = {p["say"]: h["back"] for p, h in zip(plan(like)["shots"], O["story"]["shots"]) if h.get("back") in O["photos"]}; K = script(k)
    for p, h in zip(plan(k)["shots"], K["story"]["shots"]):
        n = old.get(p["say"])
        if n and h["show"] == "art" and h["art"] not in S.ACT.PLAIN: h["back"] = n; h.pop("icon", None); h.pop("iconl", None); K["photos"][n] = O["photos"][n]; K["story"]["images"][n] = n + ".jpg"; K.setdefault("small", {})[n] = O.get("small", {}).get(n, "")
    return save_script(K)
def words(text, who="", title="", like=""):
    P = S.fresh(); text = text.strip(); n = len(text.split())
    if not P: raise Stop("no_person")
    if n < 8: raise Stop("short")
    if n > 160: raise Stop("long")
    who = who if who in P else next(iter(P)); lang = guess_language(text)
    if lang not in P[who]["samples"]: raise Stop("no_voice_" + lang)
    t = S.my_script(text=text, headline=" ".join(title.split()[:5]) or None, language=lang, who=who); k = re.search(r"script_id: ([a-z0-9-]+)", t)[1]; return plan(carry(k, like) if like and os.path.isfile(f"{S.KEEP}/{os.path.basename(like)}.json") else k)
ES = set("el la los las un una que de y en es por con para se lo le te me mi tu su no si sí más pero como esto esta este ya muy hay al del".split()); EN = set("the a an that of and in is for with to it i you my your his her not if but this be are was have has on at so they we he she".split())
def guess_language(t): w = re.findall(r"\w+", t.lower()); return "es" if 3 * bool(re.search("[¿¡]", t)) + ("ñ" in t.lower()) + sum(x in ES for x in w) > sum(x in EN for x in w) else "en"   # a name such as Señor Peña does not make a text Spanish
def door(host):
    try: socket.create_connection((host, 443), 3).close(); return True
    except OSError: return False
def offline(F):   # said at once, or the person waits half a minute for an empty list.  One library out of reach is not "no internet": the other one is asked
    import urllib.request
    if urllib.request.getproxies(): return False
    a, b = "commons.wikimedia.org", "api.openverse.org"
    if F.DOWN.get(a, 0) < time.time() and door(a): return False
    F.DOWN[a] = max(F.DOWN.get(a, 0), time.time() + 60); return not door(b)
class Finder:
    """The helper that searches our own list of photos and looks at them (social/pack.py).  Started when first needed, leaves by itself after four quiet minutes."""
    p, lock = None, threading.Lock()
    def close(s):   # its memory goes to the video; a search that is running is finished first
        if s.lock.acquire(timeout=20): s.p and s.p.kill(); s.p = None; s.lock.release()
    def there(s): return all(os.path.exists(tv_paths.WORK + "small/" + x) for x in ("photos.db", "words/model.safetensors", "look/model.safetensors"))
    def ask(s, A, wait=60, n=18):   # a helper that died is started once more
        t = time.time(); r = s.once(A, wait, n); r is None and s.died and time.sleep(6)   # a video that is just starting takes much memory for a moment
        return s.once(A, wait - (time.time() - t), n) if r is None and s.died and time.time() - t < wait / 2 else r
    died = False
    def once(s, A, wait, n):   # [{"q", "say"}] -> a list of photos for each, best first; None: not there, or no answer
        import queue
        f = S.SOC + "/pack.py"
        if not s.there(): return None
        s.died = False
        if not A: return []
        if not s.lock.acquire(timeout=wait): return None
        try:
            if not s.p or s.p.poll() is not None:
                if writer.free_gb() < 2.2: return None   # it takes 1.8 at most
                os.makedirs(PICS, exist_ok=True); s.p = subprocess.Popen([tv_paths.LIPS_PY, "-W", "ignore", f, PICS], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=open(PICS + "/finder.log", "w", encoding="utf-8"), text=True, encoding="utf-8", env=dict(os.environ, PYTHONUTF8="1", CUDA_VISIBLE_DEVICES="-1"), creationflags=S.HIDE); s.q = queue.Queue(); threading.Thread(target=lambda p, q: [*map(q.put, p.stdout), q.put("")], args=(s.p, s.q), daemon=True).start()
                if s.q.get(timeout=wait).strip() != "ready": raise ValueError("photo helper")
            s.p.stdin.write(json.dumps(dict(ask=A, n=n)) + "\n"); s.p.stdin.flush(); L = json.loads(s.q.get(timeout=wait))
            if isinstance(L, dict): raise ValueError(L)
            return [right(l["q"], [dict(title=x["title"], small="/m/own/" + x["file"], words=x["words"]) for x in l["list"]]) for l in L]
        except (OSError, ValueError, queue.Empty) as e: S.say(f"photo helper: {e!r}"); s.died = bool(s.p) and not isinstance(e, queue.Empty); s.p and s.p.kill(); s.p = None; return None
        finally: s.lock.release()
FINDER = Finder()
def warm():   # they are typing: the photo helper needs about 20 seconds to start, so it starts now
    busy = any((read(f) or {}).get("state") == "making" for f in glob.glob(OUT + "/*/state.json"))   # a video that is being made needs the memory
    if FINDER.there() and not busy and not (FINDER.p and FINDER.p.poll() is None) and not FINDER.lock.locked(): threading.Thread(target=FINDER.ask, args=([dict(q="coffee", say="coffee", n=1)], 60, 1), daemon=True).start()
    return {}
def names(q):   # words of a name in the search.  A capital letter at the start counts only if the next word has one too
    W = re.findall(r"\w+", q); N = [w.lower() for i, w in enumerate(W) if w[0].isupper() and (i or len(W) > 1 and W[1][0].isupper())]; return N if len(N) > 1 else []
def right(q, L):   # a photo for a name must be of that name: the description says it
    N = names(q); return [x for x in L or [] if all(n in x["words"].lower() for n in N)]
def pictures(q, named=True, lang="en"):   # named: a place, a building, a person; those have a page in the encyclopedia.  Everyday things are better in the photo library
    sys.path.insert(0, S.SOC); import photos as F; F.WAIT = (4, 0); q = " ".join(q.split())[:60]
    if not q: return dict(list=[])
    own = (FINDER.ask([dict(q=q, es="q" if lang == "es" else "")], 45, 24) or [[]])[0]
    if len(own) >= 4: return dict(list=own[:12])
    if offline(F): raise Stop("no_internet")
    try: L = F.about(q) if named else None
    except (SystemExit, AssertionError, OSError): L = None
    if not L or len(L) < 4: L = (L or []) + F.everyday(q)
    return dict(list=(own + [dict(title=r["title"], small=r.get("small") or re.sub(r"/\d+px-", "/330px-", r["url"])) for r in L])[:12])
def own_picture(q, body, n):
    if not 0 < n < 4e7: raise Stop("picture_size")
    b = body.read(n); f = f"{PICS}/{hashlib.sha1(b).hexdigest()[:16]}"; os.makedirs(PICS, exist_ok=True); open(f + ".in", "wb").write(b); ok = ffmpeg("-i", f + ".in", "-vf", "scale='min(1600,iw)':-2", "-frames:v", "1", f + ".jpg"); os.remove(f + ".in")
    if not ok: raise Stop("picture_kind")
    return dict(title="own:" + os.path.basename(f), small="/m/own/" + os.path.basename(f))
def photo_title(title):   # only what our own search or their own file gave
    if title.startswith("own:"):
        if not re.fullmatch(r"own:[0-9a-f]{16}", title) or not os.path.exists(f := f"{PICS}/{title[4:]}.jpg"): raise Stop("picture_kind")
        return "file:" + f
    if title.startswith("file:") or title.startswith("pd:") and not re.fullmatch(r"pd:[0-9a-f-]{36}(\.jpg)?", title): raise Stop("picture_kind")
    return title
def picture(k, shot, title, small=""):   # title empty: back to the plain card
    K = script(k); H = K["story"]["shots"]
    if not isinstance(shot, int) or not 0 <= shot < len(H) or H[shot]["show"] != "art" or H[shot]["art"] in S.ACT.PLAIN: raise Stop("no_script")
    title = photo_title(title); h = H[shot]; old = h.pop("back", None)
    if old and not any(old == x.get("back") or old in (x.get("files") or []) for x in H): K["photos"].pop(old, None); K["story"]["images"].pop(old, None)
    if title: n = "a" + hashlib.sha1(title.encode()).hexdigest()[:8]; K["photos"][n] = title; K["story"]["images"][n] = n + ".jpg"; K.setdefault("small", {})[n] = small if re.match(r"(https://|/m/own/)", small) else ""; h["back"] = n; h.pop("icon", None); h.pop("iconl", None)
    if title.startswith("pd:"):   # the whole photo comes in the background; until then its small picture is shown
        sys.path.insert(0, S.SOC); import pack; threading.Thread(target=pack.fetch, args=(title[3:], PICS), daemon=True).start()
    return plan(save_script(K))

def minutes(k, face=None, passes=None):   # the same three times as in plan(), for the person's own numbers
    Y = script(k)["story"]; face, passes = number(face, 5, 60), number(passes, 1, 4); return {w: S.estimate(Y, a["quality"], face or a.get("face_seconds"), passes or a.get("mouth_passes")) for w, a in WEIGHTS.items()}
def number(v, lo, hi):
    try: n = int(float(v)) if v else 0
    except (TypeError, ValueError): return 0
    return max(lo, min(hi, n)) if n else 0
# ---- videos
def make(k, weight="middle", face=None, speed="same", passes=None):
    a = dict(WEIGHTS.get(weight) or WEIGHTS["middle"]); script(k)
    if n := number(face, 5, 60): a["face_seconds"] = n
    if n := number(passes, 1, 4): a["mouth_passes"] = n
    if speed in ("calmer", "faster"): a["talking_speed"] = speed
    busy = any(read(f, {}).get("state") == "making" for f in glob.glob(OUT + "/*/state.json"))   # Windows borrows about 3 GB of disk while a video is made and gives them back
    if shutil.disk_usage(tv_paths.WORK).free < (1.5e9 if busy else 4e9): raise Stop("disk")
    FINDER.close()
    with S.STARTING: t = S.make_video(script_id=k, **a)
    return dict(id=re.search(r"\bid: ([a-z0-9-]+)", t)[1])
def file_of(i): V = sorted(glob.glob(f"{OUT}/{i}/{i}*.mp4")); return V[0] if V else None
def versions(D): return sorted((int(x) for x in os.listdir(D + "/before") if x.isdigit() and glob.glob(f"{D}/before/{x}/*.mp4")) if os.path.isdir(D + "/before") else [])
def before_me(i, s):   # a video that waits: the time of those that come first is part of its own
    L = [(x, read(f"{OUT}/{x}/state.json", {})) for x in os.listdir(OUT) if x != i]; L = [(x, y) for x, y in L if y.get("state") == "making" or y.get("state") == "waiting" and (y.get("asked", 0), x) < (s.get("asked", 0), i)]
    return dict(step="waiting", worked=0, ahead=len(L), left=s.get("guess", 0) + sum(max(0, S.progress(f"{OUT}/{x}", y)["left"]) if y["state"] == "making" else y.get("guess", 0) for x, y in L))
def video(i, full=True):
    D = folder(i); s = S.state(i); f = file_of(i); st = s.get("state")
    if S.cut_off(D, s): S.wake(D); s = S.state(i); st = s.get("state")
    r = dict(id=i, topic=s.get("topic", ""), state=st, asked=s.get("asked", 0), url=f"/m/video/{i}?{os.path.getmtime(f):.0f}" if f else None, poster=f"/m/poster/{i}?{os.path.getmtime(f):.0f}" if f else None)
    if st in ("making", "waiting"): r.update(S.progress(D, s) if st == "making" else before_me(i, s))
    r["topic"] = title(D, r["topic"]); r.update(seconds=seconds(D) if st == "finished" else 0, weight=dict(light="feather", normal="middle", best="heavy").get(s.get("level"), ""))
    if not full: return r
    Y = read(D + "/story.json", dict(scenes=[])); un = read(D + "/unsure.json", {}); P = sorted(glob.glob(D + "/post*.txt")); r.update(cards=cards(i, Y) if st == "finished" else [], lines=[dict(say=x["say"], unsure=x["id"] in un) for x in Y["scenes"] if x.get("say")], person=next((k for k, p in S.fresh().items() if p["clip"] == Y.get("person")), None), post=for_the_post(open(P[0], encoding="utf-8").read() if P else Y.get("post", "")), name=plain_name(i), before=len(versions(D)), battery=night.battery(), undone=bool(s.get("undone")), sound=f"/m/sound/{i}?{os.path.getmtime(D + '/mix.wav'):.0f}" if st == "making" and os.path.exists(D + "/mix.wav") and os.path.getmtime(D + "/mix.wav") > s.get("started", 0) else None)
    if st == "failed" or s.get("undone"):
        m = re.search(r"no good take for ([\w, ]+):", s.get("error") or ""); say = {x["id"]: x.get("say") for x in Y["scenes"]}; r.update(why="voice" if m else "disk" if re.search("disk is full|No space left", s.get("error") or "") else "fault", bad=[say.get(x) for x in m[1].split(", ")] if m else [])
    return r
def stop(i):
    D = folder(i); s = S.state(i)
    if s.get("state") not in ("waiting", "making"): raise Stop("not_running")
    if S.alive(D):   # the lock says that our runner lives, so the number in the file is its own
        for _ in range(20):
            if s.get("pid"): break
            time.sleep(.25); s = S.state(i)
        if tv_paths.WIN: subprocess.run(["taskkill", "/T", "/F", "/PID", str(int(s["pid"]))], capture_output=True, stdin=subprocess.DEVNULL, creationflags=S.HIDE, timeout=30)
        else: os.killpg(int(s["pid"]), 9)
        for _ in range(40):
            if not S.alive(D): break
            time.sleep(.25)
        else: raise Stop("fault")
    for f in glob.glob(D + "/state.json.tmp"): os.remove(f)
    s = S.state(i); back = not file_of(i) and versions(D)
    if back: restore(D, i, back[-1]); write(D + "/state.json", dict(s, state="finished", undone=False, error=None))   # a change was stopped: the video as it was before comes back
    else: write(D + "/state.json", dict(s, state="stopped"))
    return video(i)
def known(D):   # the video of somebody who was forgotten can be watched, not changed
    if read(D + "/story.json", {}).get("person") not in [p["clip"] for p in S.fresh().values()]: raise Stop("person_gone")
def go_on(i):
    D = folder(i); s = S.state(i); known(D)
    if s.get("state") not in ("stopped", "failed"): raise Stop("not_stopped")
    write(D + "/state.json", dict(s, state="waiting", asked=time.time(), error=None, again=0, worked_then=0)); S.launch(D); return video(i)
def restore(D, i, n):
    if os.path.exists(D + "/plan_old.json"): os.remove(D + "/plan_old.json")   # of the change that is given up
    for f in os.listdir(f"{D}/before/{n}"): shutil.copy2(f"{D}/before/{n}/{f}", f"{D}/{f}")
def back(i):   # the version before; pressed again, it changes back
    D = folder(i); V = versions(D)
    if S.state(i).get("state") != "finished" or not V: raise Stop("no_before")
    new = S.keep_before(D)
    for f in glob.glob(f"{D}/{i}*.mp4") + [D + "/pictures.jpg"]: os.path.exists(f) and shutil.copy2(f, new)
    restore(D, i, V[-1]); shutil.rmtree(f"{D}/before/{V[-1]}")   # it is in use again now, and the other one was kept above
    s = S.state(i); s.pop("undone", None); write(D + "/state.json", s); return video(i)
def line(i, say, new=""):
    known(folder(i)); n = len(new.split())
    if new.strip() and n < 4: raise Stop("line_short")
    try: S.change_line(id=i, line=say, new_words=new.strip() or None)
    except ToolError as e: S.say(e); raise Stop("line_long" if "words; 4 to" in str(e) else "no_line" if "No line has" in str(e) else "in_use" if "This video is" in str(e) else "fault")
    return video(i)
def cards(i, Y):   # every scene of a finished video, for the page where they are changed.  kind "photo": a photo stands in it or behind it; "acted" (a chat, a call) and "face" can become a photo
    try: t = facetime.spoken(f"{OUT}/{i}", Y)
    except (OSError, ValueError, KeyError): t = None
    skip = set((Y.get("hooks") or [])[1:]); at0, f = {}, 0
    for x in Y["scenes"] if t else []:
        if x["id"] not in skip: at0[x["id"]] = f; f += t[1][x["id"]]
    when = lambda h: round((at0[h["at"][0]] + facetime.frame(t[0], *h["at"])) / 25, 2) if t and h["at"][0] in at0 and h["at"][1] < len(t[0][h["at"][0]]) else None
    say = {x["id"]: (x.get("say") or "").split() for x in Y["scenes"]}; main = (Y.get("hooks") or [])[1:]; L = []
    for n, (a, b) in enumerate(zip(Y.get("shots", []), Y.get("shots", [])[1:] + [None])):
        l, w = a["at"]; p = (Y.get("images", {}).get(a.get("back")) or "") if a.get("back") else ""
        if l in main: continue
        kind = "photo" if a["show"] == "art" and a["art"] not in S.ACT.PLAIN else "acted" if a["show"] == "art" else "face"; T0 = when(a); T1 = (when(b) if b else f / 25) if T0 is not None else None
        if T0 is not None and T1 is None: T1 = T0 + 1
        L.append(dict(n=n, kind=kind, at=T0, to=T1, still=f"/m/scene/{i}.{int(1000 * (T0 + .7 * (T1 - T0)))}" if T0 is not None and T1 > T0 else "", say=" ".join(say.get(l, [])[w:b["at"][1] if b and b["at"][0] == l else None]), text=S.ACT.label(a) if kind != "face" else [], picture=f"/m/art/{i}.{os.path.basename(p)}" if p.startswith("art/") else ""))
    return L
def put_photos(D, i, Y, P, change):   # {"3": {"title", "small"}}: other photos in the scenes, an empty title is a plain card.  True: a face or a drawing became a photo
    if not isinstance(change, dict) or not change: raise Stop("fault")
    can = {str(c["n"]): c["kind"] for c in cards(i, Y)}; other = [n for n in change if can.get(n) in ("acted", "face")]; frozen = bool(other); same = Y.get("shots") == Y.get("face_made"); todo = []
    for n, c in change.items():
        if n not in can or not isinstance(c, dict): raise Stop("fault")
        t = str(c.get("title") or ""); t = photo_title(t) if t else ""; todo.append((Y["shots"][int(n)], t))
        if n in other and not t: raise Stop("fault")
    if other and not any(h["show"] in facetime.FACE and str(n) not in change for n, h in enumerate(Y["shots"])): raise Stop("keep_face")
    if frozen:   # a face or a drawing becomes a photo: the scenes as they are on screen now are the plan from here on
        for k in ("shots_full", "face_made", "face_seconds", "cover"): Y.pop(k, None)
        same = False
        for n in other: h = Y["shots"][int(n)]; at = h["at"]; h.clear(); h.update(at=at, show="art", art="photo", tone="paper", mark=[])
    for h, t in todo:
        new = "r" + hashlib.sha1(t.encode()).hexdigest()[:8] if t else ""
        if t: P[new] = t; Y["images"][new] = next((f"art/{new}.{e}" for e in ("jpg", "png") if os.path.exists(f"{D}/art/{new}.{e}")), new + ".jpg")
        def put(x):
            x.pop("icon", None); x.pop("iconl", None); x.pop("back", None)
            if new: x["back"] = new
        at = h["at"]; full = Y.get("shots_full") if same else None; own = next((x for x in full or [] if x["at"] == at and x["show"] == "art"), None)
        if full and not own: old = h.get("back"); Y["spare"] = [x for x in Y.get("spare", []) if x["at"] != at and (not old or x["back"] != old)] + [dict(at=at, back=new)]   # a face moment that became a card: its photo comes from the spare ones
        if own: put(own)
        for x in Y["shots"], Y.get("face_made") or []: [put(q) for q in x if q["at"] == at]
    return frozen
def moved(old, new, k):   # where word k of the old sentence is in the new one
    a, b = ([w.strip(".,;:!?").lower() for w in t.split()] for t in (old, new))
    for tag, i, i2, j, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if i <= k < i2: return min(j + k - i, max(j, j2 - 1), len(b) - 1)
    return min(k, len(b) - 1)
def stays(Y, line, k, back):   # the photo goes to the scene of that line that starts nearest to word k, or gets a scene of its own there
    own = [h for h in Y["shots"] if h["at"][0] == line]
    if any(h.get("back") == back for h in own): return
    photo = dict(show="art", art="photo", tone="paper", mark=[], back=back); h = min(own, key=lambda h: abs(h["at"][1] - k))
    if abs(h["at"][1] - k) <= 2: at = h["at"]; h.clear(); h.update(at=at, **photo)
    else: Y["shots"].insert(Y["shots"].index(next((q for q in own if q["at"][1] > k), own[-1])) + (not any(q["at"][1] > k for q in own)), dict(at=[line, k], **photo))
def offering(D):   # the line of this video that is being said three ways right now, if any
    return any((x := read(f, {})).get("state") == "working" and time.time() - x.get("t", 0) < 900 for f in glob.glob(D + "/offer/*/now.json"))
ASKING = threading.Lock()
def line_tries(i, say, more=False):   # hear one line in new ways before anything is remade
    D = folder(i); known(D); Y = read(D + "/story.json"); flat = lambda t: " ".join(str(t).split())
    if S.state(i).get("state") != "finished": raise Stop("in_use")
    if (Y.get("voice") or {}).get("by") == "me": raise Stop("own_voice")
    x = next((x for x in Y["scenes"] if flat(x.get("say") or "") == flat(say) and x.get("say")), None)
    if not x: raise Stop("no_line")
    with ASKING:   # two presses at the same moment must not start two
        O = f"{D}/offer/{x['id']}"; now = read(O + "/now.json", {}); fresh = now.get("state") == "working" and time.time() - now.get("t", 0) < 900
        if not fresh and (more or now.get("say") != flat(say) or now.get("state") != "ready"):
            if any(S.alive(d) or read(d + "/state.json", {}).get("state") in ("waiting", "making") or offering(d) for d in glob.glob(S.OUT + "/*") if os.path.isfile(d + "/state.json")): raise Stop("gpu_busy")
            os.makedirs(O, exist_ok=True); now = dict(state="working", say=flat(say), t=time.time()); write(O + "/now.json", now)
            S.C.get("dry") or S.start(tv_paths.LIPS_PY, "-X", "utf8", os.path.dirname(os.path.abspath(S.__file__)) + "/offer.py", D, x["id"], S.CF)
    return dict(state=now["state"], line=x["id"], now=f"/m/offer/{i}.{x['id']}.now.wav" if os.path.isfile(f"{D}/{x['id']}.wav") else None, takes=[dict(file=f, url=f"/m/offer/{i}.{x['id']}.{f}") for f in now.get("files", [])] if now["state"] == "ready" else [])
def change(i, pictures=None, lines=None):   # everything the person changed on the page, in one go.  lines: [{"say": as it is now, "new": other words, or empty to hear it said again}]
    D = folder(i); known(D); s = S.state(i); f = D + "/story.json"; Y = read(f); P = read(D + "/photos.json", {}); J = read(D + "/said.json"); lines = lines or []
    if s["state"] != "finished" or offering(D): raise Stop("in_use")
    if not pictures and not lines or not isinstance(lines, list) or not all(isinstance(x, dict) and str(x.get("say") or "").strip() for x in lines): raise Stop("fault")
    facts = read(D + "/facts.json", []); mine = [(Y["shots"][int(n)]["at"], n) for n in pictures] if isinstance(pictures, dict) and all(re.fullmatch(r"\d{1,2}", n) and int(n) < len(Y["shots"]) for n in pictures) else []
    if pictures and put_photos(D, i, Y, P, pictures) and J: J["_faces"] = json.dumps([[h["at"], h["show"] in facetime.FACE] for h in facetime.written(Y)])   # less face than before: everything needed is drawn already
    chosen = {tuple(at): next((h.get("back") for h in Y["shots"] if h["at"] == at), None) for at, _ in mine}; said = {" ".join(x["say"].split()): x["id"] for x in Y["scenes"] if x.get("say")}
    picked = {}
    for x in lines:
        new = " ".join(str(x.get("new") or "").split()); old = " ".join(str(x["say"]).split())
        if x.get("take") and not new:   # a way of saying it that they heard and chose
            if old not in said or not re.fullmatch(r"\d+-[1-3]\.wav", str(x["take"])) or not os.path.isfile(f"{D}/offer/{said[old]}/{x['take']}"): raise Stop("no_line")
            picked[said[old]] = f"offer/{said[old]}/{x['take']}"
        if new and len(new.split()) < 4: raise Stop("line_short")
        if old not in said: raise Stop("no_line")
        try: S.edit_line(Y, facts, s.get("topic", ""), old, new or None)
        except ToolError as e: S.say(e); raise Stop("line_long" if "words; 4 to" in str(e) else "no_line" if "No line has" in str(e) or "More than one" in str(e) else "fault")
        for (l, k), b in chosen.items():
            if l == said[old] and b: stays(Y, l, moved(old, new or old, k), b)   # they chose a photo for this line and gave it other words: the photo stays where they put it
    for x in Y["scenes"]:
        if x["id"] in picked: x["take"] = picked[x["id"]]
    if not any(h["show"] in facetime.FACE for h in Y["shots"]): raise Stop("keep_face")
    v = S.keep_before(D); [os.replace(x, v + "/" + os.path.basename(x)) for x in glob.glob(f"{D}/{i}*.mp4") + [D + "/pictures.jpg"] if os.path.exists(x)]
    ids = {x["id"] for x in Y["scenes"] if " ".join((x.get("say") or "").split()) in {" ".join(str(q.get("new") or q["say"]).split()) for q in lines}}
    mins = 0 if not lines else 4 + len(lines) if not S.NOCARD else max(5, S.minutes(dict(scenes=[x for x in Y["scenes"] if x["id"] in ids], shots=[h for h in Y["shots"] if h["at"][0] in ids]), "normal") - 10)
    if J: write(D + "/said.json", J)
    write(f, Y); write(D + "/photos.json", P); write(D + "/facts.json", facts); FINDER.close(); write(D + "/state.json", dict(state="waiting", asked=time.time(), topic=s.get("topic", ""), level=s.get("level", "normal"), guess=mins * 60 or 120)); S.launch(D); return video(i)
def swap(i, change): return globals()["change"](i, pictures=change)
def moment(i, what, at, to=None):
    D = folder(i)
    if what not in ("cover", "redraw"): raise Stop("fault")
    known(D)
    try: at = float(at); to = float(to) if to is not None else None
    except (TypeError, ValueError): raise Stop("no_face_there")
    try: S.fix_moment(id=i, what=what, from_second=max(0, at - .7) if to is None else at + .04, to_second=at + .7 if to is None else max(at + .1, to - .04))
    except ToolError as e: S.say(e); raise Stop("in_use" if "This video is" in str(e) else "no_face_there" if re.search("no face|nothing is on screen", str(e)) else "fault")
    return video(i)
def away(i):
    D = folder(i)
    if S.alive(D) or S.state(i).get("state") in ("waiting", "making"): raise Stop("in_use")
    who = whose(read(D + "/story.json", {}).get("person"))
    if who and not tv_paths.in_store("drop", who, i): raise Stop("fault")
    bin_(D, *glob.glob(f"{tv_paths.WORK}runs/soc_{i}_*")); return {}
def downloads():
    if not tv_paths.WIN: return os.path.expanduser("~/Downloads")
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders") as k: return os.path.expandvars(winreg.QueryValueEx(k, "{374DE290-123F-4565-9164-39C4925E467B}")[0])
    except OSError: return os.path.expanduser("~/Downloads")
def settled(): return read(S.CF).get("downloads") or downloads()
def clean(name):   # what a person typed as the name of a file
    n = " ".join(re.sub(r'[<>:"/\\|?*\x00-\x1f]', " ", str(name or "")).split())[:80].strip(" .")
    return "video " + n if re.fullmatch(r"(?i)(con|prn|aux|nul|com\d|lpt\d)(\..*)?", n) else n[:-4].strip(" .") if n.lower().endswith(".mp4") else n
def plain_name(i): return re.sub(r"-[0-9a-f]{5}(-.*)?$", "", i)
def save(i, name=""):
    folder(i); f = file_of(i)
    if not f: raise Stop("no_video")
    d = settled(); n = clean(name) or plain_name(i); o = f"{d}/{n}.mp4"; k = 2
    try:
        os.makedirs(d, exist_ok=True)
        while os.path.exists(o) and not filecmp.cmp(o, f, shallow=False): o = f"{d}/{n}-{k}.mp4"; k += 1
        shutil.copy2(f, o)
    except OSError: raise Stop("no_folder")
    return dict(file=os.path.basename(o), folder=os.path.basename(d.rstrip("/\\")) or d)
def mail_set(address, password):   # a test letter goes out first: a wrong password is found now, not after an hour of waiting
    to = str(address or "").strip(); pw = "".join(str(password or "").split()); J = read(S.CF)
    if not mail.host(to) or len(to) > 120: raise Stop("mail_who")
    if not (8 <= len(pw) <= 80 and pw.isascii() and pw.isprintable()): raise Stop("mail_pw")
    es = J.get("lang") == "es"
    try: mail.send(to, pw, "Videos of you: funciona" if es else "Videos of you: it works", "Te escribiremos aquí cuando un vídeo esté listo." if es else "We will write to you here when a video is ready.", dry=os.path.dirname(os.path.abspath(S.CF)) + "/mail.eml" if J.get("dry") else None)
    except smtplib.SMTPAuthenticationError: raise Stop("mail_no")
    except Exception: raise Stop("mail_fail")   # never pass an error text on: it could hold the password
    with ONE: J = read(S.CF); J["mail"] = dict(to=to, secret=mail.lock(pw)); write(S.CF, J)
    return dict(mail=to)
def mail_off():
    with ONE: J = read(S.CF); J.pop("mail", None); write(S.CF, J)
    return dict(mail=None)
def mail_where(address):   # the page shows the right link for making an app password
    x = mail.host(address); return dict(url=x[2] if x else None)
PICKING = threading.Lock()
def choose_folder():   # the folder window of Windows; nothing chosen: nothing changes
    if not PICKING.acquire(blocking=False): raise Stop("folder_open")
    try:
        J = read(S.CF); d = J.get("folder_test")
        if not d:
            # without an owner that is itself on top, the window opens BEHIND the app and the button looks dead (31 December)
            ps = "Add-Type -AssemblyName System.Windows.Forms; [Console]::OutputEncoding = [Text.Encoding]::UTF8; $o = New-Object System.Windows.Forms.Form -Property @{TopMost = $true; ShowInTaskbar = $false; Opacity = 0; FormBorderStyle = 'None'; StartPosition = 'CenterScreen'; Width = 1; Height = 1}; $o.Show(); $o.Activate(); $d = New-Object System.Windows.Forms.FolderBrowserDialog; $d.Description = $env:TV_Q; $d.SelectedPath = $env:TV_D; if ($d.ShowDialog($o) -eq 'OK') { [Console]::Out.Write($d.SelectedPath) }; $o.Close()"
            try: d = subprocess.run(["powershell", "-NoProfile", "-STA", "-Command", ps], env=dict(os.environ, TV_D=os.path.normpath(settled()), TV_Q="Videos of you"), capture_output=True, stdin=subprocess.DEVNULL, creationflags=S.HIDE, timeout=900).stdout.decode("utf-8", "replace").strip()
            except subprocess.TimeoutExpired: d = ""
        if d:
            with ONE: J = read(S.CF); J["downloads"] = d.replace("\\", "/"); write(S.CF, J)
        return dict(folder=os.path.basename(settled().rstrip("/\\")) or settled())
    finally: PICKING.release()
def show(i): folder(i); f = file_of(i); f and subprocess.Popen(["explorer", "/select,", os.path.normpath(f)]); return {}
def for_the_post(t):   # without our notes to ourselves, and without the codes of pictures that need no credit
    t = re.split(r"\n+--- not for the post", t)[0]; t = re.sub(r"(?m)^(Photos|Fotos): (?:pd:\S+ \([^)]*\)(?:, )?)+\n?", "", t); return re.sub(r"pd:\S+ \([^)]*\), |, pd:\S+ \([^)]*\)", "", t).strip()
def lid(): subprocess.Popen(["control.exe", "/name", "Microsoft.PowerOptions", "/page", "pageGlobalSettings"]); return {}   # only opens the page of Windows; the person decides
def idea(text, lang="en"):   # a first draft, written on this computer
    text = " ".join(text.split())[:600]
    if len(text) < 3: raise Stop("no_idea")
    if not writer.there(): raise Stop("no_writer")
    if writer.free_gb() < 3.6: raise Stop("memory")   # it needs 3.3 GB; a video being made comes first
    if not WRITING.acquire(blocking=False): raise Stop("busy")
    try: t = writer.write(text, lang if lang in writer.RULES else "en")
    finally: WRITING.release()
    if not t: raise Stop("fault")
    return dict(text=t)
WRITING = threading.Lock()
PAPER = re.compile(r"newspaper|gazette|daily|page|scan|map|logo|flag|coat of arms|diagram|poster|painting|drawing|engraving|portrait of|museum|gallery|\.svg|\.pdf", re.I)
def find(q):   # the photos for a search the writer thought of, without printed pages, maps and signs
    if not q: return []
    named = any(w[0].isupper() for w in q.split()[1:]); short = " ".join(q.split()[:2])
    for a in ((q, named), (short, named)):
        L = [x for x in pictures(*a)["list"] if not PAPER.search(x["title"])]
        if L: return L
    return []
def still(k, n):   # no photo found, or no internet: a soft, dark picture out of the person's own film
    f = film_of(S.fresh()[whose(script(k)["story"]["person"])]); g = hashlib.sha1(f"{f} {n % 4}".encode()).hexdigest()[:16]; o = f"{PICS}/{g}.jpg"; os.makedirs(PICS, exist_ok=True)
    if not os.path.exists(o) and not ffmpeg("-ss", str(2 + 5 * (n % 4)), "-i", f, "-vf", "scale=108:192:force_original_aspect_ratio=increase,crop=108:192,boxblur=9:2,lutyuv=y=val*0.72,scale=1080:1920:flags=bicubic,format=yuv420p", "-frames:v", "1", o): return k
    return picture(k, n, "own:" + g, "/m/own/" + g)["script"] if os.path.exists(o) else k
def dress(k):   # every card without a picture gets one by itself; the person can change each of them
    L = plan(k)["shots"]; C = [n for n, x in enumerate(L) if x["can"] and not x["picture"]]; used = set(); Q = []; H = script(k)["story"]; free = [n for n, (x, h) in enumerate(zip(L, H["shots"])) if n and x["show"] == "face" and len(x["say"].split()) > 3] if "spare" not in H else []; C += free   # with less face, some of these moments become cards: they get a photo now
    N = [n for n in C if n not in free]   # the writer thinks of a search for the cards only: the spare pictures are looked for by their sentence
    if N and writer.there() and writer.free_gb() >= 3.6 and WRITING.acquire(blocking=False):
        try: Q = writer.look_for(" ".join(x["say"] for x in L), [L[n]["say"] for n in N]) + [None] * (len(C) - len(N))
        except (OSError, RuntimeError, ValueError, KeyError) as e: S.say(f"dress: {e!r}")
        finally: WRITING.release()
    say = [L[n]["say"] for n in C]; es = guess_language(" ".join(x["say"] for x in L)) == "es"; Q = Q or [None] * len(C)   # without the writer the sentence itself is searched
    O = C and FINDER.ask([dict(q=q or x, say=x, about=L[0]["say"], es=("" if q else "q ") + "say about" if es else "", **(dict(n=5) if n in free else {})) for q, x, n in zip(Q, say, C)], 75, 14) or [[]] * len(C)
    news = [j for j, n in enumerate(C) if n not in free and not O[j] and H["shots"][n].get("art") == "paper"]
    for j, r in zip(news, news and FINDER.ask([dict(q=(p := S.ACT.press(L[C[j]]["say"])), say=p) for j in news], 30, 14) or []): O[j] = r
    T = futures.ThreadPoolExecutor(2); J = [T.submit(find, q if not o and n not in free else "") for q, o, n in zip(Q, O, C)]; futures.wait(J, 25); T.shutdown(wait=False, cancel_futures=True)   # the libraries are asked gently, and nobody waits for a slow one
    F = [x.result() if x.done() and not x.cancelled() and not x.exception() else [] for x in J] + [[]] * len(C); F = [o or f for o, f in zip(O, F)]
    extra = []
    for n, f in zip(C, F):
        r = next((x for x in f if x["title"] not in used), None); S.say(f"{L[n]['say'][:50]} -> {r and r['title']}")
        if n in free: r and (used.add(r["title"]), extra.append((H["shots"][n]["at"], r)))
        elif r: used.add(r["title"]); k = picture(k, n, r["title"], r["small"])["script"]
        elif H["shots"][n].get("art") != "paper": k = still(k, n)   # a newspaper without a photo prints its headline larger
    if free:
        K = script(k); K["story"]["spare"] = []
        for at, r in extra: n = "s" + hashlib.sha1(r["title"].encode()).hexdigest()[:8]; K["photos"][n] = r["title"]; K["story"]["images"][n] = n + ".jpg"; K["story"]["spare"].append(dict(at=at, back=n))
        k = save_script(K)
    return plan(k)
def cloud(): d = os.environ.get("OneDriveConsumer") or os.environ.get("OneDrive"); return d if d and os.path.isdir(d) else None
def to_phone(i, name=""):   # one finished video into the person's own OneDrive folder; it opens there on their phone
    folder(i); f = file_of(i); J = read(S.CF)
    if not f: raise Stop("no_video")
    if not cloud(): raise Stop("no_cloud")
    d = J.get("phone") or J.get("phone_test") or cloud() + ("/Tus vídeos" if J.get("lang") == "es" else "/Videos of you"); os.makedirs(d, exist_ok=True); shutil.copy2(f, f"{d}/{clean(name) or plain_name(i)}.mp4"); return dict(folder=os.path.basename(d))
def phone(on):   # finished videos also go to the person's own OneDrive folder, so they open on their phone; run.py does the copying
    if on and not cloud(): raise Stop("no_cloud")
    with ONE:
        J = read(S.CF)
        if on: J["phone"] = J.get("phone_test") or cloud() + ("/Tus vídeos" if J.get("lang") == "es" else "/Videos of you")
        else: J.pop("phone", None)
        write(S.CF, J)
    return dict(phone=bool(on))
def language(lang):   # messages from Windows and the folder on the phone speak it too
    if lang not in ("en", "es"): raise Stop("fault")
    with ONE:
        J = read(S.CF)
        if J.get("lang") != lang: J["lang"] = lang; write(S.CF, J)
    return dict(lang=lang)
def title(D, topic):   # the kept name is five words long and may stop in the middle: the first sentence says it whole
    a = next((x["say"] for x in read(D + "/story.json", {}).get("scenes", []) if x.get("say")), ""); b = a if len(a) <= 64 else a[:62].rsplit(" ", 1)[0].rstrip(",;:") + "…"
    low = lambda t: re.findall(r"\w+", t.lower()); return b.rstrip(".") if a and low(a)[:len(low(topic))] == low(topic) else topic
def seconds(D):   # how long a finished video is; the first characters of its timeline say it
    try: m = re.match(r'\{"n": (\d+), "fps": (\d+)', open(D + "/tl.json").read(60)); return round(int(m[1]) / int(m[2])) if m else 0
    except OSError: return 0
def home():
    V = [x for x in (os.listdir(OUT) if os.path.isdir(OUT) else []) if os.path.isfile(f"{OUT}/{x}/state.json")]; L = []
    for x in V:
        try: L.append(video(x, False))
        except (Stop, OSError, ValueError, KeyError) as e: S.say(f"{x}: {e!r}")   # one broken folder must not empty the list
    P = [dict(id=k, name=p.get("name") or ("Me" if k == "me" else k), langs=sorted(p["samples"]), energy=bool(p.get("opening")), poster=f"/m/person/{k}", own=k.startswith("p-")) for k, p in S.fresh().items()]
    return dict(writer=writer.there(), photos=writer.there() or FINDER.there(), cloud=bool(cloud()), mail=(read(S.CF).get("mail") or {}).get("to"), folder=os.path.basename(settled().rstrip("/\\")) or settled(), phone=bool(read(S.CF).get("phone")), lang=read(S.CF).get("lang", ""), people=P, videos=sorted(L, key=lambda v: -v["asked"]), card=not S.NOCARD, memory=S.machine()[0], weight="feather" if S.NOCARD else "middle", battery=night.battery(), free=round(shutil.disk_usage(tv_paths.WORK).free / 1e9), ready=not missing())
def missing(): return [n for n, f in dict(voice=tv_paths.WORK + tv_paths.exe("voice/bin/cuda/audiocpp_server"), lips=tv_paths.WORK + "small/unet_q8.pt", lips_python=tv_paths.LIPS_PY, edit_python=tv_paths.PY).items() if not os.path.exists(f)]
API = dict(line_tries=line_tries, warm=warm, choose_folder=choose_folder, mail_set=mail_set, mail_off=mail_off, mail_where=mail_where, change=change, minutes=minutes, to_phone=to_phone, home=home, person=person_state, person_yes=person_yes, person_again=person_again, person_away=person_away, words=words, plan=plan, pictures=pictures, picture=picture, make=make, video=video, stop=stop, go_on=go_on, back=back, line=line, moment=moment, swap=swap, language=language, away=away, save=save, show=show, lid=lid, idea=idea, phone=phone, dress=dress)

def media(p):   # address -> file
    k, i = (p.split("/") + [""])[2:4]
    if k == "video": folder(i); return file_of(i)
    if k == "sound": return folder(i) + "/mix.wav"
    if k == "offer":   # one way of saying one line
        m = re.fullmatch(r"(.+)\.([A-Za-z0-9_]{1,12})\.(\d+-[1-3]\.wav|now\.wav)", i); return (f"{folder(m[1])}/{m[2]}.wav" if m[3] == "now.wav" else f"{folder(m[1])}/offer/{m[2]}/{m[3]}") if m else None
    if k == "art":
        i, _, n = i.partition("."); f = f"{folder(i)}/art/{n}"
        return f if re.fullmatch(r"[a-z0-9_]{1,24}\.(jpg|png)", n) else None
    if k == "scene":   # one picture out of the finished video, at a thousandth of a second
        i, _, n = i.partition("."); D = folder(i); v = file_of(i)
        if not v or not re.fullmatch(r"\d{1,6}", n): return None
        d = f"{D}/stills/{int(os.path.getmtime(v))}"; f = f"{d}/{n}.jpg"
        if not os.path.exists(f): os.makedirs(d, exist_ok=True); [shutil.rmtree(x, ignore_errors=True) for x in glob.glob(D + "/stills/*") if os.path.basename(x) != os.path.basename(d)]; ffmpeg("-ss", str(int(n) / 1000), "-i", v, "-vf", "scale=216:-2", "-frames:v", "1", f)
        return f
    if k == "poster":
        D = folder(i); f = D + "/poster.jpg"; v = file_of(i)
        if v and (not os.path.exists(f) or os.path.getmtime(f) < os.path.getmtime(v)): ffmpeg("-ss", "0.6", "-i", v, "-vf", "scale=360:-2", "-frames:v", "1", f)
        return f
    if k == "person": P = S.fresh(); return poster(i, P[i]) if i in P else None
    if k == "draft": return person_dir(i) + "/still.jpg"
    if k == "try": return person_dir(i) + "/try/a.wav"
    if k == "own" and re.fullmatch(r"[0-9a-f]{16}", i): return next((f for f in (f"{PICS}/{i}.jpg", f"{PICS}/{i}_s.jpg") if os.path.exists(f)), f"{PICS}/{i}.jpg")
SCREENS = os.path.realpath(sys.argv[sys.argv.index("--screens") + 1]) if "--screens" in sys.argv else None
class Page(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(s, *a): pass
    def out(s, code, body, kind="application/json; charset=utf-8", **h):
        body = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode(); s.send_response(code); [s.send_header(k.replace("_", "-"), v) for k, v in {"Content-Type": kind, "Content-Length": len(body), "Cache-Control": "no-store", "X-Content-Type-Options": "nosniff", "Cross-Origin-Resource-Policy": "same-origin", **h}.items()]; s.end_headers(); s.command != "HEAD" and s.wfile.write(body)
    def ours(s): return re.fullmatch(r"(127\.0\.0\.1|localhost)(:\d+)?", s.headers.get("Host", "")) is not None   # no other website may reach in through a name that points here
    def do_GET(s):
        if not s.ours(): return s.out(403, {})
        p = urllib.parse.urlparse(s.path).path
        try:
            if SCREENS and p == "/studio/engine.js": return s.out(200, open(H + "/web_engine.js", encoding="utf-8").read().replace("@TOKEN@", TOKEN).encode(), "text/javascript; charset=utf-8")   # the real engine in place of the pretend one
            if SCREENS and not p.startswith(("/m/", "/api/")) and p != "/alive":   # the website's own screens, from a copy of its public folder
                f = os.path.realpath(SCREENS + (urllib.parse.unquote(p) if p != "/" else "/studio.html"))
                if not f.startswith(SCREENS + os.sep) or not os.path.isfile(f): return s.out(404, {})
                return s.file(f)
            if p == "/": return s.out(200, open(H + "/index.html", encoding="utf-8").read().replace("@TOKEN@", TOKEN).encode(), "text/html; charset=utf-8", X_Frame_Options="DENY")
            if p == "/alive": return s.out(200, dict(app="talking-video", of=OUT))
            if p == "/words.js": return s.out(200, open(H + "/words.js", "rb").read(), "text/javascript; charset=utf-8")
            if p == "/font.ttf": return s.out(200, open(S.SOC + "fonts/Figtree.ttf", "rb").read(), "font/ttf", Cache_Control="max-age=86400")
            f = media(p) if p.startswith("/m/") else None
            if not f or not os.path.isfile(f): return s.out(404, {})
            s.file(f)
        except Stop: s.out(404, {})
        except (ConnectionError, TimeoutError): pass
    do_HEAD = do_GET
    def file(s, f):   # in parts, or a video could not be wound back and forth
        n = os.path.getsize(f); r = re.fullmatch(r"bytes=(\d*)-(\d*)", s.headers.get("Range", "")); a, b = 0, n - 1
        if r and (r[1] or r[2]): a, b = (int(r[1]), min(n - 1, int(r[2]) if r[2] else n - 1)) if r[1] else (max(0, n - int(r[2])), n - 1)
        else: r = None
        if a > b: s.send_response(416); s.send_header("Content-Range", f"bytes */{n}"); s.send_header("Content-Length", "0"); return s.end_headers()
        s.send_response(206 if r else 200); r and s.send_header("Content-Range", f"bytes {a}-{b}/{n}"); [s.send_header(*x) for x in (("Content-Type", mimetypes.guess_type(f)[0] or "application/octet-stream"), ("Content-Length", b - a + 1), ("Accept-Ranges", "bytes"), ("Cache-Control", "no-cache"), ("Cross-Origin-Resource-Policy", "same-origin"))]; s.end_headers()
        if s.command == "HEAD": return
        at = a
        while at <= b:   # open only while a piece is read: a player that waits must not stop the video from being moved or remade
            try:
                with open(f, "rb") as x: x.seek(at); c = x.read(min(b - at + 1, 1 << 18))
            except OSError: c = b""
            if not c: s.close_connection = True; return   # it was put away meanwhile
            s.wfile.write(c); at += len(c)
    def do_POST(s):
        u = urllib.parse.urlparse(s.path); q = dict(urllib.parse.parse_qsl(u.query)); n = int(s.headers.get("Content-Length") or 0); s.close_connection = True
        if not s.ours() or s.headers.get("X-App") != TOKEN: return s.out(403, dict(error="reload"))
        try:
            k = u.path[5:] if u.path.startswith("/api/") else ""
            if k == "film": r = film_in(q, s.rfile, n)
            elif k == "own_picture": r = own_picture(q, s.rfile, n)
            elif k in API:
                a = json.loads(s.rfile.read(n)) if 0 < n < 1e6 else {}
                if not isinstance(a, dict): raise ValueError("not a list of names and values")
                r = API[k](**a)
            else: return s.out(404, dict(error="fault"))
            s.out(200, r)
        except Stop as e: s.out(400, dict(error=str(e)))
        except ToolError as e: S.say(e); s.out(400, dict(error="fault", text=str(e)))
        except (ConnectionError, TimeoutError): pass
        except (TypeError, json.JSONDecodeError) as e: S.say(repr(e)); s.out(400, dict(error="fault"))
        except Exception as e: import traceback; traceback.print_exc(); s.out(500, dict(error="fault", text=type(e).__name__))
def window(u):
    for f in (r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", r"C:\Program Files\Microsoft\Edge\Application\msedge.exe", r"C:\Program Files\Google\Chrome\Application\chrome.exe"):
        if os.path.exists(f): return subprocess.Popen([f, "--app=" + u, "--window-size=1180,860"])
    webbrowser.open(u)
if __name__ == "__main__":
    if sys.stdout is None: sys.stdout = sys.stderr = open(OUT + "/app_log.txt", "a", encoding="utf-8", buffering=1) if os.path.isdir(OUT) else open(os.devnull, "w")   # double-clicked: there is no black window to write to
    import urllib.request; quiet = "--no-window" in sys.argv; first = int(sys.argv[sys.argv.index("--port") + 1]) if "--port" in sys.argv else 8717
    class Door(ThreadingHTTPServer):
        allow_reuse_address = False; daemon_threads = True   # Windows would let two programs share one door
        def server_bind(s): s.socket.setsockopt(socket.SOL_SOCKET, getattr(socket, "SO_EXCLUSIVEADDRUSE", socket.SO_REUSEADDR), 1); super().server_bind()
    def ours(u):
        try: x = json.load(urllib.request.urlopen(u + "alive", timeout=2)); return x.get("app") == "talking-video" and x.get("of", OUT) == OUT
        except (OSError, ValueError, AttributeError): return False
    with night.once(OUT + "/app.lock"):   # two double-clicks: the second waits here until the first has its door
        X = None
        for port in range(first, first + 10):
            u = f"http://127.0.0.1:{port}/"
            try: X = Door(("127.0.0.1", port), Page); threading.Thread(target=X.serve_forever, daemon=True).start(); break
            except OSError:   # taken: by us, then only the window is shown; by another program, then the next door
                if ours(u): quiet or window(u); sys.exit()
    if not X: sys.exit("no free door")
    threading.Thread(target=S.wake_all, daemon=True).start(); print("open", u, "| missing:", missing() or "nothing", flush=True); quiet or window(u); threading.Event().wait()
