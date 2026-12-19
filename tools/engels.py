#!/usr/bin/env python3
"""Engelse lettergrepen en klemtoon, voor het pointeren van Brentons psalmen (tools/palmer.py met TAAL = "en")
en de lettergrepen op de Engelse meezing-pagina's (psalmpoint.syllabify).

  lettergrepen("righteousness") -> ['right', 'eous', 'ness']
  klemtoon("righteousness", [...]) -> 0           (None = zwak woord: the, and, of, thee ...)

Aantal lettergrepen en klemtoon komen uit het CMU-uitspraakwoordenboek (cmudict, BSD-licentie); de grenzen
tussen de lettergrepen uit de spelling (klinkergroepen, stomme e, -ed / -es). Onbekende woorden (namen als
Abessalom, Sion): klemtoon op de eerste lettergreep, bij drie of meer op de voorlaatste-min-één.
"""
import re
import unicodedata

try:
    import cmudict
    _CMU = cmudict.dict()
except Exception:                                   # zonder cmudict: alleen de spelling
    _CMU = {}

KLINKERS = "aeiouy"
# woordjes zonder zinsklemtoon (lidwoorden, voorzetsels, voornaamwoorden, hulpwerkwoorden, voegwoorden)
ZWAK = set("""a an the and or nor but for of to in on at by with from into unto upon as than that this these those
which who whom whose what when where while if so
i me my mine thee thou thy thine he him his she her hers it its we us our ours ye you your yours they them their theirs
is am are was were be been being art hast hath has have had do does did doth dost shall shalt will wilt would should
may might can could must o not no let all""".split())
# CMU geeft hier een andere uitspraak dan in de psalmen (oud-Engels: blessed = bless-ed als bijvoeglijk nw.)
EIGEN = {"blessed": ("bless-ed", 0), "cursed": ("curs-ed", 0), "beloved": ("be-lov-ed", 1),
         "o": ("O", 0), "lord": ("Lord", 0), "lord's": ("Lord's", 0), "sion": ("Si-on", 0),
         "israel": ("Is-ra-el", 0), "jacob": ("Ja-cob", 0), "jerusalem": ("Je-ru-sa-lem", 1),
         "alleluia": ("Al-le-lu-ia", 2), "amen": ("A-men", 0), "heaven": ("heav-en", 0),
         "heavens": ("heav-ens", 0), "fire": ("fire", 0), "power": ("pow-er", 0), "hour": ("hour", 0),
         # CMU noemt eerst het werkwoord; in de Schrift meestal bijvoeglijk/zelfstandig (Marco 19 dec.: 'which is perfect')
         "perfect": ("per-fect", 0), "desert": ("de-sert", 0), "deserts": ("de-serts", 0), "present": ("pre-sent", 0)}
SAMEN = ("th", "ch", "sh", "ph", "wh", "gh", "ck", "qu", "dg")
VAST = ("bl", "br", "cl", "cr", "dr", "fl", "fr", "gl", "gr", "pl", "pr", "tr", "thr", "chr", "shr", "tw", "dw", "wr", "kn")


def _cmu(w):
    """-> (aantal lettergrepen, klemtoon-index) volgens CMU, of None."""
    p = _CMU.get(w)
    if not p:
        return None
    ph = p[0]
    v = [x for x in ph if x[-1].isdigit()]
    if not v:
        return None
    k = next((i for i, x in enumerate(v) if x.endswith("1")), None)
    if k is None:
        k = next((i for i, x in enumerate(v) if x.endswith("2")), 0)
    return len(v), k


def _archaisch(base):
    """Oude werkwoordsvorm (-eth, -est, KJV/Brenton) die CMU niet kent: (stam, stamvorm in CMU) of None.
    rejoiceth -> rejoic / rejoice, envieth -> envi / envy, believest -> believ / believe (Marco 19 dec.:
    're|joi|ceth' kreeg de klemtoon op 're')."""
    if _CMU.get(base):
        return None
    for suf in ("eth", "est"):
        if base.endswith(suf) and len(base) >= len(suf) + 2:
            stem = base[:-len(suf)]
            kand = [stem, stem + "e"]
            if len(stem) > 2 and stem[-1] not in KLINKERS and stem[-2] in KLINKERS and stem[-3] not in KLINKERS:
                kand.reverse()                          # abid -> abide, hop -> hope
            if stem.endswith("i"):
                kand.append(stem[:-1] + "y")
            if len(stem) > 2 and stem[-1] == stem[-2] and stem[-1] not in KLINKERS:
                kand.append(stem[:-1])                  # sinneth -> sin
            for k in kand:
                if _cmu(k):
                    return stem, k
    return None


