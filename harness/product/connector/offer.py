"""Three new ways of saying one line of a finished video, nothing else remade.   offer.py DIR LINE_ID CONFIG
DIR/offer/LINE_ID/now.json holds how far it is; takes.json the files to choose from."""
import json, msvcrt, os, subprocess, sys, time
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import tv_paths
if __name__ == "__main__":
    D, line, cf = sys.argv[1:4]; O = f"{D}/offer/{line}"; C = json.load(open(cf, encoding="utf-8")); now = json.load(open(O + "/now.json", encoding="utf-8"))
    env = dict(os.environ, PATH=C["path"] + os.pathsep + os.environ["PATH"], PYTHONUTF8="1", PYTHONWARNINGS="ignore")
    lock = open(os.path.dirname(D) + "/card.lock", "a+")   # the same lock a video takes (run.py): one job on the graphics card at a time, whichever way it was started
    try:
        for i in range(600):
            try: lock.seek(0); msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1); break
            except OSError:
                if i == 599: raise
                time.sleep(1)
        for go in (1, 2):   # seen once on 31 December: it stopped without a word and worked on the next try
            r = subprocess.run([tv_paths.LIPS_PY, "-X", "utf8", tv_paths.REPO + "harness/product/social/voice_lines.py", D, "--offer", line], env=env, stdin=subprocess.DEVNULL, stdout=open(f"{O}/log{'' if go == 1 else go}.txt", "w", encoding="utf-8"), stderr=subprocess.STDOUT, timeout=420, creationflags=subprocess.CREATE_NO_WINDOW)
            if r.returncode == 0: break
            print("voice step ended with", r.returncode, file=open(O + "/faults.txt", "a"))
        now.update(state="ready", files=json.load(open(O + "/takes.json"))) if r.returncode == 0 else now.update(state="failed")
    except (OSError, ValueError, subprocess.TimeoutExpired): now["state"] = "failed"
    json.dump(now, open(O + "/now.json.tmp", "w", encoding="utf-8"), ensure_ascii=False); os.replace(O + "/now.json.tmp", O + "/now.json")
