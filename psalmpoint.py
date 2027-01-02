#!/usr/bin/env python3
"""
psalmpoint.py - compact psalm-tone pointing above/below the text.  PDF + HTML.

The reciting note (tenor) gets NO mark; think of the text itself as the line
on which the tenor C sits.  Every other note is a small oval note head above
the syllable (higher than the tenor) or below it (lower than the tenor).  The
height encodes the pitch.  Ledger lines work like those above or below a G
clef: with C on a line, D and B are in a space (no line), E and A are ON a
line, G sits below the A line, F is on a line with another line above it -
every line between the tenor and the note is drawn.  A formula note ON the
tenor (often one note of a podatus or clivis) gets a short line through it when
the tenor sits on a line.  Notes sung on one
syllable (podatus = rising, clivis = falling) are two note heads joined by a
slur (legato).  No stems.

INPUT FILE   (see psalm14.txt)
----------
    label:       Psalm            (header line 1 is "PSALM 14")
    chapter:     14
    psalmtitle:  Een psalm van David.
    heading:     auto             (auto = first 5 words of verse 1; or write it)
    heading_words: 5
    subtitle:    Toon VIII.5
    tenor:       C                (reciting note, default C)
    intonation:  GAC              (first syllables of the FIRST verse only)
    intonation_each_verse: no     (yes = every mediation half-verse: Benedictus, Magnificat)
    plechtig:    no               (ja = Palmers plechtige vorm, modi.txt '<toon>-plechtig'; zie POINTERING.md)
    mediation:   DC               (first half of each verse)
    ending:      BCA(G-A)         (second half of each verse)
    tenor_on_line: yes

    1. O Heer, wie zal verblijven in Uw taber|na|kel?
       En wie zal zich legeren in Uw |hei|li|ge |berg?
    5. Zijn goud heeft Hij niet gegeven tegen |ren|te,
       en Hij heeft geen geschenk ontvangen tegen |de |on|schul=di|ge.

* The tone is written ONCE, in the header; the text only says where it goes.
  Usually just 'toon: VIII.5': the intonation, reciting note, mediation and
  ending then come from modi.txt (next to the source file, else bronnen/).
  'alternatief:' (Palmer's other choices) is no longer used or shown.
  A separator starts a syllable that carries a note (the text up to the next
  separator or space), also in the middle of a word (taber|na|kel):
      |    the next note of the formula
      =    the same note as the syllable before: the formula is lengthened
           (schul=di: schul = A, di = A again)
      ||   skip one note of the formula, then the next note
  The separators are never printed.
* The formula starts at the first separator of the half-line and runs left to
  right.  When the text ends before the formula, its final notes are left out:
  the abruptus is implicit ('|berg' gets only B C A, without (G-A)).
* (G-A) = several notes on ONE syllable (rising = podatus, falling = clivis).
  A letter is the nearest such note to the tenor; G' = octave up, F, = octave
  down.  A note equal to the tenor is not drawn but does use up a syllable.
* The marked half-lines alternate through the whole song, also across verse
  numbers: 1st = mediation (printed with a '*'), 2nd = ending, and so on.  A
  half-line without separators is plain recitation and is not counted.  A song
  without mediation / ending in the header is sung recto tono (all on the tenor);
  then every line counts as a half-line, except a line ending in a pause (* or †):
  that half-line goes on in the next line (also across a verse number).
* The intonation notes go to the FIRST syllables of the first verse, marked or
  not (O = G, Heer = A, wie = C).  Separators inside the words of the
  intonation only split them (Ge|luk|zalig with FG: Ge = F, luk = G).
* A line starting with a number (or a reference such as "Op. 5:13") starts a
  new verse; the lines below it (without a number) are the next lines of the
  same verse.  Lines starting with # are comments.  A mediation half-line starts
  flush, an ending half-line is indented (see song_layout); when the chant goes on
  across a verse number, the space between the verses is left out.
* A line starting with '~' is a rubric (e.g. '~ Diapsalma'): printed in italics
  after the verse above it, not sung.
* Pauses inside a half-line (both printed as †, both end the display line):
                              *  = pause, the next line keeps the same indentation
                              †  = the same
  (a lone + is accepted in place of †).  The formula goes on the part after the
  last pause.  Every mediation is followed by a printed '*'.

USAGE
-----
    python3 psalmpoint.py psalm14.txt            # -> psalm14.pdf + psalm14.html
    python3 psalmpoint.py psalm14.txt --only html
    python3 psalmpoint.py psalm14.txt --style numbers
    python3 psalmpoint.py psalm14.txt --size 12 --step 2.6 --paper a5

All lines are equally far apart.  That distance is the smallest one at which
no note touches a note or the text of a neighbouring line, so it is set by
the deepest / highest note used; a smaller --step makes the notes (and the
line distance) smaller.

Requires:  pip install reportlab      (HTML output needs nothing)
"""
import argparse
import html
import os
import re, unicodedata
import sys

from reportlab.graphics import renderPDF
from reportlab.lib.pagesizes import A4, A5
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

LETTERS = "CDEFGAB"
PUNCT = "\"'“”‘’«».,;:!?()[]—–-…"
ACCENT = (0.55, 0.17, 0.12)
ACCENT_HEX = "#8c2b1f"
NOTE = (0.29, 0.29, 0.28)          # charcoal for the note heads / slurs (not pure black)
NOTE_HEX = "#49494b"
# Symbols glued to the last word as an extra 'syllable'.  PAUSE and DAGGER look the
# same (a dagger: a pause inside a half-line); DAGGER also starts a new display line.
# MEDIANT is the asterisk printed after every mediation (the end of the first half).
PAUSE = " †"                  # pause inside a half-line, the line goes on
DAGGER = "\u00a0†"            # pause inside a half-line + new display line
MEDIANT = " *"                # after the mediation
SYMS = (PAUSE, DAGGER, MEDIANT)
SEP = re.compile(r"(\*|†|(?<!\S)\+(?!\S))")
TRAIL_PAUSE = re.compile(r"(\*|†|(?<!\S)\+)\s*$")   # line goes on in the next line
SYLSEP = re.compile(r"((?:\|\|)+|\||=|°|/)")   # syllable separators | = || / ('||' first)
FORMSEP = re.compile(r"((?:\|\|)+|\||=|°)")   # the ones that carry a formula note (not '/')

# ---- note geometry (unit = one pitch step; y up; y = 0 is the tenor level) --
LONG, SHORT, TILT = 1.18, 0.74, 20     # semi-axes of the oval, tilt in degrees (slanted like engraved note heads)
HALF_W, HALF_H = LONG, SHORT           # visual half size of the oval
PITCH = 3.0                            # distance between notes of one neume
LINE_OVER = 0.75                       # ledger line overhang
LINE_W, SLUR_W = 0.2, 0.22
LINE_W_LIJN = 0.32                     # experiment 'één lijn': hoofdlijn en hulplijnen even dik
SLUR_GAP, SLUR_BULGE = 0.2, 0.9
VK = 0.72                              # vertical compression of the pitch steps
VK_LIJN = float(os.environ.get("VK_LIJN", "1.1"))   # idem in de notatie met één lijn (iets ruimer, Marco 7 dec.)
NOTATIE_LIJN = os.environ.get("NOTATIE", "lijn") == "lijn"   # experiment: één reciteerlijn boven de tekst


def neume_geometry(steps, on_line, skip_tenor=False):
    """steps = pitch steps relative to the tenor, one neume.
    -> (shapes, (x0, y0, x1, y1)).
    shapes: ('line',xa,y,xb) | ('head',x,y) | ('slur',x0,y0,x1,y1,bulge)"""
    n = len(steps)
    VK = VK_LIJN if skip_tenor else globals()["VK"]
    xs = [(k - (n - 1) / 2) * PITCH for k in range(n)]
    below = min(steps) < 0
    shapes = []
    if skip_tenor:                                    # 'één lijn': one ledger line per level, joined
        levels = {}                                   # within the slurred group (first..last note on it)
        for x, s in zip(xs, steps):
            d = 1 if s > 0 else -1
            for m in range(2, abs(s) + 1, 2):
                levels.setdefault(d * m, []).append(x)
        for lv, lx in sorted(levels.items()):
            shapes.append(("line", min(lx) - HALF_W - LINE_OVER, lv * VK, max(lx) + HALF_W + LINE_OVER))
    for x, s in zip(xs, steps) if not skip_tenor else []:   # ledger lines
        if s == 0 and skip_tenor:                      # experiment 'één lijn': the line is already there
            continue
        if s == 0 and on_line:                         # a note ON the tenor line (often in a
            shapes.append(("line", x - HALF_W - LINE_OVER, 0, x + HALF_W + LINE_OVER))  # podatus)
            continue
        d = 1 if s > 0 else -1
        for m in range(1, abs(s) + 1):
            if (m % 2 == 0) == on_line:
                shapes.append(("line", x - HALF_W - LINE_OVER, d * m * VK, x + HALF_W + LINE_OVER))
    for x, s in zip(xs, steps):
        shapes.append(("head", x, s * VK))
    dirn = -1 if below else 1
    for k in range(n - 1):                            # slurs
        off = dirn * (HALF_H + SLUR_GAP)
        shapes.append(("slur", xs[k], steps[k] * VK + off, xs[k + 1], steps[k + 1] * VK + off,
                       dirn * SLUR_BULGE))
    bx0 = by0 = 1e9
    bx1 = by1 = -1e9
    for sh in shapes:
        if sh[0] == "head":
            a, b, c_, d = sh[1] - HALF_W, sh[2] - HALF_H, sh[1] + HALF_W, sh[2] + HALF_H
        elif sh[0] == "line":
            a, b, c_, d = sh[1], sh[2] - LINE_W, sh[3], sh[2] + LINE_W
        else:
            peak = 0.75 * sh[5]
            a, c_ = sh[1], sh[3]
            b, d = min(sh[2], sh[4], sh[2] + peak, sh[4] + peak), \
                max(sh[2], sh[4], sh[2] + peak, sh[4] + peak)
        bx0, by0, bx1, by1 = min(bx0, a), min(by0, b), max(bx1, c_), max(by1, d)
    return shapes, (bx0, by0, bx1, by1)


def slur_points(sh):
    _, x0, y0, x1, y1, b = sh
    x0, x1 = x0 + 0.35, x1 - 0.35
    dx = (x1 - x0) * 0.25
    return (x0, y0), (x0 + dx, y0 + b), (x1 - dx, y1 + b), (x1, y1)


# ---- fonts -----------------------------------------------------------------
FONT_CANDIDATES = [  # (regular, bold, italic)
    ("/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/CrimsonText-Regular.ttf",
     "/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/CrimsonText-Bold.ttf",
     "/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/CrimsonText-Italic.ttf"),
    ("/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
     "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
     "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"),
    ("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
     "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
     "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf"),
    ("/Library/Fonts/Times New Roman.ttf", "/Library/Fonts/Times New Roman Bold.ttf",
     "/Library/Fonts/Times New Roman Italic.ttf"),
    ("C:/Windows/Fonts/times.ttf", "C:/Windows/Fonts/timesbd.ttf", "C:/Windows/Fonts/timesi.ttf"),
]


def register_fonts(user_font=None):
    cands = ([(user_font, user_font, user_font)] if user_font else []) + FONT_CANDIDATES
    for reg, bold, ital in cands:
        if os.path.exists(reg):
            pdfmetrics.registerFont(TTFont("Body", reg))
            pdfmetrics.registerFont(TTFont("BodyBold", bold if os.path.exists(bold) else reg))
            pdfmetrics.registerFont(TTFont("BodyItalic", ital if os.path.exists(ital) else reg))
            return "Body", "BodyBold", "BodyItalic"
    return "Times-Roman", "Times-Bold", "Times-Italic"


# ---- parsing ---------------------------------------------------------------
class Flat(int):
    """A note written with a trailing '♭' (B♭ etc., Marco 21 dec.: tonus peregrinus):
    same diatonic step/position as the plain letter, a semitone lower in pitch (see
    native_white_midi) and drawn with a flat sign before the notehead (html_neume)."""


def note_step(tok, tenor):
    letter = tok[0].upper()
    d = (LETTERS.index(letter) - LETTERS.index(tenor)) % 7
    step = d if d <= 3 else d - 7
    step += 7 * (tok.count("'") - tok.count(","))
    return Flat(step) if "♭" in tok else step


def transpose_target(meta):
    """The reciting note actually rendered. 'transpose' may be a note letter (A-G) or a
    signed number of steps up/down (e.g. '+3', '-2', 'up 4', 'down 1'; clamped to +-4).
    Returns (letter, flips_parity); an odd diatonic shift swaps line <-> space."""
    t = (meta.get("transpose") or "").strip().upper()
    if not t:
        return meta["tenor"], False
    m = re.search(r"(UP|DOWN)?\s*([+-]?\d+)", t)          # numeric shift?
    if m:
        n = int(m.group(2))
        if m.group(1) == "DOWN":
            n = -abs(n)
        elif m.group(1) == "UP":
            n = abs(n)
        n = max(-4, min(4, n))                            # up to four notes up or down
        letter = LETTERS[(LETTERS.index(meta["tenor"]) + n) % 7]
        return letter, (abs(n) % 2 == 1)
    if t[0] in LETTERS:                                    # a note letter
        d = (LETTERS.index(t[0]) - LETTERS.index(meta["tenor"])) % 7
        return t[0], (d % 2 == 1)
    return meta["tenor"], False


def effective_on_line(meta):
    """Ledger-line parity for the text notation: does the reciting note sit ON a line?
    Without transposition: 'tenor_on_line' (default yes).  With 'transpose', the
    rendered reciting note decides, as it sits on the treble staff (G clef): E G B D
    are on a line, F A C in a space -- so after 'transpose: G' the tenor is always on a
    line and the notes one step above / below it never get a ledger line, whatever
    the mode's own reciting note is (F of mode II, D of mode VII ...)."""
    letter, _ = transpose_target(meta)
    if letter == meta["tenor"] and not (meta.get("transpose") or "").strip():
        return yes(meta["tenor_on_line"])
    dia = _anchor_octave(letter) * 7 + LETTERS.index(letter)   # E4 = line 1 of the staff
    return (dia - (4 * 7 + LETTERS.index("E"))) % 2 == 0


PITCH_CLASS = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def transposed_pitch(meta, step):
    """(letter, octave) for a pitch 'step' diatonic steps from the (transposed) tenor.
    The rendered reciting note is the 'transpose' target, else the tenor; it is kept
    near the staff (reciting C->C5, F->F4, G->G4)."""
    target, _ = transpose_target(meta)
    bi = LETTERS.index(target)
    boct = 5 if bi <= 2 else 4
    idx = bi + step
    return LETTERS[idx % 7], boct + idx // 7


def _white_midi(letter, octave):
    return (octave + 1) * 12 + PITCH_CLASS[letter]


def _anchor_octave(letter):
    return 5 if LETTERS.index(letter) <= 2 else 4           # keep the note near the staff


