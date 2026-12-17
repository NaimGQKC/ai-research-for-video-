"""Can the lip-sync judge tell right audio from wrong audio on this person's real footage?

Run from the MuseTalk folder:  python <this> DATA.npz full16k.wav
Uses the held-out speech (every frame). Chance is 50%.
"""
import os
import sys

import numpy as np
import torch

sys.path.insert(0, os.getcwd())
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import load_judge, to_img  # noqa: E402

d = np.load(sys.argv[1])
idx, crops, is_test = d["idx"], d["crops"], d["is_test"]
judge, mel = load_judge(sys.argv[2])
starts = [k for k in range(len(idx) - 15) if idx[k + 15] - idx[k] == 15 and is_test[k:k + 16].all()]
rng = np.random.default_rng(0)
right, wrong = [], []
with torch.no_grad():
    for k in starts[::3]:
        eyes = judge.get_image_embed(to_img(crops[k:k + 16])[:, :, 128:].reshape(1, 48, 128, 256))
        other = int(rng.choice([j for j in starts if abs(int(idx[j]) - int(idx[k])) > 50]))
        for store, frame in ((right, idx[k]), (wrong, idx[other])):
            store.append(torch.nn.functional.cosine_similarity(judge.get_audio_embed(mel(int(frame))), eyes).item())
right, wrong = np.array(right), np.array(wrong)
print(f"windows {len(right)}: agreement right audio {right.mean():.3f}, wrong audio {wrong.mean():.3f}, "
      f"picks the right one {np.mean(right > wrong):.0%}")
