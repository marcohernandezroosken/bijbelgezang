#!/usr/bin/env python3
"""Eenmalig (of na een wijziging van de Griekse teksten): de parse (woordsoort, tijd, wijs, persoon, naamval ...) van elk Grieks
woord, voor het venstertje in de lezer (Marco 27 dec. 2026; tools/lezer.js).

Gebruik: python3 tools/parse_bron.py <map met de bronnen>
  <map>/n04   github.com/biblicalhumanities/Nestle1904     morph/Nestle1904.csv (CC0; analyse van M. A. Robinson en U. Sandborg-Petersen)
  <map>/osl   github.com/OpenScriptorium/lxx-morph         Septuaginta (Rahlfs) per woord, Seth Kushniryk (CC BY 4.0): het programma
              Morpheus, met de computer (deels AI) op zijn plaats gekozen. NIET de codes van CCAT: die mogen niet vrij worden verspreid.

Uitvoer: bronnen/grieks/parse/<slug>.txt, regel voor regel gelijk aan bronnen/grieks/lemma/<slug>.txt: `c:v<TAB>code ...`, één code per
woord; `-` = geen parse. Een code (velden met een punt ertussen; meer letters in een veld = de vorm kan beide zijn):
  N|A|T|M.<naamval NVAGD>.<getal SPD>.<geslacht MFN>[.C|.S]   zelfst. nw., bijv. nw. (C/S = trap), lidwoord, telwoord
  P.<persoon>.<naamval>.<getal>.<geslacht>     persoonlijk vnw.; ook Q (bezittelijk) en F (wederkerend); 0 = geen
  R|D|I|X|K|W|O.<naamval>.<getal>.<geslacht>   betrekkelijk, aanwijzend, vragend, onbepaald, hoeveelheid/hoedanigheid, wederkerig, ander vnw.
  V.<tijd PIFARL>.<genus AMP>[d].<wijs ISOMN>.<persoon><getal>     d = deponens (NT, en ἔσομαι)
  V.<tijd>.<genus>.P.<naamval>.<getal>.<geslacht>                  deelwoord
  E voorzetsel, C voegwoord, B bijwoord, Y partikel, J tussenwerpsel, H onverbuigbaar woord; NI onverbuigbare naam, MI telwoord
Twee of drie codes met `/` ertussen: het woord staat niet op dezelfde plaats in Rahlfs en de vorm kan elk daarvan zijn.

Werkwijze voor Brentons tekst: naast Rahlfs leggen zoals in concordantie_lemmas.py; een gelijk woord op dezelfde plaats krijgt de parse
van die plaats; anders de parse van dezelfde woordvorm elders in de Septuaginta of het NT (eerst bij hetzelfde lemma). Enoch staat
niet in Rahlfs en gaat helemaal langs de tweede weg.
"""
import collections
import csv
import glob
import json
import os
import re
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concordantie_lemmas import GR, kaal, lees, lijn, nfc, variant, vorm   # noqa: E402
from grieks_bron import NT   # noqa: E402

UIT = os.path.join(GR, 'parse')
OSL = dict(x.split(':') for x in (
    'genesis:genesis exodus:exodus leviticus:leviticus numbers:numeri deuteronomy:deuteronomium joshua-vaticanus-b:jozua '
    'judges-vaticanus-b:richteren ruth:ruth 1-samuel:1-samuel 2-samuel:2-samuel 1-kings:1-koningen 2-kings:2-koningen '
    '1-chronicles:1-kronieken 2-chronicles:2-kronieken 1-esdras:1-esdras 2-esdras:2-esdras esther-greek:esther judith:judit tobit:tobit '
    '1-maccabees:1-makkabeeen 2-maccabees:2-makkabeeen 3-maccabees:3-makkabeeen 4-maccabees:4-makkabeeen psalms-lxx:psalmen '
    'proverbs:spreuken ecclesiastes:prediker song-of-solomon:hooglied job-lxx:job wisdom:wijsheid sirach:sirach hosea:hosea amos:amos '
    'micah:micha joel:joel obadiah:obadja jonah:jona nahum:nahum habakkuk:habakuk zephaniah:sefanja haggai:haggai zechariah:zacharia '
    'malachi:maleachi isaiah:jesaja jeremiah-lxx:jeremia baruch:baruch lamentations:klaagliederen letter-of-jeremiah:brief-van-jeremia '
    'ezekiel:ezechiel susanna-theodotion:susanna daniel-theodotion:daniel bel-and-the-dragon-theodotion:bel').split())

