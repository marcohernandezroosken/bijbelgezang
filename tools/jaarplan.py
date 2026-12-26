"""Het jaarplan (Marco 16 dec. 2026): de Bijbel in één jaar, chronologisch, Oude en Nieuwe Testament tegelijk.

  - Oude Testament: de hele Septuaginta in de orthodoxe canon (zonder 4 Makkabeeën, Marco 16 dec.) met de
    Griekse delen van Enoch, één keer per jaar, in Marco's volgorde (OT hieronder);
  - Nieuwe Testament: twee keer per jaar (dag 1–183 en 184–365), in Marco's volgorde (NT hieronder);
  - per dag hele hoofdstukken, verdeeld op het aantal Griekse woorden;
  - zingen: elke dag een psalm of een oudtestamentische canticle, en een NT-canticle (cyclus in tools/cantica.py). Alle psalmen
    twee keer per jaar (psalm 118 in 11 delen, 9, 17, 68, 77, 88 en 105 in 2), met de OT-canticles aan het eind van elk van de
    vijf psalmboeken (PSALMBOEKEN, Marco 26 dec.);
  - indeling op de site (Marco 26 dec.): psalm van de week, zingen, lezen (OT, dan NT); geen ochtend en avond meer.
Dag 1 = 1 januari; in een schrikkeljaar tellen 28 en 29 februari als dezelfde dag (in lezer.js).
Uitgewerkt voorstel: Claude-document "Jaarplan lezen en zingen (voorstel)".
"""
import os
import re

import cantica

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GR = os.path.join(ROOT, "bronnen", "grieks")

# Marco's rangorde (16 dec.), met de aanpassingen uit het voorstel (3 Koninkrijken 1-11 vóór Salomons geschriften,
# na de ballingschap 1 Esdras - Haggai - Zacharia - Esther - 2 Esdras - Maleachi, 3 Makkabeeën en Gebed van Manasse erbij)
OT = [("enoch",), ("genesis",), ("exodus",), ("leviticus",), ("numeri",), ("deuteronomium",), ("job",),
      ("jozua",), ("richteren",), ("ruth",), ("1-samuel",), ("2-samuel",), ("psalmen",), ("1-koningen", 1, 11),
      ("hooglied",), ("spreuken",), ("prediker",), ("wijsheid",), ("1-koningen", 12, 99), ("2-koningen",),
      ("obadja",), ("joel",), ("jona",), ("amos",), ("hosea",), ("micha",), ("tobit",), ("jesaja",), ("nahum",),
      ("sefanja",), ("habakuk",), ("judit",), ("jeremia",), ("klaagliederen",), ("baruch",), ("brief-van-jeremia",),
      ("ezechiel",), ("susanna",), ("daniel",), ("bel",), ("1-kronieken",), ("2-kronieken",), ("gebed-van-manasse",),
      ("1-esdras",), ("haggai",), ("zacharia",), ("esther",), ("2-esdras",), ("maleachi",), ("3-makkabeeen",),
      ("sirach",), ("1-makkabeeen",), ("2-makkabeeen",)]
NT = ["jakobus", "galaten", "matteus", "1-tessalonicenzen", "2-tessalonicenzen", "marcus", "1-korintiers",
      "2-korintiers", "romeinen", "lucas", "kolossenzen", "efeziers", "filemon", "filippenzen", "handelingen",
      "1-timoteus", "titus", "1-petrus", "2-petrus", "2-timoteus", "judas", "hebreeen", "johannes", "1-johannes",
      "2-johannes", "3-johannes", "openbaring"]

DAGEN, RONDE = 365, 182          # dagen in het plan; de eerste ronde psalmen en OT-canticles (de tweede is een dag langer)

# psalm van de week (Marco 25-26 dec.): de psalmen met eigen vertaling, elke maandag de volgende. Vóór MAANDAG blijft het de eerste
# (Psalm 1 loopt dus tot en met zondag 10 januari 2027); na de laatste begint de lijst opnieuw. De browser rekent de week uit
# de datum uit. Vaste lijst, zodat het schema niet verschuift als er een vertaling bij komt: nieuwe psalmen achteraan toevoegen
MAANDAG = "2027-01-04"
WEEKPSALMEN = [*range(1, 19), 24, 33, 39, 94, 97, 104, 116, 118]

# namen in het rooster (Marco 26 dec.): alleen de Septuaginta-naam, zonder de andere naam tussen haakjes
NAMEN = {s: (f"{i} Koninkrijken", f"{i} Kingdoms")
         for i, s in enumerate(("1-samuel", "2-samuel", "1-koningen", "2-koningen"), 1)}

# De vijf psalmboeken in de Septuaginta-telling: (laatste psalm, canticles erna). De eerste vier boeken eindigen met een
# lofprijzing (40:14, 71:18-19, 88:53, 105:48); het vijfde loopt tot en met Psalm 151. De canticles staan in canonieke volgorde, met
# bij elkaar horende stukken in één groep (indeling Claude, 26 dec.).
PSALMBOEKEN = [
    (40, ["cant-mouses-zee", "cant-mouses-1", "cant-mouses-2", "cant-anna", "cant-david", "cant-ioudith", "cant-tobit-1",
          "cant-tobit-2", "cant-manasses"]),
    (71, [f"cant-hooglied-{i}" for i in range(1, 7)]),
    (88, ["cant-wijsheid", "cant-sirach", "cant-ionas", "cant-ambakoum"]),
    (105, ["cant-wijngaard", "cant-esaias-12", "cant-esaias-26a", "cant-esaias-26b", "cant-ezekias", "cant-esaias-42",
           "cant-ieremias-14"]),
    (151, [f"cant-klaagliederen-{i}" for i in range(1, 6)] + ["cant-azarias", "cant-gezegend", "cant-drie-jongemannen"]),
]

