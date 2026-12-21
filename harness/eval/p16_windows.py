"""P16: source-window mouth/jaw motion energy for the driver footage (landmark speed of jaw + mouth points per frame, divided by face width). Writes results/round3/p16_windows.json"""
import torch, hashlib, os, numpy as np, json
vid = "C:/Users/anaim/ai-video-work/ft/clips/en_driver.mp4"; st = os.stat(vid)
key = hashlib.md5(f"{os.path.abspath(vid)}|{st.st_size}|{int(st.st_mtime)}".encode()).hexdigest()[:12]
L = np.array(torch.load(f"C:/Users/anaim/ai-video-work/product_work/w_batch/cache_{key}.pt", weights_only=False, map_location="cpu")["real_lm"], float); print(L.shape)
w = np.linalg.norm(L[:, 16] - L[:, 0], axis=1)
def energy(a, b):
    seg = L[a:b][:, [5, 6, 7, 8, 9, 10, 11] + list(range(48, 68))]
    return float((np.linalg.norm(np.diff(seg, axis=0), axis=2).mean(1) / w[a:b - 1]).mean())
starts = [int(x) for x in np.linspace(0, len(L) - 75, 8)]; en = [energy(s, s + 75) for s in starts]
print(list(zip(starts, [round(e, 4) for e in en]))); json.dump({"starts": starts, "energy": en}, open("results/round3/p16_windows.json", "w"))