def native_white_midi(meta, step):
    """MIDI of the plain white note 'step' diatonic steps from the NATIVE reciting
    note (no transposition, no accidentals) -- the chant as originally notated.
    A Flat step (explicit '♭' in the source, Marco 21 dec.) is a semitone lower;
    true_pitch_name picks this up automatically (it already spells any such
    difference from the 'white' pitch as an accidental)."""
    bi = LETTERS.index(meta["tenor"])
    idx = bi + step
    m = _white_midi(LETTERS[idx % 7], _anchor_octave(meta["tenor"]) + idx // 7)
    return m - 1 if isinstance(step, Flat) else m


def transpose_delta(meta):
    """Semitones to shift the whole chant so the native reciting note lands on the
    transposed reciting note. A TRUE transposition: every interval is preserved, so
    it sounds exactly like the original tone, only higher or lower (no key signature
    is imposed, so a modal tone is not bent into a major key)."""
    target, _ = transpose_target(meta)
    return _white_midi(target, _anchor_octave(target)) - native_white_midi(meta, 0)


def step_to_midi(meta, step):
    return native_white_midi(meta, step) + transpose_delta(meta)


def true_pitch_name(meta, step):
    """Pitch with the accidental that the true transposition requires, spelled for
    music21 (e.g. 'F#4' transposing a C-tone to G, but a natural 'F' for an A-tone)."""
    letter, octave = transposed_pitch(meta, step)
    alt = step_to_midi(meta, step) - _white_midi(letter, octave)
    acc = {2: "##", 1: "#", 0: "", -1: "-", -2: "--"}.get(alt, "")
    return letter + acc + str(octave)


def read_note(s, i):
    if i >= len(s) or s[i].upper() not in LETTERS:
        raise ValueError(f"note letter A-G expected at '{s[i:i + 5]}' in pointing '{s}'")
    j = i + 1
    while j < len(s) and s[j] in "',":
        j += 1
    if j < len(s) and s[j] == "♭":                  # flat (mol), e.g. 'B♭' (see note_step)
        j += 1
    return s[i:j], j


def parse_notes(s, tenor):
    """'DC', 'BC(G-A)', 'GAC' -> list of neumes (a neume = list of pitch steps)."""
    out, i = [], 0
    while i < len(s):
        c = s[i]
        if c.isspace() or c in ".…^":         # '^' = accent mark (see accents())
            i += 1
        elif c == "(":
            j = s.find(")", i)
            if j < 0:
                raise ValueError(f"missing ')' in '{s}'")
            inner, k, steps = s[i + 1:j], 0, []
            while k < len(inner):
                if inner[k] in " -–":
                    k += 1
                    continue
                tok, k = read_note(inner, k)
                steps.append(note_step(tok, tenor))
            out.append(steps)
            i = j + 1
        else:
            tok, i = read_note(s, i)
            out.append([note_step(tok, tenor)])
    return out


def accents(s):
    """Indices of the accented neumes in a formula: '^' before a note or group
    ('^DC^BC' -> {0, 2}). The accents (Palmer's comma above the note) do not change
    the notes; they are drawn in the tone formula and tell where the stress falls."""
    out, k, i, acc = set(), 0, 0, False
    while i < len(s):
        c = s[i]
        if c == "^":
            acc = True
        elif c == "(" or c.upper() in LETTERS:
            if acc:
                out.add(k)
            acc = False
            k += 1
            if c == "(":
                i = s.find(")", i)
            else:
                while i + 1 < len(s) and s[i + 1] in "',":
                    i += 1
        i += 1
    return out


def yes(v):
    return str(v).strip().lower() in ("yes", "ja", "true", "1")


def auto_pointing(text, formula):
    """Place a tone formula on the LAST pause-segment of a half-line that carries
    marked (|) syllables, leaving everything before it as recitation. Returns a
    '=>'-style pointing string aligned to the segment's pauses (* / †)."""
    parts = SEP.split(text)
    segs, seps = parts[0::2], parts[1::2]
    idx = next((k for k in range(len(segs) - 1, -1, -1) if FORMSEP.search(segs[k])), None)
    if idx is None:
        return ""
    pseg = ["" for _ in segs]
    pseg[idx] = formula
    out = pseg[0]
    for k in range(len(seps)):
        out += " " + seps[k] + " " + pseg[k + 1]
    return out


MODE_FIELDS = ("intonation", "reciting note", "mediation", "ending")


def load_modes(path):
    """modi.txt -> {modus: {intonation, reciting note, mediation, ending}}.
    One mode per line: name, intonation, reciting note, mediation, ending
    (whitespace-separated), and optionally a 6th column with a SECOND reciting
    note (tonus peregrinus, Marco 21 dec.): the note the second half of every
    verse recites on, still written as a plain A-G letter; '#' starts a comment."""
    modes = {}
    with open(path, encoding="utf-8") as f:
        for ln, line in enumerate(f, 1):
            line = line.split("#", 1)[0].strip()
            if not line:
                continue
            parts = line.split()
            if len(parts) not in (5, 6):
                raise ValueError(f"{path}:{ln}: expected 'modus intonatie reciteertoon "
                                 f"mediatie slot [reciteertoon2]', got {line!r}")
            modes[parts[0]] = dict(zip(MODE_FIELDS, parts[1:5]))
            modes[parts[0]]["reciting note 2"] = parts[5] if len(parts) == 6 else ""
    for name, m in list(modes.items()):            # '-nk': accent op stijgende noten (proef Marco 10 dec.)
        if name.endswith(("-nl", "-plechtig")) or m["ending"] == "-":
            continue
        modes[name + "-nk"] = dict(m, mediation=stijgend(m["mediation"], m["reciting note"]),
                                   ending=m["ending"] if name in NK_PALMER_SLOT
                                   else stijgend(m["ending"], m["reciting note"]))
    return modes


NK_PALMER_SLOT = {"I.4"}      # '-nk' met Palmers accent in het slot (Marco 10 dec.: I.4 op noot 3, niet 4)


def stijgend(formula, tenor):
    """Proef '-nk' (Marco 10 dec. 2026, POINTERING.md § 11): de accenten ('^') niet op Palmers
    komma's maar op de noten die omhoog gaan: hoger dan de noot ervoor (de eerste: dan de
    reciteertoon), of een groep die in zichzelf stijgt (podatus). Bij een stijgende loop
    (G A B) alleen de top. 'GAB^GE' (A) -> 'GA^BGE'; '^ED^CD' (D) -> '^EDC^D'."""
    toks = INTRO_TOK.findall(formula)
    ns = parse_notes(formula, tenor)
    acc, prev = [], 0
    for i, n in enumerate(ns):
        if n[0] > prev or max(n) > n[0]:
            acc.append(i)
        prev = n[-1]
    acc = [i for i in acc if not (i + 1 in acc and ns[i + 1][0] > ns[i][-1])]
    return "".join(("^" if i in acc else "") + t.lstrip("^") for i, t in enumerate(toks))


def modes_file(src):
    """modi.txt next to the source file, else bronnen/modi.txt beside this script."""
    for d in (os.path.dirname(os.path.abspath(src)),
              os.path.join(os.path.dirname(os.path.abspath(__file__)), "bronnen")):
        p = os.path.join(d, "modi.txt")
        if os.path.exists(p):
            return p
    raise FileNotFoundError("modi.txt not found (needed for 'toon:')")


def apply_mode(meta, src):
    """Fill intonation / reciting note / mediation / ending from the mode named in
    'toon:'. The header may not give them as well (one place for every mode).
    A mode whose name ends in '-nl' (II.1-nl, proef Marco 9 dec.) is an ordinary mode here;
    tools/palmer.py points it with the Dutch accent rule (POINTERING.md § 10)."""
    name = meta["toon"].split()[-1]               # 'III.1' (also accepts 'Toon III.1')
    modes = load_modes(modes_file(src))
    if name not in modes:
        raise ValueError(f"{src}: toon {name!r} staat niet in modi.txt")
    for k in MODE_FIELDS:            # (the reciting note from the mode wins over 'tenor:')
        if meta.get(k):
            raise ValueError(f"{src}: '{k}:' en 'toon:' samen; zet de noten alleen in modi.txt")
    meta.update(modes[name])
    if yes(meta["plechtig"]):           # Magnificat / Benedictus: Palmer's solemn form
        sol = modes.get(name.split(".")[0] + "-plechtig")
        if not sol:
            raise ValueError(f"{src}: geen plechtige vorm voor toon {name} in modi.txt")
        meta["intonation"], meta["mediation"] = sol["intonation"], sol["mediation"]
        meta["intonation_each_verse"] = "ja"
    if not meta["subtitle"]:
        meta["subtitle"] = f"Toon {name.removesuffix('-nk').removesuffix('-nl')}"         # Palmers andere keuzes niet tonen (Marco, 6 dec.)


def rubriek_html(rb, extra=""):
    """Een rubriek (cursief, niet gezongen) of, met '§ ', een kop boven een stuk uit een ander hoofdstuk."""
    if rb.startswith("§ "):
        return f'<p class="perikoop">{esc(rb[2:])}</p>'
    return f'<p class="rubric{extra}">{esc(rb)}</p>'


def parse_file(path):
    meta = {"label": "Psalm", "chapter": "", "psalmtitle": "", "heading": "auto", "heading_words": "5",
            "subtitle": "", "tenor": "C", "reciting note": "", "reciting note 2": "", "intonation": "", "intonation_each_verse": "no", "plechtig": "no", "pointering": "",
            "tenor_on_line": "yes", "transpose": "", "legend": "no", "title": "",
            "mediation": "", "ending": "", "toon": "", "alternatief": "", "psalmgewijs": ""}
    keys = "|".join(sorted(meta, key=len, reverse=True))
    key_re = re.compile(rf"^({keys})\s*:\s*(.*)$", re.I)
    num_re = re.compile(r"^\s*(\d+(?::\d+)?)\.?\s+(.*)$")   # ook "5:9" bij een nieuw hoofdstuk
    lab_re = re.compile(r"^\s*((?:[1-3]\s?)?[A-Za-z]{1,6}\.\s?\d+[:,]\d+(?:[-–]\d+)?)\s+(.*)$")
    verses = []
    with open(path, encoding="utf-8") as f:
        raw = f.read().splitlines()
    for ln, line in enumerate(raw, 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line.lstrip()[:1] in "~§":                  # rubric after the verse above; '§' = kop boven een stuk
            rb = line.strip()[1:].strip()
            if line.lstrip().startswith("§"):
                rb = "§ " + rb                         # kop met de verzen van het stuk (Marco 19 dec.)
            if verses:
                verses[-1].setdefault("rubrics", []).append(rb)
            else:                                      # before verse 1 (e.g. '1 Alf')
                meta.setdefault("lead_rubrics", []).append(rb)
            continue
        m = key_re.match(line.strip())
        if m and not verses:
            meta[m.group(1).lower()] = m.group(2).strip()
            continue
        mlab = lab_re.match(line)                      # eerst een verwijzing ("1 Cor. 5:7"), anders was "1" het vers
        mnum = None if mlab else num_re.match(line)
        m = mnum or mlab
        if m:
            # a verse introduced by a reference label (e.g. "Op. 5:13"), such as the
            # doxology / Gloria, gets extra space above it
            nr = m.group(1)
            # rode verteltekst vlak erboven met hetzelfde versnummer ("~ 15 This is a faithful saying, ..."): het nummer
            # staat daar al en wordt niet herhaald (Marco 19 dec.); niet bij een letterkop als '~ 1 Alf' (één woord).
            # Ook bij een verwijzing met afgekorte boeknaam ("~ 1 Tim. 1:15 ...", Marco 23 dec.): vandaar "m" i.p.v.
            # alleen "mnum" hier.
            vorige = (verses[-1].get("rubrics") or [""])[-1] if verses else \
                ((meta.get("lead_rubrics") or [""])[-1] or meta.get("psalmtitle", ""))
            if m and re.match(rf"^{re.escape(nr)} \S+ \S+", vorige):
                nr = ""
            verses.append({"number": nr, "lines": [], "alternate": mnum is None})
            line = m.group(2)
        if not verses:
            verses.append({"number": None, "lines": []})
        if "=>" in line:
            raise ValueError(f"line {ln}: '=>' is no longer used: put the mediation and "
                             f"ending in the header and point with | = ||")
        verses[-1]["lines"].append([line.strip(), "", ln])
    if meta["toon"]:                           # "toon: III.1" -> the mode from modi.txt
        apply_mode(meta, path)
    if meta["reciting note"].strip():          # "reciting note:" is an alias for "tenor:"
        meta["tenor"] = meta["reciting note"]
    meta["tenor"] = (meta["tenor"].strip().upper() or "C")[0]
    if meta["tenor"] not in LETTERS:
        raise ValueError("tenor must be a letter A-G")
    # Tonus peregrinus (Marco 21 dec.): the second half of every verse recites on a
    # DIFFERENT note (modi.txt's 6th column). Everything else -- the mediation/ending
    # formulas, the pointing -- is still written with plain A-G letters relative to
    # 'tenor' as usual (e.g. 'G' for a note a step below an A tenor); only the plain
    # recitation of an 'end'-role line (see song_layout's 'roles') needs to know how
    # far below/above the tenor that second reciting note sits (html_line_sing).
    meta["tenor2"] = (meta["reciting note 2"].strip().upper() or "")[:1]
    if meta["tenor2"] and meta["tenor2"] not in LETTERS:
        raise ValueError("reciting note 2 must be a letter A-G")
    # The header's mediation / ending go on the marked (| = ||) half-lines.  They
    # alternate through the whole song, also across verse numbers (a half-verse may
    # stand in a verse of its own): 1st = mediation (printed with a '*'), 2nd = ending
    # ...  Unmarked lines are plain recitation and are not counted -- except in a song
    # without mediation / ending (recto tono), where every line is a half-line.
    formulas = bool(meta["mediation"] or meta["ending"])
    k = 0
    for v in verses:
        marked = [i for i, line in enumerate(v["lines"])
                  if FORMSEP.search(line[0]) or not (formulas or TRAIL_PAUSE.search(line[0]))]
        v["med"], v["marked"] = set(), set(marked)
        for i in marked:
            if k % 2 == 0:
                v["med"].add(i)
            k += 1
        for i in marked:
            formula = (meta["mediation"] if i in v["med"] else meta["ending"]) \
                or meta["ending"] or meta["mediation"]
            if formula:
                v["lines"][i][1] = auto_pointing(v["lines"][i][0], formula)
    if meta["intonation"]:
        if yes(meta["intonation_each_verse"]):
            # Benedictus / Magnificat (Palmer p. ix): the intonation in every verse, i.e.
            # at the start of every mediation half-verse (with the recitation lines that
            # lead into it, also across a verse number).  Omitted where the half-verse
            # is too short for it (Palmer omits it there too, Magnificat v. 2-3).
            start = None
            for v in verses:
                for i in range(len(v["lines"])):
                    if start is None:
                        start = (v, i)
                    if i in v["marked"]:
                        sv, si = start
                        if i in v["med"]:
                            intro = fit_intro(sv["lines"][si][0], meta["intonation"])
                            if intro:
                                sv["lines"][si] += [intro, True]   # True = strict (see build_words)
                        start = None
        elif meta["pointering"].strip().lower().startswith("palmer"):
            # Palmer-pointed source (tools/palmer.py): '/' splits, every | = || is a
            # formula note; the intonation only where it fits, else left out (Palmer
            # p. x, (d)).
            line = verses[0]["lines"][0]
            intro = fit_intro(line[0], meta["intonation"], merge=False)
            if intro:
                line += [intro, True]
        else:
            verses[0]["lines"][0].append(meta["intonation"])  # 4th item = intonation notes
    return meta, verses


INTRO_TOK = re.compile(r"\^?\([^)]*\)|\^?[A-Ga-g][,']*")


def fit_intro(text, intonation, merge=True):
    """The intonation for a half-verse of a Benedictus / Magnificat (Palmer p. ix, 278):
    whole when the syllables before the formula (its first | = ||) hold it, with its
    first two notes on one syllable when one syllable short (Palmer's 'My soul'),
    else left out ('' -- Palmer: 'The Intonation is omitted in these verses').
    Syllables are words, split by any separator ('/' only splits)."""
    toks = INTRO_TOK.findall(intonation)
    count, found = 0, False
    for tok in SEP.split(text)[0].split():
        parts = SYLSEP.split(tok)
        pieces = [(parts[0], None)] if parts[0] else []
        pieces += [(parts[k + 1], parts[k]) for k in range(1, len(parts), 2) if parts[k + 1]]
        for _, sep in pieces:
            if sep and sep != "/":
                found = True
                break
            count += 1
        if found:
            break
    if not found:
        count = 10 ** 6                                # no formula in this line
    if count >= len(toks):
        return intonation
    if merge and count == len(toks) - 1 and len(toks) >= 2:
        a, b = (t.lstrip("^").strip("()") for t in toks[:2])
        return f"({a}-{b})" + "".join(toks[2:])
    return ""


class Acc(str):
    """A syllable on an accented note of the formula (Palmer's '^' in modi.txt): the
    stressed syllable of the cadence. Printed bold (PDF and website)."""


class Dup(list):
    """A note sung again on the next syllable ('=' in the source). Drawn as an open (white)
    notehead on the '-nk' pages (proef Marco 10 dec.)."""


class Mov(str):
    """A syllable of the intonation, mediation or ending that is not an accent
    (also one on '=' or on the reciting tone). Printed italic."""


def build_words(text, notes, intro, ln, raw=False, acc=(), strict=False):
    """-> list of words; word = list of (syllable_text, neume_or_None).
    A separator starts a new syllable (the piece of text up to the next separator
    or space) and says how it is sung:
        |   the next note of the formula
        =   the SAME note as the syllable before (the formula is lengthened)
        ||  skip one note of the formula, then the next note
        /   only splits the word (no note: recitation or an intonation note)
    * The intonation ('intro') runs over the FIRST syllables of the line, one note
      per syllable, marked or not ('O Heer wie' with GAC -> O=G, Heer=A, wie=C);
      separators inside the words of the intonation only split them.
    * The mediation/ending ('notes') starts at the first separator after the
      intonation and runs left to right.  When the text ends before the formula,
      the remaining (final) notes are left out: the abruptus is implicit.
    Unmarked text is recitation."""
    words, order, marks, override = [], [], [], set()
    for tok in text.split():
        parts = SYLSEP.split(tok)
        pieces = [(parts[0], None)] if parts[0] else []
        for k in range(1, len(parts), 2):
            if parts[k + 1]:
                pieces.append((parts[k + 1], parts[k]))
        if not pieces:
            continue
        for si, (p, sep) in enumerate(pieces):         # '|^' = this syllable has the accent,
            if sep and sep != "/" and p.startswith("^"):   # whatever the formula says
                pieces[si] = (p[1:], sep)
                override.add((len(words), si))
        wi = len(words)
        words.append([p for p, _ in pieces])
        for si, (_, sep) in enumerate(pieces):
            if sep and sep != "/":                       # '/' only splits the word
                marks.append((len(order), (wi, si), sep))
            order.append((wi, si))                    # every syllable, in order
    if len(intro) > len(order):
        raise ValueError(f"line {ln}: intonation has {len(intro)} notes but the line "
                         f"has only {len(order)} syllables")
    assign, accented, dups = {}, set(), set()
    for k, nm in enumerate(intro):                     # intonation: first syllables
        assign[order[k]] = nm
    if notes:
        ni, prev = 0, None
        intro_words = {order[k][0] for k in range(len(intro))}
        for idx, pos, sep in marks:
            if idx < len(intro) or (pos[0] in intro_words and not strict):   # only splits an intonation word
                continue
            if sep == "=":
                if prev is None:
                    raise ValueError(f"line {ln}: '=' needs a note before it")
                assign[pos] = Dup([prev[-1]])
                dups.add(pos)
                continue
            if sep == "°":                             # Palmer's open note: the first pitch
                if ni >= len(notes):                   # of the NEXT note, which is not used up
                    raise ValueError(f"line {ln}: '°' needs a note after it")
                assign[pos] = [notes[ni][0]]
                dups.add(pos)
                continue
            if sep.startswith("||"):                   # '||||' skips two notes, ...
                ni += len(sep) // 2
            if ni >= len(notes):
                raise ValueError(f"line {ln}: more marked syllables than notes in the "
                                 f"formula ({len(notes)}); use '=' to repeat a note")
            assign[pos] = prev = notes[ni]
            if ni in acc and not (override and ni == max(acc)):   # '|^' replaces the last accent
                accented.add(pos)
            ni += 1
    accented |= override
    def neume_for(pos):                                # raw: keep tenor-pitch notes (not cleaned)
        a = assign.get(pos)
        return a if raw else clean(a, ln)
    moving = {pos for pos in order if assign.get(pos)}   # every syllable of the intonation,
                                                       # mediation or ending (keuze Marco 6 dec.)

    def kind(pos, s):                                  # bold accent / italic formula syllable
        if pos in accented:
            return Acc(s)
        if pos in moving:
            return Mov(s)
        return s
    return [[(kind((wi, si), s), neume_for((wi, si)))
             for si, s in enumerate(w)] for wi, w in enumerate(words)]


def build_line(text, pointing, tenor, ln, intro="", raw=False, strict=False):
    """One line of the file -> list of DISPLAY lines (every pause, * or †, ends one).
    The pause symbol is glued to the last word before it as an extra 'syllable'."""
    tparts = SEP.split(text)
    tsegs, tseps = tparts[0::2], tparts[1::2]
    psegs = SEP.split(pointing)[0::2] if pointing.strip() else []
    if len(psegs) > len(tsegs):
        raise ValueError(f"line {ln}: the pointing has more pause marks than the text")
    psegs += [""] * (len(tsegs) - len(psegs))
    lines = [[]]
    for k, (t, p) in enumerate(zip(tsegs, psegs)):
        if k:
            sym = "*" if tseps[k - 1] == "*" else "†"
            if lines[-1]:
                lines[-1][-1].append((PAUSE if sym == "*" else DAGGER, None))
            lines.append([])                               # every pause ends the display line
        lines[-1].extend(build_words(t, parse_notes(p, tenor),
                                     parse_notes(intro, tenor) if k == 0 else [], ln, raw,
                                     accents(p), strict))
    return [l for l in lines if l]


def source_line_display(meta, v, i, raw=False):
    """Source line i of verse v -> its display lines ('*' glued after a mediation)."""
    text, pointing, ln = v["lines"][i][:3]
    intro = v["lines"][i][3] if len(v["lines"][i]) > 3 else ""
    strict = len(v["lines"][i]) > 4 and v["lines"][i][4]
    disp = build_line(text, pointing, meta["tenor"], ln, intro, raw, strict)
    if i in v.get("med", ()) and disp and disp[-1] and disp[-1][-1][-1][0] not in SYMS:
        disp[-1][-1].append((MEDIANT, None))              # '*' after the mediation
    return disp


def display_lines(meta, v, raw=False):
    out = []
    for i in range(len(v["lines"])):
        out.extend(source_line_display(meta, v, i, raw))
    return out


def line_end(line):
    """The pause symbol a display line ends with (PAUSE / DAGGER), else None."""
    if line and line[-1] and line[-1][-1][0] in (PAUSE, DAGGER):
        return line[-1][-1][0]
    return None


def song_layout(meta, verses, raw=False):
    """Lay out the whole song -> one (disp, levels, joined) per verse.
    disp   = the verse's display lines, levels = indent level of each (0 = flush),
    joined = the verse goes on with a half-line that started in the verse above
             (the chant crosses the verse number): no verse gap in front of it.
    Indentation follows the chant, over the whole song (also across verse numbers):
      * a mediation half-line starts flush, an ending half-line starts at level 1;
        so after every mediation the ending jumps back to its own level, whatever
        the mediation did, and after every ending the next mediation is flush again;
      * every pause (* or †, both printed as a dagger) ends the display line, and
        the next display line keeps the same level;
      * an unmarked line belongs to the half-line of the next marked line (in a song
        without mediation / ending: the line it goes on in, after a pause);
        it always ends in a dagger: one is added when the source has no pause there."""
    roles, nxt = {}, "med"
    for vi in range(len(verses) - 1, -1, -1):
        v = verses[vi]
        for i in range(len(v["lines"]) - 1, -1, -1):
            if i in v.get("med", ()):
                nxt = "med"
            elif i in v.get("marked", ()):
                nxt = "end"
            roles[vi, i] = nxt
    out, level, prev_end, prev_role, prev_line = [], 0, None, None, None
    song_layout.rollen = []                           # per verse: "med" / "end" per display line (speler)
    for vi, v in enumerate(verses):
        disp, levels, joined = [], [], False
        song_layout.rollen.append([])
        for i in range(len(v["lines"])):
            role = roles[vi, i]
            for line in source_line_display(meta, v, i, raw):
                if prev_line and prev_end is None and role == prev_role:
                    prev_line[-1].append((DAGGER, None))       # same half-line goes on: always a †
                    prev_end = DAGGER
                if prev_end is None and role != prev_role:
                    level = 0 if role == "med" else 1          # a new half-line
                if not disp and vi:
                    joined = prev_end is not None or role == prev_role or role == "end"
                disp.append(line)
                levels.append(level)
                song_layout.rollen[-1].append(role)
                prev_end, prev_role, prev_line = line_end(line), role, line
        if v.get("rubrics"):
            prev_end, prev_role, prev_line = None, None, None  # a rubric breaks the chain
        out.append((disp, levels, joined and not verses[vi - 1].get("rubrics")))
    return out


def clean(neume, ln):
    if not neume or all(n == 0 for n in neume):
        return None
    if min(neume) < 0 < max(neume):
        raise ValueError(f"line {ln}: a neume with notes on both sides of the tenor "
                         f"is not supported")
    return neume


def heading_text(meta, verses):
    if meta["heading"].lower() != "auto":
        return meta["heading"]
    words = [w for w in verses[0]["lines"][0][0].replace("|", "").replace("/", "").split()
             if w not in ("*", "†", "+")]
    words = words[:int(meta["heading_words"])]
    return re.sub(r"[,.;:!?()\[\]«»“”‘’\"…*†]", "", " ".join(words)).strip()


def all_neumes(meta, verses):
    for v in verses:
        for words in display_lines(meta, v):
            for w in words:
                for _, nm in w:
                    if nm:
                        yield nm


# ============================================================================
# Tone formula  (a little music bar: intonation | tenor | mediation | tenor | ending)
# ============================================================================
# A stroked treble (G) clef, coordinates in line-spaces, origin on the G line, y up.
CLEF = [
    [("M", 0.30, 2.35),
     ("C", -0.55, 2.68, -1.02, 1.80, -0.18, 1.24),
     ("C", 0.80, 0.88, 1.00, -0.22, 0.00, -0.62),
     ("C", -1.02, -0.98, -1.10, 0.52, 0.00, 0.74),
     ("C", 0.82, 0.94, 0.72, 0.04, 0.05, -0.10)],
    [("M", 0.30, 2.35),
     ("C", 0.44, 1.40, 0.47, -0.10, 0.34, -1.58),
     ("C", 0.23, -2.42, -0.66, -2.34, -0.60, -1.50)],
]
CLEF_DOT = (-0.60, -1.52)          # little ball at the end of the tail


def cadence_formulas(meta, verses):
    """(mediation, ending) as note strings: the header's mediation/ending if given,
    else the pointing of the first and last line of verse 1 (its last pause-segment)."""
    v0 = verses[0]["lines"] if verses else []

    def last_seg(p):
        segs = [x for x in SEP.split(p)[0::2] if x.strip()] if p else []
        return segs[-1] if segs else ""
    med = meta.get("mediation") or (last_seg(v0[0][1]) if v0 else "")
    end = meta.get("ending") or (last_seg(v0[-1][1]) if v0 else "")
    return med, end


def tone_formula(meta, verses):
    """-> list of (kind, neumes): the intonation, reciting tone, mediation,
    reciting tone, ending -- taken from the intonation header and verse 1."""
    tenor = meta["tenor"]
    secs = []
    if meta["intonation"]:
        secs.append(("solid", parse_notes(meta["intonation"], tenor)))
    secs.append(("recite", [[0]]))
    med, end = cadence_formulas(meta, verses)
    if med:
        secs.append(("solid", parse_notes(med, tenor)))
        secs.append(("recite", [[0]]))
    if end:
        secs.append(("solid", parse_notes(end, tenor)))
    return secs


def tf_layout(secs, ls, first=True):
    """Primitives for one staff row (y up, bottom line y=0). first=draw a clef."""
    p, x = [], 0.0
    if first:
        p.append(("clef", x + 1.15 * ls, ls))         # G clef, spiral on line 2 (y=ls)
        x += 2.55 * ls
    else:
        x += 0.4 * ls
    ny = lambda step: (5 + step) * (ls / 2)            # C(tenor)=2.5ls (3rd space)
    for si, (kind, neumes) in enumerate(secs):
        if si:
            x += 0.55 * ls
            p.append(("vdash", x, 0, 4 * ls))
            x += 0.7 * ls
        for nm in neumes:
            if len(nm) == 1:
                p.append(("oval", x, ny(nm[0]), kind != "recite"))
                x += 1.35 * ls
            else:
                xs = []
                for st in nm:
                    p.append(("oval", x, ny(st), True))
                    xs.append((x, ny(st)))
                    x += 0.85 * ls
                p.append(("slur", xs[0][0], xs[-1][0], min(c for _, c in xs)))
                x += 0.55 * ls
    x += 0.5 * ls
    for k in range(5):                                 # 5 staff lines
        p.insert(0, ("hline", 0, x, k * ls))
    return p, x


def tf_clef_path(cx, gy, ls):
    """CLEF as a list of subpaths of absolute (M/C) ops, for SVG and PDF."""
    out = []
    for sub in CLEF:
        ops = []
        for op in sub:
            if op[0] == "M":
                ops.append(("M", cx + op[1] * ls, gy + op[2] * ls))
            else:
                ops.append(("C", cx + op[1] * ls, gy + op[2] * ls,
                            cx + op[3] * ls, gy + op[4] * ls,
                            cx + op[5] * ls, gy + op[6] * ls))
        out.append(ops)
    return out


def tf_split(secs):
    """Rows for the narrow layout: break after the mediation (before 2nd tenor)."""
    rec = [i for i, (k, _) in enumerate(secs) if k == "recite"]
    if len(rec) >= 2:
        return [secs[:rec[1]], secs[rec[1]:]]
    return [secs]


TOP_PAD, BOT_PAD = 0.6, 1.8         # line-spaces of room above / below the staff


def music_svg(rows, ls=10.0):
    rh = (4 + TOP_PAD + BOT_PAD) * ls
    laid = [tf_layout(secs, ls) for secs in rows]
    W = max(w for _, w in laid)
    H = rh * len(rows)
    rx, ry = 0.62 * ls, 0.42 * ls
    el = []
    for ri, (prim, _) in enumerate(laid):
        base = rh * ri + TOP_PAD * ls + 4 * ls         # svg-y of the bottom line
        Y = lambda yu: base - yu                        # y-up -> svg-y
        for it in prim:
            if it[0] == "hline":
                el.append(f'<line x1="{it[1]:.1f}" y1="{Y(it[3]):.1f}" x2="{it[2]:.1f}" '
                          f'y2="{Y(it[3]):.1f}" stroke="var(--note)" stroke-width="1.1"/>')
            elif it[0] == "vdash":
                el.append(f'<line x1="{it[1]:.1f}" y1="{Y(it[2]):.1f}" x2="{it[1]:.1f}" '
                          f'y2="{Y(it[3]):.1f}" stroke="var(--note)" stroke-width="1" '
                          f'stroke-dasharray="2.2 2.4" opacity=".55"/>')
            elif it[0] == "oval":
                cx, cy, fill = it[1], it[2], it[3]
                if fill:
                    el.append(f'<ellipse cx="{cx:.1f}" cy="{Y(cy):.1f}" rx="{rx:.1f}" '
                              f'ry="{ry:.1f}" fill="var(--note)"/>')
                else:
                    el.append(f'<ellipse cx="{cx:.1f}" cy="{Y(cy):.1f}" rx="{rx:.1f}" '
                              f'ry="{ry:.1f}" fill="none" stroke="var(--note)" stroke-width="1.5"/>')
            elif it[0] == "slur":
                x1, x2, yc = it[1], it[2], it[3]
                y0 = Y(yc - ry - 0.12 * ls)
                yb = Y(yc - ry - 0.8 * ls)
                el.append(f'<path d="M{x1:.1f} {y0:.1f}Q{(x1+x2)/2:.1f} {yb:.1f} {x2:.1f} {y0:.1f}" '
                          f'fill="none" stroke="var(--note)" stroke-width="1.3"/>')
            elif it[0] == "clef":
                for ops in tf_clef_path(it[1], it[2], ls):
                    d = ""
                    for o in ops:
                        d += (f'M{o[1]:.1f} {Y(o[2]):.1f}' if o[0] == "M" else
                              f'C{o[1]:.1f} {Y(o[2]):.1f} {o[3]:.1f} {Y(o[4]):.1f} '
                              f'{o[5]:.1f} {Y(o[6]):.1f}')
                    el.append(f'<path d="{d}" fill="none" stroke="var(--note)" '
                              f'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>')
                dx, dy = CLEF_DOT
                el.append(f'<circle cx="{it[1]+dx*ls:.1f}" cy="{Y(it[2]+dy*ls):.1f}" '
                          f'r="{0.2*ls:.1f}" fill="var(--note)"/>')
    return (f'<svg viewBox="0 0 {W:.1f} {H:.1f}" aria-hidden="true" '
            f'preserveAspectRatio="xMidYMid meet">{"".join(el)}</svg>')


# --- engraved version via music21 + showscore / OSMD (used for the HTML page) ----
def nk_marks(n, acc):
    """'-nk' (POINTERING.md § 11): {note index: {'wit', 'weg'}}. 'wit' = may be repeated: the
    note after each accent (the accent itself when the next note is an accent or there is none);
    'weg' = may fall away: the notes after the last accent, and the final note when it is an
    accent (not the only one)."""
    acc = sorted(acc)
    out = {}
    if not acc:
        return out
    for a in acc:
        d = a + 1 if a + 1 < n and a + 1 not in acc else a
        out.setdefault(d, set()).add("wit")
    for i in range(acc[-1] + 1, n):
        out.setdefault(i, set()).add("weg")
    if len(acc) > 1 and acc[-1] == n - 1:
        out.setdefault(n - 1, set()).add("weg")
    return out


def zonder_herhaling(f):
    """Een melisme zonder dezelfde noot twee keer achter elkaar (Marco 20 dec.: III.5 (B-A-A) -> (B-A),
    ook in andere modi); een groep van één noot verliest de haakjes. Alleen voor de versimpelde pointing."""
    def groep(m):
        uit = []
        for n in m.group(1).split("-"):
            if not uit or n.lstrip("^") != uit[-1].lstrip("^"):
                uit.append(n)
        return uit[0] if len(uit) == 1 else "(" + "-".join(uit) + ")"
    return re.sub(r"\(([^()]*)\)", groep, f) if f else f


def versimpel_melismen(meta, verses):
    """meta en verzen met zonder_herhaling op de formules (mediatie, slot, intonatie)."""
    meta = dict(meta)
    for k in ("mediation", "ending", "intonation"):
        if meta.get(k):
            meta[k] = zonder_herhaling(meta[k])
    nieuw = []
    for v in verses:
        regels, v = v["lines"], dict(v)
        v["lines"] = []
        for x in regels:
            x = list(x)
            x[1] = zonder_herhaling(x[1])
            if len(x) > 3 and isinstance(x[3], str):     # intonatie op deze regel
                x[3] = zonder_herhaling(x[3])
            v["lines"].append(x)
        nieuw.append(v)
    return meta, nieuw


def stijl_marks(n, acc, rol, meta):
    """Notenbalk bovenaan (Marco 13 dec.): {note index: {'doorz', 'weg'}} volgens de pointering
    van deze pagina. 'doorz' = mag herhaald worden (open halve noot), 'weg' = mag wegvallen
    (tussen haakjes). Versimpeld (POINTERING.md § 14): de laatste noot, beide. Palmer: herhalen
    op de noot na het eerste accent (als er twee accenten zijn met een noot ertussen) en op de
    laatste noot (bij II.1-slot en VII met twee accenten: op het laatste accent); wegvallen: de
    voorbereidende noten vóór het eerste accent en de noten na het laatste accent."""
    stijl = meta.get("pt_stijl", "")
    out = {}
    if not stijl or not n:
        return out
    if stijl == "versimpeld":
        out[n - 1] = {"doorz", "weg"}
        return out
    toon = (meta["toon"] or "").split()[-1] if meta["toon"] else ""
    toon = toon.removesuffix("-nl")
    fam = toon.split(".")[0]
    acc = sorted(acc)
    mech = (rol == "med" and fam in ("I", "VI")) or (rol == "slot" and toon in ("IV.7", "IV.9"))
    if mech or not acc:
        for i in range(n - 1):
            out.setdefault(i, set()).add("weg")
        return out
    opn = (fam == "VII" and len(acc) == 2) or (toon == "II.1" and rol == "slot")
    if len(acc) == 2 and acc[1] - acc[0] > 1:
        out.setdefault(acc[0] + 1, set()).add("doorz")
    out.setdefault(acc[-1] if opn else n - 1, set()).add("doorz")
    for i in list(range(acc[0])) + list(range(acc[-1] + 1, n)):
        out.setdefault(i, set()).add("weg")
    return out


def formula_sequence(meta, verses):
    """The tone formula as a list of measures (one per section, for the dividers).
    Each measure is a list of events: ('n', step, beats) a note, ('r', beats) a rest,
    ('p', [steps], beats) a slurred group. The reciting tone is a 4-beat note; the
    final note of a cadence line (mediation, ending) is two quarter notes + a half
    rest, and a trailing reciting-C in a cadence is omitted."""
    tenor = meta["tenor"]
    intro = parse_notes(meta["intonation"], tenor) if meta["intonation"] else []
    med_s, end_s = cadence_formulas(meta, verses)
    med = parse_notes(med_s, tenor) if med_s else []
    end = parse_notes(end_s, tenor) if end_s else []

    def plain(neumes):
        return [("n", ne[0], 1) if len(ne) == 1 else ("p", ne, [1] * len(ne)) for ne in neumes]

    nk = (meta["toon"] or "").strip().endswith("-nk")

    def cadence(neumes, acc=(), rol="slot"):
        """The last note of the line is lengthened to a half note (two beats), then a
        half rest (two quarter-rests / a breath). A 4th item True = accented (^).
        '-nk' (Marco 10 dec.): all quarter notes; a 5th item = {'wit'} for a note that may be
        repeated (drawn hollow) and/or {'weg'} for one that may fall away (in brackets)."""
        evs = []
        if not nk and meta.get("pt_stijl") == "versimpeld":   # alleen de eerste noot is accent
            acc = {0} if acc else set()
        mk = nk_marks(len(neumes), acc) if nk else stijl_marks(len(neumes), acc, rol, meta)
        for k, g in enumerate(neumes):
            last = (k == len(neumes) - 1) and not nk
            wit = 2 if "wit" in mk.get(k, ()) else 1        # '-nk': a note that may be repeated is
            fl = set(mk.get(k, set()))
            if "doorz" in fl and not last:                  # pointing (Marco 13 dec.): a note that may be
                fl.add("wit")                               # repeated = an open half note (sounds 1 beat)
            if len(g) == 1:                                 # a half note: drawn hollow
                evs.append(("n", g[0], 2 if last or "doorz" in fl else wit, k in acc, fl))
            else:                                 # podatus/clivis: last note lengthened if final
                qls = [wit] * len(g)
                if last or "doorz" in fl:         # (pointing: only the repeated last note open)
                    qls[-1] = 2
                evs.append(("p", g, qls, k in acc, fl))
        evs.append(("r", 2))
        return evs

    if intro and intro[-1] == [0]:               # omit the redundant third intro note (reciting C)
        intro = intro[:-1]
    measures = []
    if intro:
        measures.append(plain(intro))
    measures.append([("n", 0, 4)])               # reciting tenor (hollow whole note)
    if med:
        measures.append(cadence(med, accents(med_s), "med"))
    # Tonus peregrinus (Marco 22 dec.): the second half recites on 'tenor2' (modi.txt's
    # 6th column) instead of the main tenor -- shown here too, not only in html_whole.
    basis2 = note_step(meta["tenor2"], tenor) if meta.get("tenor2") else 0
    measures.append([("n", basis2, 4)])           # reciting tenor
    if end:
        measures.append(cadence(end, accents(end_s)))
    return measures


def key_fifths_of(meta, measures):
    """The key signature that the true transposition implies (C-tone -> G: one sharp,
    A-tone -> G: two flats), so the sharps/flats stand next to the clef instead of at the
    notes. Not imposed on the music: the pitches stay those of true_pitch_name. Falls back
    to 0 (accidentals at the notes) if a note of the formula contradicts the signature."""
    fifths = (transpose_delta(meta) * 7) % 12
    fifths = fifths - 12 if fifths > 6 else fifths
    if not fifths:
        return 0
    order = "FCGDAEB" if fifths > 0 else "BEADGCF"
    in_key = {c: (1 if fifths > 0 else -1) for c in order[:abs(fifths)]}
    for events in measures:
        for ev in events:
            steps = [ev[1]] if ev[0] == "n" else ev[1] if ev[0] == "p" else []
            for st in steps:
                nm = true_pitch_name(meta, st)[:-1]
                alt = nm.count("#") - nm.count("-")
                if in_key.get(nm[0], 0) != alt:
                    return 0
    return fifths


def build_formula_xml(meta, verses):
    """MusicXML for the tone formula. Notes come from the intonation header and
    verse 1. Raises if music21 is absent."""
    from music21 import stream, note, clef, bar, spanner, metadata, meter, key, articulations
    from music21.musicxml import m21ToXml
    name = lambda step: true_pitch_name(meta, step)             # true pitch (e.g. F# at G)
    part = stream.Part()
    part.partName = ""
    part.partAbbreviation = ""
    slurs = []

    def mknote(step, ql):
        n = note.Note(name(step), quarterLength=ql)
        n.stemDirection = "none"
        return n

    def accent(n):
        """Palmer's accent, subtly: a small tenuto stroke under the note."""
        t = articulations.Tenuto()
        t.placement = "below"
        n.articulations.append(t)

    measures = formula_sequence(meta, verses)
    built = []
    for events in measures:
        m = stream.Measure()
        for ev in events:
            if ev[0] == "r":
                m.append(note.Rest(quarterLength=ev[1]))
            elif ev[0] == "n":
                n = mknote(ev[1], ev[2])
                if len(ev) > 3 and ev[3]:
                    accent(n)
                m.append(n)
            else:                                          # "p": a slurred group (podatus/clivis)
                ns = [mknote(s, q) for s, q in zip(ev[1], ev[2])]
                if len(ev) > 3 and ev[3]:
                    accent(ns[0])                          # accent on the first note of the group
                for n in ns:
                    m.append(n)
                slurs.append((ns[0], ns[-1]))
        built.append(m)
    built[0].insert(0, clef.TrebleClef())
    built[0].insert(0, key.KeySignature(key_fifths_of(meta, measures)))   # voortekening na de sleutel
    for i, m in enumerate(built):
        beats = sum(e.quarterLength for e in m.notesAndRests)
        m.insert(0, meter.TimeSignature(f"{int(beats)}/4"))
        m.rightBarline = bar.Barline("none" if i == len(built) - 1 else "dotted")  # divider
        part.append(m)
    for a, b in slurs:
        part.append(spanner.Slur(a, b))
    sc = stream.Score([part])
    sc.insert(0, metadata.Metadata())
    sc.metadata.title = ""
    sc.metadata.composer = ""
    return m21ToXml.GeneralObjectExporter(sc).parse().decode("utf-8")


def osmd_lib():
    """De OSMD-bibliotheek (één gedeeld bestand docs/osmd.min.js, 15 dec.: niet meer in elke pagina)."""
    import showscore
    return open(os.path.join(os.path.dirname(showscore.__file__), "opensheetmusicdisplay.min.js"), encoding="utf-8").read()


def osmd_fragment(meta, verses, osmd_src=None):
    """An HTML fragment that renders the tone formula with OSMD (via showscore).
    Returns None if music21 / showscore are not installed."""
    import os
    import json
    try:
        import showscore
        xml = build_formula_xml(meta, verses)
        xml = re.sub(r'"P[0-9a-f]{32}"', '"P1"', xml)   # vaste part-id: geen loze wijzigingen bij elke build
    except Exception:
        return None
    pkg = os.path.dirname(showscore.__file__)
    loader = open(os.path.join(pkg, "showscore.js")).read()
    osmd = "" if osmd_src else open(os.path.join(pkg, "opensheetmusicdisplay.min.js"), encoding="utf-8").read()
    rules = ["RenderTimeSignatures", "RenderMeasureNumbers", "RenderPartNames"]
    before = "".join(f"openSheetMusicDisplay.EngravingRules.{r}=false;" for r in rules)
    # after render: shorten the full-height barlines into centred half-height "semi-lines"
    after = ("(function(){var s=document.getElementById('tone-staff').querySelector('svg');"
             "if(!s)return;s.querySelectorAll('rect').forEach(function(r){"
             "var w=+r.getAttribute('width'),h=+r.getAttribute('height'),y=+r.getAttribute('y');"
             "if(w<=1.6&&h>20){var nh=h*0.5;r.setAttribute('y',(y+(h-nh)/2).toFixed(2));"
             "r.setAttribute('height',nh.toFixed(2));}});})();")
    weg, k = [], 0                              # '-nk': brackets around the notes that
    for events in formula_sequence(meta, verses):          # may fall away (OSMD draws no notehead
        for ev in events:                                  # parentheses: added after rendering,
            cnt = len(ev[1]) if ev[0] == "p" else 1        # by the order of the stave notes)
            if len(ev) > 4 and "weg" in ev[4]:
                weg.extend(range(k, k + cnt))
            k += cnt
    if weg:
        after += ("(function(){var s=document.getElementById('tone-staff').querySelector('svg');"
                  f"if(!s)return;var w={json.dumps(weg)},ns=s.querySelectorAll('.vf-stavenote');"
                  "w.forEach(function(i){var g=ns[i];if(!g)return;var h=g.querySelector('.vf-notehead')||g,"
                  "b=h.getBBox(),f=b.height*1.25;['(',')'].forEach(function(c,j){"
                  "var t=document.createElementNS('http://www.w3.org/2000/svg','text');t.textContent=c;"
                  "t.setAttribute('x',(j?b.x+b.width+f*.08:b.x-f*.38).toFixed(2));"
                  "t.setAttribute('y',(b.y+b.height/2+f*.33).toFixed(2));t.setAttribute('font-size',f.toFixed(2));"
                  "t.setAttribute('fill','#49494b');t.setAttribute('font-family','serif');g.appendChild(t);});});})();")
    loader = loader.replace("openSheetMusicDisplay.render();",
                            before + "openSheetMusicDisplay.render();" + after)
    opts = {"autoResize": False, "backend": "svg", "drawTitle": False, "drawPartNames": False,
            "drawingParameters": "compacttight", "defaultColorMusic": NOTE_HEX,
            "renderSingleHorizontalStaffline": True}      # one line; SVG scales via CSS
    po = {"div_id": "tone-staff", "offline_script": osmd, "xml_data": xml}
    if osmd_src:                                 # gedeeld bestand: laden met <script src>
        po = {"div_id": "tone-staff", "osmd_src": osmd_src, "xml_data": xml}
        loader = loader.replace("loadOSMDLibrary().then(renderScore);",
                                "var s=document.createElement('script');s.src=python_options.osmd_src;"
                                "s.onload=function(){renderScore(window.opensheetmusicdisplay);};document.head.appendChild(s);")
        loader = re.sub(r'\n\s*console\.log\([^\n]*', '', loader)
    script = (loader.replace("$$osmd_options", json.dumps(opts))
              .replace("$$python_options", json.dumps(po)))
    return ('<div class="music"><div id="tone-staff"></div></div>'
            f'<script>{script}</script>')


def audio_notes(meta, verses):
    """[(midi_or_null, beats)] for the tone formula (null = a rest / silence)."""
    out = []
    for events in formula_sequence(meta, verses):
        for ev in events:
            if ev[0] == "r":
                out.append([None, ev[1]])
            elif ev[0] == "n":                             # ('-nk': a hollow note still sounds one beat)
                out.append([step_to_midi(meta, ev[1]), 1 if "wit" in (ev[4:5] or [()])[0] else ev[2]])
            else:
                for s, q in zip(ev[1], ev[2]):
                    out.append([step_to_midi(meta, s), 1 if "wit" in (ev[4:5] or [()])[0] else q])
    return out


def transpose_options(meta):
    """(<option> html, base reciting midi) for the Toonhoogte selector, +-4 notes."""
    letter, octave = transposed_pitch(meta, 0)
    dia0 = (octave - 5) * 7 + LETTERS.index(letter)
    base_m = (octave + 1) * 12 + PITCH_CLASS[letter]
    html = ""
    for o in range(-4, 5):
        dia = dia0 + o
        lt = LETTERS[dia % 7]
        oc = 5 + dia // 7
        m = (oc + 1) * 12 + PITCH_CLASS[lt]
        diff = "0" if o == 0 else (f"+{o}" if o > 0 else str(o))
        html += (f'<option value="{m}"{" selected" if o == 0 else ""}>{lt}{oc} ({diff})</option>')
    return html, base_m


def audio_player(meta, verses):
    """A small Web-Audio player (gentle additive-organ) with a transpose selector."""
    import json
    notes = audio_notes(meta, verses)
    if not notes:
        return ""
    options, base_m = transpose_options(meta)
    js = """(function(){
 var notes=%s, bpm=101, beat=60/bpm, baseM=%d, ac=null;
 var sel=document.getElementById("trSel"), btn=document.getElementById("playBtn");
 var voices=[], timer=null, playing=false;
 function label(){ btn.textContent = playing ? "■ Stop" : "♪ Beluister";
  btn.classList.toggle("playing", playing); }
 function stop(){ voices.forEach(function(o){try{o.stop();}catch(e){}}); voices=[];
  if(timer){clearTimeout(timer); timer=null;} playing=false; label(); }
 function tone(t,f,dur){
  var g=ac.createGain(); g.connect(ac.destination);
  g.gain.setValueAtTime(0,t); g.gain.linearRampToValueAtTime(0.14,t+0.05);
  g.gain.setValueAtTime(0.14,t+dur-0.14); g.gain.linearRampToValueAtTime(0,t+dur);
  [[1,1],[2,0.5],[3,0.28],[4,0.14]].forEach(function(h){
   var o=ac.createOscillator(); o.type="sine"; o.frequency.value=f*h[0];
   var gg=ac.createGain(); gg.gain.value=h[1]; o.connect(gg); gg.connect(g);
   o.start(t); o.stop(t+dur); voices.push(o);});
 }
 btn.addEventListener("click",function(){
  if(playing){ stop(); return; }                       // press again = pause/stop
  if(!ac) ac=new (window.AudioContext||window.webkitAudioContext)();
  ac.resume(); var shift=(+sel.value)-baseM, t=ac.currentTime+0.12, total=0;
  notes.forEach(function(n){var d=n[1]*beat;
   if(n[0]!==null){tone(t,440*Math.pow(2,(n[0]+shift-69)/12),d*0.95);} t+=d; total+=d;});
  playing=true; label(); timer=setTimeout(stop,(total+0.3)*1000);
 });
})();""" % (json.dumps(notes), base_m)
    return ('<div class="audio">'
            f'<label class="trsel">Toonhoogte <select id="trSel">{options}</select></label>'
            '<button id="playBtn" class="playbtn">♪ Beluister</button></div>'
            f'<script>{js}</script>')


# ============================================================================
# PDF
# ============================================================================
class Style:
    def __init__(self, fonts, size, step, mode, on_line):
        self.font, self.bold, self.italic = fonts
        self.size, self.step, self.mode, self.on_line = size, step, mode, on_line
        self.ascent, self.descent = 0.68 * size, 0.22 * size
        self.gap = 0.42                          # tenor level from the text (notes sit close)
        self.num_size = max(5.5, size * 0.5)

    def extent(self, nm):
        """-> (kind, size in pt above text top / below text bottom, half width)"""
        if self.mode == "numbers":
            lab = "-".join(str(abs(n)) for n in nm)
            return ("d" if min(nm) < 0 else "u"), self.num_size + 1.8, \
                0.3 * self.num_size * len(lab)
        _, bb = neume_geometry(nm, self.on_line)
        half = (bb[2] - bb[0]) / 2 * self.step
        if min(nm) < 0:
            return "d", self.gap - bb[1] * self.step, half
        return "u", self.gap + bb[3] * self.step, half


def pdf_neume(c, st, cx, ref_y, neume):
    shapes, _ = neume_geometry(neume, st.on_line)
    k = st.step
    c.setFillColorRGB(*NOTE)
    c.setStrokeColorRGB(*NOTE)
    c.setLineCap(1)
    for sh in shapes:
        if sh[0] == "line":
            c.setLineWidth(max(0.35, LINE_W * k))
            c.line(cx + sh[1] * k, ref_y + sh[2] * k, cx + sh[3] * k, ref_y + sh[2] * k)
        elif sh[0] == "head":
            c.saveState()
            c.translate(cx + sh[1] * k, ref_y + sh[2] * k)
            c.rotate(TILT)
            c.scale(LONG * k, SHORT * k)
            c.circle(0, 0, 1, stroke=0, fill=1)
            c.restoreState()
        else:
            p0, p1, p2, p3 = [(cx + x * k, ref_y + y * k) for x, y in slur_points(sh)]
            p = c.beginPath()
            p.moveTo(*p0)
            p.curveTo(*p1, *p2, *p3)
            c.setLineWidth(max(0.4, SLUR_W * k))
            c.drawPath(p, stroke=1, fill=0)
    c.setLineCap(0)


def pdf_mark(c, st, cx, base_y, neume):
    top, bottom = base_y + st.ascent, base_y - st.descent
    below = min(neume) < 0
    if st.mode == "numbers":
        label = "-".join(str(abs(n)) for n in neume)
        c.setFont(st.font, st.num_size)
        c.setFillGray(0)
        w = c.stringWidth(label, st.font, st.num_size)
        y = bottom - 1.0 - st.num_size * 0.72 if below else top + 1.2
        c.drawString(cx - w / 2, y, label)
    else:
        ref = (bottom - st.gap) if below else (top + st.gap)
        pdf_neume(c, st, cx, ref, neume)


def sw(st, text):
    return pdfmetrics.stringWidth(text.replace("\u00a0", " "), st.font, st.size)


def syl_font(st, syl):
    """Accented syllables (Acc) are set in bold, the other formula syllables (Mov) in italic."""
    return st.bold if isinstance(syl, Acc) else st.italic if isinstance(syl, Mov) else st.font


def ssw(st, syl):
    """Width of one syllable in its own font."""
    return pdfmetrics.stringWidth(syl.replace("\u00a0", " "), syl_font(st, syl), st.size)


def wsw(st, word):
    """Width of a word (list of (syllable, neume)), accented syllables bold."""
    return sum(ssw(st, s) for s, _ in word)


def layout_rows(words, st, first_avail, next_avail):
    """Wrap whole words into rows -> [[(x, word), ...], ...]"""
    space = sw(st, " ")
    rows, cur, x, avail = [], [], 0.0, first_avail
    for w in words:
        ww = wsw(st, w)
        if cur and x + ww > avail:
            rows.append(cur)
            cur, x, avail = [], 0.0, next_avail
        cur.append((x, w))
        x += ww + space
    if cur:
        rows.append(cur)
    return rows


def row_text_width(st, row):
    if not row:
        return 0.0
    x, word = row[-1]
    return x + wsw(st, word)


def row_marks(st, row):
    out = []
    for x, word in row:
        pos = x
        for syl, nm in word:
            if nm:
                core = syl.strip(PUNCT) or syl
                lead = len(syl) - len(syl.lstrip(PUNCT))
                f = syl_font(st, syl)
                w = lambda t: pdfmetrics.stringWidth(t, f, st.size)
                out.append((pos + w(syl[:lead]) + w(core) / 2, nm))
            pos += ssw(st, syl)
    return out


def abs_marks(st, x_left, row):
    out = []
    for cx, nm in row_marks(st, row):
        kind, ext, half = st.extent(nm)
        out.append((x_left + cx - half, x_left + cx + half, kind, ext))
    return out


def needed_gap(prev, nxt):
    """Space needed between the text of one row and the text of the next one."""
    d = [(a, b, e) for a, b, k, e in prev if k == "d"]
    u = [(a, b, e) for a, b, k, e in nxt if k == "u"]
    gap = max([e for *_, e in d] + [e for *_, e in u] + [0])
    for a, b, e in d:                       # notes that collide add up
        for a2, b2, e2 in u:
            if a < b2 and a2 < b:
                gap = max(gap, e + e2)
    return gap


def pdf_music(c, secs, ls, x0, yb):
    """Draw the tone formula; yb = y of the bottom staff line, x0 = left edge."""
    prim, _ = tf_layout(secs, ls)
    rx, ry = 0.62 * ls, 0.42 * ls
    c.setStrokeColorRGB(*NOTE)
    c.setFillColorRGB(*NOTE)
    for it in prim:
        if it[0] == "hline":
            c.setLineWidth(0.6)
            c.line(x0 + it[1], yb + it[3], x0 + it[2], yb + it[3])
        elif it[0] == "vdash":
            c.setLineWidth(0.5)
            c.setDash(1.6, 1.8)
            c.line(x0 + it[1], yb + it[2], x0 + it[1], yb + it[3])
            c.setDash()
        elif it[0] == "oval":
            cx, cy, fill = x0 + it[1], yb + it[2], it[3]
            c.setLineWidth(1.1)
            c.ellipse(cx - rx, cy - ry, cx + rx, cy + ry, stroke=0 if fill else 1, fill=1 if fill else 0)
        elif it[0] == "slur":
            x1, x2, yc = x0 + it[1], x0 + it[2], yb + it[3]
            p = c.beginPath()
            p.moveTo(x1, yc - ry - 0.12 * ls)
            p.curveTo((x1 + x2) / 2, yc - ry - 1.0 * ls, (x1 + x2) / 2, yc - ry - 1.0 * ls,
                      x2, yc - ry - 0.12 * ls)
            c.setLineWidth(1.0)
            c.setLineCap(1)
            c.drawPath(p, stroke=1, fill=0)
            c.setLineCap(0)
        elif it[0] == "clef":
            c.setLineWidth(1.5)
            c.setLineCap(1)
            c.setLineJoin(1)
            for ops in tf_clef_path(x0 + it[1], yb + it[2], ls):
                p = c.beginPath()
                for o in ops:
                    if o[0] == "M":
                        p.moveTo(o[1], o[2])
                    else:
                        p.curveTo(o[1], o[2], o[3], o[4], o[5], o[6])
                c.drawPath(p, stroke=1, fill=0)
            c.setLineCap(0)
            dx, dy = CLEF_DOT
            c.circle(x0 + it[1] + dx * ls, yb + it[2] + dy * ls, 0.2 * ls, stroke=0, fill=1)


def draw_row(c, st, x_left, base_y, row):
    for x, word in row:
        wx = x_left + x
        c.setFillGray(0)
        for syl, _ in word:                                   # syllable by syllable: bold accents
            if syl in SYMS:
                continue
            c.setFont(syl_font(st, syl), st.size)
            c.drawString(wx, base_y, syl)
            wx += ssw(st, syl)
        if word and word[-1][0] in SYMS:
            c.setFont(st.font, st.size)
            c.setFillColorRGB(*ACCENT)
            c.drawString(wx, base_y, word[-1][0].replace("\u00a0", " "))
            c.setFillGray(0)
    for cx, nm in row_marks(st, row):
        pdf_mark(c, st, x_left + cx, base_y, nm)


OSMD_LS = 7.5          # staff-line distance of the OSMD svg after svglib (10 px = 7.5 pt)
_STAFF_CACHE = {}


def load_staff_svg(path):
    """The engraved tone formula of the website (notenbalk/psalm<N>.svg, written by
    tools/notenbalk.js) as a reportlab drawing + its bounds; None if unavailable."""
    if not path:
        return None
    if path not in _STAFF_CACHE:
        try:
            from svglib.svglib import svg2rlg
            d = svg2rlg(path)
            _STAFF_CACHE[path] = (d, d.getBounds()) if d is not None else None
        except Exception as e:                              # svglib missing / bad file
            print("let op: notenbalk niet gelezen:", path, e)
            _STAFF_CACHE[path] = None
    return _STAFF_CACHE[path]


def _pdf_psalm(c, meta, verses, size, step, mode, paper, font_path, spacing, verse_gap,
               y_start=None):
    """Draw one psalm on canvas c, starting at y_start (default: top of the current
    page). If the heading, tone formula and first verse do not fit below y_start,
    a new page is started. Returns the lowest y used (for the next psalm)."""
    fonts = register_fonts(font_path)
    font, bold, italic = fonts
    st = Style(fonts, size, step, mode, effective_on_line(meta))
    page_w, page_h = paper
    m = 20 * mm if paper == A4 else 14 * mm
    min_dist = size * 1.2                       # baseline to baseline, no notes
    indent = size * 2.2                         # indent of the 2nd, 3rd ... line of a verse

    # --- lay out every row of the psalm first ---
    groups = []
    for v, (disp, levels, joined) in zip(verses, song_layout(meta, verses)):
        numw = (pdfmetrics.stringWidth(v["number"], bold, size * 0.85) + size * 0.4
                if v["number"] else 0)
        rows = []
        for li, words in enumerate(disp):
            ind = indent * levels[li]                         # the "tab" is a left indent
            numg = numw if (li == 0 and v["number"]) else 0
            start = m + (max(numg, ind) if li == 0 else ind)            # where the first row begins
            cont = m + ind                                    # wrapped rows: the line's indent
            laid = layout_rows(words, st, (page_w - m) - start, (page_w - m) - cont)
            for ri, row in enumerate(laid):
                xl = start if ri == 0 else cont               # everything left-aligned
                rows.append({"xl": xl, "row": row, "marks": abs_marks(st, xl, row)})
        groups.append((v, rows, joined))
    flat = [r for _, rows, _ in groups for r in rows]
    E = max([needed_gap(flat[i - 1]["marks"], flat[i]["marks"]) for i in range(1, len(flat))]
            + [0])
    pitch = max(min_dist, st.ascent + st.descent + E + spacing)   # the same for every line


    def maxext(marks, kind):
        return max([e for *_, k, e in marks if k == kind] + [0])

    INK, GREY = (0.15, 0.14, 0.12), (0.42, 0.40, 0.37)

    def centered(text, fnt, fsz, base, color, space=0.0):
        w = pdfmetrics.stringWidth(text, fnt, fsz) + space * (len(text) - 1)
        t = c.beginText(page_w / 2 - w / 2, base)
        t.setFont(fnt, fsz)
        t.setCharSpace(space)
        t.setFillColorRGB(*color)
        t.textOut(text)
        t.setCharSpace(0)
        c.drawText(t)

    kind = f"{meta['label']} {meta['chapter']}".strip().upper()
    head = heading_text(meta, verses)
    secs = tone_formula(meta, verses)

    def header(y, draw):
        """Draw (or only measure) the heading block from y down; returns the new y."""
        if kind:
            if draw:
                centered(kind, bold, size * 1.5, y - size * 1.2, ACCENT, 2.2)
            y -= size * 1.2 + size * 0.5
        if head:
            if draw:
                centered(head, font, size * 1.15, y - size * 0.92, INK)
            y -= size * 0.92 + size * 0.4
        if meta["subtitle"]:
            if draw:
                centered(meta["subtitle"], font, size * 0.85, y - size * 0.68, GREY)
            y -= size * 0.68 + size * 0.3
        y -= size * 0.9
        if meta["psalmtitle"]:
            if draw:
                centered(meta["psalmtitle"], italic, size * 1.1, y - size * 0.88, ACCENT)
            y -= size * 0.88 + size * 0.7
        svg = load_staff_svg(meta.get("staff_svg"))
        if svg is not None:                                    # the website's engraving
            ls_m = size * 0.7
            d, (bx0, by0, bx1, by1) = svg
            k = min(ls_m / OSMD_LS, (page_w - 2 * m) / (bx1 - bx0))
            wd, hd = (bx1 - bx0) * k, (by1 - by0) * k
            if draw:
                c.saveState()
                c.translate((page_w - wd) / 2 - bx0 * k, y - hd - by0 * k)
                c.scale(k, k)
                renderPDF.draw(d, c, 0, 0)
                c.restoreState()
            y -= hd + size * 0.9
        elif secs:
            ls_m = size * 0.7
            _, wmus = tf_layout(secs, ls_m)
            yb = y - 4 * ls_m                                  # bottom staff line
            if draw:
                pdf_music(c, secs, ls_m, (page_w - wmus) / 2, yb)
            y = yb - 1.42 * ls_m - size * 1.0                  # below the clef tail
        return y

    # the heading must not be left alone at the foot of a page: keep it with verse 1
    y = page_h - m if y_start is None else y_start
    if y_start is not None and groups:
        first = groups[0][1]
        need = (st.ascent + maxext(first[0]["marks"], "u") + (len(first) - 1) * pitch
                + st.descent + maxext(first[-1]["marks"], "d"))
        if header(y, False) - need < m:
            c.showPage()
            y = page_h - m
    top_limit = header(y, True)

    prev_base = None
    for v, rows, joined in groups:
        vg = 0 if joined else verse_gap * (3.6 if v.get("alternate") else 1.0)  # extra space before the Gloria
        def bases_from(pb, limit, vg=vg):
            if pb is None:
                b0 = limit - st.ascent - maxext(rows[0]["marks"], "u")
            else:
                b0 = pb - pitch - vg
            return [b0 - k * pitch for k in range(len(rows))]
        bases = bases_from(prev_base, top_limit)
        if bases[-1] - st.descent - maxext(rows[-1]["marks"], "d") < m and prev_base is not None:
            c.showPage()                                      # keep a verse on one page
            top_limit = page_h - m
            bases = bases_from(None, top_limit)
        for k, r in enumerate(rows):
            if k == 0 and v["number"]:
                c.setFont(bold, size * 0.85)
                c.setFillColorRGB(*ACCENT)
                c.drawString(m, bases[0], v["number"])
                c.setFillGray(0)
            draw_row(c, st, r["xl"], bases[k], r["row"])
        prev_base = bases[-1]
        for rb in v.get("rubrics", []):                       # e.g. "Diapsalma", not sung
            if prev_base - min_dist - st.descent < m:
                c.showPage()
                prev_base = page_h - m
            prev_base -= min_dist
            c.setFont(italic, size)
            c.setFillColorRGB(*ACCENT)
            c.drawString(m + indent, prev_base, rb)
            c.setFillGray(0)
    if prev_base is None:
        return top_limit
    return prev_base - st.descent


def render_pdf(meta, verses, out, size, step, mode, paper, font_path, spacing, verse_gap):
    c = canvas.Canvas(out, pagesize=paper)
    c.setTitle(f"Psalm {meta['chapter']}".strip())
    _pdf_psalm(c, meta, verses, size, step, mode, paper, font_path, spacing, verse_gap)
    c.save()


def render_combined_pdf(items, out, size, step, mode, paper, font_path, spacing, verse_gap,
                        title="Psalmen"):
    """One PDF for many psalms. A psalm follows the previous one on the same page
    (no forced page break); it moves to a new page only when its heading and first
    verse do not fit any more. items = [(meta, verses), ...]."""
    c = canvas.Canvas(out, pagesize=paper)
    c.setTitle(title)
    y = None
    for meta, verses in items:
        if y is not None:
            y -= size * 3.0                                  # white space between psalms
        y = _pdf_psalm(c, meta, verses, size, step, mode, paper, font_path, spacing,
                       verse_gap, y)
    c.save()


# ============================================================================
# HTML
# ============================================================================
CSS = """
html{-webkit-text-size-adjust:100%;text-size-adjust:100%}
:root{--ink:#26231f;--paper:#fefefb;--accent:__ACCENT__;--note:__NOTE__;--note-rgb:73,73,75;--accent-rgb:140,43,31;--mute:#6b645a}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);
 font-family:"Crimson Text","Crimson Pro","Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif;
 font-size:clamp(15px,1.5vw + 9.5px,21px)}
.psalm{max-width:44em;margin:0 auto;
 padding:1.6em max(1em,env(safe-area-inset-right)) 3em max(1em,env(safe-area-inset-left))}
.top{text-align:center;margin:0 0 1.1em}
.kind{margin:0;font-size:1.5em;font-weight:700;letter-spacing:.14em;color:var(--accent)}
.heading{margin:.15em 0 0;font-size:1.15em}
.sub{margin:.2em 0 0;font-size:.85em;color:var(--mute)}
.psalmtitle{text-align:center;font-style:italic;color:var(--accent);font-size:1.1em;margin:0 0 .5em}
.tone{text-align:center;color:var(--accent);font-size:.95em;letter-spacing:.08em;margin:.4em 0 .2em}
.music{text-align:center;margin:.1em auto .4em;max-width:640px}
.music svg{display:inline-block;max-width:100%;height:auto}
#tone-staff{margin:0 auto}
.audio{text-align:center;margin:.1em 0 1.5em;display:flex;gap:.6em;justify-content:center;align-items:center;flex-wrap:wrap}
.trsel{font-size:.8em;color:var(--note);letter-spacing:.03em}
.trsel select{font:inherit;font-size:1em;color:var(--note);background:var(--paper);
 border:1px solid var(--note);border-radius:6px;padding:.15em .4em;margin-left:.3em}
.playbtn{font:inherit;font-size:.9em;color:var(--paper);background:var(--accent);border:none;
 border-radius:999px;padding:.4em 1.2em;cursor:pointer;opacity:.9;transition:opacity .2s}
.playbtn:hover,.playbtn.playing{opacity:1}
.playbtn.playing{background:var(--note)}
.verse{margin:0 0 __VGAP__em}
.verse.glo{margin-top:1.5em}
.vnum{color:var(--accent);font-weight:700;font-size:.8em;margin-right:.35em}
.half{display:block;text-align:left;line-height:__LH__}
.half.ind1{padding-left:2.2em}.half.ind2{padding-left:4.4em}.half.ind3{padding-left:6.6em}
.verse.join{margin-top:-__VGAP__em}
.half[class*=" ind"]>.vnum{position:absolute;transform:translateX(calc(-100% - .35em))}
.rubric{font-style:italic;color:var(--accent);margin:-.3em 0 __VGAP__em 0;font-size:.95em;text-align:left}   /* altijd links (Marco 19 dec.) */
.rubric.lead{margin:0 0 .5em}
.perikoop{font-variant:small-caps;letter-spacing:.03em;color:var(--accent);font-size:.95em;margin:1.1em 0 .35em;text-align:left}
.perikoop:first-of-type{margin-top:.2em}
.w{white-space:nowrap}
.s{position:relative;display:inline-block;line-height:1}
.s svg{position:absolute;left:50%;overflow:visible;fill:var(--note);pointer-events:none}
.pause{color:var(--accent)}
.num{position:absolute;left:50%;transform:translateX(-50%);font-size:.5em;line-height:1}
.num.u{top:-.55em}.num.d{top:1.35em}
@media print{body{background:#fff}.psalm{padding:0}}
@media (orientation:landscape) and (max-height:500px){body{font-size:clamp(15px,1vw + 8px,17px)}}
"""


def esc(s):
    return html.escape(s, quote=False)


def html_neume(neume, st):
    """Marco 21 dec.: een mol/kruis (Flat) staat alleen in de bladmuziek bovenaan
    (true_pitch_name/music21); in de meezingnotatie zelf wordt geen voorteken getekend,
    alleen de klank verschilt (native_white_midi)."""
    shapes, (x0, y0, x1, y1) = neume_geometry(neume, st["on_line"], bool(st.get("lijn")))
    u = st["step"]                              # em per step
    below = min(neume) < 0
    if st.get("lijn"):                          # experiment: all notes above the text, around ONE line
        top = -st["L"] - y1 * u
    else:
        top = (1 + st["gap_b"] - y1 * u) if below else (-st["gap_a"] - y1 * u)
    inner = []
    for sh in shapes:
        if sh[0] == "line":
            lv = f' class="lg" data-lv="{round(sh[2] / VK_LIJN)}"' if st.get("lijn") else ""
            inner.append(f'<line{lv} x1="{sh[1]:.3f}" x2="{sh[3]:.3f}" y1="{-sh[2]:g}" y2="{-sh[2]:g}" '
                         f'stroke="var(--note)" stroke-width="{LINE_W_LIJN if st.get("lijn") else LINE_W}"/>')
        elif sh[0] == "head":
            cx, cy = sh[1], -sh[2]
            wit = ' style="fill:var(--paper);stroke:var(--note);stroke-width:.32"' \
                if st.get("wit") and isinstance(neume, Dup) else ""
            rx, ry = (LONG, SHORT) if not wit else (round(LONG - .16, 3), round(SHORT - .16, 3))
            inner.append(f'<ellipse cx="{cx:.3f}" cy="{cy:g}" rx="{rx}" ry="{ry}"{wit} '
                         f'transform="rotate({-TILT:g} {cx:.3f} {cy:g})"/>')
        else:
            (a, b), (c1, d1), (c2, d2), (e, f) = slur_points(sh)
            inner.append(f'<path d="M{a:.3f} {-b:.3f}C{c1:.3f} {-d1:.3f} {c2:.3f} {-d2:.3f} '
                         f'{e:.3f} {-f:.3f}" fill="none" stroke="var(--note)" '
                         f'stroke-width="{SLUR_W}" stroke-linecap="round"/>')
    seg = f'data-seg="{st["seg"]}" ' if st.get("lijn") else ""
    return (f'<svg {seg}viewBox="{x0:.3f} {-y1:.3f} {x1 - x0:.3f} {y1 - y0:.3f}" '
            f'style="top:{top:.3f}em;margin-left:{x0 * u:.3f}em;'
            f'width:{(x1 - x0) * u:.3f}em;height:{(y1 - y0) * u:.3f}em" '
            f'aria-hidden="true">{"".join(inner)}</svg>')


def html_mark(neume, st):
    if st["mode"] == "numbers":
        label = "-".join(str(abs(n)) for n in neume)
        return f'<span class="num {"d" if min(neume) < 0 else "u"}">{label}</span>'
    return html_neume(neume, st)


def html_syllable(syl, neume, st):
    if syl in SYMS:
        return f'<span class="pause">&nbsp;{syl[-1]}</span>'
    if not neume:
        return esc(syl)
    core = syl.strip(PUNCT) or syl
    i = syl.find(core)
    mw = ""                                       # 'één lijn': the syllable is at least as wide as its
    if st.get("lijn"):                            # notes, so neighbouring groups (slurs) never overlap
        mw = f' style="--mw:{((len(neume) - 1) * PITCH + 2 * HALF_W) * st["step"] + 0.14:.3f}em"'
    return (esc(syl[:i]) + f'<span class="s"{mw}>{esc(core)}{html_mark(neume, st)}</span>'
            + esc(syl[i + len(core):]))


def html_line(words, st):
    return " ".join('<span class="w">' + "".join(html_syllable(s, n, st) for s, n in w)
                    + '</span>' for w in words)


SYL_VOWELS = set("aeiouyàáâäèéêëìíîïòóôöùúûüæœ")


# Eén gereciteerde lettergreep in tellen (Marco 27 dec. 2026): overal even lang, ongeacht het aantal letters of de
# lengte van het woord. Geldt voor de Engelse tekst; Nederlands: REC_NL. Dit is het oude gemiddelde (was 0,55-0,65).
REC_TEL = 0.57


GRIEKS_KLINKER = "aeiouy"
GRIEKS_TWEEKLANK = ("au", "eu", "ou", "ai", "ei", "oi")   # one syllable, unless a trema splits
GRIEKS_SAMEN = ("th", "ch", "ph", "rh")              # one consonant
GRIEKS_VAST = ("br", "bl", "kr", "kl", "gr", "gl", "pr", "pl", "tr", "dr", "chr", "thr", "phr")


def grieks(core):
    """Greek names with an accent or diaeresis (Dauíd, Abraäm, Aäron):
    every vowel is its own syllable (A-bra-ä́m, I-a-kób), except a diphthong (au eu ou ai
    ei oi: Dau-íd, Mat-thaí-os) and a doubled vowel; a trema always splits (Mo-ü-sés). One consonant goes to the next syllable, muta cum liquida stays
    together (A-bra-), other clusters split (Mat-tha-í-os, A-bes-sa-lóm)."""
    base = ["" if unicodedata.combining(c) else unicodedata.normalize("NFD", c)[0].lower()
            for c in core]
    trema = [("\u0308" in unicodedata.normalize("NFD", c)) or
             (k + 1 < len(core) and core[k + 1] == "\u0308") for k, c in enumerate(core)]
    n = len(core)
    nuclei, i = [], 0
    while i < n:
        if base[i] in GRIEKS_KLINKER:
            j = i + 1
            while j < n and base[j] == "":
                j += 1
            if j < n and not trema[j] and (base[i] + base[j] in GRIEKS_TWEEKLANK or base[j] == base[i]):
                j += 1
                while j < n and base[j] == "":
                    j += 1
            nuclei.append((i, j))
            i = j
        else:
            i += 1
    if len(nuclei) < 2:
        return [core]
    cuts = []
    for (a, b), (c, d) in zip(nuclei, nuclei[1:]):
        cons = "".join(base[b:c])
        if len(cons) <= 1 or cons in GRIEKS_SAMEN or cons in GRIEKS_VAST:
            cuts.append(b)
        elif cons[-2:] in GRIEKS_SAMEN or cons[-2:] in GRIEKS_VAST:
            cuts.append(c - 2)
        else:
            cuts.append(c - 1)
    out, prev = [], 0
    for k in cuts:
        out.append(core[prev:k]); prev = k
    out.append(core[prev:])
    return out


def is_grieks(core):
    nfd = unicodedata.normalize("NFD", core)
    return core[:1].isupper() and ("\u0301" in nfd or "\u0308" in nfd)


TEKST_TAAL = "nl"          # taal van de gezongen tekst: "en" = Brentons psalmen (zet_tekst_taal)


def zet_tekst_taal(t):
    """Taal van de gezongen tekst (lettergrepen, klemtoon in tools/palmer.py)."""
    global TEKST_TAAL
    TEKST_TAAL = t
    try:
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "tools"))
        import palmer
        palmer.zet_taal(t)
    except Exception:
        pass


