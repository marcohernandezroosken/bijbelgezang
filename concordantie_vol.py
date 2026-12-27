#!/usr/bin/env python3
"""Volledige concordantie (Marco 27 dec. 2026): elk Grieks woord van de Septuaginta (Brenton), het Nieuwe Testament (Nestle 1904)
en Enoch, op één pagina (docs/concordantie/index.html), alle vindplaatsen gesorteerd op deel van de Bijbel. Geen indeling op
betekenis en geen AI: de lemma's staan in bronnen/grieks/lemma/ (gemaakt met tools/concordantie_lemmas.py).

build() (aangeroepen door concordantie.py) schrijft
  data/index.json    boeken, lemma's, omschrijvingen en per boek de lemmanummers van elk woord (base 36; vers per regel)
  data/vormen.json   woordvorm zonder accenten -> lemmanummers (voor zoeken op een verbogen vorm)
  data/<slug>.json   per boek de verzen [c:v, Grieks, Engels], pas opgehaald als een boek wordt opengeklapt
  ../parse/<slug>.json  idem met de parse van elk woord (bronnen/grieks/parse/, tools/parse_bron.py) voor het venstertje in de lezer
  ../parse/_oms.json    {lemma: korte omschrijving}, voor hetzelfde venstertje
  ../lemma/<slug>.json  per boek {hoofdstuk: {vers: lemma's}}, voor de links vanuit de lezer (tools/lezer.js)
  concordantie.js    bron: tools/concordantie.js
en geeft de HTML van het zoekgedeelte terug, met (nr, vormen, kaal) om een woord bij zijn lemma te zoeken (concordantie_gids.py). Het n-de lemma van een vers hoort bij het n-de woord van de Griekse tekst.
"""
import collections
import html
import json
import os
import re
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
GR = os.path.join(HERE, 'bronnen', 'grieks')
LEMMA = os.path.join(GR, 'lemma')

# delen van de Bijbel: (sleutel, Nederlands, Engels, eerste boek); de volgorde van de boeken is die van lezer.py
DELEN = [('wet', 'De Wet', 'The Law', 'genesis'),
         ('geschiedenis', 'Geschiedenis', 'History', 'jozua'),
         ('wijsheid', 'Psalmen en wijsheid', 'Psalms and wisdom', 'psalmen'),
         ('profeten', 'Profeten', 'Prophets', 'hosea'),
         ('enoch', 'Enoch', 'Enoch', 'enoch'),
         ('evangelien', 'Evangeliën en Handelingen', 'Gospels and Acts', 'matteus'),
         ('brieven', 'Brieven', 'Epistles', 'romeinen'),
         ('openbaring', 'Openbaring', 'Revelation', 'openbaring')]

# boekcodes in _rahlfs.tsv (plaatsen die alleen in Rahlfs staan): code -> (Nederlands, Engels)
RAHLFS = {'JoshA': ('Joz (A)', 'Josh (A)'), 'JudgA': ('Richt (A)', 'Judg (A)'), 'TobS': ('Tob (S)', 'Tob (S)'),
          'DanOG': ('Dan (OG)', 'Dan (OG)'), 'SusOG': ('Sus (OG)', 'Sus (OG)'), 'BelOG': ('Bel (OG)', 'Bel (OG)'),
          'PsSol': ('Psalmen van Salomon', 'Psalms of Salomon'), 'Odes': ('Oden', 'Odes')}

