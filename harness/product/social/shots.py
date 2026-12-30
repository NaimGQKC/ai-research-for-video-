"""Words in, pictures planned: which words are said by the face and which stand under a drawing.  Nobody, person or AI, has to plan shots (owner, 29 December: the tool leads).
plan(hook, lines) -> body for write.story.  Every clause group of 5 to 13 words is a candidate; the best set of 3 or 4 is taken with the face at about half of all words, back at least three times, and always last."""
import itertools, re
import icons
W = lambda s: re.findall(r"[\w'’$€%.,-]*\w[\w'’%]*", s); TONES = ["paper", "dark", "blue", "green", "red"]
LEAD = r"^(?:and|but|so|then|that(?! (?:was|is|were|are|had|has|will|would|can|makes?|made)\b)|because|until|who|which|when|while|y|pero|así que|entonces|que|porque|hasta que|cuando|mientras)\s+"
WEAK = r"\b(the|a|an|of|to|in|on|at|for|and|but|its|his|her|your|el|la|los|las|un|una|de|del|en|y|tu|su|que|con|por)$"
MULT = {"hundred": 100, "thousand": 1000, "million": 10**6, "billion": 10**9, "mil": 1000, "millón": 10**6, "millones": 10**6}
NUM = {w: v for t in ("one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen", "_ dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciséis diecisiete dieciocho diecinueve") for v, w in enumerate(t.split(), 1)} | {w: v * 10 for t in ("twenty thirty forty fifty sixty seventy eighty ninety", "veinte treinta cuarenta cincuenta sesenta setenta ochenta noventa") for v, w in enumerate(t.split(), 2)}
def spelled(w):   # "ninety-eight" -> 98, "treinta" -> 30, no number -> None
    v = [NUM.get(x) for x in w.lower().strip(".,;:?!¡¿").split("-")]; return None if None in v or len(v) > 2 or (len(v) == 2 and not (v[0] >= 20 and v[1] < 10)) else sum(v)
def clauses(say):   # (first word, number of words, text) of every piece between commas and full stops; tokens as split() gives them, as in write.where
    t = say.split(); out, b = [], 0
    for i, w in enumerate(t):
        if re.search(r"[,.;:?!]$", w) or i == len(t) - 1: out.append((b, i + 1 - b, " ".join(t[b:i + 1]))); b = i + 1
    return out
def number(words):   # the largest amount of money, percentage or count in these words, and at which word it lands
    best = None; low = [x.strip(".,;:?!¡¿").lower() for x in words]
    for i, w in enumerate(words):
        m = re.fullmatch(r"([$€£]?)(\d[\d.,]*?)([%€]?)[.,;:?!]*", w); nx = words[i + 1].strip(".,;:?!¡¿").lower() if i + 1 < len(words) else ""
        if m:
            v = float(re.sub(r"[.,](?=\d{3}\b)", "", m[2]).replace(",", ".")); at = i
            if nx in MULT: v *= MULT[nx]; at = i + 1
            if 1900 <= v <= 2100 and not m[1] and not m[3]: continue   # a year
            pre, post = m[1], m[3]
        elif spelled(w) and low[i + 1:i + 4] == ["and", "a", "half"] and i + 4 < len(low) and low[i + 4] in MULT: v, at, pre, post = (spelled(w) + .5) * MULT[low[i + 4]], i + 4, "", ""   # "nine and a half million"
        elif spelled(w) and nx in MULT and low[i + 2:i + 4] == ["y", "medio"]: v, at, pre, post = (spelled(w) + .5) * MULT[nx], i + 3, "", ""   # "nueve millones y medio"
        elif w.lower() in ("a", "one", "un") and nx in MULT: v, at, pre, post = MULT[nx], i + 1, "", ""
        elif spelled(w) and (nx in MULT or spelled(w) >= 10): v = spelled(w); at = i + (nx in MULT); v *= MULT.get(nx, 1); pre = post = ""
        else: continue
        after = " ".join(words[at + 1:at + 2]).strip(".,;:?!¡¿").lower()
        if after in ("dollars", "dollar", "dólares"): pre = "$"
        if after in ("euros", "euro"): post = "€"
        if after == "percent" or after == "por": post = "%"
        if v >= 10 and (not best or v > best[0]): best = (v, at, pre, post)
    return best
