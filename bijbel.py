#!/usr/bin/env python3
"""De Bijbel-pagina: gewone (niet gezongen) bijbelteksten met een hoofdstukbrowser.

  bronnen/bijbel/<slug>-<hoofdstuk>.txt  ->  docs/bijbel/<slug>-<hoofdstuk>.html
  overzicht van boeken en hoofdstukken   ->  docs/bijbel/index.html

Bronformaat (zie bronnen/bijbel/jakobus-1.txt, spreuken-1.txt):
  boek: Jakobus            boeknaam zoals in BOOKS hieronder
  hoofdstuk: 1             psalmen LXX-genummerd: `hoofdstuk: 116 (117)`
  bron: ...                (optioneel, niet getoond)
  <lege regel>
  tekst:  elke bronregel = een weergaveregel; lege regel = nieuwe alinea;
          een regel die met een tab/spaties begint springt in (poëzie).
  [12]       versnummer (overal in een regel)
  *woorden*  cursief (toegevoegde woorden)
  {woorden}  citaat uit het OT (kleinkapitaal)
  [^tekst]   voetnoot        [@tekst]  kruisverwijzing (ook als voetnoot)

Daarnaast komt elke gezongen psalm (bronnen/psalm<N>.txt) als leestekst in de browser
(from_psalter: zonder pointering en doxologie, met een link 'Zing mee').
Gebruikt door build.py; tools/tex2bijbel.py maakt bronnen uit de LaTeX van de gebruiker.
"""
import glob
import html
import os
import re
import unicodedata

import psalmpoint as pp

# (naam, slug, aantal hoofdstukken) in canonieke volgorde; psalmen in LXX-telling (151)
OT = [
    ("Genesis", "genesis", 50), ("Exodus", "exodus", 40), ("Leviticus", "leviticus", 27),
    ("Numeri", "numeri", 36), ("Deuteronomium", "deuteronomium", 34), ("Jozua", "jozua", 24),
    ("Richteren", "richteren", 21), ("Ruth", "ruth", 4), ("1 Koninkrijken", "1-samuel", 31),
    ("2 Koninkrijken", "2-samuel", 24), ("3 Koninkrijken", "1-koningen", 22), ("4 Koninkrijken", "2-koningen", 25),
    ("1 Aanvullingen", "1-kronieken", 29), ("2 Aanvullingen", "2-kronieken", 36), ("Ezra", "ezra", 10),
    ("Nehemia", "nehemia", 13), ("Esther", "esther", 10), ("Job", "job", 42),
    ("Psalmen", "psalmen", 151), ("Gezegdes", "spreuken", 31), ("Prediker", "prediker", 12),
    ("Hooglied", "hooglied", 8), ("Jesaja", "jesaja", 66), ("Jeremia", "jeremia", 52),
    ("Klaagliederen", "klaagliederen", 5), ("Ezechiël", "ezechiel", 48), ("Daniël", "daniel", 12),
    ("Hosea", "hosea", 14), ("Joël", "joel", 3), ("Amos", "amos", 9), ("Obadja", "obadja", 1),
    ("Jona", "jona", 4), ("Micha", "micha", 7), ("Nahum", "nahum", 3), ("Habakuk", "habakuk", 3),
    ("Sefanja", "sefanja", 3), ("Haggaï", "haggai", 2), ("Zacharia", "zacharia", 14),
    ("Maleachi", "maleachi", 4),
    # Griekse delen van 1 Enoch (Marco 16 dec. 2026): alleen hoofdstukken met Grieks hebben een bron
    ("Enóch", "enoch", 107),
]
NT = [
    ("Matthaíos", "matteus", 28), ("Márkos", "marcus", 16), ("Lóukas", "lucas", 24),
    ("Ioánnes", "johannes", 21), ("Handelingen", "handelingen", 28), ("Romeinen", "romeinen", 16),
    ("1 Korintiërs", "1-korintiers", 16), ("2 Korintiërs", "2-korintiers", 13),
    ("Galaten", "galaten", 6), ("Efeziërs", "efeziers", 6), ("Filippenzen", "filippenzen", 4),
    ("Kolossenzen", "kolossenzen", 4), ("1 Tessalonicenzen", "1-tessalonicenzen", 5),
    ("2 Tessalonicenzen", "2-tessalonicenzen", 3), ("1 Timótheos", "1-timoteus", 6),
    ("2 Timótheos", "2-timoteus", 4), ("Títos", "titus", 3), ("Filémon", "filemon", 1),
    ("Hebreeën", "hebreeen", 13), ("Iákobos", "jakobus", 5), ("1 Pétros", "1-petrus", 5),
    ("2 Pétros", "2-petrus", 3), ("1 Ioánnes", "1-johannes", 5), ("2 Ioánnes", "2-johannes", 1),
    ("3 Ioánnes", "3-johannes", 1), ("Ióudas", "judas", 1), ("Openbaring", "openbaring", 22),
]
BOOKS = OT + NT
# hoofdstukken die nog niet helemaal vertaald zijn: alleen daar staat "verzen 1–8" onder de titel
# (ook als de bron `onvolledig: ja` heeft, of als er verzen ontbreken)
ONVOLLEDIG = {"spreuken": {1}, "matteus": {6}, "johannes": {6}, "1-korintiers": {11},
              "numeri": {6}, "jakobus": {4}, "psalmen": {17, 118}}
