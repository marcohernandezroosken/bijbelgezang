#!/usr/bin/env python3
"""LaTeX-bron (latex/boeken/) -> bronnen van de site, met automatische pointering.

    python3 tools/latex2bron.py             # schrijft bronnen/*.txt en bronnen/bijbel/*.txt
    python3 tools/latex2bron.py --controle  # schrijft niets, meldt alleen wat er zou veranderen
    python3 tools/latex2bron.py --forceer   # ook als een bron met de hand bewerkt is

De LaTeX is leidend: bewerk de vertaling in latex/boeken/ en draai dit script (build.py doet
dat zelf ook). Elke gegenereerde bron krijgt een controleregel; is een bron daarna met de hand
bewerkt, dan stopt het script in plaats van die wijziging te overschrijven.

Pointering:
  * welke halfregels een formule krijgen: elke nieuwe regel is de volgende helft van de melodie
    (mediatie, slot, mediatie ...) en een lege regel begint de melodie opnieuw, los van de versnummers
    (Marco 29 dec.); een regel die op † (+) eindigt loopt door in de volgende, ook over een lege regel of
    versnummer heen; heeft een blok een oneven aantal halfregels, dan is de eerste recitatie. Afwijken: \\recitatie (geen formule) of
    \\formule (wel een formule) aan het begin van de regel;
  * `%@ pointering: palmer`: de lettergrepen zet tools/palmer.py (Palmers regels, POINTERING.md);
    een eigen `|` in tekst/ (Marco 12 dec.) legt vast waar de formule begint, palmer.py zet de
    rest van die halfregel; regels zonder `|` gaan helemaal automatisch;
  * anders (pointering met de hand: Mariám, Zacharías): de bestaande pointering
    blijft staan zolang de tekst van die halfregel gelijk blijft; is de tekst veranderd, dan
    zet palmer.py die regel en meldt het script dat.
"""
import hashlib
import os
import re
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import psalmpoint as pp  # noqa: E402
import latexbron as lb  # noqa: E402
import palmer  # noqa: E402
import tex2bron as tb  # noqa: E402
import bijbel  # noqa: E402
import tekstbron as tb_  # noqa: E402

BRONNEN = os.path.join(ROOT, "bronnen")
CONTROLE = "# controle: "
MELD = []


def digest(text):
    body = "\n".join(l for l in text.split("\n") if not l.startswith(CONTROLE))
    return hashlib.sha256(body.encode("utf-8")).hexdigest()[:16]


def stamp(text, src):
    """Bovenaan: waar de bron vandaan komt + een controlegetal (zie write)."""
    text = (f"# GEGENEREERD uit {src} door tools/latex2bron.py; bewerk {src}, niet dit bestand\n"
            + text.rstrip("\n") + "\n")
    return CONTROLE + digest(text) + "\n" + text


def roles(body):
    """body-regels -> {regelindex: True (formule) / False (recitatie)}, per blok tussen lege regels."""
    verses, cur = [], None                                 # blokken tussen lege regels (Marco 29 dec.; was: per vers)
    for i, line in enumerate(body):
        s = line.strip()
        if not s:
            cur = None
        if not s or s.startswith(("~", "#")):
            continue
        if cur is None:
            cur = []
            verses.append(cur)
        cur.append(i)
    text = lambda i: re.sub(r"^(\d+\.\s+|Op\. 5:13\s+)", "", body[i].strip()).lstrip("\x01\x03")
    out = {}
    runs, run = [], []
    for v in verses:
        run.append(v)
        if not pp.TRAIL_PAUSE.search(text(v[-1])):
            runs.append(run)
            run = []
    if run:
        runs.append(run)
    for run in runs:
        groups, g = [], []
        for i in (i for v in run for i in v):
            g.append(i)
            if not pp.TRAIL_PAUSE.search(text(i)):
                groups.append(g)
                g = []
        if g:
            groups.append(g)
        start = len(groups) % 2
        for gi, grp in enumerate(groups):
            for i in grp:
                out[i] = False
            out[grp[-1]] = gi >= start
    for i in out:                                          # \recitatie / \formule
        t = re.sub(r"^(\d+\.\s+|Op\. 5:13\s+|\s+)", "", body[i])
        if t.startswith("\x01"):
            out[i] = False
        elif t.startswith("\x03"):
            out[i] = True
    return out


