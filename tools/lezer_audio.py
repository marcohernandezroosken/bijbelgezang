#!/usr/bin/env python3
"""lezer_audio.py - spreekt hoofdstukken van de lezer in met Piper, per vers getimed, voor het voorlezen in
docs/lezer/ (Grieks, Engels of Nederlands; ook afwisselend per vers).

  python3 tools/lezer_audio.py <taal> <stem.onnx> "<bronvermelding>" <hoofdstukken...>

  taal          el (Grieks), en (Engels) of nl (Nederlands)
  stem          een Piper-stem (pad naar .onnx, met het .onnx.json-bestand ernaast), bv. nl_NL-ronnie-medium.onnx;
                `pocket:<stem>` = Pocket TTS Greek (huggingface myned-ai/pocket-tts-greek, CC BY 4.0), bv. pocket:kostas;
                `kokoro:<stem>` = Kokoro-82M (Apache 2.0) via kokoro-onnx, bv. kokoro:bm_george; de modelbestanden
                kokoro-v1.0.onnx en voices-v1.0.bin (github thewh1teagle/kokoro-onnx, release model-files-v1.0) in
                de map $KOKORO_DIR (standaard ~/kokoro)
  Gekozen (Marco 15 dec. 2026): Grieks pocket:kostas, Engels kokoro:bm_george, Nederlands ronnie (Piper).
  hoofdstukken  psalmen-3, psalmen (heel het boek), jakobus-1 ...; `nl` = alle hoofdstukken met eigen vertaling

Uitvoer: docs/lezer/audio/<taal>/<slug>-<h>.mp3 + .json ({"src": mp3, "v": {vers: [begin, eind]}}), de
bronvermelding in docs/lezer/audio/<taal>/STEM.txt en hashes in index.json (alleen gewijzigde hoofdstukken worden
opnieuw ingesproken). Daarna `python3 build.py` (of `python3 lezer.py`): de lezer gebruikt de mp3 in plaats van
de stem van het apparaat. Let op de omvang: ongeveer 0,25 MB per minuut (mono, 32 kbit/s).

Grieks wordt eerst monotonisch gemaakt (geen spiritus, gravis/perispomeni -> acutus, geen iota subscriptum) en
woorden in hoofdletters krijgen kleine letters, zodat een modern-Griekse stem ze leest.
Vereist: ffmpeg, en pip install piper-tts | pocket-tts | kokoro-onnx soundfile (naar gelang de stem).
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


class Stem:
    """Eén interface voor de drie motoren: spreek(tekst) -> (int16-pcm-bytes, samplerate)."""

    def __init__(self, model, taal):
        self.taal = taal
        if model.startswith('pocket:'):
            from pocket_tts import TTSModel
            self.soort = 'pocket'
            self.m = TTSModel.load_model(config='hf://myned-ai/pocket-tts-greek/greek.yaml')
            self.st = self.m.get_state_for_audio_prompt(f'hf://myned-ai/pocket-tts-greek/voices/{model[7:]}.wav')
        elif model.startswith('kokoro:'):
            from kokoro_onnx import Kokoro
            d = os.environ.get('KOKORO_DIR', os.path.expanduser('~/kokoro'))
            self.soort, self.v = 'kokoro', model[7:]
            self.m = Kokoro(os.path.join(d, 'kokoro-v1.0.onnx'), os.path.join(d, 'voices-v1.0.bin'))
        else:
            try:
                from piper_tts import PiperVoice
            except ImportError:
                from piper import PiperVoice
            self.soort, self.m = 'piper', PiperVoice.load(model)

    def spreek(self, tekst):
        import numpy as np
        if self.soort == 'piper':
            pcm, sr = b'', None
            for chunk in self.m.synthesize(tekst):
                pcm += chunk.audio_int16_bytes
                sr = chunk.sample_rate
            return pcm, sr
        stukken, sr = [], None
        for zin in zinnen(tekst):                 # neurale stemmen: niet te lange stukken
            if self.soort == 'pocket':
                a = self.m.generate_audio(self.st, zin)
                a = (a.numpy() if hasattr(a, 'numpy') else np.asarray(a)).squeeze()
                sr = self.m.sample_rate
            else:
                a, sr = self.m.create(zin, voice=self.v, speed=1.0, lang='en-us' if self.v[0] == 'a' else 'en-gb')
            stukken += [np.asarray(a, dtype=np.float32), np.zeros(int(0.12 * sr), dtype=np.float32)]
        a = np.concatenate(stukken[:-1]) if stukken else np.zeros(1, dtype=np.float32)
        return (np.clip(a, -1, 1) * 32767).astype('<i2').tobytes(), sr


def zinnen(t, n=260):
    """Tekst in zinnen van hooguit n tekens (bij een komma of spatie gebroken als het moet)."""
    out = []
    for z in re.findall(r'[^.;:!?·]+[.;:!?·]*\s*', t) or [t]:
        while len(z) > n:
            i = z.rfind(',', 0, n - 20)
            i = i if i > 60 else z.rfind(' ', 0, n - 20)
            out.append(z[:i + 1].strip())
            z = z[i + 1:]
        if z.strip():
            out.append(z.strip())
    return out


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
        stem = stem or Stem(model, taal)
        pcm, sr, tijden = b'', None, {}
        for v, t in vs:
            p, sr = stem.spreek(t)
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
            subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', wav, '-ac', '1', '-b:a', '32k',
                            os.path.join(out, naam + '.mp3')], check=True)
        json.dump({'src': naam + '.mp3', 'v': tijden}, open(os.path.join(out, naam + '.json'), 'w'),
                  ensure_ascii=False, separators=(',', ':'))
        idx[naam] = key
        json.dump(idx, open(idx_path, 'w'), indent=1, sort_keys=True)
        print('ingesproken:', taal, naam, f'{len(pcm) / 2 / sr / 60:.1f} min')


if __name__ == '__main__':
    main()
