"""P67 (docs/research/70): does reusing a phrase, sound or topic tag pay while it is hot elsewhere? usage: DATA_DIR KIND(phrase|sound|tag)"""
import sys, re, numpy as np, pandas as pd, duckdb
from scipy import stats
D, K = sys.argv[1:3]; c = duckdb.connect(); c.execute("set threads=4; set memory_limit='7GB'")
c.execute(f"""create table p as with e as (select video_id, max(case when days_since_post=2 then play_count end) v2, max(case when days_since_post=7 then play_count end) v7 from '{D}/engagement_daily.parquet' where days_since_post in (2,7) group by 1),
 a as (select v.video_id id, author_id a, create_date::varchar dt, "desc" cap, coalesce(sticker_text,'') st, hashtags h, music_id mu, v2, v7 from '{D}/videos.parquet' v join e using(video_id) where is_english=1 and duration>0 and lower(coalesce(is_ads,'0')) not in ('1','true','1.0')),
 b as (select *, count(*) over (partition by a) n, date_diff('day', date '2024-06-01', substr(dt,1,10)::date) d from a)
 select *, v2/greatest(1, median(v2) over (partition by a order by d, id rows between 10 preceding and 1 preceding)) x2, v7/greatest(1, median(v7) over (partition by a order by d, id rows between 10 preceding and 1 preceding)) x7, row_number() over (partition by a order by d, id) r from b where n>=30""")
if K == "sound": c.execute("create table k as select id, mu k from p where mu is not null and mu not in ('','0')")
elif K == "tag": c.execute("create table k as select distinct id, lower(u.hashtag_name) k from (select id, unnest(h) u from p) where length(u.hashtag_name)>2")
else:
    t = c.execute("select id, cap, st from p").df(); I, G = [], []
    for i, cap, st in zip(t.id, t.cap, t.st):
        S = set()
        for s in [re.sub(r"[#@]\S+", " ", cap or "")] + st.split("\n"):
            w = re.findall(r"[a-z0-9']+", s.lower().replace("\u2019", "'")); S.update(" ".join(w[j:j + 4]) for j in range(len(w) - 3))
        I += [i] * len(S); G += S
    kk = pd.DataFrame({"id": I, "k": G}); c.execute("create table k as select * from kk")
c.execute("""create table u as with g as (select k.k, count(distinct a) na, count(*) n from k join p using(id) group by 1 having count(distinct a)>=2 and count(*)<2000)
 select p.id, a, d, k, x2, x7, r from k join g using(k) join p using(id)""")
def heat(lo, hi, x, sign):     # other accounts' posts with the same key, lo..hi days earlier (sign 1) or later (sign -1)
    return f"(select y.id, count(distinct z.id) n, max(case when z.{x}>=5 and z.r>10 then 1 else 0 end) hot from u y join u z on y.k=z.k and y.a<>z.a and {sign}*(y.d-z.d) between {lo} and {hi} group by 1)"
q = c.execute(f"""select p.id, p.a, p.d, p.x7, ln(p.v7+1) y, b.n bn, b.hot bh, f.n fn, f.hot fh, o.n om, o.hot oh from p left join {heat(3,9,'x2',1)} b using(id) left join {heat(3,9,'x2',-1)} f using(id) left join {heat(10,30,'x7',1)} o using(id) where p.v7 is not null""").df()
q["g"] = (q.a + (q.d // 30).astype(str)).astype("category").cat.codes; q["y"] -= q.groupby("g").y.transform("mean")
A = q.a.astype("category").cat.codes.to_numpy(); half = np.random.default_rng(1).permutation(np.arange(A.max() + 1) % 2)[A]
def eff(m, hot, n):
    s = q[m]; X = np.c_[s[hot], np.log(s[n])].astype(float); X -= pd.DataFrame(X).groupby(s.g.to_numpy()).transform("mean").to_numpy(); y = (s.y - s.groupby("g").y.transform("mean")).to_numpy()
    V = np.linalg.pinv(X.T @ X); b = V @ X.T @ y; r = (y - X @ b)[:, None] * X; S = pd.DataFrame(r).groupby(A[m]).sum().to_numpy(); return b[0], np.sqrt((V @ (S.T @ S) @ V)[0, 0])
pc = lambda b: f"{100 * (np.exp(b) - 1):+.0f}%"
print(f"== {K}: {len(q)} posts, {q.bn.notna().sum()} with an earlier use by another account 3-9 days before")
for nm, h, n in (("hot 3-9 days BEFORE", "bh", "bn"), ("hot 3-9 days AFTER (nobody could copy)", "fh", "fn"), ("hot 10-30 days before", "oh", "om")):
    m = q[n].notna().to_numpy(); b, s = eff(m, h, n); x = [eff(m & (half == i), h, n)[0] for i in (0, 1)]; w = q[m & q.x7.notna()]
    print(f"{nm:40s} {pc(b):>5s} (95% {pc(b - 1.96 * s)} to {pc(b + 1.96 * s)}, p={2 * stats.norm.sf(abs(b / s)):.1g}) halves {pc(x[0])} {pc(x[1])} | hot posts {int(q[m][h].sum())} | 5x own normal: hot {(w[w[h] == 1].x7 >= 5).mean():.1%} cold {(w[w[h] == 0].x7 >= 5).mean():.1%}")
if K == "phrase":
    print(c.execute("select k, count(distinct a) accounts, count(*) posts, round(avg((x7>=5)::int),2) hit from u where x7 is not null and r>10 group by 1 having count(distinct a)>=15 order by hit desc limit 25").df().to_string())
