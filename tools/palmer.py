#!/usr/bin/env python3
"""Pointeer een bron volgens Palmers regels (zie POINTERING.md).

    python3 tools/palmer.py bronnen/psalm16.txt ...      # herschrijft de bestanden
    python3 tools/palmer.py --toon bronnen/psalm12.txt   # alleen tonen (oud -> nieuw)

Werkwijze per gemarkeerde halfregel (welke regels een formule krijgen blijft gelijk):
  1. lettergrepen (pyphen, nl_NL) en klemtoon per woord (`klemtoon()`, met de
     uitzonderingen in tools/klemtoon.txt: hoofdletters = beklemtoonde lettergreep);
  2. het accent van de formule ('^' in modi.txt) op de laatste klemtoon van de
     halfregel (bij twee accenten: de laatste twee); woordjes als de, het, en, van,
     Hem, U ... dragen geen zinsklemtoon;
  3. voorbereidende noten op de lettergrepen direct vóór het accent; overtollige
     lettergrepen na een accent op Palmers open noot: de toon van de volgende noot,
     bij het tweede accent van toon VII en het slot van toon II op de accenttoon;
     eindigt de halfregel op de klemtoon, dan vallen de noten erna weg (afgebroken vorm);
  4. mediatie van toon I en VI en slot IV.7 / IV.9 hebben geen vast accent: de noten op
     de laatste lettergrepen.
De bron krijgt 'pointering: palmer' in de kop; '/' splitst de woorden van de intonatie.
"""
import os, re, sys, unicodedata
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import psalmpoint as pp
import pyphen
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

DIC = pyphen.Pyphen(lang="nl_NL", left=1, right=1)
ZWAK = set("""de het een en of van te in op aan voor met tot om uit bij door naar onder over na
tegen zonder als dat die wie wat dan zo ook nog al er is zijn was waren wordt
worden werd werden zal zullen zou zouden heeft hebben had hadden heb ben bent kan kunnen mag
moet wil hij zij ze wij we jij je u gij ik mij me hem haar hen hun ons onze zich mijn uw zijn
want maar dus toch nu doch opdat zodat omdat wanneer waar hoe welke wiens wier deze dit elk ieder
alle tot binnen uit o noch geen zit""".split())
ONBEKLEMTOOND_VOOR = ("be", "ge", "ver", "ont", "her", "er")
KLINKERS = "aeiouyáéíóúýäëïöüÿàèìòù"


def lexicon():
    lex = {}
    p = os.path.join(ROOT, "tools", "klemtoon.txt")
    if os.path.exists(p):
        for line in open(p, encoding="utf-8"):
            line = line.split("#", 1)[0].strip()
            for w in line.split():
                sy = w.split("-")
                k = next((i for i, x in enumerate(sy) if x.isupper() and len(x) > 0), 0)
                lex["".join(sy).lower()] = ([x.lower() for x in sy], k)
    return lex


LEX = lexicon()


def kern(tok):
    """'“Mijn,' -> ('“', 'Mijn', ',')"""
    m = re.match(r"^(\W*)(.*?)(\W*)$", tok, re.S)
    return m.group(1), m.group(2), m.group(3)


# Taal van de bron (15 dec.): "nl" (de eigen vertaling) of "en" (Brentons psalmen, tools/engels.py)
TAAL = "nl"
HEEL_ZWAK_EN = set("the a an and or nor of to in on at by with from into unto upon for as o".split())   # o: Marco 29 dec.
# Engels (Marco 19 dec., Song of Love): bij formules van meer dan twee noten begint het slot te vaak een heel
# woord te vroeg ('it |shall vanish away', 'they |shall tremble in it'). Een zwak woord (lidwoord, voorzetsel,
# voornaamwoord, hulpwerkwoord) onder de eerste noot kost daar 2,8: een klemtoon met een noot erbij (1,2) of
# weg (2,6) gaat voor. Het Nederlands houdt 1,5 (Marco 18 dec. avond).
KOST_ZWAK_EN = 1.5
# Marco 19 dec. (middag, Ps 138): te veel inkortingen; noten weglaten (zeker twee, een slotmelisme) alleen als niets
# anders bij een klemtoon past: liever één of twee noten erbij, ook met een zwak woord onder de eerste noot.
# Daarom een zwak woord weer 1,5 (zoals het Nederlands) en een noot weg bij formules > 2 noten 4,0, melisme weg 5,0.
KOST_WEG_EN = 4.0
KOST_MELISME_WEG_EN = 5.0


def zet_taal(t):
    global TAAL
    TAAL = t