SPLIT = {9: [(1, 21), (22, 39)], 17: [(1, 25), (26, 51)], 68: [(1, 19), (20, 37)], 77: [(1, 39), (40, 72)],
         88: [(1, 19), (20, 53)], 105: [(1, 23), (24, 48)]}
LET = ["Alef", "Beth", "Gimel", "Daleth", "He", "Wau", "Zain", "Heth", "Teth", "Jod", "Kaf", "Lamed", "Mem", "Nun",
       "Samech", "Ain", "Pe", "Tsade", "Kof", "Resj", "Sin", "Tau"]


def woorden(deel, slug):
    """[(hoofdstuk, aantal Griekse woorden)] in de volgorde van het bestand."""
    out = {}
    for line in open(os.path.join(GR, deel, slug + ".txt"), encoding="utf-8"):
        if "\t" not in line or line.startswith("#"):
            continue
        ref, t = line.split("\t")[:2]
        c = ref.split(":")[0]
        out[c] = out.get(c, 0) + len(re.findall(r"\w+", t))
    return list(out.items())


def hoofdstukken(spec, deel):
    slug, lo, hi = (spec + (None, None))[:3]
    return [(slug, c, w) for c, w in woorden(deel, slug)
            if lo is None or (c.isdigit() and lo <= int(c) <= hi)]


def verdeel(chs, dagen):
    tot = sum(w for *_, w in chs)
    out = [[] for _ in range(dagen)]
    cum = i = 0
    for d in range(dagen):
        doel = tot * (d + 1) / dagen
        while i < len(chs) and (d == dagen - 1 or not out[d]
                                or (abs(cum + chs[i][2] - doel) <= abs(cum - doel) and len(chs) - i - 1 >= dagen - d - 1)):
            out[d].append(chs[i])
            cum += chs[i][2]
            i += 1
    return out


# hoofdstukken die op dezelfde dag gelezen worden (Marco 20 dec.: Openbaring 2-3, de brieven aan de gemeenten)
SAMEN = [("openbaring", "2", "3")]


def verdeel_samen(chs, dagen):
    """verdeel(), maar de hoofdstukken uit SAMEN blijven bij elkaar."""
    groepen = []
    for x in chs:
        if groepen and any(x[0] == b and x[1] == tot and groepen[-1][-1][:2] == (b, van) for b, van, tot in SAMEN):
            groepen[-1].append(x)
        else:
            groepen.append([x])
    dag = verdeel([(g, None, sum(w for *_, w in g)) for g in groepen], dagen)
    return [[x for g, _, _ in d for x in g] for d in dag]


def psalmen():
    """De 167 zang-eenheden: (psalm, eerste vers of None, laatste vers of None, rubriek)."""
    units = []
    for p in range(1, 152):
        if p == 118:
            units += [(118, k * 16 + 1, k * 16 + 16, f"{LET[2 * k]}–{LET[2 * k + 1]}") for k in range(11)]
        elif p in SPLIT:
            units += [(p, a, b, "") for a, b in SPLIT[p]]
        else:
            units.append((p, None, None, ""))
    return units


def ot_liederen():
    """Per dag van het jaar [['ps', ...], ...] of [['cant', slug]]: in elke ronde (half jaar) alle psalmen op volgorde, met
    de OT-canticles na het laatste lied van elk psalmboek (PSALMBOEKEN)."""
    assert sorted(c for _, cs in PSALMBOEKEN for c in cs) == sorted(c[0] for c in cantica.OT)
    pw = {int(c): w for c, w in woorden("lxx", "psalmen")}
    eind = {p: cs for p, cs in PSALMBOEKEN}
    uit = []
    for dagen in (RONDE, DAGEN - RONDE):
        units = [[["ps", *u]] for u in psalmen()]
        while len(units) + len(cantica.OT) > dagen:                      # twee korte naburige psalmen op één dag, niet over een boekgrens heen
            kand = [(pw[a[0][1]] + pw[b[0][1]], k) for k, (a, b) in enumerate(zip(units, units[1:]))
                    if len(a) == len(b) == 1 and a[0][2] is None and b[0][2] is None and a[0][1] not in eind]
            k = min(kand)[1]
            units[k] += units.pop(k + 1)
        ronde = []
        for i, u in enumerate(units):
            ronde.append(u)
            p = u[-1][1]
            if p in eind and (i + 1 == len(units) or units[i + 1][0][1] != p):      # ook na het laatste deel van een psalm
                ronde += [[["cant", c]] for c in eind[p]]
        assert len(ronde) == dagen, len(ronde)
        uit += ronde
    return uit


def plan():
    """-> 365 dagen: {'o': [[slug, h], ...], 'n': [[slug, h], ...], 'z': OT-lied, 'c': NT-canticle}
    met OT-lied = [['ps', psalm, van, tot, rubriek], ...] (soms twee psalmen) of [['cant', slug]]."""
    ot = [c for spec in OT for c in hoofdstukken(spec, "lxx")]
    nt = [c for s in NT for c in hoofdstukken((s,), "nt")]
    o = verdeel(ot, DAGEN)
    n = verdeel_samen(nt, 183) + verdeel_samen(nt, 182)
    return [{"o": [[s, c] for s, c, _ in o[i]], "n": [[s, c] for s, c, _ in n[i]], "z": z,
             "c": cantica.CYCLUS[i % len(cantica.CYCLUS)]} for i, z in enumerate(ot_liederen())]


if __name__ == "__main__":
    d = plan()
    print(len(d), d[0], d[349], sep="\n")
