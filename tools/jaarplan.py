"""Het jaarplan (Marco 16 dec. 2026; nieuw rooster 29 dec. 2026): de Bijbel in één jaar, in het tempo van het Book of Common
Prayer (1662), met elke dag een ochtend en een avond.

  - vier leesreeksen naast elkaar ('boekenleggers'), elk in Marco's volgorde, hele hoofdstukken, verdeeld op Griekse woorden:
      ochtend OT = Enoch, Wet en Profeten (OCHTEND_OT)        avond OT = Job, geschiedenis en wijsheid (de rest van OT)
      ochtend NT = evangeliën en Handelingen (EVANGELIE)      avond NT = de brieven
    Oude Testament (Septuaginta, orthodoxe canon zonder 4 Makkabeeën, met de Griekse delen van Enoch; zonder de psalmen, Hooglied,
    Klaagliederen en het Gebed van Manasses, die worden gezongen) één keer per jaar, Nieuwe Testament drie keer, Openbaring één keer als slot van het jaar;
  - zingen: de psalmen en de OT-odes vormen een cyclus van 39 dagen (ZANGCYCLUS): gelijkmatige porties in de telling van de
    Septuaginta, met de odes in tijdsvolgorde na elk van de vijf psalmboeken (Psalm 40, 71, 88, 105, 151). De cyclus begint elk
    jaar op 1 januari opnieuw. Daarnaast elke ochtend en elke avond één NT-ode (cantica.CYCLUS), en de psalm van de week.
Dag 1 = 1 januari; in een schrikkeljaar tellen 28 en 29 februari als dezelfde dag (in vandaag.js).
Voorstel met toelichting: Claude-document "Leesrooster in het tempo van het Book of Common Prayer".
"""
import os
import re

import cantica

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GR = os.path.join(ROOT, "bronnen", "grieks")

# Hooglied en Klaagliederen staan er niet in: die worden al helemaal gezongen (Marco 29 dec., 15:33); het Gebed van Manasses ook niet (Marco 29 dec., 22:26)
# Marco's rangorde (16 dec.), met de aanpassingen uit het voorstel (3 Koninkrijken 1-11 vóór Salomons geschriften,
# na de ballingschap 1 Esdras - Haggai - Zacharia - Esther - 2 Esdras - Maleachi, 3 Makkabeeën erbij)
OT = [("enoch",), ("genesis",), ("exodus",), ("leviticus",), ("numeri",), ("deuteronomium",), ("job",),
      ("jozua",), ("richteren",), ("ruth",), ("1-samuel",), ("2-samuel",), ("psalmen",), ("1-koningen", 1, 11),
      ("spreuken",), ("prediker",), ("wijsheid",), ("1-koningen", 12, 99), ("2-koningen",),
      ("obadja",), ("joel",), ("jona",), ("amos",), ("hosea",), ("micha",), ("tobit",), ("jesaja",), ("nahum",),
      ("sefanja",), ("habakuk",), ("judit",), ("jeremia",), ("baruch",), ("brief-van-jeremia",),
      ("ezechiel",), ("susanna",), ("daniel",), ("bel",), ("1-kronieken",), ("2-kronieken",),
      ("1-esdras",), ("haggai",), ("zacharia",), ("esther",), ("2-esdras",), ("maleachi",), ("3-makkabeeen",),
      ("sirach",), ("1-makkabeeen",), ("2-makkabeeen",)]
NT = ["jakobus", "galaten", "matteus", "1-tessalonicenzen", "2-tessalonicenzen", "marcus", "1-korintiers",
      "2-korintiers", "romeinen", "lucas", "kolossenzen", "efeziers", "filemon", "filippenzen", "handelingen",
      "1-timoteus", "titus", "1-petrus", "2-petrus", "2-timoteus", "judas", "hebreeen", "johannes", "1-johannes",
      "2-johannes", "3-johannes", "openbaring"]