SOORT = {'noun': 'N', 'proper noun': 'N', 'adjective': 'A', 'article': 'T', 'numeral': 'M', 'pronoun': 'O', 'verb': 'V', 'participle': 'V',
         'preposition': 'E', 'conjunction': 'C', 'adverb': 'B', 'particle': 'Y', 'interjection': 'J'}
VNW = {}
for k, ws in {'P': 'ἐγώ σύ ἡμεῖς ὑμεῖς αὐτός', 'Q': 'ἐμός σός ἡμέτερος ὑμέτερος ἴδιος', 'F': 'ἑαυτοῦ ἐμαυτοῦ σεαυτοῦ', 'R': 'ὅς ὅστις ὅσπερ',
              'D': 'οὗτος ἐκεῖνος ὅδε τοιοῦτος τοσοῦτος τηλικοῦτος', 'I': 'τίς ποῖος πόσος πότερος', 'X': 'τις', 'K': 'ὅσος οἷος ὁποῖος ἡλίκος',
              'W': 'ἀλλήλων'}.items():
    for w in ws.split():
        VNW[nfc(w)] = k
WOORD = {'masc': ('g', 'M'), 'masculine': ('g', 'M'), 'fem': ('g', 'F'), 'feminine': ('g', 'F'), 'neut': ('g', 'N'), 'neuter': ('g', 'N'),
         'nom': ('c', 'N'), 'nominative': ('c', 'N'), 'voc': ('c', 'V'), 'vocative': ('c', 'V'), 'acc': ('c', 'A'), 'accusative': ('c', 'A'),
         'gen': ('c', 'G'), 'genitive': ('c', 'G'), 'dat': ('c', 'D'), 'dative': ('c', 'D'),
         'sg': ('n', 'S'), 'singular': ('n', 'S'), 'pl': ('n', 'P'), 'plural': ('n', 'P'), 'dual': ('n', 'D'), 'du': ('n', 'D'),
         'pres': ('t', 'P'), 'present': ('t', 'P'), 'imperf': ('t', 'I'), 'impf': ('t', 'I'), 'imperfect': ('t', 'I'), 'fut': ('t', 'F'),
         'future': ('t', 'F'), 'aor': ('t', 'A'), 'aorist': ('t', 'A'), 'perf': ('t', 'R'), 'pf': ('t', 'R'), 'perfect': ('t', 'R'),
         'plup': ('t', 'L'), 'plpf': ('t', 'L'), 'plupf': ('t', 'L'), 'pluperfect': ('t', 'L'), 'futperf': ('t', 'R'),
         'act': ('v', 'A'), 'active': ('v', 'A'), 'mid': ('v', 'M'), 'middle': ('v', 'M'), 'pass': ('v', 'P'), 'passive': ('v', 'P'),
         'mp': ('v', 'MP'), 'ind': ('m', 'I'), 'indicative': ('m', 'I'), 'subj': ('m', 'S'), 'subjunctive': ('m', 'S'), 'opt': ('m', 'O'),
         'optative': ('m', 'O'), 'imperat': ('m', 'M'), 'imperative': ('m', 'M'), 'impv': ('m', 'M'), 'imp': ('m', 'M'), 'inf': ('m', 'N'),
         'infinitive': ('m', 'N'), 'ptc': ('m', 'P'), 'participle': ('m', 'P'), 'part': ('m', 'P'),
         '1st': ('p', '1'), '2nd': ('p', '2'), '3rd': ('p', '3'), '1': ('p', '1'), '2': ('p', '2'), '3': ('p', '3'),
         'comp': ('d', 'C'), 'comparative': ('d', 'C'), 'superl': ('d', 'S'), 'superlative': ('d', 'S'),
         'indeclform': ('x', 'x'), 'indecl': ('x', 'x')}
