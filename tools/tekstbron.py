"""De tekstbron van de vertaling: tekst/*.md (eenvoudige notatie, zie tekst/LEESMIJ.md).

Leest de .md-bestanden in dezelfde eenheden als latexbron.read (hoofdstuk / psalm / ode) en
schrijft er de LaTeX van (latex/boeken/, voor bijbel.tex). latex2bron.py maakt er de bronnen
van de site van, met pointering.

Notatie (kort):
  # Iákobos                       boek (bestand tekst/<slug>.md)
  ## 2                            hoofdstuk
  # Psalm 11 (12) | beginwoorden  psalm (bestand tekst/psalmen/psalm011.md)
  ### ode-mariam | Ode van Mariám | Lóukas 1:46–55     een gezongen ode (tot de volgende kop of ---)
  toon: VII.1                     gegevens, direct onder de kop
  > Een psalm van Dauíd.          opschrift
  [12]                            versnummer
  *woorden*  {citaat}  [^voetnoot]  [@verwijzing]
  lege regel = alinea; bijbeltekst: een regel die inspringt = poëzie
  psalm/ode: elke regel = halfregel, † = pauze, ~ Diapsalma = rubriek,
             [doxologie], [recitatie] / [formule] aan het begin van een regel,
             | = hier begint de formule (eigen pointering, ook midden in een woord: voor|spoedig)
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import latexbron as lb  # noqa: E402

TEKST = os.path.join(ROOT, "tekst")
# mappen in tekst/ die geen vertaling zijn: vertaalnoten (lezer.vertaalnoten) en de regelverdeling van Engelse gezangen
# (tools/brenton_psalmen.py, regelbestanden)
GEEN_VERTALING = ("vertaalnoten", "engels")
META = ("toon", "alternatief", "pointering", "plechtig", "psalmgewijs", "transpose", "bron", "onvolledig")


class Fout(lb.TexFout):
    pass


def strip_song(s):
    """Psalm/ode-regel -> tekst voor de bron (zonder noten, citaat-haken, cursief-sterretjes rond woorden)."""
    out, i = [], 0
    while i < len(s):
        if s.startswith("[^", i) or s.startswith("[@", i):
            depth, j = 0, i
            while j < len(s):
                depth += {"[": 1, "]": -1}.get(s[j], 0)
                if depth == 0:
                    break
                j += 1
            i = j + 1
            continue
        if s[i] in "{}":
            i += 1
            continue
        out.append(s[i])
        i += 1
    t = re.sub(r"\*(\S[^*]*\S|\S)\*", r"\1", "".join(out))      # *woord* = cursief, losse * = pauze
    t = re.sub(r"\s*\|\s+|\s+\|\s*", " |", t)               # eigen '|': hier begint de formule
    return re.sub(r"\s+", " ", t).strip()


def zonder_streep(s):
    """De eigen '|' van de vertaler (begin van de formule) hoort niet in de leestekst."""
    return re.sub(r"\s*\|\s*", lambda m: " " if m.group(0) != "|" else "", s)


def read(path):
    rel = os.path.relpath(path, ROOT)
    lines = open(path, encoding="utf-8").read().split("\n")
    units, boek, num, cur = [], None, None, None

    def new(u):
        nonlocal cur
        cur = u
        u.update(meta={}, src=rel, body=[], head=True)
        units.append(u)

    for ln, line in enumerate(lines, 1):
        w = f"{rel}:{ln}"
        s = line.strip()
        m = re.match(r"^(#{1,3})\s+(.*?)\s*$", line)
        if m:
            lvl, t = len(m.group(1)), m.group(2)
            if lvl == 1 and re.match(r"^Psalm\s", t):
                ch, _, kop = t[6:].partition("|")
                ch = ch.strip()
                boek, num = "Psalmen", int(re.match(r"\d+", ch).group(0))
                new({"soort": "psalm", "boek": "Psalmen", "num": num, "chapter": ch,
                     "kop": kop.strip(), "opschrift": "", "pos": w})
            elif lvl == 1:
                boek, num, cur = t, None, None
            elif lvl == 2:
                if not re.fullmatch(r"\d+", t):
                    raise Fout(f"{w}: een hoofdstuk is '## <nummer>'")
                num = int(t)
                new({"soort": "hoofdstuk", "boek": boek, "num": num, "pos": w})
            else:
                parts = [p.strip() for p in t.split("|")]
                if len(parts) != 3 or num is None:
                    raise Fout(f"{w}: een ode is '### slug | naam | plaats' binnen een hoofdstuk")
                new({"soort": "ode", "boek": boek, "num": num, "slug": parts[0], "naam": parts[1],
                     "kop": parts[2], "opschrift": "", "pos": w})
            continue
        if cur is None:
            if s:
                raise Fout(f"{w}: tekst vóór de eerste kop")
            continue
        if s == "---":                                   # einde van een ode: het hoofdstuk gaat verder
            if cur["soort"] != "ode":
                raise Fout(f"{w}: --- sluit alleen een ode af")
            new({"soort": "hoofdstuk", "boek": boek, "num": num, "pos": w})
            continue
        if cur["head"]:
            mm = re.match(r"^([a-z ]+?)\s*:\s*(.*)$", s)
            if mm and mm.group(1) in META:
                cur["meta"][mm.group(1)] = mm.group(2)
                continue
            if not s:
                continue
            cur["head"] = False
        cur["body"].append((line, w))
    for u in units:
        if u["soort"] == "psalm":
            standaard_meta(u)
        body = u.pop("body")
        u.pop("head")
        while body and not body[-1][0].strip():
            body.pop()
        if u["soort"] == "hoofdstuk":
            u["regels"] = body                           # voor de LaTeX
            u["tekst"] = chapter_text(body)
        else:
            song(u, body)
    return [u for u in units if u["soort"] != "hoofdstuk" or u["tekst"].strip() or u["meta"]]


_STANDAARD = None


def standaardtonen():
    """{LXX-nummer: toon} uit de kolom 'Standaard' van standaardtonen.md (Palmers opties)."""
    global _STANDAARD
    if _STANDAARD is None:
        _STANDAARD = {}
        p = os.path.join(ROOT, "standaardtonen.md")
        if os.path.exists(p):
            for line in open(p, encoding="utf-8"):
                m = re.match(r"^\|\s*(\d+)\s*\|[^|]*\|[^|]*\|\s*([IVX]+(?:\.\d+)?(?:-nl)?)\s*\|", line)
                if m:
                    _STANDAARD[int(m.group(1))] = m.group(2)
    return _STANDAARD


def standaard_meta(u):
    """Een psalm zonder `toon:` krijgt de standaardtoon uit standaardtonen.md, met `pointering: palmer`
    en `transpose: G` (Marco 20 dec. 2026). `toon: recto tono` (of `toon: geen`) = bewust zonder melodie."""
    m = u["meta"]
    if m.get("toon", "").strip().lower() in ("recto tono", "geen"):
        del m["toon"]
        return
    if m.get("toon"):
        return
    toon = standaardtonen().get(u["num"])
    if not toon:
        return
    m["toon"] = toon
    m.setdefault("pointering", "palmer")
    m.setdefault("transpose", "G")


def chapter_text(body):
    paras, cur = [], []
    for line, _ in body:
        if not line.strip():
            if cur:
                paras.append(cur)
            cur = []
            continue
        cur.append(("\t" if line[:1] in " \t" else "") + line.strip())
    if cur:
        paras.append(cur)
    return "\n\n".join("\n".join(p) for p in paras)


def song(u, body):
    items, cur, raw = [], None, []
    for line, w in body:
        line = re.sub(r"(?<=\s)\+(?=\s|$)", "†", line)  # losse '+' = '†' (pauze; Marco 13 dec.)
        s = line.strip()
        if not s:
            if items and items[-1] != ("alinea",):
                items.append(("alinea",))
            continue
        if s.startswith(">"):
            u["opschrift"] = (u["opschrift"] + " " + s[1:].strip()).strip()
            continue
        if s.startswith("~"):
            items.append(("rubriek", s[1:].strip()))
            continue
        if s.lower() == "[doxologie]":
            u["doxologie"] = True
            continue
        m = re.match(r"^\[(\d+)\]\s*(.*)$", s)
        text = m.group(2) if m else s
        mark = ""
        mm = re.match(r"^\[(recitatie|formule)\]\s*(.*)$", text, re.I)
        if mm:
            mark = "\x01" if mm.group(1).lower() == "recitatie" else "\x03"
            text = mm.group(2)
        if m:
            cur = ("vers", m.group(1), [], [])
            items.append(cur)
        elif cur is None:
            raise Fout(f"{w}: tekst buiten een vers (begin een vers met [nummer])")
        elif items[-1] is not cur and items[-1][0] != "regels":
            items.append(("regels", [], []))
        tgt = cur if items[-1] is cur else items[-1]
        bron = strip_song(text)
        if bron.count("|") > 1:
            raise Fout(f"{w}: hooguit één | per halfregel (het begin van de formule)")
        tgt[-2].append(mark + bron)                     # voor de bron
        tgt[-1].append((mark, text))                    # voor de LaTeX
    while items and items[-1] == ("alinea",):
        items.pop()
    u["items"] = [(it[0], it[1], it[2]) if it[0] == "vers" else (it[0], it[1]) if it[0] == "regels"
                  else it for it in items]
    u["tex_items"] = items


def read_all():
    units = []
    for root, _, names in os.walk(TEKST):
        if os.path.basename(root) in GEEN_VERTALING:
            continue
        for n in sorted(names):
            if n.endswith(".md") and n != "LEESMIJ.md":
                units += read(os.path.join(root, n))
    return units


# --- LaTeX ---------------------------------------------------------------------------------

def tex(s):
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    from bron2latex import tex_inline
    return tex_inline(s)


def unit_tex(u):
    out = []
    if u["soort"] == "hoofdstuk":
        out.append(f"\\hoofdstuk{{{u['num']}}}")
        for k in META:
            if u["meta"].get(k):
                out.append(f"%@ {k}: {u['meta'][k]}")
        prev_blank = True
        for line, _ in u["regels"]:
            if not line.strip():
                if not prev_blank:
                    out.append("")
                prev_blank = True
                continue
            t = tex(line.strip())
            if line[:1] in " \t":
                t = "\\inspr " + t
            if not prev_blank:
                out[-1] += " \\\\"
            elif out[-1] != "":
                out.append("")
            out.append(t)
            prev_blank = False
        return "\n".join(out)
    if u["soort"] == "psalm":
        out.append(f"\\psalm{{{u['chapter']}}}{{{lb.escape(u['kop'])}}}")
    else:
        out.append(f"\\begin{{ode}}{{{u['slug']}}}{{{lb.escape(u['naam'])}}}{{{lb.escape(u['kop'])}}}")
    for k in lb.SONG_HEAD:
        if u["meta"].get(k):
            out.append(f"%@ {k}: {u['meta'][k]}")
    if u["opschrift"]:
        out.append(f"\\opschrift{{{tex(u['opschrift'])}}}")
    out.append("")
    mk = {"\x01": "\\recitatie ", "\x03": "\\formule ", "": ""}
    for it in u["tex_items"]:
        if it[0] == "alinea":
            out.append("")
        elif it[0] == "rubriek":
            out.append(f"\\rubriek{{{tex(it[1])}}}")
        else:
            ls = [mk[m] + tex(zonder_streep(t)) for m, t in it[-1]]
            first = f"\\vs{{{it[1]}}} " if it[0] == "vers" else "  "
            out.append(first + (" \\\\\n  ".join(ls)))
    if u.get("doxologie"):
        if out[-1] != "":
            out.append("")
        out.append("\\doxologie")
    if u["soort"] == "ode":
        out.append("\\end{ode}")
    return "\n".join(out)


def book_tex(units):
    """Eenheden van één .md-bestand -> LaTeX."""
    out, last = [], None
    if units and units[0]["soort"] != "psalm":
        out.append(f"\\boek{{{units[0]['boek']}}}")
    for u in units:
        if u["soort"] == "ode" and u["num"] != last:
            out += ["", f"\\hoofdstuk{{{u['num']}}}"]
        out += ["", unit_tex(u)]
        last = u["num"]
    return "\n".join(out).strip() + "\n"
