"""P14 audio-advance test (copy of tight_batch.py with a different loop): features come from the audio ADVANCED by a few ms, the original audio is muxed. tight margin 7 only.
P13 batch: one UNet pass per (video, audio), then several paste-backs from the SAME generated mouths (official + tight with different margins), 640-px outputs for SyncNet,
plus detail ratios against the source. Run from the MuseTalk folder in the musetalk env, Windows paths (C:/...).
python tight_batch.py VIDEO.mp4 ITEMS.tsv(id,wav) OUTDIR --margins 7 14 24 [--seconds 3.0] [--work DIR]"""
import os, sys, time, csv, copy, subprocess, argparse, hashlib, wave
import cv2, numpy as np, torch
from transformers import WhisperModel
from mmpose.apis import inference_topdown
from mmpose.structures import merge_data_samples
from musetalk.utils.blending import get_image
from musetalk.utils.face_parsing import FaceParsing
from musetalk.utils.audio_processor import AudioProcessor
from musetalk.utils.utils import get_video_fps, datagen, load_all_model
import musetalk.utils.preprocessing as pre
from musetalk.utils.preprocessing import coord_placeholder
ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("items"); ap.add_argument("out")
ap.add_argument("--margins", type=int, nargs="+", default=[7]); ap.add_argument("--advance", type=int, nargs="+", default=[0, 40, 80]); ap.add_argument("--latent", default="sample", choices=["sample", "mode"]); ap.add_argument("--seconds", type=float, default=3.0)
ap.add_argument("--work", default="C:/Users/anaim/ai-video-work/product_work/w_batch"); a = ap.parse_args()
os.makedirs(a.out, exist_ok=True); os.makedirs(a.work, exist_ok=True)
FF = os.path.join(os.path.dirname(sys.executable), "Library", "bin", "ffmpeg.exe")
dev = torch.device("cuda:0")
vae, unet, pe = load_all_model("./models/musetalkV15/unet.pth", "sd-vae", "./models/musetalkV15/musetalk.json", dev)
pe = pe.half().to(dev); vae.vae = vae.vae.half().to(dev); unet.model = unet.model.half().to(dev); ts = torch.tensor([0], device=dev)
apr = AudioProcessor(feature_extractor_path="./models/whisper"); wdt = unet.model.dtype
whisper = WhisperModel.from_pretrained("./models/whisper").to(device=dev, dtype=wdt).eval(); fp = FaceParsing(left_cheek_width=90, right_cheek_width=90)
if a.latent == "mode":   # P15: deterministic latents (as in MuseTalk training) instead of random samples (as in MuseTalk inference)
    def _enc(image):
        with torch.no_grad(): return vae.scaling_factor * vae.vae.encode(image.to(vae.vae.dtype)).latent_dist.mode()
    vae.encode_latents = _enc
cap = cv2.VideoCapture(a.video); frames = []
while True:
    ok, fr = cap.read()
    if not ok: break
    frames.append(fr)
cap.release(); fps = get_video_fps(a.video); H, W = frames[0].shape[:2]
st = os.stat(a.video); key = hashlib.md5(f"{os.path.abspath(a.video)}|{st.st_size}|{int(st.st_mtime)}".encode()).hexdigest()[:12]; cpath = os.path.join(a.work, f"cache_{key}.pt" if a.latent == "sample" else f"cache_{key}_mode.pt")
spath = os.path.join(a.work, f"cache_{key}.pt")
if a.latent == "mode" and not os.path.exists(cpath) and os.path.exists(spath):   # P15: reuse boxes/landmarks of the sample cache, recompute only the latents (so the arms differ in nothing else)
    C = torch.load(spath, weights_only=False); coords, real_lm = C["coords"], C["real_lm"]; lat = []
    for bb, fr in zip(coords, frames):
        if bb == coord_placeholder: continue
        x1, y1, x2, y2 = bb; y2 = min(y2 + 10, fr.shape[0]); lat.append(vae.get_latents_for_unet(cv2.resize(fr[y1:y2, x1:x2], (256, 256), interpolation=cv2.INTER_LANCZOS4)))
    torch.save({"coords": coords, "real_lm": real_lm, "lat": lat}, cpath)