def lettergrepen(core):
    if not core:
        return []
    if TAAL == "en":
        import engels
        return engels.lettergrepen(core)
    if pp.is_grieks(core) and unicodedata.normalize("NFC", core).lower() not in LEX:
        return pp.grieks(core)
    key = unicodedata.normalize("NFC", core).lower()
    if key in LEX:
        sy, _ = LEX[key]
        out, i = [], 0
        for x in sy:                                   # keep the original spelling
            out.append(core[i:i + len(x)])
            i += len(x)
        return out
    parts = DIC.inserted(core, hyphen="\x00").split("\x00")
    parts = [p for p in parts if p]
    # a split without a vowel on one side is not a syllable (pyphen with left/right=1)
    out = []
    for p in parts:
        if out and not any(c in KLINKERS for c in unicodedata.normalize("NFD", p).lower()):
            out[-1] += p
        elif out and not any(c in KLINKERS for c in unicodedata.normalize("NFD", out[-1]).lower()):
            out[-1] += p
        else:
            out.append(p)
    fixed = []                                         # pyphen keeps 'over', 'open' whole
    for p in out:
        if p.lower() in ("over", "open", "ogen", "oren", "edel", "exo", "eten"):
            fixed += [p[:1], p[1:]]
        else:
            fixed.append(p)
    return fixed


def klemtoon(core, sy):
    """Index of the stressed syllable of a word, or None for a weak word."""
    if TAAL == "en":
        import engels
        return engels.klemtoon(core, sy)
    low = unicodedata.normalize("NFC", core).lower()
    if low in LEX:
        return LEX[low][1]
    for i, x in enumerate(sy):                         # the translation marks stress: Iakób
        if "́" in unicodedata.normalize("NFD", x) and not low.startswith(("á", "é")) or \
                any(c in "áéíóúý" for c in x.lower()):
            return i
    if low in ZWAK:
        return None
    if len(sy) == 1:
        return 0
    for i in range(len(sy) - 1, 0, -1):                # -eren verbs: ge-fun-DEERD, re-GEER-de,
        x = sy[i].lower()                              # pro-fe-TEER-de, on-ge-VEER (Marco 9 dec.);
        if re.fullmatch(r"[^aeiouy]*eer[dt]?", x) and \
                all(y.lower() in ("de", "den", "der", "s") for y in sy[i + 1:]) and \
                not low.startswith(("om", "aan", "op", "uit", "af", "toe", "weg", "mee", "neer")):
            return i                                   # not separable verbs: OM-ge-keerd
    if low.startswith("aller"):
        return 2 if len(sy) > 2 else 0
    k = 1 if sy[0].lower() in ONBEKLEMTOOND_VOOR else 0   # one prefix: be-GE-ren, ver-GE-ten
    if sy[0].lower() == "te" and len(sy) > 2:          # te-RUG-, te-ZA-men
        k = 1
    if low.endswith(("teit", "ij", "ie")) and not low.endswith(("lijk", "rij")) and len(sy) > 1 \
            and sy[-1].lower() in ("teit", "ij", "pij", "nij", "rij", "lij", "die", "rie"):
        return len(sy) - 1
    if len(sy) >= 2 and sy[-1].lower() in ("in", "rin", "vin", "gin", "din") and low.endswith("in"):
        return len(sy) - 1
    return k


def formule(s):
    notes = pp.INTRO_TOK.findall(s) if s else []
    acc = [i for i, t in enumerate(notes) if t.startswith("^")]
    return len(notes), acc


# Limits (Marco, 6 Dec. 2026): an accent on a weak monosyllable is fine; more than one
# extra syllable on one note should be rare, more than two very exceptional. Every
# placement of the accents is scored and the cheapest is taken.
KOST_ACCENT = {"klem": 0.0, "zwak": 0.7, "neven": 1.5, "eind": 2.5, "midden": 3.0, "voorvoegsel": 5.0}
KOST_OVERTOLLIG = {0: 0.0, 1: 1.0, 2: 3.5}             # extra syllables on one note


def kost_overtollig(r):
    return KOST_OVERTOLLIG.get(r, 3.5 + 10 * (r - 2))


# Regel B (voorstel 8 dec. 2026, POINTERING.md § 10): bij twee accenten (III, V, VII) komt het
# eerste accent alleen op een echte klemtoon; een woordje of achtervoegsel kost daar veel meer.
# Extra lettergrepen TUSSEN de accenten op een noot die de reciteertoon zelf is (toon III), klinken
# als recitatie: bijna gratis.
KOST_EERSTE = {"klem": 0.0, "zwak": 2.5, "neven": 1.5, "eind": 3.5, "midden": 4.0, "voorvoegsel": 6.0}
KOST_TWEEDE_ZWAK = 3.0                                 # ... and a little more for the second one
KOST_OP_TENOR = 0.3                                    # per extra syllable on the reciting note
REGEL_B = False                                        # on only while pointing an '-nl' mode


