"""The voice recipe of doc 58: text in, checked take out.  latentsync16 python.   voice_take.py OUT.wav "TEXT" [--seed 1] [--tries 6] [--slim]
6-bit Qwen3-TTS, calm + lively sample, joined pieces (stateful, 12 frames); redone while a word is wrong (Whisper small, 8 bits) or the voice is under 0.60 (CAM++); 10 ms fades."""
import os, sys; sys.path.append(os.path.dirname(os.path.abspath(__file__))); import tv_paths
import difflib
import argparse, os, re, subprocess, sys, time, wave, numpy as np, torch
R, W = tv_paths.REPO + "harness/", tv_paths.WORK; D = W + "voice/"; sys.path[:0] = [R + "eval", R + "product"]
import number_es, voice_cam as C, shrink_whisper as S; from transformers import WhisperProcessor
from transformers.models.whisper.english_normalizer import BasicTextNormalizer, EnglishTextNormalizer
def make(text, out, seed, slim):
    c = [D + ("bin/slim/" if slim else "bin/cuda/") + "audiocpp_cli.exe", "--task", "clon", "--family", "qwen3_tts", "--model", D + "models/qwen3-tts-q6k.gguf", "--backend", "cpu" if slim else "cuda", "--threads", "8", "--text", text, "--voice-ref", D + "ref/me_both.wav",
         "--reference-text", open(D + "ref/me_both.txt", encoding="utf-8").read().strip(), "--language", "English", "--seed", str(seed), "--mode", "streaming", "--request-option", "stream_chunk_policy=fixed", "--request-option", "stream_frames_per_event=12", "--session-option", "qwen3_tts.stream_decoder=stateful", "--out", out]
    subprocess.run(c, check=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=600)
def fade(f, ms=10):
    w = wave.open(f); p = w.getparams(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32); w.close(); assert p.nchannels == 1 and p.sampwidth == 2; n = p.framerate * ms // 1000; r = np.linspace(0, 1, n); x[:n] *= r; x[-n:] *= r[::-1]
    w = wave.open(f, "wb"); w.setparams(p); w.writeframes(x.round().astype(np.int16).tobytes()); w.close()
SPELT = dict(mum="mom", mums="moms", mummy="mommy", okay="ok")   # one word, two spellings: the check writes the American one
def same(N, heard, text):
    """Were the right words said?  Two things only a reader can tell apart count as right: where a word ends ("the mall" / "them all") and how a name is spelled ("Macefield" / "Maysfield")."""
    a, b = ([SPELT.get(x, x) for x in N(t).split()] for t in (heard, text))
    if "".join(a) == "".join(b): return True
    names = {x for w in re.findall(r"(?<![.?!:¿¡] )(?<!^)\b[A-ZÁÉÍÓÚÑ][\w'’-]{3,}", text) for x in N(w).split()}
    made = {x for w in re.findall(r"\b[A-Z][a-z]+[A-Z]\w+", text) for x in N(w).split()}   # HeyGen, YouTube: a name wherever it stands; it may be heard as two words ("Hey Jen")
    if made and len(a) >= len(b):
        for i, y in enumerate(b):
            if y in made and i < len(a) and a[i] != y:
                for k in (1, 2, 3):
                    x = "".join(a[i:i + k])
                    if x[0] == y[0] and difflib.SequenceMatcher(None, x, y).ratio() >= .8: a[i:i + k] = [y]; break
    return len(a) == len(b) and all(x == y or (y in names and x[0] == y[0] and abs(len(x) - len(y)) < 2 and difflib.SequenceMatcher(None, x, y).ratio() >= .7) for x, y in zip(a, b))
class Check:
    def __init__(s, lang="en", own=None, dev=os.environ.get("CHECK_DEV", "cpu")):   # own: the recording to compare with, for a person whose sample is in the language of the video (doc 86)
        s.lang, s.dev = lang, dev
        s.P = WhisperProcessor.from_pretrained(S.SRC); s.M = S.load(W + "small/whisper_small_q8.pt"); s.M = s.M.float() if dev == "cpu" else s.M.half().to(dev); s.N = (lambda t, n=EnglishTextNormalizer(s.P.tokenizer.english_spelling_normalizer): n(re.sub(r"\ba (?=(hundred|thousand|million)\b)", "one ", t, flags=re.I))) if lang == "en" else (lambda t, n=BasicTextNormalizer(remove_diacritics=True): n(number_es.words(t))); s.me = C.mean(C.parts(C.wav(own or D + "ref/full24.wav")))   # on the processor: no graphics memory.  full24 is the recording of the person the tool was built with; nobody else has it
    def __call__(s, f, text, own=None):   # own: the recording this one take is compared with
        s.other = getattr(s, "other", {}); own and own not in s.other and s.other.update({own: C.mean(C.parts(C.wav(own)))})
        y = C.wav(f)
        with torch.no_grad(): h = s.P.batch_decode(s.M.generate(s.P(y, sampling_rate=16000, return_tensors="pt").input_features.to(s.M.device, s.M.dtype), task="transcribe", language=s.lang), skip_special_tokens=True)[0].strip()
        return same(s.N, h, text), float(C.embed(y) @ (s.other[own] if own else s.me)), h
if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("out"); a.add_argument("text"); a.add_argument("--seed", type=int, default=1); a.add_argument("--tries", type=int, default=6); a.add_argument("--slim", action="store_true"); a = a.parse_args(); t = time.time(); K = Check(); print(f"checker ready {time.time() - t:.0f} s", flush=True)
    for s in range(a.seed, a.seed + a.tries):
        t = time.time(); make(a.text, a.out, s, a.slim); m = time.time() - t; fade(a.out); ok, like, h = K(a.out, a.text); good = ok and like >= .6
        print(f"seed {s}: made in {m:.0f} s, checked in {time.time() - t - m:.0f} s, words {'right' if ok else 'WRONG: ' + h}, like {like:.2f} -> {'taken' if good else 'again'}", flush=True)
        if good: sys.exit()
    sys.exit("no good take: " + a.out)
