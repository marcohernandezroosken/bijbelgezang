#!/usr/bin/env python3
"""Zet een LaTeX-bijbelboek van de gebruiker (\\boek, \\hoofdstuk, \\versstart, \\vers,
\\bfootnote, \\textit, ...) om naar bronnen/bijbel/<slug>-<hoofdstuk>.txt
(het leesformaat van bijbel.py).

  python3 tools/tex2bijbel.py latex/jacobus.tex jakobus Iákobos

Omzetting:
  \\versstart{h}{v}{..} / \\vers{v}{..}   -> [v]
  \\bfootnote{..}                         -> [^..]   (voetnoot)
  \\footnoteV{..}                         -> [@..]   (verwijzing)
  \\textit / \\bibleit / \\emph            -> *..*    (toegevoegde woorden)
  \\citaat{..}                            -> {..}    (citaat uit het OT)
  \\biblepar / \\biblenewline             -> nieuwe regel
  lege regel, \\\\                         -> nieuwe alinea
  ``..''  -> “..”,  --  -> –,  \\'{\\"a} -> ä́ (enz.)
  'ulieden'/'jullie' -> 'u allen', Heere -> Heer, Jezus -> Iesóus, David -> Dauíd (zoals elders op de site)
"""
import os
import re
import sys

ACC = {"'": "\u0301", '"': "\u0308", "`": "\u0300", "^": "\u0302", "~": "\u0303"}


def accents(s):
    # \'{\"a}  ->  a + diaeresis + acute ;  \'a / \'{a} -> a + acute
    def one(m):
        return m.group(2) + ACC[m.group(1)]
    for _ in range(3):  # nested: inner first
        s = re.sub(r"\\(['\"`^~])\{([A-Za-z\u0300-\u036f]+)\}", one, s)
        s = re.sub(r"\\(['\"`^~])([A-Za-z])", one, s)
    import unicodedata
    return unicodedata.normalize("NFC", s)


def strip_comments(s):
    out = []
    for line in s.split("\n"):
        m = re.search(r"(?<!\\)%", line)
        if m:
            line = line[:m.start()]
            out.append(line)            # '%' eats the newline too
            out.append("\x00")
        else:
            out.append(line)
            out.append("\n")
    return "".join(out).replace("\x00", "")


def arg(s, i):
    """s[i] == '{' -> (inhoud, index na '}')."""
    assert s[i] == "{", s[i:i + 30]
    depth, j = 0, i
    while j < len(s):
        if s[j] == "{":
            depth += 1
        elif s[j] == "}":
            depth -= 1
            if depth == 0:
                return s[i + 1:j], j + 1
        j += 1
    return s[i + 1:], len(s)


WRAP = {"bfootnote": ("[^", "]"), "footnote": ("[^", "]"), "footnoteV": ("[@", "]"),
        "textit": ("*", "*"), "bibleit": ("*", "*"), "emph": ("*", "*"),
        "citaat": ("{", "}"), "textsc": ("", "")}


def convert(s):
    """LaTeX -> tekst met markeringen; geeft een lijst (hoofdstuk, tekst)."""
    out, chapters, i = [], [], 0
    cur = None

    def flush():
        if cur is not None:
            chapters.append((cur, "".join(out)))

    while i < len(s):
        c = s[i]
        if c == "\\":
            m = re.match(r"\\([A-Za-z]+)", s[i:])
            if not m:
                if s.startswith("\\\\", i):
                    out.append("\n\n")
                    i += 2
                else:
                    out.append(s[i + 1])
                    i += 2
                continue
            name = m.group(1)
            i += len(m.group(0))
            if name == "hoofdstuk":
                a, i = arg(s, i)
                flush()
                out = []
                cur = int(a)
            elif name == "boek":
                _, i = arg(s, i)
            elif name in ("versstart", "vers"):
                if name == "versstart":
                    _, i = arg(s, i)
                v, i = arg(s, i)
                out.append(f"[{v.strip()}] " if v.strip() else "")
                # the body is not taken as argument: its braces are dropped below
            elif name in WRAP:
                a, i = arg(s, i)
                o, c2 = WRAP[name]
                out.append(o + convert_inline(a) + c2)
            elif name in ("biblepar", "biblenewline"):
                if i < len(s) and s[i] == "{" and s[i + 1] == "}":
                    i += 2
                out.append("\x01")
            elif name == "noindent":
                if s.startswith("{}", i):
                    i += 2
            else:
                raise SystemExit(f"onbekend commando \\{name}")
        elif c in "{}":
            i += 1
        else:
            out.append(c)
            i += 1
    flush()
    return chapters


def convert_inline(a):
    res = convert("\\hoofdstuk{0}" + a)
    return res[0][1].replace("\n", " ").replace("\x01", " ") if res else ""


def tidy(text):
    text = text.replace("``", "“").replace("''", "”").replace("--", "–")
    text = re.sub(r"\bulieden\b", "u allen", text)
    text = re.sub(r"\bUlieden\b", "U allen", text)
    # vertaalkeuzes van de site
    text = re.sub(r"\bjullie\b", "u allen", text)
    text = re.sub(r"\bJullie\b", "U allen", text)
    # na een voorzetsel dat al meervoud aangeeft volstaat 'u' (keuze gebruiker)
    text = re.sub(r"\b(één van|onder|tussen) u allen\b", r"\1 u", text)
    for a, b in (("Heere", "Heer"), ("Jezus", "Iesóus"), ("David", "Dauíd"),
                 ("Zoon der mensen", "Zoon van de mensen")):
        text = re.sub(r"\b%s\b" % a, b, text)
    text = re.sub(r"\s*\x01\s*", "\x01", text)
    lines = []
    for para in re.split(r"\n\s*\n", text):
        para = re.sub(r"\s+", " ", para).replace("\x01", "\n")
        ls = [l.strip() for l in para.split("\n")]
        ls = [l for l in ls if l]
        if ls:
            lines.append("\n".join(ls))
    return "\n\n".join(lines) + "\n"


def main():
    src, slug, book = sys.argv[1], sys.argv[2], sys.argv[3]
    raw = open(src, encoding="utf-8").read()
    s = accents(strip_comments(raw))
    dest = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bronnen", "bijbel")
    os.makedirs(dest, exist_ok=True)
    for ch, body in convert(s):
        path = os.path.join(dest, f"{slug}-{ch}.txt")
        with open(path, "w", encoding="utf-8") as f:
            f.write(f"boek: {book}\nhoofdstuk: {ch}\nbron: {os.path.basename(src)}\n\n")
            f.write(tidy(body))
        print("geschreven:", os.path.relpath(path))


if __name__ == "__main__":
    # Verouderd (8 dec. 2026): de LaTeX in latex/boeken/ is nu de bron; tools/latex2bron.py maakt
    # de bronnen. Dit script zette de oude LaTeX (nu in latex/oud/) om en zou de bronnen overschrijven.
    if "--oud" not in sys.argv:
        raise SystemExit("verouderd: bewerk latex/boeken/ en draai tools/latex2bron.py "
                         "(met --oud kan dit script de oude LaTeX in latex/oud/ nog lezen)")
    sys.argv.remove("--oud")
    main()
