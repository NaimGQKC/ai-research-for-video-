"""Training a person's voice, step 2 (doc 90): a small add-on (LoRA) for Qwen3-TTS 1.7B Base, on their own pieces.  voice/tune/venv python, graphics card.   voice_learn.py DIR [--steps 300] [--rank 16] [--lr 1e-4]
DIR/pieces.json from voice_pieces.py.  Every step speaks 1 to 3 pieces in a row, in the layout the model meets when it copies a voice (sample, then new line; doc 90), half the time with the text beside the sound and half with the text first.
Keeps the add-on with the lowest error on the held-out pieces: DIR/addon.pt.   voice_learn.py DIR merge OUT_DIR STRENGTH writes a full model."""
import argparse, json, math, os, random, shutil, sys, time
import torch, torch.nn as nn, torch.nn.functional as F
BASE = "C:/Users/anaim/ai-video-work/voice/dl/qwen_base"
class Lora(nn.Module):
    def __init__(s, base, r): super().__init__(); s.base = base; s.a = nn.Parameter(torch.randn(r, base.in_features, device=base.weight.device) / math.sqrt(r)); s.b = nn.Parameter(torch.zeros(base.out_features, r, device=base.weight.device)); s.on = 1.
    def forward(s, x): return s.base(x) + ((x.float() @ s.a.T @ s.b.T) * s.on).to(x.dtype)
