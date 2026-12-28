"""Trial 37 (doc 87, part B): do the voice checks give the same verdict on the graphics card as on the processor?  latentsync16 python.
p84_checker.py run cpu|cuda OUT.json [K/N]   (K/N: only that share of the takes, so the slow processor side can run in parts)   |   p84_checker.py table CPU.json[,CPU2.json...] GPU.json"""
import glob, json, os, sys, time; sys.path[:0] = ["C:/Users/anaim/ai-research-for-video-/harness/eval", "C:/Users/anaim/ai-research-for-video-/harness/product"]
import numpy as np, torch
W = "C:/Users/anaim/ai-video-work/"
def takes():   # every take of the finished stories with the line it should say
    out = []
    for d in sorted(glob.glob(W + "social/*/takes")):
        d = os.path.dirname(d).replace("\\", "/"); S = json.load(open(d + "/story.json", encoding="utf-8")); T = {s["id"]: s["say"] for s in S["scenes"] if s.get("say")}
        for f in sorted(glob.glob(d + "/takes/*.wav")):
            i = os.path.basename(f).rsplit("_", 1)[0]
            if i in T and os.path.getsize(f) > 30000: out.append((f.replace("\\", "/"), S.get("lang", "en"), T[i]))
    es, en = [x for x in out if x[1] == "es"], [x for x in out if x[1] == "en"]; return es + en[::max(1, len(en) // 150)]   # all Spanish ones, about 150 English ones
if __name__ == "__main__":
    if sys.argv[1] == "run":
        dev, o = sys.argv[2:4]; k, n = map(int, (sys.argv[4] if len(sys.argv) > 4 else "0/1").split("/")); J = takes()[k::n]; torch.set_num_threads(max(2, 12 // n)); import voice_take as V, p69_accent as A; t0 = time.time(); K = {l: V.Check(l, dev=dev) for l in ("en", "es")}; E = A.Ear(dev); print(len(J), "takes, ready", round(time.time() - t0), "s", flush=True); R = {}
        for f, l, t in J:
            a = time.time(); ok, like, h = K[l](f, t); b = time.time(); th = -1.
            if l == "es": q = A.places(A.letters(t), E(V.C.wav(f)))[0]; th = sum(z[:1] in ("θ", "ð") for z in q) / len(q) if q else 1.
            R[f] = [bool(ok), like, th, b - a, time.time() - b, h, l]
        json.dump(R, open(o, "w", encoding="utf-8"), ensure_ascii=False); print("done", round(time.time() - t0), "s", "peak MiB", round(torch.cuda.max_memory_allocated() / 2**20) if dev != "cpu" else "")
    else:
        C = {}; [C.update(json.load(open(f, encoding="utf-8"))) for f in sys.argv[2].split(",")]; G = json.load(open(sys.argv[3], encoding="utf-8")); X = [f for f in G if f in C]
        for l in ("en", "es"):
            x = [f for f in X if G[f][6] == l]; same = [C[f][0] == G[f][0] for f in x]; print(l, "takes", len(x), "right on processor", sum(C[f][0] for f in x), "| same verdict", f"{sum(same)}/{len(x)} = {np.mean(same):.3f}", "| same text", sum(C[f][5] == G[f][5] for f in x), "| seconds a take", f"{np.mean([C[f][3] + C[f][4] for f in x]):.2f} -> {np.mean([G[f][3] + G[f][4] for f in x]):.2f}")
            if l == "es": d = np.array([abs(C[f][2] - G[f][2]) for f in x]); print("   accent share within 0.05:", f"{(d <= .05).mean():.3f}", "largest difference", d.max().round(2))
            for f in x:
                if C[f][0] != G[f][0]: print("   differs", os.path.basename(os.path.dirname(os.path.dirname(f))), os.path.basename(f), "processor", C[f][0], "card", G[f][0])
