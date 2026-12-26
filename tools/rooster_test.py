"""Testversie van het nieuwe leesrooster (Marco 25 dec. 2026). Het gewone jaarplan (tools/jaarplan.py) blijft zoals het is.

  - psalm van de week, bovenaan (WEEKPSALMEN, de psalmen met eigen vertaling): elke maandag de volgende; de eerste
    loopt van vrijdag 1 tot en met zondag 10 januari 2027 (Marco 25 dec.). De browser rekent de week uit de datum uit;
  - elke dag eerst een oudtestamentisch lied (psalm of OT-canticle), dan een nieuwtestamentisch lied, dan één lezing;
  - de lezing komt uit één boek tegelijk (korte boeken samen, SAMEN_OT/SAMEN_NT), afwisselend Oude en Nieuwe Testament, elk in
    de volgorde van jaarplan.py;
  - drie varianten naast elkaar (VARIANTEN, Marco 25-26 dec.): het OT één keer en het NT twee keer of één keer per jaar, met het NT
    aanzienlijk langzamer dan het OT, en beide één keer in hetzelfde tempo; geen psalmen in de lezingen (die worden gezongen);
  - vierde variant (Marco 26 dec.): twee jaar (730 dagen), het OT één keer en het NT twee keer (elk jaar één keer), in hetzelfde
    tempo, met een optionele tweede lezing: hetzelfde rooster, maar een half plan (365 dagen) verder. Wie beide volgt, leest elk
    kalenderjaar het OT één keer en het NT twee keer. Het eerste jaar eindigt met 4 Koninkrijken (HELFT), zodat de optionele
    lezing bij het begin van een boek begint (Efeziërs). Het NT begint in het tweede jaar halverwege (NT_HELFT), anders zouden
    beide lezingen tegelijk bij hetzelfde NT-boek zijn. De liederen zijn elk jaar gelijk;
  - de OT-canticles worden gezongen aan het eind van elk van de vijf psalmboeken (Marco 26 dec.; PSALMBOEKEN), dus niet meer op
    de dag dat hun hoofdstuk gelezen wordt; alle psalmen en OT-canticles komen twee keer per jaar langs.
"""
import html
import json
import os
import shutil

import jaarplan as jp
import cantica

DAGEN, RONDE = 365, 182
START = "2027-01-01"            # eerste dag van het rooster
MAANDAG = "2027-01-04"          # vanaf deze maandag tellen de weken; Psalm 1 krijgt de dagen ervoor erbij
# map: (aantal keer NT, woorden per dag in het NT ten opzichte van het OT, aantal jaren); bij twee jaar hoort de optionele lezing
VARIANTEN = {"rooster-test": (2, 0.45, 1), "rooster-test-nt1": (1, 0.4, 1), "rooster-test-gelijk": (1, 1.0, 1),
             "rooster-test-2jaar": (2, 1.0, 2)}
HELFT = "2-koningen"            # laatste boek van het eerste jaar in het rooster van twee jaar
NT_HELFT = "efeziers"           # eerste NT-boek van het tweede jaar
# vaste lijst, zodat het schema niet verschuift als er een vertaling bij komt: nieuwe psalmen achteraan toevoegen
WEEKPSALMEN = [*range(1, 19), 24, 33, 39, 94, 97, 104, 116, 118]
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
# korte boeken die één leesblok vormen (achter elkaar in de volgorde van jaarplan.py)
SAMEN_OT = [("richteren", "ruth"), ("obadja", "joel", "jona"), ("nahum", "sefanja", "habakuk"),
            ("klaagliederen", "baruch", "brief-van-jeremia"), ("susanna", "daniel", "bel"),
            ("2-kronieken", "gebed-van-manasse"), ("haggai", "zacharia")]
SAMEN_NT = [("1-tessalonicenzen", "2-tessalonicenzen"), ("filemon", "filippenzen"), ("1-timoteus", "titus"),
            ("1-petrus", "2-petrus"), ("2-timoteus", "judas"), ("1-johannes", "2-johannes", "3-johannes")]


