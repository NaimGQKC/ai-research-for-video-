"""The stubble step, unchanged, on other people's faces: pastes each clip without and with it, measures the grain, and makes a chin contact sheet.
python faces_stubble.py DIR SHEET.png   DIR holds NAME.mp4, NAME.wav and lips.json (jobs face_NAME, already drawn)."""
import json, os, subprocess, sys, cv2, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H) + "/product/"; sys.path[:0] = [R, R + "seam"]
import p32_render as p, fast_paste, stubble, rest_mouth, face_alignment
W = "C:/Users/anaim/ai-video-work/"; D = sys.argv[1] + "/"; rows = []
fa = face_alignment.FaceAlignment(face_alignment.LandmarksType.TWO_D, device="cuda", flip_input=False)
TAG = os.environ.get("TAG", "")   # TAG=app_ with JOBS=exam.json: another drawing of the same clips, written beside the first
for job in json.load(open(D + os.environ.get("JOBS", "lips.json"))):
    name = job["name"][5:]; c = cv2.VideoCapture(job["video"]); frames = []
    while True:
        ok, im = c.read()
        if not ok: break
        frames.append(im)
    z = np.load(W + f"runs/{job['name']}/raw.npz"); n = min(len(frames), len(z["faces"])); F, M = z["faces"][:n][..., ::-1].copy(), z["mats"][:n]; frames = frames[:n]
    lm = []
    for im in frames:
        g = fa.get_landmarks_from_image(im[..., ::-1].copy()); lm.append(max(g, key=lambda q: np.ptp(q[:, 0])) if g else lm[-1])
    lm = np.stack(lm); voice = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", D + name + ".wav", "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout, np.float32)
    rested, runs = rest_mouth.rest(F, voice, 16000) if os.environ.get("REST") else (F, []); print(f"RESULT {name}: quiet stretches given a resting mouth {[(round(a/25, 1), round(b/25, 1)) for a, b in runs]}")
    out, masks, found = stubble.restore(rested, frames, M)
    al = [cv2.warpAffine(frames[i], M[i], (F.shape[2], F.shape[1])) for i in range(n)]
    def grain(a, lag=False):
        h = [g - cv2.GaussianBlur(g, (0, 0), 2) for g in (cv2.cvtColor(np.ascontiguousarray(x), cv2.COLOR_BGR2GRAY).astype(np.float32) for x in a)]
        return np.mean([np.abs(h[i] - h[i - 1] if lag else h[i])[masks[i] > .9].mean() for i in range(1, n)])
    print(f"RESULT {name}: {n} frames, face found {found}; grain filmed {grain(al):.2f}, drawn {grain(F):.2f}, with step {grain(out):.2f}; "
          f"change frame to frame filmed {grain(al, True):.2f}, drawn {grain(F, True):.2f}, with step {grain(out, True):.2f}", flush=True)
    h, w = frames[0].shape[:2]
    for tag, faces in (("plain", F), ("rest" if os.environ.get("REST") else "stub", out)):
        V = fast_paste.paste(frames, faces[..., ::-1], M, lm, p.REGION, p.face_only)
        e = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", "25", "-i", "-", "-i", D + name + ".wav", "-shortest", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", D + f"{name}_{TAG}{tag}.mp4"], stdin=subprocess.PIPE)
        for im in V: e.stdin.write(im.tobytes())
        e.stdin.close(); e.wait()
        if tag == "plain": Vp = V
        else: Vs = V
    crop = []
    for i in (n // 5, n // 2, 4 * n // 5):
        chin, x = lm[i][8], np.ptp(lm[i][:17, 0]); x0, y0 = int(chin[0] - .45 * x), int(chin[1] - .55 * x); s = int(.9 * x), int(.7 * x)
        crop.append(np.hstack([cv2.resize(a[max(y0, 0):y0 + s[1], max(x0, 0):x0 + s[0]], (360, 280), interpolation=cv2.INTER_CUBIC) for a in (frames[i], Vp[i], Vs[i])]))
    row = np.hstack([np.hstack([c_, np.full((280, 8, 3), 255, np.uint8)]) for c_ in crop]); cv2.putText(row, f"{name}: filmed | drawn | with step", (8, 22), 0, .6, (0, 255, 255), 2); rows += [row, np.full((8, row.shape[1], 3), 255, np.uint8)]
cv2.imwrite(sys.argv[2], np.vstack(rows))
