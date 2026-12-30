"""Short clips of other people with the app's recipe of today (2 passes, smoothing, grain).  Each says words they really said, in their own voice, taken from another moment of their own film.
latentsync16 python:  people_clips.py cut DIR   -> pictures, sound and lips.json   |   people_clips.py paste DIR   -> NAME.mp4 (after profile_latentsync.py lips.json)
DIR/people.json: [[name, film, second the picture starts, second the voice starts], ...]"""
import json, os, subprocess, sys, cv2, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H) + "/product/"; sys.path[:0] = [R, R + "seam"]
import p32_render as p, tv_paths, face_alignment
cmd, D = sys.argv[1], sys.argv[2].rstrip("/") + "/"; N = 166; FF = tv_paths.FFMPEG; L = json.load(open(D + "people.json", encoding="utf-8"))
def read(f):
    c = cv2.VideoCapture(f); o = []
    while True:
        ok, im = c.read()
        if not ok: return o
        o.append(im)
def marks(V):
    o = []
    for im in V:
        g = fa.get_landmarks_from_image(cv2.resize(im, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)[..., ::-1].copy()); o.append(max(g, key=lambda q: np.ptp(q[:, 0])) * 2 + .5 if g else o[-1])   # half size: 4 times faster
    return np.stack(o)
fa = face_alignment.FaceAlignment(face_alignment.LandmarksType.TWO_D, device="cuda", flip_input=False)
if cmd == "cut":
    J = []
    for name, src, a, v in L:
        subprocess.run([FF, "-y", "-v", "error", "-ss", str(a), "-i", src, "-an", "-vf", "fps=25", "-frames:v", str(N), "-c:v", "libx264", "-crf", "8", "-pix_fmt", "yuv420p", D + name + "_in.mp4"], check=True, stdin=subprocess.DEVNULL)
        subprocess.run([FF, "-y", "-v", "error", "-ss", str(v), "-t", str(N / 25), "-i", src, "-vn", "-af", f"loudnorm=I=-16:TP=-1.5,apad=whole_dur={N / 25}", "-ar", "48000", "-ac", "1", D + name + ".wav"], check=True, stdin=subprocess.DEVNULL)
        subprocess.run([FF, "-y", "-v", "error", "-i", D + name + ".wav", "-ar", "16000", D + name + "_16.wav"], check=True, stdin=subprocess.DEVNULL)
        V = read(D + name + "_in.mp4"); S = [cv2.resize(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY), (96, 54)).astype(float) for x in V]; jump = max(np.abs(x - y).mean() for x, y in zip(S, S[1:]))
        lm = marks(V); np.save(D + name + "_lm.npy", lm); G = lm[:, 48:68]; g = np.linalg.norm(G[:, 13:16] - G[:, [19, 18, 17]], axis=2).mean(1) / np.linalg.norm(G[:, 0] - G[:, 6], axis=1); al = np.where(g >= np.quantile(g, .8))[0]
        ref = [int((lambda f: f[np.argmin(abs(f - k))] if len(f) else al[0])(al[abs(al - k) >= 15])) for k in range(len(V))]
        print(f"{name}: {len(V)} pictures, biggest jump between two {jump:.1f}, face {np.ptp(lm[:, :17, 0], axis=1).mean():.0f} px wide", flush=True)
        J.append(dict(steps=2, plan={"ts": [999, 500], "solver": "dpm"}, guidance=1.5, seq_cfg=True, vae_slicing=True, frames=16, cache_face=True, mask_paste=True, faces_only=True, ref_once=True, fast_save=True, cut_decode=True, video=D + name + "_in.mp4", audio=D + name + "_16.wav", ref_map=ref, windows="shift", name="ppl_" + name))
    json.dump(J, open(D + "lips.json", "w"))
else:
    import fast_paste, stubble, importlib.util; q = importlib.util.spec_from_file_location("steady_pictures", R + "steady.py"); S = importlib.util.module_from_spec(q); q.loader.exec_module(S)
    for name, *_ in L:
        V = read(D + name + "_in.mp4"); z = np.load(tv_paths.WORK + f"runs/ppl_{name}/raw.npz"); n = min(len(V), len(z["faces"])); V = V[:n]; F = S.steady(z["faces"][:n]); M = z["mats"][:n]; lm = np.load(D + name + "_lm.npy")[:n]
        F = stubble.restore(F[..., ::-1].copy(), V, M)[0][..., ::-1]; O = fast_paste.paste(V, F, M, lm, p.REGION, p.face_only); h, w = V[0].shape[:2]
        e = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", "25", "-i", "-", "-i", D + name + ".wav", "-shortest", "-c:v", "libx264", "-crf", "15", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", D + name + ".mp4"], stdin=subprocess.PIPE)
        for im in O: e.stdin.write(im.tobytes())
        e.stdin.close(); e.wait(); print(name, n, "pictures pasted", flush=True)