def _groepen(low):
    """Klinkergroepen (begin, eind) in de spelling, met stomme e en -ed/-es."""
    n = len(low)
    g, i = [], 0
    while i < n:
        c = low[i]
        isv = c in KLINKERS and not (c == "y" and i + 1 < n and low[i + 1] in KLINKERS and i == 0)
        if c == "u" and i > 0 and low[i - 1] == "q":
            isv = False
        if isv:
            j = i + 1
            while j < n and low[j] in KLINKERS and not (low[j] == "y" and j + 1 < n and low[j + 1] in KLINKERS):
                j += 1
            g.append([i, j])
            i = j
        else:
            i += 1
    if len(g) > 1:
        a, b = g[-1]
        tail = low[a:]
        if tail == "e" and not low.endswith(("le", "ee", "ye")) or \
                tail == "e" and low.endswith("le") and len(low) > 2 and low[-3] in KLINKERS:
            g.pop()                                     # stomme e: made, fire, house
        elif tail in ("ed",) and len(low) > 3 and low[-3] not in "td" and \
                not (low[-3] == "l" and len(low) > 4 and low[-4] not in KLINKERS + "l"):
            g.pop()                                     # walked, turned
        elif tail in ("es",) and len(low) > 3 and not re.search(r"(s|x|z|ch|sh|g|c)es$", low) and \
                low[-3] not in KLINKERS and not (low[-3] == "l" and low[-4] not in KLINKERS + "l"):
            g.pop()                                     # makes, comes
        elif tail == "e" and low.endswith("le") and len(low) > 2:
            pass                                        # ta-ble: le blijft
    if len(g) > 1 and low.endswith("es") and re.search(r"[^aeiou]es$", low) and g[-1][0] == len(low) - 2 \
            and re.search(r"[aeiouy][^aeiouy]es$", low) and not re.search(r"(s|x|z|ch|sh|g|c)es$", low):
        g.pop()
    return [tuple(x) for x in g]


def _knip(word, low, g):
    if len(g) <= 1:
        return [word]
    cuts = []
    for (a, b), (c, d) in zip(g, g[1:]):
        cons = low[b:c]
        if len(cons) == 0:
            cuts.append(b)
        elif cons == "dg":                              # jud-ges, ed-ges
            cuts.append(b + 1)
        elif len(cons) == 1 or cons in SAMEN or cons in VAST or cons in ("dl", "tl"):
            cuts.append(b)                              # ... bri-dles
        elif len(cons) >= 3 and re.search(r"s(?:t|p|c|k)r?$", cons) and not cons.endswith(("ts", "ss")) \
                and cons[:-len(re.search(r"s(?:t|p|c|k)r?$", cons).group())] not in ("", "s"):
            cuts.append(c - len(re.search(r"s(?:t|p|c|k)r?$", cons).group()))   # un-der-stood, in-stead, mon-strous
        elif cons[:2] == "ng" and len(cons) > 2:
            cuts.append(b + 2)
        elif cons[-2:] in SAMEN:
            cuts.append(c - 2) if len(cons) > 2 else cuts.append(b)
        elif len(cons) >= 3 and cons[-2:] not in VAST + ("dl", "tl") and cons[-2:] not in SAMEN:
            cuts.append(c - 1)                          # hand-maid-en, not han-dmaiden
        elif cons[-3:] in VAST and len(cons) > 3:
            cuts.append(c - 3)
        elif cons[-2:] in VAST and len(cons) > 2:
            cuts.append(c - 2)
        elif cons[:2] in SAMEN:
            cuts.append(b + 2)
        else:
            cuts.append(b + 1)
    out, p = [], 0
    for k in cuts:
        out.append(word[p:k]); p = k
    out.append(word[p:])
    return [x for x in out if x]


def _schoon(core):
    return unicodedata.normalize("NFC", core).lower().replace("’", "'")


