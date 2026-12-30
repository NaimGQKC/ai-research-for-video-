"""Acted scenes: is the right thing acted out for a sentence, and nothing for a trap?  No voice, no graphics card, a few seconds.   p96_scenes.py"""
import json, os, random, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + "/../product/social"); import act, shots, write
n = [0, []]
def ok(name, good, note=""): n[0] += good; good or n[1].append(name); print("ok   " if good else "WRONG", name, "" if good else "| " + str(note)[:300])
def best(s, lang="en", sign=("", ""), known=""): t = s.split(); return sorted(act.scenes(t, shots.clauses(s), 0, len(t), lang, False, sign, known), key=lambda x: -x[0])[0][1]
S = [("en", "I wrote: your house is too expensive.", "email", dict(text="Your house is too expensive.")), ("en", "Eighteen minutes later, she texted: you're fired.", "notice", dict(span=18, text="You're fired.")), ("en", "My boss said, take the week off.", "chat", dict(name="Boss")),
     ("en", "I asked, how much? He said, four hundred.", "chat", {}), ("en", "Sarah called me at the office yesterday.", "call", dict(who="Sarah")), ("en", "Then my phone rang in the car.", "call", dict(who="Unknown number")), ("en", "I googled how to sell a house.", "search", dict(text="How to sell a house.")),
     ("en", "How much is your house really worth?", "search", {}), ("en", "For three weeks he slept under the table.", "calendar", dict(n=21, unit="days")), ("en", "Nothing happened for six months in a row.", "calendar", dict(n=6, unit="months")), ("en", "We lived there for eleven years.", "calendar", dict(n=11, unit="years")),
     ("en", "I do this every day before breakfast.", "calendar", dict(every=1)), ("en", "You have to pay it by Friday.", "calendar", dict(ring=4)), ("en", "It takes about forty five minutes.", "clock", dict(n=45, unit="minutes")), ("en", "The best coffee costs one euro.", "tag", dict(to=1, post="€")),
     ("en", "The price fell from $440,000 to $400,000.", "tag", dict(was=440000, to=400000, pre="$")), ("en", "He paid four hundred thousand dollars for it.", "tag", dict(to=400000, pre="$")), ("en", "No camera crew, no studio, no monthly bill.", "todo", dict(items=["Camera crew", "Studio", "Monthly bill"], no=1)),
     ("en", "Buy milk, eggs, bread and butter.", "todo", {}), ("en", "Writers in Paris signed a letter against it.", "paper", {}), ("en", "The dog put its head on the pillow.", "photo", {}),
     ("es", "Le escribí: tu casa es demasiado cara.", "email", dict(text="Tu casa es demasiado cara.")), ("es", "Diez minutos después me contestó: vale, lo dejamos.", "notice", dict(span=10)), ("es", "Mi jefe me dijo: tómate la semana libre.", "chat", dict(name="Jefe")), ("es", "El tercer día me llamó mi madre.", "call", dict(who="Madre")),
     ("es", "Busqué cuánto puede subir el alquiler.", "search", dict(text="Cuánto puede subir el alquiler.")), ("es", "Dejé el azúcar durante treinta días.", "calendar", dict(n=30, unit="days")), ("es", "Tienes que pagarlo antes de el viernes.", "calendar", dict(ring=4)), ("es", "Se tarda unos veinticinco minutos en hacerlo.", "clock", None),
     ("es", "Pagaba setecientos euros por un piso pequeño.", "tag", dict(to=700, post="€")), ("es", "Pagó cuatrocientos mil euros por la casa.", "tag", dict(to=400000)), ("es", "Sin cámaras, sin estudio, sin cuota mensual.", "todo", dict(no=1)), ("es", "¿Cuánto vale de verdad tu casa hoy?", "search", {})]
for lang, s, a, want in S:
    h = best(s, lang)
    if want is None: ok(f"{lang}: {s} -> no wrong number", h["art"] != "clock" or h["n"] == 25, h); continue
    ok(f"{lang}: {s} -> {a}", h["art"] == a and all(h.get(k) == v for k, v in want.items()), h)
