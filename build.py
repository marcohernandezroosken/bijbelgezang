#!/usr/bin/env python3
"""Build the Bijbelgezang site into docs/ (ready for GitHub Pages).

  bronnen/psalm<N>.txt   ->  docs/psalmen/psalm<N>.html   (meezing-versie)
  all psalms             ->  docs/psalmen.pdf             (één gecombineerde PDF)
  landing page           ->  docs/index.html              (rooster + liederenlijst)
  bronnen/bijbel/*.txt   ->  docs/bijbel/                 (Bijbel-pagina, zie bijbel.py)

Usage:  python3 build.py            # alle extra psalmpoint-opties worden doorgegeven,
        python3 build.py --style numbers --size 12
"""
import glob
import hashlib
import html as _html
import os
import re
import shutil
import sys

import bijbel
import psalmpoint as pp
from reportlab.lib.pagesizes import A4
from reportlab import rl_config
rl_config.invariant = 1   # vaste datum in psalmen.pdf: geen loze wijzigingen per build

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "bronnen")
OUT = os.path.join(ROOT, "docs")
PSALM_DIR = os.path.join(OUT, "psalmen")
ODE_DIR = os.path.join(OUT, "oden")
BRENTON_SRC = os.path.join(SRC, "en")              # Brentons psalmen (tools/brenton_psalmen.py)
BRENTON_DIR = os.path.join(OUT, "brenton")         # ... met Nederlandse bediening
EN_DIR = os.path.join(OUT, "en")                   # de Engelse site (Marco 15 dec.)
BRON_BRENTON = {"nl": "Tekst: Brentons Septuaginta (Londen, 1851; publiek domein); doxologie: King James Version.",
                "en": "Text: Brenton’s Septuagint (London, 1851; public domain); doxology: King James Version."}
BRON_KJV = {"nl": "Tekst: King James Version (publiek domein).", "en": "Text: King James Version (public domain)."}

# Hymnes en odes (alles uit de Schrift), in bijbelse volgorde:
# (nummer, naam, bestand)  ->  bronnen/<bestand>.txt  ->  docs/oden/<bestand>.html
ODES = [
    ("1", "Ode van Moÿzes", "ode-mouses"),
    ("2", "Zaligsprekingen", "zaligsprekingen"),
    ("3", "Het gebed van de Heer", "cant-onzevader"),      # Marco 19 dec.: ook in het Nederlands (toon VI, zoals Engels)
    ("4", "Ode van Maria", "ode-mariam"),
    ("5", "Ode van Zacharias", "ode-zacharias"),
    ("6", "Ode van Symeon", "ode-sumeon"),
    ("7", "Filippenzen-belijdenis", "ode-filippenzen"),
    ("8", "Kolossenzen-belijdenis", "ode-kolossenzen"),
]