def syllabify(piece):
    """Greek names with an accent or diaeresis go by `grieks` (Dau-íd, A-bra-ä́m).
    Split a word (or word-piece) into syllables by a vowel-group heuristic, keeping
    every character. A single consonant between vowels starts the next syllable; a
    cluster leaves one consonant with the previous syllable (so bloedverwant -> bloed,
    ver, want; verblijven -> ver, blij, ven)."""
    core = piece.strip(".,;:!?“”‘’'\"()[]")
    if TEKST_TAAL == "en" and core:                 # Engelse tekst (Brenton): tools/engels.py
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "tools"))
        import engels
        i = piece.index(core)
        sy = engels.lettergrepen(core) or [core]
        sy[0], sy[-1] = piece[:i] + sy[0], sy[-1] + piece[i + len(core):]
        return sy
    if core and is_grieks(core):
        i = piece.index(core)
        sy = grieks(core)
        sy[0], sy[-1] = piece[:i] + sy[0], sy[-1] + piece[i + len(core):]
        return sy
    low = piece.lower()
    groups, i, n = [], 0, len(piece)
    while i < n:
        if low[i] in SYL_VOWELS:
            j = i
            while j < n and low[j] in SYL_VOWELS:
                j += 1
            groups.append((i, j))
            i = j
        else:
            i += 1
    if len(groups) <= 1:
        return [piece]
    syls, start = [], 0
    for k in range(len(groups) - 1):
        cs, ce = groups[k][1], groups[k + 1][0]
        cut = cs if (ce - cs) <= 1 else cs + 1
        syls.append(piece[start:cut])
        start = cut
    syls.append(piece[start:])
    return [s for s in syls if s]


