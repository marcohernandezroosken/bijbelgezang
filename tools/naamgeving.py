#!/usr/bin/env python3
"""Testversies van de Nederlandse site met een andere naamgeving (Marco 24 dec. 2026).

  python3 tools/naamgeving.py a b c d     -> docs/versie-a/ ... docs/versie-d/  (D = huidige namen zonder accenten)

Werkt alleen op de repo van vóór 25 dec. 2026 (commit e20d3045): daarna is versie D de gewone naamgeving.

Per versie: een tijdelijke kopie van de repo, daarin de namen vervangen (tools/naamgeving/namen.txt), build.py draaien
(dus ook lettergrepen, klemtoon en pointering opnieuw) en alleen de Nederlandse site terugzetten. tekst/ en de gewone
site blijven ongewijzigd. De testversies zijn een momentopname: build.py ververst ze niet.
De Engelse site zit er niet in; de knop NL | EN gaat naar de gewone Engelse site. Geen PDF's.
"""
import concurrent.futures
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIJST = os.path.join(ROOT, "tools", "naamgeving", "namen.txt")
# de Nederlandse site
DELEN = ["index.html", "osmd.min.js", "psalmen", "oden", "brenton", "lezer", "bijbel", "concordantie"]
CODE = ["build.py", "bijbel.py", "lezer.py", "concordantie.py", "tools/cantica.py", "tools/brenton_psalmen.py"]
NFC = lambda s: unicodedata.normalize("NFC", s)
LETTER = r"[^\W\d_]|[\u0300-\u036f]"

# afkortingen van boeken waarvan de naam verandert: concordantie (NL) en de canticles (AFK in brenton_psalmen.py)
AFK_CONC = {"Joz": "Nave", "Joz(A)": "Nave(A)", "Judit": "Judith", "Hos": "Oseë", "Micha": "Mich", "Jona": "Jonas",
            "Obadja": "Abd", "Hab": "Amb", "Sef": "Sof", "Hag": "Agg", "Jes": "Esa", "1 Henoch": "1 Enoch"}
AFK_CANT = {'"Hab."': '"Amb."', '"Jes."': '"Esa."', '"jona": "Jona"': '"jona": "Jonas"'}
PROZA_CONC = {"Nehemia": "Nehemias", "Josia": "Josias", "Judit": "Judith", "Henoch": "Enoch", "Salomo": "Salomon", "Joz": "Nave"}


def namen(versie):
    """-> ({oude naam: nieuwe naam}, [klemtoonregels])"""
    k = "abcd".index(versie)
    tabel, klem = {}, []
    for regel in open(LIJST, encoding="utf-8"):
        regel = regel.strip()
        if not regel or regel.startswith("#"):
            continue
        v = [x.strip() for x in regel.split("|")] + [""] * 6
        if versie == "d":
            zonder_accent(v[0], tabel, klem)
            continue
        if not v[1 + k]:
            raise SystemExit(f"{LIJST}: geen naam voor versie {versie.upper()}: {regel}")
        tabel[NFC(v[0])] = v[1 + k]
        if v[4 + k]:
            klem.append(v[4 + k])
            if v[4 + k].replace("-", "").lower() != v[1 + k].lower():
                raise SystemExit(f"{LIJST}: lettergrepen passen niet bij {v[1 + k]}: {v[4 + k]}")
    return tabel, klem


