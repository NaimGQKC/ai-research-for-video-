"""Does the colour of the drawn lips jump between frames, and can it be held steady?  (doc 103: the owner saw the one-pass lower lip switch colour once)
  python lip_colour.py measure NAME ...   how far each frame's lip colour lies from the middle colour of the 9 frames around it ("real" = the footage)
  python lip_colour.py steady NAME        writes the faces of NAME with each lip held at that middle colour, as NAMEs, and pastes them narrow
Run from the MuseTalk folder with the musetalk python (the lip finder lives there)."""
import os, sys, shutil
import numpy as np, cv2, torch
sys.path[:0] = [os.getcwd(), os.path.dirname(os.path.abspath(__file__))]
from musetalk.utils.face_parsing import FaceParsing
W = "C:/Users/anaim/ai-video-work/"; D = os.environ.get("LADDER_D", W + "ladder/"); LIPS = dict(upper=12, lower=13); fp = FaceParsing()


def lip_masks(face):   # face: RGB
    x = cv2.resize(face, (512, 512), interpolation=cv2.INTER_LINEAR)
    with torch.no_grad(): m = fp.net(fp.preprocess(x).unsqueeze(0).cuda())[0][0].argmax(0).cpu().numpy().astype(np.uint8)
    m = cv2.resize(m, (face.shape[1], face.shape[0]), interpolation=cv2.INTER_NEAREST); return {k: m == v for k, v in LIPS.items()}


def faces_of(name):
    r = np.load(W + f"runs/soc_{'big4' if name == 'real' else name}_all/raw.npz"); F, M = r["faces"], r["mats"]
    if name == "real":
        c = cv2.VideoCapture(D + "big4/all_in.mp4"); h, w = F.shape[1:3]; out = []
        for m in M:
            ok, im = c.read()
            if not ok: break
            out.append(cv2.warpAffine(im, m, (w, h), flags=cv2.INTER_LANCZOS4)[:, :, ::-1])
        F = np.stack(out)
    return F, M


def series(F):
    lab = [cv2.cvtColor(f.astype(np.float32) / 255, cv2.COLOR_RGB2LAB) for f in F]; masks = [lip_masks(f) for f in F]; S = {}
    for k in LIPS:
        v = np.array([l[m[k]].mean(0) if m[k].sum() > 150 else [np.nan] * 3 for l, m in zip(lab, masks)])
        med = np.array([np.nanmedian(v[max(0, i - 4):i + 5], 0) for i in range(len(v))]); S[k] = (v, med)
    return lab, masks, S


def measure(name):
    _, _, S = series(faces_of(name)[0])
    for k, (v, med) in S.items():
        d = np.linalg.norm(v - med, axis=1); ok = d[~np.isnan(d)]
        print(f"{name:7} {k}: typical {np.median(ok):.1f}  worst-1-in-20 {np.quantile(ok, .95):.1f}  worst {ok.max():.1f} at frame {int(np.nanargmax(d))}  frames over 5: {int((ok > 5).sum())}  (colour units, {len(ok)} frames)", flush=True)


def steady(name):
    F, M = faces_of(name); lab, masks, S = series(F); out = []
    for i, f in enumerate(F):
        l = lab[i].copy()
        for k, (v, med) in S.items():
            if np.isnan(v[i]).any(): continue
            soft = cv2.GaussianBlur(cv2.dilate(masks[i][k].astype(np.float32), np.ones((5, 5), np.uint8)), (0, 0), 3)[..., None]
            l += soft * np.clip(med[i] - v[i], -15, 15).astype(np.float32)
        out.append((np.clip(cv2.cvtColor(l, cv2.COLOR_LAB2RGB), 0, 1) * 255).round().astype(np.uint8))
    new = name + "s"; os.makedirs(W + f"runs/soc_{new}_all", exist_ok=True); os.makedirs(D + new, exist_ok=True)
    np.savez(W + f"runs/soc_{new}_all/raw.npz", faces=np.stack(out), mats=M)
    for f in ("all_in.mp4", "all_in.wav"): shutil.copy(D + name + "/" + f, D + new + "/" + f)
    import ladder; ladder.SRC = os.environ.get("LADDER_SRC", ladder.SRC); ladder.D = D; ladder.narrow(new); print("steadied", new, flush=True)


if __name__ == "__main__":
    for n in sys.argv[2:]: (measure if sys.argv[1] == "measure" else steady)(n)
