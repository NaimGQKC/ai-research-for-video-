"""Social clip, step 3: the lips of the lines that show the face.  musetalk python.   lips.py plan DIR   |   lips.py paste DIR LINE      (the drawing itself: harness/eval/profile_latentsync.py on DIR/lips.json)
plan: chooses for every face line the calmest stretch of the person's footage that is not used yet (or story["from"][line]) and cuts it to a length that wastes no frames: the lip model works in blocks of 16 whose borders move by 8, and adds 2 frames."""
import json, os, subprocess, sys
R = "C:/Users/anaim/ai-research-for-video-/harness/"; sys.path[:0] = [R + "product/seam", R + "product", R + "eval"]
import cv2, numpy as np
import p32_render as p
cmd, D = sys.argv[1:3]; ST = json.load(open(D + "/story.json", encoding="utf-8")); z = np.load(f"{p.DUMP}/{ST.get('person', 'me45')}.npz"); LM = z["real_lm"].astype(float); N = len(LM); AF = "loudnorm=I=-16:TP=-1.5,adelay=120:all=1,apad=whole_dur={d}"
dur = lambda f: float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
if cmd == "plan":
    lines = list(dict.fromkeys(h["at"][0] for h in ST["shots"] if h["show"] == "face")); tail = {s["id"]: s.get("tail", ST.get("tail", .1)) for s in ST["scenes"]}; w = np.linalg.norm(LM[:, 0] - LM[:, 16], axis=1); nose = LM[:, 30]; yaw = (nose[:, 0] - LM[:, 0, 0]) / (LM[:, 16, 0] - LM[:, 0, 0])
    mv = np.r_[0, np.linalg.norm(np.diff(nose, axis=0), axis=1)] / w * 100; cost = mv + 12 * np.clip(abs(yaw - .45) - .06, 0, None); used = np.zeros(N, bool); out, plan = [], {}
    need = {l: int(np.ceil((.12 + dur(f"{D}/{l}.wav") + tail[l]) * 25)) for l in lines}
    for l in sorted(lines, key=lambda l: -need[l]):   # the longest line chooses first
        n = -(-(need[l] + 10) // 16) * 16 - 10; c = np.convolve(cost, np.ones(n) / n, "valid"); u = np.convolve(used, np.ones(n), "valid") > .5; a = ST.get("from", {}).get(l); a = int(np.argmin(np.where(u, 1e9, c))) if a is None else a; b = a + n; assert b <= N and (l in ST.get("from", {}) or not u[a]), "not enough footage"
        used[a:b] = True; v, s = f"{D}/{l}_in.mp4", f"{D}/{l}_in.wav"; subprocess.run([p.FF, "-y", "-v", "error", "-i", f"{D}/{l}.wav", "-af", AF.format(d=n / 25), "-t", str(n / 25), "-ac", "1", "-ar", "16000", s], check=True)
        subprocess.run([p.FF, "-y", "-v", "error", "-i", str(z["video"]), "-vf", f"select=between(n\\,{a}\\,{b - 1}),setpts=N/25/TB", "-an", "-r", "25", "-c:v", "libx264", "-crf", "8", "-pix_fmt", "yuv420p", v], check=True); assert int(cv2.VideoCapture(v).get(7)) == n
        L = LM[a:b, 48:68]; g = np.linalg.norm(L[:, 13:16] - L[:, [19, 18, 17]], axis=2).mean(1) / np.linalg.norm(L[:, 0] - L[:, 6], axis=1); ok = np.where(g >= np.quantile(g, .8))[0]; far = lambda k: (lambda f: int(f[np.argmin(abs(f - k))]) if len(f) else int(ok[np.argmax(abs(ok - k))]))(ok[abs(ok - k) >= 15])
        plan[l] = dict(a=a, n=n, need=need[l]); out.append(dict(steps=7, plan={"ts": [999, 795, 645, 500, 343, 173, 24], "solver": "dpm"}, guidance=1.5, seq_cfg=True, vae_slicing=True, frames=16, cache_face=True, mask_paste=True, hq_encode=True, fast_save=True, video=v, audio=s, ref_map=[far(k) for k in range(n)], windows="shift", name=f"soc_{os.path.basename(D)}_{l}")); print(l, "frames", a, "to", b, "needed", need[l], f"calm {cost[a:b].mean():.2f}")
    out.sort(key=lambda c: -len(c["ref_map"])); json.dump(out, open(D + "/lips.json", "w")); json.dump(plan, open(D + "/plan.json", "w"))
else:
    l = sys.argv[3]; P = json.load(open(D + "/plan.json"))[l]; r = np.load(p.W + f"runs/soc_{os.path.basename(D)}_{l}/raw.npz"); F, M = r["faces"], r["mats"]; c = cv2.VideoCapture(f"{D}/{l}_in.mp4"); n = P["need"]; src = [c.read()[1] for _ in range(n)]; H, w0 = src[0].shape[:2]; d = dict(frames=src, res=np.zeros(n), real_lm=z["real_lm"][P["a"]:P["a"] + n]); assert len(F) >= n
    o = np.load; np.load = lambda *_, **__: {"faces": F, "mats": M}; V = p.render_ls(d, "x", "x", face=True); np.load = o; p.write(f"{D}/{l}_face.mp4", V, (w0, H), f"{D}/{l}_in.wav", 14); print("face clip", l, n)
