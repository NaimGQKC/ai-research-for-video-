"""P16 analysis (rule in docs/research/21-p16-source-jaw-motion.md). Run from repo root with any python that has numpy."""
import csv, json, re, numpy as np
R = "results/round3/"; rng = np.random.default_rng(0)
wins = ["w172", "w86", "w258", "w0", "frozen"]; en = dict(zip(["w0", "w86", "w172", "w258"], [0.0125, 0.0081, 0.0068, 0.0112]))
def num(x):
    try: return float(x)
    except: return float("nan")
def sid(f): return re.sub(r"^(official|m\d+)_", "", f.replace("\\", "/").split("/")[-1]).replace(".mp4", "")
def load(w, a): return {sid(r["file"]): (num(r["lse_c"]), num(r["lse_d"]), num(r["av_offset"])) for r in csv.DictReader(open(f"{R}p16_sync_{w}_{a}.csv"))}
def boot(v, n=3000):
    v = np.asarray(v, float); b = [v[rng.integers(0, len(v), len(v))].mean() for _ in range(n)]; return [round(float(v.mean()), 3)] + np.percentile(b, [2.5, 97.5]).round(3).tolist()
out = {}; gaps = {}
for w in wins:
    d = {a: load(w, a) for a in ("official", "m7", "m24")}
    ids = sorted(i for i in d["official"] if all(i in d[a] and not np.isnan(d[a][i][0]) for a in d) and not np.isnan(d["official"][i][0]))
    gaps[w] = dict(zip(ids, [d["official"][i][0] - d["m7"][i][0] for i in ids])); g24 = np.array([d["official"][i][0] - d["m24"][i][0] for i in ids])
    out[w] = {"n": len(ids), "LSE_C": {a: round(float(np.mean([d[a][i][0] for i in ids])), 3) for a in d}, "gap_official_minus_m7": boot(list(gaps[w].values())), "gap_official_minus_m24": boot(g24),
              "offset_mean": {a: round(float(np.mean([d[a][i][2] for i in ids])), 2) for a in d}, "energy": en.get(w)}
common = sorted(set(gaps["w0"]) & set(gaps["frozen"]))   # paired by sentence id, not by position
diff = np.array([gaps["w0"][i] - gaps["frozen"][i] for i in common]); out["highest_minus_frozen_gap"] = boot(diff); out["paired_sentences"] = len(common)
nat = ["w0", "w86", "w172", "w258"]; out["spearman_energy_vs_gap_n4"] = round(float(np.corrcoef(np.argsort(np.argsort([en[w] for w in nat])), np.argsort(np.argsort([out[w]["gap_official_minus_m7"][0] for w in nat])))[0, 1]), 3)   # Spearman by ranks, descriptive
fz = out["frozen"]["gap_official_minus_m7"][0]; dd = out["highest_minus_frozen_gap"]
out["rule"] = {"a_frozen_gap_below_0.5": bool(fz < 0.5), "b_highest_exceeds_frozen_by_0.7_and_CI_above_0": bool(dd[0] >= 0.7 and dd[1] > 0)}
out["verdict"] = "SUPPORTED" if all(out["rule"].values()) else "REJECTED/NOT SUPPORTED"
json.dump(out, open(R + "p16_summary.json", "w"), indent=1); print(json.dumps(out, indent=1))