def _zet(L, n, acc, pos, open_op_accent):
    """Marks for accents at fixed positions pos {formula index: syllable}; also returns
    (extra syllables per note, skipped notes, dropped final notes)."""
    marks, extra = {}, []
    a1, s1 = acc[0], pos[acc[0]]
    have = min(a1, s1)                                 # preparatory notes
    skip = a1 - have
    for i in range(s1 - have, s1 + 1):
        marks[i] = "|"
    if skip:
        marks[s1 - have] = "||" * skip
    if len(acc) == 2:                                  # between the two accents
        a2, s2 = acc[1], pos[acc[1]]
        k_mid, g = a2 - a1 - 1, s2 - s1 - 1
        i = s1 + 1
        if g >= k_mid:
            r = g - k_mid
            if k_mid == 0:                             # adjacent accents ('-nl' forms): Palmer's
                for _ in range(r):                     # open note = the next note's pitch (°)
                    marks[i] = "°"; i += 1
                # the first such syllable takes the place of Palmer's passing note (C in
                # ^DC^BC), so it is free; two stresses side by side cost a little
                extra.append((r - 1 if r else -1, (a2, 0), True))
            else:
                marks[i] = "|"; i += 1
                for _ in range(r):
                    marks[i] = "="; i += 1
                for _ in range(k_mid - 1):
                    marks[i] = "|"; i += 1
                extra.append((r, (a1 + 1, -1), True))
            marks[s2] = "|"
        else:
            drop = k_mid - g
            skip += drop
            for j in range(g):
                marks[i] = ("||" * drop) if j == 0 else "|"
                i += 1
            marks[s2] = "|" if g else "||" * drop
    a_last, s_l = acc[-1], pos[acc[-1]]                # after the last accent
    n_after, m = n - 1 - a_last, L - 1 - s_l
    i, dropped = s_l + 1, 0
    if m <= 0 or n_after <= 0:
        for _ in range(max(0, m)):                     # no notes left: stay on the accent
            marks[i] = "="; i += 1
        extra.append((max(0, m), (a_last, -1), False))
        dropped = n_after
    elif m <= n_after:
        for _ in range(m):
            marks[i] = "|"; i += 1
        dropped = n_after - m
    else:
        r = m - n_after
        if open_op_accent:
            for _ in range(r):
                marks[i] = "="; i += 1
            for _ in range(n_after):
                marks[i] = "|"; i += 1
        else:
            for _ in range(n_after):
                marks[i] = "|"; i += 1
            for _ in range(r):
                marks[i] = "="; i += 1
        extra.append((r, (a_last if open_op_accent else n - 1, -1), False))
    return marks, extra, skip, dropped


def vast_begin(L, n, f):
    """Formula from syllable f on (start set by hand), one note per syllable; too few
    syllables: the final notes drop out; too many: the extra ones stay on the last note."""
    marks = {}
    for k, i in enumerate(range(f, L)):
        marks[i] = "|" if k < n else "="
    return marks


# Versimpelde pointering (Marco 13 dec. 2026, POINTERING.md § 14), de standaard: de formule loopt
# één noot per lettergreep door; niets weglaten of herhalen in het midden. Bij voorkeur eindigt de
# formule precies op de laatste lettergreep. Valt een accent dan slecht, dan mag de formule hooguit
# twee lettergrepen eerder beginnen (de laatste noot wordt herhaald; voorkeur) of één later (de
# laatste noot valt weg). STIJL = "palmer" geeft Palmers eigen plaatsing (de andere optie).
STIJL = "versimpeld"
# Marco 13 dec. (avond): alleen de EERSTE noot van de formule telt als accent (ook bij formules
# zonder '^'); volgorde van voorkeur: precies passend, één noot erbij (laatste noot herhaald), één
# noot weg (de laatste), twee noten erbij. Liever een noot weg dan het accent op een lidwoord:
# 'de |Heer', niet '|de |Heer'. Maar (feedback 18.22): niet herhalen is belangrijker dan de perfecte
# klemtoon: '|Er |is |geen |God', '|geen |vre|ze |was'; en de formule begint niet vóór een leesteken
# ('ge|zegd: Er is geen God' niet).
KOST_VERSIMPELD = {0: 0.0, -1: 1.2, 1: 2.6, -2: 2.0}  # verschuiving t.o.v. precies passend
# Marco 18 dec.: bij formules van meer dan twee noten liever twee noten erbij (laatste noot herhaald)
# dan de laatste noot weglaten (te vaak een verkorte slotformule, o.a. bij Zacharías): -2 (2,0)
# gaat nu vóór +1 (2,6). Bij de korte formules (1-2 noten, 'G... A G') juist vaker één weg: de eerste
# noot mag op de laatste klemtoon als die belangrijker is dan het woord ervoor (KOST_KORT[1] 1,0 -> 0,4).
KOST_EERSTE_NOOT = {"klem": 0.0, "zwak": 0.5, "neven": 1.2, "eind": 3.5, "midden": 3.5,
                    "voorvoegsel": 5.0}