def zonder_accent(naam, tabel, klem):
    """Versie D: de huidige naam zonder klemtoonteken, en een i die een lettergreep opent vóór een klinker wordt j
    (I-e-sóus -> Je-sous, E-sa-ḯ-as -> E-sa-jas; Marco 25 dec.). Een e die na een klinker een lettergreep opent
    krijgt een trema (Daniël, Joël). Verder lettergrepen en klemtoon zoals nu."""
    if ROOT not in sys.path:
        sys.path.insert(0, ROOT)
    import psalmpoint as pp
    kaal = lambda s: NFC(unicodedata.normalize("NFD", s).replace("\u0301", ""))
    if kaal(naam) == NFC(naam):                            # geen klemtoonteken (Routh, Korintiërs)
        return
    sy = []                                                # [lettergreep, klemtoon]
    j = klem_op_i = False
    los = NFC(re.sub("ee(?!\u0308)", "ee\u0308", unicodedata.normalize("NFD", naam)).replace("ii\u0301", "ii\u0308\u0301"))   # Neëmias, Hermoniïm
    for x in pp.grieks(los):
        k, acc = kaal(x), "\u0301" in unicodedata.normalize("NFD", x)
        if j and unicodedata.normalize("NFD", k)[0].lower() not in "aeiou":      # I-za-äk: geen klinker erna, blijft i
            sy.append([losse_i, klem_op_i])
            j = False
        if j:                                              # de i hiervoor wordt de j van deze lettergreep
            k = j + k.lower()
            if klem_op_i and sy:
                sy[-1][1] = True
            j = False
        elif k.lower() in ("i", "ï"):
            j, klem_op_i = ("J" if k.isupper() else "j"), acc
            losse_i = k
            continue
        if k[0] == "e" and sy and sy[-1][0][-1].lower() in "aeiouïë":      # Da-ni-ël, Ne-ë-mi-as (Marco 25 dec.)
            k = "ë" + k[1:]
        sy.append([k, acc])
    if j:
        raise SystemExit(f"versie D: {naam} eindigt op een losse i")
    tabel[NFC(naam)] = "".join(k for k, _ in sy)
    if any(acc for _, acc in sy):
        klem.append("-".join(k.upper() if acc else k.lower() for k, acc in sy))


def vervanger(tabel):
    """Vervangt hele namen; in bronnen/eigen/ mogen er scheidingstekens in de naam staan (dan vervallen die)."""
    pat = re.compile(rf"(?<!{LETTER.replace('|', ')(?<!')})(" + "|".join(sorted(map(re.escape, tabel), key=len, reverse=True))
                     + rf")(?!{LETTER})")
    return lambda t: pat.sub(lambda m: tabel[m.group(1)], NFC(t))


def bewerk(pad, f):
    t = open(pad, encoding="utf-8").read()
    n = f(t)
    if n != t:
        with open(pad, "w", encoding="utf-8") as fh:
            fh.write(n)


def concordantie_md(t):
    """Nederlandse uitleg in een woordstudie: niet de verwijzingen (die doet ref_nl) en niet het Engels."""
    uit = []
    for r in t.split("\n"):
        if re.match(r"^(#|\s*NB:)", r):
            for a, b in PROZA_CONC.items():
                r = re.sub(rf"\b{a}\b", b, r)
        uit.append(r)
    return "\n".join(uit)


def vervang_een(t, a, b):
    if a not in t:
        raise SystemExit(f"naamgeving.py: niet gevonden: {a!r}")
    return t.replace(a, b)


def zoek_zonder_h(t):
    """Het zoekveld in de Bijbel vindt ook de spelling zonder h."""
    extra = "".join(f'"{n} {x}": "{n} {x.replace('t', 'th', 1) if x[0] == 'K' else 'Th' + x[1:]}", '
                    for n in "12" for x in ("Tessalonicenzen", "Korintiërs"))
    return vervang_een(t, "ALIAS = {", "ALIAS = {" + extra)


def conc(t):
    t = vervang_een(t, "Psalmen van Salomo)", "Psalmen van Salomon)")
    t = vervang_een(t, "tw(m.group(1), html.escape(ref_en(", "tw(ref_nl(m.group(1)), html.escape(ref_en(")
    return vervang_een(t, "def ref_en(ref):", f"AFK_NL = {AFK_CONC!r}\n\n\ndef ref_nl(ref):\n    b, _, cv = ref.rpartition(' ')\n"
                       "    return f'{AFK_NL.get(b, b)} {cv}' if b else ref\n\n\ndef ref_en(ref):")


def cant(t):
    for a, b in AFK_CANT.items():
        t = vervang_een(t, a, b)
    return t


BALK = ('<style>.tv{{font:13px/1.4 system-ui,sans-serif;text-align:center;padding:.4em 6.5em .4em 1em;color:var(--accent,#8c2b1f);'
        'border-bottom:1px solid rgba(var(--accent-rgb,140,43,31),.25)}}.tv a{{color:inherit}}</style>'
        '<div class="tv"><b>Testversie {v}</b> · {ander} · <a href="{nu}">huidige site</a></div>')


