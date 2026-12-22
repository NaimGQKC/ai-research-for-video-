"""PSNR of cropped decoding against full decoding on real generated latents, 4 faces. Run from the MuseTalk folder."""
import sys, os, time, json, csv
import numpy as np, torch
R = "C:/Users/anaim/ai-research-for-video-/"; W = "C:/Users/anaim/ai-video-work/"
sys.path[:0] = [R + "harness/product", R + "harness/product/speed", os.getcwd()]
import dub_fast as df
from crop_decode import CropDecoder
from musetalk.utils.utils import datagen
D = df.Dubber(jit=False); v = D.vae.vae; dev = D.dev; sf = D.vae.scaling_factor
faces = {"presenter": (W + "ft/clips/en_driver.mp4", W + "p1/audio/enph07hb.wav", 75)}
for f in ("en_kendra", "en_omar", "en_sudha", "en_william"):
    r = list(csv.DictReader(open(W + f"p23/items_mismatch_{f}.tsv", encoding="utf-8"), delimiter="\t"))[0]; faces[f] = (W + f"faces_proc/{f}.mp4", r["wav"], int(r["start"]))
C = {}
for r0 in (24, 26, 28): C[r0] = CropDecoder(v, r0)   # only the last one built owns the norm layers; they share code, so r0 is switched below
cd = C[28]; res = []
def psnr(a, b, lo): a, b = a[:, :, lo:].float(), b[:, :, lo:].float(); return float(10 * torch.log10(4.0 / ((a - b) ** 2).mean((1, 2, 3))).mean()), float(10 * torch.log10(4.0 / ((a - b) ** 2).mean((1, 2, 3))).min())
with torch.no_grad():
    for f, (video, wav, S) in faces.items():
        st = os.stat(video); cache = W + f"product_work/w_batch/cache_{D.key(video)}.pt"; P = torch.load(cache, weights_only=False); lat = P["lat"]
        feat, ln = D.apr.get_audio_feature(wav); ch = D.apr.get_whisper_chunk(feat, dev, D.wdt, D.whisper, ln, fps=25, audio_padding_length_left=2, audio_padding_length_right=2)
        n = 48; Z = []
        for i in range(0, n, 16): Z.append(D.unet_fn(torch.cat([lat[S + k] for k in range(i, i + 16)]).to(dev, D.wdt), D.pe(ch[i:i + 16])))
        Z = (torch.cat(Z) / sf).to(v.dtype); real = (torch.cat([lat[S + k][:, 4:] for k in range(n)]).to(dev) / sf).to(v.dtype)
        full = torch.cat([v.decode(Z[i:i + 8]).sample.clamp(-1, 1) for i in range(0, n, 8)])
        for r0 in (24, 28):
            cd.r0 = r0; row = [f, r0]
            cat = lambda rs: [tuple(torch.cat([r[l][q] for r in rs]) for q in range(4)) for l in range(len(cd.norms))]
            avg = lambda S_: [tuple(t.mean(0, keepdim=True) for t in l) for l in S_]
            per = cat([cd.record(real[i:i + 8])[1] for i in range(0, n, 8)]); clip = avg(cd.record(Z[::6])[1])
            for name, st_, mode in (("clip_mean", clip, "fixed"), ("upper_clip", clip, "upper"), ("upper_real", per, "upper"), ("upper_real_mean", avg(per), "upper")):
                o = torch.cat([cd.crop(Z[i:i + 8], [tuple(t if len(t) == 1 else t[i:i + 8] for t in l) for l in st_], mode).clamp(-1, 1) for i in range(0, n, 8)])
                a, b = psnr(o, full[:, :, 4 * r0:], 128 - 4 * r0); row += [round(a, 1), round(b, 1)]
            res.append(row); print(row, flush=True)
    z = Z[:8]
    for r0 in (24, 28):
        cd.r0 = r0; st_ = avg(cd.record(z)[1])
        for _ in range(2): cd.crop(z, st_)
        torch.cuda.synchronize(); t = time.perf_counter()
        for _ in range(8): cd.crop(z, st_)
        torch.cuda.synchronize(); print("r0", r0, "ms/frame", round((time.perf_counter() - t) / 64 * 1000, 2), flush=True)
with open(R + "results/round3/p28_crop_decode.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["face", "r0"] + [f"{a}_{b}" for a in ("clip_mean", "upper_clip", "upper_real", "upper_real_mean") for b in ("psnr", "worst")]); w.writerows(res)
D.mon.close()
