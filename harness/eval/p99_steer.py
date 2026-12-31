"""Doc 110, question C: can the voice be steered to stress a named word?
Python 3.14:          p99_steer.py name DIR      DIR holds used.json (from p98); writes sent.json
latentsync16 python:  p99_steer.py make DIR      DIR/w/*.wav, made.json
musetalk python:      p99_steer.py raw DIR
any python + numpy:   p99_steer.py score DIR"""
import json, os, random, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/"); sys.path[:0] = [R + "/product/social", R + "/eval", R + "/product", R + "/product/app"]
from p98_tries import read, write, one, bare, SMALL
WAYS = ("plain", "capitals", "commas", "pause"); TRIES = 4; SAMPLE = dict(en="me_lively", es="me_es_real_live")
def say(words, i, way):
    w = list(words); m = re.match(r"^([¿¡\"(]*)(.*?)([.,!?;:\")]*)$", w[i]); head, core, tail = m.groups()
    if way == "capitals": w[i] = head + core.upper() + tail
    if way == "commas":
        if i and not w[i - 1].endswith((",", ".", "?", "!", ";", ":")): w[i - 1] += ","
        if i < len(w) - 1 and not tail: w[i] += ","
    if way == "pause": w[i] = "... " + w[i]
    return " ".join(w)
if __name__ == "__main__":
    cmd, D = sys.argv[1:3]
    if cmd == "name":
        import writer
        Q = "Somebody reads a short story aloud. For one sentence of it, name the single word they should stress so the meaning comes across. Answer with that word only, copied from the sentence."
        S = []
        for x in read(D, "used"):
            for t in re.split(r"(?<=[.?!])\s+", x["say"].strip()):
                if 4 <= len(t.split()) <= 20: S.append(dict(say=t, lang=x["lang"], story=x["story"]))
        rng = random.Random(2); rng.shuffle(S); out = []
        todo, failed = list(S), {}
        while todo and len(out) < 45:   # the writer's program sometimes stops by itself: start it again, and skip a sentence that stopped it twice
            try:
                with writer.talk() as ask:
                    while todo and len(out) < 45:
                        x = todo[0]; a = writer.clean(ask(Q, f"The story: {x['story']}\n\nThe sentence: {x['say']}", 0, 12)); todo.pop(0)
                        w = [bare(t) for t in x["say"].split()]; a = bare(a.split()[-1] if a else "")
                        if a not in w: continue
                        i = w.index(a); other = [k for k, t in enumerate(w) if k != i and t not in SMALL]
                        if other: out.append(dict(say=x["say"], lang=x["lang"], i=i, j=rng.choice(other))); print(len(out), end=" ", flush=True)
            except OSError:
                k = todo[0]["say"]; failed[k] = failed.get(k, 0) + 1; print("restart", flush=True)
                if failed[k] > 1: todo.pop(0)
                if len(failed) > 10: break
        write(D, "sent", out); print(len(out), "sentences named,", sum(x["lang"] == "es" for x in out), "Spanish")
    elif cmd == "make":
        import voice_take as V, word_times as W
        from voice_lines import Server
        S = read(D, "sent"); os.makedirs(D + "/w", exist_ok=True); made = []
        for lang in ("en", "es"):
            G = [(n, x) for n, x in enumerate(S) if x["lang"] == lang]
            if not G: continue
            with Server(lang, SAMPLE[lang]) as srv:
                for n, x in G:
                    for way in WAYS:
                        for k in range(1, TRIES + 1):
                            f = f"{D}/w/{n}_{way}_{k}.wav"
                            if not os.path.exists(f): srv(say(x["say"].split(), x["i"], way), f, k)
                    print("made", n, flush=True)
            K = V.Check(lang)
            for n, x in G:
                for way in WAYS:
                    for k in range(1, TRIES + 1):
                        f = f"{D}/w/{n}_{way}_{k}.wav"; V.fade(f); ok = K(f, x["say"])[0]
                        made.append(dict(n=n, way=way, k=k, file=f, right=bool(ok), times=W.times(K.P, K.M, f, x["say"], lang) if ok else None))
            del K
        write(D, "made", made); print(len(made), "takes,", sum(m["right"] for m in made), "with right words")
    elif cmd == "raw":
        from concurrent.futures import ProcessPoolExecutor
        T = {m["file"]: m["times"] for m in read(D, "made") if m["right"]}
        with ProcessPoolExecutor(6) as x: write(D, "raw99", dict(zip(T, x.map(one, T.items(), chunksize=4))))
        print(len(T), "takes measured")
    else:
        import numpy as np
        S, M, raw = read(D, "sent"), read(D, "made"), read(D, "raw99")
        def z(f):
            q = np.array(raw[f], float); q[:, 2] = np.log(np.maximum(q[:, 2], .03)); return ((q - np.median(q, 0)) / (q.std(0) + 1e-6)) @ np.ones(3) / 3
        def mean(n, way, word):
            v = [z(m["file"])[word] for m in M if m["n"] == n and m["way"] == way and m["right"] and len(raw[m["file"]]) == len(S[n]["say"].split())]
            return np.mean(v) if v else None
        g = np.random.default_rng(1); right = {w: np.mean([m["right"] for m in M if m["way"] == w]) for w in WAYS}
        for way in WAYS[1:]:
            d, c = [], []
            for n, x in enumerate(S):
                a, b, e, f = mean(n, way, x["i"]), mean(n, "plain", x["i"]), mean(n, way, x["j"]), mean(n, "plain", x["j"])
                if None not in (a, b, e, f): d.append(a - b); c.append(e - f)
            d, c = np.array(d), np.array(c); bs = [d[g.integers(0, len(d), len(d))].mean() for _ in range(4000)]; lo, hi = np.quantile(bs, [.025, .975])
            works = d.mean() >= .48 and lo > 0 and right[way] >= right["plain"] - .05
            print(f"{way:9} named word {d.mean():+.2f} ({lo:+.2f} to {hi:+.2f}), control {c.mean():+.2f}, right words {100 * right[way]:.0f} % (plain {100 * right['plain']:.0f} %), {len(d)} sentences -> {'WORKS' if works else 'fails'}")