def lettergrepen(core):
    if not core:
        return []
    low = _schoon(core)
    if low in EIGEN:
        sy = EIGEN[low][0].split("-")
        out, i = [], 0
        for x in sy:
            out.append(core[i:i + len(x)]); i += len(x)
        if i < len(core):
            out[-1] += core[i:]
        return out
    if "-" in core.strip("-"):                          # to-day, evil-doers: per deel
        out = []
        parts = core.split("-")
        for k, p in enumerate(parts):
            s = lettergrepen(p) or [p]
            if k < len(parts) - 1:
                s[-1] += "-"
            out += s
        return out
    base = low.split("'")[0] if "'" in low else low
    arch = _archaisch(base) if "'" not in low else None
    if arch:                                            # -eth/-est: stam + eigen lettergreep (re-joi-ceth, en-vi-eth)
        k = len(arch[0])
        st = lettergrepen(core[:k]) or [core[:k]]
        n_st = _cmu(arch[1])[0]
        while len(st) > max(1, n_st):
            st[-2:] = [st[-2] + st[-1]]
        tail = core[k:]
        last = st[-1]
        m = 2 if last[-2:].lower() in ("th", "ch", "sh", "ph", "wh", "gh") else 1
        if len(last) > m and last[-1].lower() not in KLINKERS and any(c in KLINKERS for c in last[:-m].lower()):
            st[-1], tail = last[:-m], last[-m:] + tail  # joic|eth -> joi|ceth, think|eth -> thin|keth, teach -> tea|cheth
        return st + [tail]
    for suf in ("ness", "less", "ment", "ments", "ful", "ings", "ing", "ly"):   # achtervoegsel: eigen lettergreep
        stem = base[:-len(suf)]
        if base.endswith(suf) and len(stem) >= 2 and any(c in KLINKERS for c in stem[1:] + stem[:1]) \
                and not (suf == "ly" and stem.endswith("l")) and stem not in ("br", "th", "k", "s", "w", "cl", "st"):
            k = len(stem)
            return (lettergrepen(core[:k]) or [core[:k]]) + [core[k:]]
    g = _groepen(base)
    sy = _knip(core, low, g)
    c = _cmu(base)
    if c and c[0] < len(sy) and len(sy) > 1:            # te veel lettergrepen: eerst een stomme e (where-fore)
        while len(sy) > max(1, c[0]):
            k = next((i for i in range(1, len(sy) - 1) if re.fullmatch(r"[^aeiouy]+e", sy[i].lower())), None)
            if k is None:
                sy[-2:] = [sy[-2] + sy[-1]]
            else:
                sy[k - 1:k + 1] = [sy[k - 1] + sy[k]]
    return sy


def klemtoon(core, sy):
    """Index van de beklemtoonde lettergreep, of None voor een zwak woord."""
    low = _schoon(core)
    if low in EIGEN:
        return EIGEN[low][1]
    if low in ZWAK or low.split("'")[0] in ZWAK and len(sy) == 1:
        return None
    if len(sy) <= 1:
        return 0
    if "-" in core.strip("-") and _cmu(low.replace("-", "")):
        n, k = _cmu(low.replace("-", ""))
        if n == len(sy):
            return k
    if "-" in core.strip("-"):                          # samenstelling: klemtoon op het eerste deel
        first = core.split("-")[0]
        fs = lettergrepen(first)
        return min(len(sy) - 1, klemtoon(first, fs) or 0)
    arch = _archaisch(low)
    if arch:
        return min(len(sy) - 2, _cmu(arch[1])[1]) if len(sy) > 1 else 0
    c = _cmu(low.split("'")[0])
    if c:
        n, k = c
        if n == len(sy):
            return k
        return min(len(sy) - 1, round(k * (len(sy) - 1) / max(1, n - 1))) if n > 1 else 0
    if low.endswith(("tion", "sion")):
        return max(0, len(sy) - 2)
    return 0 if len(sy) <= 2 else len(sy) - 3 if len(sy) >= 4 else 0


if __name__ == "__main__":
    import sys
    for w in sys.argv[1:]:
        _, core, _ = re.match(r"^(\W*)(.*?)(\W*)$", w).groups()
        s = lettergrepen(core)
        print(w, "-".join(s), klemtoon(core, s))