BY_SLUG = {s: (n, s, c) for n, s, c in BOOKS}
BY_NAME = {n: (n, s, c) for n, s, c in BOOKS}
ORDER = {s: i for i, (_, s, _) in enumerate(BOOKS)}


def parse(path):
    meta, body = {}, []
    with open(path, encoding="utf-8") as f:
        lines = f.read().split("\n")
    i = 0
    while i < len(lines) and lines[i].strip():
        k, _, v = lines[i].partition(":")
        meta[k.strip().lower()] = v.strip()
        i += 1
    return parse_body(meta, lines[i + 1:], path)


# Griekse boeknamen (keuze Marco 7 dec. 2026; zonder klemtoontekens en met J sinds 25 dec.); de oude namen werken nog in 'boek:' en 'heading:'.
# De slugs (URL's) blijven dezelfde.
ALIAS = {
         "Mattheüs": "Matthaíos", "Matteüs": "Matthaíos", "Matthaios": "Matthaíos",
         "Markus": "Márkos", "Marcus": "Márkos", "Markos": "Márkos",
         "Lukas": "Lóukas", "Lucas": "Lóukas", "Loukas": "Lóukas",
         "Johannes": "Ioánnes", "Joannes": "Ioánnes", "Ioannes": "Ioánnes",
         "Jakobus": "Iákobos", "Jacobus": "Iákobos", "Jakobos": "Iákobos", "Iakobos": "Iákobos",
         "Petrus": "Pétros", "Petros": "Pétros",
         "Judas": "Ióudas", "Joudas": "Ióudas", "Ioudas": "Ióudas",
         "Timotheüs": "Timótheos", "Timoteüs": "Timótheos", "Timotheos": "Timótheos",
         "Titus": "Títos", "Titos": "Títos",
         "Filemon": "Filémon",
         "Enoch": "Enóch", "Henoch": "Enóch",
         "1 Korinthiërs": "1 Korintiërs", "2 Korinthiërs": "2 Korintiërs",
         "1 Thessalonicenzen": "1 Tessalonicenzen", "2 Thessalonicenzen": "2 Tessalonicenzen",
         "1 Samuël": "1 Koninkrijken", "2 Samuël": "2 Koninkrijken", "1 Koningen": "3 Koninkrijken", "2 Koningen": "4 Koninkrijken",
         "1 Kronieken": "1 Aanvullingen", "2 Kronieken": "2 Aanvullingen",
         "Spreuken": "Gezegdes",   # Marco 29 dec. 2026 (Παροιμίαι)
         "1 Chronicles": "1 Supplements", "2 Chronicles": "2 Supplements",   # alleen voor het Engelse zoekveld
         }
for _k, _v in list(ALIAS.items()):
    for _n in "123":
        if _v in ("Ioánnes", "Pétros", "Timótheos"):
            ALIAS[f"{_n} {_k}"] = f"{_n} {_v}"


