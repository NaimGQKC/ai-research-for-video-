"""P41 held-out result (doc 48, rules with amendment 1).  p41_held.py ID...   (CPU)   ls, far, shift: jumps at block borders and anywhere, lips, sync, detail; 95 % intervals (people, then clips)"""
import csv, os, re, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from p41_practice import one
O = "C:/Users/anaim/ai-video-work/" + os.environ.get("OUT", "p41h") + "/"; RUN = dict(ls="p38_ls_", far="p40_far_", shift=os.environ.get("SHIFT", "p41_shift_")); g = np.random.default_rng(0)
if __name__ == "__main__":
    I = sys.argv[1:]; per = lambda i: i[4:-2]; P = sorted({per(i) for i in I})
    with ProcessPoolExecutor(5) as ex: Z = {(a, i): v for a, i, v in ex.map(one, [(a, r, i) for a, r in RUN.items() for i in I])}
    M = {}
    for i in I:
        ref = np.median(Z["far", i][0])
        for a in RUN:
            m, s, h = Z[a, i]; e = (m - s) / ref; f = np.arange(1, len(e) + 1); gap = lambda k: e[k].mean() - e[~k].mean(); dh = np.abs(np.diff(h)); b = f % 16 == 0
            M[a, i] = dict(border_gap=gap(b), gap_without_64=e[b & (f < 64)].mean() - e[~b].mean(), three_biggest=np.sort(e)[-3:].mean(), sharp_gap=dh[b].mean() - dh[~b].mean(), **{f"off{q}": gap(f % 16 == q) for q in range(16)})
        L = {r["arm"]: r for r in csv.DictReader(open(O + f"lips_{i}.csv"))}; S = {r["file"]: r for r in csv.DictReader(open(O + "sync.csv"))}
        for a in RUN: M[a, i].update({k: float(L[a][k]) for k in ("open_p90", "closed", "corr_source", "flicker")}, lse_c=float(S[f"{a}_{i}.mp4"]["lse_c"]))
        for a in ("far", "shift"): t = open(O + f"tex_{a}_{i}.txt").read(); M[a, i]["detail"] = float(re.search(rf" {a}_above=([\d.]+)", t)[1]); M["ls", i]["detail"] = float(re.search(r" ls_above=([\d.]+)", t)[1])
    def diff(k, a, b, ratio=False):
        d = {p: np.array([M[a, i][k] / M[b, i][k] if ratio else M[a, i][k] - M[b, i][k] for i in I if per(i) == p]) for p in P}; x = np.concatenate(list(d.values())); B = [np.mean([g.choice(d[p], len(d[p])).mean() for p in g.choice(P, len(P))]) for _ in range(4000)]
        return x.mean(), np.percentile(B, 2.5), np.percentile(B, 97.5), {p: round(float(v.mean()), 3) for p, v in d.items()}
    mean = lambda a, k: np.mean([M[a, i][k] for i in I]); print(len(I), "clips", len(P), "people")
    for k in ("border_gap", "gap_without_64", "three_biggest", "sharp_gap", "open_p90", "closed", "corr_source", "flicker", "detail", "lse_c"):
        m, lo, hi, pp = diff(k, "shift", "far"); m2, lo2, hi2, _ = diff(k, "shift", "ls"); print(f"{k:15} ls {mean('ls', k):.3f} far {mean('far', k):.3f} shift {mean('shift', k):.3f} | shift-far {m:+.3f} [{lo:+.3f}, {hi:+.3f}] | shift-ls {m2:+.3f} [{lo2:+.3f}, {hi2:+.3f}] | per person {pp}")
    for a in RUN: print(f"gap at offsets 0-15 {a}", " ".join(f"{mean(a, f'off{q}'):+.2f}" for q in range(16)))
    d = {k: diff(k, "shift", "far") for k in ("border_gap", "three_biggest", "open_p90", "lse_c")}; fl, de = diff("flicker", "shift", "far", True)[0], diff("detail", "shift", "far", True)[0]
    C = dict(gap_half=mean("shift", "border_gap") <= .5 * mean("far", "border_gap"), gap_ci=d["border_gap"][2] < 0, biggest_ci=d["three_biggest"][2] < 0, opening=d["open_p90"][0] >= -.01, detail=de >= .95, flicker=fl <= 1.05, lse=d["lse_c"][0] >= -.3)
    print("flicker x", round(fl, 3), "detail x", round(de, 3), {k: bool(v) for k, v in C.items()}, "RULE 1", "PASS" if all(C.values()) else "FAIL")
    w = csv.writer(open("results/round3/p41_scores.csv" if OUT_OK else O + "scores.csv", "w", newline="")) if (OUT_OK := os.environ.get("SAVE") == "1") or True else None; K = list(M["far", I[0]]); w.writerow(["id", "arm"] + K); [w.writerow([i, a] + [round(float(M[a, i][k]), 4) for k in K]) for i in I for a in RUN]
