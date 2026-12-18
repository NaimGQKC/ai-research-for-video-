"""Round 3, P1: build matched easy/hard sentence pairs from phrase banks.

Easy = at most 1 lip-closing sound in the whole sentence; hard = at least 4 isolated ones (rules: harness/eval/events.py).
Each sentence = clause A + clause B. Real estate (re) and physio (ph), English and Spanish.
Run (any python with edge-tts): python script_bank.py OUT_DIR FFMPEG   -> OUT_DIR/pairs.tsv and wavs for both voices.
Selection is fixed by the rules below and a seed, NOT by looking at any video result.
"""
import asyncio
import csv
import itertools
import json
import pathlib
import random
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "eval"))
from events import text_events  # noqa: E402

BANK = {
    ("en", "re"): dict(
        easy_a=["This sunny house has a large garden", "The kitchen is wide and the light is lovely",
                "Our agents can show you the whole street", "This house sits close to the school and the station",
                "The yellow door leads to a quiet yard and a long hall", "Each floor has a tall window and a wide hall"],
        easy_b=["Call us today and we will arrange a visit", "Ask the agent to send the details",
                "We can see you any day this week", "Text us here and we will reply right away",
                "The cost is fair so come and see it", "Our agents are ready to show you around"],
        hard_a=["This pretty apartment has a big balcony", "The bright bedroom is bigger than the main bathroom",
                "Prime position near the bus stop and the main market", "This beautiful property has a private pool",
                "A comfortable room with a marble bath and plenty of space", "The huge balcony faces the bay and the mountains"],
        hard_b=["Book a private viewing before the price jumps", "Phone me by Monday and we promise a prompt reply",
                "Make an appointment before the other buyers arrive", "Be quick because properties like this move fast",
                "Bring your family members for a pleasant visit", "Ask about the payment plan and a possible discount"]),
    ("en", "ph"): dict(
        easy_a=["Your knee will heal well with a little care", "Stand tall and keep your back straight",
                "Lift your hands slowly to the side", "The sore area should feel warm and loose",
                "Roll your shoulders back and down", "We start with a gentle stretch each day"],
        easy_b=["Rest, drink water and try again at night", "Hold the stretch and then let go slowly",
                "Tell the nurse if the ache gets worse", "Stay still and see us again next week",
                "Keep a log and call us if it hurts", "Take a short walk and stretch each day"],
        hard_a=["Poor posture puts pressure on your back muscles", "Many patients improve with simple movements",
                "Bend your knee, then push the pedal slowly", "A pulled muscle can be painful for a month",
                "Maintain a proper posture while you pump the weights", "Swelling in the ankle may mean a minor problem"],
        hard_b=["Practise these exercises before bed and be patient", "Bring a note about the pain to my practice",
                "Apply a cold pack and maybe a bandage", "Be patient because progress may be slow",
                "Please post me a message about the problem", "Keep moving, but stop if the pain becomes bad"]),
    ("es", "re"): dict(
        easy_a=["Esta casa tiene tres salas y un jardín grande", "La cocina es clara y el salón es alegre",
                "Los agentes te enseñan la zona y la escuela", "Este ático está cerca de la estación y de la escuela",
                "La terraza da al sur y el sol entra todo el día", "Hay tres cuartos y dos baños con luz"],
        easy_b=["Llama hoy y te la enseñan los agentes", "Escríbenos hoy y el agente te contesta",
                "Ven a verla esta tarde o el sábado", "Llama hoy y fijamos la visita sin coste",
                "Dinos la hora y te esperamos en la puerta", "Escríbenos y te contestamos hoy mismo"],
        hard_a=["Este piso tiene un balcón amplio y un parking privado", "Un apartamento muy cómodo con un patio bonito",
                "El mercado, el parque y el metro están muy cerca", "La propiedad tiene mucha luz y un jardín precioso",
                "Tiene una cocina completa, un comedor amplio y una piscina", "Es una oportunidad importante para una pareja"],
        hard_b=["Pide una visita antes de que suba el precio", "Pregunta por el plan de pago y por el mejor precio",
                "Reserva una cita para pasar a ver la propiedad", "Compra ahora, porque pocos pisos son tan buenos",
                "Mándame un mensaje y te preparo una propuesta", "Puedes pasar por mi oficina mañana por la mañana"]),
    ("es", "ph"): dict(
        easy_a=["La rodilla sana bien si la cuidas cada día", "Estira el brazo hacia el lado y relaja el cuello",
                "La zona dolorida se siente caliente y suelta", "Gira la cabeza hacia atrás y hacia abajo",
                "Aguanta así y suelta el aire luego", "Hoy hacemos un estiramiento suave y lento"],
        easy_b=["Descansa, bebe agua y vuelve a intentarlo", "Dile a la enfermera si el dolor sube",
                "Vuelve a la consulta el jueves", "Anota las horas y llama si duele", "Sigue así y cuéntame el sábado",
                "Camina un rato y estira cada día"],
        hard_a=["El dolor de espalda puede venir de los músculos", "Muchos pacientes mejoran con movimientos simples",
                "Una mala postura presiona la espalda", "Un músculo cargado puede doler un mes",
                "Mantén la pierna recta y empuja el pedal", "La inflamación del tobillo puede ser un problema menor"],
        hard_b=["Practica estos ejercicios antes de dormir y ten paciencia", "Pon una bolsa fría y quizá un vendaje",
                "Ten paciencia porque el progreso puede ser lento", "Mándame un mensaje si el dolor empeora",
                "Pregunta por el plan de pago", "Pide cita para pasar por la consulta"]),
}

