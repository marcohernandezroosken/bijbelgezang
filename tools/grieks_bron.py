#!/usr/bin/env python3
"""Eenmalig: maakt de Griekse leesteksten voor de lezer (lezer.py) in bronnen/grieks/.

  LXX: de Griekse tekst van Brentons uitgave (1851, publiek domein), uit de XeTeX-bestanden van ebible.org
       (grcbrent_xetex, ook in github.com/mrgreekgeek/Brenton-LXX-Latex-print-project).
       NIET Rahlfs: die digitale tekst (CCAT) mag niet in zijn geheel worden verspreid.
  NT : Nestle 1904 met lemma's (biblicalhumanities, CC0), morph/Nestle1904.csv.

Gebruik: python3 tools/grieks_bron.py <map grcbrent_xetex> <Nestle1904.csv>

Uitvoer per boek bronnen/grieks/<lxx|nt>/<slug>.txt:
  regel 1   `# <Griekse titel>`
  `¶`       nieuwe alinea
  `c:v<TAB>tekst`                      (LXX)
  `c:v<TAB>woord woord ...<TAB>lemma lemma ...`   (NT; evenveel lemma's als woorden)
"""
import csv
import os
import re
import sys

import unicodedata

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, 'bronnen', 'grieks')

# ebible-code -> slug (gelijk aan bijbel.py waar het boek daar ook staat)
LXX = {'GEN': 'genesis', 'EXO': 'exodus', 'LEV': 'leviticus', 'NUM': 'numeri', 'DEU': 'deuteronomium',
       'JOS': 'jozua', 'JDG': 'richteren', 'RUT': 'ruth', '1SA': '1-samuel', '2SA': '2-samuel',
       '1KI': '1-koningen', '2KI': '2-koningen', '1CH': '1-kronieken', '2CH': '2-kronieken',
       '1ES': '1-esdras', 'EZR': '2-esdras', 'ESG': 'esther', 'JDT': 'judit', 'TOB': 'tobit',
       '1MA': '1-makkabeeen', '2MA': '2-makkabeeen', '3MA': '3-makkabeeen', '4MA': '4-makkabeeen',
       'PSA': 'psalmen', 'MAN': 'gebed-van-manasse', 'PRO': 'spreuken', 'ECC': 'prediker', 'SNG': 'hooglied',
       'JOB': 'job', 'WIS': 'wijsheid', 'SIR': 'sirach', 'HOS': 'hosea', 'AMO': 'amos', 'MIC': 'micha',
       'JOL': 'joel', 'OBA': 'obadja', 'JON': 'jona', 'NAM': 'nahum', 'HAB': 'habakuk', 'ZEP': 'sefanja',
       'HAG': 'haggai', 'ZEC': 'zacharia', 'MAL': 'maleachi', 'ISA': 'jesaja', 'JER': 'jeremia',
       'BAR': 'baruch', 'LAM': 'klaagliederen', 'LJE': 'brief-van-jeremia', 'EZK': 'ezechiel',
       'SUS': 'susanna', 'DAG': 'daniel', 'BEL': 'bel'}
NT = {'Matt': 'matteus', 'Mark': 'marcus', 'Luke': 'lucas', 'John': 'johannes', 'Acts': 'handelingen',
      'Rom': 'romeinen', '1Cor': '1-korintiers', '2Cor': '2-korintiers', 'Gal': 'galaten', 'Eph': 'efeziers',
      'Phil': 'filippenzen', 'Col': 'kolossenzen', '1Thess': '1-tessalonicenzen', '2Thess': '2-tessalonicenzen',
      '1Tim': '1-timoteus', '2Tim': '2-timoteus', 'Titus': 'titus', 'Phlm': 'filemon', 'Heb': 'hebreeen',
      'Jas': 'jakobus', '1Pet': '1-petrus', '2Pet': '2-petrus', '1John': '1-johannes', '2John': '2-johannes',
      '3John': '3-johannes', 'Jude': 'judas', 'Rev': 'openbaring'}