AUTOS = {'οσ': 'M', 'ου': 'MN', 'ω': 'MN', 'ον': 'M', 'οι': 'M', 'ουσ': 'M', 'οισ': 'MN', 'ων': 'MFN', 'η': 'F', 'ησ': 'F', 'ην': 'F',
         'αι': 'F', 'αισ': 'F', 'ασ': 'F', 'ο': 'N', 'α': 'N'}
onbekend = collections.Counter()


def orde(s, volg):
    return ''.join(x for x in volg if x in s)


def naamval(f, geslacht=True):
    """naamval.getal.geslacht; naast een nominativus wordt de gelijke vocativus niet apart genoemd"""
    c = orde(f.get('c', ''), 'NVAGD')
    if 'N' in c:
        c = c.replace('V', '')
    g = orde(f.get('g', ''), 'MFN')
    return f"{c}.{f.get('n', '')[:1]}.{g}" if c and f.get('n') else None


def genus(k, t, v, m):
    """'mid/pass' waar de vorm zelf het uitmaakt: aoristus en futurum op -θη- zijn passief, uitgangen als -μην en -το medium"""
    if v == 'MP' and t in 'AF':
        if t == 'A' and re.search('(μην|το|μεθα|σθε|σθαι|σθω|σθωσαν|μεν(οσ|οι|ου|ον|ων|η|ην|ησ|α|αι|ασ|ω|οισ|ουσ|αισ))$', k):
            return 'M'
        if re.search('θησ(ομαι|η|ει|εται|ομεθα|εσθε|ονται|εσθαι)$' if t == 'F' else
                     'θ(ην|ησ|η|ημεν|ητε|ησαν|ω|ωμεν|ωσι|ωσιν|ητι|ητω|ητωσαν|ηναι|εισ|εντ[α-ω]+|εισ[α-ω]+|εν|ειη|ειησαν)$', k):
            return 'P'
    return v


def osl_code(w, lm, pos, par):
    k, s = kaal(w), SOORT.get(pos)
    f = collections.defaultdict(str)
    for tok in re.split(r'[\s/,]+', (par or '').lower().strip()):
        if not tok:
            continue
        if tok not in WOORD:
            onbekend[tok] += 1
            continue
        a, b = WOORD[tok]
        f[a] += ''.join(x for x in b if x not in f[a])
    if f.get('t') and f.get('m'):
        s = 'V'
    if not s:
        return '-'
    if s == 'V':
        t, m, v = f['t'][:1], f['m'][:1], orde(f['v'], 'AMP')
        if not (t and m and v):
            return '-'
        v = 'Md' if t == 'F' and nfc(lm or '') == nfc('εἰμί') else genus(k, t, v, m)
        if m == 'N':
            return f'V.{t}.{v}.N'
        if m == 'P':
            q = naamval(f)
            return f'V.{t}.{v}.P.{q}' if q else '-'
        return f"V.{t}.{v}.{m}.{f['p'][:1]}{f['n'][:1]}" if f['p'] and f['n'] else '-'
    if s in 'ECBYJ':
        return s
    if s in 'NAOTM' and nfc(lm or '') in VNW and s != 'N':
        s = VNW[nfc(lm)]
    q = naamval(f)
    if s in 'PQF':
        p = f['p'][:1] or '0'
        if not q:
            return '-'
        if lm == nfc('αὐτός'):
            p, g = '3', AUTOS.get(k[3:] if k.startswith('αυτ') else '', '')
            if g and not f['g']:
                q += g
        return f'{s}.{p}.{q}'
    if q:
        return f'{s}.{q}' + (f".{f['d'][:1]}" if f['d'] and s == 'A' else '')
    if s == 'N' and not (par or '').strip():
        return 'NI' if pos == 'proper noun' or w[:1].isupper() else 'H'
    return 'MI' if s == 'M' else '-'