HEEL_ZWAK = set("""de het een en of van te in op aan met tot om uit bij door naar voor na""".split())
KOST_HEEL_ZWAK = 1.5                                    # lidwoord, voorzetsel, voegwoord
# (Marco 18 dec. avond: bij lange formules liever de eerste noot op een onbelangrijk woord dan een
# noot weg of twee erbij: 'zij de zegen |en de eer', '|te gedenken'; wel één noot erbij (1,2) om een
# belangrijk woord te benadrukken: 'Neig Uw |oor tot Mijn gebed'. Korte formules: KOST_HEEL_ZWAK_KORT.)
# (Marco 15 dec., psalm 16: 'Neig Uw oor |tot Mijn gebed', 'wees hen voor |en werp hen neer' missen de
# klemtoon; een echte klemtoon met één noot erbij (1,2) of weg (1,6) gaat nu vóór een lidwoord,
# voorzetsel of voegwoord. Een voornaamwoord (|Mij, |Mijn) blijft 0,5, zoals Marco 13 dec. 21.55 koos.)
KOST_HEEL_ZWAK_KORT = 2.0                               # ... bij een formule van 1-2 noten: 'de |Heer'
# (Marco 13 dec. 21.55: liever de eerste noot op een onbelangrijk woord dan een noot erbij of weg,
# 'tegen |Mij opstellen', 'die |Mijn hoofd opheft'; maar niet op een onbeklemtoonde lettergreep van
# een inhoudswoord: 'aangezicht |van het land', '|geven op Zijn tijd'.)
KOST_KORT_ZWAK = 1.0
KOST_KORT = {1: 0.4, -1: 1.6}                           # formules van één of twee noten (18 dec.: 1 -> 0,4)
KOST_MELISME_WEG = 2.2          # één noot weg als die laatste noot een melisme is: 'sprekende | met Zijn hart'

KOST_LEESTEKEN = 1.5                                    # formule begint vóór een leesteken


KOST_ERBIJ_KLEMTOON = 0.3       # lange formule (> 2 noten), één noot erbij om op een klemtoon te beginnen als de precies passende
                                # lettergreep zwakker is: graag, ook bij een eenlettergrepig woord ('|oor tot Mijn gebed',
                                # 'Zich|zelf heeft vernederd'; Marco 27 dec., vervangt de beperking van 26 dec. tot langere woorden)


KOST_WEG_RECITATIE = 1.0        # één noot weg (het slot inkorten) als de formule anders het liefst op de eerste lettergreep begint
                                # en zo de reciteernoot zou overslaan (Marco 27 dec.: de reciteernoot heeft voorrang)


def begin_versimpeld(soort, n, woord=None, leesteken=None, melisme=False):
    """Kiest de lettergreep waar de formule begint. De lettergrepen van de intonatie zitten niet in soort: ook daarna
    klinkt eerst minstens één keer de reciteernoot (Marco 27 dec.: 'God was |ma|ni|fest' sloeg hem over)."""
    f = _begin_versimpeld(soort, n, woord, leesteken, melisme, False)
    if f == 0 and len(soort) > 1:
        f = _begin_versimpeld(soort, n, woord, leesteken, melisme, True)
    return f


def _begin_versimpeld(soort, n, woord, leesteken, melisme, reciteer):
    """soort per lettergreep; woord = het woord (kleine letters) per lettergreep; leesteken =
    True voor de laatste lettergreep van een woord met een leesteken erachter."""
    L = len(soort)
    exact = L - n
    if TAAL == "en" and n <= 2 and woord:        # Marco 29 dec.: 'O |Lord', niet '|O |Lord' (zoals 'o |Heer')
        soort = ["zwak" if w == "o" else s for s, w in zip(soort, woord)]
    if exact < 0:                                # te kort: na één gereciteerde lettergreep, de laatste noten vallen weg
        return 1 if reciteer else 0
    best = None
    for d in (0, -1, 1, -2):
        f = exact + d
        if f < 0 or f >= L or (reciteer and f == 0):
            continue
        c = KOST_MELISME_WEG if d == 1 and melisme else KOST_VERSIMPELD[d]
        if TAAL == "en" and d == 1 and n > 2:
            c = KOST_MELISME_WEG_EN if melisme else KOST_WEG_EN
        if n <= 2 and d in (1, -1):              # korte formule (Marco 18.38): liever één weg dan één
            c = min(c, KOST_KORT[d])             # erbij: 'verstandig |maakt', niet 'ver|standig maakt'
            if d == 1 and soort[f] != "klem":    # 18 dec.: alleen goedkoop als de laatste klemtoon zo
                c = max(c, KOST_KORT_ZWAK)       # de eerste noot krijgt ('aan Zijn |volk')
        if reciteer and d == 1:
            c = min(c, KOST_WEG_RECITATIE)
        if soort[f] == "zwak" and TAAL == "en" and n > 2:
            c += KOST_ZWAK_EN
        elif soort[f] == "zwak" and woord and woord[f] in (HEEL_ZWAK_EN if TAAL == "en" else HEEL_ZWAK):
            c += KOST_HEEL_ZWAK if n > 2 else KOST_HEEL_ZWAK_KORT
        else:
            c += KOST_EERSTE_NOOT[soort[f]]
        if d == -1 and n > 2 and soort[f] == "klem":
            c = KOST_ERBIJ_KLEMTOON
        if d < 0 and leesteken and any(leesteken[i] for i in range(f, exact)):
            c += KOST_LEESTEKEN
        if best is None or c < best[0] - 1e-9:
            best = (c, f)
    return best[1]


