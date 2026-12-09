#!/usr/bin/env python3
"""Toets de pointering van de bronnen aan Palmers regels (zie POINTERING.md).

    python3 tools/controleer_pointering.py                 # alle bronnen, samenvatting
    python3 tools/controleer_pointering.py -v bronnen/psalm16.txt   # elke melding

Drie soorten meldingen, alle alleen een aanwijzing (de klemtoon weet het script niet):
  ACCENT  de lettergreep op een accentnoot (vet op de pagina) is een voorvoegsel dat
          in het Nederlands vrijwel nooit de klemtoon heeft (be-, ge-, ver-, ...).
          Een kort woordje (de, en, van) op het accent mag wel (keuze Marco, 6 dec.).
  REKT    meer dan één extra lettergreep op één noot (twee '=' achter elkaar). Eén
          extra is gewoon, twee zeldzaam, meer heel uitzonderlijk.
  OPEN    na een accentnoot staat '=': de overtollige lettergreep blijft op de
          accenttoon. Palmer zet zo'n lettergreep op zijn open noot, en die ligt
          meestal op de toon van de VOLGENDE noot (dan '|' op de lettergreep na het
          accent en '=' op de rest). Uitzonderingen waar de open noot wel op de
          accenttoon ligt: het tweede accent van toon VII en het slot van toon II.1.
"""
import glob, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import psalmpoint as pp

ZWAK = {"de", "het", "een", "en", "van", "te", "in", "op", "aan", "voor", "met", "tot", "om",
        "uit", "bij", "door", "naar", "hun", "mijn", "uw", "die", "dat", "als",
        "of", "maar", "want"}                     # hele woorden (niet: Zijn, zij, ...)
VOOR = {"be", "ge", "ver", "ont", "her"}         # eerste lettergreep van een langer woord


def kaal(s):
    return "".join(c for c in s.lower() if c.isalpha())


def toets(path):
    meta, verses = pp.parse_file(path)
    if not (meta["mediation"] or meta["ending"]):
        return []
    toon = meta["toon"].split()[-1] if meta["toon"] else ""
    fam = toon.split(".")[0]
    uit = []
    for v in verses:
        for i, line in enumerate(v["lines"]):
            if i not in v["marked"]:
                continue
            slot = i not in v["med"]
            words = [w for d in pp.source_line_display(meta, v, i) for w in d]
            syl, plaats = [], []
            for w in words:
                for j, x in enumerate(w):
                    syl.append(x)
                    plaats.append((j, len([y for y in w if y[0] not in pp.SYMS])))
            runs = re.findall(r"(?:=[^|=]*)+", re.sub(r"(?:\|\|)+|\|", "|", line[0]))
            if any(r.count("=") >= 2 for r in runs):
                uit.append(("REKT", v["number"], line[0]))
            accs = [k for k, x in enumerate(syl) if isinstance(x[0], pp.Acc)]
            for k in accs:
                woord = kaal(syl[k][0])
                j, n = plaats[k]
                if j == 0 and n > 1 and woord in VOOR:
                    uit.append(("ACCENT", v["number"], line[0]))
                nxt = syl[k + 1] if k + 1 < len(syl) else None
                if (nxt and nxt[1] and nxt[1] == syl[k][1] and not isinstance(nxt[0], pp.Acc)
                        and nxt[0] not in pp.SYMS):
                    laatste = k == accs[-1]
                    goed = laatste and (fam == "VII" or (toon.removesuffix("-nl") == "II.1" and slot))
                    if not goed:
                        uit.append(("OPEN", v["number"], line[0]))
    return uit


def main(args):
    verbose = "-v" in args
    files = [a for a in args if a != "-v"] or sorted(
        glob.glob(os.path.join(ROOT, "bronnen", "*.txt")))
    tot = {"ACCENT": 0, "REKT": 0, "OPEN": 0}
    for f in files:
        if os.path.basename(f) == "modi.txt":
            continue
        uit = toets(f)
        if not uit:
            continue
        n = {s: sum(1 for u in uit if u[0] == s) for s in tot}
        for s in tot:
            tot[s] += n[s]
        print(f"{os.path.relpath(f, ROOT)}: " + ", ".join(f"{k} {n[k]}" for k in tot))
        if verbose:
            for soort, num, tekst in uit:
                print(f"   {soort:6} v{num}: {tekst}")
    print("totaal: " + ", ".join(f"{k} {tot[k]}" for k in tot))


if __name__ == "__main__":
    main(sys.argv[1:])
