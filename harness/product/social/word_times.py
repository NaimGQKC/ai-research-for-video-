"""Social clip, step 2: when each word is said (for the captions).  latentsync16 python, processor.   word_times.py DIR
The script's own words are laid onto the sound (Whisper small, attention of its alignment heads, time warping, as in openai-whisper's find_alignment), so a caption can never show a misheard word."""
import json, os, sys
R = "C:/Users/anaim/ai-research-for-video-/harness/"; sys.path[:0] = [R + "eval", R + "product"]
import numpy as np, torch, voice_cam as C, shrink_whisper as S; from transformers import WhisperProcessor, WhisperForConditionalGeneration
from transformers.models.whisper.generation_whisper import _dynamic_time_warping as dtw, _median_filter as med
D = sys.argv[1]; P = WhisperProcessor.from_pretrained(S.SRC); M = WhisperForConditionalGeneration.from_pretrained(S.SRC, attn_implementation="eager").eval(); K = P.tokenizer; heads = M.generation_config.alignment_heads; out = {}
for s in json.load(open(D + "/story.json", encoding="utf-8"))["scenes"]:
    y = C.wav(f"{D}/{s['id']}.wav"); n = len(y) / 16000; W = s["say"].split(); T = [K.encode(" " + w, add_special_tokens=False) for w in W]; pre = K.convert_tokens_to_ids(["<|startoftranscript|>", "<|en|>", "<|transcribe|>", "<|notimestamps|>"]); ids = pre + sum(T, []) + [K.eos_token_id]
    with torch.no_grad(): A = M(P(y, sampling_rate=16000, return_tensors="pt").input_features, decoder_input_ids=torch.tensor([ids]), output_attentions=True).cross_attentions
    q = torch.stack([A[l][0, h] for l, h in heads])[:, :, :int(n * 50)]; q = med(q, 7); q = (q - q.mean(-2, keepdim=True)) / (q.std(-2, keepdim=True) + 1e-6); q = q.mean(0)[len(pre) - 1:-1].double().numpy()
    i, j = dtw(-q); t0 = j[np.pad(np.diff(i), (1, 0), constant_values=1).astype(bool)] / 50; b = np.cumsum([0] + [len(x) for x in T]); a, e = t0[b[:-1]], t0[b[1:]]
    r = np.sqrt((y[:len(y) // 320 * 320].reshape(-1, 320) ** 2).mean(1)); loud = r > np.quantile(r, .95) * 10 ** (-16 / 20); L = lambda t: loud[min(int(t * 50), len(loud) - 1)]
    for k in range(len(W)):   # (row k of the attention belongs to the word that comes next, hence the shift by one above)  a start or end that falls into silence is moved to where the voice really begins or stops
        while a[k] < e[k] - .08 and not L(a[k]): a[k] += .02
        while e[k] > a[k] + .08 and not L(e[k] - .02): e[k] -= .02
    out[s["id"]] = [[w, round(float(x), 2), round(float(min(z, n)), 2)] for w, x, z in zip(W, a, e)]; print(s["id"], f"{n:.2f} s", " ".join(f"{w}({x:.2f}-{z:.2f})" for w, x, z in out[s["id"]]))
json.dump(out, open(D + "/words.json", "w", encoding="utf-8"), indent=0)
