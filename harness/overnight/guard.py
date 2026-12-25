"""Run a command; pause it (freeze, not kill) whenever the GPU is too hot, resume when it cools.

python guard.py [--hot 87] [--cool 78] -- cmd args...   (output goes to the caller's stdout)
Exit code is the command's. Freezing keeps GPU memory but stops heat; the run continues where it was.
"""
import subprocess
import sys
import threading
import time

import psutil

hot, cool = 87, 78
a = sys.argv[1:]
while a and a[0] != "--":
    if a[0] == "--hot":
        hot = int(a[1])
    elif a[0] == "--cool":
        cool = int(a[1])
    a = a[2:]
cmd = a[1:]


def temp():
    try:
        return int(subprocess.check_output(["nvidia-smi", "--query-gpu=temperature.gpu", "--format=csv,noheader"]).split()[0])
    except Exception:
        return 0


p = subprocess.Popen(cmd)
done = threading.Event()


def watch():
    frozen = False
    while not done.is_set():
        t = temp()
        try:
            proc = psutil.Process(p.pid)
            kids = proc.children(recursive=True) + [proc]
            if not frozen and t >= hot:
                for k in kids:
                    k.suspend()
                frozen = True
                print(f"[guard] GPU {t}C: paused", flush=True)
            elif frozen and t <= cool:
                for k in kids:
                    k.resume()
                frozen = False
                print(f"[guard] GPU {t}C: resumed", flush=True)
        except psutil.NoSuchProcess:
            return
        done.wait(2)   # was 10 s until 2026-12-25: pauses lasted longer than needed and heat overshot; the limits are unchanged


threading.Thread(target=watch, daemon=True).start()
rc = p.wait()
done.set()
sys.exit(rc)
