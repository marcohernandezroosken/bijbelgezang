#!/usr/bin/env python3
"""tex2bron.py - zet latex/psalmen.tex om naar bronnen/psalm<N>.txt met pointering.

De tekst (vertaling) blijft letterlijk zoals in de LaTeX; alleen de LaTeX-opmaak,
voetnoten en kruisverwijzingen verdwijnen.  De pointering volgt de opgegeven toon:

  * \\chanta / \\chantc  = eerste halfregel  -> mediatie
  * \\chantb / \\chantd  = tweede halfregel  -> slot (ending)
  * de formule komt op de LAATSTE X lettergrepen van de halfregel (X = aantal
    noten/neumen van de formule); geen noten herhaald of weggelaten.  Staat er een
    pauze (* of †) in de halfregel, dan op de laatste X lettergrepen na de pauze.
  * de intonatie op de eerste lettergrepen van het eerste gezongen vers.
  * \\chantpauze = *  (met \\chantpar... = †);  \\diapsalma = rubriek '~ Diapsalma'.
  * \\gloria wordt de bijbelse doxologie Op. 5:13 (zoals in de andere psalmen).

Gebruik:  python3 tools/tex2bron.py      (latex/psalmen.tex + latex/cantica.tex; pip install pyphen)
De TONEN-tabel hieronder bevat per psalm de modus (bv. III.1); de noten staan in bronnen/modi.txt.
"""
import os
import re
import sys

import pyphen

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import psalmpoint as pp  # noqa: E402

# Sarum-psalter: psalm -> modus. De noten van elke modus staan centraal in
# bronnen/modi.txt; de bronbestanden krijgen alleen 'toon: <modus>'.
TONEN = {1: "I.4", 2: "III.4", 3: "VII.1", 4: "VIII.1", 5: "VIII.2",
         6: "II.1", 7: "I.3", 8: "VIII.2", 9: "VII.7", 10: "III.1",
         118: "III.5"}  # 118: Palmers enige keuze (afdelingen onleesbaar), voorlopig
# Palmers andere keuze(s) ('alternatief:')
# Weer terug als keuzeknop bovenaan de pagina (Marco 8 dec. 2026; build.py maakt per toon een pagina).
ALTERNATIEF = {1: "I.1", 2: "VIII.1", 3: "VI", 5: "II.2 II.1", 7: "I.1", 9: "I.4"}
CHAPTER = {9: "9 (9–10)", 10: "10 (11)", 118: "118 (119)"}
# Cantica (latex/cantica.tex): begin van de \alineatitel -> (bestand, naam, opschrift).
# Zonder toon in CANTICA_TONEN: recto tono (alles op de reciteertoon).
CANTICA = {
    "Kolossenzenhymne": ("ode-kolossenzen", "Belijdenis uit Kolossenzen", "Kolossenzen 1:15–20"),
    "Filippenzenhymne": ("ode-filippenzen", "Belijdenis uit Filippenzen", "Filippenzen 2:6–11"),
    "De zaligsprekingen": ("zaligsprekingen", "Zaligsprekingen", "Matthaíos 5:3–12"),
}
CANTICA_TONEN = {"ode-kolossenzen": "VIII.1", "ode-filippenzen": "VII.1", "zaligsprekingen": "I.1"}  # bestand -> modus, zie bronnen/modi.txt
RUBRIEK = {"diapsalma": "Diapsalma", "odediapsalma": "Ode van diapsalma"}
DOXOLOGIE = [
    "Aan Hem die op de troon zit en aan het Lam",
    "zij de zegen en de eer",
    "en de glorie en de kracht",
    "tot in de eeuwen van de eeuwen. Amen!",
]
# lettergreepsplitsing waar de automatische splitsing het niet goed doet
UITZONDERING = {
    "dauíd": "Da-uíd",
}

VOWELS = "aeiouyáéíóúàèìòùâêîôûäëïöü"
DIAER = "ëïöüä"
HYPH = pyphen.Pyphen(lang="nl_NL", left=1, right=1)
WARN = []


# ---------------------------------------------------------------- LaTeX
def strip_comments(t):
    return re.sub(r"(?<!\\)%[^\n]*\n?", "", t)


def group(t, i):
    """t[i] == '{' -> (inhoud, index na de sluitaccolade)."""
    assert t[i] == "{", t[i:i + 20]
    depth, j = 0, i
    while j < len(t):
        if t[j] == "{":
            depth += 1
        elif t[j] == "}":
            depth -= 1
            if depth == 0:
                return t[i + 1:j], j + 1
        j += 1
    return t[i + 1:], len(t)


