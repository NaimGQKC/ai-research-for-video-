"""P69: the twelve Spanish sentences, one way after the other.  latentsync16 python, graphics card.   p69_make.py ARM...
qwen_en: owner's English sample with its transcript (trial 1)   qwen_print: only the voice print of it   qwen_spain: sample = a synthetic voice from Spain (test only)   chat_en: Chatterbox Spain pack, owner's English sample   A+cosy / A+tone: the sound of way A changed into the owner's voice"""
import csv, glob, json, os, shutil, subprocess, sys, time
D = "C:/Users/anaim/ai-video-work/voice/"; O = "C:/Users/anaim/ai-video-work/p69/out/"; T = json.load(open(O + "texts.json", encoding="utf-8")); ME = D + "ref/me_both.wav"; MT = open(D + "ref/me_both.txt", encoding="utf-8").read().strip(); SP = "C:/Users/anaim/ai-video-work/p69/alvaro.wav"
def cli(a): r = subprocess.run([D + "bin/cuda/audiocpp_cli.exe", "--backend", "cuda", "--threads", "8", *a], stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="replace", timeout=900); r.returncode and sys.exit(" ".join(a)[:300] + "\n" + (r.stdout + r.stderr)[-1500:])
def many(arm, a):   # all sentences with one start of the program
    d = O + "../b_" + arm; shutil.rmtree(d, ignore_errors=True); os.makedirs(d + "/t"); [open(f"{d}/t/{k}.txt", "w", encoding="utf-8").write(t) for k, t in T.items()]; cli([*a, "--batch-text-dir", d + "/t", "--out-dir", d + "/o"])
    W = sorted(glob.glob(d + "/o/**/*.wav", recursive=True)); assert len(W) == len(T), W
    for k, f in zip(sorted(T), W): shutil.copy(f, O + f"{arm}__{k}.wav")
def boot():   # sentences NOT in the test, so the sample never holds a test sentence
    d = O + "../b_seed"; shutil.rmtree(d, ignore_errors=True); os.makedirs(d + "/t"); X = ["Hoy empezamos despacio, porque hay cosas que merecen paciencia.", "Mi hermano hizo cinco viajes a Valencia y en ninguno lloró de felicidad.", "Entonces cerró la puerta, cogió la chaqueta y se marchó hacia la plaza."]
    [open(f"{d}/t/{k}.txt", "w", encoding="utf-8").write(t) for k, t in enumerate(X)]; cli([*Q, "--voice-ref", SP, "--reference-text", open(SP[:-3] + "txt", encoding="utf-8").read().strip(), "--batch-text-dir", d + "/t", "--out-dir", d + "/a"])
    os.makedirs(d + "/i"); A = sorted(glob.glob(d + "/a/**/*.wav", recursive=True)); [shutil.copy(f, d + f"/i/{k}.wav") for k, f in enumerate(A)]
    for n in range(6): cli(["--task", "vc", "--family", "cosyvoice3", "--model", D + "models/cosyvoice3-q8_0.gguf", "--voice-ref", ME, "--request-option", f"seed={n + 1}", "--batch-audio-dir", d + "/i", "--batch-audio-role", "audio", "--out-dir", f"{d}/o{n}"])
    subprocess.run([sys.executable, os.path.dirname(os.path.abspath(__file__)) + "/p69_accent.py", d + "/pick.csv", *[f"{k}_{n}={f}::{X[k]}" for n in range(6) for k, f in enumerate(sorted(glob.glob(f"{d}/o{n}/**/*.wav", recursive=True)))]], check=True, stdin=subprocess.DEVNULL)
    P = list(csv.DictReader(open(d + "/pick.csv", encoding="utf-8"))); W = []
    for k in range(3): r = max((r for r in P if r["name"][0] == str(k)), key=lambda r: int(r["th"]) / max(1, int(r["places"])) - .2 * int(r["wrong"]) + float(r["like"])); print("sample sentence", k, r["name"], r["th"], "of", r["places"], "like", r["like"]); W.append(sorted(glob.glob(f"{d}/o{r['name'][2]}/**/*.wav", recursive=True))[k])
    subprocess.run(["ffmpeg", "-y", "-v", "error", *sum([["-i", f] for f in W], []), "-filter_complex", "[0]apad=pad_dur=0.25[a];[1]apad=pad_dur=0.25[b];[a][b][2]concat=n=3:v=0:a=1", "-ar", "24000", "-ac", "1", BO], check=True, stdin=subprocess.DEVNULL); open(BO[:-3] + "txt", "w", encoding="utf-8").write(" ".join(X))