DAGEN = 365
OCHTEND_OT = {"enoch", "genesis", "exodus", "leviticus", "numeri", "deuteronomium", "obadja", "joel", "jona", "amos", "hosea",
              "micha", "jesaja", "nahum", "sefanja", "habakuk", "jeremia", "baruch", "brief-van-jeremia",
              "ezechiel", "susanna", "daniel", "bel", "haggai", "zacharia", "maleachi"}
EVANGELIE = {"matteus", "marcus", "lucas", "handelingen", "johannes"}

# Testversies van het rooster (Marco 29 dec. 2026 vanaf 21:43; nog geen besluit): per map de boeken van de ochtend en van de avond in het OT,
# elk in tijdsvolgorde. In het NT 's ochtends de evangeliën vóór Handelingen (CHRONO_NT); de brieven en Openbaring zoals in NT.
NT_GEWISSELD = {"rooster-geschiedenis-profeten"}      # brieven 's ochtends, evangeliën en Handelingen 's avonds (Marco 29 dec., 22:37: evenwicht in lengte)
CHRONO_NT = ["matteus", "marcus", "lucas", "johannes", "handelingen"]
_WET = ["genesis", "exodus", "leviticus", "numeri", "deuteronomium"]
_SALOMO = ["spreuken", "prediker", "wijsheid"]
_PROFETEN = ["jesaja", "nahum", "sefanja", "habakuk", "jeremia", "baruch", "brief-van-jeremia", "ezechiel", "susanna", "daniel", "bel"]
TESTROOSTERS = {
    # één tijdsvolgorde over twee boekenleggers: Enoch t/m 4 Koninkrijken | Aanvullingen, profeten t/m Makkabeeën. Marco: Aanvullingen vóór de profeten
    # als context, ver van Koninkrijken (22:11); 1 en 2 Esdras naast elkaar vóór de profeten uit die tijd (22:15); Judith na de herbouw van de tempel (22:25)
    "rooster-chronologisch": (
        ["enoch", *_WET, "job", "jozua", "richteren", "ruth", "1-samuel", "2-samuel", ("1-koningen", 1, 11), *_SALOMO, ("1-koningen", 12, 99), "2-koningen"],
        ["1-kronieken", "2-kronieken", "obadja", "joel", "jona", "amos", "hosea", "micha", "tobit", *_PROFETEN,
         "1-esdras", "2-esdras", "haggai", "zacharia", "judit", "esther", "maleachi", "3-makkabeeen", "sirach", "1-makkabeeen", "2-makkabeeen"]),
    # Marco 22:26: ochtend = geschiedenis, avond = profeten en wijsheid, elk chronologisch. De Aanvullingen 's avonds als context bij de profeten (keuze Claude:
    # niet direct na Koninkrijken, en de avond is anders maar een derde), met Salomo's boeken na 2 Aanvullingen 9
    "rooster-geschiedenis-profeten": (
        [*_WET, "jozua", "richteren", "ruth", "1-samuel", "2-samuel", "1-koningen", "2-koningen", "tobit", "1-esdras", "2-esdras", "judit", "esther",
         "3-makkabeeen", "1-makkabeeen", "2-makkabeeen"],
        ["enoch", "job", "1-kronieken", ("2-kronieken", 1, 9), *_SALOMO, ("2-kronieken", 10, 99),
         "obadja", "joel", "jona", "amos", "hosea", "micha", *_PROFETEN, "haggai", "zacharia", "maleachi", "sirach"])
}

# psalm van de week (Marco 25-26 dec.): de psalmen met eigen vertaling, elke maandag de volgende. Tot en met de datum in EERST is het die psalm,
# daarna Psalm 1 (tot en met zondag 10 januari 2027); na de laatste begint de lijst opnieuw. De browser rekent de week uit
# de datum uit. Vaste lijst, zodat het schema niet verschuift als er een vertaling bij komt: nieuwe psalmen achteraan toevoegen
MAANDAG = "2027-01-04"
EERST = (24, "2027-01-04")        # Marco 26 dec.: tot en met deze datum Psalm 24; daarna de gewone lijst (Psalm 1 vanaf dinsdag 5 januari)
WEEKPSALMEN = [*range(1, 19), 24, 33, 39, 94, 97, 104, 116, 118]