elif os.path.exists(cpath):
    C = torch.load(cpath, weights_only=False); coords, real_lm, lat = C["coords"], C["real_lm"], C["lat"]
else:
    from tqdm import tqdm
    coords, real_lm, lat = [], [], []
    for fr in tqdm(frames):
        res = merge_data_samples(inference_topdown(pre.model, fr)); lm = res.pred_instances.keypoints[0][23:91].astype(np.int32)
        bb = pre.fa.get_detections_for_batch(np.asarray([fr]))[0]
        if bb is None: coords.append(coord_placeholder); real_lm.append(lm); continue
        half = lm[29]; dist = np.max(lm[:, 1]) - half[1]; up = max(0, half[1] - dist)
        box = (np.min(lm[:, 0]), int(up), np.max(lm[:, 0]), np.max(lm[:, 1])); coords.append(box if (box[3] - box[1] > 0 and box[2] - box[0] > 0 and box[0] >= 0) else bb); real_lm.append(lm)
    for bb, fr in zip(coords, frames):
        if bb == coord_placeholder: continue
        x1, y1, x2, y2 = bb; y2 = min(y2 + 10, fr.shape[0]); lat.append(vae.get_latents_for_unet(cv2.resize(fr[y1:y2, x1:x2], (256, 256), interpolation=cv2.INTER_LANCZOS4)))
    torch.save({"coords": coords, "real_lm": real_lm, "lat": lat}, cpath)
assert len(lat) == len(frames) == len(coords) == len(real_lm), f"index misalignment: lat {len(lat)} frames {len(frames)} coords {len(coords)} lm {len(real_lm)} (a frame without a detected face?)"
def hull(lm, shape, grow):
    m = np.zeros(shape[:2], np.float32); cv2.fillConvexPoly(m, cv2.convexHull(lm.astype(np.int32)), 1.0); return cv2.dilate(m, np.ones((grow, grow), np.uint8))
def tight(ori, res, box, rlm, margin):
    x1, y1, x2, y2 = box; bw, bh = x2 - x1, y2 - y1; s = bw / 256.0
    g = cv2.resize(res.astype(np.uint8), (bw, bh)); out = ori.copy()
    glm = merge_data_samples(inference_topdown(pre.model, cv2.resize(res.astype(np.uint8), (256, 256)))).pred_instances.keypoints[0][23:91][48:68] * np.array([bw / 256.0, bh / 256.0]) + np.array([x1, y1])
    shp = ori.shape; grow = max(3, int(margin * s) | 1); k = max(3, int(31 * s) | 1); k2 = max(3, int(13 * s) | 1)
    pts = np.concatenate([glm, rlm[48:68]]); pad = grow + k + int(2.5 * s * 5) + 12
    RX1 = max(0, int(pts[:, 0].min()) - pad); RY1 = max(0, int(pts[:, 1].min()) - pad); RX2 = min(shp[1], int(pts[:, 0].max()) + pad); RY2 = min(shp[0], int(pts[:, 1].max()) + pad)
    sh = np.array([RX1, RY1]); rshape = (RY2 - RY1, RX2 - RX1, 3)
    hm = np.maximum(hull(glm - sh, rshape, grow), hull(rlm[48:68] - sh, rshape, grow))
    X1, Y1, X2, Y2 = max(RX1, x1), max(RY1, y1), min(RX2, x2), min(RY2, y2)
    full = ori[RY1:RY2, RX1:RX2].astype(np.float32); gf = full.copy(); gf[Y1 - RY1:Y2 - RY1, X1 - RX1:X2 - RX1] = g[Y1 - y1:Y2 - y1, X1 - x1:X2 - x1]
    core = hm > .5; ring = (cv2.dilate(core.astype(np.uint8), np.ones((k, k), np.uint8)) - cv2.dilate(core.astype(np.uint8), np.ones((k2, k2), np.uint8))) > 0
    if ring.sum() > 50: gf = gf + np.clip(full[ring].mean(0) - gf[ring].mean(0), -25, 25)
    m = cv2.GaussianBlur(hm, (0, 0), 2.5 * s)[..., None]
    out[RY1:RY2, RX1:RX2] = np.clip(m * gf + (1 - m) * full, 0, 255).astype(np.uint8); return out
