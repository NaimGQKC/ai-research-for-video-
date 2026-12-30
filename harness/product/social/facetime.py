"""How many seconds of a video show the person's face.  The face is the slow part (every second of it is drawn); cards and photos are cheap.
story["face_seconds"], at least 5: the face keeps the opening and the close, the rest of the time goes to a few moments in between; where the face leaves early, a word card is made from the words being said (or the card before it stays longer).  More face than written is possible too: cards become face, shortest first.
The shots as written stay in story["shots_full"], so another number can be chosen at any time, and without face_seconds they come back.
facetime.py DIR SECONDS        (0: as written)    sets the number; make.py applies it once the words have their times.  One moment only: fix.py."""
import json, math, os, sys, wave

FPS, LEAST, FACE, TONES, ENDS = 25, 5, ("face", "split"), ("blue", "red", "green", "dark"), ".,;:?!"
SLOW = lambda passes=2: 2.5 + 4.2 * passes   # minutes per second of face without a graphics card, i7-10875H, 30 December: 145 s for 16 pictures and one pass, 6 s a picture for the rest. Checked on two videos: 3.6 s drawn in 1 pass gives 34 minutes, was 26; 6.2 s in 2 passes gives 80, was 80
SECOND = dict(card=30, processor=SLOW() * 60)   # computing seconds per second of face, lips only: RTX 2080 Super, 4 passes; processor only (i7-10875H), 2 passes.  Measured, doc 103


def frame(WT, l, k):   # the same frame as in build.py and lips.py
    return int(round((.12 + WT[l][k][1] - .04) * FPS)) if k else 0


def written(S):   # the shots as their author left them
    return S["shots_full"] if "shots_full" in S and S.get("shots") == S.get("face_made") else S["shots"]


def card(WT, l, words, turn):
    n = min(4, max(1, math.ceil(len(words) / 3))); cut = [round(i * len(words) / n) for i in range(n + 1)]
    lines = [" ".join(WT[l][k][0] for k in words[a:b]).rstrip(",.;:") for a, b in zip(cut, cut[1:])]
    return dict(at=[l, words[0]], show="art", art="words", lines=lines, mark=[[l, words[a]] for a in cut[:-1]], tone=TONES[turn % len(TONES)], hit=n - 1)


