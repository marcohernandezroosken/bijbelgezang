"""Vertaalgids in de concordantie (Marco 27 dec. 2026).

De pagina docs/concordantie/vertaalgids.html = de tekst van concordantie/vertaalgids.md (uitgangspunten, tweetalig) met op
de plaats van {weergaven} en {uitdrukkingen} de tabellen "Vaste weergaven" en "Vaste uitdrukkingen" uit VERTAALMANIFEST.md
(§ 4). Het manifest is daarvoor de enige bron: een nieuwe keuze daar komt bij de volgende bouw vanzelf op de pagina, bij het
woord in de volledige concordantie en op de woordstudie. Interne aantekeningen ("(Marco 26 dec.)", "(zie § 5)") vallen weg.
"""
import html
import os
import re
import unicodedata

MANIFEST = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'VERTAALMANIFEST.md')

CSS = """
.gids{list-style:none;padding:0}
.conc .gids li{margin:0;padding:.55em 0;border-bottom:1px solid var(--line)}
.gids .kop{display:flex;flex-wrap:wrap;gap:0 .8em;align-items:baseline}
.gids .kop [lang=grc]{color:var(--accent);font-size:1.12em;font-weight:600}
.conc .gids .kop [lang=grc] a{text-decoration:none}
.conc .gids .kop [lang=grc] a:hover{text-decoration:underline}
.gids .anders,.gids .plaats,.keuze .anders,.keuze .plaats{display:block;color:var(--mute);font-size:.88em;margin-top:.1em}
.conc .gids .plaats a,.conc .keuze .plaats a{text-decoration:none;white-space:nowrap}
.conc .gids .plaats a:hover,.conc .keuze .plaats a:hover{text-decoration:underline}
.keuze{margin:.8em 0 1.2em;padding:.6em .9em;border:1px solid var(--line);border-radius:10px}
.keuze .kopje{display:block;color:var(--mute);font-size:.82em}
.conc .keuze a{color:var(--accent)}
.conc .gidslink{text-align:center;margin:0 0 1.1em}
"""

# boekafkorting in het manifest -> slug van de lezer; een onbekende afkorting blijft gewone tekst
BOEK = {'Gen': 'genesis', 'Ex': 'exodus', 'Lev': 'leviticus', 'Num': 'numeri', 'Deut': 'deuteronomium', 'Ps': 'psalmen',
        'Spr': 'spreuken', 'Pred': 'prediker', 'Hgl': 'hooglied', 'Job': 'job', 'Jes': 'jesaja', 'Jer': 'jeremia',
        'Ezech': 'ezechiel', 'Dan': 'daniel', 'Mt': 'matteus', 'Mk': 'marcus', 'Lk': 'lucas', 'Joh': 'johannes',
        'Hand': 'handelingen', 'Rom': 'romeinen', '1 Kor': '1-korintiers', '2 Kor': '2-korintiers', 'Gal': 'galaten',
        'Ef': 'efeziers', 'Fil': 'filippenzen', 'Kol': 'kolossenzen', 'Hebr': 'hebreeen', 'Jak': 'jakobus',
        '1 Petr': '1-petrus', '2 Petr': '2-petrus', '1 Joh': '1-johannes', 'Jud': 'judas', 'Op': 'openbaring'}


def nfc(s):
    return unicodedata.normalize('NFC', s)


def schoon(s):
    return re.sub(r'\s*\((?:zie §|Marco|aanname)[^)]*\)', '', s).strip()


def lees():
    """-> (weergaven, uitdrukkingen); een rij = dict(grieks, weergave, anders, plaatsen)."""
    text = open(MANIFEST, encoding='utf-8').read()
    m = re.search(r'^## 4\..*?(?=^## )', text, re.S | re.M)
    assert m, 'VERTAALMANIFEST.md: § 4 (tabel met vaste weergaven) niet gevonden'
    delen = m.group(0).split('### Vaste uitdrukkingen')
    assert len(delen) == 2, 'VERTAALMANIFEST.md: kop "Vaste uitdrukkingen" niet gevonden in § 4'
    uit = []
    for deel, n in zip(delen, (4, 3)):
        rijen = []
        for line in deel.splitlines():
            if not line.startswith('|') or re.match(r'\|\s*(Grieks|-+)\s*\|', line):
                continue
            c = [schoon(x) for x in line.strip().strip('|').split('|')]
            assert len(c) == n, f'VERTAALMANIFEST.md: rij met {len(c)} in plaats van {n} kolommen: {line}'
            rijen.append(dict(grieks=nfc(c[0]), weergave=c[1], anders=c[2] if n == 4 else '', plaatsen=c[-1]))
        uit.append(rijen)
    return uit


def woorden(rij):
    """De Griekse woorden van een rij: 'λόγια (τά)' -> ['λόγια']; uitdrukkingen van meer woorden doen niet mee."""
    ws = [w.strip() for w in re.sub(r'\([^)]*\)', '', rij['grieks']).split('/')]
    return [w for w in ws if w and ' ' not in w]


def lemma(w, nr, vormen, kaal):
    """Woord uit het manifest -> lemma in de volledige concordantie, of None."""
    for x in (w, w[:1].lower() + w[1:], *actief(w)):
        if x in nr:
            return x
    c = vormen.get(kaal(w))                          # verbogen vorm: ἔθνη, πέποιθα
    return c.most_common(1)[0][0] if c else None