def lap(img, b): x1, y1, x2, y2 = b; return cv2.Laplacian(cv2.cvtColor(img[max(0, y1):y2, max(0, x1):x2], cv2.COLOR_BGR2GRAY), cv2.CV_64F).var() + 1e-9
def detail(before, after, p):
    mouth = p[48:68]; (mx1, my1), (mx2, my2) = mouth.min(0).astype(int), mouth.max(0).astype(int)
    boxes = ((mx1 - 10, my1 - 10, mx2 + 10, my2 + 10), (mx1, my2 + 5, mx2, int(p[8][1])))   # mouth, chin band below the mouth
    cheek = (int(p[1][0]), int(p[29][1]), int(p[48][0]) - 15, int(p[8][1]))               # left cheek band, beside the mouth
    return [lap(after, b) / lap(before, b) for b in boxes + (cheek,)]
rows = list(csv.DictReader(open(a.items, encoding="utf-8"), delimiter="\t")); Hs = int(round(H * 640 / W / 2) * 2)
for r in rows:
    wav0 = os.path.join(a.work, f"{r['id']}_t0.wav"); subprocess.run([FF, "-y", "-v", "error", "-i", r["wav"], "-t", str(a.seconds), "-ar", "16000", "-ac", "1", wav0], check=True)
    for adv in a.advance:
        outp = os.path.join(a.out, f"{a.latent}_adv{adv}_{r['id']}.mp4")
        if os.path.exists(outp): continue
        wavs = os.path.join(a.work, f"{r['id']}_adv{adv}.wav")   # audio advanced by adv ms (first adv ms dropped), 3.0 s long (padded with silence at the end)
        subprocess.run([FF, "-y", "-v", "error", "-ss", str(adv / 1000.0), "-i", wav0, "-af", "apad", "-t", str(a.seconds), "-ar", "16000", "-ac", "1", wavs], check=True)
        feat, ln = apr.get_audio_feature(wavs); chunks = apr.get_whisper_chunk(feat, dev, wdt, whisper, ln, fps=fps, audio_padding_length_left=2, audio_padding_length_right=2)
        n = min(len(chunks), len(frames), int(a.seconds * fps)); gen = datagen(whisper_chunks=chunks[:n], vae_encode_latents=lat[:n], batch_size=8, delay_frame=0, device=dev); res_list = []
        with torch.no_grad():
            for wb, lb in gen:
                pr = unet.model(lb.to(dtype=unet.model.dtype), ts, encoder_hidden_states=pe(wb)).sample; res_list += list(vae.decode_latents(pr))
        pipe = subprocess.Popen([FF, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"640x{Hs}", "-r", str(fps), "-i", "-", "-i", wav0, "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", outp], stdin=subprocess.PIPE)
        for i, res in enumerate(res_list):
            x1, y1, x2, y2 = coords[i]; y2 = min(y2 + 10, H)
            comb = tight(frames[i], res, [x1, y1, x2, y2], real_lm[i], a.margins[0]); pipe.stdin.write(np.ascontiguousarray(cv2.resize(comb, (640, Hs), interpolation=cv2.INTER_AREA)).tobytes())
        pipe.stdin.close(); pipe.wait(); print(r["id"], adv, "done", flush=True)