OPSTART = 2.3                                      # eerste klemtoon van een regel langer (Marco 7 dec. 1,7; 8 dec. nog wat meer)


def opstart_klemtoon(words):
    """(woord-index, lettergreep-index binnen syllabify) van de eerste beklemtoonde lettergreep
    in de recitatie aan het begin van een regel, zodat de zanger kan opstarten; None als de regel
    met noten begint (intonatie) of geen sterk woord heeft vóór de formule."""
    try:
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "tools"))
        import palmer
    except Exception:
        return None
    for wi, w in enumerate(words):
        if any(rn is not None for s, rn in w):
            return None                               # intonatie of formule bereikt
        if all(s in SYMS or s == MEDIANT for s, rn in w):
            continue
        text = "".join(s for s, rn in w if not (s in SYMS or s == MEDIANT))
        _, core, _ = palmer.kern(text)
        sy = palmer.lettergrepen(core)
        k = palmer.klemtoon(core, sy) if sy else None
        if k is None:
            continue
        subs = [x for s, rn in w if not (s in SYMS or s == MEDIANT) for x in syllabify(s)]
        if not subs:
            continue
        if len(subs) != len(sy):                      # andere lettergreepgrens: evenredig schatten
            k = min(len(subs) - 1, round(k * len(subs) / len(sy)))
        return wi, k
    return None


# Nederlands zangtempo (Marco 26 dec. 2026): gemeten in zijn eigen opname van Psalm 1 (157 gereciteerde en 63
# formulelettergrepen). Tijden in seconden zoals gezongen; de speler is op tempostap 4 TEMPO_NL keer zo traag.
TEMPO_NL = 1.1
TEL_STAP4 = 0.47 * 1.08 ** 2                       # seconden per tel op stap 4 (slotLen in SING_JS)
REC_NL = 0.268                                     # elke gereciteerde lettergreep even lang (Marco 27 dec.); het oude gemiddelde
NOOT_NL = {"med": 0.36, "end": 0.41}               # per formulenoot
SLOT_NL = {"med": 1.06, "end": 1.25}               # laatste lettergreep van de regel
SLOT_NL_KRUIS, RUST_NL_KRUIS = 0.86, 0.5           # laatste lettergreep vóór een †, en het † zelf
ADEM_NL = {"med": 2.3, "end": 2.6}                 # rust na de regel
ADEM_NL_KRUIS = 0.78                               # ... na een † (samen met het † 1,28 s)


def tel_nl(sec):
    """Seconden zoals Marco zong -> tellen voor de speler."""
    return round(sec * TEMPO_NL / TEL_STAP4, 3)


def zangtempo_nl(words, entries, rol):
    """Zet de duur van elke lettergreep van een Nederlandse regel naar Marco's eigen zangtempo; elke
    gereciteerde lettergreep is even lang (Marco 27 dec.), alleen de eerste klemtoon van de regel blijft langer."""
    rol = rol or "med"
    info = []                                         # per entry: None (†) of het aantal noten
    for w in words:
        for x, rn in w:
            if x == MEDIANT:
                continue
            if x in SYMS:
                info.append(None)
            elif rn is not None:
                info.append(len(rn))
            else:
                info.extend(0 for _ in syllabify(x))
    assert len(info) == len(entries), "zangtempo_nl: lettergrepen en stappen lopen niet gelijk"
    echt = [i for i, x in enumerate(info) if x is not None]
    for i, (x, e) in enumerate(zip(info, entries)):
        if e[4:] == ["o"]:                            # eerste klemtoon van de regel: lang aangehouden, zodat men
            continue                                  # kan instemmen (Marco 26 dec.; duur uit _html_line_lijn + 0,5 s)
        del e[4:]                                     # geen aparte rol voor de slotnoten
        if x is None:
            sec = RUST_NL_KRUIS
        elif i == echt[-1]:
            kruis = i + 1 < len(info)
            sec = (SLOT_NL_KRUIS if kruis else SLOT_NL[rol]) + NOOT_NL[rol] * max(0, x - 1)
        elif x:
            sec = NOOT_NL[rol] * x
        else:
            sec = REC_NL
        e[2] = tel_nl(sec)


