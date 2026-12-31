"""Which sentences can be acted out, and how: a message that arrives, a call, days that are crossed off, a price that is struck through.  Only from the person's own words, by plain rules, English and Spanish; no AI, no graphics card.
scenes(words, clauses, b, e, lang, last) -> [(score, drawing)] for the words b to e of a line.  Marks are word numbers in the line.  scenes.js draws them, build.py times them and makes their sounds.
Rules (owner, 30 December): the strongest editing that still belongs to the story; most of the video without the face.  Nothing is invented: the text on screen is what is being said, a caller without a name is an unknown number, and nobody's review is made up."""
import re
import shots
bare = lambda w: w.strip(".,;:?!¡¿\"“”«»()").lower()
PLAIN = {"email", "chat", "notice", "call", "search", "note"}   # these fill the screen by themselves and take no photo; every other drawing has one behind it or in it
KINDS = PLAIN | {"photo", "paper", "tag", "listing", "calendar", "clock", "todo"}
ROLE = {"en": "client customer boss manager mom mum mother dad father wife husband girlfriend boyfriend friend sister brother son daughter grandma grandmother grandpa agent buyer seller owner landlord tenant neighbour neighbor doctor dentist vet lawyer banker bank teacher coach trainer partner colleague roommate accountant mechanic waiter nurse".split(),
        "es": "cliente clienta jefe jefa madre mamá padre papá mujer marido novia novio amigo amiga hermana hermano hijo hija abuela abuelo agente comprador compradora vendedor vendedora dueño dueña casero inquilino vecino vecina médico médica doctor doctora dentista veterinario veterinaria abogado abogada banco profesor profesora entrenador entrenadora socio socia compañero compañera gestor gestora mecánico camarero camarera".split()}
ME = r"(i|we|yo|dije|escribí|pregunté|respondí|contesté|mandé|envié|puse|dijimos|escribimos)"
SAY = {"said": 0, "says": 0, "asked": 0, "asks": 0, "replied": 0, "answered": 0, "texted": 0, "wrote": 1, "sent": 1, "mandó": 1, "envió": 1, "emailed": 1, "told": 0, "messaged": 0, "typed": 1, "dije": 0, "dijo": 0, "dice": 0, "dijeron": 0, "preguntó": 0, "pregunté": 0, "respondió": 0, "respondí": 0, "contestó": 0, "contesté": 0, "escribió": 1, "escribí": 1, "mandé": 1, "envié": 1, "puse": 1}   # 1: a longer text, typed as an email when the speaker writes it
NOT_BEFORE = r"\b(as|when|after|if|once|before|like|como|cuando|si|después|antes)\b"   # "as I said, it works" is no message
UNIT = {**dict.fromkeys("day days night nights día días noche noches".split(), "days"), **dict.fromkeys("week weeks semana semanas".split(), "weeks"), **dict.fromkeys("month months mes meses".split(), "months"), **dict.fromkeys("year years año años".split(), "years"),
        **dict.fromkeys("hour hours hora horas".split(), "hours"), **dict.fromkeys("minute minutes minuto minutos".split(), "minutes"), **dict.fromkeys("second seconds segundo segundos".split(), "seconds")}
