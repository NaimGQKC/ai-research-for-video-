"""P66 (docs/research/69): what goes with a post beating its own account's normal. Rules fixed before the run.
usage: why_posts_win.py DATA_DIR OUT.txt [all]   (needs duckdb, pandas, numpy, scipy, scikit-learn)"""
import sys, re, numpy as np, pandas as pd, duckdb
from scipy import stats
D, OUT = sys.argv[1], open(sys.argv[2], "w", encoding="utf-8")
LO, HI = (0, 1e12) if "all" in sys.argv else (1e3, 1e5)
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); OUT.write(s + "\n"); OUT.flush()
d = duckdb.sql(f"""
 with f as (select author_id, median(follower_count) fol from '{D}/creator_daily.parquet' group by 1),
 e as (select video_id, max(play_count) v7, max(share_count) s7 from '{D}/engagement_daily.parquet' where days_since_post=7 group by 1),
 a as (select v.*, e.v7, e.s7, f.fol from '{D}/videos.parquet' v join e using(video_id) join f using(author_id)
   where is_english=1 and duration>0 and v7 is not null and lower(coalesce(is_ads,'0')) not in ('1','true','1.0') and fol between {LO} and {HI}),
 k as (select author_id from a group by 1 having count(*)>=30)
 select video_id, author_id, create_time, substr(create_date,1,7) mon, duration, "desc" cap, coalesce(sticker_text,'') st,
  len(hashtags) nh, music_title mt, v7, s7, fol from a join k using(author_id)""").df()
d["t"] = pd.to_datetime(d.create_time, errors="coerce", utc=True)
if d.t.isna().mean() > .5: d["t"] = pd.to_datetime(pd.to_numeric(d.create_time), unit="s", utc=True)
d = d.sort_values(["author_id", "t"]).reset_index(drop=True)
say(f"{len(d)} videos, {d.author_id.nunique()} creators, median followers {d.groupby('author_id').fol.first().median():.0f}, median views day 7 {d.v7.median():.0f}")
cap = d.cap.fillna("").str.replace(r"#\S+", " ", regex=True).str.strip()
tx = (cap + " \n " + d.st).str.lower().str.replace("\u2019", "'")
nw = cap.str.count(r"\S+")
h = lambda p: tx.str.contains(p, regex=True).astype(float)
X = pd.DataFrame({
 "text on screen": (d.st.str.len() > 0).astype(float), "caption 1-5 words": nw.between(1, 5).astype(float), "caption over 30 words": (nw > 30).astype(float),
 "question": h(r"\?"), "digit": h(r"\d"), "you/your": h(r"\b(?:you|your|you're|u|ur)\b"),
 "negative word": h(r"\b(?:never|stop|don't|dont|worst|mistakes?|wrong|hate|avoid|bad|not)\b"),
 "how to/tips/ways": h(r"\bhow to\b|\btips?\b|\bways\b"), "POV/when you": h(r"\bpov\b|\bwhen you\b"), "I/my": h(r"\b(?:i|my|i'm|im|me)\b"),
 "call to act": h(r"\b(?:follow|comment|link|share|tag)\b"),
 "generic tags": d.cap.fillna("").str.lower().str.contains(r"#(?:fyp|foryou|viral|foryoupage|trending|fy|xyzbca)", regex=True).astype(float),
 "5+ hashtags": (d.nh.fillna(0) >= 5).astype(float), "own sound": d.mt.fillna("").str.lower().str.startswith("original sound").astype(float),
 "under 10 s": (d.duration < 10).astype(float), "10-20 s": d.duration.between(10, 20, inclusive="left").astype(float),
 "40-90 s": d.duration.between(40, 90, inclusive="left").astype(float), "over 90 s": (d.duration >= 90).astype(float)})
F = list(X); X = X.to_numpy(); d["y"] = np.log(d.v7 + 1); d["z"] = np.log((d.s7 + 1) / (d.v7 + 100))
aid = d.author_id.astype("category").cat.codes.to_numpy(); g = (d.author_id + d.mon).astype("category").cat.codes.to_numpy()
half = np.random.default_rng(1).permutation(np.arange(aid.max() + 1) % 2)[aid]
def dm(A, g):
    A = A.reshape(len(A), -1); n = np.bincount(g); return A - np.stack([np.bincount(g, A[:, j]) / np.maximum(n, 1) for j in range(A.shape[1])], 1)[g]
def ols(X, y, c):
    XtX = np.linalg.pinv(X.T @ X); b = XtX @ X.T @ y; r = (y - X @ b)[:, None] * X
    k = pd.factorize(c)[0]; S = np.stack([np.bincount(k, r[:, j]) for j in range(X.shape[1])], 1); G = k.max() + 1
    se = np.sqrt(np.diag(XtX @ (S.T @ S) @ XtX) * G / (G - 1)); return b, se, 2 * stats.norm.sf(np.abs(b / se))
pc = lambda b: f"{100 * (np.exp(b) - 1):+.0f}%"
def run(X, y, m, within=True):
    gg = pd.factorize(g[m])[0] if within else np.zeros(m.sum(), int); return ols(dm(X[m], gg), dm(y[m], gg)[:, 0], aid[m])
