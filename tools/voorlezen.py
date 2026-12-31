#!/usr/bin/env python3
"""voorlezen.py - maakt per Bijbel-hoofdstuk een mp3 met Piper (docs/bijbel/audio/<hoofdstuk>.mp3).

  python3 tools/voorlezen.py pad/naar/nl_NL-ronnie-medium.onnx "Stem: Piper (ronnie)"   (model: release stem-ronnie)

Alleen hoofdstukken waarvan de tekst veranderd is worden opnieuw ingesproken (hash in
docs/bijbel/audio/index.json). Daarna `python3 build.py`: een hoofdstuk met mp3 krijgt een
speler onder de titel, met de bronvermelding uit docs/bijbel/audio/STEM.txt.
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

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import bijbel  # noqa: E402
import build  # noqa: E402


# Uitspraak voor de stem: alleen in de voorleestekst, niet op de site. Eerst gaan de
# klemtoontekens (accent aigu) van de namen af, daarna worden deze namen fonetisch gespeld.
UITSPRAAK = {
    "Iesous": "Jesoes",
    "Dauid": "Dawied",
    "Iakob": "Jakob",
    "Iakobos": "Jakobos",
    "Ioannes": "Jo-annes",
    "Loukas": "Loekas",
    "Matthaios": "Mattaajos",
    "Ioudas": "Joedas",
    "Timotheos": "Timotte-os",
    "Allelouia": "Alleloeja",
    "Chousi": "Choesie",
    "Iemeni": "Jemenie",
    "Moüses": "Mo-oesees",
    "Saoul": "Sa-oel",
    "Iosef": "Jozef",
}


def voor_stem(text):
    def kaal(m):                     # alleen in namen (hoofdletter): één en vóór blijven
        return unicodedata.normalize("NFC", unicodedata.normalize("NFD", m.group(0)).replace("\u0301", ""))
    t = re.sub(r"\b[A-Z][\w\u0300-\u036f]*", kaal, unicodedata.normalize("NFD", text))
    t = unicodedata.normalize("NFC", t)
    for naam, klank in UITSPRAAK.items():
        t = re.sub(r"\b" + naam + r"\b", klank, t)
    return t


def zinnen(text):
    """Leesbaar voor de stem: aanhalingstekens en gedachtestreepjes weg, regels die midden in
    een zin afbreken (poëzie) aan elkaar, elke alinea eindigt op een leesteken, en een kopje
    als "2 Beth" (Ps 118) zonder nummer. Losse brokjes zonder zinseinde gaf onverstaanbare klanken."""
    text = re.sub(r"[“”‘„«»\"]", "", text)
    text = re.sub(r"’(?!\w)|(?<!\w)’", "", text)            # ’ als aanhalingsteken, niet in z’n
    text = re.sub(r"\s+[–—]\s+", ", ", text)
    out = []
    for para in re.split(r"\n\s*\n", text):
        para = re.sub(r"^\d+\s+(?=[A-Z])", "", re.sub(r"\s+", " ", para).strip())
        if not para:
            continue
        if len(para.split()) <= 2 and not re.search(r"[.!?:;,]$", para):
            para += "."                                    # rubriek: Diapsalma, Beth
        if out and not re.search(r"[.!?:;]$", out[-1]):
            out[-1] += " " + para
        else:
            out.append(para)
    return "\n".join(p if re.search(r"[.!?:;]$", p) else p + "." for p in out)


def main():
    model = sys.argv[1]
    out = os.path.join(ROOT, "docs", "bijbel", "audio")
    os.makedirs(out, exist_ok=True)
    if len(sys.argv) > 2:
        open(os.path.join(out, "STEM.txt"), "w", encoding="utf-8").write(sys.argv[2] + "\n")
    idx_path = os.path.join(out, "index.json")
    idx = json.load(open(idx_path)) if os.path.exists(idx_path) else {}
    odes = [(os.path.join(build.SRC, slug + ".txt"), slug, name) for _, name, slug in build.ODES]
    chs = bijbel.load_chapters(os.path.join(build.SRC, "bijbel"), odes)
    keep = set()
    for ch in chs:
        # zonder de titel ("Psalm 1."): die staat al boven de speler, en de stem maakte er
        # aan het begin iets onverstaanbaars van
        text = zinnen(voor_stem(bijbel.plain_text(ch).split("\n\n", 1)[-1]))
        name = bijbel.audio_name(ch)
        keep.add(name)
        key = hashlib.sha256((os.path.basename(model) + "\n" + text).encode()).hexdigest()
        mp3 = os.path.join(out, name)
        if idx.get(name) == key and os.path.exists(mp3):
            continue
        with tempfile.TemporaryDirectory() as tmp:
            wav = os.path.join(tmp, "a.wav")
            subprocess.run([sys.executable, "-m", "piper", "-m", model, "-f", wav,
                            "--sentence-silence", "0.35"], input=text.encode(), check=True,
                           stderr=subprocess.DEVNULL)
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-ac", "1",
                            "-b:a", "48k", mp3], check=True)
        idx[name] = key
        print("ingesproken:", name)
    for name in list(idx):                      # hoofdstukken die niet meer bestaan
        if name not in keep:
            idx.pop(name)
            if os.path.exists(os.path.join(out, name)):
                os.remove(os.path.join(out, name))
    json.dump(idx, open(idx_path, "w"), indent=1, sort_keys=True)


if __name__ == "__main__":
    main()
