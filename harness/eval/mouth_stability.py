"""Does the mouth of a finished clip twitch, and does it copy what the person was saying when filmed?   python mouth_stability.py DIR NAME[,NAME] ARM[,ARM]
Reads DIR/NAME.mp4 (the footage), DIR/NAME.wav (the new voice) and DIR/NAME_ARM.mp4.  All numbers are per cent of the eye distance, head movement taken out.
  copy   how closely the new mouth opening follows the filmed one (1 = a copy, 0 = its own; the voice is new, so it should be near 0)
  jitter how much the mouth points jump back and forth from picture to picture; footage itself is the reference
         (NOT TRUSTED: near-identical videos differ by 0.5, as much as the effects looked for; doc 103)
  quiet  mean mouth opening while the new voice is silent"""
import os, subprocess, sys, cv2, numpy as np, mediapipe as mp
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "product")); import rest_mouth
STILL = [33, 263, 133, 362, 168, 6, 197]   # eyes and nose bridge: speaking does not move them
MOUTH = rest_mouth.LIPS + [13, 14, 152, 18, 164]


def read(f):
    c = cv2.VideoCapture(f); fm = mp.solutions.face_mesh.FaceMesh(static_image_mode=False, max_num_faces=1, min_detection_confidence=.3); P = []
    while True:
        ok, im = c.read()
        if not ok: return np.stack(P)
        r = fm.process(im[..., ::-1].copy()); P.append(np.array([(q.x * im.shape[1], q.y * im.shape[0]) for q in r.multi_face_landmarks[0].landmark]) if r.multi_face_landmarks else P[-1])


def still(P):   # every picture's points in the first picture's frame of reference
    out = []
    for p in P:
        M = cv2.estimateAffinePartial2D(p[STILL].astype(np.float32), P[0][STILL].astype(np.float32), method=cv2.LMEDS)[0]; out.append(p @ M[:, :2].T + M[:, 2])
    return np.stack(out) / np.linalg.norm(P[0][33] - P[0][263]) * 100


if __name__ == "__main__":
    D = sys.argv[1] + "/"; arms = sys.argv[3].split(",")
    for name in sys.argv[2].split(","):
        x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", D + name + ".wav", "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout, np.float32)
        ref = still(read(D + name + ".mp4")); gap = lambda Q: np.linalg.norm(Q[:, 13] - Q[:, 14], axis=1); jit = lambda Q: np.linalg.norm(Q[2:, MOUTH] - 2 * Q[1:-1, MOUTH] + Q[:-2, MOUTH], axis=2).mean()
        for arm in ["filmed"] + arms:
            Q = ref if arm == "filmed" else still(read(D + f"{name}_{arm}.mp4")); n = min(len(Q), len(ref)); op = gap(Q[:n]); q = np.zeros(n, bool)
            for a, b in rest_mouth.quiet_stretches(x, 16000, n): q[a + (3 if a else 0):b - (3 if b < n else 0)] = True
            copy = "  -  " if arm == "filmed" else f"{np.corrcoef(op, gap(ref[:n]))[0, 1]:5.2f}"
            print(f"RESULT {name:9s} {arm:7s} copy {copy}  jitter {jit(Q[:n]):.2f}  quiet {op[q].mean() if q.any() else float('nan'):5.1f} ({q.sum()} pictures)", flush=True)