PAGE_CSS = """
:root{--ink:#26231f;--paper:#fefefb;--accent:#8c2b1f;--note:#49494b;--line:#e4ddcf}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;text-size-adjust:100%}
body{margin:0;background:var(--paper);color:var(--ink);
 font-family:"Crimson Text","Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif;
 font-size:clamp(16px,1.3vw+11px,20px);line-height:1.5}
@media (orientation:landscape) and (max-height:500px){body{font-size:clamp(15px,1vw + 8px,17px)}}
.wrap{max-width:52em;margin:0 auto;padding:2.4em max(1em,env(safe-area-inset-left)) 4em}
header.site{text-align:center;margin:0 0 1.8em}
header.site h1{font-size:2.1em;margin:0;color:var(--accent);letter-spacing:.04em}
h2{font-size:1.25em;letter-spacing:.06em;text-transform:uppercase;color:var(--accent);
 border-bottom:1px solid var(--line);padding-bottom:.3em;margin:2em 0 .9em}
.grid{display:grid;grid-template-columns:repeat(13,1fr);gap:.35em}
@media(max-width:620px){.grid{grid-template-columns:repeat(10,1fr)}}
@media(max-width:430px){.grid{grid-template-columns:repeat(8,1fr);gap:.3em}.cell{font-size:.85em}}
.cell{display:flex;align-items:center;justify-content:center;aspect-ratio:1;
 border:1px solid var(--line);border-radius:7px;font-size:.92em;text-decoration:none;
 color:var(--ink);background:#fff;transition:background .15s,color .15s,border-color .15s}
a.cell:hover{background:var(--accent);color:#fff;border-color:var(--accent)}
.cell.off{color:#c3bcae;background:#faf8f2}
.odes{list-style:none;padding:0;margin:0;display:grid;gap:.5em}
.odes li{display:flex;flex-wrap:wrap;align-items:baseline;gap:.5em;
 border:1px solid var(--line);border-radius:8px;padding:.6em .9em;background:#fff}
.odes .n{font-weight:700;color:var(--accent);min-width:1.4em}
.odes .bron{display:block;font-size:.78em;color:var(--mute,#6b645a);line-height:1.3}
.odes .ref{color:#6b645a;font-size:.85em;margin-left:auto}
.odes a{color:inherit;text-decoration:none;display:flex;align-items:baseline;gap:.5em;flex:1}
.odes a:hover{color:var(--accent)}
.odes li.off{color:#a69f92;background:#faf8f2}
.odes .en,.legenda .en{font-size:.72em;color:var(--mute,#6b645a);border:1px solid var(--line);border-radius:999px;padding:0 .45em;font-family:system-ui,sans-serif}
.legenda{color:var(--mute,#6b645a);font-size:.85em;margin:.7em 0 0}
.legenda .cell{display:inline-flex;width:1.7em;vertical-align:middle;margin-right:.3em}
details.ot{margin-top:2em}details.ot>summary{cursor:pointer;list-style:none}
details.ot>summary::-webkit-details-marker{display:none}
details.ot>summary h2{display:flex;justify-content:space-between;align-items:baseline;margin:0 0 .9em}
details.ot>summary h2::after{content:"▸";font-size:.8em}details.ot[open]>summary h2::after{content:"▾"}
.tools{text-align:center;margin:1.6em 0 0}
.sitenav{display:flex;flex-wrap:wrap;justify-content:center;gap:.6em 1em;margin:.9em 0 0}
.sitenav a{color:var(--accent);text-decoration:none;border:1px solid var(--accent);border-radius:999px;
 padding:.35em 1.1em;font-size:.92em;line-height:1.3;transition:background .15s,color .15s}
.sitenav a:hover{background:var(--accent);color:var(--paper)}
.sitenav.hoofd a{font-size:1.05em;padding:.4em 1.5em}
.sitenav.hoofd a.on{background:var(--accent);color:var(--paper)}
.intro{text-align:center;color:var(--mute);font-size:.92em;max-width:36em;margin:0 auto 1em}
.intro p{margin:0 0 .7em;text-align:left}
.intro details.meer summary{cursor:pointer;color:var(--accent);text-align:left;margin:0 0 .7em;list-style-position:inside}
.intro details.meer summary:hover{text-decoration:underline}
.toplink{text-align:center;margin:.45em 0 0;font-size:.95em}
.toplink a{color:var(--accent);text-decoration:underline;text-underline-offset:.15em}
.toplink a:hover{opacity:.7}
.tools a{display:inline-block;color:var(--accent);text-decoration:none;border:1px solid var(--accent);
 border-radius:999px;padding:.35em 1.2em;font-size:.9em}
.tools a:hover{background:var(--accent);color:#fff}
.site-foot{margin-top:3em;text-align:center;color:#9a9284;font-size:.8em;line-height:1.5}
.site-foot p{margin:.3em 0}
.site-foot a{color:inherit;text-decoration:underline;text-underline-offset:2px}
.site-foot a:hover{color:var(--accent)}
"""


def variant(path, toon=None, plechtig=None, stijl="versimpeld"):
    """Een andere melodie voor dezelfde bron (keuzeknop, Marco 8 dec.): kopie van de bron met
    een andere 'toon:' of zonder 'plechtig:', opnieuw gepointeerd met tools/palmer.py
    (Palmers regels, zie POINTERING.md). De bron zelf blijft ongewijzigd."""
    import tempfile
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import palmer
    txt = open(path, encoding="utf-8").read()
    if toon:
        txt = re.sub(r"^(toon\s*:\s*).*$", lambda m: m.group(1) + toon, txt, count=1, flags=re.M)
    if plechtig is not None:
        txt = re.sub(r"^plechtig\s*:.*$", "plechtig:      " + plechtig, txt, count=1, flags=re.M)
    txt = re.sub(r"^(alternatief|psalmgewijs)\s*:.*\n", "", txt, flags=re.M)
    with tempfile.TemporaryDirectory() as d:
        tmp = os.path.join(d, os.path.basename(path))
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(txt)
        palmer.herpointeer(tmp, stijl=stijl)
        return pp.parse_file(tmp)


def melodieen(path, rel, meta, verses):
    """[(rel, label, meta, verses)] met de standaard eerst: de toon uit de bron plus elke toon
    uit 'alternatief:' (Palmers andere keuze of die van de vertaler), of bij de odes met
    'psalmgewijs:' de gewone psalmtoon naast de plechtige vorm ('psalmgewijs: standaard' =
    psalmgewijs is de standaardpagina)."""
    base, ext = os.path.splitext(rel)
    toon = meta["toon"].split()[-1] if meta["toon"] else ""
    out = []
    pg = meta["psalmgewijs"].strip().lower()
    if pg and pp.yes(meta["plechtig"]):
        gm, gv = variant(path, plechtig="no")
        plecht = (f"{base}-plechtig{ext}", "Plechtig", meta, verses)
        psalm = (rel if pg == "standaard" else f"{base}-psalmgewijs{ext}", "Psalmgewijs", gm, gv)
        return [psalm, plecht] if pg == "standaard" else [(rel, "Plechtig", meta, verses), psalm]
    out.append((rel, f"Toon {toon}", meta, verses))
    alts = meta["alternatief"].replace(",", " ").split()
    nk = toon.removesuffix("-nl") + "-nk"              # proef Marco 10 dec.: accent op stijgende noten
    if toon and nk not in alts:                        # (POINTERING.md § 11), bij elke psalm in devmodus
        alts.append(nk)
    for alt in alts:
        if alt != toon:
            am, av = variant(path, toon=alt)
            out.append((f"{base}-{alt}{ext}", f"Toon {alt}", am, av))
    eigen = os.path.join(SRC, "eigen", os.path.basename(path))  # Marco 13 dec.: zijn oude pointering
    if os.path.exists(eigen):                                   # als keuze in devmodus
        em, ev = pp.parse_file(eigen)
        etoon = em["toon"].split()[-1] if em["toon"] else toon
        out.append((f"{base}-eigen{ext}", f"Eigen ({etoon})", em, ev))
    return out


