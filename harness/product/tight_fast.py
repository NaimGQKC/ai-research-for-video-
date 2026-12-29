"""FAST version of tight_inference.py (same output, checked pixel-for-pixel): per-video cache of landmarks/boxes/latents, ROI-only paste-back, frames streamed to ffmpeg (no PNG files).
MuseTalk 1.5 with a TIGHT mouth-only paste-back (our recipe), with per-stage timing.
Run from the MuseTalk folder in the musetalk env:
  python tight_inference.py VIDEO.mp4 AUDIO.wav OUT.mp4 [--official]      (--official = MuseTalk's own get_image paste-back, for timing/quality comparison)
Mask = union of the generated mouth outline and the real mouth outline (DWPose landmarks 48-67), 7 px margin (at 256 px crop scale), soft edge,
skin-colour matched from a ring around the mask. Everything else in the frame stays the original pixels."""
import os, sys, time, glob, copy, subprocess, argparse, hashlib
import cv2, numpy as np, torch
from tqdm import tqdm
from transformers import WhisperModel
from mmpose.apis import inference_topdown
from mmpose.structures import merge_data_samples
from musetalk.utils.blending import get_image
from musetalk.utils.face_parsing import FaceParsing
from musetalk.utils.audio_processor import AudioProcessor
from musetalk.utils.utils import get_video_fps, datagen, load_all_model
import musetalk.utils.preprocessing as pre
from musetalk.utils.preprocessing import coord_placeholder

ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("audio"); ap.add_argument("out"); ap.add_argument("--official", action="store_true")
ap.add_argument("--work", default="C:/Users/anaim/ai-video-work/product_work"); ap.add_argument("--nocache", action="store_true"); ap.add_argument("--ref"); ap.add_argument("--smooth", type=int, default=0); ap.add_argument("--dump"); a = ap.parse_args()   # ladder (doc 103): another frame as the reference (JSON list, frame -> frame), steadier boxes, keep the drawn faces
T = {}; t0 = time.time()
def lap(k, t): T[k] = round(time.time() - t, 2)
dev = torch.device("cuda:0"); torch.cuda.reset_peak_memory_stats()
t = time.time()
vae, unet, pe = load_all_model("./models/musetalkV15/unet.pth", "sd-vae", "./models/musetalkV15/musetalk.json", dev)
pe = pe.half().to(dev); vae.vae = vae.vae.half().to(dev); unet.model = unet.model.half().to(dev)
ts = torch.tensor([0], device=dev)
apr = AudioProcessor(feature_extractor_path="./models/whisper"); wdt = unet.model.dtype
whisper = WhisperModel.from_pretrained("./models/whisper").to(device=dev, dtype=wdt).eval(); fp = FaceParsing(left_cheek_width=90, right_cheek_width=90)
lap("load_models", t)
os.makedirs(a.work, exist_ok=True)
t = time.time(); cap = cv2.VideoCapture(a.video); frames = []
while True:
    ok, fr = cap.read()
    if not ok: break
    frames.append(fr)
cap.release(); fps = get_video_fps(a.video); lap("read_frames", t)
t = time.time(); feat, ln = apr.get_audio_feature(a.audio); chunks = apr.get_whisper_chunk(feat, dev, wdt, whisper, ln, fps=fps, audio_padding_length_left=2, audio_padding_length_right=2); lap("audio_features", t)
st = os.stat(a.video); key = hashlib.md5(f"{os.path.abspath(a.video)}|{st.st_size}|{int(st.st_mtime)}".encode()).hexdigest()[:12]
cpath = os.path.join(a.work, f"cache_{key}.pt")
if os.path.exists(cpath) and not a.nocache:
    t = time.time(); C = torch.load(cpath, weights_only=False); coords, real_lm, lat = C["coords"], C["real_lm"], C["lat"]; lap("cache_load", t); T["cache_hit"] = 1
else:
    t = time.time(); coords, real_lm = [], []
    for fr in tqdm(frames):
        res = merge_data_samples(inference_topdown(pre.model, fr)); lm = res.pred_instances.keypoints[0][23:91].astype(np.int32)
        bb = pre.fa.get_detections_for_batch(np.asarray([fr]))[0]
        if bb is None: coords.append(coord_placeholder); real_lm.append(lm); continue
        half = lm[29]; dist = np.max(lm[:, 1]) - half[1]; up = max(0, half[1] - dist)
        box = (np.min(lm[:, 0]), int(up), np.max(lm[:, 0]), np.max(lm[:, 1])); coords.append(box if (box[3] - box[1] > 0 and box[2] - box[0] > 0 and box[0] >= 0) else bb); real_lm.append(lm)
    lap("landmarks_boxes", t)
    if a.smooth and all(b != coord_placeholder for b in coords):
        B = np.array(coords, float); h = a.smooth // 2; coords = [tuple(int(v) for v in B[max(0, i - h):i + h + 1].mean(0).round()) for i in range(len(B))]
    t = time.time(); lat = []
    for bb, fr in zip(coords, frames):
        if bb == coord_placeholder: continue
        x1, y1, x2, y2 = bb; y2 = min(y2 + 10, fr.shape[0]); lat.append(vae.get_latents_for_unet(cv2.resize(fr[y1:y2, x1:x2], (256, 256), interpolation=cv2.INTER_LANCZOS4)))
    lap("vae_encode", t); torch.save({"coords": coords, "real_lm": real_lm, "lat": lat}, cpath)