B2 = O + "../boot2.wav"
def boot2():   # third round: ten other sentences by the Spain pack with the owner's English sample, three random starts; the four that sound most like Spain and like the owner become the sample
    X = ["Hoy empezamos despacio, porque hay cosas que merecen paciencia.", "Mi hermano hizo cinco viajes a Valencia y en ninguno lloró de felicidad.", "Entonces cerró la puerta, cogió la chaqueta y se marchó hacia la plaza.", "Es difícil decidir cuando conoces a diez personas con razón.", "La ciudad amanece en silencio y yo hago café con calma.", "Gracias por hacerme caso, de verdad, fue una noche fantástica.", "Quizá mañana llueva, pero hacia las doce saldrá el sol.", "Mis vecinos nacieron en Cáceres y crecieron en Barcelona.", "Empecé a cocinar a los quince, con recetas muy sencillas.", "Al principio parecía imposible, luego resultó bastante fácil."]
    d = O + "../b_seed2"; shutil.rmtree(d, ignore_errors=True); os.makedirs(d + "/t"); [open(f"{d}/t/{k}.txt", "w", encoding="utf-8").write(t) for k, t in enumerate(X)]; C = {}
    for n in range(3):
        cli(["--task", "clon", "--family", "chatterbox", "--model", D + "models/chatter_es", "--language", "es", "--seed", str(11 + n), "--session-option", "chatterbox.multilingual_t3=v3", "--voice-ref", ME, "--batch-text-dir", d + "/t", "--out-dir", f"{d}/o{n}"])
        for k, f in enumerate(sorted(glob.glob(f"{d}/o{n}/**/*.wav", recursive=True))): C[f"{k}_{n}"] = f
    subprocess.run([sys.executable, os.path.dirname(os.path.abspath(__file__)) + "/p69_accent.py", d + "/pick.csv", *[f"{a}={f}::{X[int(a[0])]}" for a, f in C.items()]], check=True, stdin=subprocess.DEVNULL)
    P = [r for r in csv.DictReader(open(d + "/pick.csv", encoding="utf-8")) if r["wrong"] == "0"]; P.sort(key=lambda r: -(int(r["th"]) / int(r["places"]) + 2 * float(r["like"]))); use = []
    for r in P: r["name"][0] in [u["name"][0] for u in use] or use.append(r)
    use = use[:4]; [print("sample", u["name"], u["th"], "of", u["places"], "like", u["like"]) for u in use]
    subprocess.run(["ffmpeg", "-y", "-v", "error", *sum([["-i", C[u["name"]]] for u in use], []), "-filter_complex", "".join(f"[{i}]apad=pad_dur=0.25[a{i}];" for i in range(4)) + "[a0][a1][a2][a3]concat=n=4:v=0:a=1", "-ar", "24000", "-ac", "1", B2], check=True, stdin=subprocess.DEVNULL); open(B2[:-3] + "txt", "w", encoding="utf-8").write(" ".join(X[int(u["name"][0])] for u in use))
