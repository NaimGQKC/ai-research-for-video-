"""Where things are on this computer; every other file of the tool asks here.   Python:  tv_paths.py  prints them and says what is missing
Defaults: this repository, ~/ai-video-work and two conda environments under ~/anaconda3.  To change one, set the environment variable with its name, or write it in talking-video.json next to README.md: {"TV_WORK": "D:/video"}"""
import json, os, shutil, subprocess, sys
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
WIN = os.name == "nt"
def lock(f):
    """The first byte of an open file for this program alone, until unlock() or the program ends.  OSError: somebody else has it."""
    f.seek(0)
    if WIN: import msvcrt; msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
    else: import fcntl; fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
def unlock(f):
    f.seek(0)
    if WIN: import msvcrt; msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)
    else: import fcntl; fcntl.flock(f, fcntl.LOCK_UN)
def tied():
    """Extras for Popen on Linux: the program started ends when the one that started it ends.  On Windows a job does this (Family)."""
    if WIN: return {}
    import ctypes; libc = ctypes.CDLL(None)
    return dict(preexec_fn=lambda: libc.prctl(1, 9))
def exe(name): return name + ".exe" if WIN else name
def beside(program):
    """Extras for Popen: Windows finds a program's libraries next to it, Linux has to be told."""
    if WIN: return {}
    return dict(env=dict(os.environ, LD_LIBRARY_PATH=os.pathsep.join(filter(None, [os.path.dirname(program), os.environ.get("LD_LIBRARY_PATH")]))), **tied())
def in_store(*what):
    """With TV_STORE set, people and their videos are kept in cloud storage too (cloud/store.py) and this computer's disk is only a working copy.  True: done, or no storage set."""
    if not os.environ.get("TV_STORE"): return True
    return not subprocess.run([sys.executable, REPO + "harness/cloud/store.py", *what], stdin=subprocess.DEVNULL, env=dict(os.environ, PYTHONUTF8="1"), creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)).returncode
class Family:
    """with Family() as f: f.add(process).  Whatever that process has started is gone at the end, also when it crashed (30 December: a voice engine whose owner had crashed kept 2.5 GB of the graphics card, and the next try had no room)."""
    def __enter__(s):
        if not WIN: s.p = []; return s
        import ctypes as c; s.k = k = c.WinDLL("kernel32"); k.CreateJobObjectW.restype = c.c_void_p; s.j = k.CreateJobObjectW(None, None)
        b = (c.c_ubyte * 144)(); c.c_uint32.from_buffer(b, 16).value = 0x2000; k.SetInformationJobObject(c.c_void_p(s.j), 9, b, 144); return s   # 0x2000: closing the group ends its members
    def add(s, p):
        if not WIN: s.p.append(p); return p
        import ctypes as c; s.k.AssignProcessToJobObject(c.c_void_p(s.j), c.c_void_p(int(p._handle))); return p
    def __exit__(s, *_):
        if not WIN: [p.kill() for p in s.p if p.poll() is None]; return
        import ctypes as c; s.k.TerminateJobObject(c.c_void_p(s.j), 1); s.k.CloseHandle(c.c_void_p(s.j))
if __name__ == "__main__":
    for k in ("REPO", "WORK", "PY", "LIPS_PY", "FFMPEG", "HF"): v = globals()[k]; print(f"{k:8} {'ok     ' if os.path.exists(v) else 'MISSING'} {v}")
    print(f"{'node':8} {'ok     ' if shutil.which('node') else 'MISSING'} {shutil.which('node') or 'needed for the drawings and captions'}"); g = card_gb(); print(f"{'card':8} {g:.0f} GB, " + ("makes videos on the processor alone: slow, best overnight" if no_card() else "makes videos on the graphics card"))
