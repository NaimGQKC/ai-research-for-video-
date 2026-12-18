"""P1 analysis (rules in docs/research/10-round3-protocol.md): failed closures per second, hard minus easy, per language, cluster bootstrap over sentence pairs."""
import csv, json, sys
import numpy as np
R = "results/round3/"
pairs = list(csv.DictReader(open("C:/Users/anaim/ai-video-work/p1/audio/pairs.tsv", encoding="utf-8"), delimiter="\t"))
T = json.load(open(R + "t_fail.json"))["T_fail_q90"]
clips = {r["id"]: r for r in csv.DictReader(open(R + "p1_clips.csv"))}
ev = {}
for r in csv.DictReader(open(R + "p1_events.csv")):
    ev.setdefault(r["id"], []).append(r)
gaps = np.load(R + "p1_gaps.npz")
D = {lg: float(np.median(np.concatenate([gaps[k] for k in gaps.files if clips[k]["lang"] == lg]))) for lg in ("en", "es")}
print("T_fail", round(T, 3), "pooled median speech gap D", {k: round(v, 4) for k, v in D.items()})
rows = []
for p in pairs:
    i = p["id"]
    if i not in clips or clips[i]["face_found"] in ("", "0", "0.0"): continue
    iso = [e for e in ev.get(i, []) if e["isolated"] == "1"]
    depth = [float(e["min_gap"]) / D[p["lang"]] for e in iso]
    rows.append(dict(id=i, pair=p["pair"], lang=p["lang"], domain=p["domain"], diff=p["difficulty"], voice=p["voice"], sec=float(clips[i]["speech_s"]),
                     n_iso=len(iso), failed=sum(d > T for d in depth), depth_sum=sum(depth), n_all=int(clips[i]["n_events"])))
print(len(rows), "clips scored")
rng = np.random.default_rng(0)
out = []
for lg in ("en", "es"):
    keys = sorted({r["pair"] for r in rows if r["lang"] == lg})
    def agg(sel, d):
        rs = [r for r in rows if r["pair"] in sel and r["diff"] == d]
        return rs
    def stats(sel):
        res = {}
        for d in ("easy", "hard"):
            rs = [r for r in rows if r["lang"] == lg and r["diff"] == d and r["pair"] in sel]
            sec = sum(r["sec"] for r in rs); fl = sum(r["failed"] for r in rs); ni = sum(r["n_iso"] for r in rs)
            res[d] = (fl / sec, fl / max(ni, 1), sum(r["depth_sum"] for r in rs) / max(ni, 1), ni / sec)
        return res
    base = stats(set(keys))
    # bootstrap resamples pair ids with replacement (duplicates counted by repeating)
    boot = {"B": [], "share": [], "A": []}
    byp = {k: [r for r in rows if r["pair"] == k] for k in keys}
    for _ in range(3000):
        pick = rng.choice(len(keys), len(keys))
        acc = {d: [0.0, 0.0, 0.0, 0.0] for d in ("easy", "hard")}   # sec, failed, n_iso, depth_sum
        for ix in pick:
            for r in byp[keys[ix]]:
                a = acc[r["diff"]]; a[0] += r["sec"]; a[1] += r["failed"]; a[2] += r["n_iso"]; a[3] += r["depth_sum"]
        e, h = acc["easy"], acc["hard"]
        boot["B"].append(h[1] / h[0] - e[1] / e[0]); boot["share"].append(h[1] / max(h[2], 1) - e[1] / max(e[2], 1)); boot["A"].append(h[3] / max(h[2], 1) - e[3] / max(e[2], 1))
    ci = {k: np.percentile(v, [2.5, 50, 97.5]).round(3) for k, v in boot.items()}
    line = dict(lang=lg, pairs=len(keys), clips=sum(1 for r in rows if r["lang"] == lg),
                easy_failed_per_s=round(base["easy"][0], 3), hard_failed_per_s=round(base["hard"][0], 3), B_diff_CI=ci["B"].tolist(),
                easy_fail_share=round(base["easy"][1], 3), hard_fail_share=round(base["hard"][1], 3), share_diff_CI=ci["share"].tolist(),
                easy_depth=round(base["easy"][2], 3), hard_depth=round(base["hard"][2], 3), A_diff_CI=ci["A"].tolist(),
                easy_events_per_s=round(base["easy"][3], 2), hard_events_per_s=round(base["hard"][3], 2))
    out.append(line); print(json.dumps(line))
json.dump(out, open(R + "p1_summary.json", "w"), indent=1)
with open(R + "p1_clip_scores.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
