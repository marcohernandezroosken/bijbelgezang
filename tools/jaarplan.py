"""Het jaarplan (Marco 16 dec. 2026): de Bijbel in één jaar, chronologisch, Oude en Nieuwe Testament tegelijk.

  - Oude Testament (avond): de hele Septuaginta in de orthodoxe canon (zonder 4 Makkabeeën, Marco 16 dec.) met de
    Griekse delen van Enóch, één keer per jaar, in Marco's volgorde (OT hieronder);
  - Nieuwe Testament (ochtend): twee keer per jaar (dag 1–183 en 184–365), in Marco's volgorde (NT hieronder);
  - per dag hele hoofdstukken, verdeeld op het aantal Griekse woorden;
  - zingen: 's ochtends een NT-canticle (cyclus van 20, tools/cantica.py), 's avonds een psalm of, op de dag dat de
    lezing bij de passage komt, een oudtestamentische canticle. Alle psalmen twee keer per jaar (psalm 118 in 11
    delen, 9, 17, 68, 77, 88 en 105 in 2).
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

# oudtestamentische canticles: op de dag dat dit hoofdstuk gelezen wordt (Deut. 32 en Tobít 13 hebben er twee)
CANT_OT = {c[0]: (c[3][0][1], c[3][0][2]) for c in cantica.OT}
CANT_OT["cant-sion"] = ("jesaja", 62)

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


def plan():
    """-> 365 dagen: {'n': [[slug, h], ...], 'o': [[slug, h], ...], 'z': zang avond, 'c': NT-canticle}
    met zang = [['ps', psalm, van, tot, rubriek], ...] (soms twee psalmen) of [['cant', slug]]."""
    ot = [c for spec in OT for c in hoofdstukken(spec, "lxx")]
    nt = [c for s in NT for c in hoofdstukken((s,), "nt")]
    o = verdeel(ot, 365)
    n = verdeel_samen(nt, 183) + verdeel_samen(nt, 182)
    waar = {}
    for i, dag in enumerate(o):
        for slug, c, _ in dag:
            waar[(slug, c)] = i
    # oudtestamentische canticles twee keer per jaar (Marco 16 dec.): op de leesdag en een half jaar later
    cdag = {}
    for slug, (boek, h) in CANT_OT.items():
        for i in (waar[(boek, str(h))], (waar[(boek, str(h))] + 182) % 365):
            while i in cdag:
                i = (i + 1) % 365
            cdag[i] = slug
    # psalmen twee keer per jaar (ronde 1: dag 1-183, ronde 2: 184-365); waar de dagen niet genoeg zijn, twee korte
    # naburige psalmen op één dag (Marco 16 dec.)
    pw = {int(c): w for c, w in woorden("lxx", "psalmen")}
    dagen = []
    for lo, hi in ((0, 183), (183, 365)):
        vrij = [i for i in range(lo, hi) if i not in cdag]
        units = [[u] for u in psalmen()]
        nodig = len(units) - len(vrij)
        while nodig > 0:
            kand = [(sum(pw[x[0]] for x in units[k] + units[k + 1]), k) for k in range(len(units) - 1)
                    if all(x[1] is None for x in units[k] + units[k + 1]) and len(units[k]) == len(units[k + 1]) == 1]
            _, k = min(kand)
            units[k] = units[k] + units.pop(k + 1)
            nodig -= 1
        assert len(units) == len(vrij), "psalmen en canticles passen niet in de dagen"
        ps = iter(units)
        for i in range(lo, hi):
            z = [["cant", cdag[i]]] if i in cdag else [["ps", *u] for u in next(ps)]
            dagen.append({"n": [[s, c] for s, c, _ in n[i]], "o": [[s, c] for s, c, _ in o[i]], "z": z,
                          "c": cantica.CYCLUS[i % len(cantica.CYCLUS)]})
    return dagen


if __name__ == "__main__":
    d = plan()
    print(len(d), d[0], d[349], sep="\n")
