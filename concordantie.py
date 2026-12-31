#!/usr/bin/env python3
"""Concordantie: woordstudies als eenvoudige Markdown -> docs/concordantie/ (aangeroepen door build.py).

Bron: concordantie/<naam>.md (één bestand per Grieks woord, met de hand te bewerken, ook op github.com).
Opbouw van zo'n bestand:

    ---
    lemma: ἀντιλογία
    soort: zelfstandig naamwoord
    kind: noun
    voorkomens: LXX 20 · NT 4
    psalm 17: 44
    jakobos 4: 1, 2
    ---
    # ἀντιλογία
    ## A. Omschrijving van de groep
    EN: Description of the group
    Mogelijke vertalingen: geschil · twistzaak · rechtszaak
    Possible translations: dispute · controversy · lawsuit
    - **Ex 18:16** ὅταν γὰρ γένηται αὐτοῖς **ἀντιλογία** καὶ ἔλθωσι πρός με ...
      For whenever there is a <u>dispute</u> among them ...
      NB: Nederlandse opmerking bij dit vers
      Note: English note on this verse
    ## Verwante woorden
    EN: Related words
    - [ἀντιλέγω](antilego.md) · werkwoord · tegenspreken
      EN: [ἀντιλέγω](antilego.md) · verb · speak against
    ## Analyse uit lexicons
    EN: Analysis from lexicons
    ### Liddell–Scott–Jones
    > citaat
    *Bron: ...*
    *Source: ...*

Tweetalig (Marco 15 dec. 2026): alles wat beschrijving is staat in het Nederlands en het Engels; een
schakelaar NL | EN bovenaan (`bg_taal` in localStorage) toont één van beide. Een regel `EN: ...` direct onder
een kop of alinea is de Engelse versie daarvan; `Mogelijke vertalingen:`/`Possible translations:`,
`*Bron:`/`*Source:` en bij een vers `NB:`/`Note:` zijn de twee talen naast elkaar. De standaardinleiding
(werkwijze, doorzochte teksten) en de regel onder de titel komen uit de kop (`soort`, `kind`, `voorkomens`,
`psalm 17`, `jakobos 4`), niet uit de tekst. Griekse tekst en de Engelse bijbeltekst (Brenton/KJV) staan in beide talen.

Overzichtspagina bij een bijbelgedeelte (bv. jakobos-4-1-2.md): in de kop `titel:` en `titel en:` in plaats van
`lemma`. Zo'n pagina krijgt geen standaardinleiding en staat in de index boven de woorden.

Vertaalgids: vertaalgids.md (uitgangspunten) + de tabellen uit VERTAALMANIFEST.md, zie concordantie_gids.py.

Links: `[tekst](naam.md)` naar een ander woord, `[tekst](../lezer/jakobus-4.html)` naar een andere pagina van de site.

Ondersteund: `#`, `##`, `###`, `- ` (lijst; een ingesprongen regel eronder hoort bij hetzelfde vers en komt
eronder te staan, bv. de Engelse tekst; `EN: ...` is daar de Engelse versie van de regel), `> ` (citaat), `**vet**`, `*cursief*`, `<u>onderstreept</u>`.
Alle andere HTML wordt als tekst getoond.
"""
import glob
import html
import os
import re
import unicodedata

import bijbel
import psalmpoint as pp

