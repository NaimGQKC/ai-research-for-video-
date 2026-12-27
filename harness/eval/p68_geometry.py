"""P68, step 1: does the free face finder cut the face out like InsightFace does?  latentsync16 python, run from the LatentSync16 folder, processor only.
p68_geometry.py practice           fresh InsightFace points against ours, unsmoothed, 7 practice videos
p68_geometry.py held ID...         stored matrices of runs/p54_c7q8_ID against the whole new path, all frames
Numbers are pixels of the 512 px face picture: where does one and the same skin point land in the two pictures (grid over the lower face)?  shift = steady offset of the clip, wobble = what is left after it, shake = frame-to-frame noise of each finder."""
import os, sys, numpy as np, cv2; sys.path[:0] = ["C:/Users/anaim/ai-research-for-video-/harness/product", os.getcwd()]
from concurrent.futures import ProcessPoolExecutor
W = "C:/Users/anaim/ai-video-work/"; G = np.array([(x, y, 1) for x in np.linspace(105, 315, 5) for y in np.linspace(280, 500, 5)], float); S = np.array([512 / 420, 512 / 560])   # face picture is made 420 x 560, then squeezed to 512 x 512
def read(v, step=1):
    c = cv2.VideoCapture(v); o = []
    while True:
        k, f = c.read()
        if not k: return o[::step]
        o.append(f[:, :, ::-1].copy())
def mats(D, fr):
    import torch; from latentsync.utils.affine_transform import AlignRestore
    A = AlignRestore(resolution=512, device="cpu", dtype=torch.float32); o = []
    for f in fr:
        b, L = D(f); assert b is not None, "no face"; q = np.round([L[[43, 48, 49, 51, 50]].mean(0), L[101:106].mean(0), L[[74, 77, 83, 86]].mean(0)]); M, A.p_bias = A.transformation_from_points(q, A.face_template, True, A.p_bias); o.append(np.asarray(M, float))
    return np.array(o)
def compare(A, B):   # A = InsightFace, B = ours
    d = []
    for a, b in zip(A, B): p = np.c_[(np.linalg.inv(np.r_[a, [[0, 0, 1]]]) @ G.T).T[:, :2], np.ones(len(G))]; d.append((p @ b.T - G[:, :2]) * S)
    d = np.array(d); m = d.mean((0, 1)); size = np.array([np.linalg.norm(b[0, :2]) / np.linalg.norm(a[0, :2]) for a, b in zip(A, B)])
    sh = lambda M: np.median(np.linalg.norm(np.diff(np.array([(np.linalg.inv(np.r_[x, [[0, 0, 1]]]) @ [210, 390, 1])[:2] * np.linalg.norm(x[0, :2]) for x in M]), 2, axis=0), axis=1))
    return m[0], m[1], np.linalg.norm(d - d.mean(0), axis=2).mean(), np.percentile(np.linalg.norm(d, axis=2).mean(1), 95), size.mean(), sh(A), sh(B)
def job(a):
    kind, i, kw = a; import torch; torch.set_num_threads(1); cv2.setNumThreads(1); import face_free as F
    if kind == "held": fr = read(W + f"p32/in/{i}.mp4"); A = np.load(W + f"runs/p54_c7q8_{i}/raw.npz")["mats"].astype(float); B = mats(F.FaceDetector(**kw), fr); n = min(len(A), len(B)); return i, compare(A[:n], B[:n]), (B[:n] - A[:n])
    fr = read(W + i)[25:65]; import onnxruntime; from insightface.app import FaceAnalysis
    class I:
        def __init__(s): s.a = FaceAnalysis(allowed_modules=["detection", "landmark_2d_106"], root="checkpoints/auxiliary", providers=["CPUExecutionProvider"]); s.a.prepare(ctx_id=-1, det_size=(512, 512))
        def __call__(s, f): x = s.a.get(f); x = max(x, key=lambda x: np.prod(x.bbox[2:] - x.bbox[:2])) if x else None; return (1, np.round(x.landmark_2d_106)) if x else (None, None)
    D = I(); fr = [f for f in fr if D(f)[0]]; A = mats(D, fr); return i, compare(A, mats(F.FaceDetector(**kw), fr)), len(fr)
if __name__ == "__main__":
    kw = dict(refine="refine" in sys.argv); V = [a for a in sys.argv[2:] if a != "refine"] or [f"testset/real/{x}.mp4" for x in ("en_james", "en_sam", "en_sandra", "es_andrea", "es_david", "es_regina")] + ["testset/face.mp4"]
    with ProcessPoolExecutor(5) as ex: R = list(ex.map(job, [(sys.argv[1], v, kw) for v in V]))
    print(f"{'':32} shift x, y | wobble | 95 % of frames under | size | shake InsightFace, ours")
    for i, r, n in R: print(f"{i:32}", f"{r[0]:+6.1f} {r[1]:+6.1f} | {r[2]:5.1f} | {r[3]:5.1f} | {r[4]:.3f} | {r[5]:.2f} {r[6]:.2f}")
    m = np.array([r for _, r, _ in R]); print("MEAN".ljust(32), np.round(m.mean(0), 3), " mean of absolute shift", np.round(np.abs(m[:, :2]).mean(0), 1))
