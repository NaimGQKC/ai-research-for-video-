"""Finds drawings where noise stands in place of the mouth (30 December: a saved answer from the graphics card was used on the processor; the video was called finished).
How strong the fine detail around the mouth is, 0 to 255: 70 earlier runs give 0.8 to 4.5 in the middle of a run, the ruined one 41."""
import cv2, numpy as np
MOST, TIMES = 12, 2.5   # fine detail around the mouth, and how many times that of forehead and eyes


def pictures(F):   # F: n x h x w x 3, the drawn faces before pasting; the numbers of the ruined ones
    out = []
    for i, x in enumerate(F):
        g = cv2.resize(cv2.cvtColor(np.ascontiguousarray(x), cv2.COLOR_BGR2GRAY), (210, 280), interpolation=cv2.INTER_NEAREST).astype(np.float32); h = np.abs(g - cv2.GaussianBlur(g, (0, 0), 3)); m = h[180:255, 60:150].mean()
        if m > MOST and m > TIMES * h[45:130, 45:165].mean(): out.append(i)
    return out


def forget(store):   # the lip network's saved answers for this person; the face points and encoded pictures stay
    import os, torch
    if not os.path.exists(store): return
    d = torch.load(store, weights_only=True); d["d"] = {k: v for k, v in d["d"].items() if k.split(":")[0] not in ("n", "nc")}; torch.save(d, store + ".tmp"); os.replace(store + ".tmp", store)


if __name__ == "__main__":
    import sys
    for f in sys.argv[1:]: F = np.load(f)["faces"]; print(len(pictures(F)), "of", len(F), "ruined", f)