def strip_marks(s):
    return re.sub(r"(?:\|\|)+|\||=|/", "", s)


PALMER = {}                                              # bron -> tekst met Palmers pointering


def song_bron(u, old_path):
    """Een psalm/ode -> tekst van de bron, gepointeerd."""
    head, body = lb.song_lines(u)
    rol = roles(body)
    meta_toon = u["meta"].get("toon", "")
    hand = not u["meta"].get("pointering", "").lower().startswith("palmer")
    lines, vast = [], {}
    for i, line in enumerate(body):
        line = line.replace("\x01", "").replace("\x03", "")
        m = re.match(r"^(\d+\.\s+|Op\. 5:13\s+|\s+)(.*)$", line)
        if m and "|" in m.group(2):                      # eigen '|' van de vertaler (Marco 12 dec.)
            pre, t = m.groups()
            t, plek = palmer.hand_begin(t)
            line = pre + t
            if meta_toon and not hand:
                vast[" ".join(t.split())] = plek
                if not rol.get(i):
                    rol[i] = True
                    MELD.append(f"{u['pos']}: '|' in een gereciteerde regel, die krijgt nu een formule: {t}")
        if m and rol.get(i) and meta_toon:
            pre, t = re.match(r"^(\d+\.\s+|Op\. 5:13\s+|\s+)(.*)$", line).groups()
            t = tb.point_line(t, "C C", "C", "")            # alleen: deze regel heeft een formule
            line = pre + t
        lines.append(line)
    text = "\n".join(head) + "\n\n" + "\n".join(lines) + "\n"
    if not meta_toon:                                       # recto tono: geen pointering
        return text
    with tempfile.NamedTemporaryFile("w", suffix=".txt", dir=BRONNEN, delete=False,
                                     encoding="utf-8") as f:
        f.write(text)
        tmp = f.name
    pal = None
    try:
        palmer.herpointeer(tmp, vast=vast)               # de versimpelde pointering (standaard)
        MELD.extend(f"{u['pos']}: {w}" for w in palmer.WARN)
        palmer.WARN.clear()
        out = open(tmp, encoding="utf-8").read()
        if not hand:                                     # Palmers pointering: de andere optie
            open(tmp, "w", encoding="utf-8").write(text)
            palmer.herpointeer(tmp, vast=vast, stijl="palmer")
            palmer.WARN.clear()
            pal = open(tmp, encoding="utf-8").read()
    finally:
        os.unlink(tmp)
    if hand:
        out = re.sub(r"^pointering:\s*palmer\n", "", out, flags=re.M)
        out = keep_hand(out, old_path, u)
    PALMER[old_path] = pal
    return out


def body_items(text):
    """[(regelindex, prefix, tekst)] van de vers- en vervolgregels (na de kop)."""
    lines = text.split("\n")
    k = lines.index("")
    out = []
    for i in range(k, len(lines)):
        m = re.match(r"^(\d+\.\s+|Op\. 5:13\s+|\s+)(\S.*)$", lines[i])
        if m and not lines[i].lstrip().startswith(("#", "~")):
            out.append((i, m.group(1), m.group(2)))
    return lines, out


def keep_hand(new, old_path, u):
    """Pointering met de hand: zet de oude pointering terug waar de tekst gelijk is."""
    if not os.path.exists(old_path):
        MELD.append(f"{os.path.relpath(old_path, ROOT)}: nieuw, gepointeerd met palmer.py")
        return new
    old_lines, old = body_items(open(old_path, encoding="utf-8").read())
    lines, cur = body_items(new)
    pool = {}
    for _, pre, t in old:
        pool.setdefault((pre.strip(), strip_marks(t)), []).append(t)
    for i, pre, t in cur:
        key = (pre.strip(), strip_marks(t))
        if pool.get(key):
            lines[i] = pre + pool[key].pop(0)
        elif pp.FORMSEP.search(t):
            MELD.append(f"{os.path.relpath(old_path, ROOT)} {pre.strip() or '(vervolg)'}: "
                        f"tekst gewijzigd, opnieuw gepointeerd: {t}")
    return "\n".join(lines)