def drop_macro(t, name, nargs=1):
    out, i = [], 0
    pat = re.compile(r"\\" + name + r"(?![A-Za-z])\s*")
    while True:
        m = pat.search(t, i)
        if not m:
            out.append(t[i:])
            return "".join(out)
        out.append(t[i:m.start()])
        j = m.end()
        for _ in range(nargs):
            if j < len(t) and t[j] == "{":
                _, j = group(t, j)
        i = j


def unwrap_macro(t, name, sep=""):
    """\\name{a}{b}... -> a<sep>b"""
    pat = re.compile(r"\\" + name + r"(?![A-Za-z])")
    while True:
        m = pat.search(t)
        if not m:
            return t
        j, parts = m.end(), []
        while j < len(t) and t[j] == "{":
            c, j = group(t, j)
            parts.append(c)
        t = t[:m.start()] + sep.join(parts) + t[j:]


def clean(t):
    t = t.replace("\\&", "&")
    t = t.replace("``", "“").replace("''", "”")                # LaTeX-aanhalingstekens
    t = re.sub(r"\\chant[abcd]\{.*", "", t, flags=re.S)        # geneste halfregel: apart
    for mac in ("bfootnote", "footnoteV", "footnote", "ntrefb", "ntref"):
        t = drop_macro(t, mac)
    t = re.sub(r"\\chantpauze\{\}((?:\s|\\biblepar\{\}|\{\})*)(\\chantpar(?:long|short)\{\})?",
               lambda m: " † " if m.group(2) else " * ", t)
    t = re.sub(r"\\(?:ll|llm|hll|hllm|hllM|oo|hoo)\{\}", "", t)  # oude pointering weg
    t = re.sub(r"\\(?:bfnsep|biblepar|biblenewline|chanthyphen|chantbarr|chantparlong|"
               r"chantparshort|chantsecondhalf)(?:\{\})?", "", t)
    for mac in ("chantsc", "citaat", "bibleit", "textit", "textsc", "dchantbull", "shortpoint"):
        t = unwrap_macro(t, mac)
    if "\\" in t:
        WARN.append(f"onbekende LaTeX over: {t!r}")
    t = t.replace("{", "").replace("}", "")
    return re.sub(r"\s+", " ", t).strip()


LETTER = re.compile(r"\\vers\{\}\{\s*(?:\\chanta\{|\\chantparshort\{\}\{\}\{\})?\s*\\chantit\{"
                    r"\\(?:chantsc|textsc)\{([^{}]*)\}\}\}?\s*\}")


def parse_tex(path):
    t = strip_comments(open(path, encoding="utf-8").read())
    # Hebreeuwse letterkoppen in Ps. 118 (\vers{}{\chanta{\chantit{\chantsc{2 Beth:}}}}) -> rubriek
    t = LETTER.sub(lambda m: "\\letter{" + m.group(1).strip().rstrip(":") + "}", t)
    tok = re.compile(r"\\(alineatitel|hoofdstuk|psalmintroverse|versstart|vers|chant[abcd]|"
                     r"odediapsalma|diapsalma|gloria|letter)(?![A-Za-z])")
    psalms, cur, pending = [], None, None
    for m in tok.finditer(t):
        name, j = m.group(1), m.end()
        args = []
        nargs = {"alineatitel": 1, "hoofdstuk": 1, "psalmintroverse": 3, "versstart": 2,
                 "vers": 1, "letter": 1}.get(name, 1 if name.startswith("chant") else 0)
        for _ in range(nargs):
            while j < len(t) and t[j] in " \n":
                j += 1
            c, j = group(t, j)
            args.append(c)
        if name == "alineatitel":
            cur = {"title": clean(args[0]), "intro": "", "verses": [],
                   "src": "latex/" + os.path.basename(path)}
            if pending:
                cur["num"], pending = pending, None
            psalms.append(cur)
        elif name == "hoofdstuk":
            if cur is None or cur.get("num"):        # \hoofdstuk voor \alineatitel
                pending = int(args[0])
            else:
                cur["num"] = int(args[0])
        elif name == "psalmintroverse":
            cur["intro"] = clean(args[2])
        elif name == "letter":
            if cur["verses"]:
                cur["verses"][-1].setdefault("rubrics", []).append(args[0])
            else:
                cur.setdefault("lead", []).append(args[0])
        elif name in ("vers", "versstart") and cur is None:
            # vervolg van een psalm uit een eerder bestand (bv. Ps. 17:30): met de hand
            WARN.append(f"vers {args[-1]} van psalm {pending} overgeslagen (geen \\alineatitel)")
            pending = None
        elif name in ("vers", "versstart"):
            num = args[-1].strip().split(":")[-1]          # "1:15" -> "15"
            if not num and cur["verses"]:                  # \vers{} = vervolg van het vorige vers
                continue
            cur["verses"].append({"number": num or "1", "halves": []})
        elif name.startswith("chant"):
            cur["verses"][-1]["halves"].append((name[-1], clean(args[0])))
        elif name in RUBRIEK:
            cur["verses"][-1].setdefault("rubrics", []).append(RUBRIEK[name])
        elif name == "gloria":
            cur["gloria"] = True
    return psalms


