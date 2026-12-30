"""Does a spoken line come to rest?   ending.py FILE.wav ...
A sentence that is told, not asked, goes down at its end.  The owner heard "a weird intonation at the end" of a video (30 December): the liveliest take had won, and it stayed high on its last words (1.06 of its middle pitch; four of the other five ended at 0.71 to 0.82)."""
import sys, wave
import numpy as np
HIGH = .92   # last voiced quarter second / middle pitch of the line; above this it hangs in the air
def rest(path):
    """Pitch of the last voiced quarter second, as a part of the line's middle pitch; None if it cannot be measured."""
    w = wave.open(path); r = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, w.getnchannels())[:, 0].astype(float); w.close(); n, o = int(.08 * r), []
    for i in range(0, len(x) - n, int(.02 * r)):
        s = x[i:i + n] - x[i:i + n].mean()
        if (s ** 2).mean() < 300 ** 2: continue
        a = np.fft.irfft(abs(np.fft.rfft(s, 2 * n)) ** 2)[:n]; a = a / (1 - np.arange(n) / n * .999); lo, hi = int(r / 320), int(r / 65); k = lo + int(a[lo:hi].argmax())
        if a[k] > .5 * a[0]: o.append(r / k)
    return float(np.median(o[-12:]) / np.median(o)) if len(o) >= 30 else None
def calm(files, say):
    """Those takes that come to rest; all of them for a question, or if none does."""
    if say.strip().endswith("?"): return files
    k = [f for f in files if (rest(f) or 0) <= HIGH]; return k or files
if __name__ == "__main__":
    for f in sys.argv[1:]: v = rest(f); print("cannot tell" if v is None else f"{v:.2f} {'stays high' if v > HIGH else 'comes to rest'}", f)