def plaats(sylls, soort, n, acc, mech, open_op_accent, neumen=None, vast=None):
    """sylls: syllables of the (last segment of the) half-line; soort[i] = kind of syllable
    i as an accent (see KOST_ACCENT). vast = syllable where the formula must begin (the
    translator's own '|' in tekst/), None = free. Returns {syllable index: separator}."""
    L = len(sylls)
    plaats.pos = None
    marks = {}
    if L == 0 or n == 0:
        return marks
    if mech or not acc:                                # no fixed accent: last n syllables
        if vast is not None:
            return vast_begin(L, n, vast)
        first = max(0, L - n)
        for i in range(first, L):
            marks[i] = "|"
        if n - (L - first):
            marks[first] = "||" * (n - (L - first))
        return marks

    def kost(pos):
        _, extra, skip, dropped = _zet(L, n, acc, pos, open_op_accent)
        c = sum(KOST_ACCENT[soort[s]] for s in pos.values())
        if REGEL_B and len(acc) == 2:
            c += KOST_EERSTE[soort[pos[acc[0]]]] - KOST_ACCENT[soort[pos[acc[0]]]]
            if soort[pos[acc[1]]] == "zwak":
                c += KOST_TWEEDE_ZWAK - KOST_ACCENT["zwak"]
        for r, (ni, k), tussen in extra:
            if r < 0:                                  # adjacent accents, no syllable between
                c += 1.0
                continue
            op_tenor = REGEL_B and tussen and neumen and r and neumen[ni][k] == 0   # between the accents only
            c += KOST_OP_TENOR * r if op_tenor else kost_overtollig(r)
        c += 2.0 * skip
        if dropped:                                    # abrupt form: only on a real accent
            c += 0 if soort[pos[acc[-1]]] == "klem" else 3.0 + 0.3 * dropped
        return c

    if len(acc) == 1:
        opties = [{acc[0]: s} for s in range(L)]
    else:
        opties = [{acc[0]: s1, acc[1]: s2} for s2 in range(1, L) for s1 in range(s2)]
    if vast is not None:                               # begin fixed by hand
        opties = [o for o in opties if min(_zet(L, n, acc, o, open_op_accent)[0]) == vast]
        if not opties:
            plaats.pos = None
            return vast_begin(L, n, vast)
    # ties: the latest placement (closest to Palmer's 'last accent')
    best = min(reversed(opties), key=kost)
    plaats.pos = best
    return _zet(L, n, acc, best, open_op_accent)[0]


def soort(sy, k, j):
    """How well syllable j of a word (stress index k, None = weak word) carries an accent."""
    if k == j:
        return "klem"
    if k is None:
        return "zwak" if len(sy) == 1 or j == 0 else "eind" if j == len(sy) - 1 else "midden"
    if j < k:
        return "voorvoegsel" if j == 0 and TAAL != "en" and sy[0].lower() in ONBEKLEMTOOND_VOOR else "midden"
    if j == k + 2 and j < len(sy) - 1:                 # secondary stress: AF-ge-BRO-ken
        return "neven"
    return "eind" if j == len(sy) - 1 else "midden"


def toon_nl(meta):
    """Is the source in a '-nl' mode (II.1-nl, proef Marco 9 dec.; POINTERING.md § 10)?"""
    name = meta["toon"].split()[-1] if meta["toon"] else ""
    return name.endswith("-nl") and not pp.yes(meta["plechtig"])


def slot_ii1_nl(soorten):
    """Slot II.1-nl (Marco 9 dec., voorbeeld psalm 6): ^E C ^D (bij G: F D E). De E komt op de
    laatste klemtoon, de C erna is verplicht, de laatste D mag wegvallen: 'ge|nade' = na(E) de(C).
    Eindigt de halfregel op een klemtoon, dan krijgt die de laatste D, die ook een accent is, en
    de twee lettergrepen ervoor E en C: '| in Uw toorn', '| verontrust'. Het vet (en '|^') staat
    dan op de klemtoon, niet op de E. None = laat het aan plaats()."""
    L = len(soorten)
    if L < 2:
        return None
    if soorten[-1] == "klem" and L >= 3:
        return {L - 3: "|", L - 2: "|", L - 1: "|^"}
    for s in range(L - 2, max(-1, L - 5), -1):
        if soorten[s] == "klem":
            break
    else:
        s = L - 2
    marks = {s: "|", s + 1: "|"}
    if s + 2 < L:
        marks[s + 2] = "|"
    for i in range(s + 3, L):                          # (rare) more syllables: stay on the D
        marks[i] = "="
    return marks


