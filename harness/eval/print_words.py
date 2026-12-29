"""Words read right and likeness to the sample: today's voice against "voice print only" (less memory, doc 103), 10 lines x 3 seeds each, graphics card.   latentsync16 python.
Pass for a way, set before: at least 28 of 30 with the words right (doc 58's mark). The owner's ear decides likeness."""
import json, os, sys
R = "C:/Users/anaim/ai-research-for-video-/harness/"; sys.path[:0] = [R + "eval", R + "product", R + "product/social"]; W = "C:/Users/anaim/ai-video-work/"; T = W + "print_words/"; os.makedirs(T, exist_ok=True)
os.environ["CHECK_DEV"] = "cuda"
import voice_lines as V, voice_take as K, voice_cam as C
LINES = ["This word can cost you money.", "She sold the flat in one weekend, and she never cleaned the windows.", "Nobody reads the second line of your listing.", "Here is what the good agents do differently.",
         "They tested it on forty homes, and the empty ones sat for months.", "He paid the deposit before he saw the roof.", "Ask your neighbour what they paid last spring.", "The lift has been broken since October, and nobody said a word.",
         "You would not buy a car without opening the door.", "Three things happened the week we lowered the price."]
M = W + "voice/models/"; WAYS = {"today": ("qwen3-tts-q6k.gguf", ""), "print": ("qwen3-tts-q6k.gguf", "1"), "print_q4": ("qwen3-tts-q4k.gguf", "1")}
check = K.Check("en"); own = C.mean(C.parts(C.wav(W + "voice/ref/me_both.wav")))
for way, (model, only) in WAYS.items():
    os.environ["VOICE_PRINT"] = only; right, like = 0, []
    with V.Server("en", "me_both", M + model) as say:
        for i, line in enumerate(LINES):
            for seed in (1, 2, 3):
                f = f"{T}{way}_{i}_{seed}.wav"; say(line, f, seed); K.fade(f); ok, _, heard = check(f, line); right += ok; like.append(float(C.embed(C.wav(f)) @ own))
                if not ok: print(f"  {way} line {i} seed {seed} heard: {heard}", flush=True)
    print(f"RESULT {way:9} words right {right} of 30   likeness {sum(like) / 30:.2f}", flush=True)