def blokken(lijst, dagen):
    """Verdeel hoofdstukken (in volgorde) over dagen, zo gelijk mogelijk in woorden (kleinste som van kwadraten)."""
    vast = {(b, tot) for b, _, tot in jp.SAMEN}
    n, cum = len(lijst), [0]
    for *_, w in lijst:
        cum.append(cum[-1] + w)
    knip = [i for i in range(1, n) if lijst[i][:2] not in vast]
    dagen = min(dagen, len(knip) + 1)
    beste = {0: (0, [])}
    for d in range(dagen):
        nieuw = {}
        for j in (knip if d < dagen - 1 else [n]):
            k = [(v[0] + (cum[j] - cum[i]) ** 2, i) for i, v in beste.items() if i < j]
            if k:
                s, i = min(k)
                nieuw[j] = (s, beste[i][1] + [lijst[i:j]])
        beste = nieuw
    return beste[n][1]


def leesblokken(boeken, deel, samen):
    """[[(slug, hoofdstuk, woorden), ...]] per boek of groepje korte boeken."""
    uit = []
    for spec in boeken:
        h = jp.hoofdstukken(spec, deel)
        if any(uit and uit[-1][-1][0] == a and spec[0] == b for g in samen for a, b in zip(g, g[1:])):
            uit[-1] = uit[-1] + h
        else:
            uit.append(h)
    return uit


def verdeel(blok, dagen):
    """Het aantal dagen per leesblok: naar verhouding van de woorden, afgerond zodat het totaal precies klopt."""
    som = [sum(w for *_, w in b) for b in blok]
    kan = [max(1, min(len(b), round(s * dagen / sum(som)))) for b, s in zip(blok, som)]
    while sum(kan) != dagen:
        if sum(kan) < dagen:
            i = max((i for i in range(len(blok)) if kan[i] < len(blok[i])), key=lambda i: som[i] / kan[i])
            kan[i] += 1
        else:
            i = min((i for i in range(len(blok)) if kan[i] > 1), key=lambda i: som[i] / (kan[i] - 1))
            kan[i] -= 1
    return kan


def tweejaar(ot, nt):
    """De leesblokken van het rooster van twee jaar: jaar 1 begint en eindigt met het OT, jaar 2 begint met het NT."""
    waar = lambda blok, slug: next(i for i in reversed(range(len(blok))) if blok[i][0][0] == slug)
    groep = lambda blok, n: [[blok[i] for i, *_ in g] for g in
                             blokken([(i, None, sum(w for *_, w in b)) for i, b in enumerate(blok)], n)]
    k, h = waar(ot, HELFT) + 1, waar(nt, NT_HELFT)
    ot1, ot2, nt1, nt2 = ot[:k], ot[k:], nt, nt[h:] + nt[:h]
    n = min(len(ot1), len(nt1) + 1)             # jaar 1: OT, NT, OT, ..., OT (soms twee korte NT-boeken na elkaar)
    o, w = groep(ot1, n), groep(nt1, n - 1) + [[]]
    een = [x for a, b in zip(o, w) for x in [("o", y) for y in a] + [("n", y) for y in b]]
    n = min(len(ot2), len(nt2))                 # jaar 2: NT, OT, NT, ..., OT
    twee = [x for a, b in zip(groep(nt2, n), groep(ot2, n)) for x in [("n", y) for y in a] + [("o", y) for y in b]]
    uit = []
    for jaar in (een, twee):
        blok = [b for _, b in jaar]
        dagen = [(t, dag) for (t, b), n in zip(jaar, verdeel(blok, DAGEN)) for dag in blokken(b, n)]
        assert len(dagen) == DAGEN, len(dagen)
        uit += dagen
    return uit


def lezingen(keer, nt_tempo, jaren):
    """-> [(testament, [(slug, hoofdstuk, woorden), ...]) per dag]"""
    ot = leesblokken([s for s in jp.OT if s[0] != "psalmen"], "lxx", SAMEN_OT)
    nt = leesblokken([(s,) for s in jp.NT], "nt", SAMEN_NT)
    if jaren == 2:
        return tweejaar(ot, nt)
    som = lambda b: sum(w for *_, w in b)
    tempo = (sum(map(som, ot)) + keer * sum(map(som, nt)) / nt_tempo) / DAGEN       # OT-woorden per dag
    ntd = [blokken(b, max(1, round(som(b) / (tempo * nt_tempo)))) for b in nt] * keer
    rest = DAGEN - sum(map(len, ntd))
    otd = [blokken(b, k) for b, k in zip(ot, verdeel(ot, rest))]
    # afwisselen: de OT-blokken in evenveel groepen als er NT-blokken zijn, zo gelijk mogelijk in dagen; na elke groep één
    # NT-blok, zodat het Nieuwe Testament nooit lang wegblijft. Openbaring sluit elke ronde af.
    groepen = blokken([(i, None, len(d)) for i, d in enumerate(otd)], len(ntd))
    reeks = []                                  # de leesblokken op volgorde: (testament, dagen)
    for groep, nieuw in zip(groepen, ntd):
        reeks += [("o", otd[i]) for i, *_ in groep] + [("n", nieuw)]
    uit = [(t, dag) for t, d in reeks for dag in d]
    assert len(uit) == DAGEN, len(uit)
    return uit