def nestle_code(tag, lm):
    p = tag.split('-')
    enkel = {'CONJ': 'C', 'COND': 'C', 'PRT': 'Y', 'PREP': 'E', 'ADV': 'B', 'INJ': 'J', 'ARAM': 'H', 'HEB': 'H'}
    if p[0] in enkel:
        return enkel[p[0]]
    if tag.startswith('N-PRI'):
        return 'NI'
    if tag.startswith('A-NUI'):
        return 'MI'
    if tag.startswith(('N-LI', 'N-OI')):
        return 'H'
    if p[0] == 'V':
        x = re.fullmatch(r'2?([PIFARLX])([AMPEDONQX])([ISOMNPR])', p[1])
        if not x:
            return '-'
        t, vc, m = x.groups()
        if 'X' in (t, vc):
            return '-'
        v = {'A': 'A', 'M': 'M', 'P': 'P', 'E': 'MP', 'D': 'Md', 'O': 'Pd', 'N': 'MPd', 'Q': 'A'}[vc]
        m = 'P' if m == 'R' else m
        if m == 'N':
            return f'V.{t}.{v}.N'
        if m == 'P':
            return f'V.{t}.{v}.P.{p[2][0]}.{p[2][1]}.{p[2][2]}'
        return f'V.{t}.{v}.{m}.{p[2][:2]}'
    s, q = p[0], p[1]
    if s in 'NAT':
        d = next((x for x in p[2:] if x in 'CS'), '') if s == 'A' else ''
        return f'{s}.{q[0]}.{q[1]}.{q[2]}' + (f'.{d}' if d else '')
    if s == 'S':                                  # 2SAPM: persoon en getal van de bezitter, dan het woord zelf
        return f'Q.{q[0]}.{q[2]}.{q[3]}.{q[4]}'
    soort = {'P': 'P', 'R': 'R', 'C': 'W', 'D': 'D', 'K': 'K', 'I': 'I', 'X': 'X', 'Q': 'K', 'F': 'F'}[s]
    pers = q[0] if q[0].isdigit() else ''
    q = q[1:] if pers else q
    if s == 'P' and not pers and nfc(lm) == nfc('αὐτός'):
        pers = '3'
    if soort in 'PF':
        return f'{soort}.{pers or 0}.{q[0]}.{q[1]}.{q[2:3]}'
    return f'{soort}.{q[0]}.{q[1]}.{q[2:3]}'


def binnen(a, b):
    """is code a een nauwkeuriger lezing van code b (N.N.S.N binnen N.NA.S.N)?"""
    x, y = a.replace('d', '').split('.'), b.replace('d', '').split('.')
    return len(x) == len(y) and all(set(p) <= set(q) for p, q in zip(x, y))


def kies(c):
    """de mogelijke parses van een woordvorm (Counter) -> één code, of hoogstens drie met / ertussen; None = te onzeker"""
    c = collections.Counter({k: n for k, n in c.items() if k != '-'})
    if not c:
        return None
    for a in sorted(c, key=len):
        ruim = [b for b in c if b != a and binnen(a, b)]
        if ruim:
            c[max(ruim, key=lambda b: c[b])] += c.pop(a)
    for a in sorted(c):                            # alleen het geslacht verschilt: samennemen
        h, _, g = a.rpartition('.')
        for b in sorted(c):
            if b != a and a in c and b in c and h.count('.') >= 2 and b.rpartition('.')[0] == h and set(g + b[-1]) <= set('MFN'):
                n = c.pop(a) + c.pop(b)
                a = f"{h}.{orde(g + b.rpartition('.')[2], 'MFN')}"
                g = a.rpartition('.')[2]
                c[a] += n
    tot = sum(c.values())
    beste = [k for k, n in c.most_common() if n >= .12 * tot]
    return '/'.join(beste) if len(beste) <= 3 else None


