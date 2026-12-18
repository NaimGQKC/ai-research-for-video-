"""Which letters of a script are lip-closing sounds (round 3 metric, protocol v2).

English: p, b, m  (not the p of "ph", not a silent b in word-final "mb" or before t).
Spanish: p, m, and b/v only when word-initial right after a pause (start, comma, full stop) or after m/n.
The flags line up one-to-one with the letters closure_metric.letter_times() aligns (same text clean-up).
"""
import unicodedata

PAUSE = tuple(",.;:!?")


def _clean(word):
    w = unicodedata.normalize("NFKD", word.lower())
    w = "".join(c for c in w if not unicodedata.combining(c))
    return "".join(ch for ch in w if ch.isalpha() and ch.isascii() or ch == "'")


def event_flags(text, lang):
    """-> (letters, flags): letters = the aligned characters, flags[i] True if letter i is a lip-closing sound."""
    letters, flags = [], []
    prev_raw = None
    for raw in text.split():
        w = _clean(raw)
        after_pause = prev_raw is None or prev_raw.rstrip("\"')").endswith(PAUSE)
        prev_raw = raw
        if not w:
            continue
        for i, c in enumerate(w):
            prev_c = w[i - 1] if i else ""
            nxt = w[i + 1] if i + 1 < len(w) else ""
            if lang == "en":
                ev = (c == "m") or (c == "p" and nxt != "h") or \
                     (c == "b" and not (prev_c == "m" and i == len(w) - 1) and nxt != "t")
            else:
                ev = c in "pm" or (c in "bv" and ((i == 0 and after_pause) or prev_c in "mn"))
            letters.append(c)
            flags.append(ev)
    return letters, flags


def text_events(text, lang):
    """Count of events that look isolated in the text (no other event within two letters)."""
    letters, flags = event_flags(text, lang)
    pos = [i for i, f in enumerate(flags) if f]
    iso = [p for p in pos if all(abs(p - q) > 2 for q in pos if q != p)]
    return len(pos), len(iso)