def zoeknaam(name):
    """Zoektekst van een boek: de naam zonder accenten, plus de oude Nederlandse namen
    (Johannes vindt Ioánnes)."""
    namen = [name] + [k for k, v in ALIAS.items() if v == name]
    kaal = lambda t: "".join(c for c in unicodedata.normalize("NFD", t) if not unicodedata.combining(c))
    return " | ".join(dict.fromkeys(kaal(n).lower() for n in namen))


def from_psalter(path):
    """bronnen/psalm<N>.txt (meezing-bron) -> gewone leestekst."""
    return from_song(path, "Psalmen", None, "../psalmen/" + os.path.basename(path)[:-4] + ".html", None)


def from_ode(path, slug, name):
    """bronnen/<ode>.txt -> leestekst op de bijbelplaats uit 'heading:' (bv. Lukas 1:46–55)."""
    head = {}
    for line in open(path, encoding="utf-8"):
        if not line.strip():
            break
        k, _, v = line.partition(":")
        head[k.strip().lower()] = v.strip()
    m = re.match(r"^(.*?)\s+(\d+):\d+", head.get("heading", ""))
    if not m:
        raise SystemExit(f"{path}: geen bijbelplaats in 'heading:' (bv. Lukas 1:46–55)")
    book = ALIAS.get(m.group(1), m.group(1))
    ch = from_song(path, book, m.group(2), f"../oden/{slug}.html", name)
    ch["partial"] = True                       # een ode is een stuk van het hoofdstuk
    return ch


def from_song(path, book, chapter, sung_href, sung_label):
    """Meezing-bron -> gewone leestekst: pointering (| = ||) en pauzetekens (* †) weg,
    opschrift en rubrieken cursief, zonder de doxologie. Zo is er één bron voor beide."""
    meta, body, head, in_doxo = {"boek": book}, [], True, False
    if chapter:
        meta["hoofdstuk"] = chapter
    for line in open(path, encoding="utf-8").read().split("\n"):
        if head:
            if not line.strip():
                head = False
                continue
            k, _, v = line.partition(":")
            k, v = k.strip().lower(), v.strip()
            if k == "chapter" and v:
                meta["hoofdstuk"] = v
            elif k == "psalmtitle" and v:
                body += [f"*{v}*", ""]
            continue
        if line.lstrip().startswith("#"):
            continue
        if re.match(r"^\s*(?:[1-3]\s?)?[A-Za-z]{1,6}\.\s?\d+[:,]\d+", line):   # Op. 5:13
            in_doxo = True
            continue
        m = re.match(r"^\s*(\d+)\.?\s+(.*)$", line)
        if m:
            in_doxo = False
            line = f"[{m.group(1)}] {m.group(2)}"
        elif in_doxo:
            continue
        elif line.lstrip().startswith("~"):
            body += ["", f"*{line.strip()[1:].strip()}*", ""]
            continue
        line = line.replace("|", "").replace("=", "").replace("°", "").replace("|^", "").replace("/", "")
        line = re.sub(r"\s*[*†]\s*", " ", line).rstrip()
        if line and line[0] in " \t" and not line.startswith("["):
            line = "\t" + line.strip()
        body.append(line)
    ch = parse_body(meta, body, path)
    ch["parts"][0]["sung"] = (sung_href, sung_label)
    return ch


def parse_body(meta, body, path):
    book = BY_NAME.get(ALIAS.get(meta.get("boek", ""), meta.get("boek", "")))
    if not book:
        raise SystemExit(f"{path}: onbekend boek {meta.get('boek')!r} (zie BOOKS in bijbel.py)")
    label = meta.get("hoofdstuk", "")
    num = int(re.match(r"\d+", label).group(0))
    paras, cur = [], []
    for ln in body:
        if not ln.strip():
            if cur:
                paras.append(cur)
                cur = []
            continue
        cur.append((bool(re.match(r"[ \t]", ln)), ln.strip()))
    if cur:
        paras.append(cur)
    verses = [int(v) for v in re.findall(r"\[(\d+)\]", "\n".join(body))]
    vs = sorted(set(verses))
    partial = (meta.get("onvolledig", "").lower() in ("ja", "1", "true")
               or num in ONVOLLEDIG.get(book[1], ())
               or (vs and vs[-1] - vs[0] + 1 != len(vs)))
    return {"book": book, "num": num, "label": label, "verses": verses, "path": path,
            "partial": partial, "parts": [{"paras": paras, "sung": None, "first": vs[0] if vs else 0}]}


