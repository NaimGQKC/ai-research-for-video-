"""P85b (doc 87): decode only the pasted part of the face, with the averages of the decoder's normalising layers measured once per person on whole faces.  latentsync16 python."""
import subprocess, sys, time, numpy as np, torch, cv2
from diffusers import AutoencoderKL
W = "C:/Users/anaim/ai-video-work/"; n = 32; A = AutoencoderKL.from_pretrained(W + "small/vae16", torch_dtype=torch.float16).to("cuda").eval(); F = np.load(W + f"runs/{sys.argv[1] if sys.argv[1:] else 'soc_v18es_all'}/raw.npz", mmap_mode="r")["faces"]; F = F
mk = cv2.imread(W + "LatentSync16/latentsync/utils/mask.png", 0); mk = cv2.resize(mk, (512, 512)); ys, xs = np.where(mk < 128); print("redrawn area: rows", ys.min(), ys.max(), "columns", xs.min(), xs.max()); Y0, Y1, X0, X1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
learn = np.linspace(0, len(F) - 1, 8).astype(int); test = np.array([i for i in np.linspace(5, len(F) - 6, 3 * n).astype(int) if min(abs(learn - i)) > 3])[::3][:n]; test = test if len(test) >= 28 else sys.exit("too few")
def pic(I): x = torch.from_numpy(np.stack([cv2.resize(np.asarray(F[i]), (512, 512), interpolation=cv2.INTER_AREA) for i in I])).permute(0, 3, 1, 2).half().cuda() / 127.5 - 1; return x
with torch.no_grad(): zl, z = [torch.cat([A.encode(q[None]).latent_dist.mode() for q in pic(I)]) for I in (learn, test)]
G = [m for m in A.decoder.modules() if isinstance(m, torch.nn.GroupNorm)]; ST = {m: [] for m in G}; MODE = ["plain"]; plain = torch.nn.GroupNorm.forward
def forward(m, x):
    if MODE[0] == "plain" or m not in ST: return plain(m, x)
    b, c = x.shape[:2]; g = m.num_groups
    if MODE[0] == "learn": q = x.float().reshape(b, g, -1); ST[m].append((q.mean(2)[0], (q ** 2).mean(2)[0])); return plain(m, x)
    mu, iv = ST[m]; w = [1, c] + [1] * (x.dim() - 2); return ((x - mu.view(w)) * iv.view(w)) * m.weight.view(w) + m.bias.view(w)
torch.nn.GroupNorm.forward = forward; D = lambda z: A.decode(z).sample
with torch.no_grad():
    MODE[0] = "learn"; [D(zl[i:i + 1]) for i in range(8)]
    for m in G: a = torch.stack([s[0] for s in ST[m]]).mean(0); b = torch.stack([s[1] for s in ST[m]]).mean(0); k = m.num_channels // m.num_groups; ST[m] = (a.repeat_interleave(k).half(), (1 / (b - a ** 2 + m.eps).sqrt()).repeat_interleave(k).half())
    W_ = {"today": ("plain", 0, 64, 0, 64), "whole, fixed averages": ("fixed", 0, 64, 0, 64), "rows 16-64, fixed": ("fixed", 16, 64, 0, 64), "rows 16-64, columns 4-60, fixed": ("fixed", 16, 64, 4, 60), "rows 20-64, columns 6-58, fixed": ("fixed", 20, 64, 6, 58)}; O = {w: torch.zeros(len(z), 3, 512, 512) for w in W_}; T = {w: [] for w in W_}
    for w, (mo, r0, r1, c0, c1) in W_.items(): MODE[0] = mo; D(z[:1, :, r0:r1, c0:c1])
    for i in range(len(z)):   # in turns: heat hits all alike
        for w, (mo, r0, r1, c0, c1) in W_.items(): MODE[0] = mo; torch.cuda.synchronize(); t = time.perf_counter(); y = D(z[i:i + 1, :, r0:r1, c0:c1]); torch.cuda.synchronize(); T[w].append(time.perf_counter() - t); O[w][i, :, r0 * 8:r1 * 8, c0 * 8:c1 * 8] = y[0].float().cpu()
R = O["today"][:, :, Y0:Y1, X0:X1].clamp(-1, 1)
for w in W_: e = (O[w][:, :, Y0:Y1, X0:X1].clamp(-1, 1) - R) * 127.5; print(f"{w:34} {np.median(T[w]) * 1000:5.0f} ms ({np.median(T[w]) / np.median(T['today']):.2f})  mean {e.abs().mean():.2f}, worst picture {e.abs().mean((1, 2, 3)).max():.2f}, colour shift {[round(float(q), 2) for q in e.mean((0, 2, 3))]}, flicker {float((e.mean((1, 2, 3))).std()):.2f}")