def doorverwijzen(d, naar):
    """De oude Voorleesbijbel (docs/bijbel/) is samengevoegd met de lezer: elke pagina verwijst door naar
    dezelfde pagina in docs/lezer/ (bestaande links blijven werken, ook met #vers)."""
    n = 0
    for f in glob.glob(os.path.join(d, "*.html")):
        doel = naar + os.path.basename(f)
        doc = ('<!DOCTYPE html>\n<html lang="nl"><head><meta charset="utf-8">'
               f'<meta http-equiv="refresh" content="0; url={doel}"><link rel="canonical" href="{doel}">'
               f'<title>Bijbel</title><script>location.replace({doel!r}+location.hash)</script></head>'
               f'<body><p><a href="{doel}">Bijbel</a></p></body></html>\n')
        with open(f, "w", encoding="utf-8") as fh:
            fh.write(doc)
        n += 1
    print(f"gezet: bijbel/ -> {naar} ({n} doorverwijzingen)")


def psalm_number(path):
    m = re.search(r"psalm0*(\d+)", os.path.basename(path), re.I)
    return int(m.group(1)) if m else None


STAFF_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "notenbalk")


def refresh_staffs(pages):
    """Read the engraved tone formula (OSMD) from the built pages with Playwright and
    store it as notenbalk/psalm<N>.svg for the PDF. Without node/Playwright the SVGs
    already in notenbalk/ are used (and the PDF falls back to its own staff if none)."""
    import shutil, subprocess
    node = shutil.which("node")
    if not node:
        print("let op: geen node; notenbalk/ niet ververst")
        return
    env = dict(os.environ)
    try:
        root = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
        env["NODE_PATH"] = os.pathsep.join(p for p in (env.get("NODE_PATH"), root) if p)
    except OSError:
        pass
    tool = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tools", "notenbalk.js")
    r = subprocess.run([node, tool, STAFF_DIR, *pages], env=env)
    if r.returncode:
        print("let op: notenbalk/ niet ververst (Playwright?)")


def opname(stem, rel):
    """Eigen zangopname bij een gezang (Marco 26 dec.): bronnen/opnamen/<stem>.mp3 + .json (tijden per lettergreep)
    -> de mp3 naast de pagina in opnamen/; alleen voor de standaardpagina (de gezongen toon en pointering)."""
    mp3, tijden = (os.path.join(SRC, "opnamen", stem + e) for e in (".mp3", ".json"))
    if not (os.path.exists(mp3) and os.path.exists(tijden)):
        return None
    d = os.path.join(OUT, os.path.dirname(rel), "opnamen")
    os.makedirs(d, exist_ok=True)
    shutil.copyfile(mp3, os.path.join(d, stem + ".mp3"))
    with open(mp3, "rb") as f:                       # ?v=: een vervangen opname komt niet uit de browsercache
        v = hashlib.sha256(f.read()).hexdigest()[:8]
    return tijden, f"opnamen/{stem}.mp3?v={v}"