DAYS = {w: k for t in ("monday tuesday wednesday thursday friday saturday sunday", "lunes martes miércoles jueves viernes sábado domingo") for k, w in enumerate(t.split())}
COST = r"^(costs?|cost|paid|pays?|charges?|charged|price|worth|asking|for|cuestan?|costó|costaba|pagué|pagó|pagas|cobran?|vale|valen|precio|por)$"
HUND = {w: (k + 1) * 100 for k, w in enumerate("cien doscientos trescientos cuatrocientos quinientos seiscientos setecientos ochocientos novecientos".split())} | {"ciento": 100}
NEWS = r"\b(paris|city|country|people|writers|scientists|study|army|government|police|court|judge|law|company|companies|newspapers?|world|history|war|king|queen|president|everyone|nobody|ciudad|país|gente|científicos|estudio|ejército|gobierno|policía|juez|ley|empresa|empresas|periódicos?|mundo|historia|guerra|rey|reina|presidente|todos|nadie|1[5-9]\d\d|20[0-2]\d)\b"
FREE = r"\b((this|that|it|one|app|tool|all|everything|which|entry) (is|was|are|were|s)( all| completely| totally| still)? free|(it|that)s( all| completely| totally)? free|for free|(es|era|fue|sale|salió|completamente|totalmente|todo) gratis)\b(?! (time|to|from|of|will|kick|fall|speech))"   # costs nothing; not "I was free on Monday"
PRESS = {r"court|judge|law|ley|juez": "old courthouse with columns", r"army|war|ejército|guerra": "soldiers marching", r"police|policía": "police car at night", r"government|president|presidente|gobierno": "parliament building", r"king|queen|rey|reina": "royal palace", r"scientists|study|científicos|estudio": "scientist in a laboratory", r"company|companies|empresas?": "tall office buildings", r"paris|city|ciudad": "city skyline", r"writers|newspapers?|periódicos?": "stack of newspapers", r"history|historia|\d{4}": "old photographs and letters", r"world|people|everyone|nobody|country|mundo|gente|país|todos|nadie": "crowd of people in a street"}
def press(say): return next((v for k, v in PRESS.items() if re.search(rf"\b({k})\b", say.lower())), "stack of newspapers")   # what the photo in a newspaper shows when no photo fits the sentence itself
WHERE = {"in", "at", "from", "of", "near", "en", "de", "desde", "a", "to", "for", "para", "with", "con"}
def amount(words, i, lang=None):   # an amount written in words or digits that starts at word i -> (value, last word), or None: "four hundred thousand" -> 400000
    m = re.fullmatch(r"[$€£]?(\d[\d.,]*?)[%€]?[.,;:?!]*", words[i])
    if m:
        v = float(re.sub(r"[.,](?=\d{3}\b)", "", m[1]).replace(",", ".")); nx = bare(words[i + 1]) if i + 1 < len(words) and not re.search(r"[.,;:?!]$", words[i]) else ""
        return (v * shots.MULT[nx], i + 1) if nx in shots.MULT else (v, i)
    total = part = 0; k = i; last = None
    while k < len(words):
        w = bare(words[k]); s = shots.spelled(w, lang); s = HUND.get(w) if s is None else s
        if s is not None: part += s
        elif w in shots.MULT and (part or w in ("mil",) or last is not None): f = shots.MULT[w]; part = max(part, 1) * f; (total, part) = (total + part, 0) if f >= 1000 else (total, part)
        elif w in ("and", "y") and last is not None and k + 1 < len(words) and (shots.spelled(bare(words[k + 1]), lang) or bare(words[k + 1]) in HUND) and bare(words[k - 1]) not in ("one", "uno"): k += 1; continue
        else: break
        last = k; k += 1
        if re.search(r"[.,;:?!]$", words[last]): break
    return (total + part, last) if last is not None else None
def person(t, b, e, lang):   # who is it: a name next to what they do, or their part in the story
    for k in range(b, e):
        w = re.sub(r"['’]s$", "", t[k].strip(".,;:?!¡¿\"“”")); lo = w.lower()
        if lo in ROLE[lang]: return w[0].upper() + w[1:]
        first = k == 0 or re.search(r"[.:?!]$", t[k - 1]); nx = bare(t[k + 1]) if k + 1 < len(t) else ""; pv = bare(t[k - 1]) if k else ""
        if re.fullmatch(r"[A-ZÁÉÍÓÚÑ][a-záéíóúñ]{2,11}", w) and lo not in DAYS and lo not in ("the", "she", "they", "then", "and", "but", "ella", "ellos", "luego", "entonces", "pero", "nobody", "everyone", "nadie", "somebody", "alguien", "who", "quién", "what", "qué"):
            if nx in SAY or nx in ("called", "rang", "phoned", "llamó", "me") or (not first and (pv in SAY or pv in ("called", "phoned") or pv in ("to", "a") and k > 1 and bare(t[k - 2]) in {**SAY, "llamé": 0, "sent": 0})): return w
    return ""
def cap(s): s = s.strip(" ,;:\"“”«»"); m = re.match(r"[¿¡]?", s).end(); return s[:m] + s[m:m + 1].upper() + s[m + 1:]
def quotes(t, b, e):   # what somebody says word for word: [(who speaks: True for the person on camera, long text, first word, last word + 1, the verb's word)]
    out = []; vs = [k for k in range(b, e) if bare(t[k]) in SAY]
    for n, v in enumerate(vs):
        q = next((k for k in range(v, min(v + 5, e)) if re.search(r"[,:]$", t[k])), None)
        if q is None or t[q][-1] == "," and (bare(t[v]) == "told" and v != q and False or re.search(NOT_BEFORE, " ".join(t[max(b, v - 3):v]).lower())): continue
        if bare(t[v]) in ("sent", "mandó", "envió") and t[q][-1] == ",": continue   # "I sent it to him, and ..." is no message
        if re.search(r"[.?!;]$", " ".join(t[v:q])): continue
        end = vs[n + 1] if n + 1 < len(vs) else e
        while end < e and end > q + 1 and not re.search(r"[.?!]$", t[end - 1]): end -= 1   # up to the sentence that brings the next speaker
        if not 1 <= end - q - 1 <= 12: continue
        subj = " ".join(bare(x) for x in t[max(b, v - 3):v + 1]); me = bool(re.search(r"\b" + ME + r"\b", subj)) and not re.search(r"\b(he|she|they)\b", subj); out.append((me, SAY[bare(t[v])], q + 1, end, v))
    return out