def ot_liederen():
    """Per dag van het jaar [['ps', ...], ...] of [['cant', slug]]: in elke ronde (half jaar) alle psalmen op volgorde, met
    de OT-canticles na het laatste lied van elk psalmboek (PSALMBOEKEN)."""
    assert sorted(c for _, cs in PSALMBOEKEN for c in cs) == sorted(c[0] for c in cantica.OT)
    pw = {int(c): w for c, w in jp.woorden("lxx", "psalmen")}
    eind = {p: cs for p, cs in PSALMBOEKEN}
    uit = []
    for dagen in (RONDE, DAGEN - RONDE):
        units = [[["ps", *u]] for u in jp.psalmen()]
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


def plan(variant):
    """-> 365 dagen per jaar: {'t': 'o'|'n', 'l': [[slug, h], ...], 'z': OT-lied, 'c': NT-lied}"""
    lez = lezingen(*VARIANTEN[variant])
    lied = ot_liederen()
    return [{"t": t, "l": [[s, c] for s, c, _ in dag], "z": lied[i % DAGEN], "c": cantica.CYCLUS[i % len(cantica.CYCLUS)]}
            for i, (t, dag) in enumerate(lez)]


T = {
    "nl": dict(titel="Leesrooster (testversie)", map="lezer/", dag="Lezing van de dag", bijbel="Bijbel",
               uitleg="Elke dag twee liederen en één lezing, en elke week een psalm. Dit is een testversie: "
                      "het gewone leesplan op de site is niet veranderd.",
               variant={"rooster-test": "OT 1x, NT 2x, NT rustiger", "rooster-test-nt1": "OT en NT 1x, NT rustiger",
                        "rooster-test-gelijk": "OT en NT 1x, gelijk tempo", "rooster-test-2jaar": "OT 1x, NT 2x in twee jaar, met optionele lezing"},
               optie="Wie elke dag ook de optionele lezing volgt, leest in één jaar het Oude Testament één keer en het Nieuwe Testament twee keer. Met alleen de gewone lezing duurt dat twee jaar.",
               boeken="De volgorde van de boeken", weken="Het rooster per week"),
    "en": dict(titel="Reading schedule (test version)", map="en/bible/", dag="Reading of the day", bijbel="Bible",
               uitleg="Two songs and one reading each day, and one psalm for each week. This is a test version: "
                      "the regular reading plan on the site has not changed.",
               variant={"rooster-test": "OT once, NT twice, NT slower", "rooster-test-nt1": "OT and NT once, NT slower",
                        "rooster-test-gelijk": "OT and NT once, same pace", "rooster-test-2jaar": "OT once, NT twice in two years, with optional reading"},
               optie="With the optional reading as well, you read the Old Testament once and the New Testament twice in one year. With the regular reading alone, that takes two years.",
               boeken="The order of the books", weken="The schedule week by week"),
}


# namen in het rooster (Marco 26 dec.): alleen de Septuaginta-naam, zonder de andere naam tussen haakjes
NAMEN = {s: (f"{i} Koninkrijken", f"{i} Kingdoms")
         for i, s in enumerate(("1-samuel", "2-samuel", "1-koningen", "2-koningen"), 1)}


def maak(docs, out_dir, site, data, page, bar, taal_knop):
    """Schrijft per variant <out_dir>/<variant>/index.html en dag.html (dag.html?n=<dag>); aangeroepen door lezer.py.
    data = de gegevens van docs/lezer/jaarplan.json (boeknamen en links van de liederen)."""
    for variant in VARIANTEN:
        _maak(variant, docs, out_dir, site, data, page, bar, taal_knop)