def html_line_sing(words, st, meta, ctr):
    """-> (html, entries), zie _html_line_sing; een Nederlandse regel krijgt Marco's zangtempo."""
    html, entries = _html_line_sing(words, st, meta, ctr)
    if TEKST_TAAL != "en":
        zangtempo_nl(words, entries, st.get("rol"))
    return html, entries


def _html_line_sing(words, st, meta, ctr):
    """-> (html, entries). Every syllable is a highlightable <span class="syl">; entries
    are [elementIndex, pitches_or_null, beats]. Reciting text is split into syllables
    automatically; the last syllable of the line (the cadence note) is held 2 beats.
    Tonus peregrinus (Marco 21 dec.): on an 'end'-role line (st['rol'], see song_layout),
    plain recitation sits on 'tenor2' instead of 'tenor' -- the formula notes themselves
    need no such switch, since they are plain A-G letters already relative to 'tenor'."""
    basis = note_step(meta["tenor2"], meta["tenor"]) if meta.get("tenor2") and st.get("rol") == "end" else 0
    tenor_m = step_to_midi(meta, basis)
    html, entries, last_real = [], [], -1

    def add(text, pitches, beats=1.0, cls="syl", pointed=0, rol=""):
        nonlocal last_real
        ei = ctr[0]
        ctr[0] += 1
        entries.append([ei, pitches, beats, pointed] + ([rol] if rol else []))   # pointed: 1 = formulenoot; rol: o = eerste klemtoon, e = slotnoot
        if pitches is not None:
            last_real = len(entries) - 1
        return f'<span class="{cls}" data-i="{ei}">'

    if st.get("lijn"):
        return _html_line_lijn(words, st, meta, add, entries, tenor_m, lambda: last_real, basis)
    for w in words:
        inner = []
        for s, rn in w:                               # rn = raw neume (kept even if tenor-pitch)
            if s == MEDIANT:                          # just a sign; the line's breath follows
                inner.append('<span class="pause">&nbsp;*</span>')
            elif s in SYMS:
                inner.append(add(s, None, 1.4, "syl rest")
                             + f'<span class="pause">&nbsp;{s[-1]}</span></span>')
            elif rn is not None:                      # a pointed note (mediation / ending)
                drawn = rn if any(x != 0 for x in rn) else None    # don't draw an oval for the tenor
                inner.append(add(s, [step_to_midi(meta, t) for t in rn], float(len(rn)),  # a podatus: one beat per note
                                 "syl acc" if isinstance(s, Acc) else
                                 "syl mov" if isinstance(s, Mov) else "syl", 1)
                             + html_syllable(s, drawn, st) + "</span>")
            else:                                     # recitation: every syllable equally long
                for sub in syllabify(s):
                    inner.append(add(sub, [tenor_m], REC_TEL) + esc(sub) + "</span>")
        html.append('<span class="w">' + "".join(inner) + '</span>')
    if last_real >= 0:                                # hold the line's last syllable (cadence)
        entries[last_real][2] = 3.4 if len(entries[last_real][1]) > 1 else 2.6
    return " ".join(html), entries


CLEF_SIZE = 1.0                                    # G clef size, relative to a real staff
G_CLEF = "M39.05 0.83C39.11 0.8,39.17 0.8,39.26 0.8C39.6 0.8,40 1.09,40.58 1.81C42.91 4.49,44.56 9.15,44.56 12.95C44.56 13.24,44.5 13.47,44.5 13.76C44.24 18.28,42.4 22,38.74 25.51L37.76 26.46L37.41 26.84L37.41 26.95L37.61 27.81L37.93 29.37L38.25 30.81C38.68 32.77,38.85 33.78,38.85 33.78C38.85 33.78,38.85 33.78,38.85 33.78C38.85 33.78,38.97 33.78,39.11 33.75C39.26 33.75,39.72 33.69,40.21 33.69C40.55 33.69,40.9 33.75,41.07 33.75C45.13 34.27,48.27 37.17,49.16 41.26C49.34 41.93,49.39 42.65,49.39 43.37C49.39 47.25,47.06 50.97,43.17 52.73C42.94 52.87,42.86 52.9,42.86 52.9L42.86 52.93C42.86 52.93,43.03 53.59,43.17 54.34L43.6 56.53L44.01 58.28C44.24 59.41,44.35 60.21,44.35 60.93C44.35 61.57,44.27 62.14,44.12 62.81C43.14 66.81,39.66 69.2,36.03 69.2C34.24 69.2,32.4 68.62,30.79 67.33C29.35 66.12,28.72 65.02,28.72 63.58C28.72 61.05,30.76 59.26,32.89 59.26C33.64 59.26,34.39 59.49,35.11 59.93C36.32 60.76,36.87 62.03,36.87 63.27C36.87 65.17,35.54 67.04,33.27 67.18L33.04 67.18L33.21 67.3C34.16 67.7,35.11 67.9,36.03 67.9C38.36 67.9,40.55 66.72,41.88 64.68C42.63 63.53,43.03 62.17,43.03 60.82C43.03 60.3,42.94 59.78,42.83 59.21C42.83 59.15,42.74 58.69,42.63 58.26C41.99 55.15,41.62 53.33,41.62 53.33C41.62 53.33,41.62 53.33,41.62 53.33C41.56 53.33,41.44 53.33,41.36 53.39C41.07 53.45,40.47 53.59,40.21 53.62C39.57 53.71,38.97 53.73,38.39 53.73C32.75 53.73,27.51 49.93,25.69 44.32C25.23 42.82,24.97 41.32,24.97 39.82C24.97 36.83,25.92 33.89,27.76 31.27C29.78 28.42,31.8 25.97,34.27 23.44L35.14 22.54L34.94 21.48L34.56 19.72L34.07 17.48C33.93 16.64,33.76 15.83,33.73 15.66C33.58 14.71,33.5 13.79,33.5 12.84C33.5 9.21,34.68 5.72,36.89 2.93C37.56 2.07,38.74 0.92,39.05 0.83M40.81 6.53C40.75 6.53,40.67 6.53,40.58 6.53C39.4 6.53,37.87 7.63,36.84 9.24C35.77 10.82,35.22 12.92,35.22 15.08C35.22 15.66,35.25 16.27,35.34 16.87C35.43 17.3,35.45 17.59,35.68 18.63L36.09 20.44C36.2 20.99,36.29 21.42,36.29 21.48L36.29 21.48C36.32 21.48,37.21 20.5,37.5 20.15C40.38 16.9,42.11 13.47,42.48 10.45C42.51 10.16,42.51 9.93,42.51 9.64C42.51 8.75,42.4 7.88,42.19 7.42C41.96 6.96,41.44 6.59,40.81 6.53M36.46 28.79C36.4 28.39,36.32 28.07,36.32 28.02C36.32 28.02,36.32 28.02,36.29 28.02C36.23 28.02,34.99 29.46,34.13 30.46C32.66 32.25,31.11 34.38,30.47 35.42C29.26 37.46,28.66 39.74,28.66 41.98C28.66 43.45,28.95 44.86,29.46 46.22C31.02 50.22,34.59 52.73,38.48 52.73C38.94 52.73,39.46 52.7,39.95 52.61C40.58 52.5,41.36 52.27,41.36 52.18L41.36 52.18C41.36 52.18,41.3 51.89,41.21 51.57L40.38 47.46L39.72 44.37L39.28 42.24L38.82 40.17C38.59 38.93,38.51 38.61,38.51 38.61C38.51 38.61,38.51 38.59,38.48 38.59C38.31 38.59,37.38 39.05,36.98 39.33C35.48 40.37,34.71 42.01,34.71 43.63C34.71 45.15,35.45 46.68,36.89 47.57C37.21 47.77,37.33 47.95,37.33 48.15C37.33 48.18,37.33 48.26,37.33 48.29C37.27 48.64,37.07 48.78,36.78 48.78C36.66 48.78,36.52 48.75,36.35 48.67C33.7 47.51,31.91 44.78,31.91 41.78L31.91 41.78C31.91 38.33,34.07 35.33,37.38 34.15L37.56 34.09L37.27 32.65L36.46 28.79M40.78 38.41C40.55 38.38,40.32 38.38,40.15 38.38C40.09 38.38,40 38.38,39.95 38.38L39.8 38.38L39.92 38.9L40.52 41.72L40.9 43.57L41.3 45.38L42.11 49.39L42.42 50.91C42.54 51.32,42.6 51.66,42.63 51.66C42.63 51.66,42.63 51.66,42.63 51.66C42.65 51.66,43.14 51.37,43.46 51.14C44.93 50.11,46.02 48.49,46.43 46.82C46.57 46.28,46.63 45.7,46.63 45.15C46.63 41.81,44.15 38.79,40.78 38.41"   # VexFlow's G clef (as in the OSMD staff); staff lines y = 14..54, G line y = 44


def html_clef(st):
    """The G clef, only at the very beginning of the song; its curl sits on the reciting line (G)
    and the line starts exactly at its right side."""
    if st.get("clef_done"):
        return ""
    st["clef_done"] = True
    k = CLEF_SIZE * (2 * VK * st["step"]) / 10       # em per VexFlow unit (CLEF_SIZE x a real staff space)
    x0, x1, y0, y1 = 24.97, 49.4, 0.8, 69.2          # the glyph's own outline: the line starts at x1
    return (f'<span class="s clef">&#8203;'               # takes no width: hangs left of the line
            f'<svg viewBox="{x0} {y0} {x1 - x0:.2f} {y1 - y0:.1f}" style="left:auto;right:0;top:{-st["L"] - (44 - y0) * k:.3f}em;'
            f'width:{(x1 - x0) * k:.3f}em;height:{(y1 - y0) * k:.3f}em" aria-hidden="true">'
            f'<path d="{G_CLEF}"/></svg></span>')


def html_whole(st, step=0):
    """A whole note (4/4) on the reciting line: an open oval with a slanted hole.
    step != 0 (Marco 22 dec.: tonus peregrinus, a second reciting tone) draws it
    'step' diatonic steps from the line instead, like any other note (VK_LIJN),
    with a ledger line if needed -- same geometry convention as neume_geometry."""
    u = st["step"]
    rx, ry = LONG * 1.45, SHORT * 1.35
    cy = -step * VK_LIJN
    x0 = -rx - 0.1
    y0, y1 = min(0.0, cy) - ry - 0.1, max(0.0, cy) + ry + 0.1
    ledger = ""
    d = 1 if step > 0 else -1
    for m in range(2, abs(step) + 1, 2):
        ly = -d * m * VK_LIJN
        ledger += (f'<line class="lg" data-lv="{d * m}" x1="{x0 - LINE_OVER:.3f}" '
                   f'x2="{-x0 + LINE_OVER:.3f}" y1="{ly:g}" y2="{ly:g}" '
                   f'stroke="var(--note)" stroke-width="{LINE_W_LIJN}"/>')
    inner = (f'<ellipse cx="0" cy="{cy:g}" rx="{rx:.3f}" ry="{ry:.3f}"/>'
             f'<ellipse cx="0" cy="{cy:g}" rx="{rx * 0.48:.3f}" ry="{ry * 0.62:.3f}" '
             f'transform="rotate(-55 0 {cy:g})" style="fill:var(--paper)"/>')
    return (f'<svg class="whole" viewBox="{x0:.3f} {-y1:.3f} {-2 * x0:.3f} {y1 - y0:.3f}" '
            f'style="top:{-st["L"] - y1 * u:.3f}em;margin-left:{x0 * u:.3f}em;'
            f'width:{-2 * x0 * u:.3f}em;height:{(y1 - y0) * u:.3f}em" aria-hidden="true">{ledger}{inner}</svg>')


def _html_line_lijn(words, st, meta, add, entries, tenor_m, get_last, basis=0):
    """Experiment 'één lijn': the reciting note is ONE line above the text (span.ln);
    recitation is drawn as one long note on that line (span.rec over the whole run,
    spaces included), every formula note is an oval on / above / below the line with
    short ledger lines -- also a formula note on the reciting note itself."""
    toks = []                                         # (kind, html): r = recited, o = other, " " = space
    st["seg"] = st.get("seg", 0) + 1                  # a segment = one run of formula notes (ledger lines join)
    fresh = False
    # Engels: geen lange eerste klemtoon, elke gereciteerde lettergreep even lang (Marco 27 dec.); Nederlands houdt hem
    opstart = opstart_klemtoon(words) if TEKST_TAAL != "en" else None
    for wi, w in enumerate(words):
        nsub = [0]
        if wi:
            toks.append((" ", " "))
        for s, rn in w:
            if s == MEDIANT:
                toks.append(("p", '<span class="pause">&nbsp;*</span>'))
            elif s in SYMS:
                toks.append(("p", add(s, None, 1.4, "syl rest")
                             + f'<span class="pause">&nbsp;{s[-1]}</span></span>'))
            elif rn is not None:
                if fresh:
                    st["seg"] += 1
                    fresh = False
                toks.append(("o", add(s, [step_to_midi(meta, t) for t in rn], float(len(rn)),
                                      ("syl acc" if isinstance(s, Acc) else "syl")
                                      + (" slur" if len(rn) > 1 else ""), 1,
                                      "e" if st.get("rol") == "end" else "")
                             + html_syllable(s, rn if isinstance(rn, Dup) else list(rn), st) + "</span>"))
            else:
                for sub in syllabify(s):
                    b = REC_TEL
                    rol = ""
                    if opstart and opstart[0] == wi and opstart[1] == nsub[0]:
                        b = 0.55 * OPSTART   # niet naar het aantal letters (Marco 19 dec.)
                        rol = "o"                     # + 0,5 s in de speler (Marco 19 dec.)
                    nsub[0] += 1
                    toks.append(("r", (add(sub, [tenor_m], b, "syl", 0, rol), sub)))
                    fresh = True
    tail = []                                         # a closing * or † stays off the line
    while toks and toks[-1][0] in ("p", " "):
        tail.insert(0, toks.pop()[1])
    # experiment: the line only under the melodies (formula notes); the reciting note is shown
    # once, as a whole note at the start of the song, and recitation has no line at all
    items = []                                        # (html, is_mel) per syllable, None = space
    whole_here = False                                # the reciting note: a whole note at the start of every line
    for t in toks:
        if t[0] == " ":
            items.append(None)
        elif t[0] == "r":
            if not whole_here:
                whole_here = True
                items.append((t[1][0] + f'<span class="s">{esc(t[1][1])}{html_whole(st, basis)}</span></span>', "first"))
            else:
                items.append((t[1][0] + esc(t[1][1]) + "</span>", False))
        elif t[0] == "o":
            items.append((t[1], True))
        else:
            items.append((t[1], False))
    flags = [it[1] if it else None for it in items]
    kinds = [None if t[0] == " " else t[0] for t in toks]   # o = melody, r = recitation, p = pause
    def kind_at(i, d):                                # next syllable kind (skipping spaces)
        i += d
        while 0 <= i < len(kinds) and kinds[i] is None:
            i += d
        return kinds[i] if 0 <= i < len(kinds) else None
    def turn(a, b):                                   # recitation <-> melody: a '|' in the text views
        return {a, b} == {"o", "r"}
    def look(i, d):                                   # next syllable (skipping spaces): None / mel?
        i += d
        while 0 <= i < len(flags) and flags[i] is None:
            i += d
        return bool(flags[i]) if 0 <= i < len(flags) else None
    out, word = [], []
    for i, it in enumerate(items):
        if it is None:
            out.append('<span class="w">' + "".join(word) + "</span>"); word = []
            a_, b_ = look(i, -1), look(i, 1)
            if turn(kind_at(i, -1), kind_at(i, 1)):          # between a melody and the whole note: the line runs on
                out.append(f'<span class="sep{" mel" if (a_ and b_) else ""}">&nbsp;|</span>')
            out.append('<span class="mel"> </span>' if (a_ and b_) else
                       '<span class="rc"> </span>' if (a_ is False and b_ is False) else " ")
            continue
        h, m = it
        if i and items[i - 1] is not None and turn(kinds[i - 1], kinds[i]):
            word.append(f'<span class="sep{" mel" if (flags[i - 1] and m) else ""}">|</span>')      # the turn inside a word: ver|trouwen
        if not m:
            word.append(f'<span class="rc">{h}</span>'); continue
        cls = "mel"                                   # s0 / s1 = first / last syllable of a melody, with
        if look(i, -1) is False:                      # recitation next to it: there the line fades (variant)
            cls += " s0"
        if look(i, 1) is False:
            cls += " s1"
        word.append(f'<span class="{cls}">{h}</span>')
    if word:
        out.append('<span class="w">' + "".join(word) + "</span>")
    if tail:
        tail = ['<span class="w">' + "".join(x for x in tail if x != " ") + "</span>"]
    st["has_mel"] = any(flags)
    last_real = get_last()
    if last_real >= 0:
        entries[last_real][2] = 3.4 if len(entries[last_real][1]) > 1 else 2.6
    return html_clef(st) + '<span class="ln">' + "".join(out) + "</span>" + "".join(tail), entries


LIJN_CSS = """
.ln,.rec{-webkit-box-decoration-break:clone;box-decoration-break:clone}
.ln,.mel,.rc{padding-top:__LP__em}
.mel,.ln,.rc{-webkit-box-decoration-break:clone;box-decoration-break:clone;--ly:calc(var(--lnD,0em) - var(--L) - __LW2__em)}
.mel{background:linear-gradient(var(--note),var(--note)) 0 var(--ly)/100% __LW__em no-repeat}
/* varianten voor de recitatie (zonder lijn): html[data-rec=...] */
html[data-rec=stip] .ln{background:radial-gradient(circle,var(--note) 45%,transparent 50%) 0 calc(var(--ly) - .03em)/.28em .14em repeat-x}
html[data-rec=stiplicht] .ln{background:radial-gradient(circle,rgba(var(--note-rgb),.45) 40%,transparent 48%) 0 calc(var(--ly) - .03em)/.4em .14em repeat-x}
html[data-rec=vaag] .ln{background:linear-gradient(rgba(var(--note-rgb),.2),rgba(var(--note-rgb),.2)) 0 var(--ly)/100% __LW__em no-repeat}
html[data-rec=stip] .mel,html[data-rec=stiplicht] .mel,html[data-rec=vaag] .mel{background:linear-gradient(var(--note),var(--note)) 0 var(--ly)/100% __LW__em no-repeat,linear-gradient(var(--paper),var(--paper)) 0 calc(var(--ly) - .07em)/100% calc(__LW__em + .14em) no-repeat}
html .half:not(.mh) .ln{background:none!important}
html[data-rec=fade] .half.mh .ln{background:linear-gradient(rgba(var(--note-rgb),var(--fa,.7)),rgba(var(--note-rgb),var(--fa,.7))) 0 var(--ly)/100% __LW__em no-repeat}
html[data-rec=fade] .mel.s0{margin-left:-1.6em;padding-left:1.6em;background-image:linear-gradient(90deg,transparent,var(--note) 1.6em)}
html[data-rec=fade] .mel.s1{margin-right:-1.6em;padding-right:1.6em;background-image:linear-gradient(90deg,var(--note) calc(100% - 1.6em),transparent)}
html[data-rec=fade] .mel.s0.s1{background-image:linear-gradient(90deg,transparent,var(--note) 1.6em,var(--note) calc(100% - 1.6em),transparent)}
.half.mh{line-height:var(--LH)}
.verse .half.mh{padding-top:var(--PT);margin-bottom:calc(0em - var(--PT))}
.verse .half.mh:not(:first-child){padding-top:calc(var(--PT) + .45em)}
.verse .half.hasclef{padding-top:1.1em}
body.v-klem .clef,body.v-tekst .clef{display:none}
.half{line-height:__LH__}
body.v-klem .verse .half,body.v-tekst .verse .half{padding-top:0!important;margin-bottom:0!important;line-height:1.6!important}
.sep{color:var(--accent)}
body.v-noten .s{min-width:var(--mw,0);text-align:center}
.lgx{position:absolute;background:var(--note);pointer-events:none;z-index:5}
body.v-klem .lgx,body.v-tekst .lgx{display:none}
body.v-klem .mel,body.v-tekst .mel,body.v-klem .ln,body.v-tekst .ln{background:none!important}
body.v-klem .half,body.v-tekst .half{padding-top:0}
"""

LIJN_JS = """<script>(function(){function f(){var l=document.querySelector('.ln'),s=document.querySelector('.ln .syl');if(!l||!s)return;
var fs=parseFloat(getComputedStyle(l).fontSize),cs=document.createElement('span');cs.className='s';cs.textContent='x';s.parentNode.insertBefore(cs,s);
var y=(cs.getBoundingClientRect().top-l.getClientRects()[0].top)/fs;cs.remove();document.documentElement.style.setProperty('--lnD',y.toFixed(3)+'em');}

function g(){Array.prototype.forEach.call(document.querySelectorAll('.lgx'),function(e){e.remove();});
Array.prototype.forEach.call(document.querySelectorAll('svg[data-seg] line.lg'),function(e){e.style.visibility='';});
if(document.body.classList.contains('v-tekst'))return;
var l=document.querySelector('.ln');if(!l)return;var th=__LW__*parseFloat(getComputedStyle(l).fontSize),G={};
Array.prototype.forEach.call(document.querySelectorAll('svg[data-seg] line.lg'),function(e){var r=e.getBoundingClientRect();if(!r.width)return;
var y=r.top+r.height/2,k0=e.closest('svg').getAttribute('data-seg')+'|'+e.getAttribute('data-lv'),k=null;
for(var q in G)if(G[q].k0===k0&&Math.abs(G[q].y-y)<6){k=q;break;}
if(!k)k=k0+'|'+Object.keys(G).length;var o=G[k];if(!o)o=G[k]={k0:k0,a:r.left,b:r.right,y:y,n:0,e:[]};o.a=Math.min(o.a,r.left);o.b=Math.max(o.b,r.right);o.n++;o.e.push(e);});
for(var k in G){var o=G[k];if(o.n<2)continue;o.e.forEach(function(e){e.style.visibility='hidden';});var d=document.createElement('div');d.className='lgx';
d.style.left=(o.a+scrollX)+'px';d.style.width=(o.b-o.a)+'px';d.style.top=(o.y+scrollY-th/2)+'px';d.style.height=th+'px';document.body.appendChild(d);}}
var tm;function h(){f();}function hl(){clearTimeout(tm);tm=setTimeout(h,60);}
h();if(document.fonts)document.fonts.ready.then(h);addEventListener('resize',hl);addEventListener('load',h);
document.addEventListener('change',function(e){if(e.target&&e.target.id==='showNotes')setTimeout(h,30);});
if(window.ResizeObserver){var m=document.querySelector('main');if(m)new ResizeObserver(hl).observe(m);}})();</script>"""


def site_footer(thema=True, taal="nl", bron=None):
    """The licence notice + feedback link at the bottom of every page (also used by build.py).
    thema=False: the light/dark choice is in the settings menu (meezing-pagina, Marco 10 dec.).
    taal="en": Engelse site (15 dec.); bron = een eigen regel over de tekst (Brenton: publiek domein)."""
    if taal == "en":
        lic = ('<p>© 2026 Marco Hernandez Roosken — freely available for non-commercial use under '
               '<a href="https://creativecommons.org/licenses/by-nc/4.0/deed.en" rel="license">CC BY-NC 4.0</a>, '
               'with attribution.</p>')
        fb = '<p><a href="https://github.com/marcohernandezroosken/bijbelgezang/issues">Feedback or questions</a></p>'
    else:
        lic = ('<p>© 2026 Marco Hernandez Roosken — tekst vrij beschikbaar voor niet-commercieel gebruik '
               'onder <a href="https://creativecommons.org/licenses/by-nc/4.0/deed.nl" rel="license">CC BY-NC 4.0</a>, '
               'met naamsvermelding.</p>')
        fb = '<p><a href="https://github.com/marcohernandezroosken/bijbelgezang/issues">Feedback of vragen</a></p>'
    return ('<footer class="site-foot">' + (f'<p>{bron}</p>' if bron else '') + lic + fb
            + ((THEMA_KNOP_EN if taal == "en" else THEMA_KNOP) if thema else "") + '</footer>')


