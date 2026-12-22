"""Fast dubbing with the winning recipe (tight_batch_v2 arm "s7"): MuseTalk 1.5 mouth pasted with a tight mask (margin 7) onto the real frame,
plus the jaw warp with the upper lip held still and the constant part of the movement removed. Full-size output.

Run from the MuseTalk folder in the musetalk env (model paths are relative):
  python dub_fast.py VIDEO.mp4 AUDIO.wav OUT.mp4
  python dub_fast.py VIDEO.mp4 --jobs JOBS.tsv        (columns: wav, out[, seconds]; models stay loaded = "warm server")

Once per person (cached): face boxes, real full-frame landmarks, VAE latents, real-crop landmarks, warp blend weights.
Per script: audio features -> UNet + VAE decode -> landmarks on the generated face (batched) -> warp + paste (thread pool) -> one video encode with audio.
The warp needs the mean jaw movement over the whole clip, so warp/paste can only start after all generated landmarks exist (kept, to match the reference).
--lm flip (default) gives the reference landmarks; --lm noflip skips DWPose's mirrored second pass, a little faster but a small change
of the picture (measured: docs/research/34-fast-pipeline.md)."""
import os, sys, time, json, csv, atexit, hashlib, argparse, subprocess, threading, collections
from concurrent.futures import ThreadPoolExecutor
T_PROCESS = time.perf_counter()
import cv2, numpy as np, torch

J = list(range(4, 13)) + [55, 56, 57, 58, 59]          # jaw and lower-lip points moved by the warp (68-point layout)
DWPOSE_CFG = "./musetalk/utils/dwpose/rtmpose-l_8xb32-270e_coco-ubody-wholebody-384x288.py"
DWPOSE_CKPT = "./models/dwpose/dw-ll_ucoco_384.pth"
FF = os.path.join(os.path.dirname(sys.executable), "Library", "bin", "ffmpeg.exe")
ENCODERS = {   # video part of the single ffmpeg encode
    "x264": ["-c:v", "libx264", "-preset", "medium", "-crf", "18"],
    "x264fast": ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18"],
    "nvenc": ["-c:v", "h264_nvenc", "-preset", "p4", "-rc", "vbr", "-cq", "19", "-b:v", "0"],
}
HOT, COOL = 87, 80


class Timer:
    """Adds up wall time per stage (thread safe; stages that run in worker threads add up to more than the wall time)."""
    def __init__(self):
        self.t = collections.OrderedDict(); self.lock = threading.Lock()

    def add(self, name, seconds):
        with self.lock:
            self.t[name] = self.t.get(name, 0.0) + seconds

    def __call__(self, name, sync=False):
        timer = self

        class Ctx:
            def __enter__(s):
                s.t0 = time.perf_counter()

            def __exit__(s, *exc):
                if sync:
                    torch.cuda.synchronize()
                timer.add(name, time.perf_counter() - s.t0)
        return Ctx()


class GpuMonitor:
    """One nvidia-smi process sampling once a second: temperature, clock, memory. The GPU loop waits while the card is too hot."""
    def __init__(self):
        self.samples = []; self.hot = False
        self.p = subprocess.Popen(["nvidia-smi", "--query-gpu=temperature.gpu,clocks.sm,memory.used", "--format=csv,noheader,nounits", "-l", "1"],
                                  stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
        atexit.register(self.close)   # otherwise nvidia-smi keeps running after the script ends
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self):
        for line in self.p.stdout:
            try:
                t, clk, mem = [int(x) for x in line.split(",")]
            except ValueError:
                continue
            self.samples.append((time.perf_counter(), t, clk, mem))
            if t >= HOT:
                self.hot = True
            elif t <= COOL:
                self.hot = False

    def wait_if_hot(self):
        if self.hot:
            print(f"[dub_fast] GPU at {HOT} C or more: waiting until {COOL} C", flush=True)
            while self.hot:
                time.sleep(5)

    def summary(self, since):
        s = [x for x in self.samples if x[0] >= since] or self.samples[-1:]
        if not s:
            return {}
        a = np.array([x[1:] for x in s])
        return {"temp_C": [int(a[:, 0].min()), int(a[:, 0].max())], "sm_clock_MHz": [int(a[:, 1].min()), int(np.median(a[:, 1])), int(a[:, 1].max())],
                "gpu_mem_used_MB_max": int(a[:, 2].max()), "samples": len(a)}

    def close(self):
        self.p.kill()


