#!/usr/bin/env python3
"""Bronnen (bronnen/psalm*.txt en de oden) -> latex/gen/: de gepointeerde tekst voor het psalmboek.

    python3 tools/psalmboek.py

Schrijft latex/gen/gezangen.tex (ingelezen door latex/psalmboek.tex) en de notenbalken als PDF
in latex/gen/notenbalk/. De notatie is die van de website (tekstweergave): de lettergreep op het
accent van de formule vet, een lettergreep met meer noten cursief, een rood | waar de recitatie
overgaat in de melodie (en terug), † bij een pauze, * na de mediatie. De notenbalk is de
gegraveerde toonformule van de site (notenbalk/<naam>.svg, uit de meezing-pagina gelezen).
Niet met de hand bewerken: tools/maak_pdf.py maakt alles opnieuw.
"""
import glob
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import psalmpoint as pp  # noqa: E402
import build  # noqa: E402

GEN = os.path.join(ROOT, "latex", "gen")
STAFF_SVG = os.path.join(ROOT, "notenbalk")
ESC = {"&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}",
       "^": r"\^{}", "~": r"\~{}", "\\": r"\textbackslash{}"}


def esc(s):
    return "".join(ESC.get(c, c) for c in s)


def line_tex(words):
    """Een weergaveregel (lijst van woorden, woord = [(lettergreep, neume)]) -> LaTeX.
    Zelfde regels als de tekstweergave van de site (_html_line_lijn in psalmpoint.py)."""
    toks = []                                          # (soort, tekst): o melodie, r recitatie, p pauze, ' '
    for wi, w in enumerate(words):
        if wi:
            toks.append((" ", " "))
        for s, rn in w:
            if s == pp.MEDIANT:
                toks.append(("p", r"\med"))
            elif s in pp.SYMS:
                toks.append(("p", r"\pauze"))
            elif rn is not None:
                t = esc(s)
                if len(rn) > 1:
                    t = r"\slur{" + t + "}"
                if isinstance(s, pp.Acc) and VET:          # versimpelde pointing: geen vet (Marco 13 dec.)
                    t = r"\acc{" + t + "}"
                toks.append(("o", t))
            else:
                toks.append(("r", esc(s)))
    kinds = [None if k == " " else k for k, _ in toks]

    def near(i, d):
        i += d
        while 0 <= i < len(kinds) and kinds[i] is None:
            i += d
        return kinds[i] if 0 <= i < len(kinds) else None

    out = []
    for i, (k, t) in enumerate(toks):
        if k == " ":
            if {near(i, -1), near(i, 1)} == {"o", "r"}:
                out.append(r" \sep{} ")
            else:
                out.append(" ")
            continue
        if i and kinds[i - 1] is not None and {kinds[i - 1], k} == {"o", "r"}:
            out.append(r"\sepw{}")                     # de overgang binnen een woord: ver|trouwen
        out.append(t)
    return "".join(out).strip()


VET = True


def song_tex(meta, verses, title, stem):
    global VET
    VET = not (meta["pointering"].strip().lower().startswith("palmer") and not pp.yes(meta["plechtig"]))
    toon = meta["toon"].split()[-1] if meta["toon"] else ""
    staff = os.path.join(GEN, "notenbalk", stem + ".pdf")
    out = [f"\\begin{{gezang}}{{{esc(title)}}}{{{esc(pp.heading_text(meta, verses))}}}"
           f"{{{('Toon ' + toon) if toon else 'Recto tono'}}}"
           f"{{{('gen/notenbalk/' + stem) if os.path.exists(staff) else ''}}}"]
    if meta["psalmtitle"]:
        out.append(f"\\opschrift{{{esc(meta['psalmtitle'])}}}")
    for rb in meta.get("lead_rubrics", []):
        out.append(f"\\rubriek{{{esc(rb)}}}")
    for v, (disp, levels, joined) in zip(verses, pp.song_layout(meta, verses, raw=True)):
        num = v["number"] or ""
        cmd = "\\versdox" if v.get("alternate") else "\\versaan" if joined else "\\vers"
        for k, (line, lev) in enumerate(zip(disp, levels)):
            if k == 0:
                out.append(f"{cmd}{{{esc(num)}}}{{{lev}}}{{{line_tex(line)}}}")
            else:
                out.append(f"\\regel{{{lev}}}{{{line_tex(line)}}}")
        for rb in v.get("rubrics", []):
            out.append(f"\\rubriek{{{esc(rb)}}}")
    out.append("\\end{gezang}")
    return "\n".join(out) + "\n"


def staffs(stems):
    """notenbalk/<stem>.svg -> latex/gen/notenbalk/<stem>.pdf (rsvg-convert)."""
    os.makedirs(os.path.join(GEN, "notenbalk"), exist_ok=True)
    conv = shutil.which("rsvg-convert")
    for stem, page in stems:
        svg = os.path.join(STAFF_SVG, stem + ".svg")
        if not os.path.exists(svg) and page and shutil.which("node"):
            build.refresh_staffs([page])               # oden: notenbalk uit de meezing-pagina lezen
        pdf = os.path.join(GEN, "notenbalk", stem + ".pdf")
        if not os.path.exists(svg):
            print("let op: geen notenbalk voor", stem)
            continue
        if not conv:
            print("let op: rsvg-convert ontbreekt (apt install librsvg2-bin); notenbalk", stem, "niet omgezet")
            continue
        if os.path.exists(pdf) and os.path.getmtime(pdf) >= os.path.getmtime(svg):
            continue
        subprocess.run([conv, "-f", "pdf", "-o", pdf, svg], check=True,
                       env=dict(os.environ, SOURCE_DATE_EPOCH="1765152000"))   # vaste datum: geen loze wijzigingen


def main():
    songs = []                                         # (meta, verses, titel, stem, pagina)
    for path in sorted(glob.glob(os.path.join(build.SRC, "psalm*.txt")), key=lambda p: build.psalm_number(p) or 0):
        n = build.psalm_number(path)
        songs.append((path, f"Psalm {pp.parse_file(path)[0]['chapter'] or n}", f"psalm{n}",
                      os.path.join(build.OUT, "psalmen", f"psalm{n}.html")))
    for _, name, slug in build.ODES:
        path = os.path.join(build.SRC, slug + ".txt")
        if os.path.exists(path):
            songs.append((path, name, slug, os.path.join(build.OUT, "oden", f"{slug}.html")))
    staffs([(stem, page) for _, _, stem, page in songs])
    parts, odes_started = ["\\deel{Psalmen}\n"], False
    for path, title, stem, _ in songs:
        meta, verses = pp.parse_file(path)
        if meta["alternatief"] or meta["psalmgewijs"]:     # de standaardmelodie van de site
            meta, verses = build.melodieen(path, "x.html", meta, verses)[0][2:4]
        if not stem.startswith("psalm") and not odes_started:
            parts.append("\\deel{Oden}\n")
            odes_started = True
        parts.append(song_tex(meta, verses, title, stem))
    os.makedirs(GEN, exist_ok=True)
    head = "% GEGENEREERD door tools/psalmboek.py uit bronnen/ (die uit latex/boeken/ komen): niet bewerken.\n"
    open(os.path.join(GEN, "gezangen.tex"), "w", encoding="utf-8").write(head + "\n".join(parts))
    print("geschreven: latex/gen/gezangen.tex")


if __name__ == "__main__":
    main()