def merge(chs):
    """Meerdere bronnen voor één hoofdstuk (bv. Lucas 1: Mariám en Zacharías) -> één pagina.
    Hetzelfde vers in twee bronnen is een fout: elke tekst heeft precies één bron."""
    groups = {}
    for c in chs:
        groups.setdefault((c["book"][1], c["num"]), []).append(c)
    out = []
    for group in groups.values():
        if len(group) == 1:
            out.append(group[0])
            continue
        seen = {}
        for c in group:
            for v in set(c["verses"]):
                if v in seen:
                    raise SystemExit(f"{c['book'][0]} {c['num']}:{v} staat in twee bronnen: "
                                     f"{seen[v]} en {c['path']} (houd één bron per tekst)")
                seen[v] = c["path"]
        group.sort(key=lambda c: c["parts"][0]["first"])
        m = dict(group[0])
        m["parts"] = [p for c in group for p in c["parts"]]
        m["verses"] = sorted(seen)
        vs = m["verses"]
        m["partial"] = any(c["partial"] for c in group) or vs[-1] - vs[0] + 1 != len(vs)
        m["path"] = ", ".join(c["path"] for c in group)
        out.append(m)
    return out


def verse_range(verses):
    """[1,2,3,5,6] -> '1–3, 5–6'"""
    out, start, prev = [], None, None
    for v in sorted(set(verses)):
        if start is None:
            start = prev = v
        elif v == prev + 1:
            prev = v
        else:
            out.append((start, prev))
            start = prev = v
    if start is not None:
        out.append((start, prev))
    return ", ".join(f"{a}" if a == b else f"{a}–{b}" for a, b in out)


def inline(text, notes):
    """Markeringen -> HTML; voetnoten worden aan notes toegevoegd."""
    out, i = [], 0
    while i < len(text):
        if text.startswith("[^", i) or text.startswith("[@", i):
            depth, j = 0, i
            while j < len(text):
                if text[j] == "[":
                    depth += 1
                elif text[j] == "]":
                    depth -= 1
                    if depth == 0:
                        break
                j += 1
            kind = "ref" if text[i + 1] == "@" else "note"
            notes.append((kind, inline(text[i + 2:j].strip(), [])))
            n = len(notes)
            out.append(f'<sup class="fn" id="fnr{n}"><a href="#fn{n}">{n}</a></sup>')
            i = j + 1
            continue
        m = re.match(r"\[(\d+)\]\s*", text[i:])
        if m:
            v = m.group(1)
            out.append(f'<sup class="v" id="v{v}">{v}</sup>')
            i += len(m.group(0))
            continue
        out.append(text[i])
        i += 1
    s = "".join(out)
    # escape the text parts (not our tags): do it on the pieces outside <...>
    parts = re.split(r"(<[^>]+>)", s)
    s = "".join(p if p.startswith("<") else html.escape(p, quote=False) for p in parts)
    s = re.sub(r"\*([^*]+)\*", r"<i>\1</i>", s)
    s = re.sub(r"\{([^{}]+)\}", r'<span class="cit">\1</span>', s)
    return s


