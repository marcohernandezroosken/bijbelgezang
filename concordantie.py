#!/usr/bin/env python3
"""Concordantie: woordstudies als eenvoudige Markdown -> docs/concordantie/ (aangeroepen door build.py).

Bron: concordantie/<naam>.md (één bestand per Grieks woord, met de hand te bewerken, ook op github.com).
Opbouw van zo'n bestand:

    ---
    lemma: ἀντιλογία
    soort: zelfstandig naamwoord
    voorkomens: LXX 20 · NT 4
    psalm 17: vers 44 (Rahlfs)
    ---
    # ἀντιλογία
    Gewone tekst.
    ## A. Omschrijving van de groep
    Mogelijke vertalingen: geschil · twistzaak · rechtszaak
    - **Ex 18:16** (ἀντιλογία) For whenever there is a <u>dispute</u> among them ...
    ## Analyse uit lexicons
    ### Liddell–Scott–Jones
    > citaat
    *Bron: ...*

Ondersteund: `#`, `##`, `###`, `- ` (lijst), `> ` (citaat), `**vet**`, `*cursief*`, `<u>onderstreept</u>`.
Alle andere HTML wordt als tekst getoond.
"""
import glob
import html
import os
import re

import bijbel
import psalmpoint as pp

CSS = """
.conc h1{text-align:center;color:var(--accent);font-size:2em;margin:.2em 0 .2em;font-weight:600}
.conc .meta{text-align:center;color:var(--mute);font-size:.88em;margin:0 0 1.4em}
.conc .meta span+span::before{content:" · "}
.conc h2{color:var(--accent);font-size:1.15em;text-transform:none;letter-spacing:0;margin:1.8em 0 .4em;border-bottom:1px solid var(--line);padding-bottom:.2em}
.conc h3{font-size:1em;margin:1.2em 0 .3em}
.conc p{margin:0 0 .8em}
.conc p.vert{color:var(--mute);font-size:.92em}
.conc p.vert b{color:var(--ink)}
.conc ul{list-style:none;padding:0;margin:0 0 1em}
.conc li{margin:0 0 .65em;line-height:1.45}
.conc li strong{color:var(--accent);font-family:system-ui,-apple-system,"Segoe UI",sans-serif;font-size:.85em;
 white-space:nowrap}
.conc li em{color:var(--mute);font-size:.9em}
.conc u{text-decoration:underline;text-decoration-color:var(--accent);text-decoration-thickness:2px;
 text-underline-offset:3px}
.conc blockquote{margin:.4em 0 .6em;padding:.5em .9em;border-left:3px solid var(--accent);font-size:.92em;
 line-height:1.5}
.conc .bron{color:var(--mute);font-size:.82em}
.conc .terug{text-align:center;margin:0 0 1em;font-size:.9em}
.conc .terug a,.conc .woorden a{color:var(--accent)}
.conc .woorden{list-style:none;padding:0}
.conc .woorden li{margin:0 0 .9em;padding:.6em .9em;border:1px solid var(--line);border-radius:10px}
.conc .woorden a{font-size:1.25em;text-decoration:none;font-weight:600}
.conc .woorden .info{display:block;color:var(--mute);font-size:.85em}
.conc .uitleg{color:var(--mute);text-align:center;font-size:.9em;margin:0 0 1.6em}
"""


def inline(s):
    s = html.escape(s, quote=False)
    s = s.replace('&lt;u&gt;', '<u>').replace('&lt;/u&gt;', '</u>')
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])', r'<em>\1</em>', s)
    return s


def parse(path):
    text = open(path, encoding='utf-8').read()
    meta = {}
    m = re.match(r'---\n(.*?)\n---\n', text, re.S)
    if m:
        for line in m.group(1).splitlines():
            k, _, v = line.partition(':')
            if v:
                meta[k.strip()] = v.strip()
        text = text[m.end():]
    return meta, text