CSS = """
.conc h1{text-align:center;color:var(--accent);font-size:2em;margin:.2em 0 .2em;font-weight:600}
.conc .meta{text-align:center;color:var(--mute);font-size:.88em;margin:0 0 1.4em}
.conc .meta>span+span::before{content:" · "}
.conc h2{color:var(--accent);font-size:1.15em;text-transform:none;letter-spacing:0;margin:1.8em 0 .4em;border-bottom:1px solid var(--line);padding-bottom:.2em}
.conc h3{font-size:1em;margin:1.2em 0 .3em}
.conc p{margin:0 0 .8em}
.conc p.vert{color:var(--mute);font-size:.92em}
.conc p.vert b{color:var(--ink)}
.conc ul{list-style:none;padding:0;margin:0 0 1em}
.conc li{margin:0 0 .65em;line-height:1.45}
.conc li strong{color:var(--accent);font-family:system-ui,-apple-system,"Segoe UI",sans-serif;font-size:.85em;
 white-space:nowrap}
.conc li .gr{font-size:1.02em}
.conc li .gr strong{color:var(--accent);font-family:inherit;font-size:1em;white-space:normal}
.conc li .en{display:block;color:var(--mute);font-size:.92em;margin-top:.15em}
.conc li .en u{color:var(--ink)}
.conc li em{color:var(--mute);font-size:.9em}
.conc li .nb{display:block;color:var(--mute);font-size:.85em;font-style:italic;margin-top:.1em}
html:not([data-taal="en"]) .conc .l-en,html[data-taal="en"] .conc .l-nl{display:none}
.conc .taal{display:flex;justify-content:center;gap:.3em;margin:0 0 1em}
.conc .taal button{font:inherit;font-size:.8em;padding:.2em .75em;border:1px solid var(--line);border-radius:999px;
 background:none;color:var(--mute);cursor:pointer}
.conc .taal button[aria-pressed="true"]{border-color:var(--accent);color:var(--accent);font-weight:600}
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
.conc p a,.conc li a{color:var(--accent);text-underline-offset:3px}
.conc .uitleg{color:var(--mute);text-align:center;font-size:.9em;margin:0 0 1em}
.conc .uitleg.klein{font-size:.8em;margin:0 0 1.8em}
"""


BOEK_EN = {
    'Gen': 'Gen', 'Ex': 'Exod', 'Lev': 'Lev', 'Num': 'Num', 'Deut': 'Deut', 'Joz': 'Josh', 'Joz(A)': 'Josh(A)',
    'Richt': 'Judg', 'Richt(A)': 'Judg(A)', 'Ruth': 'Ruth', '1 Koninkr': '1 Kgdms',
    '2 Koninkr': '2 Kgdms', '3 Koninkr': '3 Kgdms', '4 Koninkr': '4 Kgdms',
    '1 Aanv': '1 Suppl', '2 Aanv': '2 Suppl', '1 Esdr': '1 Esd', '2 Esdr': '2 Esd', 'Est': 'Esth', 'Judit': 'Jdt',
    'Tob': 'Tob', 'Tob(S)': 'Tob(S)', '1 Makk': '1 Macc', '2 Makk': '2 Macc', '3 Makk': '3 Macc', '4 Makk': '4 Macc',
    'Ps': 'Ps', 'Odes': 'Odes', 'Gez': 'Prov', 'Pred': 'Eccl', 'Hgl': 'Song', 'Job': 'Job', 'Wijsh': 'Wis',
    'Sir': 'Sir', 'PsSal': 'Pss. Sol.', 'Hos': 'Hos', 'Micha': 'Mic', 'Amos': 'Amos', 'Joël': 'Joel', 'Jona': 'Jonah',
    'Obadja': 'Obad', 'Nah': 'Nah', 'Hab': 'Hab', 'Sef': 'Zeph', 'Hag': 'Hag', 'Zach': 'Zech', 'Mal': 'Mal',
    'Jes': 'Isa', 'Jer': 'Jer', 'Bar': 'Bar', 'Br Jer': 'Ep Jer', 'Klaagl': 'Lam', 'Ezech': 'Ezek',
    'Bel(OG)': 'Bel(OG)', 'Bel': 'Bel', 'Dan(OG)': 'Dan(OG)', 'Dan': 'Dan', 'Sus(OG)': 'Sus(OG)', 'Sus': 'Sus',
    'Mt': 'Matt', 'Mk': 'Mark', 'Lk': 'Luke', 'Joh': 'John', 'Hand': 'Acts', 'Rom': 'Rom', '1 Kor': '1 Cor',
    '2 Kor': '2 Cor', 'Gal': 'Gal', 'Ef': 'Eph', 'Fil': 'Phil', 'Kol': 'Col', '1 Thess': '1 Thess',
    '2 Thess': '2 Thess', '1 Tim': '1 Tim', '2 Tim': '2 Tim', 'Tit': 'Titus', 'Filem': 'Phlm', 'Hebr': 'Heb',
    'Jak': 'Jas', '1 Petr': '1 Pet', '2 Petr': '2 Pet', '1 Joh': '1 John', '2 Joh': '2 John', '3 Joh': '3 John',
    'Jud': 'Jude', 'Op': 'Rev', '1 Henoch': '1 Enoch',
}


