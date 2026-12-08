#!/usr/bin/env python3
"""Eenmalige omzetting: de huidige bronnen (bronnen/*.txt, bronnen/bijbel/*.txt) -> de nieuwe
LaTeX-bron (latex/boeken/). Daarna is de LaTeX leidend en maakt tools/latex2bron.py de bronnen.

    python3 tools/bron2latex.py            # schrijft latex/boeken/ (overschrijft!)

Pointering (| = || /), opmerkingen (#) en de doxologie-tekst gaan niet mee: die maakt
latex2bron.py opnieuw (pointering met tools/palmer.py, doxologie = \\doxologie).
"""
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import bijbel  # noqa: E402
import latexbron as lb  # noqa: E402
import latex2bron as l2b  # noqa: E402
import psalmpoint as pp  # noqa: E402

OUT = os.path.join(ROOT, "latex", "boeken")
HEADKEYS = lb.SONG_HEAD


def tex_inline(s):
    """bronmarkering (*cursief*, {citaat}, [^noot], [@verwijzing], [12]) -> LaTeX."""
    out, i = [], 0
    while i < len(s):
        if s.startswith("[^", i) or s.startswith("[@", i):
            depth, j = 0, i
            while j < len(s):
                depth += {"[": 1, "]": -1}.get(s[j], 0)
                if depth == 0:
                    break
                j += 1
            cmd = "noot" if s[i + 1] == "^" else "verw"
            out.append(f"\\{cmd}{{{tex_inline(s[i + 2:j].strip())}}}")
            i = j + 1
            continue
        m = re.match(r"\[(\d+)\]\s*", s[i:])
        if m:
            out.append(f"\\vs{{{m.group(1)}}} ")
            i += len(m.group(0))
            continue
        m = re.match(r"\*([^*]+)\*", s[i:])
        if m:
            out.append(f"\\textit{{{tex_inline(m.group(1))}}}")
            i += len(m.group(0))
            continue
        m = re.match(r"\{([^{}]+)\}", s[i:])
        if m:
            out.append(f"\\citaat{{{tex_inline(m.group(1))}}}")
            i += len(m.group(0))
            continue
        out.append(lb.escape(s[i]))
        i += 1
    return "".join(out)


def song_tex(path, kind, name=None):
    """bronnen/psalm<N>.txt of een ode -> LaTeX (zonder pointering en doxologie)."""
    head, body, in_head = {}, [], True
    for line in open(path, encoding="utf-8").read().split("\n"):
        if in_head:
            if not line.strip():
                in_head = False
                continue
            k, _, v = line.partition(":")
            head[k.strip().lower()] = v.strip()
            continue
        body.append(line)
    out = []
    if kind == "psalm":
        out.append(f"\\psalm{{{head.get('chapter', '')}}}{{{lb.escape(head.get('heading', ''))}}}")
    else:
        slug = os.path.basename(path)[:-4]
        out.append(f"\\begin{{ode}}{{{slug}}}{{{lb.escape(name)}}}{{{lb.escape(head.get('heading', ''))}}}")
    for k in HEADKEYS:
        if head.get(k):
            out.append(f"%@ {k}: {head[k]}")
    if head.get("psalmtitle"):
        out.append(f"\\opschrift{{{tex_inline(head['psalmtitle'])}}}")
    doxo, verse_open = False, False
    # welke regels wijken af van de standaardregel voor formules? -> \\recitatie / \\formule
    rol = l2b.roles(body) if head.get("toon") else {}
    for i, line in enumerate(body):
        if i in rol:
            t = re.sub(r"^(\d+\.\s+|Op\. 5:13\s+|\s+)", "", line)
            has = bool(pp.FORMSEP.search(t))
            if has != rol[i]:
                body[i] = re.sub(r"^(\d+\.\s+|\s+|)", lambda m: m.group(1) + ("\x03" if has else "\x01"), line, count=1)
    for line in body:
        s = line.strip()
        if not s:
            if out[-1] != "" and not doxo:
                out.append("")
            continue
        if s.startswith("#"):
            continue
        if s.startswith("~"):
            out.append(f"\\rubriek{{{lb.escape(s[1:].strip())}}}")
            verse_open = False
            continue
        if re.match(r"^Op\. 5:13\s", s):
            doxo = True
            out += ([] if out[-1] == "" else [""]) + ["\\doxologie"]
            continue
        m = re.match(r"^(\d+)\.?\s+(.*)$", line)
        text = s
        if m:
            doxo = False
            text = m.group(2)
        elif doxo:
            continue
        text = re.sub(r"[|=/]", "", text)
        text = re.sub(r"\s*\*(\s+|$)", r" † ", text).strip()   # '*' midden in een regel = pauze
        text = re.sub(r"\s+", " ", text)
        text = tex_inline(text).replace("\x01", "\\recitatie ").replace("\x03", "\\formule ")
        if m:
            out.append(f"\\vs{{{m.group(1)}}} {text}")
            verse_open = True
        else:
            if verse_open and out[-1] != "":
                out[-1] += " \\\\"
            out.append("  " + text)
    if kind != "psalm":
        out.append("\\end{ode}")
    return "\n".join(out) + "\n"


