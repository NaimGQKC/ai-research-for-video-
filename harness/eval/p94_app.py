"""Attacks the app's server (harness/product/app/app.py) with everything a person, a broken file or another website could send.  Nothing is rendered ("dry").   p94_app.py FINISHED_VIDEO_DIR SETTINGS.json EMPTY_DIR     about a minute
Every line is one check: ok or WRONG, with what came back."""
import atexit, concurrent.futures as cf, http.client, json, os, re, shutil, socket, subprocess, sys, time
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + "/"; VID, CFG, T = sys.argv[1:4]; PORT = 8741; right = wrong = 0; bad = []
J = json.load(open(CFG, encoding="utf-8")); J = {k: J[k] for k in ("python", "path", "people")}; J.update(videos=T + "/videos", downloads=T + "/saved", phone_test=T + "/phone", folder_test=T + "/chosen", dry=True); os.makedirs(J["videos"], exist_ok=True); C = T + "/c.json"; json.dump(J, open(C, "w", encoding="utf-8"))
E = dict(os.environ, TALKING_VIDEO_CONFIG=C, PYTHONUTF8="1"); LOG = open(T + "/app.log", "w", encoding="utf-8")
def app(port=PORT): return subprocess.Popen([sys.executable, "-u", R + "harness/product/app/app.py", "--no-window", "--port", str(port)], env=E, stdin=subprocess.DEVNULL, stdout=LOG, stderr=LOG)
def req(m, p, body=None, port=PORT, **h):
    c = http.client.HTTPConnection("127.0.0.1", port, timeout=60); c.request(m, p, body, {k.replace("_", "-"): v for k, v in h.items()}); r = c.getresponse(); b = r.read(); c.close(); return r.status, b, dict(r.getheaders())
def up(port=PORT):
    for _ in range(60):
        try: return req("GET", "/alive", port=port)[0] == 200
        except OSError: time.sleep(.25)
def ok(name, good, got=""):
    global right, wrong
    if good: right += 1
    else: wrong += 1; bad.append(name)
    print("ok   " if good else "WRONG", name, "" if good else "| " + str(got)[:300], flush=True)
def api(k, /, **a): s, b, _ = req("POST", "/api/" + k, json.dumps(a), X_App=TOK); return s, json.loads(b)
def code(name, want, k, /, **a): s, r = api(k, **a); ok(name, s == 400 and r.get("error") == want, (s, r))
def fine(name, k, /, **a): s, r = api(k, **a); ok(name, s == 200, (s, r)); return r
A = app(); atexit.register(A.kill); up(); TOK = re.search(r'["\']([\w-]{20,})["\']', req("GET", "/")[1].decode())[1]
who = next(k for k, p in J["people"].items() if "en" in p["samples"] and "es" not in p["samples"])
# --- other websites and strange addresses
ok("no token is refused", req("POST", "/api/home", "{}")[0] == 403); ok("wrong token is refused", req("POST", "/api/home", "{}", X_App="x" * 22)[0] == 403)
ok("a foreign name for this address is refused", req("GET", "/", Host="evil.example")[0] == 403); ok("page cannot be framed", req("GET", "/")[2].get("X-Frame-Options") == "DENY")
for p in ("/../../CLAUDE.md", "/m/video/../../x", "/m/video/..%2f..%2fc.json", "/m/own/../../c", "/m/person/../../x", "/m/try/..", "/m/", "/m/video/", "/c.json", "/app.py"): ok("nothing at " + p, req("GET", p)[0] in (403, 404), p)
for b in ("", "[]", "{", '{"x":1}', '"a"'): s = req("POST", "/api/plan", b, X_App=TOK)[0]; ok(f"nonsense body {b!r} does not hurt", s in (400, 500), s)
ok("still alive after nonsense", up()); ok("unknown action", req("POST", "/api/__init__", "{}", X_App=TOK)[0] == 404)
# --- words
W = "The bakery on my street closes in March and nobody in the neighbourhood knows why."
code("no words", "short", "words", text="", who=who); code("only spaces", "short", "words", text=" \n\t ", who=who); code("7 words", "short", "words", text="one two three four five six seven", who=who)
P = fine("8 words", "words", text="My bakery on the corner closes in March.", who=who); code("161 words", "long", "words", text=" ".join(["word"] * 161), who=who)
code("Spanish text, English voice", "no_voice_es", "words", text="Mi panadería de la esquina cierra en marzo y nadie sabe por qué.", who=who)
for n, t in {"160 words": " ".join(["This bakery closes in March and nobody knows why."] * 17 + ["Do", "you", "know", "why", "it", "is?", "Tell"]), "no full stops": W[:-1] + " and so we all went there one last time to buy bread and say thank you to the man who gets up at four every day", "one word a line": W.replace(" ", "\n"), "emoji": "I love this bakery 🥐🥐 so much 😭 and it closes in March forever 💔.", "only emoji and 8 words": "🥐 my my my my my my my bakery closes.", "markup": '<script>alert(1)</script> My <b>bakery</b> closes in March & "nobody" knows \'why\' at all.', "numbers": "It cost €1,250.50 in 2024, then 3% more, at 14:30 on 1/2 for 1.000.000 people.", "capitals": W.upper(), "a link": "Go to https://example.com/a?b=c&d=e to see why my bakery closes in March this year.", "very long word": "My bakery closes and " + "a" * 200 + " nobody in the street knows why.", "dots": "Wait... what?! My bakery... closes?! In March!!! And nobody -- nobody -- knows (really) why.", "curly quotes": "“My bakery closes”, said the man, ‘in March’ — and nobody… knows why it closes.", "other letters": "My bakery Żółć in Łódź closes in March, says señor Müller from 東京 today.", "null and control": "My bakery\x00 closes\x07 in March and nobody in the street knows why."}.items():
    r = fine("words: " + n, "words", text=t, who=who)
    if r.get("script"): fine("  and it can be planned again", "plan", k=r["script"]); s = " ".join(x["say"] for x in r["shots"]); ok("  nothing left out", n in ("null and control",) or re.findall(r"\w+", s) == re.findall(r"\w+", t), s)