# afkortingen op de site volgens de naamgeving (de .md-bestanden houden de oude afkorting)
AFK_NL = {'Joz': 'Naué', 'Joz(A)': 'Naué(A)', 'Ruth': 'Routh', 'Judit': 'Ioudíth', 'Job': 'Iób', 'Joël': 'Ioél', 'Jer': 'Ier', 'Br Jer': 'Br Ier',
          'Joh': 'Ioan', '1 Joh': '1 Ioan', '2 Joh': '2 Ioan', '3 Joh': '3 Ioan', 'Jak': 'Iak', 'Jud': 'Ióudas', 'Hos': 'Oseë́', 'Micha': 'Mich', 'Amos': 'Amós', 'Jona': 'Ionás',
          'Obadja': 'Abd', 'Nah': 'Naóum', 'Hab': 'Amb', 'Sef': 'Sof', 'Hag': 'Agg', 'Jes': 'Esa', 'Ezech': 'Iezek', '1 Henoch': '1 Enóch'}


def ref_nl(ref):
    b, _, cv = ref.rpartition(' ')
    return f'{AFK_NL.get(b, b)} {cv}' if b else ref


def ref_en(ref):
    b, _, cv = ref.rpartition(' ')
    return f'{BOEK_EN.get(b, b)} {cv}' if b else ref


def tw(nl, en, tag='span'):
    """Tweetalig: twee spans (of andere elementen) met class l-nl / l-en."""
    if nl == en:
        return nl
    return f'<{tag} class="l-nl" lang="nl">{nl}</{tag}><{tag} class="l-en" lang="en">{en}</{tag}>'


