"""Cuts what follows the last word of every spoken line (the voice model adds up to half a second of street noise, which makes a video drag).   tails.py DIR      needs words.json; keeps 0.18 s; the untouched file stays as LINE_long.wav"""
import json, os, shutil, sys, wave
import numpy as np
D = sys.argv[1]; W = json.load(open(D + "/words.json", encoding="utf-8"))
for l, w in W.items():
    f = f"{D}/{l}.wav"
    if not os.path.exists(f): continue
    with wave.open(f) as h: p = h.getparams(); x = np.frombuffer(h.readframes(p.nframes), np.int16).astype(float)
    sr = p.framerate; n = sr // 50; t = w[-1][2]
    h = x[:len(x) // n * n].reshape(-1, n); h = np.abs(np.fft.rfft(h * np.hanning(n), axis=1))[:, int(4000 * n / sr):]; h = np.sqrt((h ** 2).mean(1)); k = int(t * 50); floor = np.median(h[k + 10:]) if len(h) > k + 14 else 0   # a last s or t is quiet but hisses above 4 kHz: the word times miss it
    while k < min(len(h), int(t * 50) + 20) and h[k:k + 3].max(initial=0) > 2 * floor: k += 1
    e = int((max(t, k / 50) + .18) * sr); lev = lambda y: np.sqrt((y[:len(y) // n * n].reshape(-1, n) ** 2).mean(1))
    if len(x) - e < .06 * sr: continue
    if lev(x[e:]).max(initial=0) > .15 * np.quantile(lev(x), .95): print(l, "left alone: something loud after the last word"); continue   # -16 dB: speech, not street
    os.path.exists(f"{D}/{l}_long.wav") or shutil.copy(f, f"{D}/{l}_long.wav"); y = x[:e].copy(); k = int(.05 * sr); y[-k:] *= np.linspace(1, 0, k)
    with wave.open(f, "wb") as h: h.setparams(p); h.writeframes(y.round().astype(np.int16).tobytes())
    print(l, f"{len(x) / sr:.2f} -> {e / sr:.2f} s")
