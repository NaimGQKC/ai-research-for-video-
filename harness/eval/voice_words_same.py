"""Trials 21 and 22 (doc 64): share of takes with all words right.  voice_words_same.py ARM ...   latentsync16 python, processor.  Heard text goes to the private folder only"""
import glob, json, sys; R = "C:/Users/anaim/ai-research-for-video-/harness/"; D = "C:/Users/anaim/ai-video-work/voice/"; sys.path[:0] = [R + "eval", R + "product"]
import torch, voice_take as V; torch.set_num_threads(4); K = V.Check(); L = json.load(open(D + "same/lines.json", encoding="utf-8"))
for a in sys.argv[1:]:
    O = [(f, *K(f, L[f[:-4].split("_")[-2]][1])) for f in sorted(glob.glob(D + f"t21/{a}_*.wav"))]; print(f"{a:6} words right {sum(o[1] for o in O)} of {len(O)}   score of the voice judge (does not decide) {sum(o[2] for o in O) / len(O):.2f}, lowest {min(o[2] for o in O):.2f}", flush=True); open(D + f"t21/heard_{a}.txt", "w", encoding="utf-8").write("\n".join(f"{o[1]} {o[2]:.2f} {o[0][-14:]} {o[3]}" for o in O))
