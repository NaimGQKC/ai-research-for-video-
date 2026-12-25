"""Clicks where pieces of sound are joined (doc 58): the jump at each join against the 20 ms around it.  voice_joins.py ARM FRAMES [CONTROL_ARM]   (1 frame = 1920 samples)"""
import glob, sys, wave, numpy as np
A, N = sys.argv[1], int(sys.argv[2]) * 1920; C = sys.argv[3] if len(sys.argv) > 3 else None
def rd(f): w = wave.open(f); return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float)
def loc(x, s): d = np.abs(np.diff(x[s - 260:s + 260])); return d[259] / (np.percentile(np.r_[d[19:255], d[263:499]], 99) + 20)
F = sorted(glob.glob(f"C:/Users/anaim/ai-video-work/voice/t*/{A}_*.wav")); a, b, e, D = [], [], [], []
for f in F:
    x = rd(f); S = range(N, len(x) - 300, N); a += [(loc(x, s), f[-22:], s) for s in S]; e.append(max(abs(x[0]), abs(x[-1])))
    if C: y = rd(f.replace(A + "_", C + "_")); k = min(len(x), len(y)); b += [loc(y, s) for s in S if s < k - 300]; D.append((abs(len(x) - len(y)), 10 * np.log10(((x[:k] - y[:k]) ** 2).sum() / (y[:k] ** 2).sum() + 1e-12)))
r = [v for v in a if v[0] > 1]; print(f"{A}: {len(F)} takes, {len(a)} joins, rougher than the 20 ms around: {len(r)} ({100 * len(r) / len(a):.1f} %), highest {max(a)[0]:.1f}, worst {sorted(r, reverse=True)[:3]}; first or last sample highest {max(e):.0f}")
if C: print(f"{C} at the same places: {sum(v > 1 for v in b)} of {len(b)}, highest {max(b):.1f}; length differs in {sum(d[0] > 0 for d in D)}; difference in sound, median {np.median([d[1] for d in D]):.0f} dB, worst {max(d[1] for d in D):.0f} dB")
