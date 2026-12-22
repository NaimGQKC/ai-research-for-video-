# I2 - Making the pipeline fast and small enough for edge devices

2026-12-22. Tags: [measured] project logs, or "CPU bench" = short runs today while other jobs loaded the CPU (noisy, up to 1.6x between repeats); [read code]; [read page]; [inference] = my reasoning, including every estimate. No GPU run today. 250 frames = 10 s.

## 0. Findings that change the plan
1. **The jaw warp needs no second landmark pass per script.** In `jaw_disp`, the full-frame landmarks cancel: displacement = (real-crop minus generated-crop landmarks) minus the mean nose offset [read code; algebra; max difference 0.0 on synthetic points]. The real-crop pass (`r68`) depends only on the footage, so cache it once per person.
2. **The warp itself can be about 4-5x cheaper with the same picture.** Current `jaw_warp`: 39-62 ms/frame. Caching the blend weight: 13-17 ms, max 4 grey levels off (mean 0.00004). Also caching the anchor basis (about 1.2 MB more per frame): 7.8 ms, max 2 [measured, CPU bench, 20 source frames, synthetic displacements].
3. **`tight_fast.py` encodes the video twice.** The mux line (`ffmpeg -i audio -i tmp out`) has no `-c:v copy`, so the CRF 18 file is re-encoded at libx264 defaults (CRF 23). `tight_inference.py` does the same [read code]. This costs time and may soften the mouth [inference].
4. **DWPose runs every image twice** (`flip_test=True`), in fp32, one image at a time, with CPU pre-processing [read code].
5. `14-timing-10s.md` says MuseTalk's UNet was benchmarked on CPU. `cpu_unet_bench.csv` is the **LatentSync** UNet [read code: `bench_cpu_unet.py`]. MuseTalk on CPU is unmeasured.

## 1. Per-frame budget
1080p, one output arm with warp (w7), returning person.

| Step | Today, ms/frame | Once per person? | Stage 1 | Action |
|---|---|---|---|---|
| UNet + VAE decode + copy to CPU | 68-81 [measured] | no | 74 (mid) | stage 3 |
| DWPose, generated crop (mouth mask and jaw) | 65-90 [estimate] | no | 77 (mid) | batch, no flip, GPU |
| DWPose, real crop (`r68`) | 65-90 [estimate] | **yes** | 0 | cache |
| Jaw displacement + 3-frame smoothing | small, not timed | no | - | already vectorised; 1-frame lookahead |
| Thin-plate solve + remap | 39-62 [measured] | partly | 15 | cache; 8 with anchor basis |
| Tight paste without landmarker | 10 [measured] | partly | 10 | GPU or uint8 later |
| Frame copy + pipe bytes | 3 [measured] | no | 3 | remove spare copies |
| x264 1080p (own process) | 25 medium, 10 veryfast [measured, repeated frames, optimistic] | no | 10 | one encode |
| Audio features | 4.2 s per 5.5 s clip, cold process [measured] | no | near 0 [inference] | warm server |

DWPose estimate: `tight_fast` paste+encode is 14.12 s / 137 = 103 ms/frame [measured]. Subtract paste (10), copies (3) and between 0 and 25 for waiting on the encoder: 65-90. A profile must replace this.

**Drop from product runs** (research only): `official` arm (BiSeNet each frame), extra arms, control arms, Laplacian statistics, the 640 px copies. The two DWPose passes are shared by all arms; only warp, paste and encode are per arm [read code]. Batch paste times are therefore no product number: 75 frames took 30 s (4 arms), 38 s (5 arms), and 58-143 s in P22 [measured], so machine conditions vary by 2-3x.

**First-time enrolment per source frame:** full-frame DWPose + S3FD about 390 ms (2.4-2.6 it/s) [measured], VAE encode about 40 ms [measured], plus `r68` 65-90 [estimate] and warp prep 12-14 [measured]: about 0.52 s, or 2 minutes per 10 s of footage [estimate]. S3FD is only used to detect "no face" or a bad landmark box [read code], so it could be called only on doubtful frames; that slightly changes behaviour.

**Do not skip silent frames when dubbing.** LiveTalking does (see E4), but here the source mouth is still talking and would show through [inference].

## 2. Lighter landmark options
Two rules: real and generated landmarks must come from the **same detector with the same framing** (crop against full frame differed by up to 29 px, H4 audit), and any swap changes mask and jaw, so it needs a SyncNet and eye re-test.

