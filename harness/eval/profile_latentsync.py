"""Load LatentSync 1.5 ONCE, then run many configs on the same clips, timing every stage and recording true peak GPU memory.
Run from the LatentSync repo dir with the latentsync env:   python profile_latentsync.py CONFIGS.json
CONFIGS.json = list of {"name": "lsx_g1.0_s02_en", "steps": 20, "guidance": 1.5, "seq_cfg": false, "vae_slicing": false, "frames": 16}
The clip is taken from the name suffix _sNN_xx -> testset/audio/sNN_xx.wav, source video testset/face.mp4.
Writes runs/<name>/out.mp4, appends runs/results.csv (same format as run_latentsync.ps1; seconds = pure inference wall time,
model already loaded; peak = torch max_memory_reserved MiB) and runs/profile.csv (stage split + allocated peak)."""
import sys, os, re, time, json, csv, collections, pathlib, types
import torch, cv2, numpy as np
sys.path.insert(0, os.getcwd())
from omegaconf import OmegaConf
from diffusers import AutoencoderKL, DDIMScheduler
from accelerate.utils import set_seed
if os.environ.get("LS_FACE") == "free": sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "product")); import face_free; face_free.install()   # P68: no InsightFace
CPU = bool(os.environ.get("LS_CPU"))   # no graphics card (doc 103); see harness/product/cpu_mode.py
DEV = "cpu" if CPU else "cuda"
if CPU: sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "product")); import cpu_mode; cpu_mode.install()
from latentsync.models.unet import UNet3DConditionModel
from latentsync.pipelines.lipsync_pipeline import LipsyncPipeline
from latentsync.whisper.audio2feature import Audio2Feature

W = pathlib.Path(os.environ.get("TV_WORK") or os.path.expanduser("~/ai-video-work"))   # not USERPROFILE: that is Windows only
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from pass_plan import Plan
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "product")); from person_store import Store
T = collections.defaultdict(float)
PK = collections.defaultdict(float)     # peak allocated MiB inside each stage
RUN = {"peak": 0.0}
CUR = {"seq_cfg": False, "cache_face": False, "half": False, "mask_paste": False, "hq": False}


def _begin():
    RUN["peak"] = max(RUN["peak"], torch.cuda.max_memory_allocated() / 2 ** 20); torch.cuda.reset_peak_memory_stats()


def _end(label):
    p = torch.cuda.max_memory_allocated() / 2 ** 20
    PK[label] = max(PK[label], p); RUN["peak"] = max(RUN["peak"], p)
    if CPU: cpu_mode.note(label)


def timed(label, fn):
    def f(*a, **k):
        torch.cuda.synchronize(); _begin(); t = time.perf_counter()
        r = fn(*a, **k)
        torch.cuda.synchronize(); T[label] += time.perf_counter() - t; _end(label)
        return r
    return f


for cls, meth, label in [(LipsyncPipeline, "affine_transform_video", "face_align"), (LipsyncPipeline, "restore_video", "paste_back"),
                         (LipsyncPipeline, "decode_latents", "vae_decode"), (LipsyncPipeline, "prepare_mask_latents", "vae_enc_mask"),
                         (LipsyncPipeline, "prepare_image_latents", "vae_enc_ref"), (Audio2Feature, "audio2feat", "audio_feat")]:
    setattr(cls, meth, timed(label, getattr(cls, meth)))

import latentsync.pipelines.lipsync_pipeline as LP
import subprocess
_read_video, _write_video = LP.read_video, LP.write_video
import few_frames, latentsync.utils.util as LU
_cv2_whole, _loop_whole, LEAN = LU.read_video_cv2, LipsyncPipeline.loop_video, lambda: bool(few_frames.on() and CUR.get("windows") and CUR.get("faces_only") and not CUR["half"] and not CUR.get("init"))
LU.read_video_cv2 = lambda p: few_frames.Film(p) if LEAN() else _cv2_whole(p)
LipsyncPipeline.loop_video = lambda self, chunks, fr: (few_frames.loop if isinstance(fr, few_frames.Film) else _loop_whole)(self, chunks, fr)
LP.read_video = lambda *a, **k: (lambda fr: fr[::2] if CUR["half"] else fr)(_read_video(*a, **k))        # half-rate idea: every 2nd source frame
_sub_run = subprocess.run


def _run_hq(cmd, *a, **k):    # the stock final encode "-c:v libx264 -q:v 0" is low quality (x264 ignores qscale): use crf 12 instead
    if CUR.get("faces_only") and isinstance(cmd, str) and "-q:v 0 -q:a 0" in cmd: return None
    if CUR["hq"] and isinstance(cmd, str) and "-q:v 0 -q:a 0" in cmd:
        cmd = cmd.replace("-c:v libx264 -c:a aac -q:v 0 -q:a 0", "-c:v libx264 -crf 12 -pix_fmt yuv420p -c:a aac -b:a 192k")
    return _sub_run(cmd, *a, **k)


subprocess.run = _run_hq


def _write_video_hq(path, frames, fps):   # stock writer uses OpenCV mp4v (lossy, soft); pipe raw frames to x264 crf 10 instead
    h, w = frames[0].shape[:2]
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps),
                          "-i", "-", "-c:v", "libx264", "-crf", "10", "-pix_fmt", "yuv420p", str(path)], stdin=subprocess.PIPE)
    for fr in frames: p.stdin.write(np.ascontiguousarray(fr, dtype=np.uint8).tobytes())
    p.stdin.close(); p.wait()


LP.write_video = lambda path, frames, fps: None if CUR.get("faces_only") else (_write_video_hq if CUR["hq"] else _write_video)(path, frames, 12.5 if CUR["half"] else fps)
_aff_timed, _aff_lean = LipsyncPipeline.affine_transform_video, timed("face_align", few_frames.faces)
FACE_CACHE = {}


def _aff_cached(self, video_frames):     # reuse idea: face detection/alignment depends only on the source video, not on the audio
    if isinstance(video_frames, few_frames.Film):
        key = (CUR["film"], video_frames.most)
        if not CUR["cache_face"]: return _aff_lean(self, video_frames)
        if key not in FACE_CACHE: FACE_CACHE[key] = _aff_lean(self, video_frames)
        return FACE_CACHE[key]
    if not CUR["cache_face"]: return _aff_timed(self, video_frames)
    key = (len(video_frames), hash(video_frames[0].tobytes()[:20000]), hash(video_frames[-1].tobytes()[:20000]))
    if key not in FACE_CACHE: FACE_CACHE[key] = _aff_timed(self, video_frames)
    return FACE_CACHE[key]


