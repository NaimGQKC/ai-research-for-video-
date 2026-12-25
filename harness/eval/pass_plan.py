"""P50: own pass plans for LatentSync (doc 57).  A plan = {"ts": [noise steps, high to low], "solver": "ddim" | "dpm"}; the last pass always lands on the clean picture.
ddim: same formula as the stock scheduler.  dpm: DPM-Solver++ (2M), last pass first order (Lu et al.; same as diffusers' lower_order_final).   python pass_plan.py = self test against diffusers"""
import numpy as np, torch
AYS = [999, 850, 736, 645, 545, 455, 343, 233, 124, 24]   # NVIDIA, "Align Your Steps", 10 passes, Stable Diffusion 1.5


def trailing(n): return [int(round(1000 - i * 1000 / n)) - 1 for i in range(n)]
def leading(n): return [i * (1000 // n) + 1 for i in range(n)][::-1]
def ays(n, acp):   # fewer passes from the 10-pass list, evenly spread along it in log noise
    s = np.sqrt((1 - acp) / acp); l = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(AYS)), np.log(s[AYS])); return [int(round(x)) for x in np.interp(l, np.log(s), np.arange(len(s)))]


class Plan:
    def __init__(p, ts, solver, acp, end=None): p.ts, p.solver, p.acp, p.end, p.old = list(ts), solver, np.asarray(acp, np.float64), end, None
    def step(p, eps, t, x):
        i = p.ts.index(int(t)); p.old = p.old if i else None; a = p.acp[int(t)]; b = p.acp[p.ts[i + 1]] if i + 1 < len(p.ts) else 1.0 if p.end is None else p.end; A, S, An, Sn = a ** .5, (1 - a) ** .5, b ** .5, (1 - b) ** .5; e, z = eps.float(), x.float(); d = (z - S * e) / A
        if p.solver == "ddim" or Sn == 0: out = An * d + Sn * e
        else:
            h = np.log(An / Sn) - np.log(A / S); D = d
            if p.old is not None: D = d + (d - p.old[0]) * (h / p.old[1]) / 2
            out = Sn / S * z - An * np.expm1(-h) * D; p.old = (d, h)
        return out.to(x.dtype)


if __name__ == "__main__":
    from diffusers import DDIMScheduler, DPMSolverMultistepScheduler
    c = dict(beta_start=.00085, beta_end=.012, beta_schedule="scaled_linear", num_train_timesteps=1000); D = DDIMScheduler(**c, clip_sample=False, set_alpha_to_one=False, steps_offset=1); acp = D.alphas_cumprod.double().numpy(); x0 = torch.randn(1, 4, 16, 16, generator=torch.Generator().manual_seed(1))
    def net(x, t): a = acp[int(t)]; return (.8 * x + .2 * torch.tanh(x * 2) - a ** .5 * x0 * .5)   # any smooth stand-in for the network
    n = torch.randn(1, 4, 16, 16, generator=torch.Generator().manual_seed(2))
    D.set_timesteps(10); x = n.clone(); y = n.clone(); P = Plan(leading(10), "ddim", acp, end=acp[0]); assert [int(t) for t in D.timesteps] == P.ts, (D.timesteps, P.ts)
    for t in D.timesteps: x = D.step(net(x, t), t, x).prev_sample; y = P.step(net(y, t), t, y)
    print("ddim against stock scheduler, largest difference", float((x - y).abs().max()))
    for name, ts in (("trailing 8", trailing(8)), ("ays 7", ays(7, acp)), ("ays 10", AYS)):
        S = DPMSolverMultistepScheduler(**c, algorithm_type="dpmsolver++", solver_order=2, final_sigmas_type="zero"); S.set_timesteps(timesteps=ts); x = n.clone(); y = n.clone(); P = Plan(ts, "dpm", acp)
        for t in S.timesteps: x = S.step(net(x, t), t, x).prev_sample; y = P.step(net(y, t), t, y)
        print("dpm", name, ts, "largest difference", float((x - y).abs().max()))
