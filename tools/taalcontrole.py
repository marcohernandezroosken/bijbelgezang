"""Spelling- en vertaalcontrole van tekst/ (draait bij elke push via .github/workflows/taalcontrole.yml).

Meldt alleen; verandert nooit iets aan de tekst en houdt de bouw niet tegen (altijd exitcode 0).

    python3 tools/taalcontrole.py                       # hele vertaling, rapport op het scherm
    python3 tools/taalcontrole.py --gewijzigd a.md b.md # die bestanden eerst en uitgebreid
    python3 tools/taalcontrole.py --github              # + GitHub-annotaties en job summary

Wat het nakijkt:
  1. spelling       hunspell met het Nederlandse woordenboek (OpenTaal, pakket hunspell-nl),
                    plus tools/taalcontrole/woorden.txt (namen, oude vormen, eigen woorden)
  2. vertaalkeuzes  tools/taalcontrole/regels.txt (vaste weergaven, vorm A of B)
  3. namen          dezelfde naam met verschillende accenten (Dauid / David, Mariam / Máriam)
  4. hoofdletters   'die' na God/Heer/U (Die), en Ik/Mij/Mijn door elkaar met ik/mij/mijn in één psalm
  5. grammatica     mogelijke d/t-fouten (Die Mij omgord), dubbele woorden (uw Uw)
  6. opmaak         dubbele spaties, spatie voor leesteken, aanhalingstekens, versnummers
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import unicodedata
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEKST = os.path.join(ROOT, "tekst")
CONF = os.path.join(ROOT, "tools", "taalcontrole")
META = ("toon", "alternatief", "pointering", "plechtig", "psalmgewijs", "transpose", "bron", "onvolledig")

SOORTEN = [
    ("spelling", "Spelling"),
    ("keuze", "Vaste vertaalkeuzes"),
    ("naam", "Namen en accenten"),
    ("hoofdletter", "Hoofdletters"),
    ("grammatica", "Mogelijke grammaticafouten"),
    ("opmaak", "Opmaak en versnummers"),
]

L = r"(?:[^\W\d_]|[\u0300-\u036f])"            # letter, ook met los accent (Abraäm)
WOORD = re.compile(r"%s+(?:[’'-]%s+)*" % (L, L), re.UNICODE)


class Melding:
    def __init__(self, soort, bestand, regel, tekst, context="", sleutel=None):
        self.soort, self.bestand, self.regel, self.tekst, self.context = soort, bestand, regel, tekst, context
        self.sleutel = sleutel or tekst


# ---------------------------------------------------------------- tekst inlezen

def schoon(s):
    """Een regel uit tekst/ -> alleen de leesbare woorden (zelfde lengte niet nodig)."""
    s = re.sub(r"\[@[^\]]*\]", " ", s)                       # verwijzing
    s = re.sub(r"\[\^", " ", s)                               # voetnoot: tekst blijft, haken weg
    s = re.sub(r"\[(\d+|doxologie|recitatie|formule)\]", " ", s)
    s = s.replace("]", " ")
    s = re.sub(r"(?<=\w)\|(?=\w)", "", s)                    # eigen pointering: voor|spoedig
    s = re.sub(r"[{}*†|]", " ", s)
    return s


def lees(pad):
    """Geeft (regelnummer, ruwe regel, schone tekst) voor elke tekstregel van een bestand."""
    uit = []
    kop = False
    for ln, regel in enumerate(unicodedata.normalize("NFC", open(pad, encoding="utf-8").read()).split("\n"), 1):
        s = regel.strip()
        if s.startswith("#"):
            kop = True
            # psalmkop: beginwoorden na | wel meenemen
            if "|" in s:
                uit.append((ln, regel, schoon(s.split("|", 1)[1] if s.startswith("# ") else "")))
            continue
        if kop and re.match(r"^(%s)\s*:" % "|".join(META), s):
            continue
        kop = False
        if not s or s == "---":
            continue
        if s.startswith(">"):
            s = s[1:]
        if s.startswith("~"):
            s = s[1:]
        uit.append((ln, regel, schoon(s)))
    return uit


def bestanden():
    paden = []
    for d, _, fs in os.walk(TEKST):
        if os.path.basename(d) in ("vertaalnoten", "engels"):   # toelichting en Engelse tekst, geen vertaling
            continue
        for f in fs:
            if f.endswith(".md") and f != "LEESMIJ.md":
                paden.append(os.path.join(d, f))
    return sorted(paden)


def rel(p):
    return os.path.relpath(p, ROOT)


def markeer(regel, start, eind, ruimte=60):
    """De regel met het gevonden stuk vet, ingekort tot ongeveer `ruimte` tekens aan elke kant."""
    voor, na = regel[:start], regel[eind:]
    if len(voor) > ruimte:
        voor = "…" + voor[-ruimte:].split(" ", 1)[-1]
    if len(na) > ruimte:
        na = na[:ruimte].rsplit(" ", 1)[0] + "…"
    return (voor + "**" + regel[start:eind] + "**" + na).strip()


# ---------------------------------------------------------------- configuratie

def lees_woorden():
    woorden = set()
    pad = os.path.join(CONF, "woorden.txt")
    if os.path.exists(pad):
        for r in open(pad, encoding="utf-8"):
            r = r.split("#", 1)[0].strip()
            if r:
                woorden.add(unicodedata.normalize("NFC", r))
    return woorden


def lees_regels():
    """regels.txt:  mijd: <regex> => <beter> | <uitleg>     kies: vorm1 / vorm2 [/ ...] | <uitleg>"""
    mijd, kies = [], []
    pad = os.path.join(CONF, "regels.txt")
    if not os.path.exists(pad):
        return mijd, kies
    for n, r in enumerate(open(pad, encoding="utf-8"), 1):
        r = r.rstrip("\n")
        if not r.strip() or r.lstrip().startswith("#"):
            continue
        soort, _, rest = r.partition(":")
        rest, _, uitleg = rest.partition(" | ")
        soort, rest, uitleg = soort.strip(), rest.strip(), uitleg.strip()
        try:
            if soort == "mijd":
                pat, _, beter = rest.partition("=>")
                mijd.append((re.compile(pat.strip()), beter.strip(), uitleg))
            elif soort == "kies":
                vormen = [v.strip() for v in rest.split("/") if v.strip()]
                kies.append(([(v, re.compile(r"(?<!\w)%s(?!\w)" % re.escape(v))) for v in vormen], uitleg))
            else:
                print(f"regels.txt:{n}: onbekende soort '{soort}' (mijd of kies)", file=sys.stderr)
        except re.error as e:
            print(f"regels.txt:{n}: ongeldige regex: {e}", file=sys.stderr)
    return mijd, kies


# ---------------------------------------------------------------- hunspell

class Woordenboek:
    def __init__(self):
        self.ok = shutil.which("hunspell") is not None
        self.cache = {}
        self.suggesties = {}

    def controleer(self, woorden):
        """Vult self.cache[woord] = goed/fout, en suggesties voor de foute."""
        nieuw = sorted({w for w in woorden if w not in self.cache})
        if not nieuw or not self.ok:
            for w in nieuw:
                self.cache[w] = True
            return
        p = subprocess.run(["hunspell", "-d", "nl", "-i", "UTF-8", "-a"], input="\n".join(nieuw) + "\n",
                           capture_output=True, text=True, encoding="utf-8")
        antwoorden = [r for r in p.stdout.split("\n")[1:]]
        # per invoerwoord één blok antwoordregels, gevolgd door een lege regel
        blokken, cur = [], []
        for r in antwoorden:
            if r == "":
                blokken.append(cur)
                cur = []
            else:
                cur.append(r)
        for w, blok in zip(nieuw, blokken):
            fout = [r for r in blok if r[:1] in "&#"]
            self.cache[w] = not fout
            if fout and fout[0].startswith("&"):
                self.suggesties[w] = [s.strip() for s in fout[0].split(":", 1)[1].split(",")][:4]

    def goed(self, w):
        return self.cache.get(w, True)


def zonder_accent(w):
    return "".join(c for c in unicodedata.normalize("NFD", w) if unicodedata.category(c) != "Mn")


# ---------------------------------------------------------------- de controles

def controleer(paden, wb, eigen, mijd, kies):
    meld = []
    teksten = {p: lees(p) for p in paden}

    # alle woorden + plaatsen
    plaatsen = defaultdict(list)       # woord -> [(pad, ln, regel, start, eind)]
    for p, regels in teksten.items():
        for ln, ruw, s in regels:
            for m in WOORD.finditer(s):
                w = m.group(0)
                i = ruw.find(w)
                plaatsen[w].append((p, ln, ruw, i, i + len(w)))

    eigen_l = {w.lower() for w in eigen}

    def eigen_woord(w):
        if w in eigen or w.lower() in eigen_l:
            return True
        # samenstellingen met koppelteken: elk deel apart
        if "-" in w:
            return all(eigen_woord(d) or wb.goed(d) for d in w.split("-") if d)
        return False

    # 1. spelling
    te_toetsen = set()
    for w in plaatsen:
        if not eigen_woord(w):
            te_toetsen.add(w)
            te_toetsen.update(d for d in w.split("-") if d)
            if w.endswith("en"):
                te_toetsen.add(w[:-1])
    wb.controleer(te_toetsen)
    for w, pl in plaatsen.items():
        if eigen_woord(w) or wb.goed(w):
            continue
        if w.endswith("en") and len(w) > 5 and wb.goed(w[:-1]):
            continue        # zelfstandig gebruikt bijvoeglijk naamwoord: de oprechten, de poveren
        if "-" in w and all(wb.goed(d) or eigen_woord(d) for d in w.split("-") if d):
            continue
        sug = wb.suggesties.get(w)
        uitleg = f"'{w}' staat niet in het woordenboek" + (f" (bedoeld: {', '.join(sug)}?)" if sug else "")
        for p, ln, ruw, a, b in pl:
            meld.append(Melding("spelling", p, ln, uitleg, markeer(ruw, a, b), sleutel=w))

    # 2. vaste vertaalkeuzes
    for p, regels in teksten.items():
        for ln, ruw, s in regels:
            for pat, beter, uitleg in mijd:
                for m in pat.finditer(ruw):
                    t = f"'{m.group(0)}'" + (f" → {beter}" if beter else "") + (f" ({uitleg})" if uitleg else "")
                    meld.append(Melding("keuze", p, ln, t, markeer(ruw, m.start(), m.end()), sleutel=pat.pattern))
    for vormen, uitleg in kies:
        tel = {}
        hits = defaultdict(list)
        for v, pat in vormen:
            for p, regels in teksten.items():
                for ln, ruw, s in regels:
                    for m in pat.finditer(ruw):
                        hits[v].append((p, ln, ruw, m.start(), m.end()))
            tel[v] = len(hits[v])
        gebruikt = [v for v in tel if tel[v]]
        if len(gebruikt) < 2:
            continue
        meest = vormen[0][0]   # de eerste vorm in regels.txt is de gekozen vorm
        for v in gebruikt:
            if v == meest:
                continue
            for p, ln, ruw, a, b in hits[v]:
                t = f"'{v}' naast '{meest}' ({tel[meest]}×)" + (f": {uitleg}" if uitleg else "")
                meld.append(Melding("keuze", p, ln, t, markeer(ruw, a, b), sleutel=v))

    # 3. namen met verschillende accenten
    stop = {"een", "voor", "die", "dat", "door", "hij", "ik", "zij", "de", "het", "wel", "al", "nu", "toe",
            "is", "u", "na", "en", "te", "op"}
    groepen = defaultdict(Counter)
    for w, pl in plaatsen.items():
        groepen[zonder_accent(w).lower()][w] += len(pl)
    for sleutel, vormen in groepen.items():
        if sleutel in stop:
            continue
        lager = Counter()
        for v, n in vormen.items():
            lager[v.lower()] += n
        if len(lager) < 2 or not any(zonder_accent(v) != v for v in lager):
            continue
        meest = lager.most_common(1)[0][0]
        overzicht = ", ".join(f"{v} {n}×" for v, n in lager.most_common())
        for v in vormen:
            if v.lower() == meest:
                continue
            for p, ln, ruw, a, b in plaatsen[v]:
                meld.append(Melding("naam", p, ln, f"'{v}' wordt ook anders gespeld ({overzicht})",
                                    markeer(ruw, a, b), sleutel=sleutel))

    # 4. hoofdletters
    goddelijk = re.compile(r"\b(God|Heer|Here|Allerhoogste|Koning|Redder|Verlosser|Vader|Hem|U),?\s+(die)\b")
    for p, regels in teksten.items():
        for ln, ruw, s in regels:
            for m in goddelijk.finditer(ruw):
                meld.append(Melding("hoofdletter", p, ln, f"'{m.group(2)}' na '{m.group(1)}': voor God 'Die'?",
                                    markeer(ruw, m.start(2), m.end(2)), sleutel="die"))
    for p, regels in teksten.items():
        if os.sep + "psalmen" + os.sep not in p:
            continue
        per = defaultdict(lambda: defaultdict(list))
        for ln, ruw, s in regels:
            for m in re.finditer(r"(?<![.!?“‘\"(:])(\s+)(ik|mij|mijn|Ik|Mij|Mijn)\b", ruw):
                if not ruw[:m.start()].strip():
                    continue            # begin van de regel
                per[m.group(2).lower()][m.group(2)].append((ln, ruw, m.start(2), m.end(2)))
        for w, vormen in per.items():
            if len(vormen) < 2:
                continue
            groot, klein = w.capitalize(), w
            meer, minder = (groot, klein) if len(vormen[groot]) >= len(vormen[klein]) else (klein, groot)
            for ln, ruw, a, b in vormen[minder]:
                meld.append(Melding("hoofdletter", p, ln,
                                    f"'{minder}' terwijl deze psalm verder '{meer}' heeft ({len(vormen[meer])}×)",
                                    markeer(ruw, a, b), sleutel=minder))

    # 5. grammatica
    onderwerp = {"Hij", "hij", "Die", "die", "wie", "Wie", "men", "Men", "zij", "Zij"}
    voorwerp = {"Mij", "mij", "U", "u", "Hem", "hem", "hen", "ons", "haar", "zich", "Zich", "Zichzelf"}
    kandidaten = []
    for p, regels in teksten.items():
        for ln, ruw, s in regels:
            ws = [(m.group(0), m.start(), m.end()) for m in WOORD.finditer(ruw)]
            for i, (w, a, b) in enumerate(ws):
                if w.endswith("d") and not w.endswith("dd") and len(w) > 3:
                    vorige = [x[0] for x in ws[max(0, i - 2):i]]
                    if vorige and (vorige[-1] in onderwerp or (len(vorige) == 2 and vorige[0] in onderwerp
                                                                 and vorige[1] in voorwerp)):
                        kandidaten.append((w, w + "t", p, ln, ruw, a, b, f"'{w}' na '{' '.join(vorige)}': '{w}t'?"))
                if w.endswith("dt") and i > 0 and ws[i - 1][0] in ("ik", "Ik"):
                    kandidaten.append((w, w[:-1], p, ln, ruw, a, b, f"'{w}' na 'Ik': '{w[:-1]}'?"))
            for (w1, a1, b1), (w2, a2, b2) in zip(ws, ws[1:]):
                if w1.lower() == w2.lower() and w1.lower() not in ("ons", "u", "haar", "hen", "dat") \
                        and not ruw[b1:a2].strip():
                    meld.append(Melding("grammatica", p, ln, f"dubbel woord '{w1} {w2}'",
                                        markeer(ruw, a1, b2), sleutel="dubbel"))
    wb.controleer({k[1] for k in kandidaten} | {k[0] for k in kandidaten})
    for w, alt, p, ln, ruw, a, b, t in kandidaten:
        if wb.ok and wb.goed(alt) and wb.goed(w):
            meld.append(Melding("grammatica", p, ln, "d/t: " + t, markeer(ruw, a, b), sleutel="dt"))

    # 6. opmaak
    for p, regels in teksten.items():
        open_q = []
        for ln, ruw, s in regels:
            inhoud = ruw.lstrip()
            for m in re.finditer(r"\S(  +)\S", inhoud):
                meld.append(Melding("opmaak", p, ln, "dubbele spatie",
                                    markeer(inhoud, m.start(1), m.end(1)), sleutel="spatie"))
                break
            if ruw != ruw.rstrip():
                meld.append(Melding("opmaak", p, ln, "spatie aan het eind van de regel",
                                    markeer(ruw.rstrip(), len(ruw.rstrip()), len(ruw.rstrip())), sleutel="eind"))
            for m in re.finditer(r"\w(\s+)([,;:.!?])(?!\.)", ruw):
                meld.append(Melding("opmaak", p, ln, f"spatie voor '{m.group(2)}'",
                                    markeer(ruw, m.start(1), m.end(2)), sleutel="leesteken"))
            for c in ruw:
                if c == "“":
                    open_q.append(ln)
                elif c == "”":
                    if open_q:
                        open_q.pop()
                    else:
                        meld.append(Melding("opmaak", p, ln, "sluitend aanhalingsteken ” zonder “", markeer(inhoud, 0, 0),
                                            sleutel="quote"))
        for ln in open_q:
            meld.append(Melding("opmaak", p, ln, "aanhalingsteken “ wordt niet gesloten", "", sleutel="quote"))
        meld.extend(versnummers(p))
    return meld


def versnummers(p):
    """Dubbele of teruglopende versnummers, lege verzen, en (in psalmen) overgeslagen verzen."""
    uit = []
    psalm = os.sep + "psalmen" + os.sep in p
    vorige, vorige_ln = None, None
    leeg_sinds = None
    for ln, regel in enumerate(open(p, encoding="utf-8").read().split("\n"), 1):
        s = regel.strip()
        if re.match(r"^#{1,2}\s", s):
            if leeg_sinds:
                uit.append(Melding("opmaak", p, leeg_sinds[0], f"vers {leeg_sinds[1]} is leeg", "", sleutel="leeg"))
            vorige, leeg_sinds = None, None
            continue
        if s.startswith("#"):
            continue
        for m in re.finditer(r"\[(\d+)\]", s):
            n = int(m.group(1))
            if leeg_sinds:
                uit.append(Melding("opmaak", p, leeg_sinds[0], f"vers {leeg_sinds[1]} is leeg", "", sleutel="leeg"))
            rest = re.sub(r"\[\d+\]", "", s[m.end():]).strip()
            nxt = re.search(r"\[\d+\]", s[m.end():])
            tekst_na = s[m.end(): m.end() + nxt.start()] if nxt else s[m.end():]
            leeg_sinds = (ln, n) if not WOORD.search(tekst_na) else None
            if vorige is not None:
                if n <= vorige:
                    uit.append(Melding("opmaak", p, ln, f"vers {n} na vers {vorige} (regel {vorige_ln})", s[:80],
                                       sleutel="volgorde"))
                elif psalm and n > vorige + 1:
                    ontbreekt = f"{vorige + 1}" if n == vorige + 2 else f"{vorige + 1}–{n - 1}"
                    uit.append(Melding("opmaak", p, ln, f"vers {ontbreekt} ontbreekt", s[:80], sleutel="gat"))
            vorige, vorige_ln = n, ln
            del rest
        if leeg_sinds and WOORD.search(re.sub(r"\[\d+\]|\[\w+\]", "", s)) and not re.search(r"\[\d+\]", s):
            leeg_sinds = None
    if leeg_sinds:
        uit.append(Melding("opmaak", p, leeg_sinds[0], f"vers {leeg_sinds[1]} is leeg", "", sleutel="leeg"))
    return uit


# ---------------------------------------------------------------- rapport

def rapport(meld, gewijzigd, compact=False):
    """Markdown. Gewijzigde bestanden eerst en volledig, daarna de hele vertaling per soort, gegroepeerd."""
    r = []
    per_soort = Counter(m.soort for m in meld)
    namen = dict(SOORTEN)
    r.append("# Taalcontrole van tekst/\n")
    r.append("Dit is een automatische controle. Niet alles is fout: kijk per melding of het klopt. "
             "Een woord dat goed is maar steeds gemeld wordt, zet je in `tools/taalcontrole/woorden.txt`; "
             "vaste vertaalkeuzes staan in `tools/taalcontrole/regels.txt`.\n")
    if not meld:
        r.append("Niets gevonden.\n")
        return "\n".join(r)
    r.append("| Soort | Meldingen |\n|---|---|")
    for s, naam in SOORTEN:
        if per_soort[s]:
            r.append(f"| {naam} | {per_soort[s]} |")
    r.append("")

    if gewijzigd:
        eigen = [m for m in meld if rel(m.bestand) in gewijzigd]
        r.append(f"## In de bestanden van deze commit ({len(eigen)})\n")
        if not eigen:
            r.append("Niets gevonden in " + ", ".join(f"`{g}`" for g in sorted(gewijzigd)) + ".\n")
        for s, naam in SOORTEN:
            ms = sorted((m for m in eigen if m.soort == s), key=lambda m: (m.bestand, m.regel))
            if not ms:
                continue
            r.append(f"### {naam}\n")
            for m in ms:
                ctx = f" — {m.context}" if m.context else ""
                r.append(f"- `{rel(m.bestand)}:{m.regel}` {m.tekst}{ctx}")
            r.append("")

    r.append("## Hele vertaling\n")
    for s, naam in SOORTEN:
        ms = [m for m in meld if m.soort == s]
        if not ms:
            continue
        groep = defaultdict(list)
        for m in ms:
            groep[(m.sleutel, m.tekst)].append(m)
        r.append(f"<details><summary><b>{naam}</b> ({len(ms)})</summary>\n")
        for (_, tekst), lijst in sorted(groep.items(), key=lambda kv: (kv[1][0].bestand, kv[1][0].regel)):
            plekken = ", ".join(f"`{rel(m.bestand)}:{m.regel}`" for m in lijst[:8])
            if len(lijst) > 8:
                plekken += f" en nog {len(lijst) - 8}"
            ctx = "" if compact or len(lijst) > 1 or not lijst[0].context else f" — {lijst[0].context}"
            r.append(f"- {tekst}: {plekken}{ctx}")
        r.append("\n</details>\n")
    return "\n".join(r)


def gh_escape(s):
    return s.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--gewijzigd", nargs="*", default=[], help="bestanden uit deze commit (paden vanaf de repo)")
    ap.add_argument("--github", action="store_true", help="annotaties en job summary voor GitHub Actions")
    ap.add_argument("--uit", help="schrijf het volledige rapport ook naar dit bestand")
    a = ap.parse_args()

    wb = Woordenboek()
    if not wb.ok:
        print("Let op: hunspell niet gevonden, de spellingcontrole wordt overgeslagen "
              "(installeer hunspell en hunspell-nl).", file=sys.stderr)
    mijd, kies = lees_regels()
    meld = controleer(bestanden(), wb, lees_woorden(), mijd, kies)
    gewijzigd = {os.path.normpath(g) for g in a.gewijzigd if g.startswith("tekst/") and g.endswith(".md")}

    tekst = rapport(meld, gewijzigd)
    print(tekst)
    if a.uit:
        open(a.uit, "w", encoding="utf-8").write(tekst + "\n")
    if a.github:
        n = 0
        for m in sorted(meld, key=lambda m: (m.bestand, m.regel)):
            if rel(m.bestand) in gewijzigd and n < 50:
                titel = dict(SOORTEN)[m.soort]
                print(f"::warning file={rel(m.bestand)},line={m.regel},title={titel}::{gh_escape(m.tekst)}")
                n += 1
        summ = os.environ.get("GITHUB_STEP_SUMMARY")
        if summ:
            kort = tekst if len(tekst) < 900_000 else rapport(meld, gewijzigd, compact=True)[:900_000]
            open(summ, "a", encoding="utf-8").write(kort + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