# --- Taal van de site (Marco 15 dec.): Nederlands op het gewone adres, Engels onder /en/ ------------------
def taal_knop(nl, en, cur):
    """De schakelaar NL | EN rechtsboven: nl/en = de zelfde pagina in de andere taal (relatieve link).
    Zet ook bg_taal (de concordantie en de lezer volgen de laatst bezochte taal)."""
    a = lambda href, code, lab: (f'<a href="{esc(href)}" hreflang="{code}" lang="{code}"'
                                 + (' class="on" aria-current="true"' if code == cur else '') + f'>{lab}</a>')
    return (f'<nav class="taalknop" aria-label="{"Language" if cur == "en" else "Taal"}">' + a(nl, "nl", "NL") + a(en, "en", "EN")
            + "</nav><script>try{localStorage.setItem('bg_taal',%s)}catch(e){}</script>" % json_dumps(cur))


TAAL_CSS = """
.taalknop{position:absolute;top:.75em;right:max(.8em,env(safe-area-inset-right));z-index:30;display:inline-flex;
 border:1px solid var(--accent,#8c2b1f);border-radius:999px;overflow:hidden;
 font:600 .74rem/1 system-ui,-apple-system,"Segoe UI",sans-serif;letter-spacing:.06em}
.taalknop a{padding:.42em .75em;color:var(--accent,#8c2b1f);text-decoration:none;background:var(--paper,#fefefb)}
.taalknop a+a{border-left:1px solid var(--accent,#8c2b1f)}
.taalknop a.on{background:var(--accent,#8c2b1f);color:var(--paper,#fefefb)}
.taalknop a:not(.on):hover{background:rgba(var(--accent-rgb,140,43,31),.12)}
@media (max-width:760px){body:has(>.taalknop){padding-top:2.3em}.taalknop{top:.55em}}
@media print{.taalknop{display:none}}
"""


# --- Donkere modus (Marco 8 dec.) -------------------------------------------------------------
# Keuze in localStorage 'bg_thema': 'licht' | 'donker' | 'auto' (standaard). Automatisch = donker
# van zonsondergang tot zonsopkomst (Marco 27 dec.; was een uur eerder), berekend voor Nederland (Utrecht); buiten de
# tijdzone Amsterdam/Brussel een ruwe schatting uit de tijdzone (geen locatievraag). Het script
# staat in <head> zodat de pagina meteen in de goede kleuren verschijnt, en kijkt elke minuut opnieuw.
# <html data-theme="dark|light"> = wat er nu getoond wordt, data-thema = de keuze.
THEMA_HEAD = """<script>(function(){var d=document.documentElement,R=Math.PI/180;
function sun(lat,lon){var n0=new Date(),t=new Date(n0.getFullYear(),n0.getMonth(),n0.getDate(),12).getTime(),
J=t/864e5+2440587.5,n=Math.round(J-2451545+lon/360),Js=2451545-lon/360+n;
function stand(j){var M=(357.5291+0.98560028*(j-2451545))%360,C=1.9148*Math.sin(M*R)+0.02*Math.sin(2*M*R)+0.0003*Math.sin(3*M*R),
L=(M+C+282.9372)%360,sd=Math.sin(L*R)*Math.sin(23.4397*R),cw=(Math.sin(-0.833*R)-Math.sin(lat*R)*sd)/(Math.cos(lat*R)*Math.cos(Math.asin(sd)));
return{t:Js+0.0053*Math.sin(M*R)-0.0069*Math.sin(2*L*R),cw:cw,w:Math.acos(Math.max(-1,Math.min(1,cw)))/R/360};}
var m=stand(Js);if(m.cw>1)return{pool:1};if(m.cw<-1)return{pool:0};
var o=stand(m.t-m.w),z=stand(m.t+m.w);
return{op:(o.t-o.w-2440587.5)*864e5,onder:(z.t+z.w-2440587.5)*864e5};}
function plek(){var tz="";try{tz=Intl.DateTimeFormat().resolvedOptions().timeZone||"";}catch(e){}
if(!tz||/^Europe\\/(Amsterdam|Brussels)$/.test(tz))return[52.09,5.12];
var y=new Date().getFullYear(),o=-Math.max(new Date(y,0,1).getTimezoneOffset(),new Date(y,6,1).getTimezoneOffset());
return[48,o/4];}
function donker(){var p=plek(),s=sun(p[0],p[1]),nu=Date.now();if(s.pool!==undefined)return s.pool===1;
return nu>=s.onder||nu<s.op;}
function keuze(){try{var m=localStorage.getItem("bg_thema");if(m==="licht"||m==="donker")return m;}catch(e){}return"auto";}
function pas(){var m=keuze(),dk=m==="donker"||(m==="auto"&&donker());
d.setAttribute("data-thema",m);d.setAttribute("data-theme",dk?"dark":"light");}
window.bgThema={pas:pas,zet:function(m){try{localStorage.setItem("bg_thema",m);}catch(e){}pas();}};
pas();setInterval(pas,60000);addEventListener("pageshow",pas);
addEventListener("storage",function(e){if(e.key==="bg_thema")pas();});})();</script>"""

# De keuzeknop onderaan elke pagina: zon (licht), maan (donker), halve cirkel (automatisch); Marco 8 dec.
DEV_HEAD = "<script>(function(){try{var q=/[?&](dev|keuze)=(aan|uit)/.exec(location.search);if(q)localStorage.setItem('bg_keuze_aan',q[2]==='aan'?'1':'0');if(localStorage.getItem('bg_keuze_aan')!=='1')return;document.documentElement.classList.add('dev');document.addEventListener('DOMContentLoaded',function(){var a=document.createElement('a');a.href='?dev=uit';a.className='devbadge';a.title='Devmodus uitzetten';a.textContent='dev \\u00d7';document.body.appendChild(a);});}catch(e){}})();</script>"
# devmodus (Marco 8 dec.): ?dev=aan (of ?keuze=aan) zet hem aan, onthouden in bg_keuze_aan; ?dev=uit of het
# knopje "dev ×" linksonder zet hem uit. In devmodus: klankkeuze en moduskeuze zichtbaar.
THEMA_HEAD = THEMA_HEAD + DEV_HEAD

THEMA_KNOP = ('<p class="thema"><span class="seg" role="group" aria-label="Weergave">'
              '<button type="button" data-m="licht" title="Licht" aria-label="Licht"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4.2"/><path d="M12 2.5v2.6M12 18.9v2.6M2.5 12h2.6M18.9 12h2.6M5.3 5.3l1.8 1.8M16.9 16.9l1.8 1.8M5.3 18.7l1.8-1.8M16.9 7.1l1.8-1.8"/></svg></button>'
              '<button type="button" data-m="donker" title="Donker" aria-label="Donker"><svg viewBox="0 0 24 24" aria-hidden="true"><path class="vol" d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/></svg></button>'
              '<button type="button" data-m="auto" title="Automatisch: donker van zonsondergang tot zonsopkomst" '
              'aria-label="Automatisch"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="8"/><path class="vol" d="M12 4a8 8 0 0 1 0 16z"/></svg></button></span></p>'
              '<script>(function(){if(window.__bgThemaKnop)return;window.__bgThemaKnop=1;'
              'document.addEventListener("click",function(e){var b=e.target.closest&&e.target.closest(".thema [data-m]");'
              'if(!b||!window.bgThema)return;window.bgThema.zet(b.getAttribute("data-m"));});})();</script>')

# Kleuren in donker + de knopjes; gedeeld door alle pagina's (meezing, beginpagina, Voorleesbijbel).
THEMA_CSS = """
html{--mute:#6b645a}
html[data-theme=dark]{color-scheme:dark;--ink:#f7f4ee;--paper:#0c0c0c;--accent:#ff8b78;--note:#ece7dd;
 --note-rgb:236,231,221;--accent-rgb:255,139,120;--line:#4a4642;--mute:#c9c3b8;--kaart:#1d1c1b;--uit:#121211;--uittekst:#8a857c;--zacht:#b3ada2}
html[data-theme=dark] body{background:var(--paper);color:var(--ink)}
html[data-theme=dark] .cell,html[data-theme=dark] .odes li,html[data-theme=dark] .book,html[data-theme=dark] .filter input{background:var(--kaart)}
html[data-theme=dark] .cell.off,html[data-theme=dark] .odes li.off{background:var(--uit);color:var(--uittekst)}
html[data-theme=dark] a.cell:hover,html[data-theme=dark] .cell.cur,html[data-theme=dark] .pnav a:hover,
html[data-theme=dark] .tools a:hover,html[data-theme=dark] .seg button:hover,html[data-theme=dark] .keuze a:hover,html[data-theme=dark] .keuze a.on{color:var(--paper)}
html[data-theme=dark] a.cell:hover,html[data-theme=dark] .cell.cur{background:var(--accent)}
html[data-theme=dark] .odes .ref,html[data-theme=dark] .listen .auto,html[data-theme=dark] .notes{color:var(--mute)}
html[data-theme=dark] .site-foot,html[data-theme=dark] .listen .cred,html[data-theme=dark] .gap{color:var(--zacht)}
html[data-theme=dark] .toggle input:not(:checked)+.sw{background:#4a453e}
html[data-theme=dark] .sing.on{box-shadow:0 3px 12px -7px rgba(0,0,0,.9)}
html[data-theme=dark] #tone-staff svg [fill="#49494b"]{fill:var(--note)}
html[data-theme=dark] #tone-staff svg [stroke="#49494b"]{stroke:var(--note)}
.thema{margin:1.2em 0 .3em}
.seg{display:inline-flex;border:1px solid currentColor;border-radius:999px;overflow:hidden}
.seg button{font:inherit;color:inherit;background:transparent;border:0;padding:.3em .75em;cursor:pointer;line-height:0}
.seg button svg{width:1.15em;height:1.15em;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round}
.seg button svg .vol{fill:currentColor;stroke:none}
.seg button+button{border-left:1px solid currentColor}
.seg button:hover{background:var(--accent);color:#fff}
html:not([data-thema]) .seg [data-m=auto],html[data-thema=auto] .seg [data-m=auto],
html[data-thema=licht] .seg [data-m=licht],html[data-thema=donker] .seg [data-m=donker]{background:var(--mute);color:var(--paper)}
@media print{.thema{display:none}}
"""
THEMA_CSS = THEMA_CSS + TAAL_CSS + """
.pnav a.home{color:var(--accent);font-weight:700;letter-spacing:.04em;font-size:1.25em}
"""   # de home-knop = de banier 'Septuaginta Bijbel' in het klein (Marco 15 dec.)
THEMA_KNOP_EN = (THEMA_KNOP.replace('aria-label="Weergave"', 'aria-label="Display"')
                 .replace('title="Licht" aria-label="Licht"', 'title="Light" aria-label="Light"')
                 .replace('title="Donker" aria-label="Donker"', 'title="Dark" aria-label="Dark"')
                 .replace('title="Automatisch: donker van zonsondergang tot zonsopkomst"',
                          'title="Automatic: dark from sunset until sunrise"')
                 .replace('aria-label="Automatisch"', 'aria-label="Automatic"'))


SING_CSS = """
.psalmtitle.intext{text-align:left;font-size:.85em;margin:1.4em 0 .9em}
.readlink{text-align:center;margin:1.6em 0 .4em}
.readlink a{color:var(--accent);text-decoration:underline;text-underline-offset:3px}
.site-foot{margin:3em 0 1em;text-align:center;color:#9a9284;font-size:.8em;line-height:1.5}
.site-foot p{margin:.3em 0}
.site-foot a{color:inherit;text-decoration:underline;text-underline-offset:2px}
.site-foot a:hover{color:var(--accent)}
.pnav{display:flex;justify-content:space-between;align-items:center;gap:.6em;margin:0 0 1.2em;font-size:.9em}
main.psalm>.pnav:last-of-type{margin:2.4em 0 0}
.pnav a{color:var(--accent);text-decoration:none;border:1px solid var(--accent);border-radius:999px;
 padding:.3em 1em;white-space:nowrap}
.pnav a:hover{background:var(--accent);color:#fff}
.pnav a.home,.pnav a.home:hover,.pnav a.home:active,.pnav a.home:focus{border-color:transparent;
 background:transparent;color:var(--accent);font-size:1em;outline:none;-webkit-tap-highlight-color:transparent}
.pnav .prev,.pnav .next{min-width:2.7em;box-sizing:border-box;text-align:center;font-size:1.3em;line-height:1.2;padding:.1em .7em}
.pnav.stack{flex-wrap:wrap;row-gap:.5em}
.keuze{display:none;justify-content:center;flex-wrap:wrap;gap:.4em;margin:.5em 0 .3em;font-size:.9em}
.keuze a{color:var(--accent);text-decoration:none;border:1px solid var(--accent);border-radius:999px;
 padding:.2em .95em;white-space:nowrap;letter-spacing:.04em}
.keuze a:hover{background:rgba(var(--accent-rgb),.12)}
.keuze a.on{background:var(--accent);color:#fff;cursor:default}
html.keuze-aan .keuze{display:flex}html.keuze-aan .tone.k{display:none}
.pnav.stack .home{order:-1;flex-basis:100%;text-align:center}
.sing{position:relative;top:0;z-index:6;display:flex;gap:.7em;justify-content:center;align-items:center;
 flex-wrap:wrap;margin:0 -1em 1.3em;padding:.6em 1em;background:var(--paper)}
.sing.on{position:sticky;box-shadow:0 3px 12px -7px rgba(0,0,0,.45)}
.sing .tempo{font-size:.8em;color:var(--note)}
.instel{position:relative}
.instel summary{list-style:none;cursor:pointer;display:flex;align-items:center;justify-content:center;width:2.3em;height:2.3em;
 border-radius:50%;color:var(--accent);border:1px solid rgba(var(--accent-rgb),.45);user-select:none;-webkit-tap-highlight-color:transparent}
.instel summary::-webkit-details-marker{display:none}
.loopbtn{font:inherit;cursor:pointer;display:flex;align-items:center;justify-content:center;width:2.3em;height:2.3em;padding:0;
 border-radius:50%;color:var(--accent);background:transparent;border:1px solid rgba(var(--accent-rgb),.45);-webkit-tap-highlight-color:transparent}
.loopbtn svg{width:1.15em;height:1.15em;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.loopbtn[aria-pressed="true"]{background:var(--accent);border-color:var(--accent);color:var(--paper)}
.loopbtn:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
@media (max-width:22em){.sing{gap:.45em}}
.instel summary svg{width:1.25em;height:1.25em;fill:currentColor;transition:transform .25s}
.instel[open] summary{background:rgba(var(--accent-rgb),.12)}
.instel[open] summary svg{transform:rotate(60deg)}
.instel-in{position:absolute;top:calc(100% + .5em);right:-.5em;z-index:8;display:flex;flex-direction:column;align-items:flex-start;
 gap:.85em;min-width:15em;padding:1em 1.1em;background:var(--paper);border:1px solid rgba(var(--accent-rgb),.3);
 border-radius:.8em;box-shadow:0 8px 24px -10px rgba(0,0,0,.45);font-size:1rem;text-align:left}
.instel-in label{font-size:.85em;color:var(--note)}
.instel-in input[type=range]{accent-color:var(--accent)}
.instel-thema{display:flex;align-items:center;gap:.7em;font-size:.85em;color:var(--note)}
.instel-thema .thema{margin:0;font-size:1.15em}
.devbadge{position:fixed;left:.5em;bottom:.5em;z-index:9;font:12px/1 sans-serif;padding:.35em .6em;border-radius:1em;border:1px solid var(--accent);color:var(--accent);background:var(--paper);text-decoration:none;opacity:.8}
.sing .tempo input{vertical-align:middle;margin-left:.3em}
.playbtn .ic{width:.8em;height:.8em;fill:currentColor;vertical-align:-.05em;margin-right:.45em}
.more{font-size:.8em;color:var(--note)}
.more summary{cursor:pointer;list-style:none;user-select:none;padding:.15em .2em}
.more summary::-webkit-details-marker{display:none}
.more summary::after{content:"";display:inline-block;width:.38em;height:.38em;margin-left:.45em;
 border-right:1.5px solid currentColor;border-bottom:1.5px solid currentColor;transform:translateY(-.2em) rotate(45deg);transition:transform .15s}
.more[open] summary::after{transform:translateY(.05em) rotate(-135deg)}
.more[open]{flex-basis:100%;text-align:center}
.more-in{display:inline-flex;flex-wrap:wrap;gap:.7em;align-items:center;justify-content:center;margin-top:.4em;font-size:1.25em}
.sing .auto{font-size:.8em;color:var(--note);cursor:pointer;user-select:none}
.sing .auto input{vertical-align:middle;margin:0 .2em 0 0;accent-color:var(--accent)}
.sing .tempo output{margin-left:.45em;font-variant-numeric:tabular-nums;color:var(--accent)}
.syl{border-radius:4px;cursor:pointer;transition:background .12s ease,color .12s ease}
.syl:hover{background:rgba(var(--accent-rgb),.09)}
.syl.lit{background:rgba(var(--accent-rgb),.16);color:var(--accent)}
.syl.lit .s svg{fill:var(--accent)}
.syl.lit .s svg.whole ellipse+ellipse{fill:var(--paper)}
.syl.lit .s svg line,.syl.lit .s svg path{stroke:var(--accent)}
.acc{font-weight:700}
.mov{font-style:italic}
.slur{font-style:italic}
.toggle{display:inline-flex;align-items:center;gap:.45em;font-size:.8em;color:var(--note);cursor:pointer;user-select:none}
.toggle input{position:absolute;opacity:0;width:1px;height:1px}
.toggle .sw{position:relative;width:2.1em;height:1.2em;border-radius:999px;background:#cfc9bf;transition:background .15s}
.toggle .sw::after{content:"";position:absolute;top:.15em;left:.15em;width:.9em;height:.9em;border-radius:50%;background:var(--paper);transition:transform .15s;box-shadow:0 1px 2px rgba(0,0,0,.25)}
.toggle input:checked+.sw{background:var(--accent)}
.toggle input:checked+.sw::after{transform:translateX(.9em)}
.toggle input:focus-visible+.sw{outline:2px solid var(--accent);outline-offset:2px}
.view{display:inline-flex;border:1px solid var(--note);border-radius:999px;overflow:hidden;font-size:.8em}
.view button{font:inherit;color:var(--note);background:transparent;border:0;padding:.25em .75em;cursor:pointer}
.view button+button{border-left:1px solid var(--note)}
.view button[aria-pressed="true"]{background:var(--note);color:var(--paper)}
body.v-klem .s svg,body.v-klem .num,body.v-tekst .s svg,body.v-tekst .num{display:none}

body.v-tekst .mov{font-style:inherit}
body.v-klem .half,body.v-tekst .half{line-height:1.6}
"""

INSTR_JS = r"""window.BG_INSTR=(function(){
 // Klanken voor de meezing-speler (Web Audio, zonder geluidsbestanden).
 // pluck: snaren/piano sterven uit; de recitatie is één aanslag (Marco 8 dec.: niet opnieuw aanslaan).
 var LIST=[["orgel","Orgel (zacht)"],["piano","Piano"],["koor","Koor (aah)"],["lier","Lier"],
           ["kanun","Kanun"],["oud","Oud"],["ney","Ney (fluit)"]];
 var KS={lier:{soft:.6,pos:.22,S:.4,t60:5.5,len:8,gain:.53,rel:.35},
         kanun:{soft:.16,pos:.27,S:.15,t60:4,len:7,gain:.56,rel:.3},
         oud:{soft:.3,pos:.13,S:.3,t60:1.8,len:4,gain:.85,rel:.18}};
 var INFO={orgel:{pluck:0},piano:{pluck:1},koor:{pluck:0},lier:{pluck:1},kanun:{pluck:1},oud:{pluck:1},ney:{pluck:0}};
 var cache={};
 function noise(ac){ if(ac.__bgNoise) return ac.__bgNoise; var n=ac.sampleRate*2, b=ac.createBuffer(1,n,ac.sampleRate),
   d=b.getChannelData(0); for(var i=0;i<n;i++) d[i]=Math.random()*2-1; return (ac.__bgNoise=b); }
 function verb(ac){ if(ac.__bgVerb) return ac.__bgVerb;      // kleine kerkruimte (nagalm)
  var sr=ac.sampleRate, n=Math.floor(sr*2.6), b=ac.createBuffer(2,n,sr), c, i;
  for(c=0;c<2;c++){ var d=b.getChannelData(c); for(i=0;i<n;i++){ var t=i/sr;
    d[i]=(Math.random()*2-1)*Math.exp(-t*2.7)*(t<0.012?t/0.012:1); } }
  var cv=ac.createConvolver(); cv.buffer=b; var g=ac.createGain(); g.gain.value=0.32;
  cv.connect(g); g.connect(ac.destination); return (ac.__bgVerb=cv); }
 function bus(ac,id){ ac.__bgBus=ac.__bgBus||{}; if(ac.__bgBus[id]) return ac.__bgBus[id];
  var inp=ac.createGain(), last=inp;
  function chain(type,f,q,gn){ var b=ac.createBiquadFilter(); b.type=type; b.frequency.value=f;
    if(q!=null) b.Q.value=q; if(gn!=null) b.gain.value=gn; last.connect(b); last=b; }
  if(id==="koor"){                                           // klinker 'aa': drie formanten parallel
   var sum=ac.createGain();
   [[750,7,1],[1150,8,.55],[2600,9,.28],[3300,10,.12]].forEach(function(F){ var b=ac.createBiquadFilter();
     b.type="bandpass"; b.frequency.value=F[0]; b.Q.value=F[1]; var g=ac.createGain(); g.gain.value=F[2]*3.2;
     inp.connect(b); b.connect(g); g.connect(sum); });
   var lowp=ac.createGain(); lowp.gain.value=.18; var lp=ac.createBiquadFilter(); lp.type="lowpass"; lp.frequency.value=900;
   inp.connect(lp); lp.connect(lowp); lowp.connect(sum); last=sum; }
  if(id==="lier"){ chain("lowpass",3200,.5); chain("peaking",260,1.2,4); }
  if(id==="kanun"){ chain("peaking",2600,1,3); chain("highpass",120,.7); }
  if(id==="oud"){ chain("peaking",220,1.4,6); chain("lowpass",2400,.7); }
  if(id==="piano"){ chain("lowpass",5000,.5); }
  if(id==="ney"){ chain("lowpass",2800,.6); }
  last.connect(ac.destination);
  if(id!=="orgel"){ var w=ac.createGain(); w.gain.value=(id==="koor"||id==="ney")?1:.75; last.connect(w); w.connect(verb(ac)); }
  return (ac.__bgBus[id]=inp); }
 function track(voices,o,cleanup){ voices.push(o); o.onended=function(){ var x=voices.indexOf(o);
   if(x>=0) voices.splice(x,1); if(cleanup) cleanup(); }; }
 function string(ac,id,f){                                   // Karplus-Strong: een getokkelde snaar
  var o=KS[id], sr=ac.sampleRate, key=id+":"+f.toFixed(2)+":"+sr; if(cache[key]) return cache[key];
  var N=Math.max(4,Math.round(sr/f-o.S)), len=Math.floor(sr*o.len), d=new Float32Array(N), out=new Float32Array(len), i;
  var prev=0; for(i=0;i<N;i++){ prev+= (1-o.soft)*((Math.random()*2-1)-prev); d[i]=prev; }   // aanslag: zacht/hard
  var P=Math.max(1,Math.round(N*o.pos)), e=new Float32Array(N);                               // plaats van het tokkelen
  for(i=0;i<N;i++) e[i]=d[i]-(i>=P?d[i-P]:0); d=e;
  var m=0; for(i=0;i<N;i++) m+=d[i]; m/=N; for(i=0;i<N;i++) d[i]-=m;
  var rho=Math.pow(10,-3/(o.t60*f)), p=0, last=d[N-1], pk=1e-9;   // verval: -60 dB na t60 s
  for(i=0;i<len;i++){ var cur=d[p]; d[p]=rho*((1-o.S)*cur+o.S*last); last=cur; out[i]=cur;
   if(Math.abs(cur)>pk) pk=Math.abs(cur); p=(p+1===N)?0:p+1; }
  var fade=Math.floor(sr*.05); for(i=0;i<len;i++){ out[i]/=pk; if(i>len-fade) out[i]*=(len-i)/fade; }
  var b=ac.createBuffer(1,len,sr); b.getChannelData(0).set(out);
  var r={buf:b, rate:f/(sr/(N+o.S))}; cache[key]=r; return r; }
 function play(ac,id,t,f,dur,vel,voices){ dur=Math.max(0.08,dur); vel=vel||1; var out=bus(ac,id), g, o;
  if(id==="orgel"||!INFO[id]){                               // de oorspronkelijke klank (sinus + boventonen)
   g=ac.createGain(); g.connect(out);
   g.gain.setValueAtTime(0,t); g.gain.linearRampToValueAtTime(0.13,t+0.04);
   g.gain.setValueAtTime(0.13,t+dur-0.06); g.gain.linearRampToValueAtTime(0,t+dur);
   [[1,1],[2,0.5],[3,0.28],[4,0.14]].forEach(function(h){ var o=ac.createOscillator();
    o.type="sine"; o.frequency.value=f*h[0]; var gg=ac.createGain(); gg.gain.value=h[1];
    o.connect(gg); gg.connect(g); o.start(t); o.stop(t+dur); track(voices,o,function(){ g.disconnect(); }); });
   return; }
  if(KS[id]){ var k=KS[id], s=string(ac,id,f); o=ac.createBufferSource(); o.buffer=s.buf; o.playbackRate.value=s.rate;
   g=ac.createGain(); g.gain.setValueAtTime(k.gain*vel,t); g.gain.setTargetAtTime(0,t+dur,k.rel/3);   // loslaten: uitklinken
   o.connect(g); g.connect(out); var end=Math.min(t+dur+k.rel*1.5, t+s.buf.duration/s.rate);
   o.start(t); o.stop(end); track(voices,o,function(){ g.disconnect(); }); return; }
  if(id==="piano"){                                          // boventonen die elk uitsterven (hoge sneller)
   g=ac.createGain(); g.connect(out); g.gain.setValueAtTime(0.0001,t); g.gain.linearRampToValueAtTime(0.21*vel,t+0.006);
   g.gain.setValueAtTime(0.21*vel,t+dur); g.gain.setTargetAtTime(0,t+dur,0.07);
   var T1=Math.min(7,3.2*Math.sqrt(440/f)), B=0.00035, end=t+dur+0.4;
   for(var n=1;n<=9;n++){ o=ac.createOscillator(); o.type="sine";
    o.frequency.value=f*n*Math.sqrt(1+B*n*n); if(n<=2) o.detune.value=(n===1?0.8:-0.6);
    var a=ac.createGain(), A=Math.pow(n,-1.25)*(n===1?1:0.9)*(n>5?0.6:1), Tn=T1/(1+0.55*(n-1));
    a.gain.setValueAtTime(A,t); a.gain.setTargetAtTime(A*0.35,t,0.12*Tn);   // eerst snel, daarna langzaam
    a.gain.setTargetAtTime(0,t+0.25,Tn/3);
    o.connect(a); a.connect(g); o.start(t); o.stop(end); track(voices,o,n===1?function(){ g.disconnect(); }:null); }
   var nz=ac.createBufferSource(); nz.buffer=noise(ac); var bp=ac.createBiquadFilter(); bp.type="bandpass";   // hamertje
   bp.frequency.value=Math.min(4000,f*4); bp.Q.value=1.5; var ng=ac.createGain();
   ng.gain.setValueAtTime(0.25*vel,t); ng.gain.exponentialRampToValueAtTime(0.001,t+0.04);
   nz.connect(bp); bp.connect(ng); ng.connect(g); nz.start(t,Math.random()); nz.stop(t+0.05); track(voices,nz,null);
   return; }
  if(id==="koor"){                                           // drie stemmen, iets ontstemd, met vibrato
   g=ac.createGain(); g.connect(out); var att=Math.min(0.14,dur/3);
   g.gain.setValueAtTime(0,t); g.gain.linearRampToValueAtTime(0.15*vel,t+att);
   g.gain.setValueAtTime(0.15*vel,t+Math.max(att,dur-0.03)); g.gain.setTargetAtTime(0,t+Math.max(att,dur-0.03),0.06);
   var lfo=ac.createOscillator(); lfo.frequency.value=5.1+Math.random()*.4; var ld=ac.createGain();
   ld.gain.setValueAtTime(0,t); ld.gain.linearRampToValueAtTime(14,t+0.6); lfo.connect(ld);
   var stop=t+dur+0.3; lfo.start(t); lfo.stop(stop); track(voices,lfo,null);
   [-7,0,6.5,-2.5].forEach(function(dt,ix){ var o=ac.createOscillator(); o.type="sawtooth";
    o.frequency.value=ix===3?f/2:f; o.detune.value=dt; ld.connect(o.detune);   // vierde stem: octaaf lager
    var vg=ac.createGain(); vg.gain.value=ix===3?0.55:1; o.connect(vg); vg.connect(g);
    o.start(t); o.stop(stop); track(voices,o,ix===0?function(){ g.disconnect(); }:null); });
   return; }
  if(id==="ney"){                                            // rietfluit: zachte toon + adem
   g=ac.createGain(); g.connect(out); var at=Math.min(0.12,dur/3);
   g.gain.setValueAtTime(0,t); g.gain.linearRampToValueAtTime(0.135*vel,t+at);
   g.gain.setValueAtTime(0.135*vel,t+Math.max(at,dur-0.03)); g.gain.setTargetAtTime(0,t+Math.max(at,dur-0.03),0.05);
   var vib=ac.createOscillator(); vib.frequency.value=4.6; var vd=ac.createGain();
   vd.gain.setValueAtTime(0,t); vd.gain.linearRampToValueAtTime(9,t+0.8); vib.connect(vd);
   var st=t+dur+0.25; vib.start(t); vib.stop(st); track(voices,vib,null);
   [[1,1],[2,0.22],[3,0.09]].forEach(function(h,ix){ var o=ac.createOscillator(); o.type="sine";
    o.frequency.value=f*h[0]; vd.connect(o.detune); var hg=ac.createGain(); hg.gain.value=h[1];
    o.connect(hg); hg.connect(g); o.start(t); o.stop(st); track(voices,o,ix===0?function(){ g.disconnect(); }:null); });
   var nz2=ac.createBufferSource(); nz2.buffer=noise(ac); nz2.loop=true; var bp2=ac.createBiquadFilter();
   bp2.type="bandpass"; bp2.frequency.value=f*2; bp2.Q.value=2; var ng2=ac.createGain(); ng2.gain.value=0.16;
   var bp3=ac.createBiquadFilter(); bp3.type="bandpass"; bp3.frequency.value=f; bp3.Q.value=25; var ng3=ac.createGain(); ng3.gain.value=0.9;
   nz2.connect(bp2); bp2.connect(ng2); ng2.connect(g); nz2.connect(bp3); bp3.connect(ng3); ng3.connect(g);
   nz2.start(t,Math.random()); nz2.stop(st); track(voices,nz2,null); return; } }
 return {list:LIST, pluck:function(id){ return !!(INFO[id]&&INFO[id].pluck); }, play:play,
   has:function(id){ return !!INFO[id]; }};
})();
"""

