"""Check that harness/product/dub_fast.py makes the same picture as tight_batch_v2 arm "s7".
Run from the MuseTalk folder (musetalk env). Writes results/round3/dub_fast_verify.json.

For each sentence:
  1. recompute s7 with the REFERENCE functions of tight_batch_v2 (full-size frames, before encoding), same latents/boxes/landmarks;
  2. run dub_fast with --lm flip and --lm noflip and compare its frames before encoding with (1);
  3. compare dub_fast's full-size mp4, decoded and shrunk to 640 px, with the stored p24/s7_<id>.mp4, next to two yardsticks
     (the reference frames put through the same full-size encode; and p24 m7 against p24 s7 = how much the warp itself changes);
  4. report how far the landmarks move without DWPose's flip test."""
import os, sys, ast, csv, json, time, subprocess, argparse
import cv2, numpy as np, torch

REPO = "C:/Users/anaim/ai-research-for-video-/"; W = "C:/Users/anaim/ai-video-work/"
sys.path.insert(0, REPO + "harness/product"); sys.path.insert(0, os.getcwd())
import dub_fast as df
from mmpose.apis import inference_topdown
from mmpose.structures import merge_data_samples

ap = argparse.ArgumentParser()
ap.add_argument("--ids", nargs="+", default=["enre10hb", "enph07hb", "enre01hb", "esre07hb", "esph07hb", "esph03hb"])
ap.add_argument("--video", default=W + "ft/clips/en_driver.mp4"); ap.add_argument("--ref-cache", default=W + "product_work/w_batch/cache_6ee4116a7c49.pt")
ap.add_argument("--modes", nargs="+", default=["flip", "noflip"]); ap.add_argument("--jit", action="store_true", help="traced networks, as dub_fast --jobs uses them"); ap.add_argument("--unet-batch", type=int, default=16)
ap.add_argument("--work", default=W + "dub_fast/verify"); ap.add_argument("--out", default=REPO + "results/round3/dub_fast_verify.json")
a = ap.parse_args(); os.makedirs(a.work, exist_ok=True)

D = df.Dubber(cache_dir=a.work + "/cache", jit=a.jit, unet_batch=a.unet_batch)
from musetalk.utils.utils import datagen


class pre:   # what the reference functions call pre.model
    model = D.lm.model


src_code = open(REPO + "harness/product/tight_batch_v2.py", encoding="utf-8").read()
for n in ast.parse(src_code).body:
    if isinstance(n, ast.FunctionDef) and n.name in ("jaw_disp", "smooth_seq", "jaw_warp", "region_pts", "hull", "gen_lm", "tight"):
        exec(compile(ast.Module([n], []), "tight_batch_v2", "exec"))


def read_video(p):
    cap = cv2.VideoCapture(p); out = []
    while True:
        ok, f = cap.read()
        if not ok:
            return out
        out.append(f)


def small(frames):
    return [cv2.resize(f, (640, 360), interpolation=cv2.INTER_AREA) for f in frames]


def compare(x, y, boxes):
    """PSNR over all pixels and over the mouth/jaw rectangle; boxes are per-frame (x1, y1, x2, y2) in the compared size."""
    n = min(len(x), len(y)); se = np.zeros(n); se_r = np.zeros(n); mx = 0; mx_r = 0; changed = 0.0
    for i in range(n):
        d = x[i].astype(np.int16) - y[i].astype(np.int16); x1, y1, x2, y2 = boxes[i]; r = d[y1:y2, x1:x2]
        se[i] = np.mean(d.astype(np.float32) ** 2); se_r[i] = np.mean(r.astype(np.float32) ** 2)
        mx = max(mx, int(np.abs(d).max())); mx_r = max(mx_r, int(np.abs(r).max())); changed += float((d != 0).any(2).mean())
    db = lambda v: 99.0 if v <= 0 else float(10 * np.log10(255 ** 2 / v))
    return {"frames": n, "psnr_all": round(db(se.mean()), 2), "psnr_region": round(db(se_r.mean()), 2), "psnr_region_worst_frame": round(db(se_r.max()), 2),
            "max_level_diff_all": mx, "max_level_diff_region": mx_r, "share_of_pixels_changed": round(changed / n, 5)}