| Option | Facts | Trade-off | Licence |
|---|---|---|---|
| Keep DWPose, speed it up | flip off, batch 8, fp16, crop tensor built on GPU | Smallest change. Flip off shifts points slightly, so recompute `r68`. | Code Apache-2.0; weight licence not stated; trained on COCO + UBody [read page] |
| RTMPose-face t/s/m | 106 points, 256 px, 0.65 / 1.12 / 2.85 GFLOPs; no latency listed [read page] | Small. New point layout, index remap, behaviour on generated crops unknown. | Training set includes 300W [read page], which is research-only [read page]: doubtful for commercial use |
| MediaPipe Face Landmarker | 478 points, 256 px, float16; no latency on page [read page] | Runs on CPU and phones. Its face outline may not track a moving chin like DWPose points 4-12 [inference]. | Apache-2.0 from memory, not confirmed |
| Tiny regressor from generated crop | Outputs 20 mouth points + 14 jaw offsets; teacher = DWPose | Likely a few ms [inference]. Needs saved per-frame targets and training: owner's go required. | Ours; teacher terms apply |
| Same, from the UNet output latent | 4x32x32 input, lower half | Removes the need for a full decode before landmarks. Best long-term option if it works [inference]. | Ours |
| From audio alone | loudness rule recovered 0.25 against 0.53 for the warp (P22) [measured] | Cheapest, weakest. Still needs a mouth mask. | Ours |

The 14 jaw offsets are vertical only and neighbouring points move together, so 1-3 numbers per frame may be enough [inference]. A PCA on saved offsets would test that without training a network. Today only summaries are saved (`disp.csv`); save `r68` and generated landmarks in the next run.

## 3. Three stages (10 s clip, returning person)
**Today, if w7 were added the way `tight_batch` does it:** 74+77+77+50+10+3+25 = 316 ms/frame = 79 s plus audio and mux [estimate].

**Stage 1: same method, no new models.** Cache `r68` and warp prep; one encode pass with audio; x264 veryfast (or NVENC, not tested); warm server; threads for GPU, paste and encoder.
- Serial: 74+77+15+10+3+10 = 189 ms = **about 47 s** [estimate].
- Overlapped: the GPU does core and landmarks one after the other, 151 ms = **about 38 s**, if Python threads do not block each other [estimate].

**Stage 2: faster landmarks.** Assume 77 falls to 10-30 ms (no flip halves network work; batching and GPU pre-processing remove overhead; an assumption). GPU stage 84-104 ms = **21-26 s** [estimate].

**Stage 3: faster core and tiny head.** To reach 25 fps the GPU stage must be at most 40 ms: core about 35 + head 5. That needs core 2.1x faster (74/35) [arithmetic]. Result about **10 s** only if both are reached; not shown.

**Measuring each stage:** one fixed 250-frame clip; first run discarded, then median of 3; `torch.cuda.synchronize()` around stages; log GPU clock and temperature before and after (throttling spoiled a run, doc 14); record ms/frame per stage, total, peak VRAM, enrolment time.
**Quality gates:** caching and threading: decoded-frame difference before encoding, at most 4 grey levels. Encoder: SSIM on the mouth crop. Anything changing landmarks or generator: pre-registered SyncNet plus blind eye test (`RESEARCH_RULES.md`). The warp is not yet confirmed: P22 is one face, P23 is paused, and the first eye check is 4 clips and one rater.

## 4. Model-side options
| Option | Needs | View |
|---|---|---|
| fp16 | Done for UNet, VAE, positional encoding, Whisper [read code]. Not DWPose. | Try autocast on DWPose; check point drift. |
| Profile core | torch.profiler on one batch | First step. The UNet/VAE split is unknown. From memory, the SD VAE decoder may cost more than the UNet at 32x32 latents. |
| Decode only the lower latent | Decode about 18 of 32 rows (56% of decoder convolutions), composite onto the real top half | New idea, untested. The decoder's attention layer makes output differ; check chin seam and landmarks. |
| TAESD decoder | 1.22M parameters against 49.49M, MIT [read page]; handle latent scaling | Big saving if decode dominates; high risk to teeth and lip detail. |
| TensorRT | ONNX export of UNet and decoder; fixed batch; engines built on this machine; new install | Turing supported (D4). 1.3-2x is D4's guess. |
| ONNX Runtime / DirectML | ONNX export; onnxruntime not installed | For portability (AMD, Intel), not speed on this card. |
| torch.compile | Separate env (torch 2.6 + community Triton, D4); current env is torch 2.0.1 | Fragile on Windows and Turing. |
| Smaller audio encoder | UNet expects Whisper-tiny's 384-wide, 10x5 layer features; a new encoder needs retraining or an adapter | Not worth it: runs once per clip. Ship the encoder half only. |