# Proef '-nk' (Marco 10 dec. 2026, POINTERING.md § 11): de accenten op de stijgende noten
# (psalmpoint.stijgend). Tussen twee accenten valt nooit een noot weg: extra lettergrepen worden
# op de noot na het accent herhaald ('=', wit getekend; zonder noot ertussen: het accent zelf).
# Alleen de noten na het laatste accent mogen vervallen. Herhalen gaat vóór weglaten.
KOST_WEG = 1.5                                         # first dropped final note ...
KOST_WEG_NOOT = 0.5                                    # ... and each one more
KOST_KLEM_LOS = 0.8                                    # a stressed syllable on an unaccented formula note
# a rising note is heard as a stress: a weak word there is worse than with Palmer's accent;
# repeating a note is cheaper (Marco: herhalen gaat makkelijker dan weglaten)
KOST_ACCENT_NK = {"klem": 0.0, "zwak": 1.5, "neven": 1.2, "eind": 2.5, "midden": 3.0, "voorvoegsel": 5.0}
KOST_HERHAAL = {0: 0.0, 1: 0.6, 2: 1.8, 3: 4.0}         # extra syllables on one repeated note
KOST_VOOR_WEG = 4.0                                    # a preparatory note left out (line too short)


def _zet_nk(L, n, acc, pos):
    """Marks for accents acc[i] on syllables pos[i]. -> (marks, extras, skipped, dropped)."""
    marks, extra = {}, []
    a0, s0 = acc[0], pos[0]
    have = min(a0, s0)
    skip = a0 - have
    for i in range(s0 - have, s0 + 1):
        marks[i] = "|"
    if skip:
        marks[s0 - have] = "||" * skip + ("" if have else "")
    on_note = {}                                       # syllable -> formula note index
    for j in range(have):
        on_note[s0 - have + j] = a0 - have + j
    on_note[s0] = a0

    def run(si, a, k, g):                              # k notes after note a on g syllables
        r = g - k
        i = si
        if k == 0:
            for _ in range(r):
                marks[i] = "="; on_note[i] = a; i += 1
        else:
            marks[i] = "|"; on_note[i] = a + 1; i += 1
            for _ in range(r):
                marks[i] = "="; on_note[i] = a + 1; i += 1
            for q in range(k - 1):
                marks[i] = "|"; on_note[i] = a + 2 + q; i += 1
        if r:
            extra.append(r)
    for t in range(len(acc) - 1):
        k, g = acc[t + 1] - acc[t] - 1, pos[t + 1] - pos[t] - 1
        run(pos[t] + 1, acc[t], k, g)
        marks[pos[t + 1]] = "|"
        on_note[pos[t + 1]] = acc[t + 1]
    al, sl = acc[-1], pos[-1]
    k, m = n - 1 - al, L - 1 - sl
    dropped = 0
    if m >= k:
        run(sl + 1, al, k, m)
    else:
        for q in range(m):
            marks[sl + 1 + q] = "|"; on_note[sl + 1 + q] = al + 1 + q
        dropped = k - m
    return marks, extra, skip, dropped, on_note


def plaats_nk(soort, n, acc, vast=None):
    L = len(soort)
    if L == 0 or n == 0:
        return {}
    if vast is not None:
        _plaats_nk.vast = vast
        try:
            best = _plaats_nk(soort, n, acc) if acc else (1e9, None)
            if len(acc) > 1 and acc[-1] == n - 1:
                kort = _plaats_nk(soort, n, acc[:-1], 1)
                if kort[0] < best[0]:
                    best = kort
        finally:
            _plaats_nk.vast = None
        return best[1] if best[0] < 1e9 else vast_begin(L, n, vast)
    if not acc:                                        # no rising note (IV.6): last syllables
        first = max(0, L - n)
        marks = {i: "|" for i in range(first, L)}
        if n - (L - first):
            marks[first] = "||" * (n - (L - first))
        return marks
    best = _plaats_nk(soort, n, acc)
    if len(acc) > 1 and acc[-1] == n - 1:              # the final note may go, even with an accent
        kort = _plaats_nk(soort, n, acc[:-1], 1)       # (Marco 10 dec.: 'recht|vaardigheid'), only that one
        if kort[0] < best[0]:
            best = kort
    return best[1]


def _plaats_nk(soort, n, acc, weg=None):
    """-> (cost, marks) for the accents acc; weg = exactly this many final notes dropped."""
    L = len(soort)
    gaps = [acc[t + 1] - acc[t] - 1 for t in range(len(acc) - 1)]
    opties = []

    def rec(t, prev, cur):
        if t == len(acc):
            opties.append(tuple(cur))
            return
        lo = 0 if t == 0 else prev + gaps[t - 1] + 1
        for s_ in range(lo, L):
            rec(t + 1, s_, cur + [s_])
    rec(0, None, [])

    def kost(pos):
        marks, extra, skip, dropped, on_note = _zet_nk(L, n, acc, pos)
        c = sum(KOST_ACCENT_NK[soort[s_]] for s_ in pos)
        c += sum(KOST_HERHAAL.get(r, 4.0 + 10 * (r - 3)) for r in extra)
        c += KOST_VOOR_WEG * skip
        if weg is not None and dropped != weg:
            return 1e9
        if _plaats_nk.vast is not None and min(marks) != _plaats_nk.vast:
            return 1e9
        if dropped:
            c += KOST_WEG + KOST_WEG_NOOT * (dropped - 1)
            if soort[pos[-1]] != "klem":
                c += 3.0
        accset = set(pos)
        c += KOST_KLEM_LOS * sum(1 for i in on_note if i not in accset and soort[i] == "klem")
        return c
    if not opties:                                     # too few syllables for the accents
        m = plaats(list(range(L)), soort, n, acc[-1:], False, False)
        return 50.0, m
    best = min(reversed(opties), key=kost)
    m = _zet_nk(L, n, acc, best)[0]
    return kost(best), m


