#!/usr/bin/env python3
"""Griekse lezer: de Septuaginta en het Nieuwe Testament in het Grieks -> docs/lezer/ (aangeroepen door build.py).

Bron: bronnen/grieks/lxx/<slug>.txt (Grieks van Brentons uitgave, 1851, publiek domein) en
bronnen/grieks/nt/<slug>.txt (Nestle 1904 met lemma's, CC0); gemaakt door tools/grieks_bron.py.

Woorden die een ingang in de concordantie hebben (concordantie/<naam>.md) worden een link naar die ingang:
  NT : op lemma (het `lemma:` uit de kop van de .md);
  LXX: op woordvorm (zonder accenten): elke vetgedrukte Griekse vorm uit de .md telt mee.
Zo komt een nieuwe ingang in de concordantie vanzelf in de lezer terecht.
"""
import glob
import html
import os
import re
import unicodedata

import bijbel
import psalmpoint as pp

HERE = os.path.dirname(os.path.abspath(__file__))

LXX = [('Genesis', 'genesis'), ('Exodus', 'exodus'), ('Leviticus', 'leviticus'), ('Numeri', 'numeri'),
       ('Deuteronomium', 'deuteronomium'), ('Jozua', 'jozua'), ('Richteren', 'richteren'), ('Ruth', 'ruth'),
       ('1 Samuël (1 Koninkrijken)', '1-samuel'), ('2 Samuël (2 Koninkrijken)', '2-samuel'),
       ('1 Koningen (3 Koninkrijken)', '1-koningen'), ('2 Koningen (4 Koninkrijken)', '2-koningen'),
       ('1 Kronieken', '1-kronieken'), ('2 Kronieken', '2-kronieken'), ('1 Esdras', '1-esdras'),
       ('2 Esdras (Ezra en Nehemia)', '2-esdras'), ('Esther', 'esther'), ('Judit', 'judit'), ('Tobit', 'tobit'),
       ('1 Makkabeeën', '1-makkabeeen'), ('2 Makkabeeën', '2-makkabeeen'), ('3 Makkabeeën', '3-makkabeeen'),
       ('4 Makkabeeën', '4-makkabeeen'), ('Psalmen', 'psalmen'), ('Gebed van Manasse', 'gebed-van-manasse'),
       ('Spreuken', 'spreuken'), ('Prediker', 'prediker'), ('Hooglied', 'hooglied'), ('Job', 'job'),
       ('Wijsheid', 'wijsheid'), ('Sirach', 'sirach'), ('Hosea', 'hosea'), ('Amos', 'amos'), ('Micha', 'micha'),
       ('Joël', 'joel'), ('Obadja', 'obadja'), ('Jona', 'jona'), ('Nahum', 'nahum'), ('Habakuk', 'habakuk'),
       ('Sefanja', 'sefanja'), ('Haggaï', 'haggai'), ('Zacharia', 'zacharia'), ('Maleachi', 'maleachi'),
       ('Jesaja', 'jesaja'), ('Jeremia', 'jeremia'), ('Baruch', 'baruch'), ('Klaagliederen', 'klaagliederen'),
       ('Brief van Jeremia', 'brief-van-jeremia'), ('Ezechiël', 'ezechiel'), ('Susanna', 'susanna'),
       ('Daniël', 'daniel'), ('Bel en de draak', 'bel')]
NT = [(n, s) for n, s, _ in bijbel.NT]

CSS = """
.lz h1.ch{margin-bottom:0}
.lz .gtitel{text-align:center;color:var(--mute);letter-spacing:.08em;font-size:.85em;margin:.2em 0 1.2em}
.lz .text{font-size:1.12em;line-height:1.75}
.lz .text p{margin:0 0 .9em}
.lz sup.v{font-size:.55em}
.lz a.cw{color:var(--accent);text-decoration:underline;text-decoration-thickness:1.5px;text-underline-offset:3px;
 font-weight:600}
.lz a.cw:hover{background:rgba(var(--accent-rgb),.12)}
.lz .uitleg{color:var(--mute);text-align:center;font-size:.85em;margin:-.4em 0 1.4em}
.lz .bron{color:var(--mute);font-size:.8em;text-align:center;margin-top:2em}
.sitenav{display:flex;flex-wrap:wrap;justify-content:center;gap:.5em .8em;margin:.6em 0 0}
.sitenav a{color:var(--accent);text-decoration:none;border:1px solid var(--accent);border-radius:999px;
 padding:.25em .9em;font-size:.88em}
.sitenav a:hover{background:var(--accent);color:var(--paper)}
"""