# aaneengeschreven woorden en vormen van Brenton die in geen van beide teksten staan (zonder accenten)
HAND = {w: c for c, ws in {
    'B': 'διατουτο διαπαντοσ τοπρωι εξεναντιασ χθεσ επιτοαυτο τοπροτερον διακενησ ινατι διατι καταβραχυ',
    'E': 'αναμεσον', 'C': 'πρινη ειπωσ'}.items() for w in ws.split()}
GETAL = re.compile('(δεκα|εικοσι|τριακοντα|τεσσαρακοντα|πεντηκοντα|εξηκοντα|εβδομηκοντα|ογδοηκοντα|εννενηκοντα)(δυο|πεντε|εξ|επτα|οκτω|εννεα)$')


def spelling(w):
    return variant(kaal(w).replace('λημφθ', 'ληφθ').replace('ωλεθρ', 'ωλοθρ').replace('εννενηκ', 'ενενηκ'))


ACC = {nfc(x) for x in 'εἰς διά κατά μετά παρά περί πρός ὑπέρ ὑπό ἐπί ἀνά'.split()}


def na_voorzetsel(codes, lemmas):
    """onzijdig 'nominativus of accusativus' direct na een voorzetsel met de accusativus is accusativus (ook lidwoord + naamwoord)"""
    actief = False
    for i, c in enumerate(codes):
        if c == 'E':
            actief = lemmas[i] in ACC
            continue
        m = re.fullmatch(r'(T|N|A|M)\.NA\.(.*)', c)
        if actief and m:
            codes[i] = f'{m.group(1)}.A.{m.group(2)}'
            actief = m.group(1) != 'N'
        else:
            actief = False
    return codes