S += [("en", "So I called my biggest client.", "call", dict(who="Client", out=1)), ("es", "Entonces llamé a mi madre.", "call", dict(out=1)), ("en", "My boss wrote: don't come in today, or ever.", "chat", dict(name="Boss")), ("en", "Monday, eight in the morning. My boss wrote: don't come in today, or ever.", "chat", {}), ("en", "Last week my boss sent me an email: we want you back.", "notice", dict(text="We want you back.", who="Boss")), ("es", "Mi jefe me mandó un correo: te queremos de vuelta.", "notice", dict(who="Jefe")), ("en", "This one was free.", "tag", dict(to=0, word="FREE")), ("en", "And the best part, it is free.", "tag", dict(word="FREE")), ("es", "Y esto era gratis para todos.", "tag", dict(word="GRATIS"))]
for lang, s, a, want in S[-9:]: h = best(s, lang); ok(f"{lang}: {s} -> {a}", h["art"] == a and all(h.get(q) == v for q, v in want.items()), h)
T = [("en", "It was her. She said, come back.", "todo"), ("en", "I was free on Monday and Tuesday.", "tag"), ("en", "He walked free after twenty years.", "tag"), ("en", "It is free time that people want.", "tag"), ("en", "Nothing in life is ever for free.", "tag"), ("en", "There is a street called Baker Street here.", "call"), ("en", "They called it the iron monster back then.", "call"), ("en", "As I said, it works every single time.", "chat"), ("en", "She said that I was completely crazy.", "chat"), ("en", "He is thirty years old and lives here.", "calendar"), ("en", "It was built in 1889 for a fair.", "tag"),
     ("en", "You touch your phone two hundred times a day.", "calendar"), ("en", "Seven million people climb it every year.", "tag"), ("es", "Me llamo Ana y vivo en Madrid.", "call"), ("es", "Se llama Torre Eiffel desde hace mucho.", "call"), ("es", "Dijo que estaba completamente loco por hacerlo.", "chat"), ("en", "Yes, well, today we start with the basics.", "todo")]
for lang, s, a in T: h = best(s, lang); ok(f"{lang}: {s} -> no {a}", h["art"] != a, h)
ok("a client named before is the one who texts", best("Eighteen minutes later, she texted: you're fired.", known="Client")["who"] == "Client"); ok("amounts in words", [shots.number(x.split())[0] for x in ("it costs four hundred thousand dollars", "nine and a half million people", "ochenta y cinco casas", "dos millones y medio de euros")] == [400000, 9.5e6, 85, 2.5e6], [shots.number(x.split()) for x in ("it costs four hundred thousand dollars", "nine and a half million people", "ochenta y cinco casas", "dos millones y medio de euros")])
# whole scripts: every mark lies in its shot, the face is there first and last and for less than half of the words, and no words are lost
V = [("en", ["The best coffee in Rome costs one euro.", "You drink it standing up, at the bar, next to a man in a suit.", "Sit down at the table and the same cup costs four. But nobody tells the tourists.", "So watch what the locals do before you order. Where did you pay too much?"]),
     ("en", ["I told my client the truth and got fired.", "I wrote: your house is forty thousand dollars too expensive.", "Eighteen minutes later, she texted: you're fired.", "Three months went by. The price fell from $440,000 to $400,000.", "Then my phone rang. It was her. She said, come back. Tell the truth, even when it costs you."]),
     ("es", ["Mi casero quería subirme el alquiler.", "Pagaba setecientos euros. Me escribió: ahora son novecientos.", "Busqué cuánto puede subir el alquiler, y la ley decía otra cosa.", "Le mandé un mensaje: la ley no lo permite.", "Diez minutos después me contestó: vale, lo dejamos igual. Mira tu contrato antes de decir que sí."])]
def whole(L, lang, kind="own"):
    B = next(B for q in (0, 1, 2) for B in [shots.plan(L[0], L[1:], lang, q)] if B); return write.story(dict(hooks=[dict(say=L[0], headline="")], body=B, post="x"), "", {}, lang, "x", True, 1, kind)
def sound(Y):   # is every shot in order, and every mark inside its shot?
    say = {x["id"]: x["say"].split() for x in Y["scenes"]}; H = Y["shots"]; bad = []; face = 0
    for a, b in zip(H, H[1:] + [None]):
        l, k = a["at"]; e = b["at"][1] if b and b["at"][0] == l else len(say[l]); face += (e - k) * (a["show"] == "face"); m = [q for _, q in a.get("mark", [])]
        if e - k < 2 or any(not k <= q < e for q in m) or m != sorted(m): bad.append((a["at"], e, a.get("art"), m))
        if a.get("ch") or a.get("text") and a["art"] in ("email", "search", "note", "paper") and len(a["text"].split()) != len(m): bad.append(("words and marks", a["at"]))
        if a.get("punch") and not k < a["punch"][1] < e: bad.append(("punch", a))
    return bad, face / sum(map(len, say.values())), H[0]["show"] == H[-1]["show"] == "face"
