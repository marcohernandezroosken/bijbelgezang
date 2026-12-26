"""Testversie van het nieuwe leesrooster (Marco 25 dec. 2026). Het gewone jaarplan (tools/jaarplan.py) blijft zoals het is.

  - psalm van de week, bovenaan (WEEKPSALMEN, de psalmen met eigen vertaling): elke maandag de volgende; de eerste
    loopt van vrijdag 1 tot en met zondag 10 januari 2027 (Marco 25 dec.). De browser rekent de week uit de datum uit;
  - elke dag eerst een oudtestamentisch lied (psalm of OT-canticle), dan een nieuwtestamentisch lied, dan één lezing;
  - de lezing komt uit één boek tegelijk (korte boeken samen, SAMEN_OT/SAMEN_NT), afwisselend Oude en Nieuwe Testament, elk in
    de volgorde van jaarplan.py;
  - drie varianten naast elkaar (VARIANTEN, Marco 25-26 dec.): het OT één keer en het NT twee keer of één keer per jaar, met het NT
    aanzienlijk langzamer dan het OT, en beide één keer in hetzelfde tempo; geen psalmen in de lezingen (die worden gezongen);
  - vierde variant (Marco 26 dec.): de Bijbel in twee jaar (730 dagen), OT en NT elk één keer in hetzelfde tempo, met een
    optionele tweede lezing: hetzelfde rooster, maar een half plan (365 dagen) verder. Het eerste jaar eindigt met 4 Koninkrijken
    (HELFT), zodat de optionele lezing bij het begin van een boek begint (Efeziërs; Marco 26 dec.). Wie beide volgt, leest elk kalenderjaar
    alles precies één keer. De liederen zijn elk jaar gelijk, zodat een canticle bij de gewone of de optionele lezing past;
  - 365 dagen, dag 1 = 1 januari (Marco 25 dec.); in een schrikkeljaar tellen 28 en 29 februari als dezelfde dag;
  - psalmen en OT-canticles twee rondes per jaar (dag 1-182 en 183-365), zoals in het jaarplan; een canticle valt in één van
    de twee rondes op de dag dat zijn hoofdstuk gelezen wordt (of kort erna, als die dag al een canticle heeft).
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
             "rooster-test-2jaar": (1, 1.0, 2)}
HELFT = "2-koningen"            # laatste boek van het eerste jaar in het rooster van twee jaar
# vaste lijst, zodat het schema niet verschuift als er een vertaling bij komt: nieuwe psalmen achteraan toevoegen
WEEKPSALMEN = [*range(1, 19), 24, 33, 39, 94, 97, 104, 116, 118]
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


def lezingen(keer, nt_tempo, jaren):
    """-> [(testament, [(slug, hoofdstuk, woorden), ...]) per dag]"""
    dagen = DAGEN * jaren
    ot = leesblokken([s for s in jp.OT if s[0] != "psalmen"], "lxx", SAMEN_OT)
    nt = leesblokken([(s,) for s in jp.NT], "nt", SAMEN_NT)
    som = lambda b: sum(w for *_, w in b)
    tempo = (sum(map(som, ot)) + keer * sum(map(som, nt)) / nt_tempo) / dagen       # OT-woorden per dag
    ntd = [blokken(b, max(1, round(som(b) / (tempo * nt_tempo)))) for b in nt] * keer
    rest = dagen - sum(map(len, ntd))
    otd = [blokken(b, k) for b, k in zip(ot, verdeel(ot, rest))]
    # afwisselen: de OT-blokken in evenveel groepen als er NT-blokken zijn, zo gelijk mogelijk in dagen; na elke groep één
    # NT-blok, zodat het Nieuwe Testament nooit lang wegblijft. Openbaring sluit elke ronde af.
    groepen = blokken([(i, None, len(d)) for i, d in enumerate(otd)], len(ntd))
    reeks = []                                  # de leesblokken op volgorde: (testament, dagen)
    for groep, nieuw in zip(groepen, ntd):
        reeks += [("o", otd[i]) for i, *_ in groep] + [("n", nieuw)]
    if jaren == 2:                              # elk jaar precies 365 dagen: de blokken t/m HELFT en de blokken erna
        k = 1 + max(i for i, (_, d) in enumerate(reeks) if d[0][0][0] == HELFT)
        nieuw = []
        for deel in (reeks[:k], reeks[k:]):
            blok = [[h for dag in d for h in dag] for _, d in deel]
            nieuw += [(t, blokken(b, n)) for (t, _), b, n in zip(deel, blok, verdeel(blok, DAGEN))]
        reeks = nieuw
    uit = [(t, dag) for t, d in reeks for dag in d]
    assert len(uit) == dagen, len(uit)
    return uit


def ot_liederen(lez):
    """Per dag [['ps', ...], ...] of [['cant', slug]]: in elke ronde alle psalmen en alle OT-canticles.
    Altijd één jaar; in een rooster van twee jaar telt de dag in het jaar waarop het hoofdstuk (gewoon of optioneel) valt."""
    waar = {(s, str(c)): i % DAGEN for i, (_, dag) in enumerate(lez) for s, c, _ in dag}
    pw = {int(c): w for c, w in jp.woorden("lxx", "psalmen")}
    uit = []
    for lo, hi in ((0, RONDE), (RONDE, DAGEN)):
        cdag = {}
        for slug, (boek, h) in jp.CANT_OT.items():
            i = waar[(boek, str(h))]
            if not lo <= i < hi:                    # de andere ronde: een half jaar eerder of later
                i = i + RONDE if i < lo else min(i - RONDE, hi - 1)
            while i in cdag:
                i = i + 1 if i + 1 < hi else lo
            cdag[i] = slug
        units = [[u] for u in jp.psalmen()]
        while len(units) > hi - lo - len(cdag):     # twee korte naburige psalmen op één dag
            kand = [(sum(pw[x[0]] for x in units[k] + units[k + 1]), k) for k in range(len(units) - 1)
                    if len(units[k]) == len(units[k + 1]) == 1 and units[k][0][1] is None and units[k + 1][0][1] is None]
            k = min(kand)[1]
            units[k] += units.pop(k + 1)
        ps = iter(units)
        uit += [[["cant", cdag[i]]] if i in cdag else [["ps", *u] for u in next(ps)] for i in range(lo, hi)]
        assert next(ps, None) is None
    return uit


def plan(variant):
    """-> 365 dagen per jaar: {'t': 'o'|'n', 'l': [[slug, h], ...], 'z': OT-lied, 'c': NT-lied}"""
    lez = lezingen(*VARIANTEN[variant])
    lied = ot_liederen(lez)
    return [{"t": t, "l": [[s, c] for s, c, _ in dag], "z": lied[i % DAGEN], "c": cantica.CYCLUS[i % len(cantica.CYCLUS)]}
            for i, (t, dag) in enumerate(lez)]


T = {
    "nl": dict(titel="Leesrooster (testversie)", map="lezer/", dag="Lezing van de dag", bijbel="Bijbel",
               uitleg="Elke dag twee liederen en één lezing, en elke week een psalm. Dit is een testversie: "
                      "het gewone leesplan op de site is niet veranderd.",
               variant={"rooster-test": "OT 1x, NT 2x, NT rustiger", "rooster-test-nt1": "OT en NT 1x, NT rustiger",
                        "rooster-test-gelijk": "OT en NT 1x, gelijk tempo", "rooster-test-2jaar": "in twee jaar, met optionele lezing"},
               optie="Wie elke dag ook de optionele lezing volgt, leest de Bijbel in één jaar. Met alleen de gewone lezing duurt het twee jaar.",
               boeken="De volgorde van de boeken", weken="Het rooster per week"),
    "en": dict(titel="Reading schedule (test version)", map="en/bible/", dag="Reading of the day", bijbel="Bible",
               uitleg="Two songs and one reading each day, and one psalm for each week. This is a test version: "
                      "the regular reading plan on the site has not changed.",
               variant={"rooster-test": "OT once, NT twice, NT slower", "rooster-test-nt1": "OT and NT once, NT slower",
                        "rooster-test-gelijk": "OT and NT once, same pace", "rooster-test-2jaar": "in two years, with optional reading"},
               optie="With the optional reading as well, you read the Bible in one year. With the regular reading alone, it takes two years.",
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
