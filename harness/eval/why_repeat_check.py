"""P66b: attempts to break the 'repeat your own hit' result (chosen AFTER seeing P66). usage: DATA_DIR LO HI"""
import sys, re, numpy as np, pandas as pd, duckdb
D, LO, HI = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
d = duckdb.sql(f"""with f as (select author_id, median(follower_count) fol from '{D}/creator_daily.parquet' group by 1),
 e as (select video_id, max(play_count) v7 from '{D}/engagement_daily.parquet' where days_since_post=7 group by 1),
 a as (select v.*, e.v7 from '{D}/videos.parquet' v join e using(video_id) join f using(author_id) where is_english=1 and duration>0 and v7 is not null
   and lower(coalesce(is_ads,'0')) not in ('1','true','1.0') and fol between {LO} and {HI}), k as (select author_id from a group by 1 having count(*)>=30)
 select author_id, create_time, duration, coalesce("desc",'')||' '||coalesce(sticker_text,'') tx, music_id mu, v7 from a join k using(author_id)""").df()
t = pd.to_datetime(d.create_time, errors="coerce", utc=True)
if t.isna().mean() > .5: t = pd.to_datetime(pd.to_numeric(d.create_time), unit="s", utc=True)
d["h"] = (t - pd.Timestamp("2024-01-01", tz="utc")).dt.total_seconds() / 3600; d = d.sort_values(["author_id", "h"]).reset_index(drop=True)
y = np.log(d.v7 + 1).to_numpy(); hr = d.h.to_numpy(); mu = d.mu.fillna("").to_numpy(); med = d.groupby("author_id").v7.transform(lambda s: s.shift(1).rolling(10).median()).to_numpy(); r = d.v7.to_numpy() / np.maximum(med, 1)
tok = [set(re.findall(r"[a-z0-9']{3,}", s)) for s in d.tx.str.lower()]; rows = []
for a, (c, ix) in enumerate(d.groupby("author_id").indices.items()):
    cnt = {}
    for i in ix:
        for w in tok[i]: cnt[w] = cnt.get(w, 0) + 1
    T = {i: {w for w in tok[i] if cnt[w] <= .3 * len(ix)} for i in ix}
    for p, i in enumerate(ix):
        if np.isnan(med[i]) or not (r[i] >= 5 or .5 <= r[i] <= 2) or len(T[i]) < 3: continue
        for l, j in enumerate(ix[p + 1:p + 11]):
            if len(T[j]) >= 3: rows.append((a, i, r[i] >= 5, len(T[i] & T[j]) / len(T[i] | T[j]), y[j] - np.log(max(med[i], 1) + 1), l, hr[j] - hr[i], mu[i] != "" and mu[i] == mu[j]))
R = pd.DataFrame(rows, columns="a i hit J v lag dt mu".split()); R["like"] = R.J >= .2
pc = lambda b: f"{100 * (np.exp(b) - 1):+.0f}%"; rng = np.random.default_rng(3)
def test(name, S):
    # inside one source post: like minus different, so the source, the creator and the moment are the same on both sides
    m = S.groupby(["hit", "a", "i", "like"]).v.mean().unstack().dropna(); q = m[True] - m[False]; o = []
    for h in (True, False):
        c = q[h].groupby("a").agg(["sum", "count"]).to_numpy(); b = [(lambda k: k[:, 0].sum() / k[:, 1].sum())(c[rng.integers(0, len(c), len(c))]) for _ in range(1000)]; o.append((q[h].mean(), np.percentile(b, 2.5), np.percentile(b, 97.5), len(q[h]), len(c)))
    x, z = o; print(f"{name:34s} after hits {pc(x[0])} ({pc(x[1])} to {pc(x[2])}), {x[3]} hits of {x[4]} creators | after ordinary {pc(z[0])} ({pc(z[1])} to {pc(z[2])})", flush=True)
print(f"followers {LO:.0f}-{HI:.0f}: {len(d)} videos")
test("same source post", R); test("not within 48 h", R[R.dt > 48]); test("no near-copies (overlap < 60 %)", R[R.J < .6]); test("other sound", R[~R.mu])
X = R[(R.dt > 48) & (R.J < .6) & ~R.mu]; test("all three together", X); X = X.copy(); X["v"] -= X.groupby(["hit", "lag"]).v.transform("mean"); test("  and place in the row removed", X)
H = R[R.hit]; print("by overlap with the hit:", "; ".join(f"{a:.0%}-{b:.0%}: {pc(s.v.mean())} mean, {np.exp(s.v.median()):.2f}x middle, n={len(s)}" for a, b in ((0, .0001), (.0001, .1), (.1, .2), (.2, .4), (.4, 1.01)) for s in [H[(H.J >= a) & (H.J < b)]]))
s = H.groupby("i").like.any(); print(f"hits followed by at least one similar post in the next 10: {s.mean():.0%}"); q = H.groupby("like").v.apply(lambda v: (v >= np.log(5)).mean()); print("chance that a follow-up is again 5x the old normal: different", f"{q[False]:.1%}", "similar", f"{q[True]:.1%}")