def _detect_stored(det):   # the finder's answer for a frame of the person's footage
    def f(image, *a, **k):
        S = CUR["store"]; q = f"p:{S.at + CUR['pt']}"; CUR["pt"] += 1; r = S.get(q)
        if r is None:
            b, l = det(image, *a, **k)
            if b is None: return None, None
            r = (torch.as_tensor(np.asarray(b, np.float64)), torch.as_tensor(np.asarray(l, np.float64))); S.put(q, r)
        return r[0].numpy(), r[1].numpy()
    return f


def _align_stored(tr):   # the cut of a frame is smoothed over the frames before it, so it depends on where a video starts; the first video's cut is kept, or stored pictures and new cuts would be a fraction of a pixel apart
    def f(*a, **k):
        S = CUR["store"]; q = f"pm:{S.at + CUR['pt'] - 1}"; r = S.get(q)   # "pt" was moved on by the face finder just before
        if r is None: r = tr(*a, **k); S.put(q, (torch.from_numpy(r[0].copy()), r[1].detach().cpu())); return r
        return r[0].numpy(), r[1].cuda()
    return f


def _aff_keep(self, video_frames):
    if CUR.get("store"): CUR["pt"] = 0; p = self.image_processor; p.face_detector = _detect_stored(p.face_detector); p.restorer.transformation_from_points = _align_stored(p.restorer.transformation_from_points)
    r = _aff_cached(self, video_frames); CUR["faces"], CUR["at"], CUR["mats"] = r[0], 0, r[2]; return r


LipsyncPipeline.affine_transform_video = _aff_keep
_ref_orig = LipsyncPipeline.prepare_image_latents


def _ref_mapped(self, images, *a, **k):   # P31: the reference picture comes from another frame of the same clip (ref_map: frame -> frame), so the old mouth shape is not shown
    m = CUR.get("ref_map")
    if m:
        n = len(images); at = CUR["at"]; CUR["at"] += n; idx = [m[min(q, len(m) - 1)] for q in range(at, at + n)]
        if os.environ.get("LS_SHOW_REF"): print("PROFILE ref chunk starts at", at, "frames", n, "refs", idx, flush=True)
        new = self.image_processor.prepare_masks_and_masked_images(CUR["faces"][idx], affine_transform=False)[0]; assert new.shape == images.shape; images = new.to(images)
    return _ref_orig(self, images, *a, **k)


LipsyncPipeline.prepare_image_latents = _ref_mapped
_lat_orig = LipsyncPipeline.prepare_latents


def _lat_from_draft(self, num_frames, c, height, width, dtype, device, generator):
    """P34: start from a finished draft video (config "init", same frames as the input) instead of pure noise, and run only the last `strength` share of the passes (SDEdit idea)."""
    noise = _lat_orig(self, num_frames, c, height, width, dtype, device, generator)
    if not CUR.get("init"): return noise
    cap = cv2.VideoCapture(CUR["init"]); fr = []
    while True:
        ok, f = cap.read()
        if not ok: break
        fr.append(f[:, :, ::-1])
    order = list(range(len(fr))) + list(range(len(fr) - 1, -1, -1)); assert len(fr) == len(CUR['mats']), (len(fr), len(CUR['mats'])); idx = [order[k % len(order)] for k in range(num_frames)]   # same mirrored tail as loop_video
    size = self.image_processor.restorer.face_size; Z = []
    for f, m in ((fr[q], CUR["mats"][q]) for q in idx):   # same crop as the source frame of the same number
        m = m.detach().float().cpu().numpy().reshape(2, 3) if torch.is_tensor(m) else np.asarray(m, np.float64).reshape(2, 3)
        q = cv2.resize(cv2.warpAffine(np.ascontiguousarray(f), m, size, flags=cv2.INTER_LINEAR, borderValue=(127, 127, 127)), (width, height), interpolation=cv2.INTER_LANCZOS4)
        x = torch.from_numpy(q).permute(2, 0, 1)[None].to(device, dtype) / 127.5 - 1; Z.append((self.vae.encode(x).latent_dist.mode() - self.vae.config.shift_factor) * self.vae.config.scaling_factor)
    z = torch.cat(Z).permute(1, 0, 2, 3)[None]; ts = self.scheduler.timesteps; print("PROFILE draft start: passes left", len(ts), "from t", int(ts[0]), flush=True)
    if CUR.get("lips_npz"):   # P36: all passes run from noise; the draft enters late and only around the lips, so skin and beard are painted from scratch
        cut = len(ts) - max(1, round(len(ts) * CUR["strength"])); M = _lip_masks(CUR["lips_npz"], idx, size, (height, width), CUR.get("lips_grow", 12)).to(device, dtype)
        CUR["inj"] = dict(z=self.scheduler.add_noise(z, noise, ts[cut:cut + 1]).to(dtype), m=M, after=int(ts[cut - 1]), at=0); print("PROFILE lips-only draft enters at t", int(ts[cut]), "mask share", round(float(M.mean()), 3), flush=True); return noise
    return self.scheduler.add_noise(z, noise, ts[:1]).to(dtype)


