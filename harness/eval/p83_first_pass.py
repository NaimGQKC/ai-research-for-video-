"""P83 step 1 (doc 87, part C): can the first pass of the lip network be looked up from a person's earlier videos?  musetalk python.
p83_first_pass.py jobs JOBS.json       same footage, the sound of several finished stories, only the first pass (run with profile_latentsync.py)
p83_first_pass.py table                each story held out once: its sound differences guessed from the others"""
import json, os, sys, numpy as np, torch
W = "C:/Users/anaim/ai-video-work/"; O = W + "p83/"; ST = ["v14", "v15", "v16", "v17", "v15es", "v18es"]; MOUTH = (slice(36, 57), slice(20, 45))   # latent rows and columns of 64: mouth and chin inside the redrawn area
if sys.argv[1] == "jobs":
    os.makedirs(O, exist_ok=True); b = json.load(open(W + "social/v18es/lips.json"))[0]; json.dump([dict(b, audio=f"{W}social/{s}/all_in.wav", name=f"p83_{s}", first_dump=f"{O}{s}.pt") for s in ST if not os.path.exists(f"{O}{s}.pt")], open(sys.argv[2], "w"))
else:
    dev = "cuda" if torch.cuda.is_available() else "cpu"; X = {s: torch.load(f"{O}{s}.pt") for s in ST if os.path.exists(f"{O}{s}.pt")}; N = {s: json.load(open(f"{W}social/{s}/plan.json"))["all"]["n"] for s in X}   # frames beyond the story's own sound are silence: left out
    n = {s: min(N[s], X[s]["d"].shape[1]) for s in X}; D = {s: X[s]["d"][:, :n[s], MOUTH[0], MOUTH[1]].permute(1, 0, 2, 3).float().reshape(n[s], -1).to(dev) for s in X}; E = {s: X[s]["e"][:n[s]].float().reshape(n[s], 50, -1).to(dev) for s in X}
    def feat(tr):   # sound of a frame: the 50 time steps joined, shortened to 128 numbers learnt on the other stories only
        A = torch.cat([E[s].flatten(1) for s in tr]); m = A.mean(0); _, S, V = torch.pca_lowrank(A - m, 128, center=False); return lambda x: (x.flatten(1) - m) @ V
    print("story frames | R2 of: mean difference only, nearest 1, 4, 8, 16, ridge | R2 per frame, worst tenth, 8 nearest"); tot = []
    for h in X:
        tr = [s for s in X if s != h]; f = feat(tr); A = torch.cat([f(E[s]) for s in tr]); Y = torch.cat([D[s] for s in tr]); B, T = f(E[h]), D[h]; my = Y.mean(0); base = ((T - my) ** 2).sum(); r2 = lambda P: float(1 - ((T - P) ** 2).sum() / base); zero = float(1 - (T ** 2).sum() / base)
        C = torch.cdist(B, A); w, i = C.topk(16, largest=False); G = {k: Y[i[:, :k]].mean(1) for k in (1, 4, 8, 16)}; best = None
        ym = Y - my; am = A.mean(0); As = A - am; H = As.T @ As; lam = H.diag().mean(); R = my + (B - am) @ torch.linalg.solve(H + .1 * lam * torch.eye(128, device=dev), As.T @ ym)
        row = [r2(G[k]) for k in (1, 4, 8, 16)] + [r2(R)]; fr = 1 - ((T - G[8]) ** 2).sum(1) / ((T - my) ** 2).sum(1); share = float((T - my).pow(2).sum() / T.pow(2).sum()); tot.append(row); print(f"{h:6} {len(T):4} | 0.00 " + " ".join(f"{x:.2f}" for x in row) + f" | {float(fr.quantile(.1)):.2f} | the changing part is {share:.2f} of the whole difference")
    print("mean", np.round(np.mean(tot, 0), 3))
