"""MuseTalk 1.5 with a TIGHT mouth-only paste-back (our recipe), with per-stage timing.
Run from the MuseTalk folder in the musetalk env:
  python tight_inference.py VIDEO.mp4 AUDIO.wav OUT.mp4 [--official]      (--official = MuseTalk's own get_image paste-back, for timing/quality comparison)
Mask = union of the generated mouth outline and the real mouth outline (DWPose landmarks 48-67), 7 px margin (at 256 px crop scale), soft edge,
skin-colour matched from a ring around the mask. Everything else in the frame stays the original pixels."""
import os, sys, time, glob, copy, subprocess, argparse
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
ap.add_argument("--work", default="C:/Users/anaim/ai-video-work/product_work"); a = ap.parse_args()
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
os.makedirs(a.work, exist_ok=True); fr_dir = os.path.join(a.work, "frames"); os.makedirs(fr_dir, exist_ok=True)
for f in glob.glob(fr_dir + "/*"): os.remove(f)
t = time.time(); os.system(f"ffmpeg -v fatal -i {a.video} -start_number 0 {fr_dir}/%08d.png"); lap("extract_frames", t)
imgs = sorted(glob.glob(fr_dir + "/*.png")); fps = get_video_fps(a.video)
t = time.time(); feat, ln = apr.get_audio_feature(a.audio); chunks = apr.get_whisper_chunk(feat, dev, wdt, whisper, ln, fps=fps, audio_padding_length_left=2, audio_padding_length_right=2); lap("audio_features", t)
# landmarks + boxes (same as MuseTalk), keeping the landmarks
t = time.time(); frames = pre.read_imgs(imgs); coords, real_lm = [], []
for fr in tqdm(frames):
    res = merge_data_samples(inference_topdown(pre.model, fr)); lm = res.pred_instances.keypoints[0][23:91].astype(np.int32)
    bb = pre.fa.get_detections_for_batch(np.asarray([fr]))[0]
    if bb is None: coords.append(coord_placeholder); real_lm.append(lm); continue
    half = lm[29]; dist = np.max(lm[:, 1]) - half[1]; up = max(0, half[1] - dist)
    box = (np.min(lm[:, 0]), int(up), np.max(lm[:, 0]), np.max(lm[:, 1])); coords.append(box if (box[3] - box[1] > 0 and box[2] - box[0] > 0 and box[0] >= 0) else bb); real_lm.append(lm)
lap("landmarks_boxes", t)
t = time.time(); lat = []
for bb, fr in zip(coords, frames):
    if bb == coord_placeholder: continue
    x1, y1, x2, y2 = bb; y2 = min(y2 + 10, fr.shape[0]); lat.append(vae.get_latents_for_unet(cv2.resize(fr[y1:y2, x1:x2], (256, 256), interpolation=cv2.INTER_LANCZOS4)))
lap("vae_encode", t)
fcy, ccy, lcy, rcy = frames + frames[::-1], coords + coords[::-1], lat + lat[::-1], real_lm + real_lm[::-1]
t = time.time(); res_list = []; gen = datagen(whisper_chunks=chunks, vae_encode_latents=lcy, batch_size=8, delay_frame=0, device=dev)
with torch.no_grad():
    for wb, lb in tqdm(gen, total=int(np.ceil(len(chunks) / 8))):
        pr = unet.model(lb.to(dtype=unet.model.dtype), ts, encoder_hidden_states=pe(wb)).sample
        res_list += list(vae.decode_latents(pr))
torch.cuda.synchronize(); lap("unet_vae_decode", t)
def hull(lm, shape, grow):
    m = np.zeros(shape[:2], np.float32); cv2.fillConvexPoly(m, cv2.convexHull(lm.astype(np.int32)), 1.0); return cv2.dilate(m, np.ones((grow, grow), np.uint8))
def tight(ori, res, box, rlm):
    x1, y1, x2, y2 = box; bw, bh = x2 - x1, y2 - y1; s = bw / 256.0
    g = cv2.resize(res.astype(np.uint8), (bw, bh)); out = ori.copy()
    glm = inference_topdown(pre.model, cv2.resize(res.astype(np.uint8), (256, 256)))   # generated mouth outline (crop coords)
    glm = merge_data_samples(glm).pred_instances.keypoints[0][23:91][48:68] * np.array([bw / 256.0, bh / 256.0]) + np.array([x1, y1])
    shp = ori.shape; grow = max(3, int(7 * s) | 1)
    hm = np.maximum(hull(glm, shp, grow), hull(rlm[48:68], shp, grow))
    X1, Y1, X2, Y2 = max(0, x1), max(0, y1), min(shp[1], x2), min(shp[0], y2)
    full = ori.astype(np.float32).copy(); gf = full.copy(); gf[Y1:Y2, X1:X2] = g[Y1 - y1:Y2 - y1, X1 - x1:X2 - x1]
    core = hm > .5; k = max(3, int(31 * s) | 1); k2 = max(3, int(13 * s) | 1)
    ring = (cv2.dilate(core.astype(np.uint8), np.ones((k, k), np.uint8)) - cv2.dilate(core.astype(np.uint8), np.ones((k2, k2), np.uint8))) > 0
    if ring.sum() > 50: gf = gf + np.clip(full[ring].mean(0) - gf[ring].mean(0), -25, 25)
    m = cv2.GaussianBlur(hm, (0, 0), 2.5 * s)[..., None]
    return np.clip(m * gf + (1 - m) * full, 0, 255).astype(np.uint8)
t = time.time(); outdir = os.path.join(a.work, "out"); os.makedirs(outdir, exist_ok=True)
for f in glob.glob(outdir + "/*"): os.remove(f)
for i, res in enumerate(tqdm(res_list)):
    box = ccy[i % len(ccy)]; x1, y1, x2, y2 = box; y2 = min(y2 + 10, fcy[0].shape[0]); ori = copy.deepcopy(fcy[i % len(fcy)])
    if a.official: comb = get_image(ori, cv2.resize(res.astype(np.uint8), (x2 - x1, y2 - y1)), [x1, y1, x2, y2], mode="jaw", fp=fp)
    else: comb = tight(ori, res, [x1, y1, x2, y2], rcy[i % len(rcy)])
    cv2.imwrite(f"{outdir}/{i:08d}.png", comb)
lap("paste_back", t)
t = time.time()
tmp = os.path.join(a.work, "tmp.mp4"); os.system(f"ffmpeg -y -v warning -r {fps} -f image2 -i {outdir}/%08d.png -vcodec libx264 -vf format=yuv420p -crf 18 {tmp}")
os.system(f"ffmpeg -y -v warning -i {a.audio} -i {tmp} -map 1:v:0 -map 0:a:0 -c:v copy -c:a aac -b:a 192k -movflags +faststart {a.out}"); lap("encode", t)
T["total"] = round(time.time() - t0, 2); T["frames"] = len(res_list); T["seconds_of_video"] = round(len(res_list) / fps, 2); T["peak_vram_gb"] = round(torch.cuda.max_memory_allocated() / 1e9, 2)
print("TIMING", T, flush=True)
