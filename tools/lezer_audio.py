#!/usr/bin/env python3
"""lezer_audio.py - spreekt hoofdstukken van de lezer in met Piper, per vers getimed, voor het voorlezen in
docs/lezer/ (Grieks, Engels of Nederlands; ook afwisselend per vers).

  python3 tools/lezer_audio.py <taal> <stem.onnx> "<bronvermelding>" <hoofdstukken...>

  taal          el (Grieks), en (Engels) of nl (Nederlands)
  stem.onnx     een Piper-stem (met het .onnx.json-bestand ernaast), bv.
                el_GR-rapunzelina-low.onnx, en_GB-cori-high.onnx, nl_NL-ronnie-medium.onnx
  hoofdstukken  psalmen-3, psalmen (heel het boek), jakobus-1 ...; `nl` = alle hoofdstukken met eigen vertaling

Uitvoer: docs/lezer/audio/<taal>/<slug>-<h>.mp3 + .json ({"src": mp3, "v": {vers: [begin, eind]}}), de
bronvermelding in docs/lezer/audio/<taal>/STEM.txt en hashes in index.json (alleen gewijzigde hoofdstukken worden
opnieuw ingesproken). Daarna `python3 build.py` (of `python3 lezer.py`): de lezer gebruikt de mp3 in plaats van
de stem van het apparaat. Let op de omvang: ongeveer 0,3 MB per minuut (mono, 40 kbit/s).

Grieks wordt eerst monotonisch gemaakt (geen spiritus, gravis/perispomeni -> acutus, geen iota subscriptum) en
woorden in hoofdletters krijgen kleine letters, zodat een modern-Griekse stem ze leest.
Vereist: pip install piper-tts, en ffmpeg.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import unicodedata
import wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import lezer  # noqa: E402

TAAL = {'el': 'g', 'en': 'e', 'nl': 'n'}
STILTE = 0.45                     # seconden tussen de verzen


def grieks(s):
    s = unicodedata.normalize('NFD', s)
    s = re.sub('[̓̔̆̄ͅ]', '', s)
    s = re.sub('[̀͂]', '́', s)
    s = unicodedata.normalize('NFC', s)
    s = re.sub('[ʼ’]', "'", s)
    s = re.sub(r"(^|\s)'", r'\1', s).replace('·', ',').replace('·', ',')
    return re.sub('[Α-ΩΆ-Ώ]{2,}', lambda m: m.group(0)[0] + m.group(0)[1:].lower(), s)


def schoon(s, taal):
    s = re.sub(r'[\[\]“”„«»"]', '', s)
    s = re.sub(r'\s+[–—]\s+', ', ', s)
    s = re.sub(r'\s+', ' ', s).strip()
    if taal == 'el':
        s = grieks(s)
    elif taal == 'nl':
        sys.path.insert(0, os.path.join(ROOT, 'tools'))
        import voorlezen                                  # zelfde uitspraak van namen als de Voorleesbijbel
        s = voorlezen.voor_stem(s)
    if s and not re.search(r'[.!?;:,]$', s):
        s += '.'
    return s


def hoofdstukken(args):
    """psalmen-3 / psalmen / nl -> [(slug, hoofdstuk)]"""
    gr = os.path.join(ROOT, 'bronnen', 'grieks')
    alle = []
    for deel in ('lxx', 'nt'):
        for f in sorted(os.listdir(os.path.join(gr, deel))):
            slug = f[:-4]
            for c in lezer.lees(os.path.join(gr, deel, f))[1]:
                alle.append((slug, c))
    out = []
    for a in args:
        if a == 'nl':
            nl = lezer.nederlands()
            out += [(s, str(c)) for s, c in nl]
            continue
        m = re.match(r'^(.*?)-(\d+)$', a)
        if m and (m.group(1), m.group(2)) in alle:
            out.append((m.group(1), m.group(2)))
        else:
            hit = [x for x in alle if x[0] == a]
            if not hit:
                raise SystemExit(f'onbekend hoofdstuk of boek: {a}')
            out += hit
    return list(dict.fromkeys(out))


def laad(model):
    try:
        from piper_tts import PiperVoice
    except ImportError:
        from piper import PiperVoice
    return PiperVoice.load(model)


def spreek(stem, tekst):
    """-> (pcm-bytes, samplerate)"""
    pcm, sr = b'', None
    for chunk in stem.synthesize(tekst):
        pcm += chunk.audio_int16_bytes
        sr = chunk.sample_rate
    return pcm, sr


def main():
    if len(sys.argv) < 5:
        raise SystemExit(__doc__)
    taal, model, cred = sys.argv[1], sys.argv[2], sys.argv[3]
    if taal not in TAAL:
        raise SystemExit('taal: el, en of nl')
    out = os.path.join(ROOT, 'docs', 'lezer', 'audio', taal)
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, 'STEM.txt'), 'w', encoding='utf-8').write(cred.strip() + '\n')
    idx_path = os.path.join(out, 'index.json')
    idx = json.load(open(idx_path)) if os.path.exists(idx_path) else {}
    stem = None
    for slug, c in hoofdstukken(sys.argv[4:]):
        vs = [(v, schoon(t, taal)) for v, t in lezer.verzen(slug, c, TAAL[taal])]
        vs = [(v, t) for v, t in vs if t]
        if not vs:
            print('geen tekst:', slug, c)
            continue
        naam = f'{slug}-{c}'
        key = hashlib.sha256((os.path.basename(model) + '\n' + json.dumps(vs, ensure_ascii=False)).encode()).hexdigest()
        if idx.get(naam) == key and os.path.exists(os.path.join(out, naam + '.mp3')):
            continue
        stem = stem or laad(model)
        pcm, sr, tijden = b'', None, {}
        for v, t in vs:
            p, sr = spreek(stem, t)
            begin = len(pcm) / 2 / sr
            pcm += p
            tijden[v] = [round(begin, 3), round(len(pcm) / 2 / sr, 3)]
            pcm += b'\0\0' * int(STILTE * sr)
        with tempfile.TemporaryDirectory() as tmp:
            wav = os.path.join(tmp, 'a.wav')
            with wave.open(wav, 'wb') as w:
                w.setnchannels(1)
                w.setsampwidth(2)
                w.setframerate(sr)
                w.writeframes(pcm)
            subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', wav, '-ac', '1', '-b:a', '40k',
                            os.path.join(out, naam + '.mp3')], check=True)
        json.dump({'src': naam + '.mp3', 'v': tijden}, open(os.path.join(out, naam + '.json'), 'w'),
                  ensure_ascii=False, separators=(',', ':'))
        idx[naam] = key
        json.dump(idx, open(idx_path, 'w'), indent=1, sort_keys=True)
        print('ingesproken:', taal, naam, f'{len(pcm) / 2 / sr / 60:.1f} min')


if __name__ == '__main__':
    main()
