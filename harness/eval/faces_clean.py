"""Few passes with clean-up against four passes, pasted the same way.   python faces_clean.py DIR NAME[,NAME] ARM=PREFIX[+hold][+steady][+soft] ...
Every arm then gets the stubble step, the app's paste and the objects in front of the face put back.  Writes DIR/NAME_ARM.mp4; prints the clean-up's seconds per picture."""
import os, subprocess, sys, time, cv2, numpy as np
H_ = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H_) + "/product/"; sys.path[:0] = [R, R + "seam"]
import p32_render as p, fast_paste, stubble, lip_clean, occluders, face_alignment
import importlib.util; q = importlib.util.spec_from_file_location("steady_pictures", R + "steady.py"); steady = importlib.util.module_from_spec(q); q.loader.exec_module(steady)   # product/seam has another steady.py
W = "C:/Users/anaim/ai-video-work/"; D, names, arms = sys.argv[1] + "/", sys.argv[2].split(","), sys.argv[3:]
fa = face_alignment.FaceAlignment(face_alignment.LandmarksType.TWO_D, device="cuda", flip_input=False)
for name in names:
    c = cv2.VideoCapture(D + name + ".mp4"); frames = []
    while True:
        ok, im = c.read()
        if not ok: break
        frames.append(im)
    lm = []
    for im in frames:
        g = fa.get_landmarks_from_image(im[..., ::-1].copy()); lm.append(max(g, key=lambda q: np.ptp(q[:, 0])) if g else lm[-1])
    lm = np.stack(lm)
    for arm in arms:
        tag, spec = arm.split("="); prefix, *steps = spec.split("+"); z = np.load(W + f"runs/{prefix}{name}/raw.npz"); n = min(len(frames), len(z["faces"])); F, M = np.ascontiguousarray(z["faces"][:n][..., ::-1]), z["mats"][:n]
        t = time.perf_counter()
        if "hold" in steps: F = lip_clean.hold_colour(F)
        if "steady" in steps: F = steady.steady(F)
        if "soft" in steps: F = lip_clean.soften(F)
        secs = (time.perf_counter() - t) / n
        F = stubble.restore(F, frames[:n], M)[0]; V = fast_paste.paste(frames[:n], F[..., ::-1], M, lm[:n], p.REGION, p.face_only); V = occluders.keep(V, frames[:n], M, (F.shape[2], F.shape[1]), lm[:n, 48:60])
        h, w = V[0].shape[:2]; e = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", "25", "-i", "-", "-i", D + name + ".wav", "-shortest", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", D + f"{name}_{tag}.mp4"], stdin=subprocess.PIPE)
        for im in V: e.stdin.write(im.tobytes())
        e.stdin.close(); e.wait(); print(f"RESULT {name} {tag}: clean-up {secs:.2f} s a picture", flush=True)
