"""A video that takes the night must survive the night (doc 105).  Used by run.py and server.py.
How long it has really worked is kept in state.json ("worked"), so a restart of the computer does not set the clock back; the time that is left comes from the pieces drawn so far on THIS computer; a laptop that loses its charger says so."""
import ctypes, glob, json, os, threading, time


def battery():
    """Percent left if the computer runs on battery, None if it is plugged in or has none."""
    if os.name != "nt": return None   # a server
    class S(ctypes.Structure): _fields_ = [("ac", ctypes.c_byte), ("flag", ctypes.c_byte), ("percent", ctypes.c_ubyte), ("saver", ctypes.c_byte), ("life", ctypes.c_ulong), ("full", ctypes.c_ulong)]
    s = S(); return s.percent if ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(s)) and s.ac == 0 else None


def worked(s, now=None):
    """Seconds of work in all, also over restarts."""
    now = now or time.time(); return s["worked"] + min(now - s["beat"], 90) if "worked" in s else max(0, now - s.get("started", now))


def may_go_on(s):
    """After a stop: go on?  Three stops with less than 5 minutes of work between them mean a fault; a night with many restarts does not."""
    n = s.get("again", 0) + 1 if worked_only(s) - s.get("worked_then", 0) < 300 else 1; return n <= 2, dict(again=n, worked_then=worked_only(s))


def worked_only(s): return s.get("worked", 0)


def left(D, runs):
    """Seconds until the drawing is done, from the speed of the pieces already drawn; None if there are too few."""
    try: jobs = json.load(open(D + "/lips.json")); plan = json.load(open(D + "/plan.json"))
    except (OSError, ValueError): return None
    want, done, gaps = 0, 0, []
    for c in jobs:
        n = (plan[c["name"].rsplit("_", 1)[1]]["need"] + 15) // 16 + 1; k = c["steps"] * n; want += k
        if os.path.exists(f"{D}/{c['name'].rsplit('_', 1)[1]}_face.mp4") or os.path.exists(f"{runs}/{c['name']}/raw.npz"): done += k; continue
        t = sorted(os.path.getmtime(f) for f in glob.glob(f"{runs}/{c['name']}/progress/pass*.pt")); done += min(len(t), k); gaps += [b - a for a, b in zip(t, t[1:])]
    return max(0, want - done) * sorted(gaps)[len(gaps) // 2] + 600 if len(gaps) >= 2 else None


class Beat(threading.Thread):
    """Once a minute: writes down the time worked, and looks whether the charger is still in."""
    def __init__(s, note, before, warn): super().__init__(daemon=True); s.note, s.before, s.warn, s.t, s.end, s.told = note, before, warn, time.time(), threading.Event(), False
    def write(s): s.note(worked=round(s.before + time.time() - s.t), beat=time.time())
    def run(s):
        while True:
            s.write(); b = battery()
            if b is not None and not s.told: s.told = True; s.warn(b)
            if b is None: s.told = False
            if s.end.wait(60): return
    def stop(s): s.end.set(); s.join(); s.write()
import contextlib
@contextlib.contextmanager
def once(f):   # one program at a time in here; the lock goes with the program, also when it crashes
    import os, time, tv_paths
    os.makedirs(os.path.dirname(f), exist_ok=True); o = open(f, "a+"); o.seek(0)
    for _ in range(300):
        try: tv_paths.lock(o); break
        except OSError: time.sleep(.1)
    try: yield
    finally: o.close()