ok("unknown person falls back", api("words", text=W, who="p-nobody")[0] == 200); k = P["script"]
r = fine("headline of 9 words is cut", "words", text=W, who=who, title="one two three four five six seven eight nine"); ok("  to five", r.get("title") == "one two three four five", r.get("title")); fine("headline with markup and emoji", "words", text=W, who=who, title="<b>Why?</b> 🥐")
fine("headline of one huge word", "words", text=W, who=who, title="A" * 80)
# --- pictures
P = api("words", text=open(VID + "/said.json", encoding="utf-8").read() and " ".join(x["say"] for x in json.load(open(VID + "/story.json", encoding="utf-8"))["scenes"]), who=who)[1]; k = P["script"]; art = next(i for i, s in enumerate(P["shots"]) if s["can"]); face = next(i for i, s in enumerate(P["shots"]) if not s["can"])
code("picture on a face", "no_script", "picture", k=k, shot=face, title="x.jpg"); code("picture 99", "no_script", "picture", k=k, shot=99, title="x"); code("picture -1", "no_script", "picture", k=k, shot=-1, title="x"); code("a file of the computer as picture", "picture_kind", "picture", k=k, shot=art, title="file:C:/Windows/win.ini"); code("own picture with a path", "picture_kind", "picture", k=k, shot=art, title="own:../../x")
for n, b, w in (("empty file", b"", 400), ("text as picture", b"hello" * 99, 400), ("cut off jpeg", open(VID + "/poster.jpg", "rb").read()[:300], 400), ("real jpeg", open(VID + "/poster.jpg", "rb").read(), 200)):
    s, b, _ = req("POST", "/api/own_picture", b, X_App=TOK); ok("upload: " + n, s == w, (s, b))
