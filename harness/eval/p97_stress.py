"""Doc 110, question A: does our own measure hear the stressed word?  StressTest (CC BY-NC, tests only), 218 recordings of 101 sentences.
latentsync16 python:  p97_stress.py times DIR   then   p97_stress.py score DIR      DIR holds st.json and st/N.wav"""
import json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/"); sys.path[:0] = [R + "/product/social", R + "/eval", R + "/product"]
import numpy as np
def one(a): import stress; f, T = a; return stress.raw(f, T).tolist()
if __name__ == "__main__":
    cmd, D = sys.argv[1:3]; L = json.load(open(D + "/st.json", encoding="utf-8"))
    if cmd == "times":
        import voice_take as V, word_times as W
        K = V.Check("en"); T = {}
        for r in L: T[r["n"]] = W.times(K.P, K.M, f"{D}/st/{r['n']}.wav", r["transcription"])
        json.dump(T, open(D + "/times.json", "w")); del K
        from concurrent.futures import ProcessPoolExecutor as E
        with E(8) as x: json.dump(dict(zip(T, x.map(one, [(f"{D}/st/{n}.wav", t) for n, t in T.items()], chunksize=4))), open(D + "/raw.json", "w"))
        print(len(T), "recordings measured")
    else:
        import stress
        raw, T = (json.load(open(f"{D}/{x}.json")) for x in ("raw", "times")); G = {}
        for r in L: G.setdefault(r["transcription_id"], []).append(r)
        def z(n, w):
            Q = np.array(raw[str(n)]); Q[:, 2] = np.log(np.maximum(Q[:, 2], .03)); return ((Q - np.median(Q, 0)) / (Q.std(0) + 1e-6)) @ np.array(w, float) / sum(w)
        def pairs(w):
            out = []
            for g, rs in G.items():
                for i, a in enumerate(rs):
                    for b in rs[i + 1:]:
                        A, B = set(a["stress_pattern"]["indices"]), set(b["stress_pattern"]["indices"]); A, B = A - B, B - A
                        if not A or not B or a["transcription"].split() != b["transcription"].split(): continue
                        x, y = z(a["n"], w), z(b["n"], w)
                        if max(A | B) >= len(x): continue
                        m = lambda v, S: np.mean([v[k] for k in S]); out.append((g, m(x, A) - m(x, B) > m(y, A) - m(y, B)))
            return out
        rng = np.random.default_rng(1)
        for name, w in (("all three", (1, 1, 1)), ("pitch only", (1, 0, 0)), ("loudness only", (0, 1, 0)), ("length only", (0, 0, 1))):
            P = pairs(w); ids = sorted({g for g, _ in P}); by = {g: [o for h, o in P if h == g] for g in ids}
            bs = [np.mean(sum((by[ids[k]] for k in rng.integers(0, len(ids), len(ids))), [])) for _ in range(2000)]
            top = np.mean([int(np.argmax(z(r["n"], w))) in r["stress_pattern"]["indices"] for r in L]); last = np.mean([len(r["transcription"].split()) - 1 in r["stress_pattern"]["indices"] for r in L]); ch = np.mean([len(r["stress_pattern"]["indices"]) / len(r["transcription"].split()) for r in L])
            print(f"{name:14} pairs right {np.mean([o for _, o in P]):.3f} (95 % {np.quantile(bs, .025):.3f} to {np.quantile(bs, .975):.3f}), n {len(P)} pairs, {len(ids)} sentences | the word that stands out most is a stressed one {top:.3f} (chance {ch:.3f}, always the last word {last:.3f})")
