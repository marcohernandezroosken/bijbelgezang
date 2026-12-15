#!/usr/bin/env python3
"""Eenmalig: maakt de Engelse teksten voor de parallelle lezer (lezer.py) in bronnen/engels/.

  LXX: Brentons Engelse vertaling van de Septuaginta (1851, publiek domein), uit
       github.com/ctatum20/brenton-septuagint-data (_complete_brenton.json).
       Zelfde uitgave als het Grieks in bronnen/grieks/lxx/, dus dezelfde versindeling. Onderverzen die in het
       Engels midden in een vers staan (Esther 1:1b ...) worden gesplitst als het Grieks dat vers ook heeft.
       Brenton heeft geen Engelse 3 en 4 Makkabeeën: die boeken blijven zonder Engels.
  NT : King James Version (1611/1769, publiek domein buiten het VK), uit github.com/aruljohn/Bible-kjv.

Gebruik: python3 tools/engels_bron.py <_complete_brenton.json> <map Bible-kjv>

Uitvoer per boek bronnen/engels/<lxx|nt>/<slug>.txt:
  regel 1  `# <Engelse boeknaam>`
  `c:v<TAB>tekst`
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, 'bronnen', 'engels')

LXX = {'Genesis': 'genesis', 'Exodus': 'exodus', 'Leviticus': 'leviticus', 'Numbers': 'numeri',
       'Deuteronomy': 'deuteronomium', 'Joshua': 'jozua', 'Judges': 'richteren', 'Ruth': 'ruth',
       'I Samuel': '1-samuel', 'II Samuel': '2-samuel', 'I Kings': '1-koningen', 'II Kings': '2-koningen',
       'I Chronicles': '1-kronieken', 'II Chronicles': '2-kronieken', 'I Esdras': '1-esdras', 'Ezra': '2-esdras',
       'Esther (Greek)': 'esther', 'Judith': 'judit', 'Tobit': 'tobit', 'I Maccabees': '1-makkabeeen',
       'II Maccabees': '2-makkabeeen', 'Psalms': 'psalmen', 'Prayer of Manasseh': 'gebed-van-manasse',
       'Proverbs': 'spreuken', 'Ecclesiastes': 'prediker', 'Song of Songs': 'hooglied', 'Job': 'job',
       'Wisdom of Solomon': 'wijsheid', 'Sirach': 'sirach', 'Hosea': 'hosea', 'Amos': 'amos', 'Micah': 'micha',
       'Joel': 'joel', 'Obadiah': 'obadja', 'Jonah': 'jona', 'Nahum': 'nahum', 'Habakkuk': 'habakuk',
       'Zephaniah': 'sefanja', 'Haggai': 'haggai', 'Zechariah': 'zacharia', 'Malachi': 'maleachi',
       'Isaiah': 'jesaja', 'Jeremiah': 'jeremia', 'Baruch': 'baruch', 'Lamentations': 'klaagliederen',
       'Letter of Jeremiah': 'brief-van-jeremia', 'Ezekiel': 'ezechiel', 'Susanna': 'susanna',
       'Daniel (Greek)': 'daniel', 'Bel and the Dragon': 'bel'}
NAAM = {'Ezra': '2 Esdras (Ezra–Nehemiah)', 'Esther (Greek)': 'Esther', 'Daniel (Greek)': 'Daniel',
        'I Samuel': '1 Samuel (1 Kingdoms)', 'II Samuel': '2 Samuel (2 Kingdoms)',
        'I Kings': '1 Kings (3 Kingdoms)', 'II Kings': '2 Kings (4 Kingdoms)'}
NT = {'Matthew': 'matteus', 'Mark': 'marcus', 'Luke': 'lucas', 'John': 'johannes', 'Acts': 'handelingen',
      'Romans': 'romeinen', '1Corinthians': '1-korintiers', '2Corinthians': '2-korintiers', 'Galatians': 'galaten',
      'Ephesians': 'efeziers', 'Philippians': 'filippenzen', 'Colossians': 'kolossenzen',
      '1Thessalonians': '1-tessalonicenzen', '2Thessalonians': '2-tessalonicenzen', '1Timothy': '1-timoteus',
      '2Timothy': '2-timoteus', 'Titus': 'titus', 'Philemon': 'filemon', 'Hebrews': 'hebreeen', 'James': 'jakobus',
      '1Peter': '1-petrus', '2Peter': '2-petrus', '1John': '1-johannes', '2John': '2-johannes', '3John': '3-johannes',
      'Jude': 'judas', 'Revelation': 'openbaring'}


def romeins(n):
    return re.sub(r'^(I{1,2}) ', lambda m: f'{len(m.group(1))} ', n)


def grieks_keys(slug):
    keys = {}
    f = os.path.join(HERE, 'bronnen', 'grieks', 'lxx', slug + '.txt')
    for line in open(f, encoding='utf-8'):
        if '\t' in line:
            c, v = line.split('\t', 1)[0].split(':', 1)
            keys.setdefault(c, set()).add(v)
    return keys


def lxx(path):
    d = json.load(open(path, encoding='utf-8'))
    os.makedirs(os.path.join(OUT, 'lxx'), exist_ok=True)
    for naam, slug in LXX.items():
        gk = grieks_keys(slug)
        out = [f'# {NAAM.get(naam, romeins(naam))}']
        for c, verses in sorted(d[naam].items(), key=lambda x: int(x[0])):
            sub = gk.get(c, set())
            for x in verses:
                t = re.sub(r'\s+', ' ', x['t']).strip()
                # na het laatste vers staat in de bron '<Boek> < h > [voetnoten] Public Domain': weg
                t = re.sub(r'\s*(?:[1-4I]+ )?[A-Z][^\s<>.,;:!?]*(?: [A-Z][^\s<>.,;:!?]*| and| the| of| I+)* < \d+ > .*$', '', t).strip()
                v = str(x['v'])
                # onderverzen (1b, 1c ...) die het Grieks apart heeft: splitsen
                parts = re.split(r'(?:(?<=\s)|^)(\d+[a-z])\s(?=\S)', t)
                if len(parts) > 1 and all(k in sub for k in parts[1::2]):
                    out.append(f'{c}:{v}\t{parts[0].strip()}' if parts[0].strip() else None)
                    for k, s in zip(parts[1::2], parts[2::2]):
                        out.append(f'{c}:{k}\t{s.strip()}')
                elif t:
                    out.append(f'{c}:{v}\t{t}')
        open(os.path.join(OUT, 'lxx', slug + '.txt'), 'w', encoding='utf-8').write(
            '\n'.join(x for x in out if x) + '\n')


def nt(src):
    os.makedirs(os.path.join(OUT, 'nt'), exist_ok=True)
    for naam, slug in NT.items():
        d = json.load(open(os.path.join(src, naam + '.json'), encoding='utf-8-sig'))
        out = [f'# {d.get("book", naam)}']
        for ch in d['chapters']:
            for x in ch['verses']:
                out.append(f'{ch["chapter"]}:{x["verse"]}\t{re.sub(r"\s+", " ", x["text"]).strip()}')
        open(os.path.join(OUT, 'nt', slug + '.txt'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')


if __name__ == '__main__':
    lxx(sys.argv[1])
    nt(sys.argv[2])