CSS = """
.cv-zoek{display:flex;gap:.6em;margin:0 0 .7em}
.cv-zoek input{flex:1;min-width:0;font:inherit;font-size:1.1em;padding:.5em .9em;border:1px solid var(--line);border-radius:999px;
 background:var(--paper);color:var(--ink)}
.cv-zoek input:focus{outline:2px solid var(--accent);outline-offset:1px}
.cv-rij{display:flex;flex-wrap:wrap;gap:.3em;justify-content:center;margin:0 0 .7em}
.cv-rij button,.cv-meer,.cv-terug{font:inherit;color:var(--accent);background:none;border:1px solid var(--line);border-radius:999px;
 cursor:pointer;padding:.15em .7em}
.cv-rij.letters button{min-width:2.1em;padding:.15em .35em}
.cv-rij.filter button{font-size:.82em}
.cv-rij button[aria-pressed=true]{background:var(--accent);color:var(--paper);border-color:var(--accent)}
.cv-lijst{list-style:none;padding:0;margin:0}
.conc .cv-lijst li{margin:0;border-bottom:1px solid var(--line)}
.conc .cv-lijst a{display:flex;gap:.7em;align-items:baseline;padding:.42em .2em;text-decoration:none;color:var(--ink)}
.cv-lijst a:hover{background:rgba(var(--accent-rgb,140,43,31),.07)}
.cv-lijst b{color:var(--accent);font-size:1.12em;font-weight:600}
.cv-lijst .om{color:var(--mute);font-size:.88em;flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.cv-lijst .n{color:var(--mute);font-size:.82em;white-space:nowrap;margin-left:auto}
.cv-info{color:var(--mute);font-size:.88em;text-align:center;margin:.5em 0 .8em}
.cv-meer{display:block;margin:.9em auto;padding:.35em 1.2em}
.cv-terug{font-size:.85em}
.conc h2.cv-lemma{text-align:center;font-size:2em;border:0;margin:.5em 0 0;font-weight:600}
.cv-oms{text-align:center;margin:.1em 0 .2em!important}
.cv-deel{border-top:1px solid var(--line);margin:0}
.cv-deel:last-of-type{border-bottom:1px solid var(--line)}
.cv-deel>summary{cursor:pointer;padding:.55em 0;font-size:1.12em;font-weight:600;color:var(--accent)}
.cv-boek{margin:0 0 .3em .9em}
.cv-boek>summary{cursor:pointer;padding:.3em 0}
.cv-deel summary .n{color:var(--mute);font-weight:400;font-size:.85em;margin-left:.4em}
.conc .cv-verzen{margin:.3em 0 .8em}
.conc .cv-verzen li a.ref{color:var(--accent);font-family:system-ui,-apple-system,"Segoe UI",sans-serif;font-size:.85em;
 font-weight:700;text-decoration:none;white-space:nowrap;margin-right:.4em}
.conc .cv-verzen li a.ref:hover{text-decoration:underline}
.cv-verzen .gr b{color:var(--accent);font-weight:700}
.cv-rahlfs{font-size:.9em;line-height:1.6;margin:.3em 0 .8em .9em}
.studies{margin:2.4em 0 0;border-top:1px solid var(--line)}
.studies>summary{cursor:pointer;padding:.6em 0;color:var(--accent);font-weight:600}
.cv-bron{margin:1.6em 0 0;font-size:.85em;color:var(--mute)}
.cv-bron summary{cursor:pointer;color:var(--accent)}
.cv-bron p{margin:.5em 0}
"""


def kaal(w):
    w = ''.join(c for c in unicodedata.normalize('NFD', w) if not unicodedata.combining(c))
    return re.sub(r'[^α-ωϲϛϟ]', '', w.lower().replace('ς', 'σ')).replace('ϲ', 'σ')


def b36(n):
    s = ''
    while True:
        n, r = divmod(n, 36)
        s = '0123456789abcdefghijklmnopqrstuvwxyz'[r] + s
        if not n:
            return s


def schrijf(path, txt):
    if not os.path.exists(path) or open(path, encoding='utf-8').read() != txt:
        open(path, 'w', encoding='utf-8').write(txt)


def js(x):
    return json.dumps(x, ensure_ascii=False, separators=(',', ':'))