own = json.loads(b); r = fine("own picture is used", "picture", k=k, shot=art, title=own["title"], small=own["small"]); r2 = fine("  and taken away", "picture", k=r["script"], shot=art, title=""); ok("  really", not r2["shots"][art]["picture"])
r3 = api("words", text=" ".join(s["say"] for s in P["shots"]), who=who, title="New headline", like=r["script"])[1]; ok("a headline keeps the picture", any(s["picture"] for s in r3["shots"]), r3); ok("odd 'like' is ignored", api("words", text=W, who=who, like="../../x")[0] == 200)
# --- make, twice, together
code("make an unknown script", "no_script", "make", k="nope-nope"); code("make with a path", "no_script", "make", k="../x")
with cf.ThreadPoolExecutor(6) as X: L = list(X.map(lambda _: api("make", k=k, weight="feather"), range(6)))
ok("six clicks on Make at once: one video", all(s == 200 for s, _ in L) and len({r["id"] for _, r in L}) == 1, L); i = L[0][1].get("id")
for f in ("0", "5", "9999", "-3", "abc", "7.5", "", None): s, r = api("make", k=r3["script"], weight="middle", face=f); ok(f"seconds of face = {f!r}", s == 200, (s, r))
seen_ = []   # a status read while it is written once looked damaged, one time in six (30 December)
for _ in range(10):
    with cf.ThreadPoolExecutor(6) as X: [*X.map(lambda q: api("make", k=k, weight="heavy") if q % 2 else api("home"), range(6))]
    q = api("make", k=k, weight="heavy")[1]["id"]; seen_.append(api("video", i=q)[1].get("state")); api("stop", i=q)