if a.ref:
    import json; R = json.load(open(a.ref)); assert len(lat) == len(frames); lat = [torch.cat([lat[i][:, :4], lat[min(R[min(i, len(R) - 1)], len(lat) - 1)][:, 4:]], 1) for i in range(len(lat))]
fcy, ccy, lcy, rcy = frames + frames[::-1], coords + coords[::-1], lat + lat[::-1], real_lm + real_lm[::-1]
t = time.time(); res_list = []; gen = datagen(whisper_chunks=chunks, vae_encode_latents=lcy, batch_size=8, delay_frame=0, device=dev)
with torch.no_grad():
    for wb, lb in tqdm(gen, total=int(np.ceil(len(chunks) / 8))):
        pr = unet.model(lb.to(dtype=unet.model.dtype), ts, encoder_hidden_states=pe(wb)).sample
        res_list += list(vae.decode_latents(pr))
torch.cuda.synchronize(); lap("unet_vae_decode", t)
if a.dump:
    np.savez(a.dump, faces=np.stack([r.astype(np.uint8) for r in res_list[:len(frames)]]), boxes=np.array([(b[0], b[1], b[2], min(b[3] + 10, frames[0].shape[0])) for b in ccy[:min(len(res_list), len(frames))]]))
def hull(lm, shape, grow):
    m = np.zeros(shape[:2], np.float32); cv2.fillConvexPoly(m, cv2.convexHull(lm.astype(np.int32)), 1.0); return cv2.dilate(m, np.ones((grow, grow), np.uint8))
def tight(ori, res, box, rlm):
    """Same maths as tight_inference.py, but every full-frame operation is done on a small region around the mouth."""
    x1, y1, x2, y2 = box; bw, bh = x2 - x1, y2 - y1; s = bw / 256.0
    g = cv2.resize(res.astype(np.uint8), (bw, bh)); out = ori.copy()
    glm = inference_topdown(pre.model, cv2.resize(res.astype(np.uint8), (256, 256)))
    glm = merge_data_samples(glm).pred_instances.keypoints[0][23:91][48:68] * np.array([bw / 256.0, bh / 256.0]) + np.array([x1, y1])
    shp = ori.shape; grow = max(3, int(7 * s) | 1); k = max(3, int(31 * s) | 1); k2 = max(3, int(13 * s) | 1)
    pts = np.concatenate([glm, rlm[48:68]]); pad = grow + k + int(2.5 * s * 5) + 12
    RX1 = max(0, int(pts[:, 0].min()) - pad); RY1 = max(0, int(pts[:, 1].min()) - pad); RX2 = min(shp[1], int(pts[:, 0].max()) + pad); RY2 = min(shp[0], int(pts[:, 1].max()) + pad)
    sh = np.array([RX1, RY1]); rshape = (RY2 - RY1, RX2 - RX1, 3)
    hm = np.maximum(hull(glm - sh, rshape, grow), hull(rlm[48:68] - sh, rshape, grow))
    X1, Y1, X2, Y2 = max(RX1, x1), max(RY1, y1), min(RX2, x2), min(RY2, y2)
    full = ori[RY1:RY2, RX1:RX2].astype(np.float32); gf = full.copy(); gf[Y1 - RY1:Y2 - RY1, X1 - RX1:X2 - RX1] = g[Y1 - y1:Y2 - y1, X1 - x1:X2 - x1]
    core = hm > .5
    ring = (cv2.dilate(core.astype(np.uint8), np.ones((k, k), np.uint8)) - cv2.dilate(core.astype(np.uint8), np.ones((k2, k2), np.uint8))) > 0
    if ring.sum() > 50: gf = gf + np.clip(full[ring].mean(0) - gf[ring].mean(0), -25, 25)
    m = cv2.GaussianBlur(hm, (0, 0), 2.5 * s)[..., None]
    out[RY1:RY2, RX1:RX2] = np.clip(m * gf + (1 - m) * full, 0, 255).astype(np.uint8)
    return out
t = time.time(); H, W = frames[0].shape[:2]; tmp = os.path.join(a.work, "tmp.mp4")
enc = subprocess.Popen(["ffmpeg", "-y", "-v", "warning", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-vcodec", "libx264", "-vf", "format=yuv420p", "-crf", "18", tmp], stdin=subprocess.PIPE)
for i, res in enumerate(tqdm(res_list)):
    box = ccy[i % len(ccy)]; x1, y1, x2, y2 = box; y2 = min(y2 + 10, fcy[0].shape[0]); ori = fcy[i % len(fcy)]
    if a.official: comb = get_image(copy.deepcopy(ori), cv2.resize(res.astype(np.uint8), (x2 - x1, y2 - y1)), [x1, y1, x2, y2], mode="jaw", fp=fp)
    else: comb = tight(ori, res, [x1, y1, x2, y2], rcy[i % len(rcy)])
    enc.stdin.write(np.ascontiguousarray(comb).tobytes())
enc.stdin.close(); enc.wait(); lap("paste_and_encode", t)
t = time.time(); os.system(f"ffmpeg -y -v warning -i {a.audio} -i {tmp} -map 1:v:0 -map 0:a:0 -c:v copy -c:a aac -b:a 192k -movflags +faststart {a.out}"); lap("mux", t)
T["total"] = round(time.time() - t0, 2); T["frames"] = len(res_list); T["seconds_of_video"] = round(len(res_list) / fps, 2); T["peak_vram_gb"] = round(torch.cuda.max_memory_allocated() / 1e9, 2)
print("TIMING", T, flush=True)