class Landmarker:
    """DWPose (the same network and pre/post-processing as mmpose inference_topdown), batched.
    Modes: flip (mirrored second pass, as the reference), noflip, and fp16 variants of both."""
    def __init__(self, dev):
        from mmpose.apis import init_model
        from mmpose.structures.bbox import get_warp_matrix
        from mmpose.models.utils.tta import flip_vectors
        self.model = init_model(DWPOSE_CFG, DWPOSE_CKPT, device=dev).eval(); self.dev = dev
        self.get_warp_matrix, self.flip_vectors = get_warp_matrix, flip_vectors
        self.flip_indices = self.model.dataset_meta["flip_indices"]; self.pool = ThreadPoolExecutor(4)
        self.mean = torch.tensor([123.675, 116.28, 103.53], device=dev).view(1, 3, 1, 1)
        self.std = torch.tensor([58.395, 57.12, 57.375], device=dev).view(1, 3, 1, 1)
        self.net = lambda x: self.model.head.forward(self.model.extract_feat(x))

    def trace(self):
        """Replace the Python forward by a traced graph (fewer Python round trips per layer)."""
        class Net(torch.nn.Module):
            def __init__(s, m):
                super().__init__(); s.backbone, s.head = m.backbone, m.head

            def forward(s, x):
                return s.head.forward(s.backbone(x))
        assert not self.model.with_neck
        with torch.no_grad():
            self.net = torch.jit.trace(Net(self.model).eval(), torch.zeros((2, 3, 384, 288), device=self.dev), check_trace=False)

    def __call__(self, imgs, mode="flip", batch=8):
        """imgs: list of BGR uint8 images -> array (N, 133, 2) in each image's own coordinates."""
        out = []
        for i in range(0, len(imgs), batch):
            part = imgs[i:i + batch]; warped, centers, scales = [], [], []

            def prepare(im):
                h, w = im.shape[:2]
                center = np.array([w * 0.5, h * 0.5], np.float32); sw, sh = np.array([w, h], np.float32) * np.float32(1.25); ar = 288 / 384
                scale = np.array([sw, sw / ar] if sw > sh * ar else [sh * ar, sh], np.float32)
                return cv2.warpAffine(im, self.get_warp_matrix(center, scale, 0, output_size=(288, 384)), (288, 384), flags=cv2.INTER_LINEAR), center, scale
            for wi, c, sc in (self.pool.map(prepare, part) if part[0].shape[1] > 512 else map(prepare, part)):
                warped.append(wi); centers.append(c); scales.append(sc)
            with torch.no_grad():
                x = torch.from_numpy(np.stack(warped)).to(self.dev).permute(0, 3, 1, 2).flip(1).float()
                x = (x - self.mean) / self.std
                flip = not mode.startswith("noflip")
                with torch.autocast("cuda", enabled=mode.endswith("16")):
                    px, py = self.net(torch.cat([x, x.flip(-1)]) if flip else x)   # one launch for both passes
                    if flip:
                        k = len(part); fx, fy = self.flip_vectors(px[k:], py[k:], flip_indices=self.flip_indices)
                        px, py = (px[:k] + fx) * 0.5, (py[:k] + fy) * 0.5
                vx, ix = px.float().max(-1); vy, iy = py.float().max(-1)
                locs = torch.stack([ix, iy], -1).float(); locs[torch.minimum(vx, vy) <= 0] = -1
                locs = (locs / 2.0).cpu().numpy()
            for k in range(len(part)):
                out.append(locs[k] / np.array((288, 384)) * scales[k] + centers[k] - 0.5 * scales[k])
        return np.stack(out)


def full_boxes(coords, H):
    return [(c[0], c[1], c[2], min(c[3] + 10, H)) for c in coords]


def crop256(frame, box):
    x1, y1, x2, y2 = box
    return cv2.resize(frame[y1:y2, x1:x2], (256, 256), interpolation=cv2.INTER_LANCZOS4)


def to_frame(pts, box):
    """68 face points of a 256-px crop -> full-frame coordinates (as gen_lm in tight_batch_v2)."""
    x1, y1, x2, y2 = box
    return pts * np.array([(x2 - x1) / 256.0, (y2 - y1) / 256.0]) + np.array([x1, y1])


def warp_prep(rlm, s, H, W):
    """Everything in jaw_warp (pinned version) that depends only on the footage: fixed points, region, blend weight."""
    rl = rlm.astype(np.float64)
    anchors = np.concatenate([rl[[0, 1, 2, 14, 15, 16]], rl[27:36], rl[36:48], rl[[6, 8, 10]] + np.array([0, 70 * s]), rl[[2, 14]] + np.array([0, 90 * s]), rl[48:55]])
    x1, y1 = np.maximum((rl[J].min(0) - 60 * s).astype(int), 0); x2, y2 = np.minimum((rl[J].max(0) + 60 * s).astype(int), [W - 1, H - 1])
    e = int(20 * s) + 1; w = np.zeros((y2 - y1 + 2 * e, x2 - x1 + 2 * e), np.float32)
    w[0 if y1 <= 0 else 2 * e: w.shape[0] if y2 >= H - 1 else -2 * e, 0 if x1 <= 0 else 2 * e: w.shape[1] if x2 >= W - 1 else -2 * e] = 1
    w = cv2.GaussianBlur(w, (0, 0), e / 2.0)[e:-e, e:-e]
    face = np.zeros((y2 - y1, x2 - x1), np.float32); cv2.fillConvexPoly(face, cv2.convexHull((rl[list(range(0, 17)) + [27, 31, 35]] - [x1, y1]).astype(np.int32)), 1.0)
    face = cv2.GaussianBlur(cv2.dilate(face, np.ones((int(30 * s) | 1,) * 2, np.uint8)), (0, 0), 8 * s)
    return (int(x1), int(y1), int(x2), int(y2)), rl[J], anchors, w * face


