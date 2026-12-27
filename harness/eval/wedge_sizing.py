"""Doc 70, part 2: size the candidate first markets and test how much the choice depends on my own scores. No input needed."""
import numpy as np
HEADS = {  # people or firms, US + EU27 unless noted; sources in docs/research/70
 "any small business": 36_207_130 + 33_978_235, "full-time creators (world)": round(67e6 * .04), "estate agents": 1_469_127 + 530_807,
 "lawyers": 863_700 + 675_565, "insurance and finance advisers": 572_600 + 299_400 + 526_192, "marketing agencies": 71_000 + 360_186, "coaches (world)": 122_974}
P = 49 * 12
print(f"heads x $49 a month"); [print(f"  {k:32s} {n:>11,}  ${n * P / 1e9:6.2f}B a year") for k, n in sorted(HEADS.items(), key=lambda z: -z[1])]
us = 1_469_127; sam = us * .75 * .48
print(f"estate agents: everyone {HEADS['estate agents']:,} = ${HEADS['estate agents'] * P / 1e9:.2f}B | US, on social (75%) and AI weekly (48%), taken as independent: {sam:,.0f} = ${sam * P / 1e6:.0f}M | 1% of those: {sam * .01:,.0f} = ${sam * .01 * P / 1e6:.1f}M")
sb = 36_207_130 * .26; print(f"small business: US, uses video marketing (26%): {sb:,.0f} = ${sb * P / 1e9:.1f}B")
v = {p: p * 12 * (1 + r + r * r) for p, r in ((49, .23), (99, .45), (250, .70))}; print("money from one customer in three years if yearly retention stays the same:", {k: round(x) for k, x in v.items()}, f"-> 250 vs 49: {v[250] / v[49]:.1f}x")
m = 13 / 60; print(f"26 s video, 13 min of card time (our laptop's speed): 24 GB card at $0.75/h ${m * .75:.2f}, 4090 at $1.34/h ${m * 1.34:.2f}; HeyGen own twin $2.32/min ${2.32 * 26 / 60:.2f}; Argil $39/25 min ${39 / 25 * 26 / 60:.2f}")
#            own face, posts often, pays today, easy to reach, fits us now, room left   (0-3, MY judgement)
S = {"estate agents": (3, 3, 3, 3, 3, 1), "coaches": (3, 3, 2, 2, 3, 1), "insurance and finance advisers": (3, 2, 1, 2, 1, 2), "lawyers": (2, 1, 1, 2, 2, 2), "any small business": (1, 2, 2, 1, 2, 1),
     "full-time creators": (3, 3, 1, 2, 1, 1), "marketing agencies": (1, 3, 2, 2, 2, 2), "company training": (1, 1, 3, 1, 2, 0), "shop adverts": (0, 3, 3, 2, 1, 0), "live talking avatars": (2, 2, 2, 1, 0, 1)}
N = list(S); M = np.array([S[n] for n in N], float); g = np.random.default_rng(1); T = 20000
def wins(shake):
    w = g.dirichlet(np.ones(6), T); X = M[None] + (g.integers(-shake, shake + 1, (T, *M.shape)) if shake else 0); s = np.einsum("tnc,tc->tn", np.clip(X, 0, 3) * np.ones((T, 1, 1)), w) + g.random((T, len(N))) * 1e-9
    b = np.bincount(s.argmax(1), minlength=len(N)) / T; return ", ".join(f"{N[i]} {b[i]:.0%}" for i in np.argsort(-b)[:4])
print("first place, random weights:", wins(0)); print("first place, random weights and every score shaken by up to 1:", wins(1))
