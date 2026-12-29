"""Fix one moment of a finished video without touching the voice.  musetalk python.  Times are seconds of the finished video.
fix.py DIR FROM TO cover     the face leaves that moment and a word card stands there instead.  Nothing is drawn: seconds.
fix.py DIR FROM TO redraw    only that bit of face is drawn again (another random start) and patched in: a second or two of face, not the whole video.
fix.py DIR FROM TO show      takes a cover away again
fix.py DIR undo              takes the last redraw back
--hook a2: the video with that opening.  --no-make: prepare only.  (A wrong word in the voice: put "again": 1 on that line in story.json, then only that line is made again.)"""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import tv_paths
import glob, json, math, shutil, subprocess, sys
import facetime
H = tv_paths.REPO + "harness/product/social/"; ARG = [a for a in sys.argv[1:] if a != "--no-make"]; MAKE = "--no-make" not in sys.argv


def span(S, WT, N, t0, t1, hook=None):
    """The words on screen between t0 and t1 seconds: [(line, word, first frame in the line, end frame in the line)]"""
    hooks = S.get("hooks") or []; skip = set(hooks) - {hook or (hooks or [None])[0]}; f = 0; out = []
    for s in S["scenes"]:
        l = s["id"]
        if l in skip: continue
        for k in range(len(WT[l])):
            a = facetime.frame(WT, l, k); b = facetime.frame(WT, l, k + 1) if k + 1 < len(WT[l]) else N[l]
            if f + a < t1 * facetime.FPS and f + b > t0 * facetime.FPS: out.append((l, k, a, b))
        f += N[l]
    return out


def covers(S, WT, words, on):
    """Add (on) or take away the covered words; a card needs at least 4 words, so a shorter choice grows to that."""
    for l in dict.fromkeys(w[0] for w in words):
        ks = [w[1] for w in words if w[0] == l]; a, b = min(ks), max(ks)
        while b - a < 3 and (a > 0 or b < len(WT[l]) - 1): a, b = max(0, a - 1), min(len(WT[l]) - 1, b + 1)
        C = [c for c in S.get("cover", []) if not (c[0] == l and c[1] <= b and c[2] >= a)]
        S["cover"] = C + ([[l, a, b]] if on else [])
    if not S["cover"]: del S["cover"]


def uncovered(PLAN, S, WT, N):   # is some face on screen that no drawn clip holds?  (after "show", when the clip was drawn while it was covered)
    for s in S["scenes"]:
        l = s["id"]; at = sorted(h["at"][1] for h in S["shots"] if h["at"][0] == l)
        for k, nx in zip(at, at[1:] + [None]):
            a = facetime.frame(WT, l, k); b = facetime.frame(WT, l, nx) if nx is not None else N[l]
            if facetime.shown(S["shots"], l, k) in facetime.FACE and not any(x["line"] == l and x["s0"] <= a and b <= x["s1"] for v in PLAN.values() for x in v.get("parts", [])): return True
    return False


def stretches(PLAN, S, words):
    """Where those words' face frames are inside the drawn clips: clip -> (first, end)"""
    out = {}
    for l, k, a, b in words:
        if facetime.shown(S["shots"], l, k) not in facetime.FACE: continue
        for c, v in PLAN.items():
            for x in v.get("parts", []):
                if x["line"] == l and x["s0"] < b and x["s1"] > a:
                    q = out.setdefault(c, [10 ** 9, 0]); q[0] = min(q[0], max(a, x["s0"]) + x["c0"] - x["s0"]); q[1] = max(q[1], min(b, x["s1"]) + x["c0"] - x["s0"])
    return out


def piece(x, y, n):
    """Which frames to draw again for the frames x..y of a clip of n: a little more on both sides, a length that wastes no frames."""
    x, y = max(0, x - 3), min(n, y + 3); m = min(n, max(38, -(-(y - x + 12 + 10) // 16) * 16 - 10)); off = min(max(0, x - (m - (y - x)) // 2), n - m)
    return off, m, x, y


if __name__ == "__main__":
    D = os.path.abspath(ARG[0]).replace("\\", "/"); p = D + "/story.json"; S = json.load(open(p, encoding="utf-8")); hook = None
    if "--hook" in ARG: i = ARG.index("--hook"); hook = ARG[i + 1]; del ARG[i:i + 2]
    if ARG[1:] == ["undo"]:
        B = sorted(glob.glob(D + "/*_face_before_redo*.mp4"), key=os.path.getmtime)
        if not B: sys.exit("nothing to undo")
        into = os.path.basename(B[-1]).split("_face_before_")[0]; shutil.move(B[-1], f"{D}/{into}_face.mp4"); print("taken back:", os.path.basename(B[-1]))
    else:
        t0, t1, how = float(ARG[1]), float(ARG[2]), ARG[3]; assert t1 > t0 and how in ("cover", "redraw", "show")
        t = facetime.spoken(D, S)
        if not t: sys.exit("make the video first")
        WT, N = t; words = span(S, WT, N, t0, t1, hook)
        if not words: sys.exit("nothing is on screen then")
        print("words:", " ".join(WT[l][k][0] for l, k, _, _ in words))
        if how == "cover" and not any(facetime.shown(S["shots"], l, k) in facetime.FACE for l, k, _, _ in words): sys.exit("there is no face at that moment already")
        if how in ("cover", "show"):
            covers(S, WT, words, how == "cover"); how == "cover" and print("card for:", " / ".join(" ".join(WT[l][k][0] for k in range(a, b + 1)) for l, a, b in S["cover"])); S, face, total = facetime.apply(S, WT, N); json.dump(S, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
            more = os.path.exists(D + "/plan.json") and uncovered(json.load(open(D + "/plan.json")), S, WT, N)
            if more: os.replace(D + "/plan.json", D + "/plan_old.json"); os.path.exists(D + "/lips.json") and os.remove(D + "/lips.json")   # the planner keeps the clips that are drawn and adds what is missing
            print(f"face on screen now {face:.1f} of {total:.0f} s; " + ("the face that was never drawn is drawn now" if more else "nothing to draw"))
        else:
            PLAN = json.load(open(D + "/plan.json")); found = stretches(PLAN, S, words)
            if not found: sys.exit("no face at that moment")
            done = len(glob.glob(D + "/redo*_face.mp4")) + 1
            for j, (c, (x, y)) in enumerate(found.items()):
                off, m, x, y = piece(x, y, PLAN[c]["n"]); seed = 1247 + done + j
                subprocess.run([sys.executable, H + "lips.py", "redo", D, c, *map(str, (off, m, x, y, seed))], check=True)
                print(f"drawing {m / 25:.1f} s of face again, to replace {(y - x) / 25:.1f} s; {facetime.estimate(m / 25)}")
    if MAKE: sys.exit(subprocess.run([sys.executable, H + "make.py", D]).returncode)
