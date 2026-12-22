"""P28: full pipeline with full / crop / crop + half-precision landmarks on the 32 held-out clips. Picture difference before encoding, and 640-px files for SyncNet.
Run from the MuseTalk folder.  python p28_verify.py OUTDIR OUT.csv"""
import os, sys, csv, subprocess
import cv2, numpy as np
R = "C:/Users/anaim/ai-research-for-video-/"; W = "C:/Users/anaim/ai-video-work/"; sys.path[:0] = [R + "harness/product", os.getcwd()]
import dub_fast as df
out, table = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
D = df.Dubber(cache_dir=W + "dub_fast/p28/cache", jit=False, vae_mode="crop"); crop = D.cropper
jobs = list(csv.DictReader(open(W + "seam/jobs_held.tsv", encoding="utf-8"), delimiter="\t")); rows = []
def small(src, dst): subprocess.run([df.FF, "-y", "-v", "error", "-i", src, "-vf", "scale=640:-2:flags=area", "-c:v", "libx264", "-crf", "14", "-c:a", "copy", dst], check=True)
for j in jobs:
    it = {r["id"]: r for r in csv.DictReader(open(j["items"], encoding="utf-8"), delimiter="\t")}[j["id"]]; S = int(it.get("start") or 0)
    ref = W + f"product_work/w_batch/cache_{D.key(j['video'])}.pt"; keep = {}
    for arm, cr, lm in (("ref", None, "flip"), ("crop", crop, "flip"), ("crop16", crop, "flip16")):
        D.cropper, D.lm_mode = cr, lm; tmp = f"{out}/_tmp.mp4"
        info, x = D.dub(j["video"], it["wav"], tmp, 3.0, ref_cache=ref, keep=True, start=S); small(tmp, f"{out}/{arm}_{j['id']}.mp4"); keep[arm] = x
        if arm == "ref": base = x; continue
        P = x["person"]; db, wd, mx = [], [], 0
        for i, k in enumerate(x["src"]):
            p = P["real_lm"][k][list(range(4, 13)) + list(range(48, 68))]; s = (x["boxes"][i][2] - x["boxes"][i][0]) / 256
            x1, y1 = np.maximum(p.min(0) - int(15 * s), 0); x2, y2 = p.max(0) + int(15 * s)
            d = x["frames"][i][y1:y2, x1:x2].astype(np.float32) - base["frames"][i][y1:y2, x1:x2]
            db.append(10 * np.log10(255 ** 2 / max(float((d ** 2).mean()), 1e-6))); mx = max(mx, float(np.abs(d).max()))
        wd = np.abs(x["disp"] - base["disp"]).max(); lm_d = np.abs(np.stack(x["glm"])[:, 48:68] - np.stack(base["glm"])[:, 48:68]).mean()
        rows.append([j["id"], arm, round(float(np.mean(db)), 2), round(float(np.min(db)), 2), mx, round(float(wd), 2), round(float(lm_d), 3)]); print(rows[-1], flush=True)
    keep.clear()
    with open(table, "w", newline="") as f: w = csv.writer(f); w.writerow(["id", "arm", "psnr_mean", "psnr_worst_frame", "max_pixel_diff", "max_warp_diff_px", "mean_mouth_point_diff_px"]); w.writerows(rows)
os.remove(f"{out}/_tmp.mp4"); D.mon.close(); print("P28 VERIFY DONE")
