"""Testversie van het nieuwe leesrooster (Marco 25 dec. 2026). Het gewone jaarplan (tools/jaarplan.py) blijft zoals het is.

  - Toewijding: één psalm per week om te oefenen, maandag tot en met zondag (TOEWIJDING, de psalmen met eigen vertaling);
  - elke dag eerst een oudtestamentisch lied (psalm of OT-canticle), dan een nieuwtestamentisch lied, dan één lezing;
  - de lezing komt uit één boek tegelijk, afwisselend Oude en Nieuwe Testament, elk in de volgorde van jaarplan.py;
  - tempo: NT ongeveer één middellang hoofdstuk, OT één lang of twee korte (hele hoofdstukken, op Griekse woorden);
  - alles één keer in 728 dagen = 104 weken, zodat dag 1 en de toewijdingspsalm altijd op maandag vallen;
  - psalmen en OT-canticles elke 182 dagen één ronde (dus twee keer per jaar, zoals in het jaarplan); een canticle valt in
    één van de vier rondes op de dag dat zijn hoofdstuk gelezen wordt (of kort erna, als die dag al een canticle heeft).
"""
import html
import json
import os
import shutil

import jaarplan as jp
import cantica

DAGEN, RONDE = 728, 182
START = "2027-01-04"            # maandag; dag 1
NT_WOORDEN = 500                # streefomvang per dag (Griekse woorden); het OT vult de overige dagen
# vaste lijst, zodat het schema niet verschuift als er een vertaling bij komt: nieuwe psalmen achteraan toevoegen
TOEWIJDING = [*range(1, 19), 24, 33, 39, 94, 97, 104, 116, 118]
SAMEN_NT = [("2-johannes", "3-johannes")]       # samen op één dag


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


def lezingen():
    """-> [(testament, [(slug, hoofdstuk, woorden), ...]) per dag]"""
    ot = [jp.hoofdstukken(s, "lxx") for s in jp.OT]
    nt = []
    for s in jp.NT:
        h = jp.hoofdstukken((s,), "nt")
        if any(s == b for _, b in SAMEN_NT):
            nt[-1] = nt[-1] + h
        else:
            nt.append(h)
    som = lambda b: sum(w for *_, w in b)
    ntd = [blokken(b, max(1, round(som(b) / NT_WOORDEN))) for b in nt]
    rest = DAGEN - sum(map(len, ntd))
    # het aantal dagen per OT-boek: naar verhouding, afgerond zodat het totaal precies klopt
    kan = [max(1, min(len(b), round(som(b) * rest / sum(map(som, ot))))) for b in ot]
    while sum(kan) != rest:
        if sum(kan) < rest:
            i = max((i for i in range(len(ot)) if kan[i] < len(ot[i])), key=lambda i: som(ot[i]) / kan[i])
            kan[i] += 1
        else:
            i = min((i for i in range(len(ot)) if kan[i] > 1), key=lambda i: som(ot[i]) / (kan[i] - 1))
            kan[i] -= 1
    otd = [blokken(b, k) for b, k in zip(ot, kan)]
    # afwisselen: de OT-boeken in evenveel groepen als er NT-boeken zijn, zo gelijk mogelijk in dagen; na elke groep één
    # NT-boek, zodat het Nieuwe Testament nooit lang wegblijft. Openbaring sluit af.
    groepen = blokken([(i, None, len(d)) for i, d in enumerate(otd)], len(ntd))
    uit = []
    for groep, nieuw in zip(groepen, ntd):
        uit += [("o", dag) for i, *_ in groep for dag in otd[i]] + [("n", dag) for dag in nieuw]
    assert len(uit) == DAGEN, len(uit)
    return uit


def ot_liederen(lez):
    """Per dag [['ps', ...], ...] of [['cant', slug]]: elke ronde van 182 dagen alle psalmen en alle OT-canticles."""
    waar = {(s, str(c)): i for i, (_, dag) in enumerate(lez) for s, c, _ in dag}
    cdag = {}
    for slug, (boek, h) in jp.CANT_OT.items():
        i = waar[(boek, str(h))] % RONDE
        while i in cdag:
            i = (i + 1) % RONDE
        cdag[i] = slug
    pw = {int(c): w for c, w in jp.woorden("lxx", "psalmen")}
    units = [[u] for u in jp.psalmen()]
    while len(units) > RONDE - len(cdag):       # twee korte naburige psalmen op één dag
        kand = [(sum(pw[x[0]] for x in units[k] + units[k + 1]), k) for k in range(len(units) - 1)
                if len(units[k]) == len(units[k + 1]) == 1 and units[k][0][1] is None and units[k + 1][0][1] is None]
        k = min(kand)[1]
        units[k] += units.pop(k + 1)
    ps = iter(units)
    ronde = [[["cant", cdag[i]]] if i in cdag else [["ps", *u] for u in next(ps)] for i in range(RONDE)]
    assert next(ps, None) is None
    return ronde