def typed(t, a, z): return dict(text=cap(" ".join(t[a:z])), mark=list(range(a, z)))
def scenes(t, C, b, e, lang="en", last=False, sign=("", ""), known=""):   # known: who the story was about just before, for "she texted"
    out = []; two = 1.4 * bool(re.search(r"[.!?] ", " ".join(t[b:e]))); add = lambda s, art, **k: out.append((s - two * (art in ("call", "calendar", "clock", "tag")) - 1.5 * (art == "chat" and min(k.get("mark") or [b]) - b >= 5), dict(art=art, **k))); G = [bare(w) for w in t[b:e]]; g = " ".join(G); raw = " ".join(t[b:e]); es = lang == "es"   # one event for one sentence
    known = person(t, 0, b, lang) or known
    # somebody says or writes something
    she = known if es or re.search(r"\b(he|she|her|him)\b", g) else ""; Q = quotes(t, b, e); who = person(t, b, e, lang) or she
    if Q:
        me, long, a, z, v = Q[0]; span = next((x for k in range(b, v) for x in [amount(t, k, lang)] if x and x[1] + 1 < len(t) and UNIT.get(bare(t[x[1] + 1])) in ("minutes", "hours") and 2 <= x[0] <= 59), None)
        if len(Q) == 1 and me and long and 2 <= z - a <= 11: add(7, "email", **({"to": who or known} if who or known else {}), **typed(t, a, z))
        elif len(Q) == 1 and not me and span and z - a <= 7: add(7.5, "notice", clock=[9, 42], span=int(span[0] * (60 if UNIT[bare(t[span[1] + 1])] == "hours" else 1)), text=cap(" ".join(t[a:z])), mark=[b, a, a], who=who or ("Mensaje nuevo" if es else "New message"))
        elif len(Q) == 1 and not me and re.search(r"\b(an|the|un|el) (email|mail|letter|correo)$", " ".join(bare(x) for x in t[v:a])) and z - a <= 9: add(7, "notice", clock=[9, 42], span=1, text=cap(" ".join(t[a:z])), mark=[b, max(b + 1, v), a], who=who or ("Correo nuevo" if es else "New email"))
        elif all(z - a <= 11 for _, _, a, z, _ in Q): add(6.8 + .4 * (len(Q) > 1) + 1.2 * any(SAY[bare(t[x[4]])] or bare(t[x[4]]) in ("texted", "messaged") for x in Q), "chat", name=who, lines=[dict(me=m, text=cap(" ".join(t[a:z])), n=z - a) for m, _, a, z, _ in Q[:3]], mark=[k for _, _, a, z, _ in Q[:3] for k in range(a, z)])
    # a call
    m = re.search(r"\b(?:called|phoned|rang) (?:me|us|him|her|them|back|my|the|her|his|a|[a-z]+ back)\b|\b(?:phone|telephone|teléfono)\b.{0,12}\b(?:rang|rings|sonó|suena)\b|\b(?:rang|sonó)\b.{0,12}\b(?:phone|teléfono)\b|\b(?:he|she|they|who|and|then|client|boss|[a-z]+er) (?:called|phoned|rang)$|\b(?:me|te|nos|le) (?:llamó|llamaron|llama|llaman)\b|\bllamé a\b|\bvolvió a llamar\b", g)
    if m and not re.search(r"\b(it|them|this|lo|la) (?:called|llamó) (?:the|a|un|una)\b|\bcalled (?:it|the|a)\b(?! (?:bank|doctor|police|office|agent|owner|client|boss|vet|seller|buyer|landlord))", g):
        k = b + len(g[:m.end()].split()) - 1; p = person(t, b, e, lang) or ("" if es else she); pk = next((x for x in range(b, e) if p and bare(t[x]).startswith(p.lower())), k); up = next((x for x in range(max(k, pk) + 1, e) if re.match(r"(picked|answered|answer|contesté|descolgué|cogí|respondí)$", bare(t[x]))), None)
        add(6.2, "call", mark=[pk] + ([up] if up else []), who=p or ("Número desconocido" if es else "Unknown number"), **({} if p else {"anon": 1}), **({"out": 1} if re.search(r"\b(i|we)( \w+)? (called|phoned|rang)\b|\bllamé a\b", g) else {}))   # out: the speaker is the one who calls
    # looking something up; a question in the middle of the story is one that people type
    m = re.search(r"\b(?:googled|searched for|searched|looked up|google|search for|look up|busqué|buscó|buscas|busca|busco|buscar)\b (?!and\b|at\b|from\b|y\b|to\b)", g + " ")
    if m:
        a = b + len(g[:m.end()].split()); z = next((k + 1 for k in range(a, e) if re.search(r"[.,;:?!]$", t[k])), e)
        if 2 <= z - a <= 9: add(6.4, "search", **typed(t, a, z))
    elif raw.endswith("?") and not re.search(r"[.!?].*[.!?]$", raw[:-1]) and not last and not (b and t[b - 1][-1] in ",:" and any(bare(x) in SAY for x in t[max(0, b - 4):b])):   # "he said, how much?" is not typed into a search
        a = b + (len(t[b:e]) - len(re.sub(shots.LEAD, "", raw, flags=re.I).split()))
        if 4 <= e - a <= 11 and re.match(r"[¿]?(how|what|why|where|when|who|which|is|are|can|does|do|should|cómo|qué|por|dónde|cuándo|quién|cuál|cuánto|cuánta|es|se|puedo|hay)\b", " ".join(t[a:e]).lower()): add(5.2, "search", **typed(t, a, e))
    # time that passes
    for k in range(b, e - 1):
        one = bare(t[k]) in ("a", "an", "one", "un", "una", "whole", "entera", "entero") and UNIT.get(bare(t[k + 1])) in ("weeks", "months") and k > b and bare(t[k - 1]) in ("for", "in", "after", "within", "durante", "en", "a", "one"); x = (1, k) if one else amount(t, k, lang)
        every = bare(t[k]) in ("every", "each", "cada") and UNIT.get(bare(t[k + 1])) == "days" or bare(t[k]) == "todos" and "días" in G
        if every: add(5, "calendar", n=31, unit="days", every=1, mark=[k, e - 1]); break
        if not x or x[1] + 1 >= e or k > b and amount(t, k - 1, lang) and amount(t, k - 1, lang)[1] >= k: continue
        u = UNIT.get(bare(t[x[1] + 1])); n = int(x[0]); of = bare(t[x[1] + 2]) if x[1] + 2 < len(t) else ""
        if not u or of == "old": continue
        if u == "days" and 2 <= n <= 31 or u == "weeks" and n <= 5 or u == "months" and 1 <= n <= 12 or u == "years" and 2 <= n <= 99: add(5.6, "calendar", n=n * 7 if u == "weeks" else 30 if u == "months" and n == 1 else n, unit="days" if u == "weeks" or n == 1 else u, mark=[k, e - 1])
        elif u in ("minutes", "hours", "seconds") and 2 <= n <= 60: add(5.2, "clock", n=n, unit=u, word=t[x[1] + 1].strip(".,;:?!"), mark=[k, e - 1])
        break
    else:
        d = next((k for k in range(b + 1, e) if bare(t[k]) in DAYS and bare(t[k - 1]) in ("on", "by", "until", "next", "this", "before", "el", "este", "próximo", "hasta")), None)
        if d: add(5, "calendar", n=0, unit="days", ring=DAYS[bare(t[d])], mark=[d, e - 1])
    # money
    best = was = None
    for k in range(b, e):
        x = amount(t, k, lang)
        if not x or x[1] >= e or best and x[1] <= best[1]: continue
        w = t[k]; nx = bare(t[x[1] + 1]) if x[1] + 1 < len(t) and not re.search(r"[.;:?!]$", t[x[1]]) else ""; pre = w[0] if w[0] in "$€£" else ""; post = "€" if "€" in w[1:] or nx in ("euro", "euros") else ""; pre = pre or ("$" if nx in ("dollar", "dollars", "dólar", "dólares", "bucks") else "£" if nx in ("pounds", "libras") else "")
        if not pre and not post:
            if not (sign != ("", "") and k > b and any(re.match(COST, bare(q)) for q in t[max(b, k - 2):k]) and nx not in UNIT and (re.search(r"[.,;:?!]$", t[x[1]]) or x[1] == len(t) - 1)): continue
            pre, post = sign
        was = best if best and best[2:4] == (pre, post) and k - best[1] <= 5 else None; best = (x[0], x[1], pre, post, k)
    if best: v = best[0]; add(5.4 + 1.2 * bool(was), "tag", to=int(v) if v == int(v) else v, mark=[best[1]], **({"was": int(was[0])} if was else {}), **({"pre": best[2]} if best[2] else {}), **({"post": best[3]} if best[3] else {}))
    if not best and (m := re.search(FREE, g)) and not re.search(r"\b(not|never|nothing|no|nada|nunca)\b", g): k = b + len(g[:m.end()].split()) - 1; add(5.6, "tag", to=0, word="GRATIS" if es else "FREE", mark=[k], **({"pre": sign[0]} if sign[0] else {}), **({"post": sign[1]} if sign[1] else {}))
    # a list: three or more short things in a row
    P = [(c[0], c[1], c[2]) for c in C if b <= c[0] < e]; I = []
    for n, (a, k, s) in enumerate(P):
        w = s.split(); j = next((q for q in range(1, len(w) - 1 + (len(w) > 1)) if bare(w[q]) in ("and", "or", "y", "o")), None) if n == len(P) - 1 or re.search(r"[.!?]$", s) else None
        I += [(a, w)] if j is None else ([(a, w[:j]), (a + j + 1, w[j + 1:])] if j else [(a + 1, w[1:])])
    I = [(a + (bare(w[0]) in ("and", "y", "or", "o")), w[bare(w[0]) in ("and", "y", "or", "o"):]) for a, w in I if w]; I = [x for x in I if x[1]]
    if 3 <= len(I) <= 5 and all(len(w) <= 4 for _, w in I) and sum(len(w) == 1 and bare(w[0]) in ("yes", "no", "sí", "so", "then", "now", "but", "pero", "today", "hoy", "well", "bueno") for _, w in I) == 0 and not re.search(r"\b(asked|said|told|wrote|texted|called|dijo|dije|preguntó|contestó|escribió|(i|he|she|we|they|it) (was|is))\b", g):   # talk is no list
        no = sum(bare(w[0]) in ("no", "sin", "without", "ni", "zero") for _, w in I) >= 2; add(6, "todo", items=[cap(" ".join(w[no and len(w) > 1 and bare(w[0]) in ("no", "sin", "without", "ni", "zero"):]).strip(".,;:?!")) for _, w in I], mark=[a for a, _ in I], **({"no": 1} if no else {}))
    # anything else: a newspaper with a marker for what happened in the world, a note for what the speaker did or advises, or the picture alone
    a = b + len(t[b:e]) - len(re.sub(shots.LEAD, "", raw, flags=re.I).split()); w = [bare(x) for x in t[a:e]]
    if 5 <= e - a <= 13 and not re.search(r"[.!?]\s", raw):
        own = bool(set(w) & set("i i'm i've i'd my me we our you your you're yo mi me mis nosotros tú tu te tus usted".split())) or bool(re.search(r"\b\w+(é|í|amos|imos)\b", " ".join(w)))
        if own and set(w) & set("i i'm i've i'd we you you're yo tú".split()) | set(re.findall(r"\b\w{2,}é\b", " ".join(w))): add(2.3, "note", **typed(t, a, e)) if e - a <= 11 else None
        if re.search(NEWS, " ".join(w)) and not own and not raw.endswith("?"): add(4.8, "paper", text=cap(" ".join(t[a:e])), mark=list(range(a, e)))
    add(2.6, "photo", mark=[])   # the plain picture, full screen, with the spoken words on it
    return out
AGAIN = r"\b(same|now|fell|falls|dropped|drops|rose|went|from|mismo|misma|ahora|bajó|subió|cayó)\b"   # a price that is compared with the one before
def label(h):   # what the strip in the app writes on a drawing
    a = h.get("art"); f = lambda v: f"{v:,}" if isinstance(v, (int, float)) and v >= 1000 else str(v)
    if h.get("lines"): return [x["text"] if isinstance(x, dict) else x for x in h["lines"]]
    if a == "calendar": return ["📅 " + (str(h["n"]) if h.get("n") and not h.get("every") else "✓")]
    if a == "clock": return [f"{h['n']} {h['word']}"]
    if a == "call": return ["📞 " + h["who"]]
    if a == "todo" or a == "list": return [("✕ " if h.get("no") else "") + x for x in h.get("items", [])]
    if h.get("text"): return [h["text"]]
    if a == "tag" and h.get("word"): return [h["word"]]
    return [h.get("pre", "") + f(h["to"]) + h.get("post", "")] if h.get("to") else []