y, z = d.y.to_numpy(), d.z.to_numpy(); allm = np.ones(len(d), bool)
tot = y.var(); say(f"spread of ln views: between creators {1 - dm(y, aid).var() / tot:.0%}, creator-months {1 - dm(y, g).var() / tot:.0%}, left inside {dm(y, g).var() / tot:.0%}")
med = d.groupby("author_id").v7.transform(lambda s: s.shift(1).rolling(10).median()); r = (d.v7 / med.clip(lower=1)).to_numpy(); ok = med.notna().to_numpy()
hit = ok & (r >= 5); say(f"hits (5x own normal): {hit.sum()} of {ok.sum()} = {hit.sum() / ok.sum():.1%}; 10x: {(ok & (r >= 10)).mean():.1%}")
A, B, W, N, Z = run(X, y, half == 0), run(X, y, half == 1), run(X, y, allm), run(X, y, allm, False), run(X, z, allm)
say(f"\n{'feature':22s} {'posts':>6s} {'hits':>6s} | {'naive':>6s} | {'within':>6s}  half1 half2 | counts | shares/view")
for i, f in enumerate(F):
    p = [A[0][i], B[0][i]]; good = np.sign(p[0]) == np.sign(p[1]) and min(abs(np.exp(np.array(p)) - 1)) >= .10 and max(A[2][i], B[2][i]) < .05 / len(F)
    say(f"{f:22s} {X[ok, i].mean():6.0%} {X[hit, i].mean():6.0%} | {pc(N[0][i]):>6s} | {pc(W[0][i]):>6s}  {pc(p[0]):>5s} {pc(p[1]):>5s} | {'YES' if good else 'no':>5s}  | {pc(Z[0][i])}")
rng = np.random.default_rng(2); o1 = np.lexsort((rng.random(len(g)), g)); o0 = np.argsort(g, kind="stable"); Xs = X.copy(); Xs[o0] = X[o1]
a, b = run(Xs, y, half == 0), run(Xs, y, half == 1); say("shuffled features that count:", sum(np.sign(a[0][i]) == np.sign(b[0][i]) and min(abs(np.exp(a[0][i]) - 1), abs(np.exp(b[0][i]) - 1)) >= .1 and max(a[2][i], b[2][i]) < .05 / len(F) for i in range(len(F))))
from sklearn.ensemble import HistGradientBoostingRegressor as H
Q = np.c_[X, nw, d.duration, d.nh.fillna(0), d.t.dt.hour, d.t.dt.dayofweek]; Q = dm(Q, g); yy = dm(y, g)[:, 0]
wins = n = 0
for k in (0, 1):
    p = H(random_state=1).fit(Q[half != k], yy[half != k]).predict(Q[half == k]); q = pd.DataFrame(dict(g=g[half == k], p=p, h=hit[half == k], ok=ok[half == k] & (r[half == k] < 2)))
    for _, s in q.groupby("g"):
        u, v = s.p[s.h].to_numpy(), s.p[s.ok & ~s.h].to_numpy()
        if len(u) and len(v): wins += (np.sign(u[:, None] - v).sum() + u.size * v.size) / 2; n += u.size * v.size
    say(f"held-out half {k}: share of the inside spread explained {1 - ((yy[half == k] - p) ** 2).sum() / (yy[half == k] ** 2).sum():.1%}")
say(f"a hit is ranked above a normal post of the same creator and month: {wins / n:.1%} (coin 50%)")
tok = [set(re.findall(r"[a-z0-9']{3,}", s)) for s in (d.cap.fillna("") + " " + d.st).str.lower()]; rows = []
for c, ix in d.groupby("author_id").indices.items():
    cnt = {}
    for i in ix:
        for w in tok[i]: cnt[w] = cnt.get(w, 0) + 1
    T = {i: {w for w in tok[i] if cnt[w] <= .3 * len(ix)} for i in ix}
    for p, i in enumerate(ix):
        if not ok[i] or not (r[i] >= 5 or .5 <= r[i] <= 2) or len(T[i]) < 3: continue
        for j in ix[p + 1:p + 11]:
            if len(T[j]) >= 3: rows.append((aid[i], half[i], r[i] >= 5, len(T[i] & T[j]) / len(T[i] | T[j]) >= .2, y[j] - np.log(max(med[i], 1) + 1)))
R = pd.DataFrame(rows, columns="a half hit like v".split()); say("\nrepeating a hit: views of the next 10 posts against the normal before (middle of ln)")
say(R.groupby(["hit", "like"]).v.agg(["mean", "median", "count"]).round(3).to_string())
def dd(R):
    m = R.groupby(["hit", "like"])[["s", "n"]].sum(); m = m.s / m.n; return m[True, True] - m[True, False], m[False, True] - m[False, False]
C = R.groupby(["a", "half", "hit", "like"]).v.agg(s="sum", n="count").reset_index()
for nme, S in (("all", C), ("half1", C[C.half == 0]), ("half2", C[C.half == 1])):
    x = dd(S); P = {k: v for k, v in S.groupby("a")}; ks = list(P); bs = []
    piv = S.pivot_table(index="a", columns=["hit", "like"], values=["s", "n"], fill_value=0); M = {k: piv["s"].get(k, 0 * piv.iloc[:, 0]).to_numpy() for k in [(True, True), (True, False), (False, True), (False, False)]}; NN = {k: piv["n"].get(k, 0 * piv.iloc[:, 0]).to_numpy() for k in M}
    for _ in range(1000):
        i = rng.integers(0, len(piv), len(piv)); m = {k: M[k][i].sum() / max(NN[k][i].sum(), 1) for k in M}; bs.append(m[True, True] - m[True, False] - m[False, True] + m[False, False])
    say(f"{nme}: like minus different after hits {pc(x[0])}, after ordinary {pc(x[1])}, extra {pc(x[0] - x[1])} (95% {pc(np.percentile(bs, 2.5))} to {pc(np.percentile(bs, 97.5))})")
