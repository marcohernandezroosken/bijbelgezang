#!/usr/bin/env python3
"""Pointeer een bron voor een Byzantijnse psalmtoon (Byz.1 ... Byz.8 in bronnen/modi.txt).

    python3 tools/byzantijns.py --toon bronnen/psalm1.txt   # alleen tonen (oud -> nieuw)

Proef (Marco 9 dec. 2026) naar Troelsgård, "Simple Psalmody in Byzantine Chant":
  * geen mediatie: elke gemarkeerde halfregel krijgt dezelfde formule (mediatie = slot);
  * de cadens ligt altijd op de laatste vier lettergrepen, los van de klemtoon
    ("cursive psalmodic cadence");
  * spaarzaam accent: hooguit één per halfregel, op een echte klemtoon (palmer.klemtoon), met
    één lettergreep ervoor (voorbereiding) en één erna (afloop) vóór de cadens. Is er geen
    ruimte, dan vallen de drie accentnoten weg en is de halfregel recitatie + cadens. Van de
    passende klemtonen neemt hij de laatste (vlak vóór de cadens, zoals bij de voorbeelden);
  * staat er een pauze (dagger) in de halfregel, dan mag elk deel ervóór ook één accent krijgen
    (Marco 9 dec.: hooguit één per weergaveregel); psalmpoint geeft zo'n deel dan alleen de drie
    accentnoten (de formule loopt af na de afloop, de cadens valt weg);
  * de intonatie (als de toon er een heeft) alleen in het eerste vers, zoals bij de andere tonen.
De formule in modi.txt is dus altijd 3 accentnoten + 4 cadensnoten.
"""
import os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import psalmpoint as pp
import palmer as pa

N_ACC, N_CAD = 3, 4


def plaats(soort):
    """soort[i] = kind of syllable i (palmer.soort). -> {syllable index: separator}."""
    L = len(soort)
    marks = {}
    if not L:
        return marks
    first = max(0, L - N_CAD)
    acc = [s for s in range(1, L - N_CAD - 1) if soort[s] == "klem"]
    if acc:
        s = acc[-1]
        for i in (s - 1, s, s + 1):
            marks[i] = "|"
        for i in range(first, L):
            marks[i] = "|"
        return marks
    for i in range(first, L):
        marks[i] = "|"
    marks[first] = "||" * (N_ACC + N_CAD - (L - first))     # skip the accent (and cut the cadence)
    return marks


def plaats_deel(soort):
    """A part before a pause: only the accent (prep, ^accent, lead-off), on the last stress
    with a syllable before and after it inside the part."""
    acc = [s for s in range(1, len(soort) - 1) if soort[s] == "klem"]
    return {i: "|" for i in (acc[-1] - 1, acc[-1], acc[-1] + 1)} if acc else {}


def pointeer_regel(text, intro_n=0):
    text = pa.strip(text)
    toks = text.split()
    seg, segs = 0, []
    for t in toks:
        segs.append(seg)
        if t in ("*", "†", "+") or t.endswith(("*", "†")):
            seg += 1
    last = segs[-1] if segs else 0
    words = []
    for ti, t in enumerate(toks):
        if t in ("*", "†", "+"):
            words.append((ti, t, [], "", None))
            continue
        pre, core, post = pa.kern(t)
        sy = pa.lettergrepen(core)
        words.append((ti, pre, sy, post, pa.klemtoon(core, sy) if sy else None))
    allsyl = [(ti, j) for (ti, pre, sy, post, k) in words for j in range(len(sy))]
    intro_syl = set(allsyl[:intro_n])
    flat = [(ti, j, pa.soort(sy, k, j)) for (ti, pre, sy, post, k) in words if segs[ti] == last
            for j in range(len(sy)) if (ti, j) not in intro_syl]
    marks = plaats([x[2] for x in flat])
    sep = {(flat[i][0], flat[i][1]): mk for i, mk in marks.items()}
    for d in range(last):                              # parts before a pause: one accent each
        part = [(ti, j, pa.soort(sy, k, j)) for (ti, pre, sy, post, k) in words if segs[ti] == d
                and not (sy and toks[ti] in ("*", "†", "+"))
                for j in range(len(sy)) if (ti, j) not in intro_syl]
        for i, mk in plaats_deel([x[2] for x in part]).items():
            sep[(part[i][0], part[i][1])] = mk
    out = []
    for (ti, pre, sy, post, k) in words:
        if not sy:
            out.append(pre)
            continue
        s = ""
        for j, x in enumerate(sy):
            mk = sep.get((ti, j), "")
            if not mk and j > 0 and (ti, j - 1) in intro_syl:
                mk = "/"
            s += (mk + pre if j == 0 else mk) + x
        out.append(s + post)
    return " ".join(out)


def herpointeer(path, toon_only=False):
    meta, verses = pp.parse_file(path)
    if not (meta["mediation"] or meta["ending"]):
        return []
    lines = open(path, encoding="utf-8").read().split("\n")
    n_int = len(pp.INTRO_TOK.findall(meta["intonation"])) if meta["intonation"] else 0
    changes, first = [], True
    for v in verses:
        for i, line in enumerate(v["lines"]):
            text, _, ln = line[:3]
            if i not in v["marked"]:
                first = False
                continue
            new = pointeer_regel(text, n_int if first else 0)
            first = False
            if new != text:
                changes.append((v["number"], text, new))
                src = lines[ln - 1]
                if text not in src:
                    raise SystemExit(f"{path}:{ln}: regel niet gevonden")
                lines[ln - 1] = src.replace(text, new, 1)
    if not toon_only:
        open(path, "w", encoding="utf-8").write("\n".join(lines))
    return changes


if __name__ == "__main__":
    args = sys.argv[1:]
    for f in [a for a in args if a != "--toon"]:
        for num, a, b in herpointeer(f, True):
            print(f"  {num}: {a}\n  {' ' * len(str(num))}  {b}")
