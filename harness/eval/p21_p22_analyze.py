"""P21 (jaw-follow warp) and P22 (controls) analysis; rules in docs/research/26 and 27. Usage: python p21_p22_analyze.py p21|p22 (syncnet env: needs numpy, cv2, torch)."""
import csv, re, sys, json, os, hashlib, collections, numpy as np, cv2, torch
P = sys.argv[1]; R = "results/round3/"; W = f"C:/Users/anaim/ai-video-work/{P}"; rng = np.random.default_rng(0)
ARMS = {"p21": ["official", "m7", "j7", "w7"], "p22": ["official", "m7", "w7", "x7", "e7"]}[P]
def load(a): return {re.sub(r"^[a-z]\d+_|^official_", "", r["file"].replace("\\", "/").split("/")[-1])[:-4]: (float(r["lse_c"]), float(r["lse_d"]), int(float(r["av_offset"]))) for r in csv.DictReader(open(f"{R}{P}_sync_{a}.csv")) if r["lse_c"]}
d = {a: load(a) for a in ARMS}; ids = sorted(set.intersection(*[set(v) for v in d.values()])); V = {a: np.array([d[a][i][0] for i in ids]) for a in ARMS}
B = [rng.integers(0, len(ids), len(ids)) for _ in range(3000)]
def rec(a, b=slice(None)): return (V[a][b].mean() - V["m7"][b].mean()) / (V["official"][b].mean() - V["m7"][b].mean())
def ci(f): v = [f(b) for b in B]; return [round(float(f(slice(None))), 3)] + np.percentile(v, [2.5, 97.5]).round(3).tolist()
out = {"sentences": len(ids), "dropped": sorted(set(d["official"]) - set(ids))}
for a in ARMS:
    lsd = float(np.mean([d[a][i][1] for i in ids])); out[a] = {"LSE_C": round(float(V[a].mean()), 3), "LSE_D": round(lsd, 3), "plateau": round(lsd + float(V[a].mean()), 3), "offsets": dict(collections.Counter(d[a][i][2] for i in ids))}
if os.path.exists(W + "/disp.csv"):
    for a in ARMS:
        s_ = [r for r in csv.reader(open(W + "/disp.csv")) if r[1] == a]
        if s_: out[a]["jaw_disp_px_meanabs_mean_std"] = [round(float(np.mean([float(r[k]) for r in s_])), 2) for k in (2, 3, 4)]
for a in ARMS[2:]: out["recovery_" + a] = ci(lambda b, a=a: rec(a, b))
det = list(csv.DictReader(open(W + "/details.csv")))
for a in ARMS:
    s = [r for r in det if r["arm"] == a]; out[a]["detail_mouth_chin_cheek"] = [round(float(np.median([float(r[k]) for r in s])), 3) for k in ("mouth_detail", "chin_detail", "cheek_detail")]
# jitter: frame-to-frame change in the chin+mouth box, relative to the same number on the source footage (1.0 = like the real clip)
vid = "C:/Users/anaim/ai-video-work/ft/clips/en_driver.mp4"; st = os.stat(vid); key = hashlib.md5(f"{os.path.abspath(vid)}|{st.st_size}|{int(st.st_mtime)}".encode()).hexdigest()[:12]
lm = torch.load(f"C:/Users/anaim/ai-video-work/product_work/w_batch/cache_{key}.pt", weights_only=False, map_location="cpu")["real_lm"]
def frames(path, scale=False):
    c = cv2.VideoCapture(path); o = []
    while len(o) < 75:
        ok, f = c.read()
        if not ok: break
        if scale: f = cv2.resize(f, (640, int(round(f.shape[0] * 640 / f.shape[1] / 2) * 2)), interpolation=cv2.INTER_AREA)
        o.append(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32))
    return o
src = frames(vid, True); s = 640.0 / 1920
def change(fr):
    v = []
    for i in range(1, min(len(fr), len(src))):
        p = lm[i][[4, 8, 12, 48, 54, 51, 57]] * s; x1, y1 = (p.min(0) - 6).astype(int); x2, y2 = (p.max(0) + 6).astype(int)
        v.append((np.abs(fr[i][y1:y2, x1:x2] - fr[i - 1][y1:y2, x1:x2]).mean(), np.abs(src[i][y1:y2, x1:x2] - src[i - 1][y1:y2, x1:x2]).mean()))
    v = np.array(v); return float(v[:, 0].mean() / max(v[:, 1].mean(), 1e-6))
for a in ARMS: out[a]["jitter_vs_source"] = round(float(np.mean([change(frames(f"{W}/{a}_{i}.mp4")) for i in ids])), 3)
if P == "p21":
    r = out["recovery_w7"]; chin = out["w7"]["detail_mouth_chin_cheek"][1]
    out["rule"] = {"recovery_ge_0.5_and_lower_above_0.3": bool(r[0] >= 0.5 and r[1] > 0.3), "chin_detail_ge_0.75": bool(chin >= 0.75)}; out["verdict_numeric"] = "PASS (eye check next)" if all(out["rule"].values()) else "FAIL"
else:
    wx = ci(lambda b: rec("w7", b) - rec("x7", b)); out["recovery_w7_minus_x7"] = wx
    out["rule"] = {"timing_matters_w_minus_x_ge_0.3": bool(wx[0] >= 0.3 and wx[1] > 0), "loudness_rule_as_good": bool(out["recovery_e7"][0] >= 0.8 * out["recovery_w7"][0]), "any_jaw_motion_games_score": bool(out["recovery_x7"][0] >= 0.5)}
json.dump(out, open(R + P + "_summary.json", "w"), indent=1)
for k, v in out.items(): print(k, json.dumps(v))
