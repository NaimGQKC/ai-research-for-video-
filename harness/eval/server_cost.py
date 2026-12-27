"""What one finished video costs on a rented server.  Any python.   Replaces the 13-minutes-times-price sum of doc 70, which charged the laptop's cooling breaks and slow card to the server.
Measured here: work per video (runs/profile_v2.csv, times.txt).  Read from pages: prices (runpod.io/pricing, updated 15 Dec 2026).  Calculated: how much faster another card is."""
import csv
W = "C:/Users/anaim/ai-video-work/"; R = {r["name"]: r for r in csv.DictReader(open(W + "runs/profile_v2.csv"))}
COLD = 1.9          # s per network call on this laptop when cool (doc 65)
LIKE = COLD / 3.3   # share of a hot laptop's time that is real work; also used for the picture coder
def lips(n): r = R[n]; f = lambda k: float(r[k]); return int(r["unet_calls"]) * COLD + (f("vae_enc_s") + f("vae_decode_s")) * LIKE, float(r["wall_s"])
work, wall = lips("soc_v12s_all"); per = work / (374 / 25); voice = 47 * .8   # four takes of every line, network part (doc 65: 47 s with loading)
print(f"30 s video (soc_v12s), 15.0 s of face: laptop {wall:.0f} s, of which real work {work:.0f} s = {per:.0f} s per second of face")
# speed: Tom's Hardware ran the same picture model on both cards with the same tuning: RTX 4090 75 pictures a minute, desktop RTX 2080 Super 24 (author, in the comments).  Our laptop card is slower than the desktop one, so 3.1 is careful.
# cross-check: arXiv 2612.05183 reports 20 s per second of face for LatentSync 1.6 on an RTX 4090 with 20 network runs per picture; we need 14, so about 14 s.  That is the slow line.
CARD = [("RTX 4090, paid by the second", 1.34, 3.1), ("RTX 4090, paid by the second, slow line from the paper", 1.34, per / 14), ("RTX 4090, whole hours and kept busy", .89, 3.1), ("RTX 3090, paid by the second, no faster than this laptop (worst case)", .75, 1.0)]
print(f"\n{'dollars per video':72} 15 s face   10 s face   7 s face")
for n, p, k in CARD: print(f"{n:72}" + "".join(f"{(per * s + voice) / k * p / 3600:9.3f}   " for s in (15, 10, 7)), f"{(per * 10 + voice) / k:4.0f} s for 10 s of face")
# the finished 26 s video (story v12: 654 frames, 319 of them show the face, 326 drawn), with what the table above leaves out: finding the face, loading, starting
w12, _ = lips("soc_v12_all"); small = 14.3 + 13.9; START = 30   # START is a guess, never measured on a server
print(f"\n26 s video (soc_v12), 12.8 s of it with the face: work {w12:.0f} s for lips, {voice:.0f} s for four takes of the voice, {small:.0f} s small steps, {START} s start (guess)")
for n, p, k in CARD[:2]: t = (w12 + voice) / k + small + START; print(f"{n:72}{t * p / 3600:9.3f} dollars, {t:4.0f} s")
WATT = 93 + 70   # 93 W: graphics card, mean of 45 s while drawing (nvidia-smi); 70 W for the rest is a guess
print(f"this laptop: 14 min at {WATT} W = {14 / 60 * WATT / 1000:.3f} kWh = {14 / 60 * WATT / 1000 * .28:.3f} euro at 0.28 a kWh (EU mean, first half of 2026)")
