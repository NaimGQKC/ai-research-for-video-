"""What to make next, from the account's own numbers. Plain Python, nothing to install.
learn.py posts.csv      columns: date (YYYY-MM-DD), text, views;  optional: test, opening, skip (percent who left in the first 3 s)
Says only what study P66 (docs/research/69) or the account's own test supports:
 - a hit is a post with 5 times the middle of the account's 10 posts before it, never a raw view count
 - a hit without a similar follow-up is the best next video (similar: about 27 % hit again, different: 15 %, small TikTok accounts, not proof of cause)
 - WHY an opening worked is only answered by posts of one test: same video, other opening"""
import sys, csv, re, math, statistics as st, datetime as dt
def words(t): return set(re.findall(r"\w{3,}", (t or "").lower()))
def load(p):
    P = [dict(r, day=dt.date.fromisoformat(r["date"].strip()), views=float(r["views"]), words=words(r["text"])) for r in csv.DictReader(open(p, encoding="utf-8-sig")) if r.get("views", "").strip()]
    return sorted(P, key=lambda r: r["day"])
def similar(a, b, P):
    n = {}
    for r in P:
        for w in r["words"]: n[w] = n.get(w, 0) + 1
    f = lambda r: {w for w in r["words"] if n[w] <= max(2, .3 * len(P))}
    x, y = f(a), f(b); return len(x & y) / len(x | y) if min(len(x), len(y)) >= 3 else 0
def hits(P, today):
    out = []; Q = [r for r in P if (today - r["day"]).days >= 7]      # younger posts are still collecting views
    for i in range(10, len(Q)):
        m = st.median(r["views"] for r in Q[i - 10:i]); x = Q[i]["views"] / max(m, 1)
        if x >= 5: out.append((x, Q[i], [r for r in P if r["day"] >= Q[i]["day"] and r is not Q[i] and similar(Q[i], r, P) >= .2]))
    return out
def compare(a, b):     # two openings: difference in skip share with its 95 % range
    p, q, n, m = float(a["skip"]) / 100, float(b["skip"]) / 100, a["views"], b["views"]; s = math.sqrt(p * (1 - p) / n + q * (1 - q) / m)
    return p - q, 1.96 * s
def main(p, today=None):
    P = load(p); today = today or dt.date.today(); H = hits(P, today); old = sum((today - r["day"]).days >= 7 for r in P)
    if old < 11: print(f"{old} posts are at least a week old; from 11 on I can say what is normal for this account.")
    else: print(f"{old} posts old enough to judge. Normal now: {st.median([r['views'] for r in P if (today - r['day']).days >= 7][-10:]):.0f} views. Hits: {len(H)}.")
    todo = [h for h in H if not h[2]]
    for x, r, f in sorted(todo, key=lambda h: -h[1]["day"].toordinal())[:3]: print(f"MAKE NEXT: a follow-up to {r['day']} ({x:.0f} times normal), not repeated yet: {r['text'][:90]!r}")
    for x, r, f in H:
        if f: print(f"repeated: {r['day']} ({x:.0f}x), {len(f)} similar since, middle {st.median(q['views'] for q in f):.0f} views")
    T = {}
    for r in P:
        if (r.get("test") or "").strip() and (r.get("skip") or "").strip(): T.setdefault(r["test"], []).append(r)
    for t, R in T.items():
        R.sort(key=lambda r: float(r["skip"]))
        if len(R) < 2: continue
        d, e = compare(R[1], R[0]); k = 1.96 if len(R) == 2 else 2.39      # three openings: stricter
        ok = d > e / 1.96 * k and min(R[0]["views"], R[1]["views"]) >= 100
        print(f"TEST {t}: " + ("opening %r holds more people: %.0f %% leave, next best %.0f %%" % (R[0]["opening"], float(R[0]["skip"]), float(R[1]["skip"])) if ok else "no winner yet; the difference may be chance"))
        if not ok and d > 0: q = (float(R[0]["skip"]) + float(R[1]["skip"])) / 200; print(f"   about {math.ceil(2 * (k + .84) ** 2 * q * (1 - q) / d ** 2)} views per opening would settle a gap this size")
if __name__ == "__main__": main(sys.argv[1], dt.date.fromisoformat(sys.argv[2]) if len(sys.argv) > 2 else None)