CSS = """
:root{--ink:#26231f;--paper:#fefefb;--accent:#8c2b1f;--line:#e4ddcf;--mute:#6b645a}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;text-size-adjust:100%}
body{margin:0;background:var(--paper);color:var(--ink);
 font-family:"Crimson Text","Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif;
 font-size:clamp(16px,1.3vw+11px,20px);line-height:1.6}
@media (orientation:landscape) and (max-height:500px){body{font-size:clamp(15px,1vw + 8px,17px)}}
.wrap{max-width:40em;margin:0 auto;padding:2.4em max(1em,env(safe-area-inset-left)) 4em}
.wide{max-width:52em}
header.site{text-align:center;margin:0 0 1.8em;line-height:1.5}
header.site h1{font-size:2.1em;margin:0;color:var(--accent);letter-spacing:.04em}
.toplink{text-align:center;margin:.45em 0 0;font-size:.95em}
.toplink a{color:var(--accent);text-decoration:underline;text-underline-offset:.15em}
.toplink a:hover{opacity:.7}
h2{font-size:1.25em;letter-spacing:.06em;text-transform:uppercase;color:var(--accent);
 border-bottom:1px solid var(--line);padding-bottom:.3em;margin:2em 0 .9em}
.pnav{display:flex;justify-content:space-between;align-items:center;gap:.6em;margin:0 0 1.2em;font-size:.9em}
.pnav.bottom{margin:2.4em 0 0}
.pnav a{color:var(--accent);text-decoration:none;border:1px solid var(--accent);border-radius:999px;
 padding:.3em 1em;white-space:nowrap}
.pnav a:hover{background:var(--accent);color:#fff}
.pnav a.home{border-color:transparent}
.pnav a.home:hover{background:transparent;color:var(--accent);text-decoration:underline}
.pnav .prev,.pnav .next{min-width:2.7em;box-sizing:border-box;text-align:center;font-size:1.3em;line-height:1.2;padding:.1em .7em}
.pnav.stack{flex-wrap:wrap;row-gap:.5em}
.pnav.stack .home{order:-1;flex-basis:100%;text-align:center}
.book{border:1px solid var(--line);border-radius:10px;background:#fff;margin:0 0 .7em}
.book summary{cursor:pointer;padding:.6em .9em;display:flex;align-items:baseline;gap:.6em;list-style:none}
.book summary::-webkit-details-marker{display:none}
.book summary::before{content:"›";color:var(--accent);display:inline-block;transition:transform .15s;width:.6em}
.book[open] summary::before{transform:rotate(90deg)}
.book .t{font-weight:700}
.book .cnt{color:var(--mute);font-size:.85em;margin-left:auto}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(2.5em,1fr));gap:.35em;padding:0 .9em .9em}
.cell{display:flex;align-items:center;justify-content:center;height:2.3em;
 border:1px solid var(--line);border-radius:7px;font-size:.92em;text-decoration:none;
 color:var(--ink);background:#fff;transition:background .15s,color .15s,border-color .15s}
a.cell{border-color:var(--accent);color:var(--accent);font-weight:700}
a.cell:hover,.cell.cur{background:var(--accent);color:#fff;border-color:var(--accent)}
.cell.off{color:#c3bcae;background:#faf8f2}
.filter{display:flex;justify-content:center;margin:0 0 1.2em}
.filter input{font:inherit;font-size:.95em;padding:.4em .9em;border:1px solid var(--line);
 border-radius:999px;width:min(22em,100%);background:#fff}
.filter input:focus{outline:none;border-color:var(--accent)}
.empty{color:var(--mute);font-style:italic;text-align:center}
.legend{color:var(--mute);font-size:.85em;text-align:center;margin:-.6em 0 1.4em}
.strip{display:flex;flex-wrap:wrap;gap:.3em;justify-content:center;margin:0 0 1.6em}
.strip .cell{width:2.3em;height:2.1em;font-size:.8em}
h1.ch{text-align:center;color:var(--accent);font-size:1.9em;margin:.2em 0 .1em;letter-spacing:.03em}
.range{text-align:center;color:var(--mute);font-style:italic;margin:0 0 1.6em}
.text p{margin:0 0 .9em}
.text p.poem{margin:0 0 1em}
.text .ln{display:block}
.text .ln.in{padding-left:1.6em}
.text p.poem .ln{padding-left:1.6em;text-indent:-1.6em}
.text p.poem .ln.in{padding-left:3.2em}
sup.v{color:var(--accent);font-size:.62em;font-weight:700;margin:0 .2em 0 .1em;
 font-family:system-ui,-apple-system,"Segoe UI",sans-serif;scroll-margin-top:2em}
sup.fn a{color:var(--accent);text-decoration:none;font-size:.7em;padding:0 .1em}
.cit{font-variant:small-caps;letter-spacing:.02em}
.sing{text-align:center;margin:-.8em 0 1.4em}
.sing a{color:var(--accent);text-decoration:underline;text-underline-offset:3px}
.parallel{margin:-.9em 0 1.2em;font-size:.9em}
.listen{text-align:center;margin:-.6em 0 1.6em}
.listen audio{width:min(26em,100%)}
.listen .auto{display:flex;justify-content:center;align-items:center;gap:.3em;font-size:.8em;color:#6f675b;margin:.4em 0 0;cursor:pointer}
.listen .cred{color:#9a9284;font-size:.72em;margin:.2em 0 0}
.gap{text-align:center;color:#b9b1a2;margin:0 0 .9em}
.notes{border-top:1px solid var(--line);margin-top:2.2em;padding-top:.8em;font-size:.85em;color:#4a453e}
.notes ol{padding-left:1.6em;margin:0}
.notes li{margin:.25em 0}
.notes .kind{color:var(--mute);font-style:italic}
.notes a.back{color:var(--accent);text-decoration:none;margin-left:.3em}
.site-foot{margin-top:3em;text-align:center;color:#9a9284;font-size:.8em;line-height:1.5}
.site-foot p{margin:.3em 0}
.site-foot a{color:inherit;text-decoration:underline;text-underline-offset:2px}
.site-foot a:hover{color:var(--accent)}
"""


