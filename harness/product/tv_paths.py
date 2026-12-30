"""Where things are on this computer; every other file of the tool asks here.   Python:  tv_paths.py  prints them and says what is missing
Defaults: this repository, ~/ai-video-work and two conda environments under ~/anaconda3.  To change one, set the environment variable with its name, or write it in talking-video.json next to README.md: {"TV_WORK": "D:/video"}"""
import json, os, shutil, subprocess
os.environ["NO_PROXY"] = ",".join(filter(None, [os.environ.get("NO_PROXY"), "127.0.0.1,localhost"]))   # our own parts talk to each other on this computer: never through a company proxy
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace("\\", "/") + "/"
_f = REPO + "talking-video.json"; _own = json.load(open(_f, encoding="utf-8")) if os.path.exists(_f) else {}
def _get(name, default): return os.path.expanduser(os.environ.get(name) or _own.get(name) or default).replace("\\", "/")
WORK = _get("TV_WORK", "~/ai-video-work").rstrip("/") + "/"   # models, people, videos: nothing in here belongs in the repository
PY = _get("TV_PY", "~/anaconda3/envs/musetalk/python.exe")   # script, choice of footage, pasting, edit, pitch measure.  One folder for both fails: librosa 0.10.1 there needs pkg_resources (doc 103)
LIPS_PY = _get("TV_LIPS_PY", "~/anaconda3/envs/latentsync16/python.exe")   # voice and lips
FFMPEG = _get("TV_FFMPEG", "~/anaconda3/envs/musetalk/Library/bin/ffmpeg.exe")
HF = _get("TV_HF", "~/.cache/huggingface/hub").rstrip("/") + "/"
def card_gb():
    """Memory of the best NVIDIA graphics card in GB, 0 = none.  TV_CARD_GB=0 pretends there is none."""
    if _get("TV_CARD_GB", ""): return float(_get("TV_CARD_GB", ""))   # also in talking-video.json, for somebody who wants to keep the card free
    try: r = subprocess.run(["nvidia-smi", "--query-gpu=memory.total", "--format=csv,noheader,nounits"], capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=20, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)); return max([float(x) / 1024 for x in r.stdout.split() if x.replace(".", "").isdigit()] or [0]) if not r.returncode else 0.
    except (OSError, subprocess.TimeoutExpired): return 0.
def no_card():
    """True: make the video on the processor alone.  Sets LS_CPU, which every step reads.  LS_CPU=1 or 0 in the environment decides; otherwise a card with less than 5.5 GB counts as none (the whole chain has used up to 4.5 GB)."""
    v = os.environ.get("LS_CPU")
    if v is None: v = "0" if card_gb() >= 5.5 else "1"
    if v in ("", "0"): os.environ.pop("LS_CPU", None); return False
    os.environ["LS_CPU"] = "1"; return True
class Family:
    """with Family() as f: f.add(process).  Whatever that process has started is gone at the end, also when it crashed (30 December: a voice engine whose owner had crashed kept 2.5 GB of the graphics card, and the next try had no room)."""
    def __enter__(s):
        import ctypes as c; s.k = k = c.WinDLL("kernel32"); k.CreateJobObjectW.restype = c.c_void_p; s.j = k.CreateJobObjectW(None, None)
        b = (c.c_ubyte * 144)(); c.c_uint32.from_buffer(b, 16).value = 0x2000; k.SetInformationJobObject(c.c_void_p(s.j), 9, b, 144); return s   # 0x2000: closing the group ends its members
    def add(s, p):
        import ctypes as c; s.k.AssignProcessToJobObject(c.c_void_p(s.j), c.c_void_p(int(p._handle))); return p
    def __exit__(s, *_): import ctypes as c; s.k.TerminateJobObject(c.c_void_p(s.j), 1); s.k.CloseHandle(c.c_void_p(s.j))
if __name__ == "__main__":
    for k in ("REPO", "WORK", "PY", "LIPS_PY", "FFMPEG", "HF"): v = globals()[k]; print(f"{k:8} {'ok     ' if os.path.exists(v) else 'MISSING'} {v}")
    print(f"{'node':8} {'ok     ' if shutil.which('node') else 'MISSING'} {shutil.which('node') or 'needed for the drawings and captions'}"); g = card_gb(); print(f"{'card':8} {g:.0f} GB, " + ("makes videos on the processor alone: slow, best overnight" if no_card() else "makes videos on the graphics card"))
