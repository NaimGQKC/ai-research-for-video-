"""Voice likeness (doc 58, trial 5): cosine between a take and the owner's real recording, with the speaker network inside the Qwen3-TTS file (ECAPA-TDNN, no download).  voice_like.py [WAV...]   CPU.
Without files: the 14 takes the owner judged, and the share of good/not-good pairs in the right order."""
import struct, sys, librosa, numpy as np, torch, torch.nn.functional as F
V = "C:/Users/anaim/ai-video-work/voice/"; G = V + "models/qwen3-tts-12hz-1.7b-base-q8_0_v2.gguf"
def weights():
    f = open(G, "rb"); r = lambda t: struct.unpack("<" + t, f.read(struct.calcsize("<" + t)))[0]; s = lambda: f.read(r("Q")); C = {0: "B", 1: "b", 2: "H", 3: "h", 4: "I", 5: "i", 6: "f", 7: "?", 10: "Q", 11: "q", 12: "d"}; al = 32
    def v(t):
        if t == 8: return s()
        if t == 9: u, n = r("I"), r("Q"); return [v(u) for _ in range(n)]
        return r(C[t])
    assert f.read(4) == b"GGUF"; r("I"); nt, nk = r("Q"), r("Q")
    for _ in range(nk):
        k = s(); x = v(r("I")); al = x if k == b"general.alignment" else al
    T = [(s().decode(), [r("Q") for _ in range(r("I"))], r("I"), r("Q")) for _ in range(nt)]; base = (f.tell() + al - 1) // al * al; W = {}
    for n, d, t, o in T:
        if n.startswith("_audiocpp."):   # names too long for the file format: the 7 small convolutions of blocks 1 to 3, bias then weight, in file order
            j = int(n[10:]); b, j = next(((b, j - a) for b, a in ((1, 6), (2, 28), (3, 50)) if a <= j < a + 14), (0, 0))
            if not b: continue
            n = f"speaker_encoder.blocks.{b}.res2.{j // 2}.conv." + ("weight" if j % 2 else "bias"); assert len(d) == (3 if j % 2 else 1)
        if "speaker_encoder" not in n: continue
        assert t == 30, (n, t); f.seek(base + o); a = np.frombuffer(f.read(2 * int(np.prod(d))), np.uint16).astype(np.uint32) << 16; W[n.split("speaker_encoder.")[1]] = torch.from_numpy(a.view(np.float32).reshape(d[::-1]).copy())
    return W
W = weights(); used = set()
def conv(x, n, d=1):
    used.update((n + ".weight", n + ".bias")); w = W[n + ".weight"]; p = d * (w.shape[-1] - 1) // 2; return F.conv1d(F.pad(x, (p, p), mode="reflect") if p else x, w, W[n + ".bias"], dilation=d)
def embed(y):
    y = torch.from_numpy(y)[None]; y = F.pad(y[None], (384, 384), mode="reflect")[0]; S = torch.stft(y, 1024, 256, 1024, torch.hann_window(1024), center=False, return_complex=True).abs().pow(2).add(1e-9).sqrt()
    x = torch.log(torch.clamp(torch.from_numpy(librosa.filters.mel(sr=24000, n_fft=1024, n_mels=128, fmin=0, fmax=12000)) @ S, min=1e-5)); x = F.relu(conv(x, "blocks.0.conv")); H = []
    for b in (1, 2, 3):
        q = f"blocks.{b}."; h = F.relu(conv(x, q + "tdnn1.conv")); out, prev = [], None
        for i, c in enumerate(h.chunk(8, 1)):
            if i: prev = F.relu(conv(c if prev is None else c + prev, f"{q}res2.{i - 1}.conv", b + 1)); c = prev
            out.append(c)
        h = F.relu(conv(torch.cat(out, 1), q + "tdnn2.conv")); h = h * torch.sigmoid(conv(F.relu(conv(h.mean(2, keepdim=True), q + "se_block.conv1")), q + "se_block.conv2")); x = x + h; H.append(x)
    x = F.relu(conv(torch.cat(H, 1), "mfa.conv")); m, s = x.mean(2, keepdim=True), x.var(2, unbiased=False, keepdim=True).clamp(1e-12).sqrt(); a = torch.softmax(conv(torch.tanh(F.relu(conv(torch.cat([x, m.expand_as(x), s.expand_as(x)], 1), "asp.tdnn.conv"))), "asp.conv"), 2)
    m = (a * x).sum(2, keepdim=True); s = (a * (x - m) ** 2).sum(2, keepdim=True).clamp(1e-12).sqrt(); return F.normalize(conv(torch.cat([m, s], 1), "fc")[0, :, 0], dim=0).numpy()
def wav(p): return librosa.load(p, sr=24000)[0].astype(np.float32)
if __name__ == "__main__":
    torch.set_num_threads(3); y = wav(V + "ref/full24.wav"); n = 8 * 24000; P = [embed(y[i:i + n]) for i in range(0, len(y) - n + 1, n)]; assert used == set(W), set(W) - used
    c = lambda e, Q: float(e @ (m := np.mean(Q, 0)) / np.linalg.norm(m)); print("real, each 8 s against the other parts:", " ".join(f"{c(e, P[:i] + P[i + 1:]):.3f}" for i, e in enumerate(P)))
    if sys.argv[1:]: [print(f"{c(embed(wav(p)), P):.3f} {p}") for p in sys.argv[1:]]; sys.exit()
    good = ["ref_calm_11", "take_calm_13", "take_calm_14", "take_calm_17", "take_calm_18", "hook_worry_24"]; bad = ["ref_calm_12", "take_calm_15", "take_calm_16", "hook_excited_22", "hook_excited_24", "hook_surprise_21", "hook_surprise_24", "hook_worry_22"]
    S = {k: c(embed(wav(f"{V}out/{k}.wav")), P) for k in good + bad}
    for k in sorted(S, key=S.get, reverse=True): print(f"{S[k]:.3f} {'good' if k in good else 'NOT '} {k}")
    r = lambda g, b: (sum((S[a] > S[z]) + .5 * (S[a] == S[z]) for a in g for z in b), len(g) * len(b)); print("right order, all:", r(good, bad), "calm script only:", r(good[:5], bad[:3])); print("other voices, cosyvoice en/es/fr:", *[f"{c(embed(wav(V + f'out/c_{l}_11.wav')), P):.3f}" for l in ("en", "es", "fr")])