for lang, L in V:
    Y = whole(L, lang); bad, face, ends = sound(Y); K = [h["art"] for h in Y["shots"] if h["show"] == "art"]
    ok(f"{L[0]} -> planned well", not bad and ends and face < .5 and len(K) >= 4 and len(set(K) - {"photo", "words"}) >= 2, (bad, face, K))
Y = whole(V[0][1], "en"); h = next((h for h in Y["shots"] if h.get("art") == "tag"), {}); ok("the same cup costs four: the one euro is struck through", (h.get("was"), h.get("to")) == (1, 4), h)
Y = whole(["This video was made on a normal laptop.", "No camera crew, no studio, no monthly bill. Others charge twenty nine dollars a month for this. This one was free.", "I filmed myself once, for forty five seconds. Now I type, and my own face says it.", "My friend texted: is that really you? Watch it again, and tell me."], "en"); h = [h for h in Y["shots"] if h.get("art") == "tag"]; ok("free strikes the price named before", any(x.get("word") == "FREE" and x.get("was") == 29 and x.get("pre") == "$" for x in h), h)
Y = whole(["Making a video used to take a day.", "Now you film yourself once, for forty five seconds. Then you type, and your own face says it.", "It costs nothing. Type your first one tonight."], "en"); ok("a clock keeps its own word", all(isinstance(h.get("word"), str) for h in Y["shots"] if h.get("art") == "clock") and any(h.get("art") == "clock" for h in Y["shots"]), [h.get("art") for h in Y["shots"]])
Y = whole(V[1][1], "en"); ok("a falling house price is an advert", any(h.get("art") == "listing" and h["was"] == 440000 for h in Y["shots"])); ok("never more than three steps closer", sum("punch" in h for h in Y["shots"]) <= 3)
# odd texts: anything a person may paste must give a video
random.seed(1); P = "I you he said, wrote: called me three weeks days 45 $5 euros and but no. yes? the a house phone rang ¿cuánto dijo: escribió días 😀 \"quote\" ... it's 1,000,000 cero mil y medio million — half every day by Friday".split(); worst = 0
for k in range(60):
    L = [" ".join(random.choice(P) for _ in range(random.randint(6, 26))) for _ in range(random.randint(2, 6))]; a = time.time()
    try: bad, _, ends = sound(whole(L, random.choice(["en", "es"]))); bad = [b for b in bad if not (isinstance(b[1], int) and b[1] - b[0][1] < 2)]
    except StopIteration: bad = []   # nothing can be acted: the app then shows the face
    except Exception as e: bad = repr(e)
    worst = max(worst, time.time() - a)
    if bad: ok(f"odd text {k}", False, (bad, L)); break