BRON = {'lxx': 'Grieks van de Septuaginta-uitgave van Brenton (Londen, 1851; publiek domein).',
        'nt': 'Nestle 1904 (biblicalhumanities.org, CC0).'}


def kaal(w):
    w = unicodedata.normalize('NFD', w)
    w = ''.join(c for c in w if not unicodedata.combining(c))
    return re.sub(r'[^α-ωϲς]', '', w.lower()).replace('ς', 'σ').replace('ϲ', 'σ')


def concordantie():
    """lemma -> slug en woordvorm -> slug, uit concordantie/*.md."""
    lem, vorm = {}, {}
    for f in sorted(glob.glob(os.path.join(HERE, 'concordantie', '*.md'))):
        slug = os.path.basename(f)[:-3]
        meta, text = __import__('concordantie').parse(f)
        if 'lemma' in meta:
            lem[unicodedata.normalize('NFC', meta['lemma'])] = (slug, meta['lemma'])
        for line in text.splitlines():
            if line.startswith('- **'):
                for w in re.findall(r'\*\*([^*]+)\*\*', line)[1:]:      # [0] = de verwijzing
                    k = kaal(w)
                    if k:
                        vorm[k] = (slug, meta.get('lemma', slug))
                        if re.search(r'[ει]ν$', k):           # ν ἐφελκυστικόν: ook de vorm zonder ν
                            vorm[k[:-1]] = (slug, meta.get('lemma', slug))
    return lem, vorm


def lees(path):
    lines = open(path, encoding='utf-8').read().splitlines()
    titel = lines[0][2:] if lines and lines[0].startswith('# ') else ''
    chs = {}
    para = True
    for line in lines[1:]:
        if line == '¶':
            para = True
            continue
        p = line.split('\t')
        c, v = p[0].split(':', 1)
        chs.setdefault(c, []).append((v, p[1], p[2].split() if len(p) > 2 else None, para))
        para = False
    return titel, chs


def woord(w, lemma, lem, vorm):
    e = html.escape(w)
    hit = None
    if lemma is not None:
        hit = lem.get(unicodedata.normalize('NFC', lemma.replace('_', ' ')))
    if hit is None:
        hit = vorm.get(kaal(w))
    if hit:
        m = re.match(r'^(\W*)(.*?)(\W*)$', w)
        a, kern, z = m.groups() if m else ('', w, '')
        return (f'{html.escape(a)}<a class="cw" href="../concordantie/{hit[0]}.html" '
                f'title="Concordantie: {html.escape(hit[1])}">{html.escape(kern)}</a>{html.escape(z)}')
    return e


def page(title, body):
    return f"""<!DOCTYPE html>
<html lang="nl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{html.escape(title)}</title>
{pp.THEMA_HEAD}
<link rel="stylesheet" href="lezer.css">
</head>
<body>
<div class="wrap lz">
{body}
{pp.PNAV_JS}
{pp.site_footer()}
</div>
</body>
</html>
"""