# ---------------------------------------------------------------- lettergrepen
def nuclei(w):
    """aantal klinkergroepen (ij = klinker; trema begint een nieuwe)."""
    w = w.lower()
    n, prev = 0, False
    for k, ch in enumerate(w):
        v = ch in VOWELS or (ch == "j" and k > 0 and w[k - 1] == "i")
        p1 = w[k - 1] if k else ""
        new = (ch in DIAER or (p1 == "j" and k > 1 and w[k - 2] == "i")   # trema; na 'ij'
               or (p1 == "i" and ch in "aou" and not (k > 1 and w[k - 2] in "aeou")))  # Si-on
        if v and (not prev or new):
            n += 1
        prev = v
    return n


def split_piece(p):
    """Splits een stuk met meer klinkergroepen op de gewone Nederlandse manier."""
    if nuclei(p) <= 1:
        return [p]
    low = p.lower()
    isv = [c in VOWELS or (c == "j" and k > 0 and low[k - 1] == "i") for k, c in enumerate(low)]
    # begin van de 2e klinkergroep
    starts = [k for k in range(len(p)) if isv[k] and (k == 0 or not isv[k - 1] or low[k] in DIAER)]
    s2 = starts[1]
    e1 = s2
    while e1 > 0 and not isv[e1 - 1]:
        e1 -= 1
    cons = low[e1:s2]
    if len(cons) == 0:
        cut = s2
    elif len(cons) == 1 or cons in ("ch", "sch"):
        cut = e1
    elif cons.endswith("ch") or cons.endswith("sch"):
        cut = s2 - (3 if cons.endswith("sch") else 2)
    else:
        cut = e1 + 1
    return [p[:cut]] + split_piece(p[cut:])


def syllables(word):
    """'vertrouwen,' -> ['ver', 'trou', 'wen,'] (leestekens blijven aan de randen)."""
    m = re.match(r"^([^\wÀ-ÿ]*)(.*?)([^\wÀ-ÿ]*)$", word)
    lead, core, trail = m.groups()
    if not core:
        return [word]
    if core.lower() in UITZONDERING:
        parts = UITZONDERING[core.lower()].split("-")
    else:
        parts = []
        for piece in HYPH.inserted(core).split("-"):
            parts.extend(split_piece(piece))
    if sum(nuclei(p) for p in parts) != nuclei(core) or any(nuclei(p) != 1 for p in parts):
        WARN.append(f"lettergrepen? {core} -> {'-'.join(parts)}")
    # lettergreep zonder klinker (bv. "‘s") aan de buren plakken
    parts[0] = lead + parts[0]
    parts[-1] = parts[-1] + trail
    return parts


# ---------------------------------------------------------------- pointering
def mark_end(seg, n):
    """Markeer de laatste n lettergrepen van seg met '|'. -> (tekst, gelukt)"""
    words = seg.split()
    out, left = [], n
    for w in reversed(words):
        if left <= 0:
            out.append(w)
            continue
        syl = syllables(w)
        if nuclei(w) == 0:                    # bv. een los leesteken
            out.append(w)
            continue
        take = min(left, len(syl))
        keep = "".join(syl[:len(syl) - take])
        out.append(keep + "".join("|" + s for s in syl[len(syl) - take:]))
        left -= take
    return " ".join(reversed(out)), left == 0


def point_line(text, formula, tenor, where):
    n = len(pp.parse_notes(formula, tenor))
    parts = pp.SEP.split(text)
    segs = parts[0::2]
    marked, ok = mark_end(segs[-1].strip(), n)
    if not ok:
        WARN.append(f"{where}: te weinig lettergrepen voor {formula}: {text!r}")
    parts[-1] = " " + marked if len(parts) > 1 else marked
    return re.sub(r"\s+", " ", "".join(parts)).strip()


def point_intro(text, k):
    """Splits de eerste k lettergrepen (zonder markering op de eerste)."""
    words = text.split()
    count = 0
    for wi, w in enumerate(words):
        if count >= k:
            break
        syl = syllables(w)
        if "|" in w:                           # al gemarkeerd (slot): niets doen
            count += len(w.split("|"))
            continue
        need = k - count
        if need < len(syl):
            words[wi] = "|".join(syl[:need]) + "|" + "".join(syl[need:]) if need > 1 \
                else syl[0] + "|" + "".join(syl[1:])
        else:
            words[wi] = "|".join(syl)
        count += min(len(syl), need) if need < len(syl) else len(syl)
    return " ".join(words)


