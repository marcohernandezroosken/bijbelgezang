#!/usr/bin/env python3
"""punteer.py - geef een recto-tono-bronbestand een modus en zet de pointering.

Gebruik:  python3 tools/punteer.py bronnen/psalm16.txt III.5 [VII.7]
          (derde argument = Palmers tweede keuze, komt als "(of VII.7)" op de pagina)

* De header krijgt 'toon:' (en 'alternatief:'); 'subtitle:' / 'reciting note:' /
  'tenor:' verdwijnen (die komen uit bronnen/modi.txt).
* Elke halfregel krijgt de formule op de LAATSTE X lettergrepen (X = aantal noten), zoals
  tools/tex2bron.py dat doet: mechanisch, zonder op de klemtoon te letten.
* Een regel die eindigt op * of † loopt door in de volgende (samen één halfregel).
* Per vers wisselen mediatie en slot af (eindigt een vers op een pauze, dan telt het
  volgende vers mee, bv. Luk. 1:73/74). Heeft een vers een oneven aantal halfregels,
  dan blijft de EERSTE ongemarkeerd (recitatie, als een flexa), zodat elk vers op een
  slot eindigt.
* De intonatie komt op de eerste lettergrepen van vers 1.
De tekst zelf verandert niet (alleen scheidingstekens | worden toegevoegd).
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import psalmpoint as pp  # noqa: E402
import tex2bron as tb  # noqa: E402

VERSE = re.compile(r"^(\d+\.?\s+|(?:[1-3]\s?)?[A-Za-z]{1,6}\.\s?\d+[:,]\d+(?:[-–]\d+)?\s+)")
HEADKEY = re.compile(r"^([A-Za-z_ ]+?)\s*:\s*(.*)$")
DROP = ("subtitle", "reciting note", "tenor", "intonation", "mediation", "ending",
        "toon", "alternatief")


def punteer(path, name, alt=""):
    modes = pp.load_modes(os.path.join(ROOT, "bronnen", "modi.txt"))
    m = modes[name]
    tenor, med, end, intro = m["reciting note"], m["mediation"], m["ending"], m["intonation"]
    raw = open(path, encoding="utf-8").read().split("\n")

    # header: tot de eerste lege regel
    hi = raw.index("")
    head, body = raw[:hi], raw[hi:]
    out, placed = [], False
    for line in head:
        k = HEADKEY.match(line)
        if k and k.group(1).lower() in DROP:
            if not placed:
                out.append(f"toon:          {name}")
                if alt:
                    out.append(f"alternatief:   {alt}")
                placed = True
            continue
        out.append(line)
    if not placed:
        out.insert(len(out) - 1, f"toon:          {name}")

    # verzen verzamelen: [(index in body, tekst zonder versnummer, prefix)]
    verses, cur = [], None
    for i, line in enumerate(body):
        s = line.strip()
        if not s or s.startswith("#") or s.startswith("~"):
            continue
        v = VERSE.match(line)
        if v:
            cur = []
            verses.append(cur)
            cur.append([i, v.group(1), line[v.end():]])
        elif cur is not None:
            ind = line[:len(line) - len(line.lstrip())]
            cur.append([i, ind, line.strip()])

    warn = []
    # verzen die op een pauze eindigen lopen door in het volgende vers (Luk. 1:73/74):
    # die vormen samen één reeks halfregels
    runs, run = [], []
    for v in verses:
        run.append(v)
        if not pp.TRAIL_PAUSE.search(v[-1][2]):
            runs.append(run)
            run = []
    if run:
        runs.append(run)
    for run in runs:
        groups, g = [], []
        for item in (it for v in run for it in v):   # halfregels: regel op * of † loopt door
            g.append(item)
            if not pp.TRAIL_PAUSE.search(item[2]):
                groups.append(g)
                g = []
        if g:
            groups.append(g)
        start = len(groups) % 2               # oneven: eerste halfregel = recitatie
        for gi, grp in enumerate(groups[start:]):
            last = grp[-1]
            formula = med if gi % 2 == 0 else end
            last[2] = tb.point_line(last[2], formula, tenor, f"{os.path.basename(path)} {last[1].strip()}")
    if verses:
        first = verses[0][0]
        if pp.SYLSEP.search(first[2]) is None:   # recitatie- of doorloopregel
            warn.append("vers 1 begint met een ongemarkeerde regel: intonatie zonder splitsing")
        else:
            first[2] = tb.point_intro(first[2], len(pp.parse_notes(intro, tenor)))
    for v in verses:
        for i, pre, text in v:
            body[i] = pre + text

    # het oude 'recto tono'-commentaar vervangen
    body = [b for b in body if not b.startswith("# Recto tono")
            and not b.startswith("# Nog geen toon") and not b.startswith("# de header en de halfregels")
            and not b.startswith("# Omgezet uit latex/cantica.tex")
            and not b.startswith("# Toon later toevoegen") and not b.startswith("# halfregels markeren")]
    note = (f"# Modus {name}" + (" uit de Sarum-psalter (Palmer)" if path.split(os.sep)[-1].startswith("psalm") else "")
            + (f"; tweede keuze {alt}" if alt else "")
            + ". Pointering mechanisch gezet met tools/punteer.py\n"
            "# (laatste lettergrepen, niet op klemtoon gecontroleerd). Tekst letterlijk van de vertaler.")
    while body and body[0] == "":
        body.pop(0)
    text = "\n".join(out) + "\n\n" + note + "\n\n" + "\n".join(body)
    open(path, "w", encoding="utf-8").write(text.rstrip() + "\n")
    return warn + tb.WARN


if __name__ == "__main__":
    for w in punteer(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else ""):
        print("LET OP:", w)
