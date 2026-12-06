#!/usr/bin/env python3
"""Pointeer een bron volgens Palmers regels (zie POINTERING.md).

    python3 tools/palmer.py bronnen/psalm16.txt ...      # herschrijft de bestanden
    python3 tools/palmer.py --toon bronnen/psalm12.txt   # alleen tonen (oud -> nieuw)

Werkwijze per gemarkeerde halfregel (welke regels een formule krijgen blijft gelijk):
  1. lettergrepen (pyphen, nl_NL) en klemtoon per woord (`klemtoon()`, met de
     uitzonderingen in tools/klemtoon.txt: hoofdletters = beklemtoonde lettergreep);
  2. het accent van de formule ('^' in modi.txt) op de laatste klemtoon van de
     halfregel (bij twee accenten: de laatste twee); woordjes als de, het, en, van,
     Hem, U ... dragen geen zinsklemtoon;
  3. voorbereidende noten op de lettergrepen direct vóór het accent; overtollige
     lettergrepen na een accent op Palmers open noot: de toon van de volgende noot,
     bij het tweede accent van toon VII en het slot van toon II op de accenttoon;
     eindigt de halfregel op de klemtoon, dan vallen de noten erna weg (afgebroken vorm);
  4. mediatie van toon I en VI en slot IV.7 / IV.9 hebben geen vast accent: de noten op
     de laatste lettergrepen.
De bron krijgt 'pointering: palmer' in de kop; '/' splitst de woorden van de intonatie.
"""
import os, re, sys, unicodedata
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import psalmpoint as pp
import pyphen

DIC = pyphen.Pyphen(lang="nl_NL", left=1, right=1)
ZWAK = set("""de het een en of van te in op aan voor met tot om uit bij door naar onder over na
tegen zonder als dat die wie wat dan zo ook nog al er is zijn was waren wordt
worden werd werden zal zullen zou zouden heeft hebben had hadden heb ben bent kan kunnen mag
moet wil hij zij ze wij we jij je u gij ik mij me hem haar hen hun ons onze zich mijn uw zijn
want maar dus toch nu doch opdat omdat wanneer waar hoe welke wiens wier deze dit elk ieder
alle tot binnen uit o noch geen zit""".split())
ONBEKLEMTOOND_VOOR = ("be", "ge", "ver", "ont", "her", "er")
KLINKERS = "aeiouyáéíóúýäëïöüàèìòù"


def lexicon():
    lex = {}
    p = os.path.join(ROOT, "tools", "klemtoon.txt")
    if os.path.exists(p):
        for line in open(p, encoding="utf-8"):
            line = line.split("#", 1)[0].strip()
            for w in line.split():
                sy = w.split("-")
                k = next((i for i, x in enumerate(sy) if x.isupper() and len(x) > 0), 0)
                lex["".join(sy).lower()] = ([x.lower() for x in sy], k)
    return lex


LEX = lexicon()


def kern(tok):
    """'“Mijn,' -> ('“', 'Mijn', ',')"""
    m = re.match(r"^(\W*)(.*?)(\W*)$", tok, re.S)
    return m.group(1), m.group(2), m.group(3)


def lettergrepen(core):
    if not core:
        return []
    key = unicodedata.normalize("NFC", core).lower()
    if key in LEX:
        sy, _ = LEX[key]
        out, i = [], 0
        for x in sy:                                   # keep the original spelling
            out.append(core[i:i + len(x)])
            i += len(x)
        return out
    parts = DIC.inserted(core, hyphen="\x00").split("\x00")
    parts = [p for p in parts if p]
    # a split without a vowel on one side is not a syllable (pyphen with left/right=1)
    out = []
    for p in parts:
        if out and not any(c in KLINKERS for c in unicodedata.normalize("NFD", p).lower()):
            out[-1] += p
        elif out and not any(c in KLINKERS for c in unicodedata.normalize("NFD", out[-1]).lower()):
            out[-1] += p
        else:
            out.append(p)
    fixed = []                                         # pyphen keeps 'over', 'open' whole
    for p in out:
        if p.lower() in ("over", "open", "ogen", "oren", "edel", "exo", "eten"):
            fixed += [p[:1], p[1:]]
        else:
            fixed.append(p)
    return fixed