def nabewerken(docs, versie):
    """Links naar de Engelse site een map hoger, balk bovenaan, niet in zoekmachines."""
    for pad in glob.glob(os.path.join(docs, "**", "*.html"), recursive=True):
        rel = os.path.relpath(pad, docs).replace(os.sep, "/")
        op = "../" * (rel.count("/") + 1)
        t = open(pad, encoding="utf-8").read()
        t = re.sub(r"""(["'])((?:\.\./)*)en/(index\.html|psalms/|bible/)""", r"\1../\2en/\3", t)
        t = t.replace("<head>", '<head><meta name="robots" content="noindex">', 1)
        if "location.replace(" not in t[:900] or "<body><p><a" not in t:      # niet op de doorverwijzingen
            balk = BALK.format(v=versie.upper(), nu=op + rel, ander=" ".join(
                f'<a href="{op}versie-{x}/{rel}">{x.upper()}</a>' for x in "abcd" if x != versie))
            t = re.sub(r"(<body[^>]*>)", lambda m: m.group(1) + balk, t, count=1)
        with open(pad, "w", encoding="utf-8") as f:
            f.write(t)


def maak(versie):
    tabel, klem = namen(versie)
    f = vervanger(tabel)
    with tempfile.TemporaryDirectory(prefix=f"naamgeving-{versie}-") as d:
        w = os.path.join(d, "repo")
        shutil.copytree(ROOT, w, ignore=shutil.ignore_patterns(".git", "docs", "archief", "__pycache__"))
        os.makedirs(os.path.join(w, "docs"))
        for pad in glob.glob(os.path.join(w, "tekst", "**", "*.md"), recursive=True) + \
                glob.glob(os.path.join(w, "bronnen", "eigen", "*.txt")) + \
                [os.path.join(w, "bronnen", "engels", "lxx", "enoch.txt")] + [os.path.join(w, c) for c in CODE]:
            bewerk(pad, f)
        # gegenereerde bronnen ook: de pointering met de hand (Mariám, Zacharías) blijft dan staan, en bronnen zonder
        # tekst/ (enkele hoofdstukken van Enóch) gaan mee; zonder controleregel, want latex2bron schrijft ze opnieuw
        for pad in glob.glob(os.path.join(w, "bronnen", "*.txt")) + glob.glob(os.path.join(w, "bronnen", "bijbel", "*.txt")):
            if os.path.basename(pad) != "modi.txt":
                bewerk(pad, lambda t: re.sub(r"^# controle: .*\n", "", f(t), count=1, flags=re.M))
        with open(os.path.join(w, "tools", "klemtoon.txt"), "a", encoding="utf-8") as fh:
            fh.write("\n" + "\n".join(klem) + "\n")

        if versie != "d":
            bewerk(os.path.join(w, "bijbel.py"), zoek_zonder_h)
        if versie in "ab":                                # C en D: afkortingen en uitleg zoals op de huidige site
            for pad in glob.glob(os.path.join(w, "concordantie", "*.md")):
                bewerk(pad, concordantie_md)
            bewerk(os.path.join(w, "concordantie.py"), conc)
            bewerk(os.path.join(w, "tools", "brenton_psalmen.py"), cant)
        # zonder node en lualatex: geen notenbalk-SVG's en PDF's (die staan niet op de site gelinkt)
        env = dict(os.environ, NAAMGEVING=versie)
        env["PATH"] = os.pathsep.join(p for p in env["PATH"].split(os.pathsep)
                                      if not any(os.path.exists(os.path.join(p, x)) for x in ("node", "lualatex")))
        r = subprocess.run([sys.executable, "build.py"], cwd=w, env=env, capture_output=True, text=True)
        if r.returncode:
            raise SystemExit(f"versie {versie}: bouwfout\n{r.stdout[-1500:]}\n{r.stderr[-3000:]}")
        nabewerken(os.path.join(w, "docs"), versie)
        doel = os.path.join(ROOT, "docs", f"versie-{versie}")
        shutil.rmtree(doel, ignore_errors=True)
        os.makedirs(doel)
        for x in DELEN:
            shutil.move(os.path.join(w, "docs", x), os.path.join(doel, x))
    meld = [x for x in r.stdout.splitlines() if x.startswith("LET OP")]
    return f"gezet: docs/versie-{versie}/\n" + "\n".join(meld)


if __name__ == "__main__":
    versies = [v.lower() for v in sys.argv[1:]] or list("abcd")
    with concurrent.futures.ThreadPoolExecutor(4) as ex:
        for m in ex.map(maak, versies):
            print(m)