EXTRA = {
    ("en", "re"): dict(
        easy_a=["The roof is new and the windows are tall", "The whole house is clean and ready", "A long hall leads to the sunny yard", "The school is close and the station is near"],
        easy_b=["Tell us what day works and we will call you", "Send a line and the agent will reply today", "See it this week, the owner is ready"],
        hard_a=["A spacious apartment with a bright balcony", "The property has a big basement and a parking space", "Beautiful panoramic views of the bay and the park"],
        hard_b=["Book a viewing before another buyer takes it", "Please make a quick appointment before Monday", "Phone my office and ask about a better price"]),
    ("en", "ph"): dict(
        easy_a=["Keep your neck long and your head level", "Let your hands hang loose and your neck relax", "The tight area will ease with heat and rest"],
        easy_b=["Do the stretch twice a day and rest at night", "Tell us how it feels at the next visit", "Drink water and sleep well tonight"],
        hard_a=["Poor posture can pull the muscles in your back", "A pinched nerve may cause pain in the arm", "Weak muscles around the knee put more pressure on it"],
        hard_b=["Practise the movement in front of a mirror", "Be patient and apply a warm pack before bed", "Maybe a physio programme will improve the problem"]),
    ("es", "re"): dict(
        easy_a=["La casa es clara y el jardín es grande", "La calle es tranquila y la escuela está cerca", "Este ático tiene sol todo el día", "El jardín es grande y la casa es clara", "La sala es clara y tiene dos ventanas grandes"],
        easy_b=["Avísanos hoy y el agente te enseña la casa", "Dinos tu hora y te abren la casa", "Anota tu hora y el agente te lo enseña hoy", "Escribe tu hora y el agente te contesta hoy", "Escríbenos hoy y el agente te contesta"],
        hard_a=["Un salón amplio con mucha luz y un balcón", "Tiene piscina, parking y un parque cerca", "Es un piso moderno, perfecto para una pareja"],
        hard_b=["Pide una cita y prepara tu mejor oferta", "Pasa por la agencia el próximo mes", "Llama pronto porque pocos pisos duran mucho"]),
    ("es", "ph"): dict(
        easy_a=["Estira el cuello y relaja el brazo derecho", "El dolor baja si sigues los ejercicios", "El tobillo se siente caliente y suelto"],
        easy_b=["Descansa y vuelve a la consulta el jueves", "Anota cuándo duele y dónde duele", "Sigue así y avísanos el sábado"],
        hard_a=["El problema viene de una mala postura", "Mucha presión puede dañar el músculo", "Una pierna débil puede provocar más dolor"],
        hard_b=["Practica por la mañana y por la noche", "Pon calor, masajea y mantén la postura", "Pide una cita para un examen completo"]),
}
for _k, _v in EXTRA.items():
    for _name, _lst in _v.items():
        BANK[_k][_name] += _lst

EXTRA2 = {
    ("en", "re"): dict(
        easy_a=["The old oak tree gives shade to the yard", "A tidy shed stands at the end of the lane", "The street is quiet and the air is clean"],
        easy_b=["Ask us today and we can fix a day", "Call the agent and he will show you in", "Write to us and we will reply this week"]),
    ("es", "re"): dict(
        easy_a=["La finca tiene árboles y un río cerca", "El barrio es seguro y está lleno de tiendas", "Desde la azotea se ve toda la ciudad", "La luz entra desde el sur y el este"],
        easy_b=["Elige el día y el agente te recibe a la hora", "Dinos el día y te lo enseña el agente", "Haz la reserva hoy y ven a verla"]),
}
for _k, _v in EXTRA2.items():
    for _name, _lst in _v.items():
        BANK[_k][_name] += _lst
