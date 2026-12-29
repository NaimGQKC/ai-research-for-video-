"""One unbroken background under a voice.  A voice made from a sample carries the sample's hiss, which drops out between sentences and in the fades at their edges;
on a whole account that is heard as break-ins.  So: take the hiss's colour from the voice itself, and wherever the voice is quieter than its own hiss, top it up to that level.
Nothing is specific to a voice, language or room."""
import numpy as np


def bed(mix, lines, sr, rng, n=2048, top=1.0):   # mix: the voice track with its holes; lines: the pieces of voice in it
    F = np.concatenate([x[:len(x) // n * n].reshape(-1, n) for x in lines if len(x) >= n]); e = np.sqrt((F ** 2).mean(1)); F, e = F[e > 1e-4], e[e > 1e-4]
    lo, hi = np.quantile(e, [.02, .10]); q = F[(e >= lo) & (e <= hi)]   # the quietest real moments: hiss without words
    A = np.abs(np.fft.rfft(q * np.hanning(n), axis=1)).mean(0); h = n // 2; z = rng.standard_normal(len(mix) + 2 * n).astype(np.float32); tone = np.zeros(len(mix) + 2 * n, np.float32)
    for i in range(0, len(mix) + h, h): tone[i:i + n] += (np.fft.irfft(np.fft.rfft(z[i:i + n]) * A) * np.hanning(n)).astype(np.float32)
    tone = tone[h:h + len(mix)]; floor = np.quantile(e, .04) * top; tone *= floor / (tone.std() + 1e-9)
    k = sr // 50; env = np.sqrt(np.maximum(np.convolve(mix.astype(np.float64) ** 2, np.ones(k) / k, "same"), 0))   # how loud the voice is, over 20 ms
    g = np.sqrt(np.clip(1 - (env / floor) ** 2, 0, 1)); j = sr // 100; g = np.convolve(g, np.ones(j) / j, "same")
    return mix + tone * g.astype(np.float32), floor
