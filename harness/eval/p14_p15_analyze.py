"""P14 (audio advance) + P15 (mode vs sample latents) analysis; rules in docs/research/19-p14-audio-advance.md and 20-p15-latent-mode.md. Run in the syncnet env from the repo root."""
import csv, json, re, glob, os, hashlib
import cv2, numpy as np, torch
R = "results/round3/"; P = "C:/Users/anaim/ai-video-work/p14/"; WB = "C:/Users/anaim/ai-video-work/product_work/w_batch/"
FACES = {"stock": "C:/Users/anaim/ai-video-work/v10_stock.mp4", "driver": "C:/Users/anaim/ai-video-work/ft/clips/en_driver.mp4"}
arms = ["sample_adv0", "sample_adv40", "sample_adv80", "mode_adv0"]; rng = np.random.default_rng(0); out = {}
def num(x):
    try: return float(x)
    except: return float("nan")
def sid(f): return re.sub(r"^.*?_adv\d+_", "", f).replace(".mp4", "")
def boot(v, n=3000): v = np.asarray(v, float); b = [v[rng.integers(0, len(v), len(v))].mean() for _ in range(n)]; return [round(float(v.mean()), 3)] + np.percentile(b, [2.5, 97.5]).round(3).tolist()
def mouth_change(path, src_frames, lm, W):
    cap = cv2.VideoCapture(path); fr = []
    while True:
        ok, f = cap.read()
        if not ok: break
        fr.append(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY))
    n = min(len(fr), len(src_frames)); s = 640.0 / W; d_g, d_r = [], []
    for i in range(1, n):
        p = lm[i][48:68] * s; x1, y1 = (p.min(0) - 10).astype(int); x2, y2 = (p.max(0) + 10).astype(int); x1, y1 = max(x1, 0), max(y1, 0)
        cg = lambda a, b: np.abs(a[y1:y2, x1:x2].astype(np.float32) - b[y1:y2, x1:x2].astype(np.float32)).mean()
        d_g.append(cg(fr[i], fr[i - 1])); d_r.append(cg(src_frames[i], src_frames[i - 1]))
    return float(np.mean(d_g) / max(np.mean(d_r), 1e-6))
for face, vid in FACES.items():
    cap = cv2.VideoCapture(vid); W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); src = []
    while len(src) < 80:
        ok, f = cap.read()
        if not ok: break
        src.append(cv2.cvtColor(cv2.resize(f, (640, int(round(f.shape[0] * 640 / W / 2) * 2)), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY))
    cache = [p for p in glob.glob(WB + "cache_*.pt") if not p.endswith("_mode.pt")]
    st = os.stat(vid); key = hashlib.md5(f"{os.path.abspath(vid)}|{st.st_size}|{int(st.st_mtime)}".encode()).hexdigest()[:12]
    lm = torch.load(f"{WB}cache_{key}.pt", weights_only=False, map_location="cpu")["real_lm"]
    sync = {}
    for a in arms:
        for r in csv.DictReader(open(f"{R}p14_sync_{face}_{a}.csv")): sync[(a, sid(r["file"]))] = (num(r["lse_c"]), num(r["lse_d"]), num(r["av_offset"]))
    ids = sorted({k[1] for k in sync if all((a, k[1]) in sync and not np.isnan(sync[(a, k[1])][0]) for a in arms)})
    res = {"sentences": len(ids)}
    for a in arms:
        offs = np.array([sync[(a, i)][2] for i in ids]); res[a] = {"LSE_C": round(float(np.mean([sync[(a, i)][0] for i in ids])), 3), "LSE_D": round(float(np.mean([sync[(a, i)][1] for i in ids])), 3),
            "offset_mean": round(float(offs.mean()), 2), "share_offset0": round(float((offs == 0).mean()), 2), "share_offset_plus1": round(float((offs == 1).mean()), 2), "share_offset_minus1": round(float((offs == -1).mean()), 2)}
    for a in ("sample_adv40", "sample_adv80"):
        res[a]["LSE_C_minus_adv0"] = boot([sync[(a, i)][0] - sync[("sample_adv0", i)][0] for i in ids])
    ch = {a: np.array([mouth_change(f"{P}{face}/{a}_{i}.mp4", src, lm, W) for i in ids]) for a in ("sample_adv0", "mode_adv0")}
    res["P15"] = {"flicker_ratio_sample": round(float(ch["sample_adv0"].mean()), 3), "flicker_ratio_mode": round(float(ch["mode_adv0"].mean()), 3), "mode_minus_sample": boot(ch["mode_adv0"] - ch["sample_adv0"]),
                  "LSE_C_mode_minus_sample": boot([sync[("mode_adv0", i)][0] - sync[("sample_adv0", i)][0] for i in ids])}
    out[face] = res
json.dump(out, open(R + "p14_p15_summary.json", "w"), indent=1); print(json.dumps(out, indent=1))