def build(out_dir):
    src = os.path.join(HERE, 'bronnen', 'grieks')
    if not os.path.isdir(src):
        return
    os.makedirs(out_dir, exist_ok=True)
    open(os.path.join(out_dir, 'lezer.css'), 'w', encoding='utf-8').write(bijbel.CSS + CSS + pp.THEMA_CSS)
    lem, vorm = concordantie()
    boeken = []           # (deel, naam, slug, griekse titel, [hoofdstukken], chs)
    for deel, lijst in (('lxx', LXX), ('nt', NT)):
        for naam, slug in lijst:
            f = os.path.join(src, deel, slug + '.txt')
            if not os.path.exists(f):
                continue
            titel, chs = lees(f)
            boeken.append((deel, naam, slug, titel, list(chs), chs))
    seq = [(b, c) for b in boeken for c in b[4]]
    href = lambda b, c: f'{b[2]}-{c}.html'
    label = lambda b, c: b[1] if len(b[4]) == 1 else f'{b[1]} {c}'
    n_links = 0
    written = set()
    for i, (b, c) in enumerate(seq):
        deel, naam, slug, titel, hfst, chs = b
        blocks, cur = [], []
        for v, tekst, lemmas, para in chs[c]:
            if para and cur:
                blocks.append(cur)
                cur = []
            ws = tekst.split()
            lm = lemmas if lemmas and len(lemmas) == len(ws) else [None] * len(ws)
            words = [woord(w, l, lem, vorm) for w, l in zip(ws, lm)]
            n_links += sum('class="cw"' in x for x in words)
            vnum = '' if v == '0' else f'<sup class="v" id="v{html.escape(v)}">{html.escape(v)}</sup>'
            cur.append(vnum + ' '.join(words))
        if cur:
            blocks.append(cur)
        prev = seq[i - 1] if i > 0 else None
        nxt = seq[i + 1] if i + 1 < len(seq) else None

        def nav(cls=''):
            p = (f'<a class="prev" href="{href(*prev)}" title="{html.escape(label(*prev))}" '
                 f'aria-label="Vorige: {html.escape(label(*prev))}">‹</a>') if prev else '<span class="prev"></span>'
            n = (f'<a class="next" href="{href(*nxt)}" title="{html.escape(label(*nxt))}" '
                 f'aria-label="Volgende: {html.escape(label(*nxt))}">›</a>') if nxt else '<span class="next"></span>'
            return f'<nav class="pnav {cls}">{p}<a class="home" href="index.html#{slug}">Griekse lezer</a>{n}</nav>'
        strip = ''
        if len(hfst) > 1:
            strip = '<nav class="strip">' + ''.join(
                f'<span class="cell cur">{x}</span>' if x == c else f'<a class="cell" href="{href(b, x)}">{x}</a>'
                for x in hfst) + '</nav>'
        body = (nav() + f'<h1 class="ch">{html.escape(label(b, c))}</h1>'
                + f'<p class="gtitel">{html.escape(titel)}</p>' + strip
                + '<article class="text" lang="grc">' + ''.join(f'<p>{" ".join(x)}</p>' for x in blocks) + '</article>'
                + f'<p class="bron">{BRON[deel]}</p>' + nav('bottom'))
        name = href(b, c)
        written.add(name)
        doc = page(f'{label(b, c)} — Griekse lezer', body)
        path = os.path.join(out_dir, name)
        if not os.path.exists(path) or open(path, encoding='utf-8').read() != doc:
            open(path, 'w', encoding='utf-8').write(doc)
    # index
    secties = []
    for deel, kop in (('lxx', 'Septuaginta'), ('nt', 'Nieuwe Testament')):
        items = []
        for b in boeken:
            if b[0] != deel:
                continue
            cells = ''.join(f'<a class="cell" href="{href(b, x)}">{x}</a>' for x in b[4])
            items.append(f'<details class="book" id="{b[2]}" data-name="{html.escape(bijbel.zoeknaam(b[1]))}">'
                         f'<summary><span class="t">{html.escape(b[1])}</span>'
                         f'<span class="cnt">{html.escape(b[3])}</span></summary>'
                         f'<div class="grid">{cells}</div></details>')
        secties.append(f'<h2>{kop}</h2>' + ''.join(items))
    body = f"""<header class="site"><h1>Griekse lezer</h1>
<nav class="sitenav"><a href="../index.html">Bijbelse gezangen</a><a href="../concordantie/index.html">Concordantie</a></nav></header>
<p class="uitleg">Rood onderstreepte woorden hebben een ingang in de concordantie: klik erop.<br>
Septuaginta: {BRON['lxx']} Nieuwe Testament: {BRON['nt']}</p>
<div class="filter"><input id="q" type="search" placeholder="Zoek een boek…" aria-label="Zoek een boek"></div>
{''.join(secties)}
<p class="empty" id="none" hidden>—</p>
<script>
(function(){{var q=document.getElementById('q'),none=document.getElementById('none');
var h=location.hash.slice(1),d=h&&document.getElementById(h);if(d)d.open=true;
q.addEventListener('input',function(){{var v=q.value.trim().toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g,''),n=0;
document.querySelectorAll('.book').forEach(function(b){{var hit=!v||b.dataset.name.indexOf(v)>=0;
b.hidden=!hit;if(hit)n++;if(v&&hit)b.open=true;}});
document.querySelectorAll('h2').forEach(function(h){{var e=h.nextElementSibling,any=false;
while(e&&e.classList.contains('book')){{if(!e.hidden)any=true;e=e.nextElementSibling;}}h.hidden=!any;}});
none.hidden=n>0;}});}})();
</script>"""
    open(os.path.join(out_dir, 'index.html'), 'w', encoding='utf-8').write(page('Griekse lezer', body))
    for f in glob.glob(os.path.join(out_dir, '*-*.html')):
        if os.path.basename(f) not in written:
            os.remove(f)
    print(f'gezet: lezer ({len(seq)} hoofdstukken, {n_links} woorden naar de concordantie)')


if __name__ == '__main__':
    build(os.path.join(HERE, 'docs', 'lezer'))