SING_JS = """(function(){
 var seq=%s, baseM=%d, OPN=%s;                       // OPN: eigen opname {src, t: begintijd per seq-stap, d: duur} of null
 var ac=null, playing=false, voices=[], raf=null, startT=0, lastEl=-1, curIdx=0;
 var cum=[], durs=[], total=0;
 var btn=document.getElementById("singBtn"), sel=document.getElementById("trSel"),
     tempo=document.getElementById("tempo"), tout=document.getElementById("tempoVal"),
     autoChk=document.getElementById("autoplay"), bar=document.querySelector(".sing");
 var els=Array.prototype.slice.call(document.querySelectorAll(".syl"));
 var elToSeq={};                                             // element index -> position in seq
 for(var q=0;q<seq.length;q++){ if(seq[q][0]>=0 && elToSeq[seq[q][0]]===undefined) elToSeq[seq[q][0]]=q; }
 function showTempo(){ if(tout) tout.textContent = tempo.value + " / 7"; }
 function save(k,v){ try{ localStorage.setItem(k,v); }catch(e){} }
 try{ var t0=localStorage.getItem("bg_tempo");               // bewaarde voorkeuren terugzetten
   if(t0!==null && tempo) tempo.value=t0;
   var p0=localStorage.getItem("bg_pitch");                  // verschuiving -4..+4 (per psalm passend)
   if(sel){ var ix=(p0!==null ? +p0 : -2)+4; if(ix>=0 && ix<sel.options.length) sel.selectedIndex=ix; }   // nieuwe bezoekers: -2
   if(autoChk) autoChk.checked = localStorage.getItem("bg_autoplay")==="1";   // standaard uit
 }catch(e){}
 showTempo();
 function slotLen(){ return 0.47*Math.pow(1.08, 6-(+tempo.value)); }    // 1=traag .. 7=snel; factor 1,08 per stap; 7 dec. en 8 dec. telkens één stap trager
 function freq(m){ return 440*Math.pow(2,(m+(+sel.value)-baseM-69)/12); } // live transpose
 var IC_PLAY='<svg class="ic" viewBox="0 0 10 10" aria-hidden="true"><path d="M2 1l7 4-7 4z"/></svg>',
     IC_PAUSE='<svg class="ic" viewBox="0 0 10 10" aria-hidden="true"><path d="M2 1h2.2v8H2zM5.8 1H8v8H5.8z"/></svg>';
 function label(){
  if(zbtn){ var za=playing&&ZANG, ia=playing&&!ZANG;          // twee knoppen: vaste namen, alleen het teken wisselt
   btn.innerHTML=(ia?IC_PAUSE:IC_PLAY)+"Instrument"; zbtn.innerHTML=(za?IC_PAUSE:IC_PLAY)+"Zang";
   btn.setAttribute("aria-pressed",ia); zbtn.setAttribute("aria-pressed",za);
   btn.classList.toggle("playing",ia); zbtn.classList.toggle("playing",za);
   if(sel) sel.disabled=za; return; }                         // de toonhoogte van de opname ligt vast
  btn.innerHTML = playing ? IC_PAUSE+"Pauze" : IC_PLAY+(curIdx>0 ? "Verder" : "Zing mee");
  btn.classList.toggle("playing", playing); }
 function clearLit(){ if(lastEl>=0&&els[lastEl]) els[lastEl].classList.remove("lit"); }
 var userScroll=0;   // de gebruiker scrolt zelf: niet terugtrekken naar de oplichtende regel (8 s)
 ["wheel","touchmove"].forEach(function(t){ window.addEventListener(t,function(){ userScroll=Date.now(); },{passive:true}); });
 window.addEventListener("keydown",function(e){ if(/^(Arrow|Page|Home|End| )/.test(e.key)) userScroll=Date.now(); });
 function ensureVisible(node){ if(Date.now()-userScroll<8000) return; var r=node.getBoundingClientRect(),
   h=window.innerHeight||document.documentElement.clientHeight,
   toppad=(bar?bar.getBoundingClientRect().bottom:60)+12;
  if(r.top<toppad || r.bottom>h-24) node.scrollIntoView({block:"center"}); }
 function litNow(el){ if(el===lastEl) return; clearLit();
  if(el>=0&&els[el]){ els[el].classList.add("lit"); ensureVisible(els[el]); } lastEl=el; }
 var isel=document.getElementById("instrSel"), INS="ney";       // klank: standaard ney (Marco 9 dec.); keuze in het instellingenmenu
 try{ var i0=localStorage.getItem("bg_instr"); if(i0 && BG_INSTR.has(i0)) INS=i0; }catch(e){}   // keuze voor iedereen (Marco 10 dec.)
 // eigen zangopname (Marco 26 dec.): eigen knop "Zang" naast "Instrument" (#zangBtn, alleen op een pagina
 // met een opname); de andere knop indrukken wisselt op dezelfde plek in de tekst. ZANG = de laatst gebruikte knop
 var ZANG=false, aud=null, zbtn=document.getElementById("zangBtn");
 // Eén audio-element voor alle gezangen (window.__bgAud): Safari laat na een aantik alleen dat ene element vanzelf verder spelen
 function geluid(){ if(!window.__bgAud){ window.__bgAud=new Audio(); window.__bgAud.preload="none"; window.__bgAud.preservesPitch=true; } return window.__bgAud; }
 if(OPN) aud=geluid();
 function voorbij(){ return !!OPN.eind && aud.__van===OPN && aud.currentTime>=OPN.eind; }    // eind: op de leespagina's zonder doxologie
 function pakAud(){ if(aud.__van===OPN) return; aud.__van=OPN; aud.src=OPN.src;             // het element speelt nu dit gezang
  aud.onpause=function(){ if(ZANG && playing && aud.paused && !aud.ended) pause(); };        // koptelefoon, telefoontje
  aud.onerror=function(){ if(ZANG && playing) pause(); };
  aud.ontimeupdate=function(){ if(ZANG && voorbij()) finish(); };
  aud.onended=function(){ if(ZANG) finish(); }; }                                            // ook als het scherm uit is (dan geen stepUI)
 function ontgrendel(){ if(!autoChk || !autoChk.checked || window.__bgOpen) return; window.__bgOpen=true;   // bij een aantik: zang en
  var a=geluid(); if(!a.__van) a.load();                                                     // instrument mogen straks bij Autoplay allebei klinken
  if(!window.__bgAC) window.__bgAC=new (window.AudioContext||window.webkitAudioContext)(); window.__bgAC.resume(); }
 var AUTO=false;                                             // Autoplay begint met de zang als die er is (Marco 2 jan. 2027)
 function autoStart(){ ZANG=!!OPN; AUTO=true; playFrom(0); AUTO=false; }
 function zangTempo(){ if(aud) aud.playbackRate=aud.defaultPlaybackRate=0.47*Math.pow(1.08,2)/slotLen(); }   // stap 4 = zoals gezongen
 function tone(t,f,dur,vel){ BG_INSTR.play(ac,INS,t,f,dur,vel,voices); }
 function killVoices(){ voices.forEach(function(o){try{o.stop();}catch(e){}}); voices=[]; }
 function recompute(){ if(ZANG){ cum=OPN.t; total=OPN.d; durs=cum.map(function(t,k){ return (k+1<cum.length?cum[k+1]:total)-t; }); return; }
  var slot=slotLen(), acc=0, k; cum=[]; durs=[];
  for(k=0;k<seq.length;k++){ var r=seq[k][4];               // Marco 19 dec.: eerste klemtoon + 0,5 s (27 dec.: alleen Nederlands), Engels: slot 10%% sneller
   cum.push(acc); durs.push(seq[k][2]*slot*(r==="e"?0.9:1)+(r==="o"?0.5:0)); acc+=durs[k]; } total=acc; }
 var nextIdx=0, AHEAD=window.__bgAhead||8, feed=null;                          // seconds of audio scheduled in advance
 var LEG=0.05;                                               // legato: a note overlaps the next a little
 var GAP=0.08;                                               // herhaalde noot: duidelijke onderbreking
 function tail(j){ var n=seq[j+1], c=seq[j][1]; if(!(n && n[1])) return -0.03;   // (crossfade), not before a breath
  return (n[1][0]===c[c.length-1] && (seq[j][3]||n[3])) ? -GAP : LEG; }   // herhaalde formulenoot: opnieuw aanzetten
 function schedule(from){ nextIdx=from; topUp(); }           // start scheduling at entry 'from'
 function topUp(){ if(ZANG) return; var slot=slotLen(), i=nextIdx, k, limit=ac.currentTime-startT+AHEAD;
  while(i<seq.length && cum[i]<limit){ var p=seq[i][1];     // only the next few seconds: a long
   if(p===null){ i++; continue; }                            // psalm would else start thousands of
   if(p.length===1){ var j=i, PL=BG_INSTR.pluck(INS);       // oscillators at once (mobile: silence)
     var again=PL && !seq[i][3] && i>0 && seq[i-1][1] && seq[i-1][1].length===1 && seq[i-1][1][0]===p[0];
     while(!seq[j][3] && j+1<seq.length && seq[j+1][1] && !seq[j+1][3] && seq[j+1][1].length===1
           && seq[j+1][1][0]===p[0]) j++;                    // recitatie: één doorlopende toon
     tone(startT+cum[i], freq(p[0]), (cum[j]+durs[j]-cum[i])+tail(j), again?0.72:1); i=j+1; }   // recitatie: één aanslag, die uitsterft
   else { var nn=p.length, lead=slot, lastStart=(nn-1)*lead, lastDur=durs[i]-lastStart;   // podatus
     if(lastDur<0.68*slot){ lead=durs[i]/nn; lastStart=(nn-1)*lead; lastDur=lead; }
     for(k=0;k<nn-1;k++) tone(startT+cum[i]+k*lead, freq(p[k]), lead+LEG);   // legato inside the neume
     tone(startT+cum[i]+lastStart, freq(p[nn-1]), lastDur+tail(i)); i++; } }
  nextIdx=i; }
 function stepUI(){ var e=ZANG ? aud.currentTime : ac.currentTime-startT, idx=-1, k;
  for(k=0;k<seq.length;k++){ if(e>=cum[k] && e<cum[k]+durs[k]){ idx=k; break; } }
  if(idx>=0){ curIdx=idx; litNow(seq[idx][0]); }
  if(playing) topUp();
  if(playing && (ZANG ? !aud.ended && !voorbij() : e<total+0.3)){ raf=requestAnimationFrame(stepUI); }
  else finish(); }
 function finish(){ if(!playing) return;                      // reached the end
  playing=false; curIdx=0; killVoices(); if(ZANG) aud.pause();
  if(raf)cancelAnimationFrame(raf); raf=null; clearLit(); lastEl=-1;
  if(LOOP){ playFrom(0); return; }                           // herhalen gaat voor Autoplay
  label(); songEnd(); }
 // herhaalknop (Marco 26 dec.): het hele gezang steeds opnieuw, instrument en zang; onthouden in bg_loop
 var LOOP=false, lbtn=document.getElementById("loopBtn");
 try{ LOOP=localStorage.getItem("bg_loop")==="1"; }catch(e){}
 if(lbtn){ lbtn.setAttribute("aria-pressed",LOOP);
  lbtn.addEventListener("click",function(){ LOOP=!LOOP; lbtn.setAttribute("aria-pressed",LOOP); save("bg_loop",LOOP?"1":"0"); }); }
 function playFrom(i){ var bar=document.querySelector(".sing"); if(bar) bar.classList.add("on");
  if(ZANG){ zangFrom(i); return; } if(aud) aud.pause(); if(!ac) ac=window.__bgAC||(window.__bgAC=new (window.AudioContext||window.webkitAudioContext)()); ac.resume();
  killVoices(); if(raf)cancelAnimationFrame(raf); recompute();
  if(i<0||i>=seq.length) i=0; curIdx=i;
  startT=ac.currentTime+0.12-cum[i]; schedule(i);            // so entry i sounds now
  if(feed) clearInterval(feed);                              // keeps feeding when the tab is hidden
  feed=setInterval(function(){ if(playing){ topUp(); if(!ZANG && ac.currentTime-startT>=total+0.3) finish(); } else { clearInterval(feed); feed=null; } },1000);
  playing=true; label(); raf=requestAnimationFrame(stepUI); }
 function zangFrom(i){ killVoices(); if(raf)cancelAnimationFrame(raf); if(feed){ clearInterval(feed); feed=null; }
  recompute(); if(i<0||i>=seq.length) i=0; curIdx=i; pakAud(); zangTempo();
  var t=i ? cum[i] : 0, auto=AUTO;
  if(aud.readyState>=1) aud.currentTime=t;                   // op iOS kan springen pas als de opname geladen is
  else aud.addEventListener("loadedmetadata",function(){ if(aud.__van===OPN) aud.currentTime=t; },{once:true});
  playing=true; label(); raf=requestAnimationFrame(stepUI);
  var pr=aud.play(); if(pr) pr.catch(function(e){ if(!(ZANG && playing && aud.paused && aud.__van===OPN)) return;
   if(auto && e && e.name==="NotAllowedError"){ ZANG=false; playFrom(0); } else pause(); }); }   // de browser weigert de zang: dan het instrument
 function pause(){ killVoices(); if(aud) aud.pause(); if(raf)cancelAnimationFrame(raf); raf=null; playing=false;
  if(feed){ clearInterval(feed); feed=null; } label(); }
 btn.addEventListener("click", function(){ ontgrendel(); if(playing && !ZANG) pause(); else { ZANG=false; playFrom(curIdx); } });
 if(zbtn) zbtn.addEventListener("click", function(){ ontgrendel(); if(playing && ZANG) pause(); else { ZANG=true; playFrom(curIdx); } });
 var reTimer=null;                                           // live tempo change, coalesced
 if(tempo) tempo.addEventListener("input", function(){ showTempo(); save("bg_tempo",tempo.value);
   if(ZANG){ zangTempo(); return; }
   if(playing){ if(reTimer)clearTimeout(reTimer); reTimer=setTimeout(function(){ if(playing) playFrom(curIdx); },60); } });
 if(sel) sel.addEventListener("change", function(){ save("bg_pitch", sel.selectedIndex-4);  // live pitch
   if(playing) playFrom(curIdx); });
 if(isel) isel.addEventListener("change", function(){   // live van klank wisselen
   INS=isel.value; save("bg_instr",INS);
   if(playing && !ZANG) playFrom(curIdx); });
 if(autoChk) autoChk.addEventListener("change", function(){ save("bg_autoplay", autoChk.checked ? "1" : "0"); ontgrendel(); });
 // --- autoplay: na het einde verder met het volgende gezang, op dezelfde pagina geladen
 // (zodat de browser het geluid niet blokkeert, zoals bij een nieuwe pagina wel gebeurt) ---
 function songEnd(){ if(!autoChk || !autoChk.checked) return;
  var nx=document.querySelector(".pnav a.next"); if(!nx) return;
  btn.textContent="Volgende: "+(nx.title||"")+"…";
  setTimeout(function(){ if(!playing && autoChk.checked) loadNext(nx.href); },1800); }
 function loadNext(href,keep){ fetch(href).then(function(r){ if(!r.ok) throw 0; return r.text(); }).then(function(h){
   var d=new DOMParser().parseFromString(h,"text/html"), st=d.querySelector("head style");
   var pm=d.querySelector('meta[name="bg-pt"]');                // pointering (versimpeld / Palmer) zoals gekozen
   if(pm && !keep){ var pw="versimpeld"; try{ pw=localStorage.getItem("bg_pointering")||pw; }catch(e){}
    if(pw!==pm.getAttribute("content")){ loadNext(new URL(pm.getAttribute("data-ander"),href).href,true); return; } }
   var kz=d.querySelector(".keuze[data-key]"), w=null;          // onthouden keuze (toon / psalmgewijs) van het volgende gezang
   if(kz && !keep){ try{ if(localStorage.getItem("bg_keuze_aan")==="1") w=localStorage.getItem("bg_keuze_"+kz.getAttribute("data-key")); }catch(e){}
    var a=w && kz.querySelector('a[data-f="'+w+'"]:not(.on)');
    if(a){ loadNext(new URL(a.getAttribute("href"),href).href,true); return; } }
   if(st && document.querySelector("head style")) document.querySelector("head style").textContent=st.textContent;
   document.title=d.title; history.pushState({bg:1},"",href);
   document.body.innerHTML=d.body.innerHTML; window.scrollTo(0,0); window.__bgAutoGo=true;
   Array.prototype.forEach.call(document.body.querySelectorAll("script"),function(o){
    var s=document.createElement("script"); s.textContent=o.textContent; o.parentNode.replaceChild(s,o); });
  }).catch(function(){ location.href=href; }); }
 if(!window.__bgPop){ window.__bgPop=true;                   // terug-knop na autoplay: echte pagina
  window.addEventListener("popstate", function(){ location.reload(); }); }
 (function(){ var d=document.querySelector(".instel"); if(!d) return;          // instellingenmenu: sluit bij een klik ernaast of Esc
  document.addEventListener("click",function(e){ if(d.open && !d.contains(e.target)) d.open=false; });
  document.addEventListener("keydown",function(e){ if(e.key==="Escape") d.open=false; }); })();
 var notesChk=document.getElementById("showNotes");          // "Toon noten": aan = noten (standaard, Marco 9 dec.), uit = tekst
 function setView(v){ document.body.classList.remove("v-noten","v-klem","v-tekst");
   document.body.classList.add("v-"+v); if(notesChk) notesChk.checked=(v==="noten"); }
 var v0="noten"; try{ if(localStorage.getItem("bg_noten2")==="0") v0="tekst"; }catch(e){}
 setView(v0);
 if(notesChk) notesChk.addEventListener("change", function(){ setView(notesChk.checked ? "noten" : "tekst");
   save("bg_noten2", notesChk.checked ? "1" : "0"); });
 els.forEach(function(node, ix){ node.addEventListener("click", function(){   // click a word to jump
   var k=elToSeq[ix]; if(k===undefined) return; curIdx=k;
   if(playing){ playFrom(k); } else { litNow(ix); label(); } }); });
 if(window.__bgAutoGo){ window.__bgAutoGo=false; setTimeout(autoStart,400); }
})();"""


# Past de rij vorige/beginpagina/volgende niet (lange namen, zoals bij de odes), dan komt de
# beginpagina-link een regel hoger en staan de knoppen eronder.
PNAV_JS = "<script>(function(){function f(){document.querySelectorAll('.pnav').forEach(function(n){n.classList.remove('stack');if(n.scrollWidth>n.clientWidth+1)n.classList.add('stack');});}f();addEventListener('resize',f);})();</script>"