def bible_tex(path):
    """bronnen/bijbel/<slug>-<n>.txt -> LaTeX van één hoofdstuk."""
    head, body, in_head = {}, [], True
    for line in open(path, encoding="utf-8").read().split("\n"):
        if in_head:
            if not line.strip():
                in_head = False
                continue
            k, _, v = line.partition(":")
            head[k.strip().lower()] = v.strip()
            continue
        body.append(line)
    out = [f"\\hoofdstuk{{{head['hoofdstuk']}}}"]
    for k in ("bron", "onvolledig"):
        if head.get(k):
            out.append(f"%@ {k}: {head[k]}")
    paras, cur = [], []
    for line in body:
        if not line.strip():
            if cur:
                paras.append(cur)
            cur = []
            continue
        cur.append(line)
    if cur:
        paras.append(cur)
    for p in paras:
        out.append("")
        for i, line in enumerate(p):
            t = tex_inline(line.strip())
            if line[:1] in " \t":
                t = "\\inspr " + t
            out.append(t + (" \\\\" if i < len(p) - 1 else ""))
    return "\n".join(out) + "\n"


def main():
    import build
    os.makedirs(os.path.join(OUT, "psalmen"), exist_ok=True)
    # psalmen: één bestand per psalm
    for path in sorted(glob.glob(os.path.join(ROOT, "bronnen", "psalm*.txt"))):
        n = int(re.search(r"psalm(\d+)", path).group(1))
        dst = os.path.join(OUT, "psalmen", f"psalm{n:03d}.tex")
        open(dst, "w", encoding="utf-8").write(song_tex(path, "psalm"))
    # bijbelboeken: hoofdstukken uit bronnen/bijbel + de oden op hun plaats
    books = {}
    for path in glob.glob(os.path.join(ROOT, "bronnen", "bijbel", "*.txt")):
        ch = bijbel.parse(path)
        books.setdefault(ch["book"][1], []).append((ch["num"], 0, bible_tex(path)))
    for _, name, slug in build.ODES:
        p = os.path.join(ROOT, "bronnen", slug + ".txt")
        if not os.path.exists(p):
            continue
        head = open(p, encoding="utf-8").read()
        ref = re.search(r"^heading:\s*(.*?)\s+(\d+):(\d+)", head, re.M)
        book = bijbel.BY_NAME[bijbel.ALIAS.get(ref.group(1), ref.group(1))]
        books.setdefault(book[1], []).append((int(ref.group(2)), int(ref.group(3)), song_tex(p, "ode", name)))
    for slug, items in books.items():
        name = bijbel.BY_SLUG[slug][0]
        items.sort(key=lambda x: (x[0], x[1]))
        out, last = [f"\\boek{{{name}}}"], None
        for num, first, tex in items:
            if first and num != last:                       # een ode: het hoofdstuk eerst openen
                out += ["", f"\\hoofdstuk{{{num}}}"]
            elif not first and num == last:
                raise SystemExit(f"{slug} {num}: twee bronnen voor hetzelfde hoofdstuk")
            out += ["", tex.rstrip()]
            last = num
        open(os.path.join(OUT, slug + ".tex"), "w", encoding="utf-8").write("\n".join(out) + "\n")
    print("geschreven:", OUT)


if __name__ == "__main__":
    main()
