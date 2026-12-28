"""Results that depend only on a person's footage and not on the words are kept in one file per person and used again in the next video (docs/research/78).
Kept: the face points of each frame, each frame's two encoded pictures, and the lip network's first answer without sound (every video starts from the same noise, so that calculation repeats exactly).
Used by harness/eval/profile_latentsync.py when a job has "store" (file) and "store_at" (number of the job's first frame in the person's footage).  The file is tied to settings and footage by "store_key"; another key empties it.
A store holds a person's face: it stays on their machine or server, needs their consent and a deletion date."""
import os, torch


class Store:
    def __init__(s, path, at, key): s.path, s.at, s.new, s.hit, s.miss = path, at, 0, {}, {}; d = torch.load(path, weights_only=True) if os.path.exists(path) else {}; s.d = d["d"] if d.get("key") == key else {}; s.key = key
    def ids(s, q, n): return [s.at + (k if k < n else 2 * n - 1 - k) for k in q]   # frames after the end are the last ones mirrored, as in loop_video
    def get(s, k): r = s.d.get(k); c = s.hit if r is not None else s.miss; c[k.split(":")[0]] = c.get(k.split(":")[0], 0) + 1; return r
    def put(s, k, v): s.d[k] = v.detach().half().cpu().clone() if torch.is_tensor(v) and v.is_floating_point() and k[0] != "p" else v; s.new += 1

    def frames(s, kind, ids, make):   # make(positions) encodes the missing ones; result: 1 x 4 x frames x h x w
        miss = [i for i, k in enumerate(ids) if s.get(f"{kind}:{k}") is None]
        if miss:
            z = make(miss); assert z.shape[2] == len(miss), (z.shape, len(miss))
            for j, i in enumerate(miss): s.put(f"{kind}:{ids[i]}", z[:1, :, j:j + 1])
        return torch.cat([s.d[f"{kind}:{k}"] for k in ids], dim=2)

    def save(s):
        if s.new: os.makedirs(os.path.dirname(s.path), exist_ok=True); torch.save(dict(key=s.key, d=s.d), s.path + ".tmp"); os.replace(s.path + ".tmp", s.path)
        print("PROFILE store used", s.hit, "made", s.miss, f"file {os.path.getsize(s.path) / 1e6:.0f} MB" if os.path.exists(s.path) else "", flush=True)