def klemtoon(core, sy):
    """Index of the stressed syllable of a word, or None for a weak word."""
    low = unicodedata.normalize("NFC", core).lower()
    if low in LEX:
        return LEX[low][1]
    for i, x in enumerate(sy):                         # the translation marks stress: Iakób
        if "́" in unicodedata.normalize("NFD", x) and not low.startswith(("á", "é")) or \
                any(c in "áéíóúý" for c in x.lower()):
            return i
    if low in ZWAK:
        return None
    if len(sy) == 1:
        return 0
    if low.startswith("aller"):
        return 2 if len(sy) > 2 else 0
    k = 1 if sy[0].lower() in ONBEKLEMTOOND_VOOR else 0   # one prefix: be-GE-ren, ver-GE-ten
    if sy[0].lower() == "te" and len(sy) > 2:          # te-RUG-, te-ZA-men
        k = 1
    if low.endswith(("teit", "ij", "ie")) and not low.endswith(("lijk", "rij")) and len(sy) > 1 \
            and sy[-1].lower() in ("teit", "ij", "pij", "nij", "rij", "lij", "die", "rie"):
        return len(sy) - 1
    if len(sy) >= 2 and sy[-1].lower() in ("in", "rin", "vin", "gin", "din") and low.endswith("in"):
        return len(sy) - 1
    return k


def formule(s):
    notes = pp.INTRO_TOK.findall(s) if s else []
    acc = [i for i, t in enumerate(notes) if t.startswith("^")]
    return len(notes), acc


def plaats(sylls, stress, n, acc, mech, open_op_accent):
    """sylls: list of syllables of the (last segment of the) half-line, stress: set of
    indices that carry phrase stress. Returns {syllable index: separator}."""
    L = len(sylls)
    marks = {}
    if L == 0 or n == 0:
        return marks
    if mech or not acc:                                # no fixed accent: last n syllables
        first = max(0, L - n)
        for i in range(first, L):
            marks[i] = "|"
        if n - (L - first):
            marks[first] = "||" * (n - (L - first))
        return marks
    st = sorted(stress)
    s_last = st[-1] if st else L - 1
    pos = {acc[-1]: s_last}
    if len(acc) == 2:
        prev = [i for i in st if i < s_last]
        s1 = prev[-1] if prev else max(0, s_last - (acc[1] - acc[0]))
        pos[acc[0]] = min(s1, max(0, s_last - 1))
    a1 = acc[0]
    s1 = pos[a1]
    have = min(a1, s1)                                 # preparatory notes
    skip = a1 - have
    for i in range(s1 - have, s1 + 1):
        marks[i] = "|"
    if skip:
        marks[s1 - have] = "||" * skip
    # between the two accents
    if len(acc) == 2:
        a2, s2 = acc[1], pos[acc[1]]
        k_mid, g = a2 - a1 - 1, s2 - s1 - 1
        i = s1 + 1
        if g >= k_mid:
            r = g - k_mid
            if k_mid == 0:
                for _ in range(r):
                    marks[i] = "="; i += 1
            else:
                marks[i] = "|"; i += 1
                for _ in range(r):
                    marks[i] = "="; i += 1
                for _ in range(k_mid - 1):
                    marks[i] = "|"; i += 1
            marks[s2] = "|"
        else:
            drop = k_mid - g
            for j in range(g):
                marks[i] = ("||" * drop) if j == 0 else "|"
                i += 1
            marks[s2] = "|" if g else "||" * drop
    # after the last accent
    a_last, s_l = acc[-1], pos[acc[-1]]
    n_after, m = n - 1 - a_last, L - 1 - s_l
    i = s_l + 1
    if m <= 0 or n_after <= 0:
        for _ in range(max(0, m)):                     # no notes left: stay on the accent
            marks[i] = "="; i += 1
    elif m <= n_after:
        for _ in range(m):
            marks[i] = "|"; i += 1
    else:
        r = m - n_after
        if open_op_accent:
            for _ in range(r):
                marks[i] = "="; i += 1
            for _ in range(n_after):
                marks[i] = "|"; i += 1
        else:
            for _ in range(n_after - 1):
                marks[i] = "|"; i += 1
            marks[i] = "|"; i += 1
            for _ in range(r):
                marks[i] = "="; i += 1
    return marks


def strip(text):
    return re.sub(r"(?:\|\|)+|\||=|/", "", text)


def pointeer_regel(text, meta, rol, intro_n=0, merge=False):
    """Try the whole intonation, then (canticles) one syllable less, then none: the
    mediation keeps all its notes (Palmer p. x, 278)."""
    tries = [intro_n] + ([intro_n - 1] if merge and intro_n > 1 else []) + [0] if intro_n else [0]
    for k in tries:
        out, kort = _pointeer_regel(text, meta, rol, k)
        if not kort:
            return out
    return _pointeer_regel(text, meta, rol, tries[0])[0]