def write(path, text, src, args):
    rel = os.path.relpath(path, ROOT)
    text = stamp(text, src)
    if os.path.exists(path):
        cur = open(path, encoding="utf-8").read()
        if cur == text:
            return False
        m = re.search(r"^" + re.escape(CONTROLE) + r"(\w+)$", cur, re.M)
        if m and m.group(1) != digest(cur) and "--forceer" not in args:
            raise SystemExit(f"{rel} is met de hand bewerkt na het genereren. Zet die wijziging in de "
                             f"LaTeX ({src}) en draai opnieuw, of gebruik --forceer.")
    if "--controle" in args:
        print("zou veranderen:", rel)
        return True
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(text)
    print("geschreven:", rel)
    return True


def write_tex(path, text, src, args):
    """latex/boeken/ is gegenereerd uit tekst/: zelfde controle als bij de bronnen."""
    head = f"% GEGENEREERD uit {src} door tools/latex2bron.py; bewerk {src}, niet dit bestand\n"
    text = head + text
    text = "% controle: " + digest(text.replace("% controle: ", CONTROLE)) + "\n" + text
    rel = os.path.relpath(path, ROOT)
    if os.path.exists(path):
        cur = open(path, encoding="utf-8").read()
        if cur == text:
            return
        m = re.search(r"^% controle: (\w+)$", cur, re.M)
        body = "\n".join(l for l in cur.split("\n") if not l.startswith("% controle: "))
        if (not m or m.group(1) != digest(body)) and "--forceer" not in args:
            raise SystemExit(f"{rel} is met de hand bewerkt. Zet de wijziging in {src} en draai opnieuw, "
                             f"of gebruik --forceer.")
    if "--controle" in args:
        print("zou veranderen:", rel)
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(text)
    print("geschreven:", rel)


def main(args):
    """tekst/*.md (de bron) -> latex/boeken/*.tex + bronnen/; zonder tekst/ leest het de LaTeX."""
    units = []
    if os.path.isdir(tb_.TEKST):
        for root, _, names in os.walk(tb_.TEKST):
            if os.path.basename(root) in tb_.GEEN_VERTALING:
                continue
            for n in sorted(names):
                if not n.endswith(".md") or n == "LEESMIJ.md":
                    continue
                f = os.path.join(root, n)
                us = tb_.read(f)
                units += us
                rel = os.path.relpath(f, tb_.TEKST)[:-3] + ".tex"
                write_tex(os.path.join(lb.BOEKEN, rel), tb_.book_tex(us), os.path.relpath(f, ROOT), args)
    else:
        for f in sorted(lb._walk(lb.BOEKEN)):
            if f.endswith(".tex"):
                for u in lb.read(f):
                    u["src"] = os.path.relpath(f, ROOT)
                    units.append(u)
    seen = {}
    for u in units:
        if u["soort"] == "hoofdstuk":
            book = bijbel.BY_NAME.get(bijbel.ALIAS.get(u["boek"], u["boek"]))
            if not book:
                raise SystemExit(f"{u['pos']}: onbekend boek {u['boek']!r} (zie BOOKS in bijbel.py)")
            path = os.path.join(BRONNEN, "bijbel", f"{book[1]}-{u['num']}.txt")
            text = lb.bible_txt(u, u["src"])
        elif u["soort"] == "psalm":
            path = os.path.join(BRONNEN, f"psalm{u['num']}.txt")
            text = song_bron(u, path)
        else:
            path = os.path.join(BRONNEN, f"{u['slug']}.txt")
            text = song_bron(u, path)
        if path in seen:
            raise SystemExit(f"{u['pos']}: {os.path.relpath(path, ROOT)} komt ook uit {seen[path]}")
        seen[path] = u["pos"]
        write(path, text, u["src"], args)
        if PALMER.get(path):                             # bronnen/palmer/: de optie 'Palmer'
            write(os.path.join(BRONNEN, "palmer", os.path.basename(path)), PALMER[path], u["src"], args)
    for w in MELD:
        print("LET OP:", w)
    return units


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except lb.TexFout as e:
        raise SystemExit(f"fout in de LaTeX: {e}")
