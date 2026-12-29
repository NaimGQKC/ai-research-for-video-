"""Runs a command and notes the most memory that it and everything it starts hold at once ("held": in memory now; "asked": all that was reserved), and the same per program.
python mem_watch.py OUT.json CMD...   (a python with psutil)"""
import json, os, subprocess, sys, time, psutil
out, cmd = sys.argv[1], sys.argv[2:]; t0 = time.time(); p = subprocess.Popen(cmd, stdin=subprocess.DEVNULL); root = psutil.Process(p.pid)
per, top = {}, dict(held=0, asked=0, at_held=[], at_asked=[])
def label(q):
    args = q.cmdline()[1:]; script = next((os.path.basename(a) for a in args if a.endswith((".py", ".mjs"))), "")
    return f"{q.name()} {script}".strip()
while p.poll() is None:
    now = {}
    try: procs = [root] + root.children(recursive=True)
    except psutil.Error: break
    for q in procs:
        try: i = q.memory_info(); k = label(q)
        except psutil.Error: continue
        h, a = now.get(k, (0, 0)); now[k] = (h + i.rss, a + getattr(i, "private", i.vms))
    for k, (h, a) in now.items():
        x = per.setdefault(k, dict(held=0, asked=0, first=round(time.time() - t0))); x["held"] = max(x["held"], h); x["asked"] = max(x["asked"], a); x["last"] = round(time.time() - t0)
    for key, i in (("held", 0), ("asked", 1)):
        s = sum(v[i] for v in now.values())
        if s > top[key]: top[key] = s; top["at_" + key] = sorted(now)
    json.dump(dict(seconds=round(time.time() - t0), top=top, per=per), open(out, "w"), indent=1); time.sleep(1)
G = 2 ** 30
print(f"exit {p.returncode}  {time.time() - t0:.0f} s  all together: most held {top['held'] / G:.2f} GB, most asked {top['asked'] / G:.2f} GB")
for k, x in sorted(per.items(), key=lambda z: -z[1]["held"]):
    if x["held"] > .2 * G: print(f"  {k:40} held {x['held'] / G:5.2f}  asked {x['asked'] / G:5.2f}  from {x['first']} s to {x['last']} s")
sys.exit(p.returncode)