def build():
    # tekst/*.md is de bron van de vertaling: eerst de LaTeX (latex/boeken/) en de bronnen daaruit maken
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import latex2bron
    try:
        latex2bron.main([])
    except latex2bron.lb.TexFout as e:
        raise SystemExit(f"fout in de LaTeX: {e}")
    import brenton_psalmen                    # de Engelse bronnen eerst: de Nederlandse pagina's linken ernaar
    brenton_psalmen.main()
    os.makedirs(PSALM_DIR, exist_ok=True)
    os.makedirs(ODE_DIR, exist_ok=True)
    extra = sys.argv[1:]
    # parse the extra psalmpoint options once (so build.py mirrors psalmpoint.py)
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--style", choices=["neumes", "numbers"], default="neumes")
    ap.add_argument("--size", type=float, default=11)
    ap.add_argument("--step", type=float, default=2.5)
    ap.add_argument("--spacing", type=float, default=1.1)
    ap.add_argument("--versegap", type=float, default=0.8)
    ap.add_argument("--font")
    a = ap.parse_args(extra)

    available = {}            # psalm number / ode file -> html path relative to docs/
    pdf_items = []            # (number, meta, verses) for the combined PDF
    songs = []                # (key, html path relative to docs/, name, meta, verses)
    for path in sorted(glob.glob(os.path.join(SRC, "psalm*.txt")), key=lambda p: psalm_number(p) or 0):
        num = psalm_number(path)
        meta, verses = pp.parse_file(path)
        songs.append((num, f"psalmen/psalm{num}.html", f"Psalm {num}", meta, verses))
        pdf_items.append((num, meta, verses))
    for _, name, slug in ODES:
        path = os.path.join(SRC, slug + ".txt")
        if os.path.exists(path):
            meta, verses = pp.parse_file(path)
            songs.append((slug, f"oden/{slug}.html", name, meta, verses))
    # each song also on its place in the reading Bible (bijbel.py): sung page -> chapter + verse
    read = {}
    odes_src = [(os.path.join(SRC, slug + ".txt"), slug, name) for _, name, slug in ODES]
    for ch in bijbel.load_chapters(os.path.join(SRC, "bijbel"), odes_src):
        for part in ch["parts"]:
            if part["sung"]:
                anchor = f"#v{part['first']}" if ch.get("partial") and part.get("first") else ""
                read[part["sung"][0][3:]] = ("../lezer/" + bijbel.href(ch) + anchor, bijbel.title(ch))
    # previous / next by name, in the order of the site: psalms 1..151, then the odes
    for k, (key, rel, name, meta, verses) in enumerate(songs):
        prev = songs[k - 1] if k else None
        nxt = songs[k + 1] if k + 1 < len(songs) else None
        nav = {"prev": ("../" + prev[1], prev[2]) if prev else None,
               "next": ("../" + nxt[1], nxt[2]) if nxt else None,
               "home": ("../index.html", "Septuaginta Bijbel"),
               "read": read.get(rel), "osmd": "../osmd.min.js"}
        if isinstance(key, int):
            nav["eenv"] = eenvoudig_link(f"psalm{key}", "nl")
        en_stem = f"psalm{key}" if isinstance(key, int) else key
        en_ps = os.path.exists(os.path.join(BRENTON_SRC, en_stem + ".txt"))
        nav["taalknop"] = pp.taal_knop("#", f"../en/psalms/{en_stem}.html" if en_ps else "../en/index.html", "nl")
        src = os.path.join(SRC, (f"psalm{key}" if isinstance(key, int) else key) + ".txt")
        mel = melodieen(src, rel, meta, verses) if (meta["alternatief"] or meta["psalmgewijs"]
                                                     or meta["toon"]) else []
        # pointering (Marco 13 dec.): standaard de versimpelde, Palmers als optie in het menu
        pal_src = os.path.join(SRC, "palmer", os.path.basename(src))
        pal = None
        if mel and mel[0][0] == rel and meta["psalmgewijs"].strip().lower() == "standaard":
            pal = variant(src, plechtig="no", stijl="palmer")
        elif os.path.exists(pal_src):
            pal = pp.parse_file(pal_src)
        pal_rel = os.path.splitext(rel)[0] + "-palmer.html"
        stem = os.path.splitext(os.path.basename(rel))[0]
        opn = opname(stem, rel)
        if len(mel) > 1:
            for r, _lab, m, v in mel:
                nav["keuze"] = {"key": stem, "items": [(os.path.basename(r2), l2, r2 == r)
                                                       for r2, l2, _, _ in mel]}
                nav["pt"] = {"stijl": "versimpeld",
                             "ander": os.path.basename(pal_rel) if pal and r == rel else None}
                if pp.yes(m["plechtig"]) or r.endswith("-eigen.html"):   # met de hand gepointeerd
                    nav["pt"] = None
                pp.render_sing_html(m, v, os.path.join(OUT, r), a.size, a.step, a.style, a.versegap,
                                    dict(nav, opname=opn if r == rel else None))
                if r != rel:
                    print("gezet:", r)
        else:
            nav["keuze"] = None
            nav["pt"] = {"stijl": "versimpeld", "ander": os.path.basename(pal_rel) if pal else None}
            pp.render_sing_html(meta, verses, os.path.join(OUT, rel),
                                a.size, a.step, a.style, a.versegap, dict(nav, opname=opn))
        if pal:
            if nav.get("keuze"):                         # zelfde keuzeknop, geen ervan 'huidig'
                nav["keuze"] = {"key": stem, "items": [(os.path.basename(r2), l2, False)
                                                       for r2, l2, _, _ in mel]}
            nav["pt"] = {"stijl": "palmer", "ander": os.path.basename(rel)}
            pp.render_sing_html(pal[0], pal[1], os.path.join(OUT, pal_rel),
                                a.size, a.step, a.style, a.versegap, nav)
            print("gezet:", pal_rel)
        available[key] = rel
        print("gezet:", rel)

    brenton_nums, brenton_oden = brenton(a, available)
    psalmen_eenvoudig(available, brenton_nums)

    if pdf_items:
        pdf_items.sort(key=lambda t: t[0])
        refresh_staffs([os.path.join(OUT, f"psalmen/psalm{n}.html") for n, _, _ in pdf_items])
        for n, m, _ in pdf_items:                    # the website's engraved staff, if any
            svg = os.path.join(STAFF_DIR, f"psalm{n}.svg")
            m["staff_svg"] = svg if os.path.exists(svg) else None
        pp.render_combined_pdf([(m, v) for _, m, v in pdf_items],
                               os.path.join(OUT, "psalmen.pdf"),
                               a.size, a.step, a.style, A4, a.font, a.spacing,
                               a.versegap * a.size * 1.2, title="Psalmen — Bijbelse gezangen")
        print("gezet: psalmen.pdf")

    bijbel.build(os.path.join(SRC, "bijbel"), os.path.join(OUT, "bijbel"),
                 [(os.path.join(SRC, slug + ".txt"), slug, name) for _, name, slug in ODES])
    doorverwijzen(os.path.join(OUT, "bijbel"), "../lezer/")   # Voorleesbijbel = de lezer (Marco 15 dec.)
    import concordantie
    concordantie.build(os.path.join(ROOT, "concordantie"), os.path.join(OUT, "concordantie"))
    import lezer
    odes_src = [(os.path.join(SRC, slug + ".txt"), slug, name) for _, name, slug in ODES]
    lezer.build(os.path.join(OUT, "lezer"), odes_src, "nl", os.path.join(EN_DIR, "bible"), brenton_nums)
    lezer.build(os.path.join(EN_DIR, "bible"), odes_src, "en", None, brenton_nums)
    write_index(available, brenton_nums, brenton_oden)
    open(os.path.join(OUT, ".nojekyll"), "w").close()
    print("gezet: index.html")

    # de Bijbel en het psalmboek als PDF (LaTeX), als LuaLaTeX er is
    import shutil
    if shutil.which("lualatex"):
        import psalmboek
        import maak_pdf
        psalmboek.main()
        for name in ("bijbel", "psalmboek"):
            maak_pdf.lualatex(name)
    else:
        print("let op: geen lualatex; docs/bijbel.pdf en docs/psalmboek.pdf niet bijgewerkt")


