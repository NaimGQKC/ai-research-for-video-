"""P79: keep only the new garment from the drawn still; everything else comes from the filmed frame.   fit/env python.   p79_back.py DRAWN.png OUT.jpg [FRAME]
Where the old clothes stuck out: neck from the drawn picture, sky and wall grown in from the filmed one."""
import sys; W = "C:/Users/anaim/ai-video-work/"; sys.path.insert(0, "C:/Users/anaim/ai-research-for-video-/harness/product")
import cv2, numpy as np, look as K
r = cv2.imread(sys.argv[1]); c = cv2.VideoCapture(str(np.load(W + "seam/dump/me45f.npz")["video"])); c.set(1, int(sys.argv[3]) if len(sys.argv) > 3 else 64); f = c.read()[1]; H, B = f.shape[:2]; r = cv2.resize(r, (B, H), interpolation=cv2.INTER_LANCZOS4); S = K.Clothes()
def parts(x): q = S.s.segment(S.mp.Image(image_format=S.mp.ImageFormat.SRGB, data=cv2.cvtColor(cv2.resize(x, (256, 256), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB))).confidence_masks; return [cv2.resize(np.squeeze(q[i].numpy_view()).copy(), (B, H), interpolation=cv2.INTER_CUBIC) for i in (0, 4)]   # nobody there, clothes
def big(x): L, st = cv2.connectedComponentsWithStats((x > .5).astype(np.uint8))[1:3]; return (L == 1 + st[1:, 4].argmax()).astype(np.uint8)
grow = lambda x, n: cv2.dilate(x, np.ones((n, n))); soft = lambda x, z: cv2.GaussianBlur(x.astype(np.float32), (0, 0), z)[..., None]
(e0, c0), (e1, c1) = parts(f), parts(r); old, new = grow(big(c0), 13), big(c1); gone = old & ~new & 1; neck = gone & (e1 < .5).astype(np.uint8)
bg = cv2.inpaint(f, old | grow((e0 < .7).astype(np.uint8), 9), 5, cv2.INPAINT_TELEA); mine = (neck | new)[..., None]; o = np.where(mine, r, np.where(gone[..., None] > 0, bg, f)).astype(np.float32); k = soft(neck | new, 1.3); o = o * (1 - k) + r * k; g = soft(gone & ~neck & 1, 1.); o = np.where(mine, o, o * (1 - g) + bg * g)
cv2.imwrite(sys.argv[2], np.hstack([f, o.clip(0, 255).astype(np.uint8)]), [1, 95])
