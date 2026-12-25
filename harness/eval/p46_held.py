"""P46 stage 2 verdict (doc 54 with amendment 1).  p46_held.py OUTDIR BASE=RUNPREFIX NEW=RUNPREFIX -- ID...   after score_p44.sh wrote OUTDIR (same arm names).  CPU.
All numbers NEW minus BASE, paired per clip; mean of person means; interval A: bootstrap of people, then of their clips; interval B: t on the person means."""
import csv, glob, os, re, sys; sys.path.insert(0, "C:/Users/anaim/ai-research-for-video-/harness/eval")
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from p41_practice import one
W = "C:/Users/anaim/ai-video-work/"; T5 = {1: 12.71, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447}
RULE = {"opening": (-.01, None), "lse_c": (-.3, None), "fine": (-.03, None), "medium": (-.03, None), "boil": (-.1, .1), "stuck": (None, .03), "border": (None, .1)}
if __name__ == "__main__":
    q = sys.argv.index("--"); O = W + sys.argv[1]; A = [x.split("=") for x in sys.argv[2:q]]; I = sys.argv[q + 1:]; V = {}
    for l in open(O + "/detail.txt", encoding="utf-8"):
        m = re.match(r"(\S+)\s+(\S+)\s+fine", l)
        if m and not l.startswith("MEAN"): V.setdefault(tuple(x for x in m.groups()), {}).update({k: float(v) for k, v in re.findall(r"(\w+) ([+-]?(?:[\d.]+|nan))", l)})
    V = {(a, i) if a in dict(A) else (i, a): v for (a, i), v in V.items()}
    for f in glob.glob(O + "/lips_*.csv"):
        for r in csv.DictReader(open(f)):
            if (r["arm"], r["id"]) in V: V[r["arm"], r["id"]]["opening"] = float(r["open_p90"])
    for r in csv.DictReader(open(O + "/sync.csv")):
        a, i = r["file"][:-4].split("_", 1); V[a, i]["lse_c"] = float(r["lse_c"])
    with ProcessPoolExecutor(4) as ex: R = {(a, i): v for a, i, v in ex.map(one, [(a, r + "_", i) for a, r in A for i in I]) if v}
    ALL = {}
    for (a, i), (g, s, h) in R.items():
        e = (g - s) / np.median(R[A[0][0], i][0]); k = np.arange(1, len(g) + 1) % 16; ALL[a, i] = np.array([e[k == o].mean() - e[k != o].mean() for o in range(16)]); V[a, i]["border"] = ALL[a, i][[0, 4, 8, 12]].mean()
    b, n = A[0][0], A[1][0]; who = [re.sub(r"_\d+$", "", i.replace("n38_", "")) for i in I]; P = sorted(set(who)); rng = np.random.default_rng(4600); print(f"{len(I)} clips, {len(P)} people: {n} minus {b}")
    for m, (lo, hi) in RULE.items():
        d = np.array([V[n, i][m] - V[b, i][m] for i in I]); bad = np.isnan(d); assert m == "stuck" or not bad.any(), (m, d); print(end=f"({bad.sum()} clips without moving frames left out) " if bad.any() else ""); G = [g for g in (d[[w == p and not x for w, x in zip(who, bad)]] for p in P) if len(g)]; pm = np.array([g.mean() for g in G]); mean = pm.mean()
        B = [np.mean([rng.choice(G[j], len(G[j])).mean() for j in rng.integers(0, len(G), len(G))]) for _ in range(4000)]; a1, a2 = np.percentile(B, [2.5, 97.5]); t = T5.get(len(G) - 1, 0) * pm.std(ddof=1) / len(G) ** .5 if len(G) > 1 else np.nan
        ok = lambda x, y: (lo is None or x >= lo) and (hi is None or y <= hi); v = "OUTSIDE" if not ok(mean, mean) else "inside" if ok(a1, a2) and ok(mean - t, mean + t) else "undecided"
        print(f"{m:8} base {np.nanmean([V[b, i][m] for i in I]):.3f} new {np.nanmean([V[n, i][m] for i in I]):.3f} diff {mean:+.4f} A[{a1:+.4f},{a2:+.4f}] B[{mean - t:+.4f},{mean + t:+.4f}] limit {lo} {hi} -> {v} | " + " ".join(f"{p} {x:+.3f}" for p, x in zip([p for p in P if not all(x for w, x in zip(who, bad) if w == p)], pm)))
    print("border by offset 0-15:", np.round(np.mean([ALL[n, i] - ALL[b, i] for i in I], 0), 2))