ok("ten times start, stop and look, all at once: never damaged", seen_ == ["waiting"] * 10, seen_)
s, r = api("make", k=k, weight="giant"); ok("unknown weight becomes the middle one", s == 200, r)
if i: code("waiting video cannot be deleted", "in_use", "away", i=i); r = fine("stop it", "stop", i=i); ok("  stopped", r.get("state") == "stopped", r); code("stop twice", "not_running", "stop", i=i); r = fine("go on", "go_on", i=i); code("go on twice", "not_stopped", "go_on", i=i); api("stop", i=i); fine("delete it", "away", i=i); code("delete twice", "no_video", "away", i=i)
# --- a finished video
F = os.path.basename(VID.rstrip("/")); D = f"{T}/videos/{F}"; shutil.copytree(VID, D, dirs_exist_ok=True); r = fine("finished video opens", "video", i=F); n = os.path.getsize(f"{D}/{F}.mp4"); u = f"/m/video/{F}"
s, b, h = req("GET", u, Range="bytes=0-99"); ok("winding: first 100 bytes", s == 206 and len(b) == 100, (s, len(b))); s, b, h = req("GET", u, Range="bytes=-50"); ok("winding: last 50", s == 206 and len(b) == 50); ok("winding: past the end", req("GET", u, Range=f"bytes={n + 5}-")[0] == 416); ok("whole file", len(req("GET", u)[1]) == n); ok("nonsense range gives all", req("GET", u, Range="bytes=abc")[0] == 200)
a = fine("save", "save", i=F); b_ = fine("save again", "save", i=F); ok("  no second copy of the same file", len(os.listdir(T + "/saved")) == 1, os.listdir(T + "/saved")); L = [x["say"] for x in r["lines"]]
code("change nothing that exists", "no_line", "line", i=F, say="these words are not in it"); code("new words: too few", "line_short", "line", i=F, say=L[1], new="No."); code("new words: too many", "line_long", "line", i=F, say=L[1], new=" ".join(["word"] * 60))
s, r = api("moment", i=F, what="cover", at="abc"); ok("moment 'abc'", s == 400, (s, r)); code("unknown moment action", "fault", "moment", i=F, what="explode", at=1)
fine("change a line", "line", i=F, say=L[1], new="Writers in Paris signed a very angry letter."); r = api("video", i=F)[1]; ok("  it is waiting now", r["state"] == "waiting", r); s, r = api("line", i=F, say=L[2]); ok("  a second change must wait", s == 400, (s, r)); r = fine("  stop the change", "stop", i=F); ok("  the finished video is back", r["state"] == "finished" and r["url"], r); ok("  with the old words", [x["say"] for x in r["lines"]] == L, r["lines"]); ok("  and its word times", os.path.exists(D + "/words.json")); r = fine("hide the face after that", "moment", i=F, what="cover", at=1); r = fine("  stop it", "stop", i=F); code("  and the wrong moment is told apart", "no_face_there", "moment", i=F, what="cover", at=999)
# --- broken folders, people
os.makedirs(T + "/videos/broken-one", exist_ok=True); open(T + "/videos/broken-one/state.json", "w").write("{half"); os.makedirs(T + "/videos/empty-one", exist_ok=True); r = fine("home with a broken folder", "home"); ok("  the others are there", any(v["id"] == F for v in r.get("videos", [])))
# --- no line so short that its voice cannot be told apart
r = fine("a script with a two-word end", "words", text="I sent one honest email and my client fired me. I wrote to her: your house is forty thousand too expensive. Two minutes later she answers. You're fired. Three months later. Same house. Forty thousand cheaper. And guess who calls me? So tell people the truth early. It's cheaper.", who=who); sc = [x["say"] for x in json.load(open(f"{T}/videos/scripts/{r['script']}.json", encoding="utf-8"))["story"]["scenes"] if x.get("say")]; ok("  no line of it is shorter than five words", min(len(x.split()) for x in sc) >= 5, sc); ok("  and every word is kept", len(" ".join(sc).split()) == 49, len(" ".join(sc).split()))
r = fine("a script that opens with one word", "words", text="Stop. Do not sell your house in winter, wait until spring.", who=who); ok("  the word goes with the next sentence", r["shots"][0]["say"].startswith("Stop. Do not"), r["shots"][0])
# --- one language everywhere
fine("the app's language is kept", "language", lang="es"); ok("  and read back", api("home")[1].get("lang") == "es"); code("no other language", "fault", "language", lang="fr"); fine("back to English", "language", lang="en")
JS = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "product/app/words.js"), encoding="utf-8").read() + ";const k=(o,p='')=>Object.entries(o).flatMap(([a,b])=>b&&typeof b=='object'&&!Array.isArray(b)?k(b,p+a+'.'):[p+a]),a=k(WORDS.en),b=k(WORDS.es),v=(o)=>Object.entries(o).flatMap(([q,x])=>typeof x=='object'?v(x):[[q,x]]),E=Object.fromEntries(v(WORDS.en));console.log(JSON.stringify([a.filter(x=>!b.includes(x)),b.filter(x=>!a.includes(x)),v(WORDS.es).filter(([q,x])=>x===E[q]&&/[a-z]{4} [a-z]{3}/.test(x))]))"
r = json.loads(subprocess.run(["node", "-e", JS], capture_output=True, text=True, encoding="utf-8").stdout or "[1]"); ok("every text is there in both languages, none left in English", r == [[], [], []], r)
# --- another photo in a finished video
X = T + "/videos/swap-one"; os.makedirs(X + "/art", exist_ok=True); open(X + "/swap-one.mp4", "wb").write(b"old"); open(X + "/art/a1.jpg", "wb").write(b"x"); cl = next(iter(J["people"].values()))["clip"]
SH = [dict(at=["a", 0], show="face"), dict(at=["b", 0], show="art", art="words", lines=["one"], back="a1"), dict(at=["b", 5], show="art", art="words", lines=["two"], back="s1"), dict(at=["c", 0], show="art", art="words", lines=["three"], icon="icon_x")]
FU = [SH[0], SH[1], dict(at=["b", 5], show="face"), SH[3]]; ST = dict(person=cl, scenes=[dict(id="a", say="hello there you"), dict(id="b", say="one two three four five six seven eight"), dict(id="c", say="nine ten")], shots=SH, face_made=SH, shots_full=FU, spare=[dict(at=["b", 5], back="s1")], images=dict(a1="art/a1.jpg", s1="art/s1.jpg"), face_seconds=5)
def fresh_one(): json.dump(ST, open(X + "/story.json", "w")); json.dump(dict(a1="pd:x", s1="pd:y"), open(X + "/photos.json", "w")); json.dump(dict(state="finished", asked=1, topic="swap"), open(X + "/state.json", "w")); open(X + "/swap-one.mp4", "wb").write(b"old")
fresh_one(); GOOD = "pd:7d7c9b57-4f07-50ac-ba37-5e170f7deece"; r = fine("a finished video shows its cards", "video", i="swap-one"); ok("  every scene, two with their photo", [(c["kind"], bool(c["picture"])) for c in r.get("cards", [])] == [("face", False), ("photo", True), ("photo", True), ("photo", False)], r.get("cards"))
ok("  its name is the whole first sentence", api("video", i="swap-one")[1]["topic"] == "swap" , api("video", i="swap-one")[1]["topic"]); ok("  the photo opens", req("GET", "/m/art/swap-one.a1.jpg")[0] == 200); ok("  nothing else does", all(req("GET", p)[0] != 200 for p in ("/m/art/swap-one.../story.json", "/m/art/swap-one.story.json", "/m/art/swap-one", "/m/art/.a1.jpg", "/m/art/swap-one.%2e%2e%2fstory.json")))
for n, c in (("no change", {}), ("a list", [1]), ("a face", {"0": dict(title=GOOD)}), ("no such card", {"99": dict(title=GOOD)}), ("minus one", {"-1": dict(title=GOOD)}), ("words for a number", {"x": dict(title=GOOD)}), ("no choice in it", {"1": "photo"}), ("a file of the computer", {"1": dict(title="file:C:/Windows/win.ini")}), ("a strange number", {"1": dict(title="pd:../../x")}), ("somebody's own that is not there", {"1": dict(title="own:0123456789abcdef")})):
    q = api("swap", i="swap-one", change=c); ok(f"photo change refused: {n}", q[0] == 400 and open(X + "/swap-one.mp4", "rb").read() == b"old" and json.load(open(X + "/story.json")) == ST, q)