def to_html(text):
    out, lst = [], False
    title = ''
    for line in text.splitlines():
        s = line.strip()
        if lst and not s.startswith('- '):
            out.append('</ul>')
            lst = False
        if not s:
            continue
        if s.startswith('### '):
            out.append(f'<h3>{inline(s[4:])}</h3>')
        elif s.startswith('## '):
            out.append(f'<h2>{inline(s[3:])}</h2>')
        elif s.startswith('# '):
            title = s[2:]
            out.append(f'<h1>{inline(title)}</h1>\n<!--META-->')
        elif s.startswith('- '):
            if not lst:
                out.append('<ul>')
                lst = True
            out.append(f'<li>{inline(s[2:])}</li>')
        elif s.startswith('> '):
            out.append(f'<blockquote>{inline(s[2:])}</blockquote>')
        elif s.startswith('Mogelijke vertalingen:'):
            rest = s.split(':', 1)[1]
            out.append(f'<p class="vert">Mogelijke vertalingen: <b>{inline(rest.strip())}</b></p>')
        elif s.startswith('*Bron:'):
            out.append(f'<p class="bron">{inline(s)}</p>')
        else:
            out.append(f'<p>{inline(s)}</p>')
    if lst:
        out.append('</ul>')
    return title, '\n'.join(out)


def page(title, body):
    return f"""<!DOCTYPE html>
<html lang="nl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{html.escape(title)}</title>
{pp.THEMA_HEAD}
<style>{bijbel.CSS}{CSS}{pp.THEMA_CSS}</style>
</head>
<body>
<div class="wrap conc">
{body}
{pp.site_footer()}
</div>
</body>
</html>
"""


META_KEYS = ('soort', 'voorkomens', 'psalm 17')


def meta_html(meta):
    parts = []
    for k in META_KEYS:
        if k in meta:
            v = meta[k] if k in ('soort', 'voorkomens') else f'{k}: {meta[k]}'
            parts.append(f'<span>{html.escape(v)}</span>')
    return f'<p class="meta">{"".join(parts)}</p>' if parts else ''


def build(src_dir, out_dir):
    files = sorted(glob.glob(os.path.join(src_dir, '*.md')))
    files = [f for f in files if not os.path.basename(f).upper().startswith('LEESMIJ')]
    if not files:
        return
    os.makedirs(out_dir, exist_ok=True)
    entries = []
    for f in files:
        slug = os.path.basename(f)[:-3]
        meta, text = parse(f)
        title, body = to_html(text)
        title = meta.get('lemma', title or slug)
        body = body.replace('<!--META-->', meta_html(meta))
        nav = '<p class="terug"><a href="index.html">Concordantie</a> · <a href="../index.html">Bijbelse gezangen</a></p>'
        open(os.path.join(out_dir, slug + '.html'), 'w', encoding='utf-8').write(
            page(f'{title} — Concordantie', nav + '\n' + body))
        entries.append((title, slug, meta))
    items = []
    for title, slug, meta in entries:
        info = ' · '.join(meta[k] if k != 'psalm 17' else f'psalm 17: {meta[k]}' for k in META_KEYS if k in meta)
        items.append(f'<li><a href="{slug}.html">{html.escape(title)}</a>'
                     f'<span class="info">{html.escape(info)}</span></li>')
    body = ('<p class="terug"><a href="../index.html">Bijbelse gezangen</a></p>\n<h1>Concordantie</h1>\n'
            '<p class="uitleg">Woordstudies: alle vindplaatsen in de Septuaginta (Rahlfs) en het Nieuwe Testament '
            '(Nestle 1904), met de Engelse tekst van Brenton en de KJV.</p>\n'
            f'<ul class="woorden">\n' + '\n'.join(items) + '\n</ul>')
    open(os.path.join(out_dir, 'index.html'), 'w', encoding='utf-8').write(page('Concordantie', body))
    print(f'gezet: concordantie ({len(entries)} woorden)')


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    build(os.path.join(here, 'concordantie'), os.path.join(here, 'docs', 'concordantie'))
