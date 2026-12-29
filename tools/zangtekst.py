"""De gezongen tekst van een meezing-pagina, voor de leespagina's van het leesrooster (Marco 29 dec. 2026: ochtend en avond met de
teksten die gezongen worden). lees() haalt de tekst uit de gebouwde pagina (docs/psalmen/, oden/, brenton/, en/psalms/), zodat hij
altijd gelijk is aan wat er gezongen wordt: zelfde halfregels, buigingen (†), rubrieken en doxologie."""
import html
import re
from html.parser import HTMLParser

LEEG = {"br", "img", "input", "hr", "meta", "link", "path", "line", "rect", "circle", "ellipse", "use"}
BLOK = {"psalmtitle": "titel", "rubric": "rubriek", "perikoop": "kop"}
KLASSE = {"titel": "zt", "rubriek": "zr1", "kop": "zk"}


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


def lees(pad, van=None, tot=None):
    """-> [['titel'|'rubriek'|'kop', tekst] of ['vers'|'glo', nummer, [[inspringing, regel], ...]], ...]
    van/tot: alleen die verzen (Psalm 118), met de letterkoppen erboven en de doxologie erachter."""
    s = open(pad, encoding="utf-8").read()
    p = _Lezer()
    p.feed(s[s.index("<main"):s.index("</main>")])
    uit = []
    for x in p.uit:
        if len(x) == 2:
            uit.append([x[0], _schoon(x[1])])
        else:
            uit.append([x[0], _schoon(x[1]), [[i, _schoon(t)] for i, t in x[2] if _schoon(t)]])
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


def als_html(blokken):
    """Voor de gewone leespagina: halfregels onder elkaar, zoals op de meezing-pagina."""
    esc = lambda t: html.escape(t, quote=False)
    vast = lambda t: re.sub(r"\s+([*†])$", "\u00a0\\1", t)          # het teken niet los op een nieuwe regel
    uit = []
    for x in blokken:
        if len(x) == 2:
            uit.append(f'<p class="{KLASSE[x[0]]}">{esc(x[1])}</p>')
        else:
            regels = "".join(f'<span class="zr{" in" if i else ""}">{vast(esc(t))}</span>' for i, t in x[2])
            nr = f'<span class="zn">{esc(x[1])}</span>' if x[1] else ""
            uit.append(f'<div class="zv{" glo" if x[0] == "glo" else ""}">{nr}{regels}</div>')
    return "\n".join(uit)


def als_kaal(blokken, taal):
    """Voor de eenvoudige weergave (voorleesapp): zonder versnummers en zonder * en †."""
    uit = []
    for x in blokken:
        t = x[1] if len(x) == 2 else "<br>\n".join(html.escape(re.sub(r"\s*[*†]$", "", r), quote=False) for _, r in x[2])
        if len(x) == 2:
            t = "<i>" + html.escape(t, quote=False) + "</i>"
        uit.append(f'<p lang="{taal}">{t}</p>')
    return "\n".join(uit)