# Psalmen en OT-odes: 39 dagen, per dag (ochtend, avond) (Marco 29 dec. 2026). Getal = psalm (van-tot, of psalm:vers-vers), woord = ode
# (cant-<woord>). Sinds 29 dec. (keuze Marco) niet meer de dagporties van het BCP, maar gelijkmatig verdeeld op het aantal woorden van
# de zangtekst (541-1026 per portie; was 404-1302), in dezelfde volgorde; daarvoor zijn Psalm 77 (na vers 39) en 118 (per acht) gesplitst.
ZANGCYCLUS = [
    ("1-5", "6-8"),
    ("9", "10-13"),
    ("14-16", "17"),
    ("18-20", "21-22"),
    ("23-25", "26-28"),
    ("29-30", "31-33"),
    ("34-35", "36"),
    ("37-38", "39-40"),
    ("mouses-zee mouses-1", "mouses-2"),
    ("anna david 41", "42-43"),
    ("44-46", "47-48"),
    ("49-50", "51-54"),
    ("55-57", "58-60"),
    ("61-63", "64-66"),
    ("67", "68-69"),
    ("70-71", "hooglied-1 hooglied-2"),
    ("hooglied-3 hooglied-4", "hooglied-5"),
    ("hooglied-6 wijsheid", "72-73"),
    ("74-76", "77:1-39"),
    ("77:40-72 78", "79-81"),
    ("82-84", "85-87"),
    ("88", "ionas tobit-1 tobit-2 wijngaard"),
    ("esaias-12 esaias-26a esaias-26b", "89-90"),
    ("91-93", "94-96"),
    ("97-100", "101-102"),
    ("103", "104"),
    ("105", "ezekias esaias-42 manasses"),
    ("ambakoum", "ioudith ieremias-14"),
    ("106", "107-108"),
    ("109-112", "113-116"),
    ("117 118:1-16", "118:17-64"),
    ("118:65-112", "118:113-168"),
    ("118:169-176 119-123", "124-130"),
    ("131-134", "135-137"),
    ("138-140", "141-143"),
    ("144-146", "147-151"),
    ("klaagliederen-1", "klaagliederen-2"),
    ("klaagliederen-3", "klaagliederen-4 klaagliederen-5"),
    ("azarias gezegend", "drie-jongemannen sirach"),
]
GESPLITST = {77: 72, 118: 176}       # psalm: aantal verzen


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


def zangdeel(tekst):
    """'40 mouses-zee' -> [('ps', 40, None, None), ('cant', 'cant-mouses-zee')]"""
    uit = []
    for x in tekst.split():
        if not x[0].isdigit():
            uit.append(("cant", "cant-" + x))
        elif ":" in x:
            p, vs = x.split(":")
            uit.append(("ps", int(p), *map(int, vs.split("-"))))
        else:
            van, _, tot = x.partition("-")
            uit += [("ps", p, None, None) for p in range(int(van), int(tot or van) + 1)]
    return uit


def controleer_cyclus():
    """Elke psalm en elke OT-ode precies één keer in de zangcyclus."""
    alles = [x for dag in ZANGCYCLUS for deel in dag for x in zangdeel(deel)]
    ps = [x[1] for x in alles if x[0] == "ps" and x[2] is None]
    deel = {p: [v for x in alles if x[:2] == ("ps", p) and x[2] for v in range(x[2], x[3] + 1)] for p in GESPLITST}
    odes = [x[1] for x in alles if x[0] == "cant"]
    if (ps != [p for p in range(1, 152) if p not in GESPLITST] or any(deel[p] != list(range(1, n + 1)) for p, n in GESPLITST.items())
            or sorted(odes) != sorted(c[0] for c in cantica.OT)):
        raise SystemExit("tools/jaarplan.py: ZANGCYCLUS bevat niet elke psalm en elke OT-ode (cantica.OT) precies één keer")