**Size** (files on disk): UNet 3.2 GB fp32 (about 1.6 GB fp16, arithmetic), VAE 320 MB, DWPose 389 MB, Whisper 145 MB [measured]. Product runtime does not need SyncNet (1.4 GB) or face parsing; S3FD and the VAE encoder are enrolment only [read code]. Peak VRAM 7.4 GB at batch 8 [measured]. On 4-6 GB use batch 1-4 and halve weights on CPU first (today the UNet loads to GPU in fp32, then halves [read code]); untested.
**Apple silicon:** E4 cites an MLX port at about 34 faces/s, batch 8 (not ours, core only). **CPU only:** no MuseTalk measurement, so no estimate.
**Disk:** C: was nearly full (CLAUDE.md); check before any export or second env.

## 5. What "real time at 25 fps" needs
40 ms per frame. The core alone is 68-81 ms [measured], so even with everything else free we are 1.7-2.0x too slow on this laptop. Overlapping stages helps throughput but core and landmarker share one GPU. Three honest meanings:
1. **Offline, faster than playback** (dubbing): the stage 3 target.
2. **Short delay after upload:** stage 1-2 is 2-5x the clip length. Probably fine for agents' clips [inference].
3. **Live conversation:** additionally needs low latency. Each frame reads audio to about 120 ms ahead; Whisper attends over a 30 s window, so partial audio may change features; batch 8 adds 320 ms; warp smoothing adds 40 ms [read code; inference]. Not in scope.

## 6. Code sketch for `tight_fast.py`
`warp_apply` and `jaw_dy` were tested on CPU against `tight_batch` (max 4 grey levels; 0.0 on offsets). The integration lines are **not run**.