def encode_full(frames, wav, out, fps, encoder):
    H, Wd = frames[0].shape[:2]
    p = subprocess.Popen([df.FF, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{Wd}x{H}", "-r", str(fps), "-i", "-", "-i", wav] + df.ENCODERS[encoder]
                         + ["-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", out], stdin=subprocess.PIPE)
    for f in frames:
        p.stdin.write(np.ascontiguousarray(f).tobytes())
    p.stdin.close(); p.wait()


frames = read_video(a.video); fps = D.get_video_fps(a.video); H = frames[0].shape[0]
C = torch.load(a.ref_cache, weights_only=False); coords, real_lm, lat = C["coords"], C["real_lm"], C["lat"]
wavs = {r["id"]: r["wav"] for r in csv.DictReader(open(W + "p14_items.tsv", encoding="utf-8"), delimiter="\t")}
J = df.J; report = {}
for rid in a.ids:
    t0 = time.perf_counter()
    wav = f"{a.work}/{rid}_t.wav"; subprocess.run([df.FF, "-y", "-v", "error", "-i", wavs[rid], "-t", "3.0", "-ar", "16000", "-ac", "1", wav], check=True)
    # ---- reference, step by step as in tight_batch_v2
    with torch.no_grad():
        feat, ln = D.apr.get_audio_feature(wav); chunks = D.apr.get_whisper_chunk(feat, D.dev, D.wdt, D.whisper, ln, fps=fps, audio_padding_length_left=2, audio_padding_length_right=2)
        n = min(len(chunks), len(frames), int(3.0 * fps)); res_list = []
        for wb, lb in datagen(whisper_chunks=chunks[:n], vae_encode_latents=lat[:n], batch_size=8, delay_frame=0, device=D.dev):
            D.mon.wait_if_hot()
            res_list += list(D.vae.decode_latents(D.unet.model(lb.to(dtype=D.unet.model.dtype), D.ts, encoder_hidden_states=D.pe(wb)).sample))
    N = len(res_list); torch.cuda.empty_cache()
    step = lambda what: print(f"  {rid} {what} t={time.perf_counter() - t0:.0f}s gpu_mem={torch.cuda.memory_reserved() / 2**30:.2f}GB", flush=True)
    step("reference generation done")
    boxes = [(coords[i][0], coords[i][1], coords[i][2], min(coords[i][3] + 10, H)) for i in range(N)]
    glms = [gen_lm(res_list[i], boxes[i]) for i in range(N)]
    r68 = [gen_lm(cv2.resize(frames[i][boxes[i][1]:boxes[i][3], boxes[i][0]:boxes[i][2]], (256, 256), interpolation=cv2.INTER_LANCZOS4), boxes[i]) for i in range(N)]
    cal = [real_lm[i].astype(np.float64) + (glms[i] - r68[i]) for i in range(N)]
    base = smooth_seq([jaw_disp(real_lm[i], cal[i], (boxes[i][2] - boxes[i][0]) / 256.0) for i in range(N)]); base[:, :, 0] = 0.0
    disp = base - base.mean(0, keepdims=True)
    step("reference landmarks done")
    ref = [tight(frames[i], res_list[i], boxes[i], real_lm[i], 7, "s", glms[i], disp[i]) for i in range(N)]
    step("reference paste done"); torch.cuda.empty_cache()
    # ---- mouth/jaw rectangle per frame (jaw points 4-12 and the mouth, 20 px around)
    reg = []
    for i in range(N):
        p = real_lm[i][J + list(range(48, 68))]; (x1, y1), (x2, y2) = p.min(0) - 20, p.max(0) + 20
        reg.append((max(0, int(x1)), max(0, int(y1)), int(x2), int(y2)))
    reg640 = [(x1 // 3, y1 // 3, (x2 + 2) // 3, (y2 + 2) // 3) for x1, y1, x2, y2 in reg]
    R = {}; extra = {}
    for mode in a.modes:
        D.lm_mode = mode; mp4 = f"{a.work}/{rid}_{mode}.mp4"
        info, ex = D.dub(a.video, wavs[rid], mp4, seconds=3.0, ref_cache=a.ref_cache, keep=True)
        extra[mode] = ex; step(f"dub_fast {mode} done {info['script_s']}s"); torch.cuda.empty_cache()
        R[mode] = {"generated_mouths_max_level_diff_vs_reference": int(max(np.abs(x.astype(np.int16) - y.astype(np.int16)).max() for x, y in zip(ex["res"], res_list))),
                   "max_jaw_offset_diff_vs_reference_px": round(float(np.abs(ex["disp"] - disp).max()), 4),
                   "before_encoding_vs_reference_full_size": compare(ex["frames"], ref, reg),
                   "decoded_mp4_at_640_vs_p24_s7": compare(small(read_video(mp4)), read_video(f"{W}p24/s7_{rid}.mp4"), reg640)}
    p24_s7 = read_video(f"{W}p24/s7_{rid}.mp4")
    floor = f"{a.work}/{rid}_reference_fullsize.mp4"; encode_full(ref, wav, floor, fps, D.encoder)
    R["yardstick_reference_frames_fullsize_encoded_at_640_vs_p24_s7"] = compare(small(read_video(floor)), p24_s7, reg640)
    R["yardstick_reference_frames_at_640_not_encoded_vs_p24_s7"] = compare(small(ref), p24_s7, reg640)
    R["yardstick_p24_m7_no_warp_vs_p24_s7"] = compare(read_video(f"{W}p24/m7_{rid}.mp4"), p24_s7, reg640)
    R["encode_alone_vs_own_frames"] = compare(read_video(floor), ref, reg)
    # ---- landmarks: flip test against no flip test (same generated mouths, full-frame pixels at 1080p)
    lm = {}
    for name, pts in () if len(a.modes) < 2 else (("mouth_48_67", list(range(48, 68))), ("jaw_J", J), ("nose_27_35", list(range(27, 36)))):
        for what, get in (("generated", lambda m: np.stack(extra[m]["glm"])), ("real_crop", lambda m: extra[m]["person"]["r68"][extra[m]["src"]])):
            d = np.linalg.norm(get("noflip") - get("flip"), axis=2)[:, pts]
            lm[f"{what}_{name}_px"] = {"mean": round(float(d.mean()), 3), "p95": round(float(np.percentile(d, 95)), 3), "max": round(float(d.max()), 3)}
    if len(a.modes) == 2:
        dd = np.abs(extra["noflip"]["disp"] - extra["flip"]["disp"])[:, :, 1]; size = np.abs(extra["flip"]["disp"][:, :, 1])
        lm["jaw_offset_after_bias_removal_px"] = {"mean_change": round(float(dd.mean()), 3), "max_change": round(float(dd.max()), 3), "mean_size_of_offset": round(float(size.mean()), 3),
                                                 "correlation": round(float(np.corrcoef(extra["noflip"]["disp"][:, :, 1].ravel(), extra["flip"]["disp"][:, :, 1].ravel())[0, 1]), 4)}
        R["landmarks_noflip_vs_flip"] = lm
    report[rid] = R
    print(rid, json.dumps(R), flush=True)
    json.dump(report, open(a.out, "w"), indent=1)
D.mon.close()
print("VERIFY DONE")