def page(title, body, wide=False):
    return f"""<!DOCTYPE html>
<html lang="nl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{html.escape(title)}</title>
{pp.THEMA_HEAD}
<style>{CSS}{pp.THEMA_CSS}</style>
</head>
<body>
<div class="wrap{' wide' if wide else ''}">
{body}
{pp.PNAV_JS}
{pp.site_footer()}
</div>
{READ_JS if 'class="listen"' in body else ""}
</body>
</html>
"""


def href(ch):
    return f"{ch['book'][1]}-{ch['num']}.html"


def title(ch):
    name = ch["book"][0]
    if ch["book"][1] == "psalmen":
        return f"Psalm {ch['label']}"
    return f"{name} {ch['label']}"


def audio_html(ch):
    if not AUDIO["dir"] or not os.path.exists(os.path.join(AUDIO["dir"], audio_name(ch))):
        return ""
    cred = f'<p class="cred">{html.escape(AUDIO["credit"])}</p>' if AUDIO["credit"] else ""
    auto = ('<label class="auto" title="Na het einde automatisch verder met het volgende hoofdstuk">'
            '<input id="readAuto" type="checkbox"> Autoplay</label>')
    return (f'<div class="listen"><audio controls preload="none" src="audio/{audio_name(ch)}">'
            f'</audio>{auto}{cred}</div>')


# Autoplay: aan het eind van de mp3 wordt het volgende hoofdstuk (.pnav a.next) met fetch op
# dezelfde pagina geladen en gestart, zoals op de meezing-pagina's; een echte paginawissel zou
# het afspelen laten blokkeren (autoplay-beleid). Keuze bewaard als bg_read_autoplay.
READ_JS = """<script>(function(){var K='bg_read_autoplay';
function run(root){root.querySelectorAll('script').forEach(function(o){var s=document.createElement('script');
s.textContent=o.textContent;o.replaceWith(s);});}
function wire(){var a=document.querySelector('.listen audio'),cb=document.getElementById('readAuto');if(!a||!cb)return;
try{cb.checked=localStorage.getItem(K)==='1';}catch(e){}
cb.addEventListener('change',function(){try{localStorage.setItem(K,cb.checked?'1':'0');}catch(e){}});
a.addEventListener('ended',function(){if(!cb.checked)return;var n=document.querySelector('.pnav a.next');if(!n)return;
var url=n.href;fetch(url).then(function(r){return r.text();}).then(function(t){
var d=new DOMParser().parseFromString(t,'text/html'),w=document.querySelector('.wrap'),nw=d.querySelector('.wrap');
if(!nw||!nw.querySelector('.listen audio')){location.href=url;return;}
w.innerHTML=nw.innerHTML;document.title=d.title;history.pushState({},'',url);window.scrollTo(0,0);run(w);wire();
var b=document.querySelector('.listen audio');b.play().catch(function(){});}).catch(function(){location.href=url;});});}
wire();addEventListener('popstate',function(){location.reload();});})();</script>"""