def _lip_masks(npz, idx, size, hw, grow):
    """1 inside the hull of the drawn and the real lips (68-point landmarks of the MuseTalk dump, moved into the aligned face), grown by `grow` px of 512, soft edge; latent size."""
    d = np.load(npz); out = []
    for q in idx:
        m = CUR["mats"][q]; m = m.detach().float().cpu().numpy().reshape(2, 3) if torch.is_tensor(m) else np.asarray(m, np.float64).reshape(2, 3); g = np.zeros((size[1], size[0]), np.uint8)
        pts = (d["glm"][q][60:68] if CUR.get("lips_part") == "inner" else np.concatenate([d["real_lm"][q][48:68], d["glm"][q][48:68]])).astype(np.float64); cv2.fillConvexPoly(g, cv2.convexHull((pts @ m[:, :2].T + m[:, 2]).astype(np.int32)), 255)
        k = max(1, int(round(grow * size[0] / 512))); g = cv2.GaussianBlur(cv2.dilate(g, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * k + 1,) * 2)), (0, 0), k / 2); out.append(cv2.resize(g, (hw[1] // 8, hw[0] // 8), interpolation=cv2.INTER_AREA).astype(np.float32) / 255)
    return torch.from_numpy(np.stack(out))[None, None]


_step = DDIMScheduler.step


def _step_inject(self, model_output, timestep, sample, *a, **k):
    if CUR.get("plan"): return types.SimpleNamespace(prev_sample=CUR["plan"].step(model_output, timestep, sample))   # P50: own pass plan
    r = _step(self, model_output, timestep, sample, *a, **k); J = CUR.get("inj")
    if J and int(timestep) == J["after"]:
        n = sample.shape[2]; w = slice(J["at"], J["at"] + n); J["at"] += n; assert J["z"][:, :, w].shape == r.prev_sample.shape; r.prev_sample = (J["m"][:, :, w] * J["z"][:, :, w] + (1 - J["m"][:, :, w]) * r.prev_sample).to(sample.dtype)
    return r


DDIMScheduler.step = _step_inject


_set_ts = DDIMScheduler.set_timesteps


def _set_ts_short(self, n, *a, **k):   # the pipeline reads the list right after this call, so the skipped passes are cut here
    _set_ts(self, n, *a, **k)
    if CUR.get("plan"): self.timesteps = torch.tensor(CUR["plan"].ts, device=self.timesteps.device, dtype=self.timesteps.dtype); print("PROFILE pass plan", CUR["plan"].solver, CUR["plan"].ts, flush=True)
    if CUR.get("init") and not CUR.get("lips_npz"): self.timesteps = self.timesteps[n - max(1, round(n * CUR["strength"])):]


DDIMScheduler.set_timesteps = _set_ts_short


LipsyncPipeline.prepare_latents = _lat_from_draft
_orig_fwd = UNet3DConditionModel.forward


def _fwd_block(self, sample, timestep, encoder_hidden_states=None, **k):
    if not CUR.get("shape_printed"):
        CUR["shape_printed"] = True
        print("PROFILE unet input shapes:", tuple(sample.shape), sample.dtype, "timestep", getattr(timestep, "shape", timestep), "audio", None if encoder_hidden_states is None else tuple(encoder_hidden_states.shape), "kwargs", list(k), flush=True)
    torch.cuda.synchronize(); _begin(); t = time.perf_counter()
    cw = CUR.get("cfg_win")
    if cw and sample.shape[0] == 2 and not cw[0] <= int(timestep) <= cw[1]:   # P49: outside this noise range only the branch that hears the sound is run and its answer is used for both, so guidance has no effect there and the pass costs half
        nh = encoder_hidden_states.shape[0] // 2; v = _orig_fwd(self, sample[1:], timestep, encoder_hidden_states=encoder_hidden_states[nh:], **k).sample; r = types.SimpleNamespace(sample=torch.cat([v, v])); T["cfg_skipped"] += 1
    elif CUR["seq_cfg"] and sample.shape[0] == 2:      # run the two guidance branches one after the other: half the activation memory
        nh = None if encoder_hidden_states is None else encoder_hidden_states.shape[0] // 2   # audio embeds are stacked as [2*frames, ...]
        one = lambda i: (_norm_key(i), _orig_fwd(self, sample[i:i + 1], timestep, encoder_hidden_states=None if nh is None else encoder_hidden_states[i * nh:(i + 1) * nh], **k).sample)[1]
        S = CUR.get("store"); q = None
        R = CUR.get("reuse")   # P93 (doc 104b): work out what the sound changes in the first pass only and use it again in the later ones. "measure": run everything, print how alike the two are
        if R and R != "measure" and CUR["block"][0] > 0:
            v = one(1); d = _reused(timestep, sample.shape[2], R).to(v.device, v.dtype); outs = [v - d, v]; T["cfg_skipped"] += 1
        elif S and CUR.get("block") and CUR["block"][0] == 0:   # first pass, no sound: only noise and footage go in, so the answer is the same in every video
            q = _u_key(S, CUR["block"][1], sample.shape[2], timestep); u = S.get(q)
            if u is None: u = one(0); S.put(q, u)
            else: T["stored_runs"] += 1
            u = u[:, :, :, -sample.shape[3]:]   # P86: a block without the forehead takes the same rows of the stored answer
            outs = [u.to(sample.device, sample.dtype), one(1) if CUR.get("first_dump") != "learn" else u.to(sample.device, sample.dtype)]
        else: outs = [one(0), one(1)]
        if R: _keep_or_measure(outs, timestep, sample.shape[2], R)
        r = types.SimpleNamespace(sample=torch.cat(outs))
    else:
        r = _orig_fwd(self, sample, timestep, encoder_hidden_states=encoder_hidden_states, **k)
    if CUR.get("g_early") and sample.shape[0] == 2 and int(timestep) > CUR["g_until"]:   # P39: follow the sound harder in the early passes only. The pipeline applies its fixed guidance g; scaling the difference by g_early / g gives g_early
        u, v = r.sample.chunk(2); r = types.SimpleNamespace(sample=torch.cat([u, u + (CUR["g_early"] / CUR["g"]) * (v - u)]))
    torch.cuda.synchronize(); T["unet"] += time.perf_counter() - t; T["unet_calls"] += 1; _end("unet")
    return r


_fwd_whole = _fwd_block


def _scale(t):   # the same change to the clean picture is a larger change to the predicted noise when there is less noise
    a = scheduler.alphas_cumprod.double(); f = lambda q: float((a[int(q)] / (1 - a[int(q)])) ** .5); return f(t) / f(CUR["t_first"])


def _reused(timestep, m, how): s = CUR["block"][1]; return CUR["dmap"][:, :, s:s + m] * (_scale(timestep) if how == "x0" else 1.0)


def _keep_or_measure(outs, timestep, m, how):
    j, s = CUR["block"]; d = (outs[1].float() - outs[0].float()).cpu()
    if j == 0:
        if CUR.get("dmap") is None or CUR["dmap"].shape[2] != CUR["n"]: CUR["dmap"] = torch.zeros(1, d.shape[1], CUR["n"], *d.shape[3:])
        CUR["dmap"][:, :, s:s + m] = d; CUR["t_first"] = int(timestep)
    elif how == "measure":
        a, b = CUR["dmap"][:, :, s:s + m, 24:60].double().flatten(), d[:, :, :, 24:60].double().flatten()   # the rows that are redrawn
        k = float(a @ b / (a @ a)); print(f"PROFILE reuse t {int(timestep)} match {float(a @ b / (a.norm() * b.norm())):.3f} size {float(b.norm() / a.norm()):.2f} best_scale {k:.2f} rule_scale {_scale(timestep):.2f} left_over {float((b - k * a).norm() / b.norm()):.2f}", flush=True)


def _u_key(S, s, m, timestep): fr = range(s, s + m); rm = CUR["ref_map"]; return f"{'nc' if CPU else 'n'}:{S.ids(fr, len(CUR['mats']))}|{[S.at + rm[min(x, len(rm) - 1)] for x in fr]}|{int(timestep)}"   # the same seed gives other starting noise on the processor than on the card: an answer from one, used on the other, draws rubbish over the mouth (30 December)


def _norm_key(i):   # P86: which averages belong to this run
    if CUR.get("norms"): CUR["norms"].key = (CUR["pass"], i)


class _First(Exception): pass


def _fwd_block(self, sample, timestep, encoder_hidden_states=None, **k):
    """P51: the repainted area is latent rows 24 to 60 of 64 and everything else is replaced by the real picture at the end.  So after the first `crop_after` passes only rows 16 to 63 are computed.
    For the rows left out, the answer is the noise that leads exactly to the real picture (input channels 5 to 8 hold it), so the picture coder still sees a proper forehead."""
    c = CUR.get("crop_after")
    if CUR.get("crop_fixed"):   # P86: some blocks whole, they give the averages for the others
        if CUR.get("norms") is None: import fixed_norm; CUR["norms"] = fixed_norm.Net(self)
        N = CUR["norms"]; N.mode = "learn" if CUR["whole"] else "fixed"
        try:
            if CUR["whole"]: return _fwd_whole(self, sample, timestep, encoder_hidden_states, **k)
            return _crop(self, sample, timestep, encoder_hidden_states, **k)
        finally: N.mode = "plain"
    if c is None or CUR["pass"] <= c: return _fwd_whole(self, sample, timestep, encoder_hidden_states, **k)
    return _crop(self, sample, timestep, encoder_hidden_states, **k)


def _crop(self, sample, timestep, encoder_hidden_states=None, **k):
    r = _fwd_whole(self, sample[:, :, :, 16:], timestep, encoder_hidden_states, **k).sample; a = float(scheduler.alphas_cumprod[int(timestep)]); top = (sample[:, :4, :, :16].float() - a ** .5 * sample[:, 5:9, :, :16].float()) / (1 - a) ** .5; T["cropped"] += 1
    return types.SimpleNamespace(sample=torch.cat([top.to(r.dtype), r], dim=3))


def windows(n, step, mode, size=16):
    """P41: which 16-frame blocks to run in pass number `step`, as (start, first kept, end kept).  Every block is full size.
    "fixed": borders never move (the stock layout).  "shift": borders move by 0, 8, 4, 12 frames from pass to pass (shifted windows), each frame is computed once per pass, or twice at the ends.
    "over": blocks overlap by half and are averaged with a triangular weight."""
    if n <= size: return [(0, 0, n)]
    if mode == "over": s = list(range(0, n - size, size // 2)) + [n - size]; return [(a, a, a + size) for a in s]
    off = (0, 8, 4, 12)[step % 4] if mode == "shift" else 0; e = sorted({0, n, *range(off, n, size)}); return [(min(max(b - size, 0) if a == 0 and b < size else a, n - size), a, b) for a, b in zip(e, e[1:])]


def _fwd(self, sample, timestep, encoder_hidden_states=None, **k):
    if not CUR.get("windows"): return _fwd_block(self, sample, timestep, encoder_hidden_states, **k)
    n = sample.shape[2]; j = CUR["pass"]; CUR["pass"] += 1; CUR["n"] = n; out = torch.zeros_like(sample[:, :4], dtype=torch.float32); wsum = torch.zeros(n, device=sample.device); nh = sample.shape[0]; e = encoder_hidden_states; e = e.reshape(nh, n, *e.shape[1:]); L = windows(n, j, CUR["windows"]); W_ = {len(L) // 2} if len(L) < 12 else {len(L) // 4, 3 * len(L) // 4}   # P86: these blocks are run whole and first
    if j == 0 and CUR.get("progress") and CUR.get("store"): CUR["store"].save()   # the footage is encoded by now: a restart need not do it again
    for i_, (s, a, b) in sorted(enumerate(L), key=lambda q: q[0] not in W_):
        m = min(16, n); CUR["whole"] = i_ in W_ or bool(j == 0 and CUR.get("store") and _u_key(CUR["store"], s, m, timestep) not in CUR["store"].d); CUR["block"] = (j, s); go = lambda: _fwd_block(self, sample[:, :, s:s + m], timestep, e[:, s:s + m].reshape(nh * m, *e.shape[2:]), **k).sample.float(); r = CUR["progress"].do(f"pass{j}_at{s}", go).to(sample.device) if CUR.get("progress") else go(); w = torch.zeros(m, device=sample.device)
        w[a - s:b - s] = 1 if CUR["windows"] != "over" else torch.minimum(torch.arange(1, m + 1), torch.arange(m, 0, -1)).to(w); out[:, :, s:s + m] += r * w[None, None, :, None, None]; wsum[s:s + m] += w
    if j < 4: print("PROFILE pass", j, "blocks", L, flush=True)
    if CUR.get("first_dump"):   # P83: only the first pass is wanted: what the sound changes in the network's answer, and the sound itself
        if CUR["first_dump"] == "learn": raise _First()   # only the store had to be filled (lips.py learn)
        q = out / wsum[None, None, :, None, None]; torch.save(dict(d=(q[1] - q[0]).half().cpu(), u=q[0].half().cpu(), e=e[1].half().cpu()), CUR["first_dump"]); raise _First()
    assert (wsum > 0).all(); return types.SimpleNamespace(sample=(out / wsum[None, None, :, None, None]).to(sample.dtype))


def _fwd_lie(self, sample, timestep, encoder_hidden_states=None, **k):
    """P44 ("lying sigma" / "detail daemon", known trick from image making): in the middle passes (100 <= t <= 900) the model is told the noise is (1 + lie) times what it is,
    with lie < 0, so each pass removes a little less and more texture survives.  Same number of passes, same cost."""
    d = CUR.get("lie"); t = float(timestep)
    if not d or not 100 <= t <= 900: return _fwd(self, sample, timestep, encoder_hidden_states, **k)
    ab = scheduler.alphas_cumprod.double().cpu(); sig = ((1 - ab) / ab).sqrt(); s0 = float(sig[int(t)]); s1 = s0 * (1 + d); t1 = float(np.interp(np.log(s1), np.log(sig.numpy()), np.arange(len(sig))))
    x = sample.clone(); x[:, :4] = (sample[:, :4].float() * ((1 + s0 ** 2) / (1 + s1 ** 2)) ** .5).to(sample.dtype); CUR["lied"] = CUR.get("lied", 0) + 1
    if CUR["lied"] in (1, 16): print("PROFILE lie", d, "t", int(t), "told", round(t1, 1), flush=True)
    r = _fwd(self, x, torch.tensor(t1, device=sample.device, dtype=torch.float32), encoder_hidden_states, **k); return types.SimpleNamespace(sample=(r.sample.float() * (1 + d)).to(sample.dtype))


UNet3DConditionModel.forward = _fwd_lie


# P41, long clips: with the whole clip handled at once, pictures stay in normal memory (half precision) and visit the graphics card 16 at a time
from latentsync.utils.image_processor import ImageProcessor
from einops import rearrange
_pm, _pil, _dec, _psp, _rst, _prep = LipsyncPipeline.prepare_mask_latents, LipsyncPipeline.prepare_image_latents, LipsyncPipeline.decode_latents, LipsyncPipeline.paste_surrounding_pixels_back, LipsyncPipeline.restore_video, ImageProcessor.prepare_masks_and_masked_images
_cut = lambda x, n=16: [x[q:q + n] for q in range(0, len(x), n)]


def _prep_half(self, images, *a, **k):
    if not CUR.get("windows"): return _prep(self, images, *a, **k)
    if LEAN() and len(images) > 16: return tuple(few_frames.Part(lambda q: _prep(self, q, *a, **k), images, w) for w in range(3))
    r = [[t.half().cpu() for t in _prep(self, c, *a, **k)] for c in _cut(images)]; return tuple(torch.cat(t) for t in zip(*r))


def _pm_cut(self, mask, masked, *a, **k):
    if not CUR.get("windows"): return _pm(self, mask, masked, *a, **k)
    S = CUR.get("store")
    if S:
        h, w = a[0], a[1]; dev, dt = a[3], a[2]; M = torch.cat([torch.nn.functional.interpolate(m.cuda().float(), size=(h // 8, w // 8)) for m in _cut(mask)]).to(dev, dt).permute(1, 0, 2, 3)[None]
        z = S.frames("m", S.ids(range(len(mask)), len(CUR["mats"])), lambda q: torch.cat([_pm(self, mask[c].cuda().float(), masked[c], *a, **k)[1][:1] for c in _cut(q)], dim=2)).to(dev, dt); return torch.cat([M] * 2), torch.cat([z] * 2)
    r = [_pm(self, m.cuda().float(), i, *a, **k) for m, i in zip(_cut(mask), _cut(masked))]; return tuple(torch.cat(t, dim=2) for t in zip(*r))


def _pil_once(self, *a, **k):   # P65: many frames share one reference frame (ref_map); each different one is encoded once
    m = CUR["ref_map"]; n = CUR["at"], len(a[0]); CUR["at"] += n[1]; idx = [m[min(q, len(m) - 1)] for q in range(n[0], n[0] + n[1])]; u = sorted(set(idx)); f = CUR["faces"]
    enc = lambda q: torch.cat([_ref_orig(self, self.image_processor.prepare_masks_and_masked_images(f[c], affine_transform=False)[0], *a[1:], **k) for c in _cut(q)], dim=2)
    if CUR.get("store"): z = CUR["store"].frames("r", [CUR["store"].at + q for q in u], lambda q: enc([u[i] for i in q])); z = torch.cat([z] * 2).to(a[1], a[2])
    else: z = enc(u)
    w = {v: i for i, v in enumerate(u)}; return z[:, :, [w[v] for v in idx]]


def _pil_cut(self, images, *a, **k):   # _ref_mapped counts frames itself, so handing it 16 at a time is safe
    if CUR.get("ref_once") and CUR.get("ref_map") and CUR.get("windows"): return _pil_once(self, images, *a, **k)
    return _pil(self, images, *a, **k) if not CUR.get("windows") else torch.cat([_pil(self, c, *a, **k) for c in _cut(images)], dim=2)


def _dec_cut(self, latents):
    if os.environ.get("LS_TINY"):   # a very small picture maker (TAESD, MIT) in place of the VAE's: LS_TINY=its folder.  It takes the drawing's numbers as they are
        if "tiny" not in CUR:
            from diffusers import AutoencoderTiny
            CUR["tiny"] = AutoencoderTiny.from_pretrained(os.environ["LS_TINY"], torch_dtype=self.vae.dtype).to(latents.device).eval(); print("PROFILE tiny picture maker", flush=True)
        n = latents.shape[2]; tiny = lambda i: CUR["tiny"].decode(rearrange(latents[:, :, i], "b c f h w -> (b f) c h w")).sample.float()
        pick = sorted({round(i * (n - 1) / 7) for i in range(8)}); box = (slice(None), slice(None), slice(230, 475), slice(86, 426))   # on its own it makes lips pinker (lip colour 6.5 off): 8 pictures are made both ways and the colour difference of this person in this light is taken out of all (1.2 off; doc 103)
        flat = lambda x: x[box].permute(0, 2, 3, 1).reshape(-1, 3).float().cpu()[::7]; X = torch.cat([flat(tiny([i])) for i in pick]); Y = torch.cat([flat(_dec(self, latents[:, :, i:i + 1])) for i in pick]); C = torch.linalg.lstsq(torch.cat([X, torch.ones(len(X), 1)], 1), Y).solution; print("PROFILE tiny picture maker, colour off before", round(float((X - Y).abs().mean() * 127.5), 2), "after", round(float((torch.cat([X, torch.ones(len(X), 1)], 1) @ C - Y).abs().mean() * 127.5), 2), flush=True)
        def one(i): x = tiny(i); k = C.to(x.device); return (torch.einsum("bchw,cd->bdhw", x, k[:3]) + k[3].view(1, 3, 1, 1)).clamp(-1, 1)
        if LEAN(): return few_frames.Pictures((one(list(range(q, min(q + 4, n)))).half().cpu() for q in range(0, n, 4)), n)
        out = [one(list(range(q, min(q + 4, n)))) for q in range(0, n, 4)]
        return torch.cat([d.half().cpu() for d in out]) if CUR.get("windows") else torch.cat(out).to(latents.dtype)
    if CUR.get("cut_decode") and CUR.get("windows"):   # P85b: only the pasted rows, with the decoder's averages kept fixed
        if "cutter" not in CUR: import fixed_norm; CUR["cutter"] = fixed_norm.Cut(self.vae.decoder)
        G = CUR.get("progress"); K = CUR["cutter"]
        def one(z):
            if not G or K.mode == "learn": return _dec(self, z)   # the averages are measured again, 8 frames
            G.n += 1; return G.do(f"picture{G.n}", lambda: _dec(self, z).half()).to(z.device)
        return few_frames.Pictures(K.pieces(one, latents), latents.shape[2]) if LEAN() else K(one, latents)
    return _dec(self, latents) if not CUR.get("windows") else torch.cat([_dec(self, latents[:, :, q:q + 16]).half().cpu() for q in range(0, latents.shape[2], 16)])


def _psp_cut(dec, pix, masks, device, dt):
    if isinstance(dec, few_frames.Pictures): return few_frames.blended(_psp, dec, pix, masks, device, dt)
    return _psp(dec, pix, masks, device, dt) if not CUR.get("windows") else torch.cat([_psp(d.to(device), v, m, device, dt).cpu() for d, v, m in zip(_cut(dec), _cut(pix), _cut(masks))])


class _Faces:   # one face at a time goes back to the graphics card
    def __init__(s, f): s.f = f
    def __len__(s): return len(s.f)
    def __iter__(s): return (q.cuda().float() for q in s.f)


LipsyncPipeline.prepare_mask_latents, LipsyncPipeline.prepare_image_latents, LipsyncPipeline.decode_latents, LipsyncPipeline.paste_surrounding_pixels_back = _pm_cut, _pil_cut, _dec_cut, staticmethod(_psp_cut)
LipsyncPipeline.restore_video = lambda self, faces, *a: _rst(self, _Faces(faces) if CUR.get("windows") else faces, *a); ImageProcessor.prepare_masks_and_masked_images = _prep_half


import inspect, gc
CFG_PATH = os.environ.get("LS_CONFIG", "configs/unet/stage2.yaml"); CKPT = os.environ.get("LS_CKPT", "checkpoints/latentsync_unet.pt")
config = OmegaConf.load(CFG_PATH)
from latentsync.utils.affine_transform import AlignRestore
from latentsync.utils.image_processor import load_fixed_mask
REGION = (1 - load_fixed_mask(config.data.resolution, config.data.mask_image_path)[0].numpy()).astype(np.float32)   # 1 = region the model regenerates
def lower_mask(orig, drop=.03):   # doc 103, the chin: hide 3 % more of the face bottom before drawing, so a wide-open filmed mouth does not leave a second chin edge.  What is pasted back stays `orig`.
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import tv_paths
    out = tv_paths.WORK + "small/mask_low3b.png"   # mask_low3.png (29 to 30 Dec) had a notch on each side at 60 % height, which left a white dot on each cheek
    if not os.path.exists(out):
        M = cv2.imread(orig, cv2.IMREAD_UNCHANGED); H = M.shape[0]; k = round(drop * H); low = np.roll(M, k, axis=0); low[:k] = M[:k]; y = (np.arange(H) > .6 * H).reshape((H,) + (1,) * (M.ndim - 1))
        os.makedirs(os.path.dirname(out), exist_ok=True); new = np.where(y, np.minimum(M, low), M)
        for r in range(int(.6 * H), H): new[r] = np.maximum(new[r], new[r - 1])   # going down, the hidden area may only get narrower: no notch where the shifted part begins
        cv2.imwrite(out, new.astype(M.dtype))
    return out
if os.environ.get("LS_MASK") or config.data.resolution == 512: config.data.mask_image_path = os.environ.get("LS_MASK") or lower_mask(config.data.mask_image_path)   # only tested on the 512 model
print("PROFILE hidden area:", config.data.mask_image_path)
_orig_restore = AlignRestore.restore_img; RAW = []   # generated faces before pasting, saved per run


def _restore_masked(self, input_img, face, affine_matrix):
    """Mask-limited paste-back (idea: keep original pixels outside the mouth region). The stock code pastes the WHOLE 256x256
    generated face crop back, which replaces eyes/forehead with a low-resolution copy. Here only the regenerated lower-face region is
    pasted, with a feathered edge; everything else stays the original full-resolution frame."""
    if not CUR["mask_paste"]: return _orig_restore(self, input_img, face, affine_matrix)
    if torch.is_tensor(affine_matrix): affine_matrix = affine_matrix.detach().float().cpu().numpy().reshape(2, 3)   # 1.6 code passes tensors
    if torch.is_tensor(face): face = ((face.detach().float() / 2 + 0.5).clamp(0, 1) * 255).permute(1, 2, 0).cpu().numpy()
    RAW.append((face.round().astype(np.uint8), np.array(affine_matrix, np.float64)))
    if CUR.get("faces_only"): return input_img[:2, :2]   # the product pastes the faces itself (lips.py paste): no second paste and no out.mp4 here
    h, w, _ = input_img.shape; h_up, w_up = int(h * self.upscale_factor), int(w * self.upscale_factor)
    up = cv2.resize(input_img, (w_up, h_up), interpolation=cv2.INTER_LANCZOS4)
    inv = cv2.invertAffineTransform(affine_matrix); inv *= self.upscale_factor
    if self.upscale_factor > 1: inv[:, 2] += 0.5 * self.upscale_factor
    inv_face = cv2.warpAffine(face, inv, (w_up, h_up), flags=cv2.INTER_LANCZOS4)
    m = cv2.warpAffine(cv2.resize(REGION, (face.shape[1], face.shape[0])), inv, (w_up, h_up))
    k = max(3, int((m.sum() ** 0.5) // 12) * 2 + 1)
    m = cv2.GaussianBlur(m, (k, k), 0)[:, :, None]
    return (m * inv_face + (1 - m) * up).clip(0, 255).astype(np.uint8)


AlignRestore.restore_img = _restore_masked
dtype = torch.float32 if CPU else torch.float16
t0 = time.perf_counter()
scheduler = DDIMScheduler.from_pretrained("configs")
whisper_path = "checkpoints/whisper/small.pt" if config.model.cross_attention_dim == 768 else "checkpoints/whisper/tiny.pt"
audio_encoder = Audio2Feature(model_path=whisper_path, device=DEV, num_frames=config.data.num_frames,
                              audio_feat_length=config.data.audio_feat_length)
vae = AutoencoderKL.from_pretrained(os.environ.get("LS_VAE", "stabilityai/sd-vae-ft-mse"), torch_dtype=dtype)   # LS_VAE: 16-bit copy from harness/product/shrink_vae.py, bit-identical
vae.config.scaling_factor = 0.18215; vae.config.shift_factor = 0
SMALL = os.environ.get("LS_SMALL", "")   # the 8-bit file written by harness/product/shrink_unet.py; then the 5 GB checkpoint is not read at all
if CPU: assert SMALL, "the processor path needs LS_SMALL"; unet = cpu_mode.unet(UNet3DConditionModel, OmegaConf.to_container(config.model), SMALL)
elif SMALL and few_frames.on():
    with torch.device("meta"): unet = UNet3DConditionModel.from_config(OmegaConf.to_container(config.model))   # shapes only: building it full size first took 6.4 GB of ordinary memory
    unet = unet.to(dtype=dtype).eval().requires_grad_(False)
else:
    unet, _ = UNet3DConditionModel.from_pretrained(OmegaConf.to_container(config.model), "" if SMALL else CKPT, device="cpu")
    unet = unet.to(dtype=dtype)


def _deq_pre(mod, inp):      # expand this layer's compressed weights just before it runs
    w = (mod._q.half() * mod._s).reshape(mod._q.shape[0], -1)
    if mod._pad: w = w[:, :-mod._pad]
    mod.weight.data = w.reshape(mod._wshape)


def _deq_post(mod, inp, out):  # and free them right after
    mod.weight.data = torch.empty(0, dtype=torch.float16, device=mod._q.device)


def quantize_unet(net, bits, group):
    """Weight-only quantization (idea: quantization). Weights live as int8 numbers + a scale per output channel (or per group of
    `group` inputs); the fp16 weights are rebuilt one layer at a time. bits=4 is SIMULATED (values limited to 4-bit range but still
    stored in int8, so real packed memory would be half of what is measured)."""
    qmax = 2 ** (bits - 1) - 1; n = 0
    for m in net.modules():
        if isinstance(m, (torch.nn.Linear, torch.nn.Conv2d, torch.nn.Conv3d)) and m.weight.numel() >= 4096:
            w = m.weight.data.float(); o = w.shape[0]; w2 = w.reshape(o, -1); g = group or w2.shape[1]
            pad = (-w2.shape[1]) % g
            if pad: w2 = torch.nn.functional.pad(w2, (0, pad))
            w3 = w2.reshape(o, -1, g); scale = w3.abs().amax(dim=2, keepdim=True).clamp_min(1e-8) / qmax
            m.register_buffer("_q", torch.round(w3 / scale).clamp(-qmax, qmax).to(torch.int8)); m.register_buffer("_s", scale.half())
            m._wshape, m._pad = w.shape, pad
            m.weight.data = torch.empty(0, dtype=torch.float16)
            m.register_forward_pre_hook(_deq_pre); m.register_forward_hook(_deq_post); n += 1
    return n


def load_small(net, path):
    """Fill the network from the 8-bit file: same buffers and hooks as quantize_unet(net, 8, 0), so the pictures must be identical."""
    d = torch.load(path, map_location="cpu", weights_only=True, mmap=few_frames.on()); mods = dict(net.named_modules()); own = net.state_dict(); n = 0; used = set(); empty = next(net.parameters()).is_meta; plain = {}
    for k, v in d.items():
        if k not in own: continue            # the official loader skips these as well (strict=False)
        used.add(k)
        if not isinstance(v, dict):
            if empty: plain[k] = v.to(own[k].dtype).clone()
            else: own[k].copy_(v)
            continue
        m = mods[k[:-len(".weight")]]; assert isinstance(m, (torch.nn.Linear, torch.nn.Conv2d, torch.nn.Conv3d)) and v["q"].shape == m.weight.shape, k
        o = v["q"].shape[0]; m.register_buffer("_q", v["q"].reshape(o, 1, -1)); m.register_buffer("_s", v["s"].reshape(o, 1, 1)); m._wshape, m._pad = v["q"].shape, 0
        m.weight = torch.nn.Parameter(torch.empty(0, dtype=torch.float16), requires_grad=False); m.register_forward_pre_hook(_deq_pre); m.register_forward_hook(_deq_post); n += 1
    if empty: torch.nn.Module.load_state_dict(net, plain, strict=False, assign=True); left = [k for k, t in list(net.named_parameters()) + list(net.named_buffers()) if t.is_meta]; assert not left, left[:5]
    assert set(own) == used and n == 522, ("small file does not fill the network", sorted(set(own) - used)[:5], n)
    print(f"PROFILE small file: {n} layers in 8-bit, {len(used)} of {len(own)} tensors filled, missing {sorted(set(own) - used)[:5]}", flush=True)


QB, QG = int(os.environ.get("LS_QUANT", "0")), int(os.environ.get("LS_QGROUP", "0"))
nparams = sum(p.numel() for p in unet.parameters())
assert not (QB and SMALL)
if SMALL and not CPU: load_small(unet, SMALL)
if SMALL and os.environ.get("LS_UNPACK"):   # P61: unpack the 8-bit file once on the graphics card instead of before every layer of every call; same numbers, about 1.1 GB more
    unet.to("cuda")
    for m in unet.modules():
        if hasattr(m, "_q"): _deq_pre(m, None); m._forward_pre_hooks.clear(); m._forward_hooks.clear(); del m._q, m._s
    print("PROFILE small file unpacked once", flush=True)
if QB: print(f"PROFILE quantized {quantize_unet(unet, QB, QG)} layers to {QB}-bit (group {QG or 'per-channel'})", flush=True)
_unet_kw = "unet" if "unet" in inspect.signature(LipsyncPipeline.__init__).parameters else "denoising_unet"   # 1.5 code vs 1.6 code
pipe = LipsyncPipeline(vae=vae, audio_encoder=audio_encoder, scheduler=scheduler, **{_unet_kw: unet}).to(DEV)
load_s = time.perf_counter() - t0
print(f"PROFILE model load {load_s:.1f}s, unet params {nparams/1e6:.0f}M ({nparams*2/2**30:.2f} GiB fp16), after load allocated {torch.cuda.memory_allocated()/2**20:.0f} MiB", flush=True)

prof = W / "runs" / "profile_v2.csv"
if os.environ.get("LS_CAP_GB"): torch.cuda.set_per_process_memory_fraction(min(1.0, float(os.environ["LS_CAP_GB"]) * 2 ** 30 / torch.cuda.get_device_properties(0).total_memory)); print("PROFILE memory cap", os.environ["LS_CAP_GB"], "GB", flush=True)   # pretend to be a smaller card: asking for more fails
t1 = time.time()   # LS_WAIT = seconds: started early, while the voice is still being made; the job file comes later (written under another name and renamed, so it is never half there)
while not os.path.exists(sys.argv[1]) and time.time() - t1 < float(os.environ.get("LS_WAIT", 0)): time.sleep(.1)
if os.environ.get("LS_WAIT"): print(f"PROFILE waited {time.time() - t1:.0f} s for the job", flush=True)
cfgs = json.load(open(sys.argv[1]))
for c in cfgs:
    if os.environ.get("LS_STOP_AT") and cfgs.index(c) % 2 == 0 and time.strftime("%H:%M") >= os.environ["LS_STOP_AT"]: print("PROFILE stopped at the time limit before", c["name"], flush=True); break   # jobs come in pairs: never start half a pair
    if c.get("skip_done") and (W / "runs" / c["name"] / "raw.npz").exists(): print("PROFILE skip", c["name"], flush=True); continue   # finished earlier
    name = c["name"]; m = re.search(r"_(s\d\d_(?:en|es))$", name)
    out_dir = W / "runs" / name; out_dir.mkdir(parents=True, exist_ok=True)
    json.dump({**c, "env": {k: v for k, v in os.environ.items() if k.startswith("LS_")}}, open(out_dir / "run.json", "w"))   # every setting of this run
    CUR["reuse"], CUR["dmap"] = c.get("reuse"), None; CUR["seq_cfg"] = bool(c.get("seq_cfg")); CUR["cache_face"] = bool(c.get("cache_face")); CUR["half"] = bool(c.get("half")); CUR["mask_paste"] = bool(c.get("mask_paste")); CUR["hq"] = bool(c.get("hq_encode")); CUR["ref_map"] = c.get("ref_map"); CUR["faces_only"], CUR["ref_once"] = c.get("faces_only"), c.get("ref_once"); CUR["init"], CUR["strength"] = c.get("init"), c.get("strength", 1.0); CUR["lips_npz"], CUR["lips_grow"], CUR["inj"] = c.get("lips_npz"), c.get("lips_grow", 12), None; CUR["lips_part"] = c.get("lips_part"); CUR["windows"], CUR["pass"] = c.get("windows"), 0; CUR["lie"], CUR["lied"] = c.get("lie"), 0; CUR["cfg_win"] = c.get("cfg_win"); CUR["crop_after"] = c.get("crop_after"); CUR["block"] = None; CUR["first_dump"] = c.get("first_dump"); CUR["cut_decode"] = c.get("cut_decode"); CUR["crop_fixed"] = c.get("crop_fixed"); CUR.get("norms") and CUR["norms"].clear(); CUR["store"] = Store(c["store"], c.get("store_at", 0), c.get("store_key", "")) if c.get("store") else None; assert not c.get("store") or (c.get("windows") and c.get("ref_once") and c.get("ref_map") and c.get("seq_cfg")), "store needs windows, ref_once, ref_map, seq_cfg"; assert c.get("crop_after") is None or c.get("windows"), "crop_after counts passes, which needs windows"; CUR["plan"] = Plan(c["plan"]["ts"], c["plan"]["solver"], scheduler.alphas_cumprod.cpu().numpy(), c["plan"].get("end")) if c.get("plan") else None; CUR["g_early"], CUR["g_until"], CUR["g"] = c.get("g_early"), c.get("g_until", 501), c.get("guidance", 1.5)   # "inner": only the drawn mouth opening, not the lip outline
    (pipe.enable_vae_slicing if c.get("vae_slicing") else pipe.disable_vae_slicing)()
    gc.collect(); torch.cuda.synchronize(); torch.cuda.empty_cache()   # drop the previous run's leftovers before measuring peak
    T.clear(); PK.clear(); RAW.clear(); RUN["peak"] = 0.0; set_seed(c.get("seed", 1247)); torch.cuda.reset_peak_memory_stats(); start_alloc = torch.cuda.memory_allocated() / 2 ** 20
    t = time.perf_counter(); CUR["film"] = c.get("video") or name
    call_kw = dict(video_path=c.get("video") or str(W / "testset" / "face.mp4"), audio_path=c.get("audio") or str(W / "testset" / "audio" / (m.group(1) + ".wav")),
                   video_out_path=str(out_dir / "out.mp4"), video_mask_path=str(out_dir / "mask.mp4"), num_frames=10 ** 6 if c.get("windows") else c.get("frames", 16),   # P41: whole clip at once, _fwd cuts the blocks
                   video_fps=12.5 if c.get("half") else 25, num_inference_steps=c.get("steps", 20), guidance_scale=c.get("guidance", 1.5),
                   weight_dtype=dtype, width=config.data.resolution, height=config.data.resolution, mask_image_path=config.data.mask_image_path)
    ok_args = inspect.signature(pipe.__call__).parameters
    import progress; CUR["progress"] = progress.Progress(out_dir, {k: v for k, v in c.items() if k != "skip_done"}, f"{config.data.mask_image_path}{' processor' if CPU else ''}") if progress.wanted() and c.get("windows") and not c.get("first_dump") and not c.get("reuse") else None
    try:
        pipe(**{k: v for k, v in call_kw.items() if k in ok_args})
        torch.cuda.synchronize()
        if CUR["store"]: CUR["store"].save()
        if RAW: sizes = np.array([r[0].shape[:2] for r in RAW]); (np.savez if c.get("fast_save") else np.savez_compressed)(out_dir / "raw.npz", faces=few_frames.stacked(RAW), mats=np.stack([r[1] for r in RAW]), sizes=sizes)
        if CUR["progress"]: print("PROFILE saved parts used", CUR["progress"].used, "made", CUR["progress"].made, flush=True); CUR["progress"].clear()
    except _First:
        if CUR["store"]: CUR["store"].save()
        print(f"PROFILE {name} first pass kept, {time.perf_counter() - t:.0f} s", flush=True); gc.collect(); torch.cuda.empty_cache(); continue
    except Exception as e:     # record the failure (and how far it got) instead of losing the queue
        pk = torch.cuda.max_memory_allocated() / 2 ** 20
        import traceback; traceback.print_exc()
        print(f"PROFILE {name} FAILED ({type(e).__name__}) after {time.perf_counter() - t:.1f}s peak_alloc={pk:.0f}MiB total_gpu={torch.cuda.get_device_properties(0).total_memory / 2 ** 20:.0f}MiB", flush=True)
        with open(W / "runs" / "oom.csv", "a") as f: f.write(f"{name},{round(time.perf_counter() - t)},{round(pk)}\n")
        gc.collect(); torch.cuda.empty_cache(); continue
    if c.get("half"):      # interpolate 12.5 -> 25 fps on CPU (counted in the cost); mode "blend" (cheap) or "mci" (motion compensated)
        raw = out_dir / "out.mp4"; h = out_dir / "out_12p5.mp4"; raw.replace(h); ti = time.perf_counter()
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(h), "-vf", f"minterpolate=fps=25:mi_mode={c.get('interp', 'blend')}",
                        "-c:v", "libx264", "-crf", "18", "-c:a", "copy", str(raw)])
        T["interp"] += time.perf_counter() - ti
    wall = time.perf_counter() - t
    alloc = max(RUN["peak"], torch.cuda.max_memory_allocated() / 2 ** 20); res = torch.cuda.max_memory_reserved() / 2 ** 20
    parts = {k: round(v, 1) for k, v in T.items()}
    other = wall - sum(v for k, v in T.items() if k not in ("unet_calls", "stored_runs", "cfg_skipped", "cropped"))
    mode = "lsx:" + ";".join(f"{k}={c[k]}" for k in ("steps", "guidance", "seq_cfg", "vae_slicing", "frames", "cache_face", "half", "interp", "mask_paste", "hq_encode") if k in c)
    with open(W / "runs" / "results.csv", "a") as f: f.write(f"{name},{mode},0,{round(wall)},{round(res)}\n")
    new = not prof.exists()
    with open(prof, "a", newline="") as f:
        w = csv.writer(f)
        if new: w.writerow(["name", "config", "wall_s", "peak_alloc_mib", "peak_reserved_mib", "unet_s", "unet_calls", "face_align_s", "audio_feat_s",
                            "vae_enc_s", "vae_decode_s", "paste_back_s", "other_s", "pk_unet", "pk_vae_enc", "pk_vae_dec", "pk_face", "pk_paste"])
        w.writerow([name, mode, round(wall, 1), round(alloc), round(res), parts.get("unet", 0), int(T["unet_calls"]), parts.get("face_align", 0),
                    parts.get("audio_feat", 0), round(T["vae_enc_mask"] + T["vae_enc_ref"], 1), parts.get("vae_decode", 0), parts.get("paste_back", 0), round(other, 1),
                    round(PK["unet"]), round(max(PK["vae_enc_mask"], PK["vae_enc_ref"])), round(PK["vae_decode"]), round(PK["face_align"]), round(PK["paste_back"])])
    print(f"PROFILE {name} start_alloc={start_alloc:.0f}MiB wall={wall:.1f}s alloc={alloc:.0f}MiB reserved={res:.0f}MiB {parts} other={other:.1f}", flush=True)
