"""Writes a first draft of the spoken words, on this computer: Qwen3.5 4B (Apache 2.0) in llama.cpp (MIT), without a graphics card.  Nothing leaves the computer, and the program is closed again after each draft.
The person brings the subject; the rules below are what our research found about posts that get watched (docs/research/100b, 96)."""
import contextlib, ctypes, json, os, re, socket, subprocess, sys, time, urllib.request
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import tv_paths
BIN, MODEL = tv_paths.WORK + tv_paths.exe("writer/bin/llama-server"), tv_paths.WORK + "writer/qwen3.5-4b-q4.gguf"
RULES = dict(
en="""You write what one real person will say out loud in a short vertical video. Write it the way they would tell a friend at a bar.

- 40 to 70 words in total, 5 to 8 short sentences. Few details given: write less, never fill up.
- First sentence: 6 to 13 words, the most surprising or useful part of the subject. If a place is named, name it in the first or second sentence. No greeting, no "did you know", no "imagine", no "let's talk about".
- Tell one concrete situation: who, where, what happened. Stay with what the person told you. You may not invent what happened, numbers, names, places, reasons or advice.
- One turn that starts with "But".
- Last sentence: a short question a stranger could answer from their own life.
- Plain words and contractions. Never: "game-changer", "unlock", "elevate", "journey", "dive in", "it's not X, it's Y", lists of three, rhetorical fragments like "The result?".
- Only the spoken words. No title, emojis, hashtags, quotation marks, stage directions or dashes.""",
es="""Escribes lo que una persona real va a decir en voz alta en un vídeo vertical corto. Escríbelo como se lo contaría a un amigo en un bar de España.

- De 40 a 70 palabras en total, de 5 a 8 frases cortas. Si te dan pocos detalles, escribe menos, nunca rellenes.
- Primera frase: de 6 a 13 palabras, lo más sorprendente o útil del tema. Si hay un lugar, dilo en la primera o la segunda frase. Sin saludos, sin "¿sabías que...?", sin "imagina", sin "hoy vamos a hablar de".
- Cuenta una situación concreta: quién, dónde, qué pasó. Quédate en lo que te ha contado. No puedes inventar lo que pasó, números, nombres, lugares, motivos ni consejos.
- Un giro que empieza por "Pero".
- Última frase: una pregunta corta que un desconocido pueda contestar desde su propia vida.
- Español de España, de tú, palabras de la calle. Nunca: "descubre", "potencia", "sumérgete", "experiencia única", "no es X, es Y", listas de tres, frases sueltas como "¿El resultado?".
- Solo las palabras que se dicen. Sin título, emojis, etiquetas, comillas, acotaciones ni guiones.""")
SHOW = dict(   # two good ones: a small model copies an example far better than it follows a rule
en=[("we fix bikes in Gracia, people bring them in april all at once and wait three weeks, january takes one day",
 "Don't fix your bike in April. I run a bike shop in Gracia, and every April the whole neighbourhood shows up on the same day. Then you wait three weeks. But bring me that same bike in January and you get it back tomorrow. Same bike, same price. When did you last get yours looked at?"),
 ("the old cinema on my street became a supermarket but they kept the ceiling",
 "Look up next time you buy milk on my street. That supermarket used to be our cinema. They took out the seats, the screen, everything. But they left the ceiling, and it's still beautiful up there. Nobody notices, because who looks up in a supermarket? What did your street lose that you still miss?")],
es=[("arreglamos bicis en Gràcia, en abril viene todo el mundo a la vez y esperan tres semanas, en enero tardamos un día",
 "No arregles la bici en abril. Tengo un taller en Gràcia, y en abril viene el barrio entero el mismo día. Luego toca esperar tres semanas. Pero si me traes esa misma bici en enero, te la llevas al día siguiente. La misma bici, el mismo precio. ¿Cuánto hace que no revisas la tuya?"),
 ("el cine viejo de mi calle ahora es un supermercado pero dejaron el techo",
 "Mira hacia arriba la próxima vez que compres leche en mi calle. Ese supermercado era nuestro cine. Quitaron las butacas, la pantalla, todo. Pero dejaron el techo, y sigue siendo precioso. Nadie se da cuenta, porque nadie mira arriba en un supermercado. ¿Qué ha perdido tu calle que todavía echas de menos?")])
