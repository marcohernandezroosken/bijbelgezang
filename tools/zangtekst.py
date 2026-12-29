"""De gezongen tekst van een meezing-pagina, voor de eenvoudige weergave (voorleesapp) van de leespagina's van het leesrooster (Marco 29 dec. 2026: ochtend en avond met de
teksten die gezongen worden). lees() haalt de tekst uit de gebouwde pagina (docs/psalmen/, oden/, brenton/, en/psalms/), zodat hij
altijd gelijk is aan wat er gezongen wordt: zelfde halfregels, buigingen (†), rubrieken en doxologie."""
import html
import re
from html.parser import HTMLParser

LEEG = {"br", "img", "input", "hr", "meta", "link", "path", "line", "rect", "circle", "ellipse", "use"}
BLOK = {"psalmtitle": "titel", "rubric": "rubriek", "perikoop": "kop"}


class _Lezer(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stapel, self.uit, self.klaar = [], [], False

    def handle_starttag(self, tag, attrs):
        if tag in LEEG:
            return
        cls = (dict(attrs).get("class") or "").split()
        rol = None
        if tag in ("svg", "script", "style"):
            rol = "weg"
        elif tag == "p" and any(c in BLOK for c in cls):
            rol = "blok"
            self.uit.append([next(BLOK[c] for c in cls if c in BLOK), ""])
        elif tag == "div" and "verse" in cls:
            rol = "vers"
            self.uit.append(["glo" if "glo" in cls else "vers", "", []])
        elif self._in("vers") and "half" in cls:
            rol = "half"
            self.uit[-1][2].append([1 if "ind1" in cls else 0, ""])
        elif self._in("vers") and "vnum" in cls:
            rol = "nr"
        elif "sep" in cls or "clef" in cls:
            rol = "weg"
        self.stapel.append((tag, rol))

    def _in(self, rol):
        return any(r == rol for _, r in self.stapel)

    def handle_endtag(self, tag):
        if tag in LEEG:
            return
        while self.stapel:
            t, _ = self.stapel.pop()
            if t == tag:
                break

    def handle_data(self, d):
        if self._in("weg"):
            return
        if self._in("nr"):
            self.uit[-1][1] += d
        elif self._in("half"):
            self.uit[-1][2][-1][1] += d
        elif self._in("blok"):
            self.uit[-1][1] += d


def _schoon(t):
    return re.sub(r"\s+", " ", t.replace("\u200b", "").replace("\u00ad", "").replace("\u2060", "")).strip()


class _Stuk(list):
    ref = None                     # bijbelplaats, zie bijbelplaatsen()


def lees(pad, van=None, tot=None, refs=None):
    """-> [['titel'|'rubriek'|'kop', tekst] of ['vers'|'glo', nummer, [[inspringing, regel], ...]], ...]
    van/tot: alleen die verzen (Psalm 118), met de letterkoppen erboven en de doxologie erachter."""
    s = open(pad, encoding="utf-8").read()
    p = _Lezer()
    p.feed(s[s.index("<main"):s.index("</main>")])
    uit = []
    for n, x in enumerate(p.uit):
        uit.append(_Stuk([x[0], _schoon(x[1])] if len(x) == 2
                         else [x[0], _schoon(x[1]), [[i, _schoon(t)] for i, t in x[2] if _schoon(t)]]))
        uit[-1].ref = refs[n] if refs else None
    uit = [x for x in uit if x[-1]]
    if van:
        keus, los, nr = [], [], 0
        for x in uit:
            if len(x) == 2:
                los.append(x)
                continue
            if x[0] == "glo":
                keus.append(x)
                continue
            if x[1][:1].isdigit():
                nr = int(re.match(r"\d+", x[1]).group())
            if van <= max(nr, 1) <= tot:
                keus += los + [x]
            los = []
        uit = keus
    if not any(x[0] in ("vers", "glo") for x in uit):
        raise SystemExit(f"tools/zangtekst.py: geen gezongen tekst gevonden in {pad}")
    return uit


def is_doxologie(x):
    """De vaste doxologie aan het eind (Openb. 5:13); in Odes uit Openbaring I is het gewoon het laatste vers."""
    return len(x) == 3 and x[0] == "glo" and x[1].endswith(" 5:13")


def bijbelplaatsen(pad, stukken):
    """Per element van de meezing-pagina (opschrift, rubriek, vers; in de volgorde van de pagina) zijn bijbelplaats ('psalmen-3:4'),
    voor de parallelle tekst onder de gezongen verzen (Marco 29 dec. 2026). stukken = [(slug, hoofdstuk, van, tot), ...]"""
    s = open(pad, encoding="utf-8").read()
    p = _Lezer()
    p.feed(s[s.index("<main"):s.index("</main>")])
    uit, i, nr = [], 0, None
    for x in p.uit:
        t = _schoon(x[1])
        if len(x) == 3 and is_doxologie([x[0], t, x[2]]):
            i, nr = None, "openbaring-5:13"
        elif x[0] != "titel" and (m := re.match(r"(?:(?:\d )?[A-Z][a-z]+\. (\d+):)?(\d+)\b", t)):
            h, v = m.group(1), int(m.group(2))
            while h and not (str(stukken[i][1]) == h and stukken[i][2] <= v <= stukken[i][3]):
                i += 1
            while not stukken[i][2] <= v <= stukken[i][3]:
                i += 1
            nr = f"{stukken[i][0]}-{stukken[i][1]}:{v}"
        elif x[0] == "titel" and re.match(r"\d+ ", t):
            nr = f"{stukken[0][0]}-{stukken[0][1]}:{int(t.split()[0])}"
        elif len(x) == 2:                       # opschrift zonder nummer, 'The angels:', 'Pause'
            uit.append(None)
            continue
        elif nr is None:
            nr = f"{stukken[0][0]}-{stukken[0][1]}:{stukken[0][2]}"
        uit.append(nr)
    if stukken[0][0] == "psalmen":               # opschrift dat niet gezongen wordt: vers 1 (en 2)
        eerste = int(next(x for x in uit if x).split(":")[1])
        if eerste > 1 and p.uit[0][0] == "titel":
            uit[0] = f"psalmen-{stukken[0][1]}:1" + (f"-{eerste - 1}" if eerste > 2 else "")
    return uit


def als_kaal(blokken, taal, onder=None):
    """Voor de eenvoudige weergave (voorleesapp): zonder versnummers en zonder * en †.
    onder(ref) -> html onder de regels van die bijbelplaats (het Grieks)."""
    uit = []
    for n, x in enumerate(blokken):
        t = x[1] if len(x) == 2 else "<br>\n".join(html.escape(re.sub(r"\s*[*†]$", "", r), quote=False) for _, r in x[2])
        if len(x) == 2:
            t = "<i>" + html.escape(t, quote=False) + "</i>"
        uit.append(f'<p lang="{taal}">{t}</p>')
        if onder and x.ref and (n + 1 == len(blokken) or blokken[n + 1].ref != x.ref):
            uit.append(onder(x.ref))
    return "\n".join(uit)
