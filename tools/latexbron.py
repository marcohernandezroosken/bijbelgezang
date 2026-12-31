"""De LaTeX-bron (latex/boeken/) lezen en omzetten naar de bronnen van de site.

Opmaak van de bron (zie latex/LEESMIJ.md):
  \\boek{Iákobos}            een bijbelboek (een bestand per boek; psalmen: latex/boeken/psalmen/)
  \\hoofdstuk{1}             een hoofdstuk; tekst erna = gewone bijbeltekst
  \\psalm{11 (12)}{kop}      een psalm (LXX-nummer, MT tussen haakjes) met de beginwoorden als kop
  \\begin{ode}{slug}{naam}{plaats} ... \\end{ode}   een gezongen ode op zijn bijbelplaats
  %@ sleutel: waarde        gegevens voor de site/het psalmboek (toon, alternatief, transpose, ...)
  \\opschrift{...}           het bijbelse opschrift van een psalm
  \\vs{12}                   versnummer
  \\\\                        nieuwe regel (in een psalm/ode: nieuwe halfregel)
  \\inspr                    (bijbeltekst) deze regel springt in: poëzie
  †                         pauze in een halfregel (flexa)
  \\recitatie                (psalm/ode, begin van een regel) deze regel heeft geen formule
  \\rubriek{Diapsalma}       rubriek na het vers erboven (of vóór vers 1)
  \\doxologie                de doxologie (Openb. 5:13), alleen in het psalmboek en op de site
  \\textit{..} toegevoegde woorden, \\citaat{..} OT-citaat, \\noot{..} voetnoot, \\verw{..} verwijzing
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LATEX = os.path.join(ROOT, "latex")
BOEKEN = os.path.join(LATEX, "boeken")

ESC = {"&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_",
       "^": r"\^{}", "~": r"\~{}", "\\": r"\textbackslash{}"}
DOXOLOGIE = ["Op. 5:13 Aan Hem die op de troon zit en aan het Lam",
             "   zij de zegen en de eer",
             "   en de glorie en de kracht",
             "   tot in de eeuwen van de eeuwen. Amen!"]


def escape(s):
    return "".join(ESC.get(c, c) for c in s)


class TexFout(Exception):
    pass


def group(t, i, where):
    """t[i] == '{' -> (inhoud, index na '}')"""
    if i >= len(t) or t[i] != "{":
        raise TexFout(f"{where}: '{{' verwacht na een opdracht")
    depth, j = 0, i
    while j < len(t):
        c = t[j]
        if c == "\\":
            j += 2
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return t[i + 1:j], j + 1
        j += 1
    raise TexFout(f"{where}: '}}' ontbreekt")


def skip_ws(t, i):
    while i < len(t) and t[i] in " \t":
        i += 1
    return i


INLINE = {"textit": ("*", "*"), "emph": ("*", "*"), "citaat": ("{", "}"),
          "noot": ("[^", "]"), "verw": ("[@", "]")}
UNESC = {"&": "&", "%": "%", "$": "$", "#": "#", "_": "_", "{": "{", "}": "}", " ": " ",
         ",": "\u202f", "-": ""}


def inline(t, where, song=False):
    """LaTeX-tekst -> bronmarkering: *cursief*, {citaat}, [^noot], [@verw], [12],
    '\\n' = nieuwe regel, '\\n\\n' = alinea, '\\t' = inspringen, '\\x01' = recitatie."""
    out, i = [], 0
    while i < len(t):
        c = t[i]
        if c == "%":                                   # commentaar tot het einde van de regel
            j = t.find("\n", i)
            i = len(t) if j < 0 else j + 1
            continue
        if c == "\n":                                  # regelovergang = spatie, lege regel = alinea
            j = skip_ws(t, i + 1)
            if j < len(t) and t[j] == "\n":
                out.append("\n\n")
                while j < len(t) and t[j] in " \t\n":
                    j += 1
            else:
                out.append(" ")
            i = j
            continue
        if c == "\\":
            if t.startswith("\\\\", i):
                out.append("\n")
                i += 2
                if t.startswith("*", i):
                    i += 1
                j = skip_ws(t, i)                      # de regelovergang na \\ telt niet
                if j < len(t) and t[j] == "\n":
                    j = skip_ws(t, j + 1)
                    if j < len(t) and t[j] == "\n":    # \\ gevolgd door een lege regel
                        j -= 1
                i = j
                continue
            m = re.match(r"\\([A-Za-z]+)\s*", t[i:])
            if not m:
                ch = t[i + 1] if i + 1 < len(t) else ""
                if ch in UNESC:
                    out.append(UNESC[ch])
                    i += 2
                    continue
                if ch in "'\"`^~=.":                   # oude accentopdrachten: \'{e}
                    raise TexFout(f"{where}: gebruik de letter zelf (é, ë) in plaats van \\{ch}")
                raise TexFout(f"{where}: onbekend teken \\{ch}")
            name = m.group(1)
            i += len(m.group(0))
            if name in INLINE:
                a, b = INLINE[name]
                body, i = group(t, i, where)
                if song:                               # psalm/ode: alleen de tekst (noten niet)
                    out.append("" if name in ("noot", "verw") else inline(body, where, song))
                else:
                    out.append(a + inline(body, where) + b)
            elif name == "vs":
                body, i = group(t, i, where)
                out.append(f"[{body.strip()}] ")
                i = skip_ws(t, i)
            elif name == "inspr":
                out.append("\t")
            elif name == "recitatie":
                out.append("\x01")
            elif name == "formule":
                out.append("\x03")
            elif name in ("textbackslash",):
                out.append("\\")
                if t.startswith("{}", i):
                    i += 2
            elif name in ("ldots", "dots"):
                out.append("…")
                if t.startswith("{}", i):
                    i += 2
            else:
                raise TexFout(f"{where}: onbekende opdracht \\{name} (zie latex/LEESMIJ.md)")
            continue
        if c == "~":
            out.append("\u00a0")
            i += 1
            continue
        if t.startswith("---", i):
            out.append("—")
            i += 3
            continue
        if t.startswith("--", i):
            out.append("–")
            i += 2
            continue
        if c in "{}":                                  # losse groepering
            i += 1
            continue
        out.append(c)
        i += 1
    s = "".join(out)
    s = re.sub(r"[ \t]*\n[ \t]*\n\s*", "\n\n", s)      # lege regel = alinea
    return s


STRUCT = re.compile(r"\\(boek|hoofdstuk|psalm|opschrift|rubriek|doxologie|begin\{ode\}|end\{ode\})")


def read(path):
    """Een bronbestand -> lijst van eenheden:
    {'soort': 'hoofdstuk', 'boek', 'num', 'meta', 'tekst'}         gewone bijbeltekst
    {'soort': 'psalm'/'ode', 'boek', 'num', 'meta', 'items', ...}   gezongen tekst"""
    src = open(path, encoding="utf-8").read()
    rel = os.path.relpath(path, ROOT)
    # regelnummer bij een positie, voor foutmeldingen
    def where(pos):
        return f"{rel}:{src.count(chr(10), 0, pos) + 1}"
    units, boek, num, cur = [], None, None, None
    i, text_start = 0, 0

    def flush_text(end):
        nonlocal cur
        chunk = src[text_start:end]
        if cur is None:
            if re.sub(r"%[^\n]*", "", chunk).strip():
                if num is None:
                    raise TexFout(f"{where(text_start)}: tekst buiten een hoofdstuk")
                cur = {"soort": "hoofdstuk", "boek": boek, "num": num, "meta": {}, "raw": [],
                       "pos": where(text_start)}
                units.append(cur)
            else:
                return
        cur["raw"].append((chunk, where(text_start)))

    while True:
        m = STRUCT.search(src, i)
        # meta-regels (%@) horen bij de eenheid waarin ze staan
        nxt = m.start() if m else len(src)
        flush_text(nxt)
        if not m:
            break
        name = m.group(1)
        j = m.end()
        w = where(m.start())
        if name == "boek":
            boek, j = group(src, skip_ws(src, j), w)
            num, cur = None, None
        elif name == "hoofdstuk":
            n, j = group(src, skip_ws(src, j), w)
            num, cur = int(re.match(r"\d+", n.strip()).group(0)), None
        elif name == "psalm":
            ch, j = group(src, skip_ws(src, j), w)
            kop, j = group(src, skip_ws(src, j), w)
            cur = {"soort": "psalm", "boek": "Psalmen", "num": int(re.match(r"\d+", ch.strip()).group(0)),
                   "chapter": ch.strip(), "kop": inline(kop, w, True).strip(), "meta": {}, "raw": [], "pos": w,
                   "opschrift": ""}
            units.append(cur)
        elif name == "begin{ode}":
            slug, j = group(src, skip_ws(src, j), w)
            naam, j = group(src, skip_ws(src, j), w)
            plaats, j = group(src, skip_ws(src, j), w)
            if num is None:
                raise TexFout(f"{w}: een ode staat binnen een \\hoofdstuk")
            cur = {"soort": "ode", "boek": boek, "num": num, "slug": slug.strip(),
                   "naam": inline(naam, w, True).strip(), "kop": inline(plaats, w, True).strip(), "meta": {},
                   "raw": [], "pos": w, "opschrift": ""}
            units.append(cur)
        elif name == "end{ode}":
            if not cur or cur["soort"] != "ode":
                raise TexFout(f"{w}: \\end{{ode}} zonder \\begin{{ode}}")
            cur = None
        elif name == "opschrift":
            body, j = group(src, skip_ws(src, j), w)
            if not cur or cur["soort"] == "hoofdstuk":
                raise TexFout(f"{w}: \\opschrift alleen in een psalm of ode")
            cur["opschrift"] = inline(body, w, True).strip()
        elif name == "rubriek":
            body, j = group(src, skip_ws(src, j), w)
            if not cur or cur["soort"] == "hoofdstuk":
                raise TexFout(f"{w}: \\rubriek alleen in een psalm of ode")
            cur["raw"].append(("\x02R" + inline(body, w, True).strip() + "\x02", w))
        elif name == "doxologie":
            if not cur or cur["soort"] == "hoofdstuk":
                raise TexFout(f"{w}: \\doxologie alleen in een psalm of ode")
            cur["doxologie"] = True
        i = text_start = j
    for u in units:
        raw = "".join(c if c.startswith("\x02") else _meta(u, c, wh) for c, wh in u.pop("raw"))
        u["tekst"] = raw
        if u["soort"] != "hoofdstuk":
            u["items"] = song_items(u)
    return units


def _meta(u, chunk, wh):
    """%@-regels uit een stuk tekst halen (naar u['meta']); de rest -> bronmarkering."""
    keep = []
    for line in chunk.split("\n"):
        m = re.match(r"^\s*%@\s*([A-Za-z ]+?)\s*:\s*(.*?)\s*$", line)
        if m:
            u["meta"][m.group(1).lower()] = m.group(2)
            keep.append("%")                           # telt als commentaar
        else:
            keep.append(line)
    return inline("\n".join(keep), wh, u["soort"] != "hoofdstuk")


def song_items(u):
    """Tekst van een psalm/ode -> reeks van ('vers', nummer, [regels]), ('regels', [regels])
    (vervolg na een lege regel), ('alinea',) en ('rubriek', tekst). Een regel die met '\\x01'
    begint is recitatie (geen formule), met '\\x03' juist wel een formule."""
    items, cur = [], None
    for part in re.split(r"(\x02R.*?\x02)", u["tekst"]):
        if part.startswith("\x02R"):
            items.append(("rubriek", part[2:-1]))
            continue
        for p in re.split(r"(\n\n|\[\d+\])", part):
            if p == "\n\n":
                items.append(("alinea",))
                continue
            m = re.fullmatch(r"\[(\d+)\]", p)
            if m:
                cur = ("vers", m.group(1), [])
                items.append(cur)
                continue
            lines = [re.sub(r"\s+", " ", ln).strip() for ln in p.split("\n")]
            lines = [ln for ln in lines if ln]
            if not lines:
                continue
            if cur is None:
                raise TexFout(f"{u['pos']}: tekst buiten een vers: {lines[0][:40]!r}")
            if items[-1] is cur:
                cur[2].extend(lines)
            else:
                items.append(("regels", lines))
    for it in items:
        if it[0] == "vers" and not it[2]:
            raise TexFout(f"{u['pos']}: vers {it[1]} is leeg")
    return items


def read_all():
    files = sorted(f for f in _walk(BOEKEN) if f.endswith(".tex"))
    units = []
    for f in files:
        units += read(f)
    return units


def _walk(d):
    for root, _, names in os.walk(d):
        for n in names:
            yield os.path.join(root, n)


# --- naar de bronformaten van de site ------------------------------------------------------

SONG_HEAD = ("toon", "alternatief", "pointering", "plechtig", "psalmgewijs", "transpose")


def bible_txt(u, bron):
    """Een hoofdstuk -> bronnen/bijbel/<slug>-<n>.txt"""
    head = [f"boek: {u['boek']}", f"hoofdstuk: {u['num']}"]
    for k in ("bron", "onvolledig"):
        if u["meta"].get(k):
            head.append(f"{k}: {u['meta'][k]}")
    body = []
    for para in u["tekst"].strip().split("\n\n"):
        lines = []
        for ln in para.split("\n"):
            ind = "\t" if ln.lstrip(" ").startswith("\t") else ""
            ln = re.sub(r"[ \t]+", " ", ln).strip()
            if ln:
                lines.append(ind + ln)
        if lines:
            body.append("\n".join(lines))
    return "\n".join(head) + "\n\n" + "\n\n".join(body) + "\n"


def song_lines(u):
    """-> (header-regels, body-regels zonder pointering, lijst van (versindex, regelindex, recitatie))"""
    m = u["meta"]
    head = [f"label:         {'Psalm' if u['soort'] == 'psalm' else u['naam']}",
            f"chapter:       {u.get('chapter', '')}",
            f"psalmtitle:    {u['opschrift']}",
            f"heading:       {u['kop']}"]
    for k in SONG_HEAD:
        if m.get(k):
            head.append(f"{k + ':':<15}{m[k]}")
    body = []
    for it in u["items"]:
        if it[0] == "alinea":
            if body and body[-1] != "":
                body.append("")
        elif it[0] == "rubriek":
            body.append(f"~ {it[1]}")
        elif it[0] == "vers":
            body += [(f"{it[1]}. " if k == 0 else "   ") + ln for k, ln in enumerate(it[2])]
        else:
            body += ["   " + ln for ln in it[1]]
    while body and body[-1] == "":
        body.pop()
    if u.get("doxologie"):
        body += [""] + DOXOLOGIE
    return head, body
