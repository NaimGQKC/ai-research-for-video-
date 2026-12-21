"""P13 analysis (rule in docs/research/18-p13-mask-margin-sweep.md). Run from the repo root."""
import csv, json, re
import numpy as np
R = "results/round3/"; W = "C:/Users/anaim/ai-video-work/p13/"; arms = ["official", "m7", "m14", "m24"]; out = {}
rng = np.random.default_rng(0)
def num(x):
    try: return float(x)
    except: return float("nan")
for face in ("stock", "driver"):
    sync, det = {}, {}
    for a in arms:
        for r in csv.DictReader(open(f"{R}p13_sync_{face}_{a}.csv")):
            sid = re.sub(r"^.*?_(?=[a-z]{4}\d)", "", r["file"]).replace(".mp4", "")
            sync[(a, sid)] = (num(r["lse_c"]), num(r["lse_d"]), num(r["av_offset"]))
    for r in csv.DictReader(open(f"{W}{face}/details.csv")): det[(r["arm"], r["id"])] = (num(r["mouth_detail"]), num(r["chin_detail"]), num(r["cheek_detail"]))
    ids = sorted({k[1] for k in sync if all((a, k[1]) in sync and not np.isnan(sync[(a, k[1])][0]) for a in arms)})
    res = {"sentences": len(ids)}
    for a in arms:
        c = np.array([sync[(a, i)][0] for i in ids]); d = np.array([sync[(a, i)][1] for i in ids]); dd = np.array([det[(a, i)] for i in ids])
        res[a] = {"LSE_C": round(c.mean(), 3), "LSE_D": round(d.mean(), 3), "mouth_detail": round(float(np.median(dd[:, 0])), 3), "chin_detail": round(float(np.median(dd[:, 1])), 3), "cheek_detail": round(float(np.median(dd[:, 2])), 3)}
    for a in arms[1:]:
        diff = np.array([sync[(a, i)][0] - sync[("official", i)][0] for i in ids])
        bs = [diff[rng.integers(0, len(diff), len(diff))].mean() for _ in range(3000)]
        res[a]["LSE_C_minus_official"] = [round(float(diff.mean()), 3)] + np.percentile(bs, [2.5, 97.5]).round(3).tolist()
        res[a]["rule_a_sync_within_0.5"] = bool(np.percentile(bs, [97.5])[0] >= -0.5 and diff.mean() >= -0.5)
        res[a]["rule_b_chin_detail_ok"] = bool(res[a]["chin_detail"] >= 0.85 * res["m7"]["chin_detail"])
    out[face] = res
json.dump(out, open(R + "p13_summary.json", "w"), indent=1); print(json.dumps(out, indent=1))