def unit(words, at):   # what the number counts, to stand below it: "45 / seconds", "$29 / a month"
    w = [x.strip(".,;:?!¡¿") for x in words[at + 1:at + 4]]; money = bool(w) and w[0].lower() in ("dollars", "dollar", "euros", "euro", "dólares", "percent"); w = w[money:]
    if len(w) > 1 and w[0].lower() in ("a", "per", "al", "por") and w[1].lower() in ("day", "week", "month", "year", "hour", "minute", "día", "mes", "año"): return dict(note=" ".join(w[:2]))
    return dict(note=w[0]) if w and not money and re.fullmatch(r"[a-záéíóúñ]{3,14}", w[0]) and not re.fullmatch(WEAK_UNIT, w[0]) else {}
def counted(words, sign):   # money and time have a picture of their own, whatever the subject
    w = " ".join(x.strip(".,;:?!").lower() for x in words[1:3])
    if sign and sign != "%": return ["Money with wings", "Coin"]
    return ["Stopwatch", "Hourglass not done"] if re.match(r"(second|minute|hour|segundo|minuto|hora)s?\b", w) else ["Calendar"] if re.match(r"(day|week|month|year|día|semana|mes|mese|año)s?\b", w) else []
WEAK_UNIT = r"too|muy|demasiado|and|for|but|that|this|the|of|to|in|on|at|from|with|when|than|more|less|or|so|then|para|por|que|con|más|menos|pero|del|los|las|una"
def lines_of(cl, cap=22):   # the few words that stand on the drawing: one or two short lines per clause, each with the word at which it appears
    out = []
    for b, n, t in cl:
        s = re.sub(LEAD, "", t.strip(" .,;:?!¡¿"), flags=re.I); w = s.split(); at = b + n - len(w)
        if not w: continue
        for r in (1, 2, 3):   # as few lines as fit, as even as possible, and no line that ends on "the" or "of"
            best = None
            for cut in itertools.combinations(range(1, len(w)), r - 1):
                e = [0, *cut, len(w)]; p = [" ".join(w[x:y]) for x, y in zip(e, e[1:])]; m = max(map(len, p)) + 6 * sum(bool(re.search(WEAK, x, re.I)) for x in p[:-1])
                if max(map(len, p)) <= cap and (not best or m < best[0]): best = (m, p, e)
            if best: break
        else: return None
        out += [((x[0].upper() + x[1:]) if not q else x, at + best[2][q]) for q, x in enumerate(best[1])]
    return out if 1 <= len(out) <= 4 else None
def candidates(i, say, last, lang="en"):
    C = clauses(say); t = say.split(); out = []
    for a in range(len(C)):
        for z in range(a, len(C)):
            b, e = C[a][0], C[z][0] + C[z][1]; n = e - b
            if not 5 <= n <= 13 or (last and e == len(t)): continue
            if not (re.search(r"[.?!;:]$", C[z][2]) or (e < len(t) and re.match(LEAD, " ".join(t[e:e + 3]) + " ", re.I))): continue   # never hand over in the middle of a thought
            full = a == 0 or re.search(r"[.?!;:]$", C[a - 1][2]); q = number(t[b:e])
            if q: v, at, pre, post = q; out.append((3 + bool(full), i, b, e, dict(art="number", to=int(v) if v == int(v) else v, mark=[t[b + at]], **({"pre": pre} if pre else {}), **({"post": post} if post else {}), **unit(t[b:e], at), icons=[(p, 0) for _, p in icons.find(t[b:e], lang)] + [(icons.path(x), 0) for x in counted(t[b:e][at:], pre + post)])))
            L = lines_of(C[a:z + 1])
            if L: h = icons.find(t[b:e], lang); out.append((2 + bool(full) - (0, 0, .5, 1.5)[len(L) - 1] + .8 * bool(h), i, b, e, dict(art="words", lines=[x for x, _ in L], mark=[t[k] for _, k in L], at=[k for _, k in L], icons=[(p, max([q for q, (_, k) in enumerate(L) if k <= b + x], default=0)) for x, p in h])))
    return out