def brenton(a, available):
    """Brentons psalmen en de odes (KJV) in het Engels als meezing-pagina's: docs/brenton/ (Nederlandse bediening,
    tekstkeuze bij Zingen) en docs/en/psalms/ (de Engelse site). Bronnen: tools/brenton_psalmen.py -> bronnen/en/.
    -> (psalmnummers, {ode-slug: Engelse naam})"""
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import brenton_psalmen
    with open(os.path.join(OUT, "osmd.min.js"), "w", encoding="utf-8") as f:
        f.write(pp.osmd_lib())
    paths = sorted(glob.glob(os.path.join(BRENTON_SRC, "psalm*.txt")), key=lambda p: psalm_number(p) or 0)
    nums = [psalm_number(p) for p in paths]
    # (sleutel, bestandsnaam, Engelse naam, Nederlandse pagina, leesplaats in de lezer)
    items = [(n, f"psalm{n}", f"Psalm {n}", available.get(n), f"psalmen-{n}.html") for n in nums]
    oden = {}
    for slug, naam, deel, boek, h, v1, v2, lead, plaats in brenton_psalmen.ODEN:
        if os.path.exists(os.path.join(BRENTON_SRC, slug + ".txt")):
            items.append((slug, slug, naam, available.get(slug), f"{boek}-{h}.html#v{v1}"))
            oden[slug] = naam
    import cantica                               # de canticles van het jaarplan (alleen Engels, Marco 16 dec.)
    ot_cant = {c[0] for c in cantica.OT}
    for slug, naam_nl, naam, ranges in cantica.ALLE:
        if os.path.exists(os.path.join(BRENTON_SRC, slug + ".txt")):
            d0, boek, h, v1, _ = ranges[0]
            items.append((slug, slug, naam, available.get(slug), f"{boek}-{h}.html#v{v1}"))
            oden[slug] = naam
    pp.zet_tekst_taal("en")
    try:
        # Marco 19 dec.: wat alleen in het Engels bestaat, staat ook op de Nederlandse site (docs/brenton/, Nederlandse bediening,
        # zonder tekstkeuze), zodat een bezoeker in de Nederlandse site blijft; de rest van docs/brenton/ wordt opgeruimd
        nl_dir = os.path.join(OUT, "brenton")
        os.makedirs(nl_dir, exist_ok=True)
        alleen_en = {it[1] for it in items if not it[3]}
        naam_nl = {c[0]: c[1] for c in cantica.ALLE}      # Nederlandse namen van de canticles (Marco 21 dec.)
        plaats_nl = {c[0]: cantica.plaats(c[3], cantica.NAMEN_NL) for c in cantica.ALLE}
        for f in glob.glob(os.path.join(nl_dir, "*.html")):
            if os.path.basename(f)[:-5] not in alleen_en:
                os.remove(f)
        for ui, d, osmd in (("en", os.path.join(EN_DIR, "psalms"), "../../osmd.min.js"), ("nl", nl_dir, "../osmd.min.js")):
            os.makedirs(d, exist_ok=True)
            for k, (key, stem, naam, nl_rel, lees) in enumerate(items):
                if ui == "nl" and nl_rel:
                    continue
                meta, verses = pp.parse_file(os.path.join(BRENTON_SRC, stem + ".txt"))
                if ui == "nl" and stem in naam_nl:
                    meta["label"] = naam_nl[stem]
                if ui == "nl" and stem in plaats_nl:         # Marco 26 dec.: boekverwijzing in het Nederlands, ook boven Engelse tekst
                    meta["heading"] = plaats_nl[stem]
                if ui == "nl":
                    for v in verses:
                        v["number"] = re.sub(r"^Rev\. ", "Op. ", v["number"] or "") or v["number"]      # de doxologie
                pr = items[k - 1] if k else None
                nx = items[k + 1] if k + 1 < len(items) else None
                if ui == "nl":                   # buren met een Nederlandse pagina: daarheen
                    buur = lambda it: (f"../{it[3]}" if it[3] else f"{it[1]}.html", naam_nl.get(it[1], it[2])) if it else None
                    nav = {"prev": buur(pr), "next": buur(nx)}
                else:
                    nav = {"prev": (f"{pr[1]}.html", pr[2]) if pr else None,
                           "next": (f"{nx[1]}.html", nx[2]) if nx else None}
                nav.update({
                       "osmd": osmd, "ui": ui, "bron": BRON_BRENTON[ui] if isinstance(key, int) or key in ot_cant else BRON_KJV[ui],
                       "keuze": None, "pt": None})
                if isinstance(key, int):
                    nav["eenv"] = eenvoudig_link(stem, ui)
                if ui == "nl":
                    nav["home"] = ("../index.html", "Septuaginta Bijbel")
                    nav["read"] = (f"../lezer/{lees}", "", "Lees in de Bijbel")
                    nav["taalknop"] = pp.taal_knop("#", f"../en/psalms/{stem}.html", "nl")
                else:
                    nav["home"] = ("../index.html", "Septuagint Bible")
                    nav["read"] = (f"../bible/{lees}", "", "Read in the Bible")
                    nav["taalknop"] = pp.taal_knop(f"../../{nl_rel}" if nl_rel else f"../../brenton/{stem}.html", "#", "en")
                pp.render_sing_html(meta, verses, os.path.join(d, f"{stem}.html"),
                                    a.size, a.step, a.style, a.versegap, nav)
    finally:
        pp.zet_tekst_taal("nl")
    print(f"gezet: brenton/ en en/psalms/ ({len(nums)} psalmen, {len(oden)} odes)")
    return nums, oden