def _pointeer_regel(text, meta, rol, intro_n=0):
    """text = source line (marks are removed first). rol = 'med' / 'slot'.
    intro_n = syllables to keep free for the intonation (split with '/')."""
    text = strip(text)
    formula = meta["mediation"] if rol == "med" else meta["ending"]
    formula = formula or meta["ending"] or meta["mediation"]
    n, acc = formule(formula)
    toon = meta["toon"].split()[-1] if meta["toon"] else ""
    fam = toon.split(".")[0]
    mech = (rol == "med" and fam in ("I", "VI")) or (rol == "slot" and toon in ("IV.7", "IV.9"))
    open_op_accent = (fam == "VII" and len(acc) == 2) or (toon == "II.1" and rol == "slot")
    # tokens with segment numbers (pauses * † split segments; the formula goes in the last)
    toks = text.split()
    seg, segs = 0, []
    for t in toks:
        segs.append(seg)
        if t in ("*", "†", "+") or t.endswith(("*", "†")):
            seg += 1
    last = segs[-1] if segs else 0
    if toks and toks[-1] in ("*", "†", "+"):
        last = segs[-1] - 0
    words = []                                         # (tok index, pre, [syll], post, stress idx)
    for ti, t in enumerate(toks):
        if t in ("*", "†", "+"):
            words.append((ti, t, [], "", None))
            continue
        pre, core, post = kern(t)
        sy = lettergrepen(core)
        words.append((ti, pre, sy, post, klemtoon(core, sy) if sy else None))
    allsyl = [(ti, j) for (ti, pre, sy, post, k) in words for j in range(len(sy))]
    intro_syl = set(allsyl[:intro_n])
    flat = [(ti, j, k == j) for (ti, pre, sy, post, k) in words if segs[ti] == last
            for j in range(len(sy)) if (ti, j) not in intro_syl]
    stress = {i for i, (_, _, st) in enumerate(flat) if st}
    marks = plaats(flat, stress, n, acc, mech, open_op_accent)
    kort = any(mk.startswith("||") for mk in marks.values())
    sep = {(flat[i][0], flat[i][1]): mk for i, mk in marks.items() if 0 <= i < len(flat)}
    out = []
    for (ti, pre, sy, post, k) in words:
        if not sy:
            out.append(pre)
            continue
        s = ""
        for j, x in enumerate(sy):
            mk = sep.get((ti, j), "")
            if not mk and j > 0 and (ti, j - 1) in intro_syl:
                mk = "/"                               # split off the intonation syllable
            s += (mk + pre if j == 0 else mk) + x
        out.append(s + post)
    return " ".join(out), kort


def herpointeer(path, toon_only=False):
    meta, verses = pp.parse_file(path)
    if not (meta["mediation"] or meta["ending"]):
        return []
    lines = open(path, encoding="utf-8").read().split("\n")
    plechtig = pp.yes(meta["plechtig"])
    n_int = len(pp.INTRO_TOK.findall(meta["intonation"])) if meta["intonation"] else 0
    changes = []
    start = None
    first = True
    for v in verses:
        for i, line in enumerate(v["lines"]):
            text, _, ln = line[:3]
            if start is None:
                start = (v, i)
            if i not in v["marked"]:
                continue
            rol = "med" if i in v["med"] else "slot"
            intro_n = 0
            if n_int and ((first and (v, i) == start and rol == "med")
                          or (plechtig and rol == "med" and start == (v, i))):
                intro_n = n_int
            first = False
            start = None
            new = pointeer_regel(text, meta, rol, intro_n, merge=plechtig)
            if new != text:
                changes.append((v["number"], text, new))
                src = lines[ln - 1]
                if text not in src:
                    raise SystemExit(f"{path}:{ln}: regel niet gevonden")
                lines[ln - 1] = src.replace(text, new, 1)
    if not toon_only:
        out = "\n".join(lines)
        if not re.search(r"^pointering\s*:", out, re.M):
            out = re.sub(r"^(toon\s*:.*)$", r"\1\npointering:    palmer", out, count=1, flags=re.M)
        open(path, "w", encoding="utf-8").write(out)
    return changes


if __name__ == "__main__":
    args = sys.argv[1:]
    toon = "--toon" in args
    for f in [a for a in args if a != "--toon"]:
        ch = herpointeer(f, toon)
        print(f"{f}: {len(ch)} regels gewijzigd")
        if toon:
            for num, a, b in ch:
                print(f"  {num}: {a}\n  {' ' * len(str(num))}  {b}")
