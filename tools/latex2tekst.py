#!/usr/bin/env python3
"""Eenmalige omzetting (9 dec. 2026): latex/boeken/*.tex -> tekst/*.md (de nieuwe, eenvoudige bron)."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import latexbron as lb  # noqa: E402
import tekstbron as tb  # noqa: E402


def song_md(u):
    out = []
    if u["soort"] == "psalm":
        out.append(f"# Psalm {u['chapter']} | {u['kop']}")
    else:
        out.append(f"### {u['slug']} | {u['naam']} | {u['kop']}")
    for k in lb.SONG_HEAD:
        if u["meta"].get(k):
            out.append(f"{k}: {u['meta'][k]}")
    out.append("")
    if u["opschrift"]:
        out += [f"> {u['opschrift']}", ""]
    mk = lambda s: s.replace("\x01", "[recitatie] ").replace("\x03", "[formule] ")
    for it in u["items"]:
        if it[0] == "alinea":
            if out[-1] != "":
                out.append("")
        elif it[0] == "rubriek":
            out.append(f"~ {it[1]}")
        elif it[0] == "vers":
            out.append(f"[{it[1]}] " + mk(it[2][0]))
            out += ["    " + mk(x) for x in it[2][1:]]
        else:
            out += ["    " + mk(x) for x in it[1]]
    if u.get("doxologie"):
        if out[-1] != "":
            out.append("")
        out.append("[doxologie]")
    return "\n".join(out)


def chapter_md(u):
    out = [f"## {u['num']}"]
    for k in tb.META:
        if u["meta"].get(k):
            out.append(f"{k}: {u['meta'][k]}")
    out.append("")
    for para in u["tekst"].strip().split("\n\n"):
        for ln in para.split("\n"):
            ind = "    " if ln.lstrip(" ").startswith("\t") else ""
            out.append(ind + " ".join(ln.split()))
        out.append("")
    return "\n".join(out).rstrip()


def main():
    for root, _, names in os.walk(lb.BOEKEN):
        for n in sorted(names):
            if not n.endswith(".tex"):
                continue
            units = lb.read(os.path.join(root, n))
            out, last = [], None
            if units[0]["soort"] != "psalm":
                out.append(f"# {units[0]['boek']}")
            for u in units:
                if u["soort"] == "hoofdstuk":
                    out += ["", chapter_md(u)]
                elif u["soort"] == "ode":
                    if u["num"] != last:
                        out += ["", f"## {u['num']}"]
                    out += ["", song_md(u)]
                else:
                    out.append(song_md(u))
                last = u["num"]
            rel = os.path.relpath(os.path.join(root, n), lb.BOEKEN)[:-4] + ".md"
            dst = os.path.join(tb.TEKST, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            open(dst, "w", encoding="utf-8").write("\n".join(out).strip() + "\n")
            print("geschreven:", os.path.relpath(dst, ROOT))


if __name__ == "__main__":
    main()
