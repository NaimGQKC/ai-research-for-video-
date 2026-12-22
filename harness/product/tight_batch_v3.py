"""P13 batch: one UNet pass per (video, audio), then several paste-backs from the SAME generated mouths (official + tight with different margins), 640-px outputs for SyncNet,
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
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # for occluder_mask
from musetalk.utils.preprocessing import coord_placeholder
ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("items"); ap.add_argument("out")
ap.add_argument("--margins", type=int, nargs="+", default=[7, 14, 24]); ap.add_argument("--seconds", type=float, default=3.0); ap.add_argument("--start", type=int, default=0, help="first source frame to use (P16: different source windows)"); ap.add_argument("--regions", nargs="*", default=[], choices=["j", "c", "w", "x", "e", "u", "s", "p"], help="P19: add the generated jaw (j) or cheek (c) area to the tight mask"); ap.add_argument("--cfgw", type=float, default=1.0, help="P18: silence-referenced audio extrapolation weight; pred = pred_silence + w*(pred_audio - pred_silence); 1.0 = off"); ap.add_argument("--freeze", type=int, default=-1, help="P16: hold this single source frame for the whole clip (no source motion)")
ap.add_argument("--work", default="C:/Users/anaim/ai-video-work/product_work/w_batch"); a = ap.parse_args()
os.makedirs(a.out, exist_ok=True); os.makedirs(a.work, exist_ok=True)
FF = os.path.join(os.path.dirname(sys.executable), "Library", "bin", "ffmpeg.exe")
dev = torch.device("cuda:0")
vae, unet, pe = load_all_model("./models/musetalkV15/unet.pth", "sd-vae", "./models/musetalkV15/musetalk.json", dev)
pe = pe.half().to(dev); vae.vae = vae.vae.half().to(dev); unet.model = unet.model.half().to(dev); ts = torch.tensor([0], device=dev)
apr = AudioProcessor(feature_extractor_path="./models/whisper"); wdt = unet.model.dtype
whisper = WhisperModel.from_pretrained("./models/whisper").to(device=dev, dtype=wdt).eval(); fp = FaceParsing(left_cheek_width=90, right_cheek_width=90)
cap = cv2.VideoCapture(a.video); frames = []
while True:
    ok, fr = cap.read()
    if not ok: break
    frames.append(fr)
cap.release(); fps = get_video_fps(a.video); H, W = frames[0].shape[:2]
st = os.stat(a.video); key = hashlib.md5(f"{os.path.abspath(a.video)}|{st.st_size}|{int(st.st_mtime)}".encode()).hexdigest()[:12]; cpath = os.path.join(a.work, f"cache_{key}.pt")
if os.path.exists(cpath):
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
def region_pts(rlm, region):   # P19: extra generated area on top of the tight mouth mask (68-point layout: jaw 0-16, nose 27-35, mouth 48-67)
    if region == "j": return [rlm[[4, 5, 6, 7, 8, 9, 10, 11, 12, 48, 54, 57]]]
    if region == "c": return [rlm[[1, 2, 3, 4, 5, 48, 31]], rlm[[11, 12, 13, 14, 15, 54, 35]]]
    return []
def jaw_disp(rlm, g68, s):   # per-frame displacement of jaw / lower-lip points: real minus generated, nose bias removed, clamped
    J = list(range(4, 13)) + [55, 56, 57, 58, 59]; rl = rlm.astype(np.float64); gl = g68.astype(np.float64)
    disp = rl[J] - gl[J]; disp = disp - (rl[27:36] - gl[27:36]).mean(0)
    n = np.linalg.norm(disp, axis=1, keepdims=True); return disp * np.minimum(1.0, 18 * s / np.maximum(n, 1e-6))
def smooth_seq(D):   # centred 3-frame filter (no lag), edges repeated
    D = np.asarray(D); P = np.concatenate([D[:1], D, D[-1:]]); return 0.25 * P[:-2] + 0.5 * P[1:-1] + 0.25 * P[2:]
def jaw_warp(ori, rlm, disp, s, pin=False, hold=None):   # P21: move the REAL chin/jaw pixels towards the generated jaw; output point (real - disp) takes its pixel from the real point
    J = list(range(4, 13)) + [55, 56, 57, 58, 59]; rl = rlm.astype(np.float64); gl = rl.copy(); gl[J] = rl[J] - disp
    anchors = np.concatenate([rl[[0, 1, 2, 14, 15, 16]], rl[27:36], rl[36:48], rl[[6, 8, 10]] + np.array([0, 70 * s]), rl[[2, 14]] + np.array([0, 90 * s])])
    if pin: anchors = np.concatenate([anchors, rl[48:55]])   # v2: hold the upper lip and mouth corners still (audit I3)
    P = np.concatenate([gl[J], anchors]); V = np.concatenate([disp, np.zeros((len(anchors), 2))])
    def U(r2): return 0.5 * r2 * np.log(r2 + 1e-9)
    sc = 100.0 * s; Q = P / sc; m = len(Q)
    K = U(((Q[:, None] - Q[None]) ** 2).sum(-1)) + 1e-2 * np.eye(m); A = np.hstack([np.ones((m, 1)), Q])
    coef = np.linalg.solve(np.block([[K, A], [A.T, np.zeros((3, 3))]]), np.vstack([V, np.zeros((3, 2))]))
    x1, y1 = np.maximum((rl[J].min(0) - 60 * s).astype(int), 0); x2, y2 = np.minimum((rl[J].max(0) + 60 * s).astype(int), [ori.shape[1] - 1, ori.shape[0] - 1])
    gx, gy = np.meshgrid(np.arange(x1, x2, 4), np.arange(y1, y2, 4)); G = np.stack([gx.ravel(), gy.ravel()], 1) / sc
    F = U(((G[:, None] - Q[None]) ** 2).sum(-1)) @ coef[:m] + np.hstack([np.ones((len(G), 1)), G]) @ coef[m:]
    F = cv2.resize(F.reshape(gy.shape + (2,)).astype(np.float32), (x2 - x1, y2 - y1), interpolation=cv2.INTER_LINEAR)
    e = int(20 * s) + 1; w = np.zeros((y2 - y1 + 2 * e, x2 - x1 + 2 * e), np.float32)
    w[0 if y1 <= 0 else 2 * e: w.shape[0] if y2 >= ori.shape[0] - 1 else -2 * e, 0 if x1 <= 0 else 2 * e: w.shape[1] if x2 >= ori.shape[1] - 1 else -2 * e] = 1
    w = cv2.GaussianBlur(w, (0, 0), e / 2.0)[e:-e, e:-e]
    face = np.zeros((y2 - y1, x2 - x1), np.float32); cv2.fillConvexPoly(face, cv2.convexHull((rl[list(range(0, 17)) + [27, 31, 35]] - [x1, y1]).astype(np.int32)), 1.0)
    face = cv2.GaussianBlur(cv2.dilate(face, np.ones((int(30 * s) | 1,) * 2, np.uint8)), (0, 0), 8 * s); w = (w * face)
    if hold is not None: w = w * (1 - hold[y1:y2, x1:x2])   # v3: fade the warp out around an occluder (microphone)
    w = w[..., None]
    xx, yy = np.meshgrid(np.arange(x1, x2, dtype=np.float32), np.arange(y1, y2, dtype=np.float32)); F = F * w
    out = ori.copy(); out[y1:y2, x1:x2] = cv2.remap(ori, xx + F[..., 0], yy + F[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT); return out
def gen_lm(res, box):   # 68 face landmarks of a generated crop, in full-frame coordinates
    x1, y1, x2, y2 = box; bw, bh = x2 - x1, y2 - y1
    return merge_data_samples(inference_topdown(pre.model, cv2.resize(res.astype(np.uint8), (256, 256)))).pred_instances.keypoints[0][23:91] * np.array([bw / 256.0, bh / 256.0]) + np.array([x1, y1])
def tight(ori, res, box, rlm, margin, region=None, g68=None, disp=None, occ=None, hold=None):
    src = ori
    x1, y1, x2, y2 = box; bw, bh = x2 - x1, y2 - y1; s = bw / 256.0
    g = cv2.resize(res.astype(np.uint8), (bw, bh)); out = ori.copy()
    g68 = gen_lm(res, box) if g68 is None else g68; glm = g68[48:68]
    if region in ("w", "x", "e", "u", "s", "p"):
        ori = jaw_warp(ori, rlm, disp, s, region in ("u", "s", "p"), hold if region == "p" else None); out = ori.copy(); rlm = rlm.astype(np.float64); rlm[list(range(4, 13)) + [55, 56, 57, 58, 59]] -= disp
    shp = ori.shape; grow = max(3, int(margin * s) | 1); k = max(3, int(31 * s) | 1); k2 = max(3, int(13 * s) | 1)
    extra = region_pts(rlm, region); pts = np.concatenate([glm, rlm[48:68]] + extra); pad = grow + k + int(2.5 * s * 5) + 12
    RX1 = max(0, int(pts[:, 0].min()) - pad); RY1 = max(0, int(pts[:, 1].min()) - pad); RX2 = min(shp[1], int(pts[:, 0].max()) + pad); RY2 = min(shp[0], int(pts[:, 1].max()) + pad)
    sh = np.array([RX1, RY1]); rshape = (RY2 - RY1, RX2 - RX1, 3)
    hm = np.maximum(hull(glm - sh, rshape, grow), hull(rlm[48:68] - sh, rshape, grow))
    for e in extra: hm = np.maximum(hm, hull(e - sh, rshape, grow))
    X1, Y1, X2, Y2 = max(RX1, x1), max(RY1, y1), min(RX2, x2), min(RY2, y2)
    full = ori[RY1:RY2, RX1:RX2].astype(np.float32); gf = full.copy(); gf[Y1 - RY1:Y2 - RY1, X1 - RX1:X2 - RX1] = g[Y1 - y1:Y2 - y1, X1 - x1:X2 - x1]
    core = hm > .5; ring = (cv2.dilate(core.astype(np.uint8), np.ones((k, k), np.uint8)) - cv2.dilate(core.astype(np.uint8), np.ones((k2, k2), np.uint8))) > 0
    if ring.sum() > 50: gf = gf + np.clip(full[ring].mean(0) - gf[ring].mean(0), -25, 25)
    m = cv2.GaussianBlur(hm, (0, 0), 2.5 * s)[..., None]
    out[RY1:RY2, RX1:RX2] = np.clip(m * gf + (1 - m) * full, 0, 255).astype(np.uint8)
    if region == "p" and occ is not None: out = put_back(src, out, occ)   # v3: restore the microphone pixels after the mouth paste
    return out
def lap(img, b): x1, y1, x2, y2 = b; return cv2.Laplacian(cv2.cvtColor(img[max(0, y1):y2, max(0, x1):x2], cv2.COLOR_BGR2GRAY), cv2.CV_64F).var() + 1e-9
def detail(before, after, p):
    mouth = p[48:68]; (mx1, my1), (mx2, my2) = mouth.min(0).astype(int), mouth.max(0).astype(int)
    boxes = ((mx1 - 10, my1 - 10, mx2 + 10, my2 + 10), (mx1, my2 + 5, mx2, int(p[8][1])))   # mouth, chin band below the mouth
    cheek = (int(p[1][0]), int(p[29][1]), int(p[48][0]) - 15, int(p[8][1]))               # left cheek band, beside the mouth
    return [lap(after, b) / lap(before, b) for b in boxes + (cheek,)]
if a.freeze >= 0:   # P16: frozen source = one frame repeated (frames, boxes, landmarks and latents all taken from that frame)
    k = a.freeze; frames = [frames[k]] * len(frames); coords = [coords[k]] * len(coords); real_lm = [real_lm[k]] * len(real_lm); lat = [lat[k]] * len(lat)
from occluder_mask import build_prior, occluder_mask, hold_weight, put_back
occ_prior = build_prior(frames, real_lm) if "p" in a.regions else None
arms = ["official"] + [f"m{m}" for m in a.margins] + [f"{r}{a.margins[0]}" for r in a.regions]
if a.cfgw != 1.0:   # P18: features of 4 s of true silence, same pipeline as real audio
    sil_wav = os.path.join(a.work, "silence_t.wav"); subprocess.run([FF, "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=16000:cl=mono", "-t", "4", sil_wav], check=True)
    sfeat, sln = apr.get_audio_feature(sil_wav); sil_chunks = apr.get_whisper_chunk(sfeat, dev, wdt, whisper, sln, fps=fps, audio_padding_length_left=2, audio_padding_length_right=2)
rows = list(csv.DictReader(open(a.items, encoding="utf-8"), delimiter="\t")); rep = []
for r in rows:
    if all(os.path.exists(os.path.join(a.out, f"{arm}_{r['id']}.mp4")) for arm in arms): continue
    wav = os.path.join(a.work, f"{r['id']}_t.wav"); subprocess.run([FF, "-y", "-v", "error", "-i", r["wav"], "-t", str(a.seconds), "-ar", "16000", "-ac", "1", wav], check=True)
    feat, ln = apr.get_audio_feature(wav); chunks = apr.get_whisper_chunk(feat, dev, wdt, whisper, ln, fps=fps, audio_padding_length_left=2, audio_padding_length_right=2)
    S = int(r.get('start') or a.start); n = min(len(chunks), len(frames) - S, int(a.seconds * fps)); gen = datagen(whisper_chunks=chunks[:n], vae_encode_latents=lat[S:S + n], batch_size=8, delay_frame=0, device=dev); res_list = []
    if a.cfgw != 1.0:
        gen_s = datagen(whisper_chunks=sil_chunks[:n], vae_encode_latents=lat[S:S + n], batch_size=8, delay_frame=0, device=dev)
    with torch.no_grad():
        for wb, lb in gen:
            pr = unet.model(lb.to(dtype=unet.model.dtype), ts, encoder_hidden_states=pe(wb)).sample
            if a.cfgw != 1.0:
                wbs, lbs = next(gen_s); ps = unet.model(lbs.to(dtype=unet.model.dtype), ts, encoder_hidden_states=pe(wbs)).sample; pr = ps + a.cfgw * (pr - ps)
            res_list += list(vae.decode_latents(pr))
    t0 = time.time(); stats = {arm: [] for arm in arms}; pipes = {}
    with wave.open(wav, "rb") as wf: pcm = np.frombuffer(wf.readframes(wf.getnframes()), np.int16).astype(np.float32)
    hop = int(round(16000 / fps)); env = np.array([np.sqrt(np.mean(pcm[i * hop:(i + 1) * hop] ** 2)) if i * hop < len(pcm) else 0.0 for i in range(len(res_list))]); env = np.clip(env / max(np.percentile(env, 95), 1e-6), 0, 1)
    N = len(res_list); J = list(range(4, 13)) + [55, 56, 57, 58, 59]
    boxes = [(coords[S + i][0], coords[S + i][1], coords[S + i][2], min(coords[S + i][3] + 10, H)) for i in range(N)]
    glms = [gen_lm(res_list[i], boxes[i]) for i in range(N)] if len(arms) > 1 else []
    disps = {}
    if any(arm[0] in "wxeusp" for arm in arms):   # H4 fix: detector bias (crop vs full frame) removed by running the same detector on the real crop
        r68 = [gen_lm(cv2.resize(frames[S + i][boxes[i][1]:boxes[i][3], boxes[i][0]:boxes[i][2]], (256, 256), interpolation=cv2.INTER_LANCZOS4), boxes[i]) for i in range(N)]
        cal = [real_lm[S + i].astype(np.float64) + (glms[i] - r68[i]) for i in range(N)]
    if any(arm[0] in "wxeusp" for arm in arms):
        base = smooth_seq([jaw_disp(real_lm[S + i], cal[i], (boxes[i][2] - boxes[i][0]) / 256.0) for i in range(N)]); base[:, :, 0] = 0.0   # vertical only, same for every arm
        zz = np.clip((env - env.mean()) / max(env.std(), 1e-6), -2, 2); zz = np.convolve(np.pad(zz, 1, mode="edge"), [0.25, 0.5, 0.25], mode="valid")
        for arm in arms:
            if arm[0] in "wup": disps[arm] = base
            if arm[0] == "s": disps[arm] = base - base.mean(0, keepdims=True)   # v2: drop the constant part of the movement, keep what changes over time
            if arm[0] == "x": disps[arm] = np.roll(base, N // 2, axis=0)   # WRONG timing: identical movements, shifted by half the clip
            if arm[0] == "e":   # loudness only: per point the same mean and spread as the warp; louder = jaw lower (negative displacement)
                d = np.zeros_like(base); d[:, :, 1] = base[:, :, 1].mean(0) - base[:, :, 1].std(0) * ((zz - zz.mean()) / max(zz.std(), 1e-6))[:, None]; disps[arm] = d
    for arm in arms:
        pipes[arm] = subprocess.Popen([FF, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "640x" + str(int(round(H * 640 / W / 2) * 2)), "-r", str(fps), "-i", "-", "-i", wav, "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", os.path.join(a.out, f"{arm}_{r['id']}.mp4")], stdin=subprocess.PIPE)
    for i, res in enumerate(res_list):
        x1, y1, x2, y2 = coords[S + i]; y2 = min(y2 + 10, H); ori = frames[S + i]
        occ = occluder_mask(frames[S + i], real_lm[S + i], occ_prior) if occ_prior is not None else None
        hold = hold_weight(occ, real_lm[S + i]) if occ is not None else None
        for arm in arms:
            comb = get_image(copy.deepcopy(ori), cv2.resize(res.astype(np.uint8), (x2 - x1, y2 - y1)), [x1, y1, x2, y2], mode="jaw", fp=fp) if arm == "official" else tight(ori, res, [x1, y1, x2, y2], real_lm[S + i], int(arm[1:]), arm[0] if arm[0] in "jcwxeusp" else None, glms[i], disps[arm][i] if arm in disps else None, occ, hold)
            stats[arm].append(detail(ori, comb, real_lm[S + i])); pipes[arm].stdin.write(np.ascontiguousarray(cv2.resize(comb, (640, int(round(H * 640 / W / 2) * 2)), interpolation=cv2.INTER_AREA)).tobytes())
    with open(os.path.join(a.out, "disp.csv"), "a", newline="") as f:
        for arm in disps: csv.writer(f).writerow([r["id"], arm, round(float(np.abs(disps[arm][:, :, 1]).mean()), 3), round(float(disps[arm][:, :, 1].mean()), 3), round(float(disps[arm][:, :, 1].std(0).mean()), 3)])
    for arm in arms: pipes[arm].stdin.close(); pipes[arm].wait(); d = np.median(np.array(stats[arm]), axis=0); rep.append([r["id"], arm, n] + [round(float(v), 3) for v in d])
    print(r["id"], "done", round(time.time() - t0, 1), "s paste", flush=True)
    with open(os.path.join(a.out, "details.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["id", "arm", "frames", "mouth_detail", "chin_detail", "cheek_detail"]); w.writerows(rep)
