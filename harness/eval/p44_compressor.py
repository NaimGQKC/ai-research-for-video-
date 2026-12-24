"""P44 diagnostic: where is lip detail lost?  Real aligned faces, the same faces through the picture compressor (VAE) only, and the made faces.
p44_compressor.py RUNPREFIX ID...   (GPU, a minute; run from LatentSync16 in env latentsync16)
Two detail bands in the lower face (the model's own picture size): fine and medium.  Shares of the REAL frames' detail, median over 12 frames."""
import sys; sys.path.insert(0, "C:/Users/anaim/ai-research-for-video-/harness/product/seam")
import cv2, numpy as np, torch
from diffusers import AutoencoderKL
W = "C:/Users/anaim/ai-video-work/"; DUMP = None
pre, *I = sys.argv[1:]
vae = AutoencoderKL.from_pretrained("stabilityai/sd-vae-ft-mse", torch_dtype=torch.float16, local_files_only=True).to("cuda").eval()
B = {"fine": (.8, 1.6), "medium": (1.6, 4.0)}
def bands(f, m): g = cv2.cvtColor(f, cv2.COLOR_RGB2GRAY).astype(np.float32); return [float(np.abs(cv2.GaussianBlur(g, (0, 0), a) - cv2.GaussianBlur(g, (0, 0), b))[m].mean()) for a, b in B.values()]
@torch.no_grad()
def through(q): x = torch.from_numpy(q).permute(2, 0, 1)[None].to("cuda", torch.float16) / 127.5 - 1; y = vae.decode(vae.encode(x).latent_dist.mode()).sample; return ((y[0].float().permute(1, 2, 0).cpu().numpy() + 1) * 127.5).round().clip(0, 255).astype(np.uint8)
T = []
for i in I:
    vid, run = (W + "long/me_me45a_in.mp4", W + "runs/me_me45a/raw.npz") if i == "me45a" else (W + f"p32/in/{i}.mp4", W + f"runs/{pre}{i}/raw.npz")
    z = np.load(run); F, M = z["faces"], z["mats"]; n = len(F); h, w = F.shape[1:3]; c = cv2.VideoCapture(vid); S = [c.read()[1] for _ in range(n)]
    from p32_render import REGION
    m = cv2.resize(REGION, (512, 512)) > .5; m[:270] = False; R = []
    for k in np.linspace(3, n - 4, 12).astype(int):
        r = cv2.cvtColor(cv2.resize(cv2.warpAffine(S[k], M[k], (w, h)), (512, 512), interpolation=cv2.INTER_LANCZOS4), cv2.COLOR_BGR2RGB); g = cv2.resize(F[k], (512, 512), interpolation=cv2.INTER_LANCZOS4)
        a, b, d = bands(r, m), bands(through(r), m), bands(g, m); R.append([b[0] / a[0], d[0] / a[0], b[1] / a[1], d[1] / a[1]])
    T.append(np.median(R, 0)); print(f"{i:22s} fine: compressor {T[-1][0]:.2f} made {T[-1][1]:.2f} | medium: compressor {T[-1][2]:.2f} made {T[-1][3]:.2f} | enlarged {np.median([1 / np.linalg.norm(x[0, :2]) for x in M]):.2f}", flush=True)
print("mean", np.round(np.mean(T, 0), 2))