def main(src):
    lem = {os.path.basename(f)[:-4]: [(r, [nfc(x) for x in l.split()]) for r, l in (y.split('\t') for y in open(f, encoding='utf-8').read().splitlines())]
           for f in glob.glob(os.path.join(GR, 'lemma', '*.txt'))}
    br = {os.path.basename(f)[:-4]: lees(f) for f in sorted(glob.glob(os.path.join(GR, 'lxx', '*.txt')))}
    nt = {os.path.basename(f)[:-4]: lees(f) for f in sorted(glob.glob(os.path.join(GR, 'nt', '*.txt')))}
    FL, F, K, KV = (collections.defaultdict(collections.Counter) for _ in range(4))

    def leer(w, lm, code):
        FL[vorm(w), lm][code] += 1
        F[vorm(w)][code] += 1
        K[kaal(w)][code] += 1
        KV[spelling(w)][code] += 1
    res, NTV = {}, collections.defaultdict(collections.Counter)      # NTV: vormen uit het NT, voor verbogen namen
    # ---- NT ----
    per = collections.defaultdict(list)
    with open(os.path.join(src, 'n04', 'morph', 'Nestle1904.csv'), encoding='utf-8-sig') as f:
        r = csv.reader(f, delimiter='\t')
        next(r)
        for row in r:
            b, cv = row[0].split(' ')
            per[NT[b], cv].append((nfc(row[1]), nestle_code(row[2], row[5])))
    for s, ls in nt.items():
        res[s] = []
        for (ref, ws, _), (_, lm) in zip(ls, lem[s]):
            x = per[s, ref]
            assert [kaal(w) for w, _ in x] == [kaal(w) for w in ws], (s, ref)
            res[s].append([c for _, c in x])
            for w, l, (_, c) in zip(ws, lm, x):
                leer(w, l, c)
                NTV[vorm(w)][c] += 1
    # ---- Rahlfs ----
    ra = {}
    alles = [os.path.basename(f)[:-5] for f in glob.glob(os.path.join(src, 'osl', 'db', 'seeds', 'lxx_morph', '*.json'))]
    for b in sorted(x for x in alles if not x.endswith('.auto') and not x.startswith('_')):
        ts = []
        for v in json.load(open(os.path.join(src, 'osl', 'db', 'seeds', 'lxx_morph', b + '.json'), encoding='utf-8')):
            ws = v['words']
            cs = [osl_code(nfc(w['surface']), nfc(w.get('lemma') or ''), w.get('pos'), w.get('parsing')) for w in ws]
            ts += [(nfc(w['surface']), nfc(w.get('lemma') or ''), c) for w, c in zip(ws, cs)]
        ra[b] = ts
        for w, l, c in ts:
            if kaal(w):
                leer(w, l, c)
    jobs = [(s, [kaal(w) for _, ws, _ in br[s] for w in ws], [kaal(t[0]) for t in ra[b]]) for b, s in OSL.items()]
    jobs.sort(key=lambda j: -len(j[1]))
    with ProcessPoolExecutor() as ex:
        M = dict(ex.map(lijn, jobs))
    boek = {s: b for b, s in OSL.items()}
    stat, geen, tot = collections.defaultdict(collections.Counter), collections.Counter(), collections.Counter()
    for s, ls in br.items():
        i, res[s] = 0, []
        for (ref, ws, _), (r2, lm) in zip(ls, lem[s]):
            assert ref == r2 and len(ws) == len(lm), (s, ref)
            rij = []
            for w, l in zip(ws, lm):
                j = M.get(s, {}).get(i)
                i += 1
                code, stap = None, 'geen'
                if l == '-' or not kaal(w):
                    code, stap = '-', 'leeg'
                elif j is not None and kaal(ra[boek[s]][j][0]) == kaal(w) and ra[boek[s]][j][2] != '-':
                    code, stap = ra[boek[s]][j][2], 'plaats'
                elif kaal(w) in HAND or GETAL.match(kaal(w)):
                    code, stap = HAND.get(kaal(w), 'MI'), 'lijst'
                else:
                    for tab, key, st in ((FL, (vorm(w), l), 'vorm+lemma'), (F, vorm(w), 'vorm'), (K, kaal(w), 'kaal'), (KV, spelling(w), 'spelling')):
                        if key in tab and len(kaal(w)) > (2 if st == 'spelling' else 0):
                            code = kies(tab[key])
                            if code:
                                stap = st
                                break
                if code == 'NI' and any('.' in x for x in NTV.get(vorm(w), ())):     # Ἰούδα, Μανασσῆ: in het NT wel verbogen
                    code = kies(NTV[vorm(w)]) or code
                if not code:
                    code = '-'
                    geen[w] += 1
                stat[s][stap] += 1
                rij.append(code)
            res[s].append(na_voorzetsel(rij, lm))
    os.makedirs(UIT, exist_ok=True)
    for s, rows in res.items():
        ls = br.get(s) or nt[s]
        assert len(ls) == len(rows)
        with open(os.path.join(UIT, s + '.txt'), 'w', encoding='utf-8') as f:
            for (ref, ws, _), r in zip(ls, rows):
                assert len(ws) == len(r), (s, ref)
                f.write(ref + '\t' + ' '.join(r) + '\n')
    for s in sorted(stat):
        n = sum(stat[s].values())
        tot.update(stat[s])
        print(f"{s:20} {n:6} " + ' '.join(f'{k} {100 * v / n:.1f}%' for k, v in stat[s].most_common()))
    print('Septuaginta', dict(tot), 'onbekend:', onbekend.most_common(40))
    print('zonder parse', len(geen), sum(geen.values()), geen.most_common(80))


if __name__ == '__main__':
    main(sys.argv[1])