_plaats_nk.vast = None
WARN = []


def hand_begin(text):
    """'en aan Zijn wet wijdt Hij Zich |dag en nacht toe' -> (clean text, (word index, char
    offset in that word)). The translator's '|' (tekst/, Marco 12 dec.) = here the formula
    begins: before a word, or inside one ('voor|spoedig'). No '|': (text, None)."""
    if "|" not in text:
        return text, None
    toks = text.split()
    for wi, t in enumerate(toks):
        if "|" in t:
            off = t.index("|")
            toks[wi] = t.replace("|", "")
            return " ".join(toks), (wi, off)
    return text, None


def strip(text):
    return re.sub(r"(?:\|\|)+\^?|\|\^?|=|°|/", "", text)


def pointeer_regel(text, meta, rol, intro_n=0, merge=False, vast=None):
    """Try the whole intonation, then (canticles) one syllable less, then none: the
    mediation keeps all its notes (Palmer p. x, 278)."""
    tries = [intro_n] + ([intro_n - 1] if merge and intro_n > 1 else []) + [0] if intro_n else [0]
    for k in tries:
        out, kort = _pointeer_regel(text, meta, rol, k, vast)
        if k and not pp.FORMSEP.search(out):           # de intonatie liet geen lettergreep voor de formule over
            kort = True
        if not kort:
            return out
    return _pointeer_regel(text, meta, rol, tries[0], vast)[0]


def _pointeer_regel(text, meta, rol, intro_n=0, vast=None):
    """text = source line (marks are removed first). rol = 'med' / 'slot'.
    intro_n = syllables to keep free for the intonation (split with '/')."""
    text = strip(text)
    formula = meta["mediation"] if rol == "med" else meta["ending"]
    formula = formula or meta["ending"] or meta["mediation"]
    n, acc = formule(formula)
    global REGEL_B
    REGEL_B = toon_nl(meta)
    toon = meta["toon"].split()[-1] if meta["toon"] else ""
    toon = toon[:-3] if toon.endswith("-nl") else toon
    fam = toon.split(".")[0]
    mech = (rol == "med" and fam in ("I", "VI")) or (rol == "slot" and toon in ("IV.7", "IV.9"))
    open_op_accent = (fam == "VII" and len(acc) == 2) or (toon == "II.1" and rol == "slot")
    # tokens with segment numbers (pauses * † split segments; the formula goes in the last)
    toks = text.split()
    seg, segs = 0, []
    for t in toks:
        segs.append(seg)
        if t in ("*", "†", "+") or t.endswith(("*", "†")):
            seg += 1
    last = segs[-1] if segs else 0
    if toks and toks[-1] in ("*", "†", "+"):
        last = segs[-1] - 0
    words = []                                         # (tok index, pre, [syll], post, stress idx)
    for ti, t in enumerate(toks):
        if t in ("*", "†", "+"):
            words.append((ti, t, [], "", None))
            continue
        pre, core, post = kern(t)
        sy = lettergrepen(core)
        words.append((ti, pre, sy, post, klemtoon(core, sy) if sy else None))
    allsyl = [(ti, j) for (ti, pre, sy, post, k) in words for j in range(len(sy))]
    intro_syl = set(allsyl[:intro_n])
    flat = [(ti, j, soort(sy, k, j)) for (ti, pre, sy, post, k) in words if segs[ti] == last
            for j in range(len(sy)) if (ti, j) not in intro_syl]
    f = None
    if vast is not None:                               # the translator's own '|': fixed begin
        wi, off = vast
        if wi < len(words) and words[wi][2]:
            ti, pre, sy, post, k = words[wi]
            c = off - len(pre)
            starts = [sum(len(x) for x in sy[:q]) for q in range(len(sy))]
            j = max(q for q in range(len(sy)) if starts[q] <= max(c, 0))
            if starts[j] != max(c, 0):
                WARN.append(f"'|' midden in een lettergreep ({'-'.join(sy)}), genomen: {sy[j]}: {text}")
            f = next((i for i, x in enumerate(flat) if x[:2] == (ti, j)), None)
        if f is None:
            WARN.append(f"'|' niet in het laatste deel van de halfregel, genegeerd: {text}")
    if f is None and STIJL == "versimpeld" and not toon.endswith("-nk"):
        wd = {ti: (core_l, sy, post) for (ti, pre, sy, post, k) in words
              for core_l in [kern(toks[ti])[1].lower()]}
        f = begin_versimpeld([x[2] for x in flat], n, [wd[x[0]][0] for x in flat],
                             [x[1] == len(wd[x[0]][1]) - 1 and any(c in wd[x[0]][2] for c in ",;:.!?“”\"")
                              for x in flat],
                             formula.rstrip().endswith(")"))
    if f is not None and not toon.endswith("-nk"):
        # eigen '|' (Marco 13 dec.): vanaf daar één noot per lettergreep; te kort = de laatste
        # noten vallen weg, te lang = de extra lettergrepen op de laatste noot (POINTERING.md § 12)
        marks = vast_begin(len(flat), n, f)
        plaats.pos = None
    elif toon.endswith("-nk"):
        marks = plaats_nk([x[2] for x in flat], n, sorted(acc), f)
        plaats.pos = None
    else:
        marks = plaats(flat, [x[2] for x in flat], n, acc, mech, open_op_accent,
                       pp.parse_notes(formula, meta["tenor"]), f)
    # '-nl'-vormen (keuze Marco 9 dec.): Palmers noten, het (laatste) accent een noot naar voren,
    # op de hogere noot vóór Palmers dal (II.1 slot ^ECD, III-mediatie ^D^CBC, VII-mediatie ^F^EDE,
    # VII.7 slot ^E^DCD). De noot na het accent (de dalnoot) is verplicht, alleen de laatste mag
    # wegvallen. Eindigt de halfregel op de klemtoon, dan komt de accentnoot op de lettergreep
    # ervoor en de dalnoot op de klemtoon, die dan het accent krijgt ('|^' in de bron).
    if toon_nl(meta) and rol == "slot" and toon == "II.1" and f is None:
        marks = slot_ii1_nl([x[2] for x in flat]) or marks
        plaats.pos = None
    pos = plaats.pos
    if pos and n - 1 - acc[-1] >= 2 and pos[acc[-1]] == len(flat) - 1 and toon_nl(meta):
        k = pos[acc[-1]]
        if k >= 1 and marks.get(k) == "|" and marks.get(k - 1) in (None, "°"):
            marks[k - 1] = "|"
            marks[k] = "|^"
    kort = any(mk.startswith("||") for mk in marks.values())
    sep = {(flat[i][0], flat[i][1]): mk for i, mk in marks.items() if 0 <= i < len(flat)}
    out = []
    for (ti, pre, sy, post, k) in words:
        if not sy:
            out.append(pre)
            continue
        s = ""
        for j, x in enumerate(sy):
            mk = sep.get((ti, j), "")
            if not mk and j > 0 and (ti, j - 1) in intro_syl:
                mk = "/"                               # split off the intonation syllable
            s += (mk + pre if j == 0 else mk) + x
        out.append(s + post)
    return " ".join(out), kort