B3 = O + "../boot3.wav"
def boot3():   # fifth round: the voice copies the mood of its sample, and boot2 is flat (5 semitones, the English sample 12).  Excited sentences, the lively English sample, normal and strong emotion, two random starts; of the clips with every word right, 3 of 4 th places and likeness 0.70 the four with the most melody become the sample
    X = ["¡No te lo vas a creer! Vendieron la casa en cinco días.", "¿En serio? ¡Pero si hace una semana decías justo lo contrario!", "¡Ojo con esto! Porque casi nadie lo hace, y es facilísimo.", "¿Sabes qué pasó? ¡Que apareció el dueño con cien cajas de cerveza!", "¡Es una locura! Quince personas haciendo cola a las diez de la noche.", "Y entonces va y me dice: ¡gracias, me has cambiado la vida!", "¿Quién paga eso? ¡Nadie! Y aun así lo siguen anunciando.", "¡Venga, hazlo ya! Que mañana empieza otra vez la misma historia.", "¡Qué maravilla de cocina! Y mira la luz que entra por la terraza.", "¿Y lo mejor? ¡Que no te cuesta ni un céntimo!"]
    d = O + "../b_seed3"; shutil.rmtree(d, ignore_errors=True); os.makedirs(d + "/t"); [open(f"{d}/t/{k}.txt", "w", encoding="utf-8").write(t) for k, t in enumerate(X)]; C = {}
    for n, (ex, seed) in enumerate(((.5, 21), (.5, 22), (.9, 23), (.9, 24))):
        cli(["--task", "clon", "--family", "chatterbox", "--model", D + "models/chatter_es", "--language", "es", "--seed", str(seed), "--request-option", f"exaggeration={ex}", "--session-option", "chatterbox.multilingual_t3=v3", "--voice-ref", D + "ref/me_lively.wav", "--batch-text-dir", d + "/t", "--out-dir", f"{d}/o{n}"])
        for k, f in enumerate(sorted(glob.glob(f"{d}/o{n}/**/*.wav", recursive=True))): C[f"{k}_{n}"] = f
    A = list(C.items()); print("seeds made", len(A), flush=True); H = os.path.dirname(os.path.abspath(__file__))
    J = [subprocess.Popen([sys.executable, H + "/p69_accent.py", f"{d}/pick{q}.csv", *[f"{a}={f}::{X[int(a[0])]}" for a, f in A[q::2]]], stdin=subprocess.DEVNULL) for q in (0, 1)]; assert not any([j.wait() for j in J])
    sys.path.insert(0, H + "/../product/social"); import voice_lines as L; Z = L.lively(list(C.values())); P = [r for q in (0, 1) for r in csv.DictReader(open(f"{d}/pick{q}.csv", encoding="utf-8"))]
    for r in sorted(P, key=lambda r: -Z[C[r["name"]]][1]): print(r["name"], "melody %.1f" % Z[C[r["name"]]][1], r["th"], "of", r["places"], "wrong", r["wrong"], "like", r["like"])
    P = [r for r in P if r["wrong"] == "0" and int(r["th"]) >= .75 * int(r["places"]) and float(r["like"]) >= .70]; P.sort(key=lambda r: -Z[C[r["name"]]][1]); use = []
    for r in P: r["name"][0] in [u["name"][0] for u in use] or use.append(r)
    use = use[:4]; print("sample", [u["name"] for u in use]); assert len(use) >= 3
    subprocess.run(["ffmpeg", "-y", "-v", "error", *sum([["-i", C[u["name"]]] for u in use], []), "-filter_complex", "".join(f"[{i}]apad=pad_dur=0.25[a{i}];" for i in range(len(use))) + "".join(f"[a{i}]" for i in range(len(use))) + f"concat=n={len(use)}:v=0:a=1", "-ar", "24000", "-ac", "1", B3], check=True, stdin=subprocess.DEVNULL); open(B3[:-3] + "txt", "w", encoding="utf-8").write(" ".join(X[int(u["name"][0])] for u in use))
def change(arm, src, a):   # voice changer: all files with one start
    d = O + "../b_" + arm; shutil.rmtree(d, ignore_errors=True); os.makedirs(d + "/a"); [shutil.copy(O + f"{src}__{k}.wav", f"{d}/a/{k}.wav") for k in T]; cli([*a, "--batch-audio-dir", d + "/a", "--batch-audio-role", "audio", "--out-dir", d + "/o"])
    W = sorted(glob.glob(d + "/o/**/*.wav", recursive=True)); assert len(W) == len(T), W
    for k, f in zip(sorted(T), W): shutil.copy(f, O + f"{arm}__{k}.wav")