def plan(hook, says, lang="en", loose=0):   # loose 1: a short post or one that is not a story; 2: somebody's own script, which is never sent back, so more face if need be
    money = {v: (pre, post) for s in [hook, *says] for a in range(len(s.split())) for q in [number(s.split()[a:])] if q for v, _, pre, post in [q] if pre or post}   # "a million dollars" in one line, "a million" in another: the same sign on the drawing
    n = [len(s.split()) for s in says]; first = len(hook.split()); total = first + sum(n); off = [sum(n[:i]) for i in range(len(n))]; best = None
    K = sorted((c for i, s in enumerate(says) for c in candidates(i, s, i == len(says) - 1, lang)), key=lambda c: -c[0])[:26]
    for r in (3, 4, 2) + ((1,) if loose > 1 else ()):
        for cs in itertools.combinations(K, r):
            S = sorted((off[c[1]] + c[2], off[c[1]] + c[3], c) for c in cs); g = [S[0][0] + first] + [b[0] - a[1] for a, b in zip(S, S[1:])] + [sum(n) - S[-1][1]]
            if min(g[1:]) < (4, 3, 2)[loose]: continue   # the face needs a sentence, not a flash, between two drawings
            face = 1 - sum(b - a for a, b, _ in S) / total
            if not ((.42, .4, .3)[loose] <= face <= (.58, .58, .8)[loose] or loose == 1 and .4 <= face <= .75 and face * total <= 42): continue   # a short post may show more face: 42 words of it is what a normal video has, so it takes no more computing
            back = sum(x > 0 for x in ([S[0][0]] + g[1:]))
            if back < (3, 2, 1)[loose]: continue
            v = sum(c[0] for _, _, c in S) - 8 * abs(face - .5) - sum(a[2][4]["art"] == b[2][4]["art"] for a, b in zip(S, S[1:])) * .5 - .15 * max(g)
            if not best or v > best[0]: best = (v, S)
        if best: break
    if not best: return None
    B = [dict(say=s, shots=[]) for s in says]; tone = 0; before = {}; cards = [h for _, _, c in best[1] for h in [c[4]] if h["art"] in ("words", "number")]; shown = {}
    if cards and not cards[0]["icons"]: cards[0]["icons"] = [(p, 0) for _, p in icons.find(hook.split(), lang)]   # the first card without a thing of its own shows what the opening was about
    for h in sorted(cards, key=lambda h: len(h["icons"])):   # the card with the fewest choices chooses first, and no picture comes twice
        x = next((x for x in h["icons"] if x[0] not in [y[0] for y in shown.values()]), None)
        if x: shown[id(h)] = x
    for i, s in enumerate(says):
        t = s.split(); p = 0; mine = [(c[2], c[3], c[4]) for _, _, c in best[1] if c[1] == i]
        for b, e, h in mine:
            if b > p: B[i]["shots"].append(dict(show="face", at=p))
            x = shown.get(id(h)); h = dict(h); h.pop("at", None); h.pop("icons", None); x and h.update(icon=x[0], iconl=x[1])
            if h["art"] == "number" and .1 * before.get((h.get("pre"), h.get("post")), 0) < h["to"] < before.get((h.get("pre"), h.get("post")), 0): h["was"] = before[h.get("pre"), h.get("post")]   # a price that falls must be seen falling, not counting up from nothing (Jordan's house); far smaller amounts are most likely about something else
            if h["art"] == "number" and (h.get("pre") or h.get("post")): before[h.get("pre"), h.get("post")] = h["to"]
            if h["art"] == "number" and not h.get("pre") and not h.get("post") and h["to"] in money: h.update({k: v for k, v in zip(("pre", "post"), money[h["to"]]) if v})
            B[i]["shots"].append(dict(show="art", at=b, tone=TONES[tone % 5], **h)); tone += 1; p = e
        if p < len(t): B[i]["shots"].append(dict(show="face", at=p))
        for h in B[i]["shots"]: k = h.pop("at"); h["from"] = " ".join(t[k:k + 3])   # three words, so that a repeated "the" is not mistaken
    return B
if __name__ == "__main__":
    import json, sys
    for f in sys.argv[1:]:
        d = json.load(open(f, encoding="utf-8")); d = d.get("draft", d); B = plan(d["hooks"][0]["say"], [b["say"] for b in d["body"]]); print(f)
        for b in B or []: print("  ", " | ".join((h["show"] if h["show"] == "face" else f"[{h['art']}: {h.get('lines') or h.get('pre', '') + str(h['to']) + h.get('post', '')}]") + " " + h["from"] for h in b["shots"]))
        print("   none" if not B else "")