def put(t, r, part="both"):
    out = {}
    for root, m, k in (("model", t.model, r), ("code_predictor.model", t.code_predictor.model, max(4, r // 2))):
        if part == "main" and m is not t.model or part == "fine" and m is t.model: continue
        for i, l in enumerate(m.layers):
            for g, names in ((l.self_attn, ("q_proj", "k_proj", "v_proj", "o_proj")), (l.mlp, ("gate_proj", "up_proj", "down_proj"))):
                for n in names: q = Lora(getattr(g, n), k); setattr(g, n, q); out[f"talker.{root}.layers.{i}.{'self_attn' if g is l.self_attn else 'mlp'}.{n}"] = q
    return out
if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("dir"); a.add_argument("merge", nargs="*"); a.add_argument("--steps", type=int, default=300); a.add_argument("--rank", type=int, default=16); a.add_argument("--lr", type=float, default=1e-4); a.add_argument("--part", default="both", help="both | main (which sound, melody) | fine (timbre)"); a.add_argument("--every", type=int, default=25); a.add_argument("--out", default="addon.pt"); a = a.parse_args(); t0 = time.time()
    if a.merge:   # merge OUT STRENGTH
        from safetensors.torch import load_file, save_file; _, out, k = a.merge; S = load_file(BASE + "/model.safetensors"); Z = torch.load(f"{a.dir}/{a.out}", weights_only=True)
        for n, (x, y) in Z["w"].items(): w = S[n + ".weight"]; S[n + ".weight"] = (w.cuda().float() + float(k) * (y.cuda().float() @ x.cuda().float())).to(w.dtype).cpu().contiguous()
        os.makedirs(out, exist_ok=True); shutil.copytree(BASE, out, dirs_exist_ok=True, ignore=shutil.ignore_patterns("model.safetensors")); os.makedirs(out + "/speech_tokenizer", exist_ok=True); shutil.copy(BASE + "/speech_tokenizer/model.safetensors", out + "/speech_tokenizer/model.safetensors"); save_file(S, out + "/model.safetensors", metadata={"format": "pt"}); print(f"merged {len(Z['w'])} layers"); sys.exit()
    from qwen_tts import Qwen3TTSModel; import numpy as np, soundfile as sf
    Q = Qwen3TTSModel.from_pretrained(BASE, device_map="cuda:0", dtype=torch.float16, attn_implementation="sdpa"); M, T = Q.model, Q.model.talker; C, TC = M.config, M.config.talker_config; J = json.load(open(a.dir + "/pieces.json", encoding="utf-8")); D = "cuda:0"
    with torch.no_grad():
        for p in J:
            y, sr = sf.read(p["wav"], dtype="float32"); p["code"] = M.speech_tokenizer.encode([y], sr=sr).audio_codes[0].to(D).long(); p["spk"] = M.extract_speaker_embedding(audio=y, sr=sr).to(D).float(); p["ids"] = Q.processor(text=p["text"], return_tensors="pt")["input_ids"].view(-1).to(D)
        spk = {l: F.normalize(torch.stack([F.normalize(p["spk"].view(-1), dim=0) for p in J if p["lang"] == l and not p["hold"]]).mean(0), dim=0) * torch.stack([p["spk"].norm() for p in J if p["lang"] == l]).mean() for l in {p["lang"] for p in J}}
        role = Q.processor(text="<|im_start|>assistant\n", return_tensors="pt")["input_ids"].view(-1).to(D)
    M.speech_tokenizer = None; M.speaker_encoder = None; torch.cuda.empty_cache(); M.requires_grad_(False); L = put(T, a.rank, a.part); T.model.gradient_checkpointing_enable({"use_reentrant": False}); T.model.enable_input_require_grads() if hasattr(T.model, "enable_input_require_grads") else None
    te = lambda i: T.text_projection(T.get_text_embeddings()(i)); ce = lambda i: T.get_input_embeddings()(i); I = lambda *x: torch.tensor(x, device=D); NL = Q.processor(text=" ", return_tensors="pt")["input_ids"].view(-1).to(D)
    def loss(ps, stream, both=False):
        code = torch.cat([p["code"] for p in ps]); l = ps[0]["lang"]; txt = torch.cat(sum([[p["ids"], NL] for p in ps], [])[:-1]); n = len(code); pad = te(I(C.tts_pad_token_id)); lang = TC.codec_language_id[{"en": "english", "es": "spanish"}[l]]
        pre = torch.cat([ce(I(TC.codec_think_id, TC.codec_think_bos_id, lang, TC.codec_think_eos_id)), spk[l].to(pad.dtype)[None], ce(I(TC.codec_pad_id))]); pre = pre + torch.cat([pad.expand(5, -1), te(I(C.tts_bos_token_id))])
        t = torch.cat([te(txt), te(I(C.tts_eos_token_id))]); c = ce(code[:, 0]) + sum(T.code_predictor.get_input_embeddings()[i - 1](code[:, i]) for i in range(1, 16)); c = torch.cat([ce(I(TC.codec_bos_id)), c])
        if stream: k = max(len(t), len(c)); body = torch.cat([t, pad.expand(k - len(t), -1)])[:len(c)] + c
        else: body = torch.cat([t + ce(I(TC.codec_pad_id)), c + pad])
        x = torch.cat([te(role), pre, body])[None]; o = T(inputs_embeds=x, attention_mask=torch.ones(x.shape[:2], device=D, dtype=torch.long), output_hidden_states=True, use_cache=False); h = o.hidden_states[0][-1][0]; s = x.shape[1] - n - 1   # the place of "begin": it foretells the first sound
        main = F.cross_entropy(o.logits[0, s:s + n + 1].float(), torch.cat([code[:, 0], I(TC.codec_eos_token_id)])); f = lambda d: F.cross_entropy(T.forward_sub_talker_finetune(code, h[s + d:s + d + n])[0].float().reshape(-1, T.code_predictor.config.vocab_size), code[:, 1:].reshape(-1)); return (main, f(0), f(1)) if both else (main, f(0))
    H = [p for p in J if p["hold"]]; TR = [p for p in J if not p["hold"]]; P = [w for q in L.values() for w in (q.a, q.b)]; print(f"ready {time.time() - t0:.0f} s, {len(L)} layers, {sum(w.numel() for w in P) / 1e6:.1f} million numbers to learn, {len(TR)} pieces, {len(H)} held out", flush=True)
    def test(ps):
        with torch.no_grad(): return [sum(z) / len(ps) / 2 for z in zip(*[[float(v) for v in loss([p], s)] for p in ps for s in (0, 1)])]
    with torch.no_grad(): print("which place belongs to the finer sounds (lower is right): before, at", [round(float(v), 3) for v in loss([H[0]], 1, True)[1:]])
    opt = torch.optim.AdamW(P, lr=a.lr, weight_decay=.01); G = torch.amp.GradScaler("cuda", init_scale=1024); random.seed(0); torch.manual_seed(0); best = (9e9,); by = {l: [p for p in TR if p["lang"] == l] for l in {p["lang"] for p in TR}}; b0 = test(H); print(f"step 0: held-out {b0[0]:.3f} + {b0[1]:.3f}, own {[round(v, 3) for v in test(TR)]}", flush=True); best = (sum(b0), 0); t1 = time.time()
    for k in range(1, a.steps + 1):
        l = random.choices(list(by), [sum(p["seconds"] for p in v) for v in by.values()])[0]; ps = random.sample(by[l], min(len(by[l]), random.choice((1, 2, 2))))
        while sum(p["seconds"] for p in ps) > 17: ps.pop()
        for g in opt.param_groups: g["lr"] = a.lr * min(1, k / 10)
        m, f = loss(ps, random.random() < .5); G.scale(m + f).backward(); G.unscale_(opt); torch.nn.utils.clip_grad_norm_(P, 1.); G.step(opt); G.update(); opt.zero_grad(set_to_none=True)
        if k % a.every == 0:
            z = test(H); print(f"step {k}: held-out {z[0]:.3f} + {z[1]:.3f}, {time.time() - t1:.0f} s", flush=True)
            if sum(z) < best[0]: best = (sum(z), k); torch.save({"w": {n: (q.a.detach().cpu(), q.b.detach().cpu()) for n, q in L.items()}, "step": k}, f"{a.dir}/{a.out}")
    print(f"kept step {best[1]}, peak {torch.cuda.max_memory_allocated() / 2 ** 30:.2f} GB, all {time.time() - t0:.0f} s")