def write_song(p, path, label, chapter, heading, tone, what, alt=""):
    """Schrijf een bronbestand.  tone = modus (bv. "III.1", noten uit bronnen/modi.txt)
    of None: recto tono, dan geen markeringen."""
    if tone:
        name = tone
        mode = pp.load_modes(os.path.join(ROOT, "bronnen", "modi.txt"))[name]
        intro, tenor = mode["intonation"], mode["reciting note"]
        med, end = mode["mediation"], mode["ending"]
        head = [f"toon:          {name}"]
        if alt:
            head.append(f"alternatief:   {alt}")
        note = [f"# Omgezet uit {p['src']} met tools/tex2bron.py (Sarum-psalter).",
                "# Eerste halfregel (chanta/c) = mediatie, tweede (chantb/d) = slot.",
                "# |  = volgende noot van de formule      = = zelfde noot als de vorige (verlenging)",
                "# || = sla een noot van de formule over   valt de tekst eerder af: abruptus (impliciet)"]
    else:
        head = ["subtitle:      Recto tono", "reciting note: C"]
        note = [f"# Omgezet uit {p['src']} met tools/tex2bron.py.  Nog geen toon: recto tono.",
                "# Toon later toevoegen: intonation / mediation / ending in de header en de",
                "# halfregels markeren met | = || (zie psalm14.txt)."]
    L = ["label:         " + label, "chapter:       " + chapter,
         "psalmtitle:    " + p.get("intro", ""), "heading:       " + heading,
         *head, "transpose:     G", "", *note, ""]
    L += [f"~ {rb}" for rb in p.get("lead", [])]
    k = 0                                     # rollen wisselen af over het hele gezang
    for vi, v in enumerate(p["verses"]):
        lines = []
        for kind, text in v["halves"]:
            if (kind in "ac") != (k % 2 == 0):
                WARN.append(f"{what} vers {v['number']}: halfregel {kind} krijgt in "
                            f"psalmpoint de andere rol; controleer")
            k += 1
            if tone:
                text = point_line(text, med if kind in "ac" else end, tenor,
                                  f"{what} vers {v['number']}")
            lines.append(text)
        if tone and vi == 0 and lines:
            lines[0] = point_intro(lines[0], len(pp.parse_notes(intro, tenor)))
        for i, t in enumerate(lines):
            L.append((f"{v['number']}. " if i == 0 else "   ") + t)
        for rb in v.get("rubrics", []):
            L.append(f"~ {rb}")
        L.append("")
    if p.get("gloria"):
        for i, t in enumerate(DOXOLOGIE):
            if tone:
                t = point_line(t, med if i % 2 == 0 else end, tenor, f"{what} doxologie")
            L.append(("Op. 5:13 " if i == 0 else "   ") + t)
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(L).rstrip() + "\n")
    return path


def write_psalm(p, outdir):
    n = p["num"]
    heading = re.sub(r"^Psalm[^:]*:\s*", "", p["title"]).split("|")[0].strip()
    return write_song(p, os.path.join(outdir, f"psalm{n}.txt"), "Psalm",
                      CHAPTER.get(n, str(n)), heading, TONEN[n], f"psalm {n}",
                      ALTERNATIEF.get(n, ""))


def write_canticum(p, outdir):
    key = next((k for k in CANTICA if p["title"].startswith(k)), None)
    if key is None:
        WARN.append(f"onbekend canticum: {p['title']!r} (voeg toe aan CANTICA)")
        return None
    slug, label, heading = CANTICA[key]
    return write_song(p, os.path.join(outdir, slug + ".txt"), label, "", heading,
                      CANTICA_TONEN.get(slug), label)


def main():
    srcs = sys.argv[1:] or [os.path.join(ROOT, "latex", "oud", "psalmen.tex"),
                            os.path.join(ROOT, "latex", "oud", "cantica.tex")]
    out = os.path.join(ROOT, "bronnen")
    for src in srcs:
        for p in parse_tex(src):
            if any(p["title"].startswith(k) for k in CANTICA):
                print("geschreven:", write_canticum(p, out))
            elif p.get("num") in TONEN:
                print("geschreven:", write_psalm(p, out))
    for w in WARN:
        print("LET OP:", w)


if __name__ == "__main__":
    # Verouderd (8 dec. 2026): de LaTeX in latex/boeken/ is nu de bron; tools/latex2bron.py maakt
    # de bronnen. Dit script zette de oude LaTeX (nu in latex/oud/) om en zou de bronnen overschrijven.
    if "--oud" not in sys.argv:
        raise SystemExit("verouderd: bewerk latex/boeken/ en draai tools/latex2bron.py "
                         "(met --oud kan dit script de oude LaTeX in latex/oud/ nog lezen)")
    sys.argv.remove("--oud")
    main()