def eenvoudig_link(stem, ui):
    """(adres, label) van de eenvoudige weergave van een psalm, naast de meezing-pagina: psalm3-eenvoudig.html (EN psalm3-simple.html)."""
    import lezer
    T = lezer.PLAN_T[ui]
    return f"{stem}-{T['e_bestand']}.html", T["eenvoudig"]


def psalmen_eenvoudig(available, brenton_nums):
    """De eenvoudige weergave van elke psalm (Marco 2 jan. 2027): alleen de tekst, zonder noten, pointering, notenbalk en versnummers,
    in de vorm van de andere eenvoudige weergaven (KAAL_CSS in lezer.py). De tekst komt uit de gebouwde meezing-pagina (tools/zangtekst.py).
    Nederlandse site: docs/psalmen/, en docs/brenton/ voor wat alleen in het Engels bestaat; Engelse site: docs/en/psalms/."""
    import lezer
    import zangtekst
    nl = {n: available.get(n) or f"brenton/psalm{n}.html" for n in {*brenton_nums, *(k for k in available if isinstance(k, int))}}
    en = {n: f"en/psalms/psalm{n}.html" for n in brenton_nums}
    for ui, paginas in (("nl", nl), ("en", en)):
        T, nums = lezer.PLAN_T[ui], sorted(paginas)
        eenv = {n: os.path.join(os.path.dirname(p), eenvoudig_link(f"psalm{n}", ui)[0]) for n, p in paginas.items()}
        for i, n in enumerate(nums):
            map_ = os.path.dirname(paginas[n])
            link = lambda doel, tekst: f'<a href="{os.path.relpath(doel, map_)}">{tekst}</a>'
            engels = ui == "en" or n not in available
            kop = f"Psalm {n}" + (f' <small>({T["engels"]})</small>' if engels and ui == "nl" else "")
            tekst = zangtekst.als_kaal(zangtekst.lees(os.path.join(OUT, paginas[n])), "en" if engels else "nl")
            doc = (f'<!DOCTYPE html>\n<html lang="{ui}">\n<head>\n<meta charset="utf-8">\n'
                   '<meta name="viewport" content="width=device-width,initial-scale=1">\n'
                   f'<title>Psalm {n}</title>\n<style>{lezer.KAAL_CSS}</style>\n</head>\n<body>\n<nav>'
                   + link(paginas[n], T["gewoon"])
                   + (link(eenv[nums[i - 1]], f"‹ Psalm {nums[i - 1]}") if i else "")
                   + (link(eenv[nums[i + 1]], f"Psalm {nums[i + 1]} ›") if i + 1 < len(nums) else "")
                   + f'</nav>\n<main>\n<h1>{kop}</h1>\n{tekst}\n</main>\n</body>\n</html>\n')
            with open(os.path.join(OUT, eenv[n]), "w", encoding="utf-8") as f:
                f.write(doc)
    print(f"gezet: eenvoudige weergave van de psalmen ({len(nl)} Nederlandse site, {len(en)} Engelse site)")


def bron_kort(heading):
    """'1 Corinthians 5:7–8; Romans 6:9–11' -> '1 Corinthians, Romans'; 'Revelation 4:8; 19:1' -> 'Revelation 4–19';
    'Lukas 1:46–55' -> 'Lukas 1' (Marco 19 dec.: de hoofdstukken van de bron onder elk canticle)."""
    boeken, boek = [], None                       # [(boek, [hoofdstukken])]
    for deel in heading.split(";"):
        m = re.match(r"^\s*(.*?)\s*(\d+):", deel)
        if not m:
            continue
        if m.group(1):
            boek = m.group(1)
        if not boeken or boeken[-1][0] != boek:
            boeken.append((boek, []))
        boeken[-1][1].append(int(m.group(2)))
    namen = list(dict.fromkeys(b for b, _ in boeken))
    if len(namen) > 1:
        return ", ".join(namen)
    if not boeken:
        return ""
    hs = [h for _, l in boeken for h in l]
    return f"{namen[0]} {min(hs)}" + (f"–{max(hs)}" if max(hs) != min(hs) else "")


