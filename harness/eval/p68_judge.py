"""P68/P70 (any python with numpy): paired scores per person against the limits written before.
p68_judge.py DIR BASE NEW   (reads DIR/detail.txt, lips_*.csv, sync.csv)"""
import csv, glob, re, sys, numpy as np
O, A, B = sys.argv[1:4]; V = {}
for l in open(O + "/detail.txt", encoding="utf-8", errors="replace"):
    m = re.match(r"(n38\S+)\s+(\S+)\s+(fine .*)", l)
    if m: q = m[3].split(); V.setdefault((m[1], m[2]), {}).update({k: float(v) for k, v in zip(q[::2], q[1::2])})
for f in glob.glob(O + "/lips_*.csv"):
    for r in csv.DictReader(open(f)):
        if r["arm"] in (A, B): V.setdefault((r["id"], r["arm"]), {}).update(opening=float(r["open_p90"]), closed=float(r["closed"]))
for r in csv.DictReader(open(O + "/sync.csv")):
    a, i = r["file"][:-4].split("_", 1)
    if a in (A, B): V.setdefault((i, a), {})["lse_c"] = float(r["lse_c"])
LIM = dict(opening=(-.01, 9), closed=(-.03, 9), lse_c=(-.3, 9), fine=(-.05, 9), medium=(-.05, 9), boil=(-.10, .10))
ids = sorted({i for i, a in V if (i, A) in V and (i, B) in V}); who = {i: i.rsplit("_", 1)[0] for i in ids}; P = sorted(set(who.values())); ok = True
print(f"{len(ids)} clips, {len(P)} people; change = {B} minus {A}")
print(f"{'':9}{'mean of people':>15}  95 % over clips   limit             " + " ".join(f"{p[4:]:>12}" for p in P))
for k, (lo, hi) in LIM.items():
    d = {i: V[i, B][k] - V[i, A][k] for i in ids}; pm = [np.mean([d[i] for i in ids if who[i] == p]) for p in P]; m = np.mean(pm); x = np.array(list(d.values()))
    b = np.percentile(np.random.default_rng(0).choice(x, (5000, len(x))).mean(1), [2.5, 97.5]); good = lo <= m <= hi; ok &= good; w = min(d, key=d.get)
    lim = f"{lo:+.2f}" + ("" if hi == 9 else f" to {hi:+.2f}")
    print(f"{k:9}{m:+15.3f}  {b[0]:+.3f} {b[1]:+.3f}   {lim:14} {'ok ' if good else 'OUT'} " + " ".join(f"{v:+12.3f}" for v in pm) + f"   lowest {w[4:]} {d[w]:+.3f}")
print("PASSED" if ok else "NOT PASSED")
