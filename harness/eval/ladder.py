"""Quality ladder (doc 103): the same lines, footage, voice and seed through cheaper and cheaper lip methods.
  python ladder.py [rung ...]      draw and paste the named rungs (all if none)      python ladder.py show      one video, rungs in hidden order
Run with the musetalk python, ffmpeg on the PATH.  One graphics card job at a time, each behind guard.py."""
import os, sys, json, subprocess, shutil, random, re, time
R = "C:/Users/anaim/ai-research-for-video-/"; W = "C:/Users/anaim/ai-video-work/"; SRC = W + "videos/free-forever-208c4/"; D = W + "ladder/"
LP = os.path.expanduser("~/anaconda3/envs/latentsync16/python.exe"); FOUR, TWO, ONE = [999, 645, 343, 24], [999, 500], [999]
# rung: (lip model, noise steps = passes).  "16" = LatentSync 1.6 at 512 px (today), "15" = LatentSync 1.5 at 256 px, "mt" = MuseTalk 1.5 given today's fixes (steady boxes, reference from another frame, the same paste)
RUNGS = dict(big4=("16", FOUR), big2=("16", TWO), big1=("16", ONE), small4=("15", FOUR), small2=("15", TWO), muse=("mt", None))


def run(cmd, log, **k):
    with open(log, "w") as f:
        t = time.time(); r = subprocess.run([sys.executable, R + "harness/overnight/guard.py", "--", *cmd], stdout=f, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, **k)
    return r.returncode, time.time() - t


def draw(name):
    model, ts = RUNGS[name.split("_")[-1]]; d = D + name + "/"; os.makedirs(d, exist_ok=True)
    for f in ("all_in.mp4", "all_in.wav", "story.json", "plan.json"): shutil.copy(SRC + f, d + f)
    E = dict(os.environ, PYTHONUTF8="1", PYTHONWARNINGS="ignore", LS_FACE="free")
    if model.startswith("mt"):
        json.dump(json.load(open(SRC + "lips.json"))[0]["ref_map"], open(d + "ref.json", "w"))
        code, s = run([sys.executable, "-u", R + "harness/product/tight_fast.py", d + "all_in.mp4", d + "all_in.wav", d + "tight.mp4", "--nocache", "--work", d + "work", "--ref", d + "ref.json", "--smooth", "5", "--dump", d + "mt.npz"], d + "log_lips.txt", cwd=W + "MuseTalk", env=dict(E, PYTHONPATH=W + "MuseTalk"))
        if code == 0:
            into_our_crop(d, name); code, p = run([sys.executable, "-u", R + "harness/product/social/lips.py", "face", d[:-1], "all"], d + "log_paste.txt", env=E); s += p
    else:
        job = json.load(open(SRC + "lips.json"))[0]; [job.pop(k, None) for k in ("store", "store_at", "store_key")]   # no stored pieces: every rung starts from the same place
        job.update(name=f"soc_{name}_all", steps=len(ts), plan={"ts": ts, "solver": "dpm"}, video=d + "all_in.mp4", audio=d + "all_in.wav"); json.dump([job], open(d + "lips.json", "w"))
        L = dict(E, PYTHONPATH=W + "LatentSync16", LS_VAE=W + "small/vae16")
        if model == "16": L.update(LS_CONFIG="configs/unet/stage2_512.yaml", LS_CKPT="checkpoints/latentsync_unet.pt", LS_SMALL=W + "small/unet_q8.pt")
        else: L.update(LS_CONFIG=W + "LatentSync/configs/unet/stage2.yaml", LS_CKPT=W + "LatentSync/checkpoints/latentsync_unet.pt"); job.pop("cut_decode", None); json.dump([job], open(d + "lips.json", "w"))   # the partial picture decode is built for 512 px: at 256 it leaves grey blocks
        code, s = run([LP, "-u", R + "harness/eval/profile_latentsync.py", d + "lips.json"], d + "log_lips.txt", cwd=W + "LatentSync16", env=L)
        if code == 0 and os.path.exists(W + f"runs/soc_{name}_all/raw.npz"):
            code, p = run([sys.executable, "-u", R + "harness/product/social/lips.py", "face", d[:-1], "all"], d + "log_paste.txt", env=E); s += p
    log = open(d + "log_lips.txt", errors="replace").read(); m = re.findall(r"'unet': ([\d.]+)", log); peak = re.findall(r"reserved=(\d+)MiB", log)
    res = dict(rung=name, ok=code == 0 and os.path.exists(d + "all_face.mp4"), seconds=round(s), network_s=float(m[-1]) if m else None, peak_mib=int(peak[-1]) if peak else None)
    json.dump(res, open(d + "result.json", "w")); print(res, flush=True)