def build(out_dir, studies):
    """studies = {lemma: slug} van de bestaande woordstudies."""
    import lezer
    data = os.path.join(out_dir, 'data')
    ldir = os.path.join(out_dir, 'lemma')
    os.makedirs(data, exist_ok=True)
    pdir = os.path.join(out_dir, 'parse')
    os.makedirs(ldir, exist_ok=True)
    os.makedirs(pdir, exist_ok=True)
    boeken, tel, vormen = [], collections.Counter(), collections.defaultdict(collections.Counter)
    deel = -1
    for d, lijst in (('lxx', lezer.LXX), ('nt', lezer.NT)):
        for naam, slug in lijst:
            f, fl = os.path.join(GR, d, slug + '.txt'), os.path.join(LEMMA, slug + '.txt')
            if not os.path.exists(f):
                continue
            if deel + 1 < len(DELEN) and DELEN[deel + 1][3] == slug:
                deel += 1
            chs = lezer.lees(f, fl)[1]
            fe = os.path.join(HERE, 'bronnen', 'engels', d, slug + '.txt')
            etitel, echs = lezer.lees(fe) if os.path.exists(fe) else (lezer.EN_LXX.get(slug, naam), {})
            etitel = lezer.NAAM[slug][1] if slug in lezer.NAAM else lezer.NAAM_EN_NT.get(slug, etitel)
            verzen, lem, per_h = [], [], {}
            for c, rij in chs.items():
                en = {v: t for v, t, _, _ in echs.get(c, [])}
                for v, tekst, lm, _ in rij:
                    e = en.get(v, '')
                    if slug in lezer.OPMAAK_EN:
                        e = re.sub(r'\[\^[^\]]*\]', '', e).replace('*', '')
                    ws = tekst.split()
                    lm = [unicodedata.normalize('NFC', x.replace('_', ' ')) for x in lm]
                    verzen.append([f'{c}:{v}', ' '.join(ws), e.strip()])
                    lem.append(lm)
                    per_h.setdefault(c, {})[v] = ' '.join(x.replace(' ', '_') for x in lm)
                    for w, x in zip(ws, lm):
                        if x != '-':
                            tel[x] += 1
                            vormen[kaal(w)][x] += 1
            schrijf(os.path.join(ldir, slug + '.json'), js(per_h))
            fp = os.path.join(GR, 'parse', slug + '.txt')        # tools/parse_bron.py; zelfde regels en woorden als de lemma's
            schrijf(os.path.join(pdir, slug + '.json'),
                    js({c: {v: ' '.join(lm) for v, _, lm, _ in rij} for c, rij in lezer.lees(f, fp)[1].items()}))
            boeken.append((slug, naam, etitel, deel, verzen, lem, len(chs)))
    assert deel == len(DELEN) - 1, 'niet elk deel van de Bijbel is gevonden'
    # plaatsen die alleen in de tekst van Rahlfs staan
    slugs = [b[0] for b in boeken]
    import concordantie_lemmas                       # tools/ staat op het pad (build.py)
    los = sorted(RAHLFS)
    ra = {}
    for line in open(os.path.join(LEMMA, '_rahlfs.tsv'), encoding='utf-8').read().splitlines():
        lm, refs = line.split('\t')
        per = collections.OrderedDict()
        for r in refs.split(' '):
            b, cv = r.split('_', 1)
            i = slugs.index(concordantie_lemmas.RAHLFS[b]) if b not in RAHLFS else -1 - los.index(b)
            per.setdefault(i, []).append(cv)
        ra[unicodedata.normalize('NFC', lm.replace('_', ' '))] = per
    # nummering: vaakst voorkomend eerst, dan zijn de nummers kort
    lemmas = sorted(set(tel) | set(ra), key=lambda x: (-tel[x], kaal(x), x))
    nr = {x: i for i, x in enumerate(lemmas)}
    oms, ook = {}, {}
    for line in open(os.path.join(LEMMA, '_woorden.tsv'), encoding='utf-8').read().splitlines():
        lm, d, _, al = line.split('\t')
        lm = unicodedata.normalize('NFC', lm.replace('_', ' '))
        if lm in nr:
            if d:
                oms[lm] = html.unescape(d)
            if al:
                ook[nr[lm]] = al
    schrijf(os.path.join(pdir, '_oms.json'), js(oms))
    # woordstudies: ook als het lemma daar iets anders gespeld is
    studie = {}
    for lm, slug in studies.items():
        x = lm if lm in nr else next((lemmas[i] for i, a in ook.items() if lm in a.split(' ')), None)
        if x is None:
            x = next((y for y in lemmas if kaal(y) == kaal(lm)), None)
        if x:
            studie[nr[x]] = slug
        else:
            print(f'  let op: woordstudie {lm} staat niet in de volledige concordantie')
    import concordantie_gids
    gids = concordantie_gids.koppel(nr, vormen, kaal)     # vertaalkeuzes uit VERTAALMANIFEST.md
    index = {'delen': [[k, nl, en] for k, nl, en, _ in DELEN],
             'boeken': [[s, nl, en, d, n] for s, nl, en, d, _, _, n in boeken],
             'rahlfs': [list(RAHLFS[k]) for k in los],
             'lemma': lemmas, 'oms': [oms.get(x, '') for x in lemmas], 'ook': ook, 'studie': studie,
             'gids': {nr[x]: h for x, h in gids.items()},
             'alleen': {nr[x]: [[i, ' '.join(v)] for i, v in per.items()] for x, per in ra.items()},
             'tekst': ['\n'.join(' '.join('' if x == '-' else b36(nr[x]) for x in lm) for lm in b[5]) for b in boeken]}
    schrijf(os.path.join(data, 'index.json'), js(index))
    schrijf(os.path.join(data, 'vormen.json'), js({k: [nr[x] for x, _ in c.most_common()] for k, c in sorted(vormen.items()) if k}))
    for b in boeken:
        schrijf(os.path.join(data, b[0] + '.json'), js(b[4]))
    schrijf(os.path.join(out_dir, 'concordantie.js'), open(os.path.join(HERE, 'tools', 'concordantie.js'), encoding='utf-8').read())
    n = sum(tel.values())
    zonder = sum(1 for x in lemmas if x.startswith('='))
    print(f'gezet: volledige concordantie ({n} woorden, {len(lemmas) - zonder} lemma\'s, {zonder} vormen zonder lemma)')
    return pagina(n, len(lemmas) - zonder), (nr, vormen, kaal)