NT_TITEL = dict(zip(NT, ['ΚΑΤΑ ΜΑΘΘΑΙΟΝ', 'ΚΑΤΑ ΜΑΡΚΟΝ', 'ΚΑΤΑ ΛΟΥΚΑΝ', 'ΚΑΤΑ ΙΩΑΝΗΝ', 'ΠΡΑΞΕΙΣ ΑΠΟΣΤΟΛΩΝ',
    'ΠΡΟΣ ΡΩΜΑΙΟΥΣ', 'ΠΡΟΣ ΚΟΡΙΝΘΙΟΥΣ Α', 'ΠΡΟΣ ΚΟΡΙΝΘΙΟΥΣ Β', 'ΠΡΟΣ ΓΑΛΑΤΑΣ', 'ΠΡΟΣ ΕΦΕΣΙΟΥΣ',
    'ΠΡΟΣ ΦΙΛΙΠΠΗΣΙΟΥΣ', 'ΠΡΟΣ ΚΟΛΟΣΣΑΕΙΣ', 'ΠΡΟΣ ΘΕΣΣΑΛΟΝΙΚΕΙΣ Α', 'ΠΡΟΣ ΘΕΣΣΑΛΟΝΙΚΕΙΣ Β',
    'ΠΡΟΣ ΤΙΜΟΘΕΟΝ Α', 'ΠΡΟΣ ΤΙΜΟΘΕΟΝ Β', 'ΠΡΟΣ ΤΙΤΟΝ', 'ΠΡΟΣ ΦΙΛΗΜΟΝΑ', 'ΠΡΟΣ ΕΒΡΑΙΟΥΣ', 'ΙΑΚΩΒΟΥ',
    'ΠΕΤΡΟΥ Α', 'ΠΕΤΡΟΥ Β', 'ΙΩΑΝΟΥ Α', 'ΙΩΑΝΟΥ Β', 'ΙΩΑΝΟΥ Γ', 'ΙΟΥΔΑ', 'ΑΠΟΚΑΛΥΨΙΣ ΙΩΑΝΟΥ']))


def lxx(src):
    os.makedirs(os.path.join(OUT, 'lxx'), exist_ok=True)
    for code, slug in LXX.items():
        t = open(os.path.join(src, f'{code}_src.tex'), encoding='utf-8-sig').read()
        m = re.search(r'\\ShortTitle\{([^}]*)\}', t)
        title = m.group(1).strip() if m else code
        out = [f'# {title}']
        ch, v, cur = '1', None, []

        def flush():
            if v is not None and cur:
                txt = re.sub(r'\s+', ' ', ' '.join(cur)).strip()
                if txt:
                    out.append(f'{ch}:{v}\t{txt}')
        # alleen de tekst na de titel
        body = t[t.find('\\par }'):] if '\\par }' in t else t
        for tok in re.finditer(r'\\(PsalmChap|Chap|ChapOne)\{(\d+)\}|\\OneChap\b|\\(VS|VerseOne)\{([^}]+)\}'
                               r'|\\par\b|\\(PP|D|MM|IS|IP|SH|MT|NormalFont)\b|([^\\]+)', body):
            if tok.group(1):
                flush(); cur = []; ch, v = tok.group(2), None
            elif tok.group(0).startswith('\\OneChap'):
                flush(); cur = []; ch, v = '1', None
            elif tok.group(3):
                flush(); cur = []; v = tok.group(4)
            elif tok.group(0) == '\\par':
                flush(); cur = []
                if out[-1] != '¶':
                    out.append('¶')
            elif tok.group(6):
                s = tok.group(6).replace('{', ' ').replace('}', ' ')
                if v is None:
                    if s.strip():       # tekst vóór het eerste versnummer (proloog, opschrift): vers 0
                        v = '0'
                    else:
                        continue
                cur.append(s)
        flush()
        while out and out[-1] == '¶':
            out.pop()
        # dubbele ¶ en ¶ direct na de titel opruimen
        clean = []
        for line in out:
            if line == '¶' and (not clean or clean[-1] == '¶' or clean[-1].startswith('# ')):
                continue
            clean.append(line)
        open(os.path.join(OUT, 'lxx', slug + '.txt'), 'w', encoding='utf-8').write('\n'.join(clean) + '\n')


def nt(csv_path):
    os.makedirs(os.path.join(OUT, 'nt'), exist_ok=True)
    books = {}
    with open(csv_path, encoding='utf-8-sig') as f:
        r = csv.reader(f, delimiter='\t')
        next(r)
        for row in r:
            b, cv = row[0].split(' ')
            books.setdefault(b, {}).setdefault(cv, []).append((row[1], re.sub(r'\s*\(.*?\)', '', unicodedata.normalize('NFC', row[5])).strip().replace(' ', '_')))
    for b, slug in NT.items():
        out = ['# ' + NT_TITEL[b]]
        for cv, words in books[b].items():
            out.append(cv + '\t' + ' '.join(w for w, _ in words) + '\t' + ' '.join(l for _, l in words))
        open(os.path.join(OUT, 'nt', slug + '.txt'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')


if __name__ == '__main__':
    lxx(sys.argv[1])
    nt(sys.argv[2])