def actief(w):
    """ἐξομολογέομαι -> ἐξομολογέω (sommige lemmalijsten hebben de actieve vorm)."""
    return [nfc(w[:-4] + 'ω')] if w.endswith('ομαι') else []


def plaatsen(s, taal):
    """'Ps 9:6, 37; 18:10' met links naar de Bijbel; taal nl of en."""
    from concordantie import BOEK_EN
    map_ = '../lezer/' if taal == 'nl' else '../en/bible/'
    boek = hfst = None
    uit = []
    for t in re.split(r'((?:[1-4] )?[A-Z][a-z]+ (?=\d)|\([^)]*\)|\d+(?::\d+)?(?:–\d+)?|;)', s):
        m = re.fullmatch(r'(\d+)(?::(\d+))?(–\d+)?', t)
        if t == ';':
            hfst = None
        elif re.fullmatch(r'(?:[1-4] )?[A-Z][a-z]+ ', t):
            boek, hfst = t.strip(), None
            if taal == 'en':
                t = BOEK_EN.get(boek, boek) + ' '
        elif m and boek in BOEK:
            a, v, _ = m.groups()
            if v:
                hfst = a
            elif hfst:
                a, v = hfst, a
            t = f'<a href="{map_}{BOEK[boek]}-{a}.html{"#v" + v if v else ""}">{t}</a>'
        elif t.startswith('(') and re.match(r'\((?:[1-4] )?[A-Z][a-z]+ \d', t):
            t = '(' + plaatsen(t[1:-1], taal) + ')'
        else:
            t = html.escape(t, quote=False)
            if taal == 'en':
                t = t.replace('overal', 'throughout').replace('e.v.', 'ff.').replace('Zaligsprekingen', 'Beatitudes')
        uit.append(t)
    return ''.join(uit)


def rest(rij):
    from concordantie import inline, tw
    h = f'<span class="anders" lang="nl">{inline(rij["anders"])}</span>' if rij['anders'] else ''
    p = rij['plaatsen']
    return h + (f'<span class="plaats">{tw(plaatsen(p, "nl"), plaatsen(p, "en"))}</span>' if p else '')


def keuze(rij):
    """Het vak bij een woord in de concordantie of op een woordstudie."""
    from concordantie import inline, tw
    return ('<div class="keuze"><span class="kopje">' + tw('Vaste weergave in deze vertaling', 'Fixed rendering in this Dutch translation')
            + ' · <a href="vertaalgids.html">' + tw('Vertaalgids', 'Translation guide') + '</a></span>'
            f'<span lang="grc">{html.escape(rij["grieks"])}</span>: <b lang="nl">{inline(rij["weergave"])}</b>{rest(rij)}</div>')


def bij_studie(woord):
    """Vakken voor de woordstudie van dit lemma ('' als het manifest niets over het woord zegt)."""
    w = nfc(woord)
    return ''.join(keuze(r) for r in lees()[0] if any(w in (x, *actief(x)) for x in woorden(r)))


def koppel(nr, vormen, kaal):
    """{lemma: html} voor de volledige concordantie."""
    uit = {}
    for r in lees()[0]:
        gezien = set()
        for w in woorden(r):
            x = lemma(w, nr, vormen, kaal)
            if x is None:
                print(f'  let op: {w} uit VERTAALMANIFEST.md staat niet in de volledige concordantie')
            elif x not in gezien:
                gezien.add(x)
                uit[x] = uit.get(x, '') + keuze(r)
    return uit


def lijst(rijen, nr, vormen, kaal, sorteer=False):
    from concordantie import inline
    from urllib.parse import quote
    if sorteer:
        rijen = sorted(rijen, key=lambda r: kaal(re.split(r'[ /]', r['grieks'])[0]))
    uit = []
    for r in rijen:
        g = html.escape(r['grieks'])
        for w in woorden(r):
            x = lemma(w, nr, vormen, kaal)
            if x:
                g = g.replace(html.escape(w), f'<a href="index.html#{quote(x)}">{html.escape(w)}</a>', 1)
        uit.append(f'<li><span class="kop"><span lang="grc">{g}</span><b lang="nl">{inline(r["weergave"])}</b></span>{rest(r)}</li>')
    return '<ul class="gids">\n' + '\n'.join(uit) + '\n</ul>'


def pagina(body, nr, vormen, kaal):
    """Zet de tabellen en de ankers in de HTML van concordantie/vertaalgids.md."""
    from concordantie import tw
    body = body.replace('<h1>Vertaalgids</h1>', '<h1>' + tw('Vertaalgids', 'Translation guide') + '</h1>', 1)
    weer, uitd = lees()
    for sleutel, h in (('weergaven', lijst(weer, nr, vormen, kaal, True)), ('uitdrukkingen', lijst(uitd, nr, vormen, kaal))):
        assert f'<p>{{{sleutel}}}</p>' in body, f'concordantie/vertaalgids.md: regel {{{sleutel}}} ontbreekt'
        body = body.replace(f'<p>{{{sleutel}}}</p>', h)
    for kop, anker in (('Uitgangspunten', 'uitgangspunten'), ('Vaste weergaven', 'weergaven'), ('Vaste uitdrukkingen', 'uitdrukkingen')):
        body = body.replace(f'<h2><span class="l-nl" lang="nl">{kop}<', f'<h2 id="{anker}"><span class="l-nl" lang="nl">{kop}<', 1)
    return body