def into_our_crop(d, name):   # MuseTalk's lower half, colours matched on the forehead it only copies, cut out with today's head tracking, so lips.py pastes it exactly like the others
    import cv2, numpy as np
    z = np.load(d + "mt.npz"); F, B = z["faces"], z["boxes"]; y = np.load(W + "runs/soc_big4_all/raw.npz"); M = y["mats"]; fh, fw = y["faces"].shape[1:3]; c = cv2.VideoCapture(d + "all_in.mp4"); out = []
    for i in range(len(F)):
        ok, ori = c.read(); assert ok; x1, y1, x2, y2 = B[i]; h = y2 - y1; g = cv2.resize(F[i], (int(x2 - x1), int(h)), interpolation=cv2.INTER_LANCZOS4).astype(np.float32); o = ori[y1:y2, x1:x2].astype(np.float32); top = int(h * .4)
        g += np.clip(o[:top].mean((0, 1)) - g[:top].mean((0, 1)), -25, 25); w = np.clip((np.arange(h) / h - .45) / .1, 0, 1)[:, None, None]; comp = ori.copy(); comp[y1:y2, x1:x2] = np.clip(w * g + (1 - w) * o, 0, 255).astype(np.uint8)
        out.append(cv2.warpAffine(comp, M[i], (fw, fh), flags=cv2.INTER_LANCZOS4)[:, :, ::-1])
    os.makedirs(W + f"runs/soc_{name}_all", exist_ok=True); np.savez(W + f"runs/soc_{name}_all/raw.npz", faces=np.stack(out + out[-2:]), mats=np.concatenate([M[:len(out)], M[len(out) - 2:len(out)]]))


def mouth_chin(lm, shape):   # owner, 29 December: too much of the face is softened.  Only the mouth and chin are taken from the drawn face; cheeks and nose stay the filmed ones
    import cv2, numpy as np
    L = lm.astype(np.float64); w = np.linalg.norm(L[54] - L[48]); m = np.zeros(shape[:2], np.float32)
    P = [L[31] + [-.2 * w, .03 * w], L[48] + [-.3 * w, 0], *L[5:12], L[54] + [.3 * w, 0], L[35] + [.2 * w, .03 * w]]
    cv2.fillPoly(m, [np.array(P).round().astype(np.int32)], 1.0); m = cv2.dilate(m, np.ones((max(3, int(.08 * w) | 1),) * 2, np.uint8)); return cv2.GaussianBlur(m, (0, 0), .09 * w)


def narrow(name):   # the same drawn faces as lips.py used, pasted on the mouth and chin only
    import cv2, numpy as np; sys.path[:0] = [R + "harness/product", R + "harness/product/seam"]; import p32_render as p, fast_paste
    d = D + name + "/"; P = json.load(open(SRC + "plan.json"))["all"]; n = P["need"]; r = np.load(W + f"runs/soc_{name}_all/raw.npz"); c = cv2.VideoCapture(d + "all_in.mp4"); src = [c.read()[1] for _ in range(n)]; H, w0 = src[0].shape[:2]
    lm = np.load(f"{p.DUMP}/me45f.npz")["real_lm"][P["a"]:P["a"] + n]; V = fast_paste.paste(src, r["faces"][:n], r["mats"][:n], lm, p.REGION, lambda l, s: p.face_only(l, s) * mouth_chin(l, s)); p.write(d + "narrow_face.mp4", V, (w0, H), d + "all_in.wav", 14)


def sound():   # the clip's voice at 48 kHz, laid out exactly as the 16 kHz track the lips were drawn from (lips.py plan)
    import numpy as np, wave
    P = json.load(open(SRC + "plan.json"))["all"]; ST = json.load(open(SRC + "story.json", encoding="utf-8")); tail = {s["id"]: s.get("tail", ST.get("tail", .1)) for s in ST["scenes"]}; buf = np.zeros(P["need"] * 1920, np.float32)
    for i, x in enumerate(P["parts"]):
        c0 = x["c0"]; e = P["parts"][i + 1]["c0"] if i + 1 < len(P["parts"]) else P["need"]
        y = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", SRC + x["line"] + ".wav", "-af", f"loudnorm=I=-16:TP=-1.5,adelay=120:all=1,apad=whole_dur={(x['s0'] + P['n']) / 25}", "-ac", "1", "-ar", "48000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)[x["s0"] * 1920:][:(e - c0) * 1920]
        buf[c0 * 1920:][:len(y)] = y
    w = wave.open(D + "voice48.wav", "wb"); w.setparams((1, 2, 48000, 0, "NONE", "")); w.writeframes((np.clip(buf, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()


def show(frames=150):   # the first 6 s of the two first lines, one rung after another, names hidden behind letters
    sound(); names = ["big4"] + [n + "+narrow" for n in RUNGS if os.path.exists(D + n + "/narrow_face.mp4")]; random.shuffle(names); parts = []   # big4 as it is today, then every rung with the narrow paste
    for L, n in zip("ABCDEFGH", names):
        out = D + f"seg_{L}.mp4"; parts.append(out)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", D + n.split("+")[0] + ("/narrow_face.mp4" if "+" in n else "/all_face.mp4"), "-i", D + "voice48.wav", "-map", "0:v", "-map", "1:a", "-frames:v", str(frames), "-t", f"{frames / 25}",
                        "-vf", f"scale=720:-2,drawtext=fontfile='C\\:/Windows/Fonts/arialbd.ttf':text='{L}':fontsize=110:fontcolor=white:box=1:boxcolor=black@0.6:boxborderw=24:x=40:y=40",
                        "-r", "25", "-c:v", "libx264", "-preset", "fast", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-ar", "48000", out], check=True)
    open(D + "list.txt", "w").write("".join(f"file '{p}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", D + "list.txt", "-c", "copy", "-movflags", "+faststart", D + "ladder.mp4"], check=True)
    json.dump(dict(zip("ABCDEFGH", names)), open(D + "KEY_private.json", "w")); print(D + "ladder.mp4", len(names), "rungs")


if __name__ == "__main__":
    os.makedirs(D, exist_ok=True)
    if sys.argv[1:] == ["show"]: show()
    elif sys.argv[1:] == ["narrow"]: [narrow(n) for n in RUNGS]
    else:
        for n in sys.argv[1:] or list(RUNGS): draw(n)
