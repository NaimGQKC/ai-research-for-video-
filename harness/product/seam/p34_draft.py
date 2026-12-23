"""P34: full-size draft video from our model + overlap fix, as the starting picture for LatentSync.  python p34_draft.py ID..."""
import sys
import p32_render as p, fit_lips as f
from lab import load
for i in sys.argv[1:]:
    D = load(p.DUMP, i); H, w = D["frames"][0].shape[:2]; p.write(p.W + f"p34/draft_{i}.mp4", f.render(D, "auto"), (w, H), p.W + (f"p32/in/{i}.wav" if __import__("os").path.exists(p.W + f"p32/in/{i}.wav") else f"p31/in/{i}.wav"), 6); print("DRAFT", i, flush=True)