def nt_lezingen(evangelie=None):
    """(ochtend, avond): 365 lezingen elk. Drie rondes evangeliën en Handelingen, drie rondes brieven, dan Openbaring op de
    plaatsen die overblijven (eerst alleen 's ochtends, de laatste dagen ook 's avonds)."""
    ch = lambda s: [[x[:2]] for x in hoofdstukken((s,), "nt")]
    samen = lambda lijst, paren: [sum(lijst[i:i + 2], []) if i + 1 in paren else lijst[i]
                                  for i in range(len(lijst)) if i not in paren]
    ochtend = [x for s in evangelie or [s for s in NT if s in EVANGELIE] for x in ch(s)] * 3
    brieven = [x for s in NT if s not in EVANGELIE and s != "openbaring" for x in ch(s)]
    k = brieven.index([("2-johannes", "1")])                    # 2 en 3 Johannes op één avond
    avond = (brieven[:k] + [brieven[k] + brieven[k + 1]] + brieven[k + 2:]) * 3
    # Openbaring 2-3 bij elkaar (Marco 20 dec.); 10-11 en 15-16 ook, zodat het precies past
    op = samen(ch("openbaring"), {2, 10, 15})
    if len(ochtend) + len(avond) + len(op) != 2 * DAGEN:
        raise SystemExit("tools/jaarplan.py: het NT past niet in 730 lezingen")
    while op:
        if len(ochtend) <= len(avond):
            ochtend.append(op.pop(0))
        else:
            avond.append(op.pop(0))
    return ochtend, avond


def plan(test=None):
    """-> 365 dagen: [ochtend, avond], elk {'z': psalmen/OT-odes, 'o': [[slug, h], ...], 'n': [[slug, h], ...], 'c': NT-ode}
    met z = [('ps', psalm, van, tot) of ('cant', slug), ...] (van/tot None = de hele psalm)."""
    controleer_cyclus()
    ot = [c for spec in OT if spec[0] != "psalmen" for c in hoofdstukken(spec, "lxx")]
    if test:                            # een testrooster (sleutel van TESTROOSTERS)
        delen = [[c for b in boeken for c in hoofdstukken(b if isinstance(b, tuple) else (b,), "lxx")] for boeken in TESTROOSTERS[test]]
        if sorted(delen[0] + delen[1]) != sorted(ot):
            raise SystemExit(f"tools/jaarplan.py: testrooster {test} bevat niet precies dezelfde hoofdstukken als het gewone rooster")
        o = [verdeel(d, DAGEN) for d in delen]
    else:
        o = [verdeel([c for c in ot if (c[0] in OCHTEND_OT) == ochtend], DAGEN) for ochtend in (True, False)]
    n = nt_lezingen(CHRONO_NT if test else None)
    if test in NT_GEWISSELD:
        n = n[::-1]
        # Openbaring weer in leesvolgorde: per dag eerst de ochtend, dan de avond
        plek = [(i, d) for i in range(DAGEN) for d in (0, 1) if n[d][i][0][0] == "openbaring"]
        for (i, d), x in zip(plek, sorted((n[d][i] for i, d in plek), key=lambda x: int(x[0][1]))):
            n[d][i] = x
    m = len(cantica.CYCLUS)
    uit = []
    for i in range(DAGEN):
        # twee NT-odes per dag; bij een even aantal schuift de reeks na elke ronde één op, zodat ochtend en avond wisselen
        k = 2 * i + (i // (m // 2) if m % 2 == 0 else 0)
        uit.append([{"z": zangdeel(ZANGCYCLUS[i % len(ZANGCYCLUS)][d]), "o": [[s, c] for s, c, _ in o[d][i]],
                     "n": [list(x) for x in n[d][i]], "c": cantica.CYCLUS[(k + d) % m]} for d in (0, 1)])
    return uit


if __name__ == "__main__":
    for i, (a, b) in enumerate(plan(), 1):
        if i in (1, 191, 352, 360, 361, 365):
            print(i, a, b, sep="\n")