def plan():
    """-> 728 dagen: {'t': 'o'|'n', 'l': [[slug, h], ...], 'z': OT-lied, 'c': NT-lied, 'w': psalm van de week}"""
    lez = lezingen()
    ronde = ot_liederen(lez)
    return [{"t": t, "l": [[s, c] for s, c, _ in dag], "z": ronde[i % RONDE],
             "c": cantica.CYCLUS[i % len(cantica.CYCLUS)], "w": TOEWIJDING[i // 7 % len(TOEWIJDING)]}
            for i, (t, dag) in enumerate(lez)]



T = {
    "nl": dict(titel="Leesrooster (testversie)", map="lezer/", dag="Lezing van de dag", bijbel="Bijbel",
               uitleg="Elke dag twee liederen en één lezing, en elke week een psalm om te oefenen. Dit is een testversie: "
                      "het gewone leesplan op de site is niet veranderd.",
               boeken="De volgorde van de boeken", weken="Het rooster per week"),
    "en": dict(titel="Reading schedule (test version)", map="en/bible/", dag="Reading of the day", bijbel="Bible",
               uitleg="Two songs and one reading each day, and one psalm to practise each week. This is a test version: "
                      "the regular reading plan on the site has not changed.",
               boeken="The order of the books", weken="The schedule week by week"),
}


def maak(docs, out_dir, site, data, page, bar, taal_knop):
    """Schrijft <out_dir>/rooster-test/index.html en dag.html (dag.html?n=<dag>); aangeroepen door lezer.py.
    data = de gegevens van docs/lezer/jaarplan.json (boeknamen en links van de liederen)."""
    t = T[site]
    doel = os.path.join(out_dir, "rooster-test")
    os.makedirs(doel, exist_ok=True)
    root = os.path.relpath(docs, doel).replace(os.sep, "/") + "/"
    basis = root + "lezer/"
    if site == "nl":
        sleutel = lambda x: x[1] if x[0] == "cant" else f"ps{x[1]}" + (f":{x[2]}-{x[3]}" if x[2] else "")
        dagen = [{**d, "z": [sleutel(x) for x in d["z"]]} for d in plan()]
        assert all(k in data["zang"] for d in dagen for k in d["z"] + [d["c"]])
        zang = {k: {t: list(v) for t, v in x.items()} for k, x in data["zang"].items()}
        for z in zang.values():         # psalm 118 vanaf vers 17 heeft geen pagina in brenton/: dan de Engelse pagina
            if not os.path.exists(os.path.join(docs, z["nl"][1])):
                z["nl"][1] = z["en"][1]
        uit = {"start": START, "boek": data["boek"], "zang": zang, "dagen": dagen}
        with open(os.path.join(doel, "rooster.js"), "w", encoding="utf-8") as f:
            f.write("window.BG_ROOSTER=" + json.dumps(uit, ensure_ascii=False, separators=(",", ":")) + ";\n")
        shutil.copy(os.path.join(jp.ROOT, "tools", "rooster_test.js"), os.path.join(doel, "rooster_test.js"))
    scripts = (f'<script src="{basis}rooster-test/rooster.js"></script>'
               f'<script src="{basis}rooster-test/rooster_test.js" data-root="{root}" data-site="{site}"></script>')
    ander = root + T["en" if site == "nl" else "nl"]["map"] + "rooster-test/"

    def schrijf(naam, titel, body):
        knop = taal_knop(naam, ander + naam, "nl") if site == "nl" else taal_knop(ander + naam, naam, "en")
        with open(os.path.join(doel, naam), "w", encoding="utf-8") as f:
            f.write(page(titel, body + scripts, lang=site, base=basis, knop=knop))

    schrijf("index.html", t["titel"],
            f'<nav class="pnav"><a class="home" href="../index.html">{t["bijbel"]}</a></nav>'
            f'<h1 class="ch">{html.escape(t["titel"])}</h1><p class="uitleg">{html.escape(t["uitleg"])}</p>'
            f'<div id="rtKaart"></div>'
            f'<details class="rt-deel"><summary>{t["boeken"]}</summary><div id="rtBoeken"></div></details>'
            f'<details class="rt-deel"><summary>{t["weken"]}</summary><div id="rtWeken"></div></details>')
    schrijf("dag.html", t["dag"],
            f'<div class="rt-nav"></div><h1 class="ch" id="rtTitel">{t["dag"]}</h1><div id="rtLied"></div>'
            + bar + '<div class="plandag" id="plan" data-chs="[]"></div><div class="rt-nav"></div>')


if __name__ == "__main__":
    from itertools import groupby
    import statistics as st
    lez = lezingen()
    i = 1
    for (t, b), g in groupby(lez, key=lambda x: (x[0], x[1][0][0])):
        g = list(g); ws = [sum(w for *_, w in d) for _, d in g]
        print(f"{t} {b:22} dag {i:3}-{i+len(g)-1:3} ({len(g):2}) woorden {min(ws)}-{max(ws)}  max hfst/dag {max(len(d) for _, d in g)}")
        i += len(g)
    for t in "on":
        ws = [sum(w for *_, w in d) for x, d in lez if x == t]
        print(t, len(ws), round(st.mean(ws)), min(ws), max(ws), [round(q) for q in st.quantiles(ws, n=10)])
    print(sorted({int(p) for p in TOEWIJDING}), len(TOEWIJDING))