def apply(S, WT, N):
    """S: the story; WT: line -> [[word, start, end]]; N: line -> frames.  Returns (story, face seconds, video seconds); the story is changed in place."""
    shots = written(S); want = S.get("face_seconds"); hooks = S.get("hooks") or []; hidden = {(l, k) for l, a, b in S.get("cover", []) for k in range(a, b + 1)}   # fix.py: moments where the face was asked away
    lines = [s["id"] for s in S["scenes"]]; main = [l for l in lines if l not in hooks[1:]]
    lab = {}   # (line, word) -> number of the shot that shows it
    for l in lines:
        here = sorted((h["at"][1], i) for i, h in enumerate(shots) if h["at"][0] == l)
        for j, (k, i) in enumerate(here):
            for q in range(k, here[j + 1][0] if j + 1 < len(here) else len(WT[l])): lab[l, q] = i
    size = {(l, k): (frame(WT, l, k + 1) if k + 1 < len(WT[l]) else N[l]) - frame(WT, l, k) for l in lines for k in range(len(WT[l]))}
    words = [(l, k) for l in main for k in range(len(WT[l]))]; isface = lambda w: shots[lab[w]]["show"] in FACE
    have = sum(size[w] for w in words if isface(w)); total = sum(N[l] for l in main)
    if not want and not hidden:
        S["shots"] = shots; S.pop("shots_full", None); S.pop("face_made", None); return S, have / FPS, total / FPS
    budget = max(LEAST, want) * FPS if want else have; gone, more = set(), set()
    if not want: pass
    elif budget >= have:   # more face than written: whole cards and photos become face, shortest first
        own = {}
        for w in words:
            if not isface(w): own.setdefault(lab[w], []).append(w)
        for i, ws in sorted(own.items(), key=lambda x: sum(size[w] for w in x[1])):
            if have + sum(size[w] for w in ws) <= budget + FPS: more.add(i); have += sum(size[w] for w in ws)
    else:
        moments = []
        for j, w in enumerate(words):
            if isface(w):
                if moments and moments[-1][-1] == j - 1: moments[-1].append(j)
                else: moments.append([j])
        k = min(len(moments), max(2, round(budget / FPS / 2.7))); pick = sorted({round(i * (len(moments) - 1) / max(1, k - 1)) for i in range(k)})
        long = {m: sum(size[words[j]] for j in moments[m]) for m in pick}; weight = {m: 1.3 if m == 0 else 1. for m in pick}; left, share = budget, {}
        for m in sorted(pick, key=lambda m: long[m] / weight[m]):
            share[m] = min(long[m], left * weight[m] / sum(weight[q] for q in pick if q not in share)); left -= share[m]

        def keep(ws, frames, from_end):   # about `frames` of these words from one end, cut at a comma or full stop when one is near
            order = ws[::-1] if from_end else ws; t, best = 0, None
            for n, w in enumerate(order, 1):
                t += size[w]; edge = order[n] if from_end and n < len(order) else w
                stop = n == len(order) or WT[edge[0]][edge[1]][0][-1:] in ENDS
                score = abs(t - frames) - (15 if stop else 0)
                if t >= min(FPS, sum(size[q] for q in ws)) and (best is None or score < best[0]): best = (score, n)
            return set(order[:best[1] if best else len(order)])

        kept = set()
        for m in pick:
            ws = [words[j] for j in moments[m]]; kept |= keep(ws, share[m], from_end=m == len(moments) - 1 and m > 0 and ws[-1] == words[-1])
        gone = {w for w in words if isface(w)} - kept
        for l in hooks[1:]:   # the other openings get as much face as the first one
            ws = [(l, k) for k in range(len(WT[l])) if (l, k) in lab and isface((l, k))]
            if ws and 0 in share: gone |= set(ws) - keep(ws, share[0], from_end=False)
    gone |= {w for w in hidden if w in lab and isface(w)}
    out, turn = [], 0; spare = [x for x in S.get("spare", []) if not x["back"] or x["back"] in S.get("images", {})]   # photos chosen for the face moments, for when one becomes a card (app.py dress)
    def behind(h):   # the unused photo whose moment is nearest, of the same line only
        L = [x for x in spare if x["at"][0] == h["at"][0]]
        if L: x = min(L, key=lambda x: abs(x["at"][1] - h["at"][1])); spare.remove(x); h.update(dict(back=x["back"]) if x["back"] else {})   # an empty one: the person wants this card plain
        return h
    for l in lines:
        name = [("gone", None) if (l, k) in gone else ("shot", lab[l, k]) for k in range(len(WT[l]))]
        k = 0
        while k < len(name):   # a few words left over: the card next to them stays longer, or comes sooner
            if name[k][0] != "gone": k += 1; continue
            e = k
            while e < len(name) and name[e][0] == "gone": e += 1
            if e - k < 4 and not any((l, q) in hidden for q in range(k, e)):
                near = [name[q] for q in (k - 1, e) if 0 <= q < len(name) and name[q][0] == "shot" and shots[name[q][1]]["show"] not in FACE]
                name[k:e] = [near[0] if near else ("shot", lab[l, k])] * (e - k)
            k = e
        k = 0
        while k < len(name):
            e = k
            while e < len(name) and name[e] == name[k]: e += 1
            kind, i = name[k]
            if kind == "gone":
                ws = list(range(k, e))
                while ws:   # at most about 12 words on one card
                    cut = len(ws) if len(ws) <= 12 else next((n for n in range(11, 4, -1) if WT[l][ws[n - 1]][0][-1:] in ENDS), 8)
                    out.append(behind(card(WT, l, ws[:cut], turn))); turn += 1; ws = ws[cut:]
            else:
                h = dict(shots[i], at=[l, k])
                if i in more: h = dict(at=h["at"], show="face", zoom=[1.0 + .1 * (turn % 3), 1.07 + .1 * (turn % 3)])
                out.append(h)
            k = e
    if "shots_full" not in S or S.get("shots") != S.get("face_made"): S["shots_full"] = shots
    S["shots"] = out; S["face_made"] = out
    final = sum(size[l, k] for l in main for k in range(len(WT[l])) if shown(out, l, k) in FACE)
    return S, final / FPS, total / FPS


def shown(shots, l, k):   # what is on screen at this word
    return max((h for h in shots if h["at"][0] == l and h["at"][1] <= k), key=lambda h: h["at"][1])["show"]


def spoken(D, S):
    """Word times and line lengths in frames, or None while the voice has not been made yet."""
    ids = [s["id"] for s in S["scenes"]]
    if not (os.path.exists(D + "/words.json") and all(os.path.exists(f"{D}/{i}.wav") for i in ids)): return None
    WT = json.load(open(D + "/words.json", encoding="utf-8")); N = {}
    if not all(i in WT for i in ids): return None
    for s in S["scenes"]:
        with wave.open(f"{D}/{s['id']}.wav") as w: N[s["id"]] = int(math.ceil((.12 + w.getnframes() / w.getframerate() + s.get("tail", S.get("tail", .1))) * FPS))
    return WT, N


def estimate(face):
    mins = lambda s: f"{s / 3600:.1f} h" if s >= 5400 else f"{max(1, round(s / 60))} min"
    return f"mouth drawing for {face:.0f} s of face: about {mins(face * SECOND['card'])} with a graphics card like an RTX 2080, about {mins(face * SECOND['processor'])} without one (voice comes on top)"


def on_disk(D):
    """Apply the story's face_seconds in DIR/story.json, if the voice is there.  Returns a line to print, or None."""
    p = D + "/story.json"; S = json.load(open(p, encoding="utf-8"))
    if not (S.get("face_seconds") or S.get("cover") or "shots_full" in S): return None
    t = spoken(D, S)
    if not t: return None
    S, face, total = apply(S, *t); json.dump(S, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    return f"face on screen {face:.1f} of {total:.0f} s; {estimate(face)}"


if __name__ == "__main__":
    D, want = os.path.abspath(sys.argv[1]).replace("\\", "/"), float(sys.argv[2])
    p = D + "/story.json"; S = json.load(open(p, encoding="utf-8"))
    if want: S["face_seconds"] = max(LEAST, want); want < LEAST and print(f"the face is shown for at least {LEAST} s")
    else: S.pop("face_seconds", None)
    json.dump(S, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(on_disk(D) or (f"will be applied when the video is made; {estimate(S['face_seconds'])}" if want else "as written"))