def render_chapter(ch, all_chs, prev, nxt):
    notes = []
    blocks = []
    last_v = None
    prev_end = None
    for part in ch["parts"]:
        if prev_end is not None and part["first"] > prev_end + 1:
            blocks.append('<p class="gap">…</p>')
        last_v = None                          # binnen een bron telt de eigen volgorde
        if part["sung"]:
            h, lab = part["sung"]
            lab = ": " + html.escape(lab) if lab else ""
            blocks.append(f'<p class="sing"><a href="{h}">Zing mee{lab}</a></p>')
        for para in part["paras"]:
            text = " ".join(t for _, t in para)
            first = re.search(r"\[(\d+)\]", text)
            if first and last_v is not None and int(first.group(1)) > last_v + 1:
                blocks.append('<p class="gap">…</p>')
            vs = [int(v) for v in re.findall(r"\[(\d+)\]", text)]
            if vs:
                last_v = prev_end = vs[-1]
            poem = any(ind for ind, _ in para) or len(para) > 1
            lines = "".join(f'<span class="ln{" in" if ind else ""}">{inline(t, notes)}</span>'
                            for ind, t in para)
            blocks.append(f'<p class="{"poem" if poem else ""}">{lines}</p>')
    mine = sorted((c for c in all_chs if c["book"] == ch["book"]), key=lambda c: c["num"])
    have = {c["num"]: c for c in mine}
    strip = []
    for n in range(1, ch["book"][2] + 1):
        if n == ch["num"]:
            strip.append(f'<span class="cell cur">{n}</span>')
        elif n in have:
            strip.append(f'<a class="cell" href="{href(have[n])}">{n}</a>')
    strip_html = ""
    if len(mine) > 1:
        strip_html = '<nav class="strip">' + "".join(strip) + "</nav>"

    def nav(cls=""):
        # alleen een pijl (Marco 8 dec.); de naam staat in title/aria-label
        p = (f'<a class="prev" href="{href(prev)}" title="{html.escape(title(prev))}" '
             f'aria-label="Vorige: {html.escape(title(prev))}">‹</a>') if prev else '<span class="prev"></span>'
        n = (f'<a class="next" href="{href(nxt)}" title="{html.escape(title(nxt))}" '
             f'aria-label="Volgende: {html.escape(title(nxt))}">›</a>') if nxt else '<span class="next"></span>'
        return f'<nav class="pnav {cls}">{p}<a class="home" href="index.html#{ch["book"][1]}">Voorleesbijbel</a>{n}</nav>'

    notes_html = ""
    if notes:
        items = "".join(
            f'<li id="fn{k}">{t}'
            f'<a class="back" href="#fnr{k}" aria-label="terug">↩</a></li>'
            for k, (kind, t) in enumerate(notes, 1))
        notes_html = f'<section class="notes"><ol>{items}</ol></section>'
    body = (nav() + f'<h1 class="ch">{html.escape(title(ch))}</h1>'
            + (f'<p class="range">{"vers" if len(set(ch["verses"])) == 1 else "verzen"} {verse_range(ch["verses"])}</p>'
               if ch["partial"] else "")
            + strip_html
            + (f'<p class="toplink parallel"><a href="../lezer/{ch["book"][1]}-{ch["num"]}.html">'
               'Lees naast het Grieks en Engels</a></p>')
            + audio_html(ch)
            + '<article class="text">' + "".join(blocks) + "</article>"
            + notes_html + nav("bottom"))
    return page(f"{title(ch)} — Septuaginta Voorleesbijbel", body)


