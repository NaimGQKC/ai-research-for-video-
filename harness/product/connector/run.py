"""Makes one video in the background and keeps DIR/state.json up to date.  Started by server.py; goes on when the AI program is closed.   run.py DIR
One video at a time: the graphics card is locked by a file; the next one waits in line."""
import json, msvcrt, os, subprocess, sys, time
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/social/"
def note(d, **k):
    f = d + "/state.json"; s = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {}; s.update(k); json.dump(s, open(f + ".tmp", "w", encoding="utf-8"), ensure_ascii=False); os.replace(f + ".tmp", f)
if __name__ == "__main__":
    d = os.path.abspath(sys.argv[1]).replace("\\", "/"); lock = open(os.path.dirname(d) + "/card.lock", "a+"); note(d, state="waiting", asked=time.time(), pid=os.getpid(), error=None)
    while True:
        try: lock.seek(0); msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1); break
        except OSError: time.sleep(3)
    note(d, state="making", started=time.time())
    try:
        with open(d + "/log_make.txt", "w", encoding="utf-8") as log: rc = subprocess.run([sys.executable, "-u", H + "make.py", d], stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, env=dict(os.environ, PYTHONUTF8="1", PYTHONWARNINGS="ignore"), creationflags=subprocess.CREATE_NO_WINDOW).returncode
        out = f"{d}/{os.path.basename(d)}.mp4"; ok = rc == 0 and os.path.exists(out); note(d, state="finished" if ok else "failed", ended=time.time(), error=None if ok else open(d + "/log_make.txt", encoding="utf-8", errors="replace").read()[-600:])
    except BaseException as e: note(d, state="failed", ended=time.time(), error=repr(e)); raise
    finally: lock.seek(0); msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)