def inline(s):
    s = html.escape(s, quote=False)
    s = s.replace('&lt;u&gt;', '<u>').replace('&lt;/u&gt;', '</u>')
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])', r'<em>\1</em>', s)
    # alleen links binnen de site: naam.md (ander woord), ../map/pagina.html of #kop op dezelfde pagina
    return re.sub(r'\[([^\]]+)\]\((?:([\w-]+)\.md|(\.\./[\w./#-]+|#[\w-]+))\)',
                  lambda m: f'<a href="{m.group(2) + ".html" if m.group(2) else m.group(3)}">{m.group(1)}</a>', s)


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
        if lst and s and line[:1] in ' \t' and out and out[-1].endswith('</li>'):
            if s.startswith('EN: '):
                out[-1] = f'<li>{tw(out[-1][4:-5], inline(s[4:]))}</li>'
                continue
            if s.startswith('NB: '):
                add = f'<span class="nb l-nl" lang="nl">{inline(s[4:])}</span>'
            elif s.startswith('Note: '):
                add = f'<span class="nb l-en" lang="en">{inline(s[6:])}</span>'
            else:
                add = f'<span class="en">{inline(s)}</span>'
            out[-1] = out[-1][:-5] + add + '</li>'
            continue
        if lst and not s.startswith('- '):
            out.append('</ul>')
            lst = False
        if not s:
            continue
        if s.startswith('EN: ') and out:
            m = re.match(r'(<(h[1-3]|p)( class="[^"]*")?>)(.*)(</\2>)$', out[-1], re.S)
            if m:
                en = inline(s[4:])
                pre = re.match(r'[A-Z]\. ', m.group(4))
                if pre and not en.startswith(pre.group(0)):
                    en = pre.group(0) + en
                out[-1] = f'{m.group(1)}{tw(m.group(4), en)}{m.group(5)}'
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
            item = inline(s[2:])
            m = re.match(r'<strong>(.*?)</strong>\s*(.*)', item)
            if m:
                item = f'<strong>{tw(html.escape(ref_nl(html.unescape(m.group(1))), quote=False), html.escape(ref_en(html.unescape(m.group(1))), quote=False))}</strong> <span class="gr">{m.group(2)}</span>'
            out.append(f'<li>{item}</li>')
        elif s.startswith('> '):
            out.append(f'<blockquote>{inline(s[2:])}</blockquote>')
        elif s.startswith('Mogelijke vertalingen:'):
            out.append(f'<p class="vert l-nl" lang="nl">Mogelijke vertalingen: <b>{inline(s.split(":", 1)[1].strip())}</b></p>')
        elif s.startswith('Possible translations:'):
            out.append(f'<p class="vert l-en" lang="en">Possible translations: <b>{inline(s.split(":", 1)[1].strip())}</b></p>')
        elif s.startswith('*Bron:'):
            out.append(f'<p class="bron l-nl" lang="nl">{inline(s)}</p>')
        elif s.startswith('*Source:'):
            out.append(f'<p class="bron l-en" lang="en">{inline(s)}</p>')
        else:
            out.append(f'<p>{inline(s)}</p>')
    if lst:
        out.append('</ul>')
    return title, '\n'.join(out)


TAAL_HEAD = """<script>(function(){var t=localStorage.getItem('bg_taal')==='en'?'en':'nl';
document.documentElement.setAttribute('data-taal',t);document.documentElement.lang=t;})();</script>"""
TAAL_JS = """<script>(function(){var bs=document.querySelectorAll('.taal button');
function zet(t){document.documentElement.setAttribute('data-taal',t);document.documentElement.lang=t;
try{localStorage.setItem('bg_taal',t)}catch(e){}
bs.forEach(function(b){b.setAttribute('aria-pressed',b.dataset.t===t?'true':'false')});}
bs.forEach(function(b){b.addEventListener('click',function(){zet(b.dataset.t)})});
zet(document.documentElement.getAttribute('data-taal')||'nl');})();</script>"""
TAAL_KNOP = ('<div class="taal" role="group" aria-label="Taal / Language">'
             '<button type="button" data-t="nl" lang="nl">NL</button><button type="button" data-t="en" lang="en">EN</button></div>')


def page(title, body, extra_css=''):
    return f"""<!DOCTYPE html>
<html lang="nl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{html.escape(title)}</title>
{pp.THEMA_HEAD}
{TAAL_HEAD}
<style>{bijbel.CSS}{CSS}{extra_css}{pp.THEMA_CSS}</style>
</head>
<body>
<div class="wrap conc">
{body}
{pp.site_footer()}
</div>
{TAAL_JS}
</body>
</html>
"""


TEL_EN = {'Henoch': '1 Enóch', 'Brenton': 'Brenton only'}
TEL_NL = {'Henoch': '1 Enóch', 'Brenton': 'alleen Brenton'}


def tel(v, d):
    return re.sub(r'\b(Henoch|Brenton)\b', lambda m: d[m.group(1)], v)


def ps17(v):
    """'37' of '40, 49' (oude vorm 'vers 37 (Rahlfs)' mag ook) -> (nl, en)."""
    v = re.sub(r'\s*\(Rahlfs\)', '', v).replace('verzen', '').replace('vers', '').strip()
    meer = ',' in v
    return (f'psalm 17: {"verzen" if meer else "vers"} {v} (Rahlfs)', f'Psalm 17: {"verses" if meer else "verse"} {v} (Rahlfs)')


