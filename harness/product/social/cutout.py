"""Picture for a cutaway: the person cut out of one frame of their own footage.  syncnet python (it has mediapipe with its small person model).   cutout.py VIDEO FRAME OUT.png
Writes a clear-background PNG; edges cleaned with a guided filter so that hair keeps its shape."""
import sys, cv2, numpy as np, mediapipe as mp
v, k, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]; c = cv2.VideoCapture(v); c.set(1, k); f = c.read()[1]; H, W = f.shape[:2]
m = mp.solutions.selfie_segmentation.SelfieSegmentation(model_selection=0).process(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)).segmentation_mask.astype(np.float32)
g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255; r = (max(9, W // 60),) * 2; B = lambda x: cv2.boxFilter(x, -1, r)
a = (B(g * m) - B(g) * B(m)) / (B(g * g) - B(g) ** 2 + 1e-4); b = B(m) - a * B(g); q = B(a) * g + B(b); q = np.clip((q - .35) / .4, 0, 1)
n, l, s, _ = cv2.connectedComponentsWithStats((q > .5).astype(np.uint8)); keep = cv2.dilate((l == 1 + np.argmax(s[1:, 4])).astype(np.uint8), np.ones((5, 5))); q *= keep
cv2.imwrite(out, np.dstack([f, (q * 255).astype(np.uint8)])); print(out, W, H)
# two ready looks at 1080 wide: NAME_s.png black-and-white sticker with a white edge, NAME_x.png x-ray
I = cv2.resize(np.dstack([f, (q * 255).astype(np.uint8)]), (1080, 1080 * H // W), interpolation=cv2.INTER_CUBIC); al = I[..., 3]; g = cv2.createCLAHE(1.6, (6, 6)).apply(cv2.cvtColor(I[..., :3], cv2.COLOR_BGR2GRAY)).astype(np.float32); g = np.clip((g - 118) * 1.18 + 132, 0, 255)
ring = cv2.GaussianBlur(cv2.dilate((al > 110).astype(np.uint8) * 255, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))), (0, 0), 1.6); t = (al / 255.)[..., None]
cv2.imwrite(out[:-4] + "_s.png", np.dstack([g[..., None] * np.array([1., 1., 1.]) * t + 255 * (1 - t), ring]).astype(np.uint8))
x = 255 - g; cv2.imwrite(out[:-4] + "_x.png", np.dstack([np.clip(x[..., None] * np.array([.95, .62, .22]) + np.array([40, 18, 4]), 0, 255), al]).astype(np.uint8))
