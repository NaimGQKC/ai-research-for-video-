"""A drawing that takes hours is saved bit by bit, so a restart of the computer costs minutes and not the night.
Every finished block of 16 frames (network and picture maker) goes into runs/NAME/progress; the same job started again takes them from there.  Another job, sound, footage or setting empties the folder.
On without a graphics card; LS_SAVE=1 or 0 decides."""
import glob, hashlib, json, os, torch


def wanted(): return os.environ.get("LS_SAVE", "1" if os.environ.get("LS_CPU") else "0") == "1"


class Progress:
    def __init__(s, folder, job, extra=""):
        s.dir, s.used, s.made, s.n = str(folder).replace("\\", "/") + "/progress", 0, 0, 0; os.makedirs(s.dir, exist_ok=True); h = hashlib.sha1((json.dumps(job, sort_keys=True) + str(extra)).encode())
        for k in ("LS_SMALL", "LS_VAE", "LS_TINY", "LS_CPU", "LS_CONFIG", "LS_CKPT", "LS_FACE"): h.update(f"{k}={os.environ.get(k)}".encode())
        for f in (job.get("audio"), job.get("video")): f and os.path.exists(f) and h.update(open(f, "rb").read())
        k, f = h.hexdigest(), s.dir + "/key.txt"
        if not os.path.exists(f) or open(f).read() != k: s.clear(); os.makedirs(s.dir, exist_ok=True); open(f, "w").write(k)

    def do(s, name, make):
        """The saved result called `name`, or make() and save it."""
        f = f"{s.dir}/{name}.pt"
        if os.path.exists(f):
            try: x = torch.load(f, weights_only=True); s.used += 1; return x
            except Exception: pass   # a file that cannot be read is made again
        x = make(); torch.save(x.detach().cpu().clone(), f + ".tmp"); os.replace(f + ".tmp", f); s.made += 1; return x   # renamed when whole, so never half there

    def clear(s):   # only files this class made
        for f in glob.glob(s.dir + "/*.pt") + glob.glob(s.dir + "/*.pt.tmp") + [s.dir + "/key.txt"]: os.path.exists(f) and os.remove(f)
        if os.path.isdir(s.dir) and not os.listdir(s.dir): os.rmdir(s.dir)
