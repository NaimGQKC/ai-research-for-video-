"""A calm recording makes a calm voice (trial 40, doc 90).  This makes a livelier copy of a voice sample: only its melody is widened around the person's middle pitch.  musetalk python, processor, once per person.   voice_stretch.py NAME [--goal 7.5] [--most 1.6]
Reads voice/ref/NAME.wav and .txt; writes NAME_live.wav and .txt.  The widening brings the pitch span to --goal semitones, at most --most times; a sample that is lively already is copied as it is."""
import argparse, shutil, sys, wave; R = "C:/Users/anaim/ai-research-for-video-/harness/"; D = "C:/Users/anaim/ai-video-work/voice/"; sys.path[:0] = [D + "py", R + "eval"]
import numpy as np
if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("name"); a.add_argument("--goal", type=float, default=7.5); a.add_argument("--most", type=float, default=1.6); a = a.parse_args(); f = D + f"ref/{a.name}"
    import parselmouth, voice_prosody as M; from parselmouth.praat import call
    span = float(M.one((f + ".wav", 0, None))[6]); k = min(a.most, max(1., a.goal / span)); shutil.copy(f + ".txt", f + "_live.txt")
    if k == 1: shutil.copy(f + ".wav", f + "_live.wav"); print(f"span {span:.1f}: lively enough"); sys.exit()
    w = wave.open(f + ".wav"); sr = w.getframerate(); y = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768; w.close(); s = parselmouth.Sound(y, sr); m = call(s, "To Manipulation", .01, 65, 300); p = call(m, "Extract pitch tier"); v = s.to_pitch(.01, 65, 300).selected_array["frequency"]; mid = float(np.median(v[v > 0]))
    call(p, "Formula", f"{mid} * (self / {mid}) ^ {k}"); call([p, m], "Replace pitch tier"); z = call(m, "Get resynthesis (overlap-add)").values[0]; w = wave.open(f + "_live.wav", "wb"); w.setparams((1, 2, sr, 0, "NONE", "")); w.writeframes((z.clip(-1, 1) * 32767).astype(np.int16).tobytes()); w.close(); print(f"span {span:.1f}, widened {k:.2f} times, now {float(M.one((f + '_live.wav', 0, None))[6]):.1f}, middle pitch {mid:.0f} Hz")