def nav_html(nav):
    """nav = {"prev": (href, label) | None, "next": ..., "home": (href, label) | None}
    -> a bar with the previous / next song by name."""
    if not nav:
        return ""
    def link(key, cls, fmt, aria=None):
        it = nav.get(key)
        if not it:
            return f'<span class="{cls}"></span>'
        if aria:   # vorige/volgende: alleen een pijl (Marco 8 dec.), de naam in title/aria-label
            return (f'<a class="{cls}" href="{esc(it[0])}" title="{esc(it[1])}" '
                    f'aria-label="{aria}: {esc(it[1])}">{fmt}</a>')
        return f'<a class="{cls}" href="{esc(it[0])}">{fmt % esc(it[1])}</a>'
    return ('<nav class="pnav">' + link("prev", "prev", "‹", "Vorige") + link("home", "home", "%s")
            + link("next", "next", "›", "Volgende") + '</nav>')


def keuze_html(k):
    """k = {"key": "psalm1", "items": [(file, label, current)]}: de keuzeknop bovenaan
    (Marco 8 dec.): elke keuze is een eigen pagina; de keuze wordt onthouden (bg_keuze_<key>)."""
    links = "".join(
        f'<a href="{esc(f)}" data-f="{esc(f)}"' + (' class="on" aria-current="page"' if cur else "")
        + f'>{esc(lab)}</a>' for f, lab, cur in k["items"])
    js = ("<script>(function(){var g=document.querySelector('.keuze');if(!g)return;"
          "g.querySelectorAll('a').forEach(function(a){a.addEventListener('click',function(){"
          "try{localStorage.setItem('bg_keuze_'+g.getAttribute('data-key'),a.getAttribute('data-f'));}catch(e){}});});})();</script>")
    return f'<nav class="keuze" data-key="{esc(k["key"])}" aria-label="Kies de melodie">{links}</nav>{js}'


def keuze_head(k):
    """De keuzeknop is verborgen voor gewone bezoekers (Marco 8 dec.): ?keuze=aan zet hem aan
    (onthouden in bg_keuze_aan, op alle pagina's), ?keuze=uit weer uit. Alleen als hij aanstaat
    gaat de standaardpagina meteen naar de eerder gekozen variant."""
    if not k:
        return ""
    files = [f for f, _, _ in k["items"][1:]] if k["items"][0][2] else []
    return ("<script>(function(){try{var q=/[?&]keuze=(aan|uit)/.exec(location.search);"
            "if(q)localStorage.setItem('bg_keuze_aan',q[1]==='aan'?'1':'0');"
            "if(localStorage.getItem('bg_keuze_aan')!=='1')return;document.documentElement.classList.add('keuze-aan');"
            "var w=localStorage.getItem(%s);if(w&&%s.indexOf(w)>=0)location.replace(w+location.hash);}catch(e){}})();</script>"
            % (json_dumps("bg_keuze_" + k["key"]), json_dumps(files)))


def pp_plechtig(meta):
    return yes(meta["plechtig"])


def pt_head(pt):
    """Pointering (Marco 13 dec.): standaard de versimpelde, Palmers als optie in het instellingen-
    menu, onthouden in bg_pointering (alle pagina's). Een pagina met de andere vorm springt door."""
    if not pt or not pt.get("ander"):
        return ""
    return ('<meta name="bg-pt" content="%s" data-ander="%s">' % (esc(pt["stijl"]), esc(pt["ander"]))
            + "<script>(function(){try{var w=localStorage.getItem('bg_pointering')||'versimpeld';"
            "if(w!==%s)location.replace(%s+location.search+location.hash);}catch(e){}})();</script>"
            % (json_dumps(pt["stijl"]), json_dumps(pt["ander"])))


def pt_menu(pt):
    if not pt or not pt.get("ander"):
        return ""
    opt = "".join(f'<option value="{v}"{" selected" if v == pt["stijl"] else ""}>{l}</option>'
                  for v, l in (("versimpeld", "Versimpeld"), ("palmer", "Palmer")))
    return ('<label class="trsel">Pointing <select id="ptSel">' + opt + '</select></label>'
            "<script>(function(){var s=document.getElementById('ptSel');if(!s)return;"
            "s.addEventListener('change',function(){try{localStorage.setItem('bg_pointering',s.value);}catch(e){}"
            "location.href=%s+location.hash;});})();</script>" % json_dumps(pt["ander"]))


def json_dumps(x):
    import json
    return json.dumps(x).replace("</", "<\\/")


def opname_js(opname, seq, lay):
    """Eigen zangopname (Marco 26 dec.): opname = (pad van bronnen/opnamen/<naam>.json, URL van de mp3) of None.
    De json heeft 'tekst' (de gezongen letters) en 'tijden' ([begin, eind] in s per lettergreep, null bij een †).
    -> {"src", "t": begintijd per stap van seq, "d": duur}. Past de tekst of de lettergreepverdeling niet meer bij
    de opname, dan None met een melding (de keuze verdwijnt dan van de pagina)."""
    import json
    if not opname:
        return None
    with open(opname[0], encoding="utf-8") as f:
        o = json.load(f)
    tekst = re.sub(r"[\W\d_]", "", "".join(s for disp, _, _ in lay for words in disp for w in words for s, _ in w)).lower()
    n = sum(e[0] >= 0 for e in seq)
    if tekst != o["tekst"] or n != len(o["tijden"]):
        print(f"let op: {opname[0]} past niet meer bij de tekst; opname niet op de pagina gezet")
        return None
    t, eind = [], 0.0
    for e in seq:                                    # adem en †: begint waar de lettergreep ervoor eindigt
        x = o["tijden"][e[0]] if e[0] >= 0 else None
        t.append(x[0] if x else eind)
        eind = x[1] if x else eind
    return {"src": opname[1], "t": t, "d": o["duur"]}


def render_sing_html(meta, verses, out, size, step_pt, mode, verse_gap_em, nav=None):
    """A karaoke version: the chant plays at a steady pace per syllable while each
    syllable lights up; the reciting note sounds continuously over a run.
    nav: previous / next song (see nav_html), shown above and below the psalm."""
    import json
    st = {"mode": mode, "on_line": effective_on_line(meta), "step": step_pt / size,
          "gap_a": -0.04, "gap_b": 0.02,
          "wit": (meta["toon"] or "").strip().endswith("-nk")}   # '=' as an open note (proef '-nk')
    u = st["step"]
    up = down = 0.0
    if NOTATIE_LIJN and mode != "numbers":
        st["lijn"], st["on_line"] = True, True          # the line IS the reciting note
        for nm in all_neumes(meta, verses):
            _, bb = neume_geometry(nm, True, True)
            up, down = max(up, bb[3] * u), max(down, -bb[1] * u)
        down = max(down, SHORT * u)
        st["L"] = 0.02 + down                          # text top -> line, in em: the same for every line
        L_all = st["L"]
        lh = 1.5                                        # plain recitation: ordinary leading
        lp = st["L"] + up + 0.1
        rb = 2 * SHORT * u * 0.45                     # the long note: a bit thinner than a note head
    for nm in all_neumes(meta, verses) if not st.get("lijn") else []:
        if mode == "numbers":
            ext = 0.55
            up, down = (up, max(down, ext)) if min(nm) < 0 else (max(up, ext), down)
            continue
        _, bb = neume_geometry(nm, st["on_line"])
        if min(nm) < 0:
            down = max(down, st["gap_b"] - bb[1] * u)
        else:
            up = max(up, st["gap_a"] + bb[3] * u)
    if not st.get("lijn"):
        lh = max(1.3, 1 + up + down + 0.08)
    css = (CSS.replace("__ACCENT__", ACCENT_HEX).replace("__NOTE__", NOTE_HEX)
           .replace("__LH__", f"{lh:.3f}").replace("__VGAP__", f"{verse_gap_em:g}") + SING_CSS)
    if st.get("lijn"):
        css += (LIJN_CSS.replace("__LP__", f"{lp:.3f}").replace("__LW__", f"{LINE_W_LIJN * u:.4f}").replace("__LW2__", f"{LINE_W_LIJN * u / 2:.4f}")
                .replace("__RB2__", f"{rb / 2:.3f}").replace("__RB__", f"{rb:.3f}")
                .replace("__LH__", f"{lh:.3f}"))

    kind = f"{meta['label']} {meta['chapter']}".strip().upper()
    top = []
    if kind:
        top.append(f'<p class="kind">{esc(kind)}</p>')
    head = heading_text(meta, verses)
    if head and meta["label"] != "Psalm":                # psalmen: geen ondertitel (keuze Marco 6 dec.)
        top.append(f'<p class="heading">{esc(head)}</p>')
    body = ['<header class="top">' + "".join(top) + '</header>']
    keuze = (nav or {}).get("keuze")
    pt = (nav or {}).get("pt")
    if keuze:                                            # keuzeknop: toon (Palmer / eigen keuze) of psalmgewijs / plechtig
        body.append(keuze_html(keuze))                   # verborgen, behalve met ?keuze=aan (Marco 8 dec.)
    if meta["subtitle"]:
        body.append(f'<p class="tone{" k" if keuze else ""}">{esc(meta["subtitle"])}</p>')
    if pt:                                               # pointering van deze pagina, voor de notenbalk
        meta = dict(meta, pt_stijl=pt["stijl"])
    elif meta["pointering"].strip().lower().startswith("palmer") and not pp_plechtig(meta):
        meta = dict(meta, pt_stijl="versimpeld")
    if meta.get("pt_stijl") == "versimpeld":            # versimpelde pointing: geen vette klemtonen
        body.append('<style>.acc{font-weight:inherit}</style>')
        meta, verses = versimpel_melismen(meta, verses)  # geen herhaalde noot in een melisme (Marco 20 dec.)
    frag = osmd_fragment(meta, verses, (nav or {}).get("osmd"))
    if frag:
        body.append(frag)
    options, base_m = transpose_options(meta)
    ui = (nav or {}).get("ui", "nl")
    tekst = (nav or {}).get("tekst")                 # tekstkeuze Nederlands | Brenton (Marco 15 dec.)
    tekst_html = ""
    if tekst:
        opt = "".join(f'<option value="{esc(v)}" data-href="{esc(h)}"{" selected" if cur else ""}>{esc(l)}</option>'
                      for v, l, h, cur in tekst)
        tekst_html = ('<label class="trsel">Tekst <select id="txSel">' + opt + '</select></label>'
                      "<script>(function(){var s=document.getElementById('txSel');if(!s)return;"
                      "s.addEventListener('change',function(){var o=s.options[s.selectedIndex];"
                      "try{localStorage.setItem('bg_zingtekst',s.value);}catch(e){}"
                      "location.href=o.getAttribute('data-href')+location.hash;});})();</script>")
    body.append('<div class="sing">'
                '<button id="singBtn" class="playbtn"><svg class="ic" viewBox="0 0 10 10" aria-hidden="true"><path d="M2 1l7 4-7 4z"/></svg>Zing mee</button>'
                '<button id="loopBtn" class="loopbtn" type="button" aria-pressed="false" aria-label="Herhalen" title="Herhalen">'
                '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M17 2l4 4-4 4M3 11V9a3 3 0 0 1 3-3h15M7 22l-4-4 4-4M21 13v2a3 3 0 0 1-3 3H3"/></svg></button>'
                # alle instellingen in een menu achter het tandwiel, alleen de speelknop in beeld (Marco 10 dec.)
                '<details class="instel"><summary aria-label="Instellingen" title="Instellingen">'
                '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M19.4 13a7.7 7.7 0 0 0 0-2l2.1-1.6-2-3.5-2.5 1a7.6 7.6 0 0 0-1.7-1L15 3.3h-4l-.4 2.6a7.6 7.6 0 0 0-1.7 1l-2.5-1-2 3.5L6.6 11a7.7 7.7 0 0 0 0 2l-2.1 1.6 2 3.5 2.5-1a7.6 7.6 0 0 0 1.7 1l.4 2.6h4l.4-2.6a7.6 7.6 0 0 0 1.7-1l2.5 1 2-3.5zM13 15.5a3.5 3.5 0 1 1 0-7 3.5 3.5 0 0 1 0 7z" transform="translate(-1 0)"/></svg>'
                '</summary><div class="instel-in">'
                f'<label class="trsel">Toonhoogte <select id="trSel">{options}</select></label>'
                '<label class="trsel instr">Klank <select id="instrSel">'
                '<option value="ney">Ney (fluit)</option><option value="lier">Lier</option><option value="orgel">Orgel (zacht)</option><option value="piano">Piano</option>'
                '<option value="koor">Koor (aah)</option>'
                '<option value="kanun">Kanun</option><option value="oud">Oud</option></select></label>'
                '<label class="tempo">Tempo '
                '<input id="tempo" type="range" min="1" max="7" step="1" value="4" list="tempoticks">'
                '<datalist id="tempoticks">'
                + "".join(f'<option value="{i}"></option>' for i in range(1, 8))
                + '</datalist>'
                '<output id="tempoVal">4 / 7</output></label>'
                + tekst_html + pt_menu(pt) +
                '<label class="toggle"><input id="showNotes" type="checkbox" role="switch" checked>'   # standaard aan (Marco 9 dec.; was uit)
                '<span class="sw" aria-hidden="true"></span>Toon noten</label>'
                '<label class="toggle"><input id="autoplay" type="checkbox" role="switch">'
                '<span class="sw" aria-hidden="true"></span>Autoplay: volgend gezang</label>'
                '<div class="instel-thema"><span>Weergave</span>' + THEMA_KNOP + '</div>'
                '</div></details></div>')
    if nav and nav.get("read"):                          # in de tekst, zoals "Zing mee" in de Voorleesbijbel
        lab = nav["read"][2] if len(nav["read"]) > 2 else "Lees in de Bijbel"
        body.append(f'<p class="readlink"><a href="{esc(nav["read"][0])}">{esc(lab)}</a></p>')
    if meta["psalmtitle"]:                               # het bijbelse opschrift in de tekst, rood en klein
        body.append(f'<p class="psalmtitle intext">{esc(meta["psalmtitle"])}</p>')
    for rb in meta.get("lead_rubrics", []):
        body.append(rubriek_html(rb, " lead"))
    seq = []
    ctr = [0]
    lay = song_layout(meta, verses, raw=True)          # raw: keep tenor-pitch cadence notes
    rollen = song_layout.rollen
    for vi_, (v, (disp, levels, joined)) in enumerate(zip(verses, lay)):
        halves = []
        for k, words in enumerate(disp):
            st["rol"] = rollen[vi_][k] if meta.get("ending") else None
            cls = "half" + (f" ind{levels[k]}" if levels[k] else "")
            num = f'<span class="vnum">{v["number"]}</span>' if (k == 0 and v["number"]) else ""
            sty = ""
            if st.get("lijn"):                     # per line: the line sits just above its own notes
                hu = hd = SHORT * u
                for w in words:
                    for _s, rn in w:
                        if rn:
                            _, bb = neume_geometry(list(rn), True)
                            hu, hd = max(hu, bb[3] * u), max(hd, -bb[1] * u)
                st["L"] = L_all                    # same height above the text in every line
                room = st["L"] + hu + 0.15
                sty = f' style="--L:{st["L"]:.3f}em;--LH:{1 + room:.3f};--PT:{room / 2:.3f}em"'
            first_clef = st.get("lijn") and not st.get("clef_done")
            html, entries = html_line_sing(words, st, meta, ctr)
            if first_clef and st.get("clef_done"):
                cls += " hasclef"
            if st.get("lijn") and st.get("has_mel"):
                cls += " mh"                       # a line with melody: room for its notes
            seq.extend(entries)
            adem = 2.2                             # a breath at the end of each line
            if TEKST_TAAL != "en":                 # Nederlands: zoals Marco zingt (zangtempo_nl)
                adem = tel_nl(ADEM_NL_KRUIS if entries and entries[-1][1] is None else ADEM_NL[st["rol"] or "med"])
            seq.append([-1, None, adem])
            halves.append(f'<span class="{cls}"{sty}>{num}{html}</span>')
        vcls = "verse" + (" join" if joined else " glo" if v.get("alternate") else "")
        body.append(f'<div class="{vcls}">{"".join(halves)}</div>')
        for rb in v.get("rubrics", []):
            body.append(rubriek_html(rb))
    opn = opname_js((nav or {}).get("opname"), seq, lay)
    if opn:                                              # twee knoppen: Instrument | Zang (Marco 26 dec.)
        ic = '<svg class="ic" viewBox="0 0 10 10" aria-hidden="true"><path d="M2 1l7 4-7 4z"/></svg>'
        body = [b.replace(ic + "Zing mee</button>", ic + 'Instrument</button><button id="zangBtn" class="playbtn">'
                          + ic + "Zang</button>") for b in body]
    script = INSTR_JS + SING_JS % (json.dumps(seq), base_m, json.dumps(opn))
    title = f"{meta['label']} {meta['chapter']}".strip() + (" — Septuagint Bible" if ui == "en" else " — Septuaginta Bijbel")
    rec = ' data-rec="fade"' if st.get("lijn") else ""   # recitatie zonder lijn: variant (fade/stip/stiplicht/vaag)
    tk = (nav or {}).get("taalknop", "")
    doc = (f'<!DOCTYPE html>\n<html lang="{ui}"{rec}><head><meta charset="utf-8">'
           f'<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
           f'<title>{esc(title)}</title>{THEMA_HEAD}{keuze_head(keuze)}{pt_head(pt)}<style>{css}{THEMA_CSS}</style></head>'
           f'<body>{tk}<main class="psalm"{" lang=" + chr(34) + "en" + chr(34) if TEKST_TAAL == "en" and ui != "en" else ""}>\n'
           + nav_html(nav) + "\n".join(body) + nav_html(nav) + PNAV_JS
           + site_footer(thema=False, taal=ui, bron=(nav or {}).get("bron"))
           + (LIJN_JS.replace("__LW__", f"{LINE_W_LIJN * u:.4f}") if st.get("lijn") else "")
           + f'\n</main><script>{script}</script></body></html>\n')
    if ui == "en":
        doc = vertaal_en(doc)
    with open(out, "w", encoding="utf-8") as f:
        f.write(doc)


# De bediening van de meezing-pagina in het Engels (Engelse site, 15 dec.): vaste teksten vervangen.
UI_EN = [
    ('"Zing mee"', '"Sing along"'), ('"Pauze"', '"Pause"'), ('"Verder"', '"Resume"'), ('"Volgende: "', '"Next: "'),
    ('</svg>Zing mee</button>', '</svg>Sing along</button>'),
    ('aria-label="Herhalen" title="Herhalen"', 'aria-label="Repeat" title="Repeat"'),
    ('aria-label="Instellingen" title="Instellingen"', 'aria-label="Settings" title="Settings"'),
    ('<label class="trsel">Toonhoogte <', '<label class="trsel">Pitch <'),
    ('<label class="trsel instr">Klank <', '<label class="trsel instr">Sound <'),
    ('>Ney (fluit)<', '>Ney (flute)<'), ('>Lier<', '>Lyre<'), ('>Orgel (zacht)<', '>Organ (soft)<'), ('>Koor (aah)<', '>Choir (aah)<'),
    ('"Orgel (zacht)"', '"Organ (soft)"'), ('"Koor (aah)"', '"Choir (aah)"'), ('["lier","Lier"]', '["lier","Lyre"]'),
    ('"Ney (fluit)"', '"Ney (flute)"'),
    ('<label class="trsel">Tekst <', '<label class="trsel">Text <'),
    ('</span>Toon noten</label>', '</span>Show notes</label>'),
    ('</span>Autoplay: volgend gezang</label>', '</span>Autoplay: next chant</label>'),
    ('<div class="instel-thema"><span>Weergave</span>', '<div class="instel-thema"><span>Display</span>'),
    ('aria-label="Vorige: ', 'aria-label="Previous: '), ('aria-label="Volgende: ', 'aria-label="Next: '),
]


def vertaal_en(doc):
    for a, b in UI_EN:
        doc = doc.replace(a, b)
    doc = doc.replace(THEMA_KNOP, THEMA_KNOP_EN)
    return re.sub(r'(<p class="tone[^"]*">)Toon ', r'\1Tone ', doc)


def render_html(meta, verses, out, size, step_pt, mode, verse_gap_em):
    st = {"mode": mode, "on_line": effective_on_line(meta), "step": step_pt / size,
          "gap_a": -0.04, "gap_b": 0.02}
    # one line height for the whole page: room for the highest / deepest note
    u = st["step"]
    up = down = 0.0
    for nm in all_neumes(meta, verses):
        if mode == "numbers":
            ext = 0.55
            up, down = (up, max(down, ext)) if min(nm) < 0 else (max(up, ext), down)
            continue
        _, bb = neume_geometry(nm, st["on_line"])
        if min(nm) < 0:
            down = max(down, st["gap_b"] - bb[1] * u)
        else:
            up = max(up, st["gap_a"] + bb[3] * u)
    # room for a deep note on one line and a high note on the next; tight line buffer
    lh = max(1.3, 1 + up + down + 0.08)
    css = (CSS.replace("__ACCENT__", ACCENT_HEX).replace("__NOTE__", NOTE_HEX)
           .replace("__LH__", f"{lh:.3f}").replace("__VGAP__", f"{verse_gap_em:g}"))

    kind = f"{meta['label']} {meta['chapter']}".strip().upper()
    top = []
    if kind:
        top.append(f'<p class="kind">{esc(kind)}</p>')
    head = heading_text(meta, verses)
    if head:
        top.append(f'<p class="heading">{esc(head)}</p>')
    body = ['<header class="top">' + "".join(top) + '</header>']
    if meta["psalmtitle"]:
        body.append(f'<p class="psalmtitle">{esc(meta["psalmtitle"])}</p>')
    if meta["subtitle"]:                                   # e.g. "Toon VIII.5" -> above the staff
        body.append(f'<p class="tone">{esc(meta["subtitle"])}</p>')
    frag = osmd_fragment(meta, verses)                    # engraved via showscore/OSMD
    if frag:
        body.append(frag)
    else:
        secs = tone_formula(meta, verses)                 # fallback: native vector staff
        if secs:
            body.append(f'<div class="music">{music_svg([secs])}</div>')
    body.append(audio_player(meta, verses))               # play the formula (gentle organ)
    for v, (disp, levels, joined) in zip(verses, song_layout(meta, verses)):
        halves = []
        for k, words in enumerate(disp):
            cls = "half" + (f" ind{levels[k]}" if levels[k] else "")
            num = f'<span class="vnum">{v["number"]}</span>' if (k == 0 and v["number"]) else ""
            halves.append(f'<span class="{cls}">{num}{html_line(words, st)}</span>')
        vcls = "verse" + (" join" if joined else " glo" if v.get("alternate") else "")
        body.append(f'<div class="{vcls}">{"".join(halves)}</div>')
        for rb in v.get("rubrics", []):
            body.append(rubriek_html(rb))
    title = f"Psalm {meta['chapter']}".strip()
    doc = (f'<!DOCTYPE html>\n<html lang="nl"><head><meta charset="utf-8">'
           f'<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
           f'<title>{esc(title)}</title><style>{css}</style></head>'
           f'<body><main class="psalm">\n' + "\n".join(body) + '\n</main></body></html>\n')
    with open(out, "w", encoding="utf-8") as f:
        f.write(doc)


# ============================================================================
def main():
    ap = argparse.ArgumentParser(description="Compact psalm-tone pointing -> PDF + HTML")
    ap.add_argument("input")
    ap.add_argument("-o", "--output", help="output base name (without extension)")
    ap.add_argument("--only", choices=["pdf", "html"], help="make only one format")
    ap.add_argument("--style", choices=["neumes", "numbers"], default="neumes")
    ap.add_argument("--size", type=float, default=11, help="PDF text size in pt (11)")
    ap.add_argument("--step", type=float, default=2.5,
                    help="pt per pitch step, i.e. note size (2.5)")
    ap.add_argument("--spacing", type=float, default=1.1,
                    help="PDF: extra space added to the line distance, in pt (1.1)")
    ap.add_argument("--versegap", type=float, default=0.8,
                    help="extra space between verses, in lines")
    ap.add_argument("--paper", choices=["a4", "a5"], default="a4")
    ap.add_argument("--font", help="PDF: path to a .ttf font")
    a = ap.parse_args()
    base = a.output or os.path.splitext(a.input)[0]
    try:
        meta, verses = parse_file(a.input)
        if a.only != "html":
            render_pdf(meta, verses, base + ".pdf", a.size, a.step, a.style,
                       A4 if a.paper == "a4" else A5, a.font, a.spacing,
                       a.versegap * a.size * 1.2)
            print("written", base + ".pdf")
        if a.only != "pdf":
            render_html(meta, verses, base + ".html", a.size, a.step, a.style, a.versegap)
            print("written", base + ".html")
            render_sing_html(meta, verses, base + "_sing.html", a.size, a.step, a.style, a.versegap)
            print("written", base + "_sing.html")
    except ValueError as e:
        sys.exit(f"Error: {e}")


if __name__ == "__main__":
    main()