def pagina(n, n_lemma):
    from concordantie import tw
    pnl, pen = (lambda x: f'{x:,}'.replace(',', '.')), (lambda x: f'{x:,}')
    bron_nl = [
        'Tekst: Septuaginta in de Griekse uitgave van Brenton (Londen, 1851; publiek domein), met alle deuterocanonieke boeken, '
        '3 en 4 Makkabeeën, het Gebed van Manasses en Psalm 151; Nieuwe Testament: Nestle 1904 (CC0); Enoch: de Griekse delen '
        '(hoofdstuk 1–32, 89 en 97–107; Online Critical Pseudepigrapha, CC BY 4.0).',
        'Engels: Brenton (Septuaginta), King James Version (Nieuwe Testament). Van 3 en 4 Makkabeeën is er geen Engelse tekst; bij Enoch '
        'is het Engels een voorlopige AI-vertaling uit het Grieks.',
        'Lemma\'s (woordenboekvormen): Septuaginta naar het Open Scriptures Septuagint Project (CC BY 4.0), dat de lemma\'s van CCAT '
        'bij de tekst van Rahlfs (1935) heeft verbeterd; Nieuwe Testament: Nestle 1904 (biblicalhumanities.org); woorden die daar niet in staan: '
        'de klassieke woordenlijst van het Classical Language Toolkit (MIT). Een woord zonder gevonden lemma staat onder zijn eigen '
        'vorm, bij "Zonder lemma". De lemma\'s zijn met de computer aan de tekst gekoppeld en niet per plaats nagelezen.',
        '"Alleen in de tekst van Rahlfs": plaatsen waar Rahlfs dit woord heeft en Brenton niet, met de versnummers van Rahlfs. '
        'Die tekst mag hier niet worden getoond.',
        'Korte Engelse omschrijvingen: Dodson (publiek domein) en Logeion/Perseus.']
    bron_en = [
        'Text: the Septuagint in Brenton\'s Greek edition (London, 1851; public domain), with all deuterocanonical books, 3 and 4 '
        'Maccabees, the Prayer of Manasses and Psalm 151; New Testament: Nestle 1904 (CC0); Enoch: the Greek portions (chapters 1–32, 89 '
        'and 97–107; Online Critical Pseudepigrapha, CC BY 4.0).',
        'English: Brenton (Septuagint), King James Version (New Testament). There is no English text for 3 and 4 Maccabees; the English '
        'of Enoch is a provisional AI translation from the Greek.',
        'Lemmas (dictionary forms): Septuagint after the Open Scriptures Septuagint Project (CC BY 4.0), which corrected the CCAT lemmas '
        'of Rahlfs\' text (1935); New Testament: Nestle 1904 (biblicalhumanities.org); words not found there: the classical word list of '
        'the Classical Language Toolkit (MIT). A word for which no lemma was found is listed under its own form, under "No lemma". The '
        'lemmas were linked to the text by computer and have not been proofread place by place.',
        '"Only in Rahlfs\' text": places where Rahlfs has this word and Brenton does not, with Rahlfs\' verse numbers. That text may '
        'not be shown here.',
        'Short English definitions: Dodson (public domain) and Logeion/Perseus.']
    return ('<p class="uitleg">' + tw(
        f'Alle {pnl(n)} woorden van de Griekse Bijbel onder {pnl(n_lemma)} woordenboekvormen, met elke vindplaats, op volgorde van de Bijbelboeken.',
        f'All {pen(n)} words of the Greek Bible under {pen(n_lemma)} dictionary forms, with every occurrence, in the order of the books of the Bible.')
        + '</p>\n<div id="cv">\n'
        '<form class="cv-zoek" role="search"><input id="cvq" type="search" autocomplete="off" autocapitalize="off" spellcheck="false" '
        'placeholder="λόγος, logos, word…" aria-label="Zoek een woord / Search a word"></form>\n'
        '<div id="cv-uit"><p class="cv-info">' + tw('De concordantie wordt geladen…', 'Loading the concordance…') + '</p></div>\n</div>\n'
        '<script src="concordantie.js" defer></script>\n'
        '<details class="cv-bron"><summary>' + tw('Bronnen en werkwijze', 'Sources and method') + '</summary>'
        + ''.join(tw(html.escape(a, quote=False), html.escape(b, quote=False), 'p') for a, b in zip(bron_nl, bron_en)) + '</details>\n')


if __name__ == '__main__':
    import sys
    sys.path.insert(0, os.path.join(HERE, 'tools'))
    import concordantie
    concordantie.build(os.path.join(HERE, 'concordantie'), os.path.join(HERE, 'docs', 'concordantie'))