VOICES = {"en": ["en-US-AriaNeural", "en-GB-RyanNeural"], "es": ["es-ES-ElviraNeural", "es-ES-AlvaroNeural"]}
EASY_MAX, HARD_MIN = 1, 4
REUSE_CAP, DUR_TOL, WORD_TOL = 4, 0.12, 3   # relaxed from 3 / 0.10 / 2 before any video was made: those gave only 9-11 pairs per group


def combos(lang, dom, kind):
    b = BANK[(lang, dom)]
    out = []
    for a, c in itertools.product(b[f"{kind}_a"], b[f"{kind}_b"]):
        text = f"{a}. {c}."
        n, iso = text_events(text, lang)
        ok = (n <= EASY_MAX) if kind == "easy" else (iso >= HARD_MIN)
        if ok and 10 <= len(text.split()) <= 16:
            out.append(dict(lang=lang, dom=dom, kind=kind, text=text, a=a, b=c, n=n, iso=iso, words=len(text.split())))
    return out


async def say(text, voice, path):
    import edge_tts
    await edge_tts.Communicate(text, voice).save(path)


def duration(ff, path):
    return float(subprocess.check_output([ff.replace("ffmpeg", "ffprobe"), "-v", "error", "-show_entries",
                                          "format=duration", "-of", "csv=p=0", path]))


if __name__ == "__main__":
    out, ff = pathlib.Path(sys.argv[1]), sys.argv[2]
    out.mkdir(parents=True, exist_ok=True)
    random.seed(2026)
    cache_path = out / 'dur_cache.json'
    cache = json.load(open(cache_path, encoding='utf-8')) if cache_path.exists() else {}
    selected = []
    for lang in ("en", "es"):
        for dom in ("re", "ph"):
            easy, hard = combos(lang, dom, "easy"), combos(lang, dom, "hard")
            print(lang, dom, "candidates easy", len(easy), "hard", len(hard), flush=True)
            for c in easy + hard:   # duration with the first voice, to match pairs (cached on disk)
                key = VOICES[lang][0] + "|" + c["text"]
                if key not in cache:
                    p = str(out / "tmp.mp3")
                    asyncio.run(say(c["text"], VOICES[lang][0], p))
                    cache[key] = duration(ff, p)
                    json.dump(cache, open(cache_path, "w", encoding="utf-8"))
                c["dur"] = cache[key]
            used = {}
            pairs = []
            random.shuffle(easy)
            for e in easy:
                best = None
                for h in sorted(hard, key=lambda h: abs(h["dur"] - e["dur"])):
                    if abs(h["dur"] - e["dur"]) > DUR_TOL * e["dur"] or abs(h["words"] - e["words"]) > WORD_TOL:
                        continue
                    if any(used.get(x, 0) >= REUSE_CAP for x in (e["a"], e["b"], h["a"], h["b"])) or h.get("taken"):
                        continue
                    best = h
                    break
                if best:
                    best["taken"] = True
                    for x in (e["a"], e["b"], best["a"], best["b"]):
                        used[x] = used.get(x, 0) + 1
                    pairs.append((e, best))
                if len(pairs) == 15:
                    break
            print(lang, dom, "pairs", len(pairs), flush=True)
            selected += [(lang, dom, i, e, h) for i, (e, h) in enumerate(pairs)]
    rows = []
    for lang, dom, i, e, h in selected:
        pid = f"{lang}{dom}{i:02d}"
        for kind, c in (("easy", e), ("hard", h)):
            for v, voice in enumerate(VOICES[lang]):
                cid = f"{pid}{kind[0]}{'ab'[v]}"
                mp3, wav = str(out / f"{cid}.mp3"), str(out / f"{cid}.wav")
                asyncio.run(say(c["text"], voice, mp3))
                subprocess.run([ff, "-y", "-loglevel", "error", "-i", mp3, "-ar", "16000", "-ac", "1", wav], check=True)
                rows.append(dict(id=cid, pair=pid, lang=lang, domain=dom, difficulty=kind, voice=voice, text=c["text"],
                                 n_events=c["n"], n_isolated_text=c["iso"], words=c["words"], seconds=round(duration(ff, wav), 2),
                                 wav=wav.replace("\\", "/")))
        print("made", pid, flush=True)
    with open(out / "pairs.tsv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter="\t")
        w.writeheader()
        w.writerows(rows)
    print("total clips", len(rows))