def bron_van(pad):
    try:
        for r in open(pad, encoding="utf-8"):
            if r.startswith("heading:"):
                return bron_kort(r.split(":", 1)[1])
    except OSError:
        pass
    return ""


def canon_sleutel():
    """slug -> sleutel voor de canonieke volgorde (Marco 19 dec.): boek (LXX-volgorde van de lezer, dan het NT), hoofdstuk, vers."""
    import cantica
    import lezer
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import brenton_psalmen
    boeken = [b for _, b in lezer.LXX] + [b for _, b in lezer.NT]
    eerste = {c[0]: c[3][0][1:4] for c in cantica.NT + cantica.OT}
    eerste.update({o[0]: (o[3], o[4], o[5]) for o in brenton_psalmen.ODEN})
    eerste.setdefault("ode-mouses", ("exodus", 15, 1))
    def sleutel(slug):
        b, h, v = eerste.get(slug, ("openbaring", 99, 0))
        return (boeken.index(b) if b in boeken else 999, h, v)
    return sleutel


def write_index(available, brenton_nums=(), brenton_oden=None):
    """De beginpagina = Zingen (Marco 15 dec.: twee onderdelen, Zingen en Voorleesbijbel), Nederlands en Engels.
    Nederlands: alleen Nederlandse inhoud (Marco 16 dec.); Engels (Brenton, alle canticles) alleen op docs/en/."""
    brenton_nums = set(brenton_nums)
    brenton_oden = brenton_oden or {}
    # Marco 19 dec.: psalmen en canticles die alleen in het Engels bestaan zijn op de Nederlandse site klikbaar (naar
    # docs/en/psalms/, gemarkeerd als Engels); de canticles uit het Oude Testament staan ingeklapt
    import cantica
    ot_c = {c[0] for c in cantica.OT}
    cells = []
    for n in range(1, 152):                       # 151 psalmen
        nl = available.get(n)
        if nl:
            cells.append(f'<a class="cell" href="{nl}">{n}</a>')
        elif n in brenton_nums:
            cells.append(f'<a class="cell off" href="brenton/psalm{n}.html" title="Psalm {n} (Engels)" lang="en">{n}</a>')
        else:
            cells.append(f'<span class="cell off">{n}</span>')
    grid = "\n".join(cells)
    EN = ' <span class="en">Engels</span>'
    bron_span = lambda b: f'<span class="bron">{_html.escape(b)}</span>' if b else ""
    bron_nl = {c[0]: bron_kort(cantica.plaats(c[3], cantica.NAMEN_NL)) for c in cantica.NT + cantica.OT}
    sleutel = canon_sleutel()
    rijen = []                                    # (slug, li-klasse, href of None, naam, bron, engels)
    # Ode van Moÿzes (Exodus 15) heeft nog geen Nederlandse pagina; het Engelse 'Ode of Moÿzes at the sea' staat bij het OT
    for n, title, slug in ODES:
        if slug == "ode-mouses" and slug not in available:
            continue
        b = bron_van(os.path.join(ROOT, "bronnen", slug + ".txt")) or bron_nl.get(slug, "")
        if slug in available:
            rijen.append((slug, available[slug], title, b, False))
        elif slug in brenton_oden:
            rijen.append((slug, f"brenton/{slug}.html", title, b, True))
        else:
            rijen.append((slug, None, title, b, False))
    gezien = {slug for _, _, slug in ODES}
    for c in cantica.NT + cantica.OT:             # canticles die alleen in het Engels bestaan
        if c[0] not in gezien and c[0] in brenton_oden:
            rijen.append((c[0], f"brenton/{c[0]}.html", c[1], bron_nl[c[0]], True))

    def lijst(rs):
        out = []
        for k, (slug, href, naam, b, en) in enumerate(sorted(rs, key=lambda r: sleutel(r[0])), 1):
            inner = f'<span class="n">{k}</span><span class="t">{_html.escape(naam)}{bron_span(b)}</span>'
            out.append(f'<li><a href="{href}">{inner}{EN if en else ""}</a></li>' if href else f'<li class="off">{inner}</li>')
        return "\n".join(out)
    odes_html = lijst([r for r in rijen if r[0] not in ot_c])
    ot_nl = lijst([r for r in rijen if r[0] in ot_c])
    doc = f"""<!DOCTYPE html>
<html lang="nl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Septuaginta Bijbel — Psalmboek</title>
{pp.THEMA_HEAD}
<style>{PAGE_CSS}{pp.THEMA_CSS}</style>
</head>
<body>
{pp.taal_knop("index.html", "en/index.html", "nl")}
<div class="wrap">
  <header class="site">
    <h1>Septuaginta Bijbel</h1>
    <nav class="sitenav hoofd"><a href="index.html" class="on" aria-current="page">Psalmboek</a><a href="lezer/index.html">Bijbel</a></nav>
  </header>
  <div id="vandaag"></div><script src="lezer/vandaag.js" data-root="" data-site="nl"></script>
  <div class="intro">
    <p>Zing psalmen en bijbelse gezangen, vertaald uit de Griekse Septuaginta en gezet naar <i>Cantus Planus</i>.</p>
    <details class="meer"><summary>Lees meer</summary>
    <p><i>Cantus Planus</i> is een van de oudste zangvormen in de kerk, die makkelijk te leren is en de zanger helpt zich te
    concentreren op Gods heilige Woord. De melodieën die hier gebruikt zijn (uit Palmers <i>Sarum Rite</i>) bestonden in ieder
    geval al in 1000 na Christus en zijn waarschijnlijk ouder. De traditie van het zingen van de psalmen en andere
    bijbelgezangen op een simpele melodie vindt haar oorsprong in de tijd van de Christus en de vroege kerk.</p>
    <p>De Septuaginta is een vertaling van het Oude Testament uit het Hebreeuws naar het oud-Grieks. Dit is de versie van de
    Bijbel die door Jezus, de apostelen, de vroege kerk en de kerkvaders, waaronder Augustinus, het meest gebruikt werd.</p>
    <p>Kortom, deze gezangen bieden de mogelijkheid om in lijn met de kerk van alle eeuwen het pure Woord van God te
    overdenken en Hem zo te aanbidden.</p>
    </details>
  </div>

  <h2>Psalmen</h2>
  <div class="grid">
{grid}
  </div>

  <p class="legenda"><span class="cell off">1</span> grijs: alleen in het Engels (Brenton)</p>

  <details class="ot"><summary><h2>OT Hymnes en odes</h2></summary>
  <ul class="odes">
{ot_nl}
  </ul>
  </details>

  <h2>NT Hymnes en odes</h2>
  <ul class="odes">
{odes_html}
  </ul>
  {pp.site_footer()}
</div>
</body>
</html>
"""
    with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as f:
        f.write(doc)
    # de Engelse beginpagina
    import cantica
    ot_c = {c[0] for c in cantica.OT}
    bron_span = lambda b: f'<span class="bron">{_html.escape(b)}</span>' if b else ""
    li = lambda lijst: "\n".join(f'<li><a href="psalms/{slug}.html"><span class="n">{k}</span><span class="t">{_html.escape(naam)}'
                                  f'{bron_span(bron_van(os.path.join(ROOT, "bronnen", "en", slug + ".txt")))}</span></a></li>'
                                  for k, (slug, naam) in enumerate(lijst, 1))
    sleutel = canon_sleutel()
    odes_en = li(sorted([x for x in brenton_oden.items() if x[0] not in ot_c], key=lambda x: sleutel(x[0])))
    ot_en = li(sorted([x for x in brenton_oden.items() if x[0] in ot_c], key=lambda x: sleutel(x[0])))
    cells = "\n".join(f'<a class="cell" href="psalms/psalm{n}.html">{n}</a>' if n in brenton_nums
                      else f'<span class="cell off">{n}</span>' for n in range(1, 152))
    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Septuagint Bible — Psalter</title>
{pp.THEMA_HEAD}
<style>{PAGE_CSS}{pp.THEMA_CSS}</style>
</head>
<body>
{pp.taal_knop("../index.html", "index.html", "en")}
<div class="wrap">
  <header class="site">
    <h1>Septuagint Bible</h1>
    <nav class="sitenav hoofd"><a href="index.html" class="on" aria-current="page">Psalter</a><a href="bible/index.html">Bible</a></nav>
  </header>
  <div id="vandaag"></div><script src="../lezer/vandaag.js" data-root="../" data-site="en"></script>
  <div class="intro">
    <p>Sing the Psalms from the Greek Septuagint, in Brenton’s English translation (1851), and other biblical songs, set to
    plainchant.</p>
    <details class="meer"><summary>Read more</summary>
    <p>Plainchant is one of the oldest forms of singing in the church. It is easy to learn and helps the singer to
    concentrate on God’s holy Word. The melodies used here (from Palmer’s <i>Sarum Rite</i>) existed at least by AD 1000 and
    are probably older. The tradition of singing the Psalms and other biblical songs to a simple melody has its origin in the
    time of Christ and the early church.</p>
    <p>The Septuagint is a translation of the Old Testament from Hebrew into ancient Greek. It is the version of the Bible
    most used by Jesus, the apostles, the early church and the church fathers, among them Augustine.</p>
    <p>In short, these chants offer the opportunity to meditate on the pure Word of God in line with the church of all ages,
    and so to worship Him.</p>
    </details>
  </div>

  <h2>Psalms</h2>
  <div class="grid">
{cells}
  </div>

  <h2>OT Hymns and odes</h2>
  <ul class="odes">
{ot_en}
  </ul>

  <h2>NT Hymns and odes</h2>
  <ul class="odes">
{odes_en}
  </ul>
  {pp.site_footer(taal="en")}
</div>
</body>
</html>
"""
    os.makedirs(EN_DIR, exist_ok=True)
    with open(os.path.join(EN_DIR, "index.html"), "w", encoding="utf-8") as f:
        f.write(doc)


if __name__ == "__main__":
    build()