fine("three changes at once", "swap", i="swap-one", change={"1": dict(title=GOOD), "2": dict(title=""), "3": dict(title=GOOD)}); Y = json.load(open(X + "/story.json")); b = [h.get("back") for h in Y["shots"]]
ok("  new photo, plain card, new photo for the icon", b[1] == b[3] and b[1][0] == "r" and not b[2] and "icon" not in Y["shots"][3], b); ok("  the same in the full plan, so that a later change keeps it", Y["shots"] == Y["face_made"] and [h.get("back") for h in Y["shots_full"]] == [None, b[1], None, b[1]] and Y["spare"] == [dict(at=["b", 5], back="")], Y["spare"]); ok("  the version before is kept", os.path.exists(X + "/before/1/swap-one.mp4") and json.load(open(X + "/before/1/story.json")) == ST)
ok("  not twice while it is made", api("swap", i="swap-one", change={"1": dict(title="")})[0] == 400)
# --- everything changed on the page in one go
for n, c, w in (("nothing", {}, "fault"), ("lines that are no list", dict(lines="x"), "fault"), ("a line without its words", dict(lines=[{}]), "fault"), ("a line that is not there", dict(lines=[dict(say="never said this", new="")]), "no_line"), ("too short", dict(lines=[dict(say="hello there you", new="no")]), "line_short"), ("too long", dict(lines=[dict(say="hello there you", new="very " * 40)]), "line_long")):
    fresh_one(); q = api("change", i="swap-one", **c); ok(f"change refused: {n}", q[0] == 400 and q[1].get("error") == w and json.load(open(X + "/story.json")) == ST and open(X + "/swap-one.mp4", "rb").read() == b"old", q)
fresh_one(); fine("a picture, other words and a line said again, together", "change", i="swap-one", pictures={"1": dict(title=GOOD)}, lines=[dict(say="hello there you", new="hello there all of you"), dict(say="nine ten", new="")]); Y = json.load(open(X + "/story.json")); S3 = {x["id"]: x for x in Y["scenes"]}
fresh_one(); fine("a picture and other words for the same line", "change", i="swap-one", pictures={"2": dict(title=GOOD)}, lines=[dict(say="one two three four five six seven eight", new="well one two three four five six seven eight")]); Z = json.load(open(X + "/story.json")); at = [h["at"][1] for h in Z["shots"] if h.get("back", "").startswith("r")]
ok("  the picture is still where it was chosen, one word later", at == [6] or (len(at) == 1 and abs(at[0] - 6) <= 2), [(h["at"], h["show"], h.get("back")) for h in Z["shots"]])
ok("  all of it is in the story", S3["a"]["say"] == "hello there all of you" and S3["c"].get("again") == 1 and any(h.get("back", "").startswith("r") for h in Y["shots"]), Y)
# --- one line heard three new ways, one picked
import glob as G
def quiet():   # the videos earlier checks left waiting are put aside, or nothing may use the graphics card
    for f in G.glob(T + "/videos/*/state.json"):
        try: x = json.load(open(f))
        except ValueError: continue
        if x.get("state") in ("waiting", "making"): json.dump(dict(x, state="stopped"), open(f, "w"))
