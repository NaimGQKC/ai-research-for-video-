"""Doc 110, question B: do our own tries differ in which word stands out, and would picking among them help?
latentsync16 python:  p98_tries.py times DIR     DIR holds lines.json (sentences with their tries)
musetalk python:      p98_tries.py raw DIR
Python 3.14:          p98_tries.py score DIR     (starts the local writer model, on the processor)"""
import hashlib, json, math, os, random, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/"); sys.path[:0] = [R + "/product/social", R + "/eval", R + "/product", R + "/product/app"]
def read(D, n): return json.load(open(f"{D}/{n}.json", encoding="utf-8"))
def write(D, n, x): json.dump(x, open(f"{D}/{n}.json", "w", encoding="utf-8"), ensure_ascii=False)
def one(a): import stress; return stress.raw(*a).tolist()
def lines(D):
    out = []
    for x in read(D, "lines"):
        seen, T = set(), []
        for f in x["takes"]:
            h = hashlib.md5(open(f, "rb").read()).hexdigest()
            if h not in seen: seen.add(h); T.append(f)
        if len(T) >= 6: out.append(dict(x, takes=T))
    return out
SMALL = set("the a an and or but so to of in on at for with my your his her our their i you he she it we they me him them is are was were be been do did does not no that this these those what when then than as if from by up out all just said".split()) | set("el la los las un una unos unas y o pero de del al en a con por para mi tu su mis tus sus yo tú él ella nos se me te le lo que qué como cuando es son era fue no sí si ya muy más".split())
bare = lambda w: re.sub(r"[^\w']", "", w.lower())
if __name__ == "__main__":
    cmd, D = sys.argv[1:3]
    if cmd == "times":
        import voice_take as V, word_times as W
        L = lines(D); T = {}
        for lang in ("en", "es"):
            G = [x for x in L if x["lang"] == lang]
            if not G: continue
            K = V.Check(lang)
            for x in G:
                for f in x["takes"]: T[f] = W.times(K.P, K.M, f, x["say"], lang)
            del K
        write(D, "times", T); write(D, "used", L); print(len(L), "sentences,", len(T), "tries timed")
    elif cmd == "raw":
        from concurrent.futures import ProcessPoolExecutor
        T = read(D, "times")
        with ProcessPoolExecutor(6) as x: write(D, "raw", dict(zip(T, x.map(one, T.items(), chunksize=4))))
        print(len(T), "tries measured")
    else:
        import numpy as np, writer
        L, raw, T = read(D, "used"), read(D, "raw"), read(D, "times")
        Q = "Somebody reads a short story aloud. For one sentence of it, name the single word they should stress so the meaning comes across. Answer with that word only, copied from the sentence."
        with writer.talk() as ask:
            for x in L: x["named"] = writer.clean(ask(Q, f"The story: {x['story']}\n\nThe sentence: {x['say']}", 0, 12))
        write(D, "named", L)
        def scores(f):
            q = np.array(raw[f], float); q[:, 2] = np.log(np.maximum(q[:, 2], .03)); return ((q - np.median(q, 0)) / (q.std(0) + 1e-6)) @ np.ones(3) / 3
        def chance(n, t, k):   # at least one of the t good tries among k drawn from n
            k = min(k, n); return 1 - math.comb(n - t, k) / math.comb(n, k)
        rng = random.Random(1); rows = []; dropped = 0
        for x in L:
            words = [bare(w) for w, *_ in T[x["takes"][0]]]; a = bare(x["named"].split()[-1] if x["named"] else "")
            if a not in words or len(words) < 3 or any(len(T[f]) != len(words) for f in x["takes"]): dropped += 1; continue
            i = words.index(a); other = [k for k, w in enumerate(words) if k != i and w not in SMALL]
            if not other: dropped += 1; continue
            j = rng.choice(other); S = [scores(f) for f in x["takes"]]; n = len(S)
            rows.append(dict(say=x["say"], lang=x["lang"], named=a, control=words[j], n=n, **{f"{who}_{k}": chance(n, sum(int(np.argmax(s)) == w for s in S), k) for who, w in (("named", i), ("control", j)) for k in (1, 4, 8, 16)}))
        write(D, "rows", rows)
        print(f"{len(rows)} sentences ({sum(r['lang'] == 'es' for r in rows)} Spanish), {dropped} dropped, {sum(r['n'] for r in rows) / len(rows):.1f} tries each; {sum(r['n'] < 8 for r in rows)} have fewer than 8")
        g = np.random.default_rng(1); ids = np.arange(len(rows))
        for k in (1, 4, 8, 16):
            a = np.array([r[f"named_{k}"] for r in rows]); c = np.array([r[f"control_{k}"] for r in rows]); B = [g.choice(ids, len(ids)) for _ in range(2000)]
            span = lambda v: f"{100 * np.quantile([v[b].mean() for b in B], .025):.0f} to {100 * np.quantile([v[b].mean() for b in B], .975):.0f}"
            gain = a - np.array([r["named_1"] for r in rows]); cg = c - np.array([r["control_1"] for r in rows])
            print(f"best of {k:2}: named word on top {100 * a.mean():5.1f} % ({span(a)}) | control word {100 * c.mean():5.1f} % ({span(c)}) | gain over one try {100 * gain.mean():4.1f} points, control {100 * cg.mean():4.1f}, difference {100 * (gain - cg).mean():4.1f} ({span(gain - cg)})")