BO = O + "../boot.wav"
Q = ["--task", "clon", "--family", "qwen3_tts", "--model", D + "models/qwen3-tts-q6k.gguf", "--language", "Spanish", "--seed", "1"]
for arm in sys.argv[1:]:
    t0 = time.time(); src, _, how = arm.partition("+")
    if all(os.path.exists(O + f"{arm}__{k}.wav") for k in T): continue
    if how == "cosy": change(arm, src, ["--task", "vc", "--family", "cosyvoice3", "--model", D + "models/cosyvoice3-q8_0.gguf", "--voice-ref", ME])
    elif how == "tone": change(arm, src, ["--task", "vc", "--family", "tone_color_vc", "--model", D + "models/tone-color-vc-f16.gguf", "--voice-ref", ME])
    elif arm == "qwen_en": many(arm, [*Q, "--voice-ref", ME, "--reference-text", MT])
    elif arm == "qwen_print": many(arm, [*Q, "--voice-ref", ME, "--request-option", "x_vector_only_mode=true"])
    elif arm == "qwen_spain": many(arm, [*Q, "--voice-ref", SP, "--reference-text", open(SP[:-3] + "txt", encoding="utf-8").read().strip()])
    elif arm == "chat_en": many(arm, ["--task", "clon", "--family", "chatterbox", "--model", D + "models/chatter_es", "--language", "es", "--seed", "1", "--session-option", "chatterbox.multilingual_t3=v3", "--voice-ref", ME])
    elif arm in ("qwen_boot", "chat_boot"):   # second round: the sample is our own first result, the owner's voice already speaking with the accent of Spain
        if not os.path.exists(BO): boot()
        many(arm, [*Q, "--voice-ref", BO, "--reference-text", open(BO[:-3] + "txt", encoding="utf-8").read()] if arm == "qwen_boot" else ["--task", "clon", "--family", "chatterbox", "--model", D + "models/chatter_es", "--language", "es", "--seed", "1", "--session-option", "chatterbox.multilingual_t3=v3", "--voice-ref", BO])
    elif arm in ("qwen_boot2", "chat_boot2"):
        if not os.path.exists(B2): boot2()
        many(arm, [*Q, "--voice-ref", B2, "--reference-text", open(B2[:-3] + "txt", encoding="utf-8").read()] if arm == "qwen_boot2" else ["--task", "clon", "--family", "chatterbox", "--model", D + "models/chatter_es", "--language", "es", "--seed", "1", "--session-option", "chatterbox.multilingual_t3=v3", "--voice-ref", B2])
    elif arm in ("qwen_real", "qwen_mix"): B = O + f"../{arm[5:]}"; many(arm, [*Q, "--voice-ref", B + ".wav", "--reference-text", open(B + ".txt", encoding="utf-8").read()])   # fourth round: the owner's own Spanish (13 s), alone or followed by boot2
    elif arm == "qwen_boot3":
        if not os.path.exists(B3): boot3()
        many(arm, [*Q, "--voice-ref", B3, "--reference-text", open(B3[:-3] + "txt", encoding="utf-8").read()])
    elif arm.startswith("chat_g"):   # chat_g0, chat_g2: guidance 0 or 0.2 instead of 0.5; the makers advise 0 when sample and text are in different languages.  chat_g0_7 = random start 7
        g, *sd = arm[6:].split("_"); many(arm, ["--task", "clon", "--family", "chatterbox", "--model", D + "models/chatter_es", "--language", "es", "--seed", sd[0] if sd else "1", "--request-option", f"guidance_scale=0.{g}", "--session-option", "chatterbox.multilingual_t3=v3", "--voice-ref", ME])
    else: sys.exit("unknown way " + arm)
    print(arm, f"{time.time() - t0:.0f} s", flush=True)
