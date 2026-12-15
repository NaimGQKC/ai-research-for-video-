"""Transcribe wav files with Whisper (transformers) so the closure metric has a script to align.
Usage: python transcribe.py MODEL LANG out.json a.wav b.wav ...   (e.g. openai/whisper-small es out.json x.wav)"""
import json, sys, numpy as np
from scipy.io import wavfile
from transformers import pipeline
model, lang, out, files = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
asr = pipeline("automatic-speech-recognition", model=model, chunk_length_s=30, device=-1)
res = {}
for f in files:
    sr, x = wavfile.read(f); x = x.astype(np.float32) / 32768.0
    res[f] = asr({"raw": x, "sampling_rate": sr}, generate_kwargs={"language": lang, "task": "transcribe"})["text"].strip()
    print(f, "->", res[f], flush=True)
json.dump(res, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