def there(): return os.path.exists(BIN) and os.path.exists(MODEL)
def free_gb():
    if not tv_paths.WIN: return os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_AVPHYS_PAGES") / 2**30
    class M(ctypes.Structure): _fields_ = [("n", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [(x, ctypes.c_ulonglong) for x in "total avail tp ap tv av ae".split()]
    m = M(n=ctypes.sizeof(M)); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.avail / 2**30
def clean(t):
    t = re.sub(r"<think>.*?</think>", "", t, flags=re.S); t = re.sub(r"[*_#\"“”«»]|[\U0001F300-\U0001FAFF\u2600-\u27BF]", "", t); return re.sub(r"\s+", " ", re.sub(r"\s*[—–]\s*", ", ", t)).strip()
@contextlib.contextmanager
def talk():
    with socket.socket() as s: s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]
    p = subprocess.Popen([BIN, "-m", MODEL, "--host", "127.0.0.1", "--port", str(port), "-c", "2048", "-t", str(max(2, (os.cpu_count() or 4) // 2)), "--parallel", "1", "--reasoning-budget", "0", "--no-webui"], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    def ask(rules, text, heat=.4, most=260, before=()):
        q = dict(messages=[dict(role="system", content=rules), *(dict(role=w, content=c) for q, a in before for w, c in (("user", q), ("assistant", a))), dict(role="user", content=text)], temperature=heat, top_p=.95, max_tokens=most, chat_template_kwargs=dict(enable_thinking=False))
        with urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{port}/v1/chat/completions", json.dumps(q).encode(), {"Content-Type": "application/json"}), timeout=180) as a: return json.load(a)["choices"][0]["message"]["content"]
    try:
        for _ in range(240):
            if p.poll() is not None: raise RuntimeError("the writer did not start")
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=2) as r:
                    if r.status == 200: break
            except OSError: time.sleep(.25)
        else: raise RuntimeError("the writer did not get ready")
        yield ask
    finally: p.kill(); p.wait()
def write(idea, lang, tries=2):
    best = ""; off = lambda x: abs(len(x.split()) - 55)
    with talk() as ask:
        for _ in range(tries):   # a small model misses the length now and then: once more, and the closer one stays
            best = min(filter(None, (best, clean(ask(RULES[lang], idea, before=SHOW[lang])))), key=off, default="")
            if best and 28 <= len(best.split()) <= 90: break
    return best
LOOK = """Somebody talks in a short video. For each numbered part, a photo is shown. Say what to type into a photo library to find a good one.
Answer with one line per part: the number, a colon, 2 to 4 plain English words. First find the subject and the place of the whole text; every photo must belong to that world (a text about surfing in Portugal: "surfboard on beach", not "board"). Name things a camera can see: an object, a room, a place, a famous building or person by name. Rather things and places than people; if people, then a crowd or somebody from behind. If the part speaks of "it" or "they", name what is meant. Every line different. No ideas or feelings, no other text."""
def look_for(text, parts):
    """What to search a photo for, one per part; None where nothing sensible came back."""
    with talk() as ask: a = ask(LOOK, "The whole text: " + text + "\n\n" + "\n".join(f"{n}: {x}" for n, x in enumerate(parts, 1)), .2, 30 * len(parts) + 20)
    d = {int(m[1]): m[2].strip(" .\"'") for m in re.finditer(r"^\W*(\d+)\W*[:.)]\s*(.+)$", a, re.M)}; return [" ".join(d.get(n, "").split()[:5]) or None for n in range(1, len(parts) + 1)]
if __name__ == "__main__": 
    with talk() as ask:
        for x in sys.argv[2:]: t = time.time(); print("\n" + x, "\n->", clean(ask(RULES[sys.argv[1]], x, before=SHOW[sys.argv[1]])), round(time.time() - t), "s")
