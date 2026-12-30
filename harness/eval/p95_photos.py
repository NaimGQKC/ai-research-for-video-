"""Tests what was added on 30 December: the photo helper under attack, photos that are missing or half fetched, spare photos, ruined mouths.
C:/Python314/python.exe p95_photos.py SETTINGS.json EMPTY_DIR [helper]      a few seconds, with "helper" about 90 more (needs internet)"""
import json, os, subprocess, sys, threading, time, types
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/product/"; os.environ["TALKING_VIDEO_CONFIG"] = sys.argv[1]; T = sys.argv[2]; sys.path[:0] = [R, R + "app", R + "connector", R + "social"]; right = wrong = 0
def ok(name, good, got=""):
    global right, wrong; right += bool(good); wrong += not good; print("ok   " if good else "WRONG", name, "|", str(got)[:200], flush=True)
import app, facetime, tv_paths
src = open(R + "connector/run.py", encoding="utf-8").read().split('if __name__ == "__main__"')[0]; run = types.ModuleType("run"); run.__file__ = R + "connector/run.py"; exec(compile(src, run.__file__, "exec"), run.__dict__)

# ---- photos of a video
D = T + "/v"; os.makedirs(D + "/art", exist_ok=True); write = lambda S: json.dump(S, open(D + "/story.json", "w")); read = lambda: json.load(open(D + "/story.json"))
[os.remove(f"{D}/art/{f}") for f in os.listdir(D + "/art")]; got = []
def fake(cmd, **k):   # stands in for photos.py: "good" arrives, the rest does not
    n, t = cmd[-1].split("=", 1); got.append(n)
    if t == "good": open(f"{D}/art/{n}.jpg", "wb").write(b"x"); json.dump({}, open(D + "/art/sources.json", "w"))
    if t == "slow": raise subprocess.TimeoutExpired(cmd, 1)
run.subprocess = types.SimpleNamespace(run=fake, TimeoutExpired=subprocess.TimeoutExpired, DEVNULL=-3, CREATE_NO_WINDOW=0); run.time = types.SimpleNamespace(sleep=lambda s: None)
S = dict(images=dict(a1="a1.jpg", a2="a2.jpg", s3="s3.jpg", s4="s4.jpg", icon_x="x.svg"), shots=[dict(at=["a", 0], show="art", back="a1"), dict(at=["b", 0], show="art", back="a2")], spare=[dict(at=["c", 0], back="s3"), dict(at=["c", 5], back="s4")]); write(S)
run.photos(D, dict(a1="good", a2="bad", s3="slow", s4="good")); Y = read()
ok("a missing photo leaves its card plain", "back" not in Y["shots"][1] and Y["shots"][0]["back"] == "a1", Y["shots"]); ok("missing photos leave the list, others and icons stay", Y["images"] == dict(a1="art/a1.jpg", s4="art/s4.jpg", icon_x="x.svg"), Y["images"]); ok("a missing spare photo goes too", [x["back"] for x in Y["spare"]] == ["s4"]); ok("every missing photo was tried twice", got.count("a2") == 2 and got.count("a1") == 1, got); ok("nothing left to fetch", not run.unfetched(D))
write(S); ok("switched off halfway: the photos are fetched again", run.unfetched(D)); os.remove(D + "/art/sources.json"); write(dict(images={})); ok("a video without photos gets its empty list", run.unfetched(D)); run.photos(D, {}); ok("and then is ready", not run.unfetched(D))

# ---- spare photos
W = {l: [[f"w{i}" + ("." if i == 9 else ""), i * .4, i * .4 + .3] for i in range(10)] for l in "abcd"}; N = {l: 102 for l in "abcd"}
Q = lambda **k: dict(scenes=[dict(id=l) for l in "abcd"], shots=[dict(at=[l, 0], show="face", zoom=[1, 1.1]) for l in "abcd"], images={x: x + ".jpg" for x in ("sb", "sc")}, **k)
Y, face, all_ = facetime.apply(Q(face_seconds=6, spare=[dict(at=["b", 0], back="sb"), dict(at=["c", 0], back="sc"), dict(at=["d", 0], back="gone")]), W, N); B = [(h["at"][0], h.get("back")) for h in Y["shots"] if h["show"] == "art"]
ok("a face moment that becomes a card gets the photo of its own sentence", B and all(b in (None, "s" + l) for l, b in B) and any(b for _, b in B), B); ok("a photo is used once", len([b for _, b in B if b]) == len({b for _, b in B if b}), B); ok("a photo that is not there is not used", "gone" not in str(B))
Y, *_ = facetime.apply(Q(spare=[dict(at=["b", 0], back="sb")]), W, N); ok("without a wish for less face nothing changes", all(h["show"] == "face" for h in Y["shots"]))