def offer_done(line, files): json.dump(dict(state="ready", say="hello there you", t=time.time(), files=files), open(f"{X}/offer/{line}/now.json", "w")); [open(f"{X}/offer/{line}/{f}", "wb").write(b"RIFF" + f.encode()) for f in files]
shutil.rmtree(X + "/offer", ignore_errors=True); fresh_one(); quiet(); code("ways: a line that is not there", "no_line", "line_tries", i="swap-one", say="never said this")
r = fine("three ways of one line are asked for", "line_tries", i="swap-one", say="hello there you"); ok("  it is working, nothing of the video touched", r.get("state") == "working" and json.load(open(X + "/story.json")) == ST and os.path.exists(X + "/swap-one.mp4"), r)
ok("  asking again while it works starts nothing new", api("line_tries", i="swap-one", say="hello there you")[1].get("state") == "working"); code("  no change to the video meanwhile", "in_use", "change", i="swap-one", lines=[dict(say="hello there you", new="")])
code("  and no second line meanwhile", "gpu_busy", "line_tries", i="swap-one", say="nine ten")
offer_done("a", ["1-1.wav", "1-2.wav"]); r = fine("they are ready", "line_tries", i="swap-one", say="hello there you"); ok("  two to hear", [t["file"] for t in r["takes"]] == ["1-1.wav", "1-2.wav"], r); open(X + "/a.wav", "wb").write(b"RIFFnow"); r = api("line_tries", i="swap-one", say="hello there you")[1]; ok("  and the one there now", req("GET", r["now"])[:2] == (200, b"RIFFnow")); ok("  and they play", req("GET", r["takes"][1]["url"])[:2] == (200, b"RIFF1-2.wav"))
ok("  nothing else can be fetched that way", all(req("GET", q)[0] != 200 for q in ("/m/offer/swap-one.a.now.json", "/m/offer/swap-one.a.9-1.wav", "/m/offer/swap-one...%2f.1-1.wav", "/m/offer/swap-one.a.%2e%2e%2f1-1.wav")))
for n, t in (("a file that is not there", "7-1.wav"), ("a path", "../../story.json")): code("pick refused: " + n, "no_line", "change", i="swap-one", lines=[dict(say="hello there you", new="", take=t)])
fine("one is picked", "change", i="swap-one", lines=[dict(say="hello there you", new="", take="1-2.wav")]); Y = json.load(open(X + "/story.json")); q = Y["scenes"][0]; ok("  the story says which, and the line is made again", q.get("take") == "offer/a/1-2.wav" and q.get("again") == 1 and json.load(open(X + "/state.json"))["state"] == "waiting", q)
quiet(); json.dump(dict(state="finished", asked=1, topic="swap"), open(X + "/state.json", "w")); fine("other words afterwards", "change", i="swap-one", lines=[dict(say="hello there you", new="hello there all of you")]); ok("  forget the picked way", "take" not in json.load(open(X + "/story.json"))["scenes"][0])
fresh_one(); quiet(); open(X + "/swap-one.mp4", "wb").write(os.urandom(40_000_000)); s = socket.create_connection(("127.0.0.1", PORT)); s.sendall(f"GET /m/video/swap-one HTTP/1.1\r\nHost: 127.0.0.1:{PORT}\r\n\r\n".encode()); s.recv(1000); time.sleep(1)   # a player that has stopped reading halfway
fine("a change while the video is still being sent to the page", "change", i="swap-one", lines=[dict(say="hello there you", new="")]); s.close()
for how in ("closed", "torn"):   # the page is refreshed in the middle of an upload
    n0 = set(os.listdir(T + "/videos/people")) if os.path.isdir(T + "/videos/people") else set(); s = socket.create_connection(("127.0.0.1", PORT)); s.sendall(f"POST /api/film?yes=1&name=Half HTTP/1.1\r\nHost: 127.0.0.1:{PORT}\r\nX-App: {TOK}\r\nContent-Length: 9000000\r\n\r\n".encode() + b"x" * 2000000); how == "torn" and s.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, b"\1\0\0\0"); time.sleep(.4); s.close(); time.sleep(1); left = set(os.listdir(T + "/videos/people")) - n0 if os.path.isdir(T + "/videos/people") else set(); ok(f"an upload that was {how} leaves nothing behind", not left, left)
