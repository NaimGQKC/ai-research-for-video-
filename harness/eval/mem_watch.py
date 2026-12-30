"""How much memory does a command need, with everything it starts?   mem_watch.py OUT.csv -- COMMAND ...
Once a second: the memory held by the command and all its children together.  At the end: the most at any moment and, for each program, its own highest point.  (doc 103: the goal is a laptop with 8 GB, of which Windows leaves about 4.5)"""
import subprocess, sys, time
import psutil
if __name__ == "__main__":
    k = sys.argv.index("--"); t = time.time(); p = subprocess.Popen(sys.argv[k + 1:], stdin=subprocess.DEVNULL); top = psutil.Process(p.pid); most, when, each = 0, 0, {}
    with open(sys.argv[1], "w") as f:
        f.write("second,GB held,biggest program\n")
        while p.poll() is None:
            now = 0; big = (0, "")
            try: L = [top] + top.children(recursive=True)
            except psutil.Error: L = []
            for q in L:
                try:
                    m = q.memory_info(); a = q.cmdline(); name = next((x.replace("\\", "/").split("/")[-1] for x in a[1:] if x.endswith((".py", ".mjs"))), a[0].replace("\\", "/").split("/")[-1])
                    if name == "guard.py" and q.children(): name = "guard"
                    now += m.rss; big = max(big, (m.rss, name)); r = each.setdefault((q.pid, name), [0, 0]); r[0], r[1] = max(r[0], m.peak_wset), time.time() - t
                except (psutil.Error, IndexError): pass
            if now > most: most, when = now, time.time() - t
            f.write(f"{time.time() - t:.0f},{now / 1e9:.2f},{big[1]}\n"); f.flush(); time.sleep(1)
    print(f"exit {p.returncode}, {time.time() - t:.0f} s. Most held at one moment: {most / 1e9:.2f} GB, after {when:.0f} s")
    for (pid, n), (m, e) in sorted(each.items(), key=lambda x: -x[1][0])[:10]: print(f"  {m / 1e9:5.2f} GB  {n}")
    sys.exit(p.returncode)