def _maak(variant, docs, out_dir, site, data, page, bar, taal_knop):
    t = T[site]
    doel = os.path.join(out_dir, variant)
    os.makedirs(doel, exist_ok=True)
    root = os.path.relpath(docs, doel).replace(os.sep, "/") + "/"
    basis = root + "lezer/"
    if site == "nl":
        sleutel = lambda x: x[1] if x[0] == "cant" else f"ps{x[1]}" + (f":{x[2]}-{x[3]}" if x[2] else "")
        dagen = [{**d, "z": [sleutel(x) for x in d["z"]]} for d in plan(variant)]
        assert all(k in data["zang"] for d in dagen for k in d["z"] + [d["c"]])
        zang = {k: {t: list(v) for t, v in x.items()} for k, x in data["zang"].items()}
        for z in zang.values():         # psalm 118 vanaf vers 17 heeft geen pagina in brenton/: dan de Engelse pagina
            if not os.path.exists(os.path.join(docs, z["nl"][1])):
                z["nl"][1] = z["en"][1]
        uit = {"start": START, "maandag": MAANDAG, "week": WEEKPSALMEN, "jaren": VARIANTEN[variant][2], "boek": {k: [*NAMEN.get(k, v[:2]), v[2]] for k, v in data["boek"].items()}, "zang": zang, "dagen": dagen}
        with open(os.path.join(doel, "rooster.js"), "w", encoding="utf-8") as f:
            f.write("window.BG_ROOSTER=" + json.dumps(uit, ensure_ascii=False, separators=(",", ":")) + ";\n")
        shutil.copy(os.path.join(jp.ROOT, "tools", "rooster_test.js"), os.path.join(doel, "rooster_test.js"))
    scripts = (f'<script src="{basis}{variant}/rooster.js"></script>'
               f'<script src="{basis}{variant}/rooster_test.js" data-root="{root}" data-site="{site}"></script>')
    ander = root + T["en" if site == "nl" else "nl"]["map"] + variant + "/"

    keuze = " · ".join(f"<b>{t['variant'][v]}</b>" if v == variant else f'<a href="../{v}/index.html">{t["variant"][v]}</a>'
                       for v in VARIANTEN)

    def schrijf(naam, titel, body):
        knop = taal_knop(naam, ander + naam, "nl") if site == "nl" else taal_knop(ander + naam, naam, "en")
        with open(os.path.join(doel, naam), "w", encoding="utf-8") as f:
            f.write(page(titel, body + scripts, lang=site, base=basis, knop=knop))

    schrijf("index.html", t["titel"],
            f'<nav class="pnav"><a class="home" href="../index.html">{t["bijbel"]}</a></nav>'
            f'<h1 class="ch">{html.escape(t["titel"])}</h1><p class="uitleg">{html.escape(t["uitleg"])}</p>'
            + (f'<p class="uitleg">{html.escape(t["optie"])}</p>' if VARIANTEN[variant][2] == 2 else "") +
            f'<p class="rt-var">{keuze}</p><div id="rtKaart"></div>'
            f'<details class="rt-deel"><summary>{t["boeken"]}</summary><div id="rtBoeken"></div></details>'
            f'<details class="rt-deel"><summary>{t["weken"]}</summary><div id="rtWeken"></div></details>')
    schrijf("dag.html", t["dag"],
            f'<div class="rt-nav"></div><h1 class="ch" id="rtTitel">{t["dag"]}</h1><div id="rtLied"></div>'
            + bar + '<div class="plandag" id="plan" data-chs="[]"></div><div class="rt-nav"></div>')


if __name__ == "__main__":
    from itertools import groupby
    import statistics as st
    for variant, v in VARIANTEN.items():
        lez = lezingen(*v)
        print("==", variant, v)
        i = 1
        for (t, b), g in groupby(lez, key=lambda x: (x[0], x[1][0][0])):
            g = list(g); ws = [sum(w for *_, w in d) for _, d in g]
            print(f"{t} {b:22} dag {i:3}-{i+len(g)-1:3} ({len(g):2}) woorden {min(ws)}-{max(ws)}  max hfst/dag {max(len(d) for _, d in g)}")
            i += len(g)
        for t in "on":
            ws = [sum(w for *_, w in d) for x, d in lez if x == t]
            print(t, len(ws), round(st.mean(ws)), min(ws), max(ws), [round(q) for q in st.quantiles(ws, n=10)])