def render_index(chs):
    by_book = {}
    for c in chs:
        by_book.setdefault(c["book"][1], {})[c["num"]] = c
    sections = []
    for label, books in (("Oude Testament", OT), ("Nieuwe Testament", NT)):
        items = []
        for name, slug, count in books:
            if slug not in by_book:
                continue
            have = by_book[slug]
            cells = []
            for n in range(1, count + 1):
                if n in have:
                    c = have[n]
                    tip = f'{title(c)}: {"vers" if len(set(c["verses"])) == 1 else "verzen"} {verse_range(c["verses"])}'
                    cells.append(f'<a class="cell" href="{href(c)}" title="{html.escape(tip)}">{n}</a>')
                else:
                    cells.append(f'<span class="cell off">{n}</span>')
            cnt = f'{len(have)} van {count} hoofdstuk{"" if count == 1 else "ken"}'
            items.append(f'<details class="book" id="{slug}" open data-name="{html.escape(zoeknaam(name))}">'
                         f'<summary><span class="t">{html.escape(name)}</span><span class="cnt">{cnt}</span></summary>'
                         f'<div class="grid">{"".join(cells)}</div></details>')
        if items:
            sections.append(f'<h2>{label}</h2>' + "".join(items))
    body = f"""<header class="site"><h1>Septuaginta Voorleesbijbel</h1><p class="toplink">Zie ook: <a href="../index.html">Bijbelse gezangen</a></p></header>
<div class="filter"><input id="q" type="search" placeholder="Zoek een boek…" aria-label="Zoek een boek"></div>
{"".join(sections)}
<p class="empty" id="none" hidden>—</p>
<script>
(function(){{var q=document.getElementById('q'),none=document.getElementById('none');
q.addEventListener('input',function(){{var v=q.value.trim().toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g,''),n=0;
document.querySelectorAll('.book').forEach(function(b){{var hit=!v||b.dataset.name.indexOf(v)>=0;
b.hidden=!hit;if(hit)n++;}});
document.querySelectorAll('h2').forEach(function(h){{var e=h.nextElementSibling,any=false;
while(e&&e.classList.contains('book')){{if(!e.hidden)any=true;e=e.nextElementSibling;}}h.hidden=!any;}});
none.hidden=n>0;}});}})();
</script>"""
    return page("Septuaginta Voorleesbijbel", body, wide=True)


def load_chapters(src_dir, odes=()):
    """Alle hoofdstukken: bronnen/bijbel/*.txt + gezongen psalmen + odes, samengevoegd."""
    chs = [parse(p) for p in glob.glob(os.path.join(src_dir, "*.txt"))]
    psalter = os.path.join(os.path.dirname(src_dir), "")
    chs += [from_psalter(p) for p in glob.glob(os.path.join(psalter, "psalm[0-9]*.txt"))]
    chs += [from_ode(p, slug, name) for p, slug, name in odes if os.path.exists(p)]
    chs = merge(chs)
    chs.sort(key=lambda c: (ORDER[c["book"][1]], c["num"]))
    return chs


def plain_text(ch):
    """De leestekst om voor te lezen: zonder versnummers, voetnoten en opmaaktekens."""
    out = [title(ch) + "."]
    for part in ch["parts"]:
        for para in part["paras"]:
            t = " ".join(x for _, x in para)
            t = re.sub(r"\[[\^@][^\[\]]*(?:\[[^\]]*\][^\[\]]*)*\]", "", t)   # voetnoten
            t = re.sub(r"\[\d+\]\s*", "", t).replace("*", "").replace("{", "").replace("}", "")
            out.append(re.sub(r"\s+", " ", t).strip())
    return "\n\n".join(x for x in out if x)


def audio_name(ch):
    return href(ch)[:-5] + ".mp3"


AUDIO = {"dir": None, "credit": ""}


def build(src_dir, out_dir, odes=()):
    """Bouw docs/bijbel/. odes = [(pad, slug, naam)] uit build.ODES. Geeft het aantal
    hoofdstukken terug. Voorgelezen mp3's (tools/voorlezen.py) staan in docs/bijbel/audio/."""
    chs = load_chapters(src_dir, odes)
    AUDIO["dir"] = os.path.join(out_dir, "audio")
    cred = os.path.join(AUDIO["dir"], "STEM.txt")
    AUDIO["credit"] = open(cred, encoding="utf-8").read().strip() if os.path.exists(cred) else ""
    os.makedirs(out_dir, exist_ok=True)
    for old in glob.glob(os.path.join(out_dir, "*.html")):
        os.remove(old)
    for k, c in enumerate(chs):
        prev = chs[k - 1] if k else None
        nxt = chs[k + 1] if k + 1 < len(chs) else None
        with open(os.path.join(out_dir, href(c)), "w", encoding="utf-8") as f:
            f.write(render_chapter(c, chs, prev, nxt))
        print("gezet:", "bijbel/" + href(c))
    with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(render_index(chs))
    print("gezet: bijbel/index.html")
    return len(chs)