def jak4(v):
    """'1' of '1, 2' -> (nl, en); Iákobos."""
    meer = ',' in v
    return (f'Iákobos 4: {"verzen" if meer else "vers"} {v}', f'Iákobos 4: {"verses" if meer else "verse"} {v}')


def meta_delen(meta):
    """[(nl, en)] voor de regel onder de titel."""
    d = []
    if 'soort' in meta:
        d.append((meta['soort'], meta.get('kind', meta['soort'])))
    if 'voorkomens' in meta:
        d.append((tel(meta['voorkomens'], TEL_NL), tel(meta['voorkomens'], TEL_EN)))
    if 'psalm 17' in meta:
        d.append(ps17(meta['psalm 17']))
    if 'jakobos 4' in meta:
        d.append(jak4(meta['jakobos 4']))
    return d


def meta_html(meta):
    parts = [f'<span>{tw(html.escape(nl), html.escape(en))}</span>' for nl, en in meta_delen(meta)]
    return f'<p class="meta">{"".join(parts)}</p>' if parts else ''


def inleiding(meta, text):
    L = html.escape(meta.get('lemma', ''))
    henoch = 'Henoch' in meta.get('voorkomens', '')
    brenton = 'Brenton' in meta.get('voorkomens', '')
    nl = (f'<p class="l-nl" lang="nl">Per vers: de Griekse tekst ({L} vet), daaronder de Engelse tekst van Brenton '
          f'(1851, Septuaginta) of de King James Version (KJV, Nieuwe Testament), met het woord dat {L} weergeeft '
          'onderstreept.</p>\n<p class="l-nl" lang="nl">Doorzocht: Septuaginta (Rahlfs 1935, met alle deuterocanonieke '
          'boeken, 3 en 4 Makkabeeën, Psalm 151, de Odes en de Psalmen van Salomón), Nieuwe Testament (Nestle 1904), '
          'de Griekse tekst van Brenton en het Griekse 1 Enóch (hoofdstuk 1–32 en 89: Swete; 97–107: Chester Beatty–Michigan).'
          + ('' if henoch else f' In 1 Enóch komt {L} niet voor.')
          + (' Verzen die alleen in de Griekse tekst van Brenton staan, zijn gemarkeerd.' if brenton else '') + '</p>')
    en = (f'<p class="l-en" lang="en">For each verse: the Greek text ({L} in bold), below it the English text of Brenton '
          f'(1851, Septuagint) or the King James Version (KJV, New Testament), with the word that renders {L} '
          'underlined.</p>\n<p class="l-en" lang="en">Searched: the Septuagint (Rahlfs 1935, with all deuterocanonical '
          'books, 3 and 4 Maccabees, Psalm 151, the Odes and the Psalms of Solomon), the New Testament (Nestle 1904), '
          'Brenton\'s Greek text and the Greek 1 Enóch (chapters 1–32 and 89: Swete; 97–107: Chester Beatty–Michigan).'
          + ('' if henoch else f' {L} does not occur in 1 Enóch.')
          + (' Verses found only in Brenton\'s Greek text are marked.' if brenton else '') + '</p>')
    return nl + '\n' + en


def nav(*links):
    return '<p class="terug">' + ' · '.join(f'<a href="{h}">{tw(nl, en)}</a>' for h, nl, en in links) + '</p>\n' + TAAL_KNOP


HOME = ('../index.html', 'Bijbelse gezangen', 'Home')
LEZER = ('../lezer/index.html', 'Griekse lezer', 'Greek reader')


