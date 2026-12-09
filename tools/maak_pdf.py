#!/usr/bin/env python3
"""Maak de Bijbel en het psalmboek als PDF uit de LaTeX-bron.

    python3 tools/maak_pdf.py            # beide
    python3 tools/maak_pdf.py psalmboek  # alleen het psalmboek (of: bijbel)

Stappen: tools/latex2bron.py (LaTeX -> bronnen, pointering) -> tools/psalmboek.py (bronnen ->
latex/gen/) -> lualatex (twee keer, voor de inhoudsopgave). De PDF's komen in docs/
(docs/bijbel.pdf, docs/psalmboek.pdf). Vereist LuaLaTeX met de lettertypen TeX Gyre Pagella
en TeX Gyre Heros, en rsvg-convert voor de notenbalken.
"""
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
LATEX = os.path.join(ROOT, "latex")


def lualatex(name):
    for _ in range(2):
        env = dict(os.environ, SOURCE_DATE_EPOCH="1765152000", FORCE_SOURCE_DATE="1")  # vaste datum: PDF verandert alleen als de inhoud verandert
        r = subprocess.run(["lualatex", "-interaction=nonstopmode", "-halt-on-error", name + ".tex"],
                           cwd=LATEX, capture_output=True, text=True, env=env)
        if r.returncode:
            print(r.stdout[-3000:])
            raise SystemExit(f"lualatex {name}.tex mislukt (zie latex/{name}.log)")
    shutil.copy(os.path.join(LATEX, name + ".pdf"), os.path.join(ROOT, "docs", name + ".pdf"))
    print(f"gezet: docs/{name}.pdf")


def main(which):
    import latex2bron
    latex2bron.main([])
    if "psalmboek" in which:
        import psalmboek
        psalmboek.main()
    if not shutil.which("lualatex"):
        raise SystemExit("lualatex ontbreekt (TeX Live)")
    for name in which:
        lualatex(name)


if __name__ == "__main__":
    main([a for a in sys.argv[1:] if a in ("bijbel", "psalmboek")] or ["bijbel", "psalmboek"])