else: ok("60 odd texts: none breaks the plan", True)
ok("a plan is made at once", worst < 3, f"{worst:.1f} s"); # black strips round a film are found, a dark film is not taken for one
import numpy as np
src = open(os.path.dirname(os.path.abspath(__file__)) + "/../product/app/person_add.py", encoding="utf-8").read(); G = dict(np=np); exec(src[src.index("def bars("):src.index("def picture(")], G); bars = G["bars"]; r = np.random.default_rng(0)
def film(h, w, x0, x1, y0, y1, top): F = [np.zeros((h, w, 3), np.uint8) + r.integers(0, 9, (h, w, 1), np.uint8) for _ in range(12)]; [f.__setitem__((slice(y0, y1), slice(x0, x1)), r.integers(0, top, (y1 - y0, x1 - x0, 3), np.uint8)) for f in F]; return F
near = lambda a, b: all(abs(x - y) <= 3 for x, y in zip(a, b))
ok("strips left and right", near(bars(film(480, 640, 185, 455, 0, 480, 200)), (187, 453, 0, 480))); ok("strips above and below", near(bars(film(960, 540, 0, 540, 328, 632, 200)), (0, 540, 330, 630))); ok("no strips: nothing is cut", bars(film(960, 540, 0, 540, 0, 960, 200)) == [0, 540, 0, 960]); ok("a very dark film: nothing is cut", bars(film(960, 540, 0, 540, 0, 960, 18)) == [0, 540, 0, 960])
# honest times: a computer learns from its own finished videos
import tempfile
HP = os.path.dirname(os.path.abspath(__file__)) + "/../product/connector/"; src = open(HP + "run.py", encoding="utf-8").read(); src2 = open(HP + "server.py", encoding="utf-8").read(); F = tempfile.mkdtemp(); q = lambda c: type("t", (), dict(no_card=staticmethod(lambda: c)))
G = dict(json=json, os=os, tv_paths=q(True)); exec(src[src.index("def learn("):src.index("def note(")], G); P = dict(json=json, OUT=F, NOCARD=True, machine=lambda: (8, 2.)); exec(src2[src2.index("def pace("):src2.index("def minutes(")], P)
ok("before the first video the processor decides", P["pace"]() == 2); [G["learn"](F, x) for x in (3, 3.2, 90, 2.9)]; ok("then the real times, without the absurd one", P["pace"]() == 3 and json.load(open(F + "/pace.json"))["nocard"] == [3, 3.2, 2.9], P["pace"]()); P["NOCARD"] = False; ok("with and without a card are kept apart", P["pace"]() == 1); open(F + "/pace.json", "w").write("{broken"); P["NOCARD"] = True; ok("a damaged file does no harm", P["pace"]() == 2); G["learn"](F, 1.5); ok("  and is written anew", P["pace"]() == 1.5)
def opening(Y): W = {x["id"]: len(x["say"].split()) for x in Y["scenes"]}; ids = [x["id"] for x in Y["scenes"]]; h = next(h for h in Y["shots"] if h["show"] == "art"); return sum(W[i] for i in ids[:ids.index(h["at"][0])]) + h["at"][1], sum(W.values()), W[ids[0]]
for lang, L in V: at, all_, first = opening(whole(L, lang)); ok(f"{L[0]} -> the first scene does not come late", at <= max(first, .15 * all_) + 5, (at, all_, first))
t_ = "He said, how much do you charge?".split(); ok("what somebody asks aloud is no search", not any(h["art"] == "search" for _, h in act.scenes(t_, shots.clauses(" ".join(t_)), 2, 7, "en")))
ok("no cut between 'wrote:' and the message", all(not c[4] or not re.search(r":$", "My boss wrote: do not come in today, or ever.".split()[c[3] - 1]) for c in shots.candidates(0, "My boss wrote: do not come in today, or ever.", False)))
t_ = "Last week my boss sent me an email: we want you back.".split(); h_ = [h for _, h in act.scenes(t_, shots.clauses(" ".join(t_)), 0, len(t_), "en") if h["art"] == "notice"][0]; ok("the email arrives before it is read aloud", h_["mark"][1] == 4 and h_["mark"][2] == 8)
t_ = "Sarah called me at the office yesterday.".split(); ok("a call that comes in is not one that is made", not any(h.get("out") for _, h in act.scenes(t_, shots.clauses(" ".join(t_)), 0, len(t_), "en")))
# somebody set up by hand has a film with another name than their own (that crashed the pictures, 30 December)
src = open(HP + "../app/app.py", encoding="utf-8").read(); two = dict(anna=dict(clip="film7"), ben=dict(clip="ben", film="b.mp4")); G = dict(S=type("s", (), dict(fresh=staticmethod(lambda: two))), tv_paths=type("t", (), dict(WORK="w/"))); exec(src[src.index("def whose("):src.index("def plan(k)")], G)
ok("the person behind a film", [G["whose"](x) for x in ("film7", "anna", "ben", "nobody", "")] == ["anna", "anna", "ben", "", ""]); ok("the film of a person", (G["film_of"](two["anna"]), G["film_of"](two["ben"])) == ("w/store/film7_learn.mp4", "b.mp4"))
ok("a newspaper has a photo for its news", [act.press(x) for x in ("Y la ley decía otra cosa.", "In 1923 nobody came.", "Nada de esto.")] == ["old courthouse with columns", "old photographs and letters", "stack of newspapers"])
import pauses, numpy as np
sr = 24000; z = np.concatenate([np.zeros(int(.6 * sr)), np.sin(np.arange(sr) / 9) * 9000]); y, w, d = pauses.shorten(z, sr, [["Hola", .66, 1.], ["ya", 1., 1.5]]); ok("a line that starts late loses its silence", abs(len(z) - len(y) - .54 * sr) < 2 and w[0][1:] == [.12, .46] and d == [("", .66, True)], (len(z) - len(y), w, d)); z[int(.2 * sr):int(.3 * sr)] = 9000; ok("  but not a sound the times missed", len(pauses.shorten(z, sr, [["Hola", .66, 1.]])[0]) == len(z))
print(f"{n[0]} right, {len(n[1])} wrong {n[1]}")