def build(src_dir, out_dir):
    files = sorted(glob.glob(os.path.join(src_dir, '*.md')))
    files = [f for f in files if not os.path.basename(f).upper().startswith('LEESMIJ')]
    if not files:
        return
    os.makedirs(out_dir, exist_ok=True)
    import concordantie_gids as gids
    entries, gedeelten, gids_body = [], [], None
    for f in files:
        slug = os.path.basename(f)[:-3]
        meta, text = parse(f)
        title, body = to_html(text)
        top = nav(('index.html', 'Concordantie', 'Concordance'), LEZER, HOME)
        if slug == 'vertaalgids':                                # tabellen volgen uit VERTAALMANIFEST.md, zie onder
            gids_body = top + '\n' + body
            continue
        if 'titel' in meta:                                      # overzicht bij een bijbelgedeelte, geen woord
            open(os.path.join(out_dir, slug + '.html'), 'w', encoding='utf-8').write(
                page(f'{meta["titel"]} — Concordantie', top + '\n' + body))
            gedeelten.append((slug, meta))
            continue
        title = meta.get('lemma', title or slug)
        body = body.replace('<!--META-->', meta_html(meta) + '\n' + gids.bij_studie(title) + inleiding(meta, text), 1)
        open(os.path.join(out_dir, slug + '.html'), 'w', encoding='utf-8').write(
            page(f'{title} — Concordantie', top + '\n' + body, gids.CSS))
        entries.append((title, slug, meta))
    kaal = lambda t: ''.join(c for c in unicodedata.normalize('NFD', t) if not unicodedata.combining(c)).lower()
    entries.sort(key=lambda e: kaal(e[0]))
    overzicht = [
        f'<li><a href="{slug}.html">{tw(html.escape(m["titel"]), html.escape(m.get("titel en", m["titel"])))}</a>'
        '<span class="info">' + tw(html.escape(m.get('soort', '')), html.escape(m.get('kind', ''))) + '</span></li>'
        for slug, m in gedeelten]
    items = []
    for title, slug, meta in entries:
        d = meta_delen(meta)
        info = tw(html.escape(' · '.join(x[0] for x in d)), html.escape(' · '.join(x[1] for x in d)))
        items.append(f'<li><a href="{slug}.html">{html.escape(title)}</a><span class="info">{info}</span></li>')
    import concordantie_vol                      # de volledige concordantie: alle woorden op één pagina (Marco 27 dec.)
    vol, zoek = concordantie_vol.build(out_dir, {unicodedata.normalize('NFC', t): s for t, s, _ in entries})
    gidslink = ''
    if gids_body:
        open(os.path.join(out_dir, 'vertaalgids.html'), 'w', encoding='utf-8').write(
            page('Vertaalgids — Concordantie', gids.pagina(gids_body, *zoek), gids.CSS))
        gidslink = ('<p class="gidslink"><a href="vertaalgids.html">' + tw('Vertaalgids: uitgangspunten en vaste weergaven van deze vertaling',
                    'Translation guide: principles and fixed renderings of this Dutch translation') + '</a></p>\n')
    body = (nav(HOME, LEZER) + '\n<h1>' + tw('Concordantie', 'Concordance') + '</h1>\n' + gidslink + vol
            + '<details class="studies" id="woordstudies"><summary>' + tw('Woordstudies', 'Word studies') + f' ({len(entries)})</summary>\n'
            '<p class="uitleg">' + tw(
                'Uitgewerkte pagina\'s van een kleiner aantal woorden, ingedeeld in groepen, met mogelijke vertalingen en lexicontekst.',
                'Worked-out pages for a smaller number of words, arranged in groups, with possible translations and lexicon text.') + '</p>\n'
            + ('<h2>' + tw('Per bijbelgedeelte', 'By passage') + '</h2>\n<ul class="woorden">\n' + '\n'.join(overzicht)
               + '\n</ul>\n<h2>' + tw('Alle woordstudies', 'All word studies') + '</h2>\n' if overzicht else '')
            + '<ul class="woorden">\n' + '\n'.join(items) + '\n</ul></details>')
    open(os.path.join(out_dir, 'index.html'), 'w', encoding='utf-8').write(page('Concordantie', body, concordantie_vol.CSS + gids.CSS))
    print(f'gezet: concordantie ({len(entries)} woorden)')


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    build(os.path.join(here, 'concordantie'), os.path.join(here, 'docs', 'concordantie'))