os.makedirs(T + "/videos/hurt-one", exist_ok=True); open(T + "/videos/hurt-one/hurt-one.mp4", "wb").write(b"x"); open(T + "/videos/hurt-one/state.json", "w").write(""); r = fine("home with a damaged finished video", "home"); ok("  it is still in the list, finished", any(v["id"] == "hurt-one" and v["state"] == "finished" for v in r.get("videos", [])), [(v["id"], v["state"]) for v in r.get("videos", [])])
r = fine("words, with damaged videos around", "words", text="Here is something quite new to say about boats. They float on water, and people like that a lot. Go and see one."); r = fine("  a new video can be made all the same", "make", k=r.get("script")); fine("  and be stopped", "stop", i=r.get("id"))
# --- save under a chosen name, another folder, the site's upload page
fresh_one()
r = fine("save under a name", "save", i="swap-one", name='My bakery: "Sundays" <1>?.mp4'); ok("  the name is made safe", r.get("file") == "My bakery Sundays 1.mp4" and os.path.isfile(J["downloads"] + "/" + r.get("file", "-")), r)
ok("  saved twice, one file", api("save", i="swap-one", name="My bakery Sundays 1")[1].get("file") == "My bakery Sundays 1.mp4"); ok("  a reserved name", api("save", i="swap-one", name="con")[1].get("file") == "video con.mp4"); ok("  a path is only a name", "/" not in api("save", i="swap-one", name="..\\..\\x")[1].get("file", "/") and not os.path.exists(T + "/x.mp4"))
ok("posting buttons are gone", api("post_to", i="swap-one", where="youtube")[0] != 200)
ok("email: a company it cannot use", api("mail_set", address="me@outlook.com", password="abcdefghijkl") == (400, {"error": "mail_who"}))
ok("email: a password too short", api("mail_set", address="a@gmail.com", password="x")[1] == {"error": "mail_pw"})
ok("email: a password with an accent is refused and not echoed", api("mail_set", address="a@gmail.com", password="contrase\u00f1a123") == (400, {"error": "mail_pw"}))
ok("email: two receivers are refused", api("mail_set", address="x@other.com, me@gmail.com", password="abcdefghijkl")[1] == {"error": "mail_who"}); ok("email: an address with an accent", api("mail_set", address="jos\u00e9@gmail.com", password="abcdefghijkl")[1] == {"error": "mail_who"})
r = fine("email set up", "mail_set", address=" Someone@gmail.com ", password="abcd efgh ijkl mnop"); K = open(C, encoding="utf-8").read()
ok("  kept locked, not as typed", json.loads(K).get("mail", {}).get("to") == "Someone@gmail.com" and "abcdefgh" not in K and "abcd efgh" not in K, r)
ok("  a test letter was written", os.path.isfile(T + "/mail.eml") and b"Someone@gmail.com" in open(T + "/mail.eml", "rb").read())
h_ = api("home")[1]; ok("  the page hears the address, never the password", h_.get("mail") == "Someone@gmail.com" and "secret" not in json.dumps(h_))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/product/connector"); import run as RUN; os.makedirs(T + "/mv", exist_ok=True); json.dump(dict(lang="es"), open(T + "/mv/story.json", "w")); open(T + "/mv/mv.mp4", "wb").write(b"0" * 5000); json.dump({}, open(T + "/mv/state.json", "w"))
RUN.email_it(T + "/mv", T + "/mv/mv.mp4", True, C, "my topic"); M = open(T + "/mail.eml", "rb").read(); ok("  a finished video is sent with the film, in Spanish", b"mv.mp4" in M and b"video/mp4" in M and b"listo" in M and json.load(open(T + "/mv/state.json")).get("mail") == "sent", M[:200])
RUN.email_it(T + "/mv", T + "/mv/mv.mp4", False, C, "my topic"); M = open(T + "/mail.eml", "rb").read(); ok("  a stopped one is told without a film", b"video/mp4" not in M and b"parado" in M)
fine("email off", "mail_off"); ok("  forgotten", "mail" not in json.load(open(C, encoding="utf-8")) and api("home")[1].get("mail") is None)
os.remove(T + "/mail.eml"); RUN.email_it(T + "/mv", T + "/mv/mv.mp4", True, C, "x"); ok("  switched off, nothing is sent", not os.path.exists(T + "/mail.eml"))
ok("  the text for the post has no codes and no notes", all("pd:" not in api("video", i="swap-one")[1].get("post", "") and "not for the post" not in api("video", i="swap-one")[1].get("post", "") for _ in [0]))
r = fine("another folder", "choose_folder"); ok("  the next save goes there", r.get("folder") == "chosen" and api("save", i="swap-one", name="there")[1].get("folder") == "chosen" and os.path.isfile(T + "/chosen/there.mp4"), r)
for n, q, b, w in (("no consent", "name=A", b"x" * 99, "no_consent"), ("empty film", "yes=1&name=A", b"", "film_size"), ("for an unknown person", "yes=1&of=p-nobody", b"x" * 99, "no_person"), ("energy for an unknown person", "yes=1&energy=p-nobody", b"x" * 99, "no_person"), ("energy with a path", "yes=1&energy=../..", b"x" * 99, "no_person")): s, x, _ = req("POST", "/api/film?" + q, b, X_App=TOK); ok("film: " + n, s == 400 and json.loads(x)["error"] == w, (s, x))
for n in ("", "%20%20", "%3Cb%3EX%3C%2Fb%3E", "%F0%9F%A5%90", "a" * 300, "Jos%C3%A9%20Mar%C3%ADa", "..%2F..%2Fx", "CON"): s, x, _ = req("POST", f"/api/film?yes=1&name={n}", b"x" * 99, X_App=TOK); x = json.loads(x); ok(f"name {n[:20]!r}", s == 200 and re.fullmatch(r"p-[a-z0-9-]{1,40}", x.get("id", "")), (s, x))
pid = x["id"]; code("yes before it is ready", "not_ready", "person_yes", i=pid); code("again before it is ready", "no_more", "person_again", i=pid); code("forget nobody", "no_person", "person_away", i="p-zz"); ok("forget 'me' is refused", api("person_away", i="me")[0] == 400)
c = http.client.HTTPConnection("127.0.0.1", PORT, timeout=9); c.putrequest("POST", "/api/film?yes=1&name=Cut"); c.putheader("X-App", TOK); c.putheader("Content-Length", "100000"); c.endheaders(); c.send(b"x" * 500); c.sock.shutdown(socket.SHUT_WR); r = c.getresponse(); ok("upload cut off halfway", r.status == 400 and b"film_broken" in r.read(), r.status); c.close()
with cf.ThreadPoolExecutor(30) as X: L = list(X.map(lambda _: api("home")[0], range(60))); ok("60 questions at once", L == [200] * 60, L)
# --- starting it: twice, or when the door is taken
B = app(); ok("second start hands over to the first", B.wait(30) == 0); Z = [app(PORT + 1) for _ in range(3)]; up(PORT + 1); end = time.time() + 25
while sum(z.poll() is None for z in Z) > 1 and time.time() < end: time.sleep(.5)   # a busy computer needs longer to start them
time.sleep(1); n = sum(z.poll() is None for z in Z); ok("three starts at the same moment leave one running", n == 1, n); [z.kill() for z in Z]
q = socket.socket(); q.bind(("127.0.0.1", PORT + 5)); q.listen(); z = app(PORT + 5); up(PORT + 6); ok("door taken by another program: another door", z.poll() is None and up(PORT + 6), z.poll()); z.kill(); q.close()
A.kill(); LOG.close(); t = open(T + "/app.log", encoding="utf-8", errors="replace").read(); print("tracebacks in the log:", t.count("Traceback")); print(f"{right} right, {wrong} wrong", bad)