def herpointeer(path, toon_only=False, vast=None, stijl="versimpeld"):
    """vast = {clean half-line text: (word index, char offset)}: the formula of that half-line
    begins there (the translator's own '|' in tekst/), the rest is pointed as usual."""
    global STIJL
    STIJL = stijl
    vast = vast or {}
    meta, verses = pp.parse_file(path)
    if not (meta["mediation"] or meta["ending"]):
        return []
    lines = open(path, encoding="utf-8").read().split("\n")
    plechtig = pp.yes(meta["plechtig"])
    n_int = len(pp.INTRO_TOK.findall(meta["intonation"])) if meta["intonation"] else 0
    changes = []
    start = None
    first = True
    for v in verses:
        for i, line in enumerate(v["lines"]):
            text, _, ln = line[:3]
            if start is None:
                start = (v, i)
            if i not in v["marked"]:
                continue
            rol = "med" if i in v["med"] else "slot"
            intro_n = 0
            if n_int and ((first and (v, i) == start and rol == "med")
                          or (plechtig and rol == "med" and start == (v, i))):
                intro_n = n_int
            first = False
            start = None
            new = pointeer_regel(text, meta, rol, intro_n, merge=plechtig,
                                 vast=vast.get(" ".join(strip(text).split())))
            if new != text:
                changes.append((v["number"], text, new))
                src = lines[ln - 1]
                if text not in src:
                    raise SystemExit(f"{path}:{ln}: regel niet gevonden")
                lines[ln - 1] = src.replace(text, new, 1)
    if not toon_only:
        out = "\n".join(lines)
        if not re.search(r"^pointering\s*:", out, re.M):
            out = re.sub(r"^(toon\s*:.*)$", r"\1\npointering:    palmer", out, count=1, flags=re.M)
        open(path, "w", encoding="utf-8").write(out)
    return changes


if __name__ == "__main__":
    args = sys.argv[1:]
    toon = "--toon" in args
    for f in [a for a in args if a != "--toon"]:
        ch = herpointeer(f, toon)
        print(f"{f}: {len(ch)} regels gewijzigd")
        if toon:
            for num, a, b in ch:
                print(f"  {num}: {a}\n  {' ' * len(str(num))}  {b}")
