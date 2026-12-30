"""Shortens long pauses inside a spoken line (the light voice stops for up to 1.4 s between two sentences; the videos the owner liked stop for about half a second).   pauses.py DIR      needs words.json
A line that starts late (seen on 30 December: 0.66 s of nothing before the first word, 1.4 s in all between two lines) loses its silent start.
One piece is taken out of each pause over MOST, so that KEEP is left; both edges lie where the pause is quietest, so a breath goes or stays as a whole. Later words move forward in words.json. The untouched file stays as LINE_pause.wav. A person's own recording is left as they spoke it."""
import json, os, shutil, sys, wave
import numpy as np
MOST, KEEP, START = .6, .5, .3   # seconds; START: more than this before the first word is cut to .12
def cut(x, sr, a, b, top):
    """Where to cut the pause between second a and b: (from, to) in samples, or None if there is speech in the way."""
    n = sr // 100; L = int((b - a - KEEP) * sr); lo, hi = int((a + .12) * sr), int((b - .12) * sr) - L
    if hi <= lo: return None
    level = lambda i: np.sqrt((x[max(0, i - n):i + n] ** 2).mean() + 1); s = min(range(lo, hi, n // 2), key=lambda i: level(i) + level(i + L)); t = x[s:s + L]; t = t[:len(t) // (2 * n) * 2 * n].reshape(-1, 2 * n)
    if max(level(s), level(s + L)) > .1 * top or np.sqrt((t ** 2).mean(1)).max() > .3 * top: return None   # -20 dB at the edges, -10 dB inside: a word the times missed, not a breath
    return s, s + L
def shorten(x, sr, words):
    """The sound with its long pauses shortened, the words at their new times, and what was done."""
    x = x.astype(float); m = sr // 50; top = np.quantile(np.sqrt((x[:len(x) // m * m].reshape(-1, m) ** 2).mean(1)), .95); f = sr // 100; words = [list(w) for w in words]; done = []
    for i in range(len(words) - 1, 0, -1):   # from the back, so earlier times stay true
        a, b = words[i - 1][2], words[i][1]
        if round(b - a, 2) <= MOST: continue
        c = cut(x, sr, a, b, top); done.append((words[i - 1][0], round(b - a, 2), bool(c)))
        if not c: continue
        s, e = c; r = np.linspace(0, 1, 2 * f); x = np.concatenate([x[:s - f], x[s - f:s + f] * (1 - r) + x[e - f:e + f] * r, x[e + f:]])
        for w in words[i:]: w[1], w[2] = round(w[1] - (e - s) / sr, 3), round(w[2] - (e - s) / sr, 3)
    if words and words[0][1] > START:
        n = int((words[0][1] - .12) * sr); y = x[:n // (2 * f) * 2 * f].reshape(-1, 2 * f); ok = np.sqrt((y ** 2).mean(1)).max() < .1 * top; done.append(("", round(words[0][1], 2), bool(ok)))
        if ok: x = x[n:]; x[:f] *= np.linspace(0, 1, f); words = [[w[0], round(w[1] - n / sr, 3), round(w[2] - n / sr, 3), *w[3:]] for w in words]
    return x, words, done[::-1]
def main(D):
    if (json.load(open(D + "/story.json", encoding="utf-8")).get("voice") or {}).get("by") == "me": return
    W = json.load(open(D + "/words.json", encoding="utf-8")); new = False
    for l, w in W.items():
        f = f"{D}/{l}.wav"
        if not os.path.exists(f) or not w or w[0][1] <= START and all(round(b[1] - a[2], 2) <= MOST for a, b in zip(w, w[1:])): continue
        with wave.open(f) as h: p = h.getparams(); x = np.frombuffer(h.readframes(p.nframes), np.int16)
        if p.nchannels != 1: continue
        y, w2, done = shorten(x, p.framerate, w)
        for word, was, ok in done: print(l, f"pause after '{word}' {was:.2f} s" if word else f"starts after {was:.2f} s", f"-> {KEEP if word else .12} s" if ok else "left alone: something loud in it")
        if not any(q[2] for q in done): continue
        shutil.copy(f, f"{D}/{l}_pause.wav"); W[l] = w2; new = True
        with wave.open(f, "wb") as h: h.setparams(p); h.writeframes(y.round().clip(-32768, 32767).astype(np.int16).tobytes())
        json.dump(W, open(D + "/words.json", "w", encoding="utf-8"), indent=0)   # after each line: sound and times must never disagree
if __name__ == "__main__": main(sys.argv[1])
