#!/usr/bin/env python3
"""Eenmalig (Marco 19 dec. 2026): zet de alinea-indeling van Nestle 1904 als `¶`-regels in bronnen/grieks/nt/*.txt.

Bron: de XML van biblicalhumanities/Nestle1904 (map xml/, <p>-elementen; opmaak CC BY-SA 4.0, de tekst van 1904 is
publiek domein). Begint een alinea midden in een vers, dan begint hij hier bij het volgende vers.

Gebruik: python3 tools/nt_alineas.py <map met 01-matthew.xml ... 27-revelation.xml>
"""
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grieks_bron import NT  # noqa: E402

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def alineas(xml):
    starts, wacht = set(), False
    for m in re.finditer(r'<p>|<milestone unit="verse" id="([^"]+)"', xml):
        if m.group(0) == '<p>':
            wacht = True
        elif wacht:
            _, c, v = m.group(1).rsplit('.', 2)
            starts.add(f'{c}:{v}')
            wacht = False
    return starts


def main(d):
    for f in sorted(glob.glob(os.path.join(d, '*.xml'))):
        xml = open(f, encoding='utf-8').read()
        osis = re.search(r'osisID="([^"]+)"', xml).group(1)
        slug = NT[osis]
        path = os.path.join(HERE, 'bronnen', 'grieks', 'nt', slug + '.txt')
        starts = alineas(xml)
        out, n = [], 0
        for line in open(path, encoding='utf-8').read().splitlines():
            if line == '¶':
                continue
            ref = line.split('\t', 1)[0]
            if ref in starts and len(out) > 1:
                out.append('¶')
                n += 1
            out.append(line)
        open(path, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
        print(slug, n)


if __name__ == '__main__':
    main(sys.argv[1])