# ---- what the app accepts
for q, n in (("Eiffel Tower", ["eiffel", "tower"]), ("The best coffee", []), ("piece of bread", []), ("statue of Michael Jordan", ["michael", "jordan"]), ("", []), ("¿¡", [])): ok(f"names in '{q}'", app.names(q) == n, app.names(q))
ok("a photo for a name must name it", len(app.right("Eiffel Tower", [dict(words="The Eiffel tower at night"), dict(words="a radio tower")])) == 1)

# ---- ruined mouths (needs cv2 and torch: the other Python)
r = subprocess.run([tv_paths.LIPS_PY, "-W", "ignore", "-c", """
import sys, os; sys.path.insert(0, sys.argv[1]); import numpy as np, cv2, torch, ruined
r = np.random.default_rng(1); x = cv2.GaussianBlur(r.integers(0, 255, (560, 420, 3), np.uint8), (0, 0), 9); y = x.copy(); y[370:500, 130:290] = r.integers(0, 255, (130, 160, 3), np.uint8); z = r.integers(0, 255, x.shape, np.uint8)
assert ruined.pictures(np.stack([x, y, x, y])) == [1, 3], ruined.pictures(np.stack([x, y, x, y])); assert ruined.pictures(z[None]) == [], "a face that is rough all over is not a ruined mouth"
f = sys.argv[2] + "/store.pt"; torch.save(dict(v=1, d={"n:1": torch.zeros(1), "nc:1": torch.zeros(1), "f:1": torch.zeros(1)}), f); ruined.forget(f); d = torch.load(f, weights_only=True); assert list(d["d"]) == ["f:1"] and d["v"] == 1; ruined.forget(sys.argv[2] + "/none.pt"); print("fine")
""", R, T], capture_output=True, text=True, stdin=subprocess.DEVNULL); ok("noise over the mouth is found, saved answers are forgotten, the rest stays", r.stdout.strip() == "fine", r.stdout + r.stderr[-300:])
k = open(R + "../eval/profile_latentsync.py", encoding="utf-8").read(); ok("answers of the card and of the processor are kept apart", "'nc' if CPU else 'n'" in k)

# ---- the helper
if "helper" in sys.argv[3:]:
    F = app.FINDER; A = lambda q, **k: F.ask([dict(q=q, **k)], 45); n = lambda r: None if r is None else [len(x) for x in r]
    def timed(name, f, good, most):
        t = time.time()
        try: r = f()
        except BaseException as e: r = "RAISED " + repr(e)
        t = time.time() - t; ok(f"{name} ({t:.0f} s)", good(r) and t < most, r)
    some, none = lambda r: bool(r) and r[0] > 0, lambda r: r == [0]
    timed("an ordinary search", lambda: n(A("traffic jam")), some, 45); timed("Spanish", lambda: n(A("gente en la playa", es="q")), some, 25)
    timed("a space", lambda: n(A(" ")), none, 5); timed("search signs", lambda: n(A('"* OR ( NEAR')), lambda r: isinstance(r, list), 15); timed("emoji", lambda: n(A("\U0001F436 dog")), some, 20); timed("very long", lambda: n(A("dog park tree " * 400)), lambda r: isinstance(r, list), 20); timed("nothing asked", lambda: F.ask([], 45), lambda r: r == [], 1)
    F.p.kill(); time.sleep(.5); timed("after the helper was killed", lambda: n(A("wedding rings")), some, 45)
    threading.Timer(1, lambda: F.p.kill()).start(); timed("killed in the middle", lambda: n(F.ask([dict(q=x) for x in ("old car", "beach", "boat")], 60)), some, 60)
    F.p.kill()
print(right, "right,", wrong, "wrong")
