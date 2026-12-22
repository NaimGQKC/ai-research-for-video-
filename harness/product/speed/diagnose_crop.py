"""P28 diagnosis: per-frame error of crop decoding on en_omar_0/_4 (+ two easy clips), split into decoder error and landmark jump, and with averages interpolated from anchors every K frames."""
import os, sys, csv
import numpy as np, torch
R = "C:/Users/anaim/ai-research-for-video-/"; W = "C:/Users/anaim/ai-video-work/"; sys.path[:0] = [R + "harness/product", os.getcwd()]
import dub_fast as df
D = df.Dubber(cache_dir=W + "dub_fast/p28/cache", jit=False, vae_mode="crop"); cd = D.cropper; v = D.vae.vae
jobs = {r["id"]: r for r in csv.DictReader(open(W + "seam/jobs_held.tsv", encoding="utf-8"), delimiter="\t")}
def psnr(a, b): return (10 * torch.log10(4.0 / ((a.float() - b.float()) ** 2).mean((1, 2, 3)).clamp_min(1e-9))).cpu().numpy()
def interp(st, at, n):   # per-frame averages, linear between anchor frames
    at = np.array(at); out = []
    lo = np.clip(np.searchsorted(at, np.arange(n), "right") - 1, 0, len(at) - 2); w = torch.tensor(((np.arange(n) - at[lo]) / (at[lo + 1] - at[lo]))[:, None], dtype=torch.float32, device=st[0][0].device)
    return [tuple(t[lo] * (1 - w) + t[lo + 1] * w for t in l) for l in st]
def rec(z):
    rs = [cd.record(z[i:i + 8])[1] for i in range(0, len(z), 8)]; return [tuple(torch.cat([r[l][q] for r in rs]) for q in range(4)) for l in range(len(cd.norms))]
def dec(z, st): return torch.cat([cd.crop(z[i:i + 8], [tuple(t if len(t) == 1 else t[i:i + 8] for t in l) for l in st], "fixed").clamp(-1, 1) for i in range(0, len(z), 8)])
def u8(x): return ((x / 2 + .5).clamp(0, 1).float() * 255).round().to(torch.uint8).permute(0, 2, 3, 1).flip(-1).cpu().numpy()
with torch.no_grad():
    for i in ("en_omar_0", "en_omar_4", "en_william_1", "enre02hb"):
        j = jobs[i]; it = {r["id"]: r for r in csv.DictReader(open(j["items"], encoding="utf-8"), delimiter="\t")}[i]; S = int(it.get("start") or 0)
        lat = torch.load(W + f"product_work/w_batch/cache_{D.key(j['video'])}.pt", weights_only=False)["lat"]
        f, ln = D.apr.get_audio_feature(it["wav"]); ch = D.apr.get_whisper_chunk(f, D.dev, D.wdt, D.whisper, ln, fps=25, audio_padding_length_left=2, audio_padding_length_right=2); n = min(75, len(ch))
        z = torch.cat([D.unet_fn(torch.cat([lat[S + k] for k in range(a, min(a + 16, n))]).to(D.dev, D.wdt), D.pe(ch[a:min(a + 16, n)])) for a in range(0, n, 16)]); z = (z / D.vae.scaling_factor).to(v.dtype)
        full = torch.cat([v.decode(z[a:a + 8]).sample.clamp(-1, 1) for a in range(0, n, 8)]); low = full[:, :, 112:]; pf = D.lm(list(u8(full)), "flip", 8)[:, 71:91]; print("==", i, flush=True)
        for name, K in (("clip mean of 8", None), ("every 12", 12), ("every 8", 8), ("every 4", 4), ("own (ceiling)", 1)):
            if K is None: at = torch.linspace(0, n - 1, 8).round().long().tolist(); st = [tuple(t.mean(0, keepdim=True) for t in l) for l in rec(z[at])]
            elif K == 1: st = rec(z)
            else: at = sorted(set(list(range(0, n, K)) + [n - 1])); st = interp(rec(z[at]), at, n)
            o = dec(z, st); p = psnr(o, low); q = full.clone(); q[:, :, 112:] = o.to(q.dtype); d = np.abs(D.lm(list(u8(q)), "flip", 8)[:, 71:91] - pf).max((1, 2)); b = np.argsort(p)[:3]
            print(f"{name:15s} decoder PSNR mean {p.mean():5.1f} worst {p.min():5.1f} at {b.tolist()} | biggest mouth-point jump {d.max():5.2f} px at frame {int(d.argmax())}, frames over 2 px {int((d > 2).sum())}", flush=True)
D.mon.close()