```python
J = list(range(4, 13)) + [55, 56, 57, 58, 59]
def _U(r2): return 0.5 * r2 * np.log(r2 + 1e-9)

def warp_prep(rl, s, shape):          # person only
    rl = rl.astype(np.float64); H, W = shape[:2]
    anchors = np.concatenate([rl[[0,1,2,14,15,16]], rl[27:36], rl[36:48], rl[[6,8,10]] + [0,70*s], rl[[2,14]] + [0,90*s]])
    x1, y1 = np.maximum((rl[J].min(0) - 60*s).astype(int), 0); x2, y2 = np.minimum((rl[J].max(0) + 60*s).astype(int), [W-1, H-1])
    e = int(20*s) + 1; w = np.zeros((y2-y1+2*e, x2-x1+2*e), np.float32)
    w[0 if y1 <= 0 else 2*e: w.shape[0] if y2 >= H-1 else -2*e, 0 if x1 <= 0 else 2*e: w.shape[1] if x2 >= W-1 else -2*e] = 1
    w = cv2.GaussianBlur(w, (0,0), e/2.0)[e:-e, e:-e]
    face = np.zeros((y2-y1, x2-x1), np.float32)
    cv2.fillConvexPoly(face, cv2.convexHull((rl[list(range(17)) + [27,31,35]] - [x1,y1]).astype(np.int32)), 1.0)
    w = w * cv2.GaussianBlur(cv2.dilate(face, np.ones((int(30*s)|1,)*2, np.uint8)), (0,0), 8*s)
    return {"roi": (int(x1),int(y1),int(x2),int(y2)), "rlJ": rl[J], "anchors": anchors, "w": w.astype(np.float16), "s": s}

def warp_apply(ori, p, dy, out):      # out must already equal ori
    x1, y1, x2, y2 = p["roi"]; sc = 100.0 * p["s"]
    Q = np.concatenate([p["rlJ"] - np.c_[np.zeros(len(J)), dy], p["anchors"]]) / sc; m = len(Q)
    K = _U(((Q[:,None] - Q[None])**2).sum(-1)) + 1e-2*np.eye(m); A = np.hstack([np.ones((m,1)), Q])
    v = np.zeros(m+3); v[:len(J)] = dy
    c = np.linalg.solve(np.block([[K, A], [A.T, np.zeros((3,3))]]), v)
    gx, gy = np.arange(x1, x2, 4) / sc, np.arange(y1, y2, 4) / sc
    r2 = ((gx[None,:,None] - Q[:,0])**2).astype(np.float32) + ((gy[:,None,None] - Q[:,1])**2).astype(np.float32)
    F = _U(r2) @ c[:m].astype(np.float32) + (c[m] + c[m+1]*gx[None,:] + c[m+2]*gy[:,None]).astype(np.float32)
    F = cv2.resize(F, (x2-x1, y2-y1), interpolation=cv2.INTER_LINEAR) * p["w"].astype(np.float32)
    mx = np.broadcast_to(np.arange(x1, x2, dtype=np.float32), F.shape).copy()
    my = F + np.arange(y1, y2, dtype=np.float32)[:,None]
    out[y1:y2, x1:x2] = cv2.remap(ori, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    return out

def jaw_dy(r68, glm, widths):         # jaw_disp + smooth_seq, vertical part
    D = []
    for r, g, bw in zip(r68, glm, widths):
        d = r[J] - g[J] - (r[27:36] - g[27:36]).mean(0); n = np.linalg.norm(d, axis=1, keepdims=True)
        D.append((d * np.minimum(1.0, 18*(bw/256.0) / np.maximum(n, 1e-6)))[:,1])
    D = np.asarray(D); P = np.concatenate([D[:1], D, D[-1:]]); return 0.25*P[:-2] + 0.5*P[1:-1] + 0.25*P[2:]

# integration
ap.add_argument("--warp", action="store_true")
def lm68(img256, box):                # = gen_lm in tight_batch
    x1, y1, x2, y2 = box
    k = merge_data_samples(inference_topdown(pre.model, img256)).pred_instances.keypoints[0][23:91]
    return k * np.array([(x2-x1)/256.0, (y2-y1)/256.0]) + np.array([x1, y1])
def full_box(bb, fr): return (bb[0], bb[1], bb[2], min(bb[3]+10, fr.shape[0]))

# after the cache block (upgrades old caches)
assert len(lat) == len(frames) == len(coords)
if a.warp:
    C = torch.load(cpath, weights_only=False)
    if "r68" not in C:
        bx = [full_box(c, f) for c, f in zip(coords, frames)]
        C["r68"] = [lm68(cv2.resize(f[b[1]:b[3], b[0]:b[2]], (256,256), interpolation=cv2.INTER_LANCZOS4), b) for f, b in zip(frames, bx)]
        C["wp"] = [warp_prep(rl, (b[2]-b[0])/256.0, f.shape) for rl, b, f in zip(real_lm, bx, frames)]
        torch.save(C, cpath)

# paste loop (replaces the existing one); in tight(), take g68 as an argument and use glm = g68[48:68]
L = len(frames); src = [j if j < L else 2*L-1-j for j in (i % (2*L) for i in range(len(res_list)))]
boxes = [full_box(coords[k], frames[k]) for k in src]
glm = [lm68(cv2.resize(r.astype(np.uint8), (256,256)), b) for r, b in zip(res_list, boxes)]
if a.warp: dy = jaw_dy([C["r68"][k] for k in src], glm, [b[2]-b[0] for b in boxes])
enc = subprocess.Popen(["ffmpeg","-y","-v","warning","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(fps),"-i","-",
    "-i",a.audio,"-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p","-c:a","aac",a.out], stdin=subprocess.PIPE)
for i, res in enumerate(res_list):
    k = src[i]; ori = frames[k]; rl = real_lm[k]
    if a.warp:
        ori = warp_apply(ori, C["wp"][k], dy[i], ori.copy()); rl = rl.astype(np.float64); rl[J,1] -= dy[i]
    enc.stdin.write(np.ascontiguousarray(tight(ori, res, boxes[i], rl, glm[i])).tobytes())
enc.stdin.close(); enc.wait()         # delete the old mux line
```
With `--official`, keep the old `get_image` branch. Weights cost about 0.3 MB per frame.

## What I could not verify
- DWPose time on a crop, and the UNet / VAE / CPU-copy split: not measured.
- All stage totals; thread overlap under Python's lock; NVENC quality or speed.
- The integration lines; warp benches used synthetic displacements and source frames only.
- Equality of the sketch with `tight_batch` on real outputs (run a frame diff first).
- Licences of DWPose weights, MediaPipe, mmpose face weights, S3FD, BiSeNet. Not legal advice.
- TensorRT, TAESD, lower-latent decode, tiny regressor, smaller GPUs, Apple silicon, CPU: nothing run here.