def warp_fields(dys, rlJs, anchors, rois, scales, dev, chunk=16):
    """The thin-plate part of jaw_warp for many frames at once, on the GPU in float64 (numpy took ~45 ms per frame here).
    Only the vertical field: in arm s7 the horizontal displacement is exactly 0. Returns one float32 array per frame on the 4-px grid."""
    def U(r2):
        return 0.5 * r2 * torch.log(r2 + 1e-9)
    d = dict(device=dev, dtype=torch.float64); out = []
    for c in range(0, len(dys), chunk):
        dy = torch.tensor(np.stack(dys[c:c + chunk]), **d); n = len(dy)
        sc = 100.0 * torch.tensor(scales[c:c + chunk], **d)
        moved = torch.tensor(np.stack(rlJs[c:c + chunk]), **d); moved[:, :, 1] -= dy
        Q = torch.cat([moved, torch.tensor(np.stack(anchors[c:c + chunk]), **d)], 1) / sc[:, None, None]; m = Q.shape[1]
        M = torch.zeros((n, m + 3, m + 3), **d)
        M[:, :m, :m] = U(((Q[:, :, None] - Q[:, None]) ** 2).sum(-1)) + 1e-2 * torch.eye(m, **d)
        A = torch.cat([torch.ones((n, m, 1), **d), Q], 2); M[:, :m, m:] = A; M[:, m:, :m] = A.transpose(1, 2)
        V = torch.zeros((n, m + 3, 1), **d); V[:, :len(J), 0] = dy
        coef = torch.linalg.solve(M, V)[:, :, 0]
        sizes = [((r[2] - r[0] + 3) // 4, (r[3] - r[1] + 3) // 4) for r in rois[c:c + chunk]]
        nx, ny = max(z[0] for z in sizes), max(z[1] for z in sizes)
        origin = torch.tensor([[r[0], r[1]] for r in rois[c:c + chunk]], **d)
        gx = (origin[:, 0:1] + 4 * torch.arange(nx, **d)) / sc[:, None]; gy = (origin[:, 1:2] + 4 * torch.arange(ny, **d)) / sc[:, None]
        r2 = (gx[:, None, :, None] - Q[:, None, None, :, 0]) ** 2 + (gy[:, :, None, None] - Q[:, None, None, :, 1]) ** 2
        F = torch.bmm(U(r2).reshape(n, ny * nx, m), coef[:, :m, None]).reshape(n, ny, nx)
        F = F + coef[:, m, None, None] + gx[:, None, :] * coef[:, m + 1, None, None] + gy[:, :, None] * coef[:, m + 2, None, None]
        F = F.float().cpu().numpy()
        out.extend(F[i, :sizes[i][1], :sizes[i][0]].copy() for i in range(n))
    return out


def warp_apply(out, roi, F, w):
    """Second half of jaw_warp, in place on `out` (which must hold the source frame). Pixels that move less than
    1/70 px come out identical in cv2.remap (1/32-px steps), so only the rectangle that really moves is resampled."""
    x1, y1, x2, y2 = roi
    F = cv2.resize(F, (x2 - x1, y2 - y1), interpolation=cv2.INTER_LINEAR) * w
    moving = (np.abs(F) > 1.0 / 70).astype(np.uint8)
    bx, by, bw, bh = cv2.boundingRect(moving)
    if bw == 0:
        return
    F = F[by:by + bh, bx:bx + bw]; x1 += bx; y1 += by
    xx = np.broadcast_to(np.arange(x1, x1 + bw, dtype=np.float32), F.shape).copy()
    yy = F + np.arange(y1, y1 + bh, dtype=np.float32)[:, None]
    out[y1:y1 + bh, x1:x1 + bw] = cv2.remap(out, xx, yy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)   # remap builds a new array before it is written back


def paste(out, res, box, rlm, glm, margin=7):
    """Same maths as tight() in tight_batch_v2 (after the warp), in place on `out`."""
    def hull(lm, shape, grow):
        m = np.zeros(shape[:2], np.float32); cv2.fillConvexPoly(m, cv2.convexHull(lm.astype(np.int32)), 1.0); return cv2.dilate(m, np.ones((grow, grow), np.uint8))
    x1, y1, x2, y2 = box; bw, bh = x2 - x1, y2 - y1; s = bw / 256.0
    g = cv2.resize(res, (bw, bh))
    shp = out.shape; grow = max(3, int(margin * s) | 1); k = max(3, int(31 * s) | 1); k2 = max(3, int(13 * s) | 1)
    pts = np.concatenate([glm, rlm[48:68]]); pad = grow + k + int(2.5 * s * 5) + 12
    RX1 = max(0, int(pts[:, 0].min()) - pad); RY1 = max(0, int(pts[:, 1].min()) - pad); RX2 = min(shp[1], int(pts[:, 0].max()) + pad); RY2 = min(shp[0], int(pts[:, 1].max()) + pad)
    sh = np.array([RX1, RY1]); rshape = (RY2 - RY1, RX2 - RX1, 3)
    hm = np.maximum(hull(glm - sh, rshape, grow), hull(rlm[48:68] - sh, rshape, grow))
    core = (hm > .5).astype(np.uint8)
    wide = cv2.dilate(core, np.ones((k, k), np.uint8)); ring = wide - cv2.dilate(core, np.ones((k2, k2), np.uint8))
    m = cv2.GaussianBlur(hm, (0, 0), 2.5 * s)
    bx, by, ww, hh = cv2.boundingRect(wide | (m > 0).astype(np.uint8))   # outside it the frame is unchanged
    wx1, wy1 = RX1 + bx, RY1 + by; wx2, wy2 = wx1 + ww, wy1 + hh
    full = out[wy1:wy2, wx1:wx2].astype(np.float32); gf = full.copy()
    X1, Y1, X2, Y2 = max(wx1, x1), max(wy1, y1), min(wx2, x2), min(wy2, y2)
    gf[Y1 - wy1:Y2 - wy1, X1 - wx1:X2 - wx1] = g[Y1 - y1:Y2 - y1, X1 - x1:X2 - x1]
    ring = ring[by:by + hh, bx:bx + ww] > 0
    if ring.sum() > 50:
        gf += np.clip(full[ring].mean(0) - gf[ring].mean(0), -25, 25)
    m = m[by:by + hh, bx:bx + ww][..., None]
    gf *= m; full *= 1 - m; gf += full
    out[wy1:wy2, wx1:wx2] = np.clip(gf, 0, 255, out=gf)


class FrameReader:
    """Decodes the source video in a background thread; get(i) waits for frame i."""
    def __init__(self, path, count=None):
        self.path, self.count = path, count; self.frames = []; self.done = False; self.cv = threading.Condition()
        self.thread = threading.Thread(target=self._run, daemon=True); self.thread.start()

    def _run(self):
        cap = cv2.VideoCapture(self.path)
        while self.count is None or len(self.frames) < self.count:
            ok, fr = cap.read()
            if not ok:
                break
            with self.cv:
                self.frames.append(fr); self.cv.notify_all()
        cap.release()
        with self.cv:
            self.done = True; self.cv.notify_all()

    def get(self, i):
        with self.cv:
            self.cv.wait_for(lambda: i < len(self.frames) or self.done)
        return self.frames[i]

    def all(self):
        self.thread.join(); return self.frames


class Dubber:
    def __init__(self, cache_dir="C:/Users/anaim/ai-video-work/dub_cache", lm_mode="flip", encoder="nvenc", workers=6, batch=8, unet_batch=16, jit=False, vae_mode="full"):
        self.cache_dir, self.lm_mode, self.encoder, self.workers, self.batch = cache_dir, lm_mode, encoder, workers, batch
        self.unet_batch = unet_batch; self.vae_mode = vae_mode; self.cropper = None
        os.makedirs(cache_dir, exist_ok=True)
        self.load_times = Timer(); self.people = {}; self.mon = GpuMonitor()
        with self.load_times("import_libraries"):
            sys.path.insert(0, os.getcwd())
            from transformers import WhisperModel
            from musetalk.utils.utils import load_all_model, get_video_fps
            from musetalk.utils.audio_processor import AudioProcessor
        self.get_video_fps = get_video_fps
        self.dev = dev = torch.device("cuda:0")
        with self.load_times("load_unet_vae", sync=True):
            vae, unet, pe = load_all_model("./models/musetalkV15/unet.pth", "sd-vae", "./models/musetalkV15/musetalk.json", dev)
            self.pe = pe.half().to(dev); vae.vae = vae.vae.half().to(dev); unet.model = unet.model.half().to(dev)
            self.vae, self.unet = vae, unet; self.ts = torch.tensor([0], device=dev)
        with self.load_times("load_whisper", sync=True):
            self.apr = AudioProcessor(feature_extractor_path="./models/whisper"); self.wdt = unet.model.dtype
            self.whisper = WhisperModel.from_pretrained("./models/whisper").to(device=dev, dtype=self.wdt).eval()
        with self.load_times("load_dwpose", sync=True):
            self.lm = Landmarker(dev)
        self.unet_fn = lambda x, a: self.unet.model(x, self.ts, encoder_hidden_states=a).sample
        self.vae_fn = lambda z: self.vae.vae.decode(z).sample
        if vae_mode == "crop":   # doc 36: decode only the rows below the mask, with GroupNorm averages taken from full decodes of the same clip
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "speed"))
            from crop_decode import CropDecoder
            self.cropper = CropDecoder(self.vae.vae, 28)
        if jit:
            with self.load_times("jit_trace", sync=True):
                self._trace()
        torch.cuda.empty_cache()   # hand back the space of the fp32 weights; on 8 GB a full card spills to system RAM and crawls

    def _trace(self):
        """Traced UNet, VAE decoder and landmark network: the same operations without the Python layer-by-layer walk."""
        import warnings
        torch._C._jit_set_nvfuser_enabled(False); torch._C._jit_set_texpr_fuser_enabled(False)   # no kernel fusion: compiling it took minutes on this CPU

        class UNetOnly(torch.nn.Module):
            def __init__(s, m):
                super().__init__(); s.m = m

            def forward(s, x, t, a):
                return s.m(x, t, encoder_hidden_states=a, return_dict=False)[0]

        class Decoder(torch.nn.Module):
            def __init__(s, v):
                super().__init__(); s.v = v

            def forward(s, z):
                return s.v.decode(z, return_dict=False)[0]
        with torch.no_grad(), warnings.catch_warnings():
            warnings.simplefilter("ignore")
            # traced with tiny batches (tracing keeps every intermediate alive: at full batch an 8 GB card overflows); the graphs take any batch size
            x = torch.zeros((2, 8, 32, 32), device=self.dev, dtype=self.wdt); au = torch.zeros((2, 50, 384), device=self.dev, dtype=self.wdt)
            tu = torch.jit.trace(UNetOnly(self.unet.model).eval(), (x, self.ts, au), check_trace=False); torch.cuda.empty_cache()
            tv = torch.jit.trace(Decoder(self.vae.vae).eval(), (torch.zeros((1, 4, 32, 32), device=self.dev, dtype=self.vae.vae.dtype),), check_trace=False); torch.cuda.empty_cache()
            self.lm.trace(); torch.cuda.empty_cache()
            self.unet_fn = lambda x_, a_: tu(x_, self.ts, a_)
            if self.cropper is None: self.vae_fn = tv
            x = torch.zeros((self.unet_batch, 8, 32, 32), device=self.dev, dtype=self.wdt); au = torch.zeros((self.unet_batch, 50, 384), device=self.dev, dtype=self.wdt)
            for _ in range(2):   # the first two calls of a traced graph are its profiling and optimising runs
                self.unet_fn(x, au); self.vae_fn(torch.zeros((self.batch, 4, 32, 32), device=self.dev, dtype=self.vae.vae.dtype))
                self.lm([np.zeros((256, 256, 3), np.uint8)] * self.batch)

    # ---------------------------------------------------------------- once per person
    def key(self, video):
        st = os.stat(video)
        return hashlib.md5(f"{os.path.abspath(video)}|{st.st_size}|{int(st.st_mtime)}".encode()).hexdigest()[:12]

    def person(self, video, timer, ref_cache=None):
        key = self.key(video); mem = (key, self.lm_mode, bool(ref_cache))
        if mem in self.people:
            timer.add("person_cache_load", 0.0); return self.people[mem], None
        base = os.path.join(self.cache_dir, key + ("_ref" if ref_cache else ""))
        pt, r68_path, warp_npz, warp_w = base + "_person.pt", base + f"_r68_{self.lm_mode}.npy", base + "_warp.npz", base + "_warp_w.npy"
        reader = None
        if not os.path.exists(pt):
            with timer("enrol_decode_frames"):
                reader = FrameReader(video); frames = reader.all()
            if ref_cache:   # verification only: take boxes / landmarks / latents from a tight_batch cache so both use identical inputs
                C = torch.load(ref_cache, weights_only=False); coords, real_lm, lat = C["coords"], C["real_lm"], C["lat"]
            else:
                coords, real_lm, lat = self._enrol_base(frames, timer)
            torch.save({"coords": coords, "real_lm": real_lm, "lat": lat, "H": frames[0].shape[0], "W": frames[0].shape[1], "fps": self.get_video_fps(video)}, pt)
        with timer("person_cache_load"):
            P = torch.load(pt, weights_only=False)
        boxes = full_boxes(P["coords"], P["H"])
        if not os.path.exists(r68_path):
            if reader is None:
                with timer("enrol_decode_frames"):
                    reader = FrameReader(video); reader.all()
            with timer("enrol_real_crop_landmarks", sync=True):
                pts = self.lm([crop256(f, b) for f, b in zip(reader.all(), boxes)], self.lm_mode, self.batch)[:, 23:91]
                np.save(r68_path, np.stack([to_frame(p, b) for p, b in zip(pts, boxes)]))
        if not os.path.exists(warp_npz):
            with timer("enrol_warp_prep"):
                with ThreadPoolExecutor(self.workers) as ex:
                    prep = list(ex.map(lambda i: warp_prep(P["real_lm"][i], (boxes[i][2] - boxes[i][0]) / 256.0, P["H"], P["W"]), range(len(boxes))))
                np.save(warp_w, np.concatenate([p[3].ravel() for p in prep]))
                np.savez(warp_npz, roi=np.array([p[0] for p in prep]), rlJ=np.stack([p[1] for p in prep]), anchors=np.stack([p[2] for p in prep]))
        with timer("person_cache_load"):
            P["boxes"] = boxes; P["r68"] = np.load(r68_path)
            z = np.load(warp_npz); roi = z["roi"]; sizes = (roi[:, 3] - roi[:, 1]) * (roi[:, 2] - roi[:, 0]); off = np.concatenate([[0], np.cumsum(sizes)])
            flat = np.load(warp_w, mmap_mode="r")   # only the frames that are used get read from disk
            P["warp"] = [(tuple(int(v) for v in roi[i]), z["rlJ"][i], z["anchors"][i], (flat, int(off[i]), int(off[i + 1]))) for i in range(len(roi))]
        self.people[mem] = P
        return P, reader

    def _enrol_base(self, frames, timer):
        with timer("enrol_load_face_detector"):
            from face_detection import FaceAlignment, LandmarksType
            fa = FaceAlignment(LandmarksType._2D, flip_input=False, device="cuda")
        with timer("enrol_full_frame_landmarks", sync=True):   # flip on, as the reference; these anchor boxes, mouth mask and warp
            real_lm = [p[23:91].astype(np.int32) for p in self.lm(frames, "flip", self.batch)]
        coords = []
        # The detector's box is only USED when the landmark box is unusable; otherwise it only answers "is there a face?".
        # So: check on a small copy of the frame (the full-size detector takes seconds per 1080p frame), full size only when needed.
        with timer("enrol_face_boxes", sync=True):
            for fr, lm in zip(frames, real_lm):
                self.mon.wait_if_hot()
                half = lm[29]; dist = np.max(lm[:, 1]) - half[1]; up = max(0, half[1] - dist)
                box = (np.min(lm[:, 0]), int(up), np.max(lm[:, 0]), np.max(lm[:, 1]))
                usable = box[3] - box[1] > 0 and box[2] - box[0] > 0 and box[0] >= 0
                f = min(1.0, 320.0 / fr.shape[1])
                small = fa.get_detections_for_batch(np.asarray([cv2.resize(fr, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)]))[0]
                if small is None or not usable:
                    bb = fa.get_detections_for_batch(np.asarray([fr]))[0]
                    if bb is None:
                        raise SystemExit("a source frame has no detected face: not supported")
                    coords.append(box if usable else bb)
                else:
                    coords.append(box)
        del fa; torch.cuda.empty_cache()
        with timer("enrol_vae_encode", sync=True), torch.no_grad():   # get_latents_for_unet, batched
            torch.manual_seed(0); lat = []   # the VAE encoder samples; a fixed seed makes enrolment repeatable
            boxes = full_boxes(coords, frames[0].shape[0])
            for i in range(0, len(frames), self.batch):
                self.mon.wait_if_hot()
                x = np.stack([cv2.cvtColor(crop256(f, b), cv2.COLOR_BGR2RGB) for f, b in zip(frames[i:i + self.batch], boxes[i:i + self.batch])])
                x = (torch.from_numpy((x / 255.0).astype(np.float32)).permute(0, 3, 1, 2)).to(self.dev)
                masked = x.clone(); masked[:, :, 128:] = 0
                z = [self.vae.scaling_factor * self.vae.vae.encode(((v - 0.5) / 0.5).to(self.vae.vae.dtype)).latent_dist.sample() for v in (masked, x)]
                lat.extend(torch.cat(z, 1).split(1))
        torch.backends.cudnn.benchmark = False   # the face detector switched it on
        return coords, real_lm, lat

    # ---------------------------------------------------------------- per script
    def decode(self, latents):
        """vae.decode_latents, with the conversion to 8-bit done on the GPU (same arithmetic, 4x less data to copy)."""
        img = self.vae_fn(((1 / self.vae.scaling_factor) * latents).to(self.vae.vae.dtype))
        img = (img / 2 + 0.5).clamp(0, 1).float().mul(255).round().to(torch.uint8)
        return img.permute(0, 2, 3, 1).flip(-1).contiguous().cpu().numpy()

    def decode_clip_crop(self, pr, tops):
        """Crop decode of a whole clip; `tops` = upper 112 rows of the real crops (N, 112, 256, 3), used only by the landmark network."""
        n = len(pr); z = ((1 / self.vae.scaling_factor) * pr).to(self.vae.vae.dtype)
        _, st = self.cropper.record(z[torch.linspace(0, n - 1, min(8, n)).round().long().to(z.device)])
        st = [tuple(t.mean(0, keepdim=True) for t in l) for l in st]
        for i in range(0, n, self.batch):
            self.mon.wait_if_hot()
            img = self.cropper.crop(z[i:i + self.batch], st, "fixed")
            img = (img / 2 + 0.5).clamp(0, 1).float().mul(255).round().to(torch.uint8).permute(0, 2, 3, 1).flip(-1).contiguous().cpu().numpy()
            yield i, np.concatenate([tops(i, i + len(img)), img], 1)

    def dub(self, video, audio, out, seconds=None, ref_cache=None, keep=False, start=0):
        """Returns (timings dict, extras). keep=True also returns the full-size frames before encoding (for checks)."""
        timer = Timer(); t0 = time.perf_counter(); torch.cuda.reset_peak_memory_stats()
        P, reader = self.person(video, timer, ref_cache)
        enrol_s = time.perf_counter() - t0
        fps = P["fps"]; L = len(P["coords"]); H, W = P["H"], P["W"]
        t_script = time.perf_counter()
        with timer("audio_convert"):
            wav = os.path.join(self.cache_dir, f"_audio_{os.getpid()}.wav")
            subprocess.run([FF, "-y", "-v", "error", "-i", audio] + (["-t", str(seconds)] if seconds else []) + ["-ar", "16000", "-ac", "1", wav], check=True)
        with timer("audio_whisper", sync=True), torch.no_grad():
            feat, ln = self.apr.get_audio_feature(wav)
            chunks = self.apr.get_whisper_chunk(feat, self.dev, self.wdt, self.whisper, ln, fps=fps, audio_padding_length_left=2, audio_padding_length_right=2)
        n = len(chunks) if not seconds else min(len(chunks), int(seconds * fps))
        src = [j if j < L else 2 * L - 1 - j for j in ((start + i) % (2 * L) for i in range(n))]   # footage shorter than the audio: play it back and forth
        if reader is None:
            reader = FrameReader(video, count=max(src) + 1)   # decodes while the GPU generates
        boxes = [P["boxes"][k] for k in src]
        res, glm = [], []
        t_gpu = time.perf_counter()
        if self.cropper is not None:
            with torch.no_grad():
                with timer("unet", sync=True):
                    pr = []
                    for u in range(0, n, self.unet_batch):
                        self.mon.wait_if_hot()
                        pr.append(self.unet_fn(torch.cat([P["lat"][k] for k in src[u:u + self.unet_batch]], 0).to(self.dev, dtype=self.wdt), self.pe(chunks[u:u + self.unet_batch])))
                    pr = torch.cat(pr)
                tops = lambda i, j: np.stack([crop256(reader.get(src[q]), boxes[q])[:112] for q in range(i, j)])
                it = self.decode_clip_crop(pr, tops)
                while True:
                    with timer("vae_decode", sync=True):
                        got = next(it, None)
                    if got is None:
                        break
                    i, r = got
                    with timer("landmarks_generated_face", sync=True):
                        pts = self.lm(list(r), self.lm_mode, self.batch)[:, 23:91]
                    res.extend(r); glm.extend(to_frame(p, bx) for p, bx in zip(pts, boxes[i:i + self.batch]))
        else:
            with torch.no_grad():
                for u in range(0, n, self.unet_batch):
                    self.mon.wait_if_hot()
                    with timer("unet", sync=True):   # a bigger batch here: the UNet's time is mostly per call, not per frame
                        lb = torch.cat([P["lat"][k] for k in src[u:u + self.unet_batch]], 0).to(self.dev, dtype=self.wdt)
                        pr = self.unet_fn(lb, self.pe(chunks[u:u + self.unet_batch]))
                    for i in range(0, len(pr), self.batch):
                        with timer("vae_decode", sync=True):
                            r = self.decode(pr[i:i + self.batch])
                        with timer("landmarks_generated_face", sync=True):
                            pts = self.lm(list(r), self.lm_mode, self.batch)[:, 23:91]
                        res.extend(r); glm.extend(to_frame(p, bx) for p, bx in zip(pts, boxes[u + i:u + i + self.batch]))
        timer.add("gpu_phase_wall", time.perf_counter() - t_gpu); gpu_in_phase = self.mon.summary(t_gpu)
        with timer("jaw_offsets"):   # jaw_disp + smooth_seq + x zeroed + clip mean removed
            D = []
            for i, k in enumerate(src):
                rl = P["real_lm"][k].astype(np.float64); s = (boxes[i][2] - boxes[i][0]) / 256.0
                gl = rl + (glm[i] - P["r68"][k])
                d = rl[J] - gl[J]; d = d - (rl[27:36] - gl[27:36]).mean(0)
                nn = np.linalg.norm(d, axis=1, keepdims=True); D.append(d * np.minimum(1.0, 18 * s / np.maximum(nn, 1e-6)))
            D = np.asarray(D); E = np.concatenate([D[:1], D, D[-1:]]); base = 0.25 * E[:-2] + 0.5 * E[1:-1] + 0.25 * E[2:]; base[:, :, 0] = 0.0
            disp = base - base.mean(0, keepdims=True)
        with timer("warp_fields_gpu", sync=True):
            pw = [P["warp"][k] for k in src]
            fields = warp_fields([disp[i][:, 1] for i in range(n)], [p[1] for p in pw], [p[2] for p in pw], [p[0] for p in pw],
                                 [(b[2] - b[0]) / 256.0 for b in boxes], self.dev)
        with timer("wait_for_frame_decode"):
            frames = reader.all()
        uses = collections.Counter(src)

        def post(i):
            k = src[i]; box = boxes[i]; d = disp[i]
            t = time.perf_counter(); frame = frames[k].copy() if uses[k] > 1 else frames[k]
            roi, rlJ, anchors, (flat, a, b) = P["warp"][k]
            w = np.asarray(flat[a:b]).reshape(roi[3] - roi[1], roi[2] - roi[0])
            warp_apply(frame, roi, fields[i], w)
            timer.add("worker_jaw_warp", time.perf_counter() - t)
            t = time.perf_counter()
            rlm = P["real_lm"][k].astype(np.float64); rlm[J] -= d
            paste(frame, res[i], box, rlm, glm[i][48:68])
            timer.add("worker_mouth_paste", time.perf_counter() - t)
            return frame

        kept = [] if keep else None
        t_post = time.perf_counter()
        enc = subprocess.Popen([FF, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-i", wav,
                                "-map", "0:v:0", "-map", "1:a:0"] + ENCODERS[self.encoder] + ["-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest",
                                "-movflags", "+faststart", out], stdin=subprocess.PIPE)

        def write(fut):
            with timer("main_wait_for_workers"):
                frame = fut.result()
            with timer("main_write_to_encoder"):
                enc.stdin.write(frame.data)
            if keep:
                kept.append(frame)
        cv_threads = cv2.getNumThreads(); cv2.setNumThreads(2)
        with ThreadPoolExecutor(self.workers) as ex:
            queue = collections.deque()
            for i in range(n):
                queue.append(ex.submit(post, i))
                if len(queue) > 2 * self.workers:
                    write(queue.popleft())
            while queue:
                write(queue.popleft())
        cv2.setNumThreads(cv_threads)
        with timer("encoder_finish"):
            enc.stdin.close(); rc = enc.wait()
        if rc:
            raise RuntimeError(f"ffmpeg failed with code {rc}")
        timer.add("post_phase_wall", time.perf_counter() - t_post)
        script_s = time.perf_counter() - t_script
        os.remove(wav)
        info = {"frames": n, "video_seconds": round(n / fps, 2), "enrol_or_cache_load_s": round(enrol_s, 2), "script_s": round(script_s, 2),
                "total_s": round(time.perf_counter() - t0, 2), "stages_s": {k: round(v, 3) for k, v in timer.t.items()},
                "torch_peak_allocated_GB": round(torch.cuda.max_memory_allocated() / 2**30, 2), "torch_peak_reserved_GB": round(torch.cuda.max_memory_reserved() / 2**30, 2),
                "gpu": self.mon.summary(t0), "gpu_during_generation": gpu_in_phase, "lm": self.lm_mode, "encoder": self.encoder, "workers": self.workers, "unet_batch": self.unet_batch, "vae": self.vae_mode}
        return info, {"frames": kept, "res": res, "glm": glm, "disp": disp, "src": src, "boxes": boxes, "person": P}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("audio", nargs="?"); ap.add_argument("out", nargs="?")
    ap.add_argument("--jobs", help="TSV with columns wav, out and optionally seconds; all run in this process")
    ap.add_argument("--seconds", type=float, default=None, help="use only the first N seconds of the audio")
    ap.add_argument("--cache", default="C:/Users/anaim/ai-video-work/dub_cache"); ap.add_argument("--lm", default="flip", choices=["noflip", "flip", "noflip16", "flip16"])
    ap.add_argument("--encoder", default="nvenc", choices=list(ENCODERS)); ap.add_argument("--workers", type=int, default=6); ap.add_argument("--batch", type=int, default=8)
    ap.add_argument("--unet-batch", type=int, default=16); ap.add_argument("--vae", default="full", choices=["full", "crop"], help="crop = decode only the lower face (doc 36)")
    ap.add_argument("--start", type=int, default=0, help="first source frame to use")
    ap.add_argument("--jit", default="auto", choices=["auto", "on", "off"], help="trace the networks at start-up (~15 s, pays off from the second job); auto = only with --jobs")
    ap.add_argument("--report", help="append one JSON line per job to this file")
    a = ap.parse_args()
    if a.jobs:
        jobs = [(r["wav"], r["out"], float(r["seconds"]) if r.get("seconds") else a.seconds) for r in csv.DictReader(open(a.jobs, encoding="utf-8"), delimiter="\t")]
    else:
        if not (a.audio and a.out):
            ap.error("give AUDIO and OUT, or --jobs")
        jobs = [(a.audio, a.out, a.seconds)]
    started = time.perf_counter() - T_PROCESS
    D = Dubber(a.cache, a.lm, a.encoder, a.workers, a.batch, a.unet_batch, a.jit == "on" or (a.jit == "auto" and len(jobs) > 1), a.vae)
    load = {k: round(v, 2) for k, v in D.load_times.t.items()}; load["python_and_torch_import"] = round(started, 2)
    print("MODEL_LOAD", json.dumps(load), flush=True)
    for k, (wav, out, sec) in enumerate(jobs):
        info, _ = D.dub(a.video, wav, out, sec, start=a.start)
        info.update(job=k, out=out, process_age_s=round(time.perf_counter() - T_PROCESS, 2), model_load_s=load)
        print("TIMING", json.dumps(info), flush=True)
        if a.report:
            with open(a.report, "a", encoding="utf-8") as f:
                f.write(json.dumps(info) + "\n")
    D.mon.close()


if __name__ == "__main__":
    main()
