#!/usr/bin/env python3
"""Brentons psalmen (Engels, 1851, publiek domein) als meezing-bronnen: bronnen/en/psalm<N>.txt (N = LXX).

    python3 tools/brenton_psalmen.py            # alle 151, opnieuw gemaakt en gepointeerd

Werkwijze (Marco 15 dec. 2026: "kan gewoon worden gepoint bij de algoritmes die we nu al hebben"):
  - tekst uit bronnen/engels/lxx/psalmen.txt (zelfde versnummers als het Grieks);
  - het opschrift (vers 1, of het begin ervan: "A Psalm of David.", "Alleluia.") wordt `psalmtitle:`;
    "Pause." (Diapsalma) wordt een rubriek `~ Pause`;
  - elk vers in twee halfregels (mediatie en slot), gesplitst bij het leesteken dat het vers het best in tweeën
    deelt (; : . ? ! sterker dan een komma); een lange halfregel krijgt een buiging (†) bij een leesteken;
  - toon: die van de Nederlandse bron als die er is (zonder '-nl'), anders de standaardtoon uit standaardtonen.md;
  - de doxologie Openb. 5:13 (KJV) zoals in de Nederlandse psalmen;
  - pointering met tools/palmer.py (versimpelde pointering), met Engelse lettergrepen en klemtoon (tools/engels.py).
Niet met de hand bewerken: dit script maakt de bestanden opnieuw.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, ROOT)
import engels  # noqa: E402
import palmer  # noqa: E402

SRC = os.path.join(ROOT, "bronnen", "engels", "lxx", "psalmen.txt")
OUT = os.path.join(ROOT, "bronnen", "en")
TITEL = re.compile(r"^(?:(?:For the end|A Psalm|A Song|Song of|A song|A Prayer|A writing|Praise of|The praise|Of David|By David|"
                   r"For David|For Solomon|For Asaph|For the day|When the house|A Psalm for|David's|This Psalm|Alleluia)\b)")
DOXO = ["Rev. 5:13 Blessing, and honour, and glory, and |power,",
        "   be unto him that sitteth upon the |throne,",
        "   and unto the |Lamb",
        "   for ever and ever. |Amen."]


# Psalm 113 (LXX; = MT 114+115, "In exitu Israel"): tonus peregrinus, Marco's eigen onderzoek
# 21-22 dec. 2026 (IX.1 in modi.txt). Marco 22 dec.: live als de standaardtoon van de Engelse
# pagina; de oude toon (VIII.1, de Nederlandse pagina houdt die) blijft als devmodus-keuze.
TOON_OVERRIDE = {113: "IX.1"}
# Extra toon, naast de standaardtoon, als devmodus-keuze (Marco's eigen keuze of een
# proef; zie build.py 'melodieen').
ALTERNATIEF = {113: "VIII.1"}


# Regelverdeling met de hand (zoals cantica.INDELING): (psalm, vers) -> ' / ' = nieuwe halfregel, ' † ' = buiging.
# Marco 26 dec.: de laatste psalmen van het jaar nagelopen (adempauze bij een duidelijk leesteken, vier parallellen =
# vier halfregels, geen deling vlak vóór 'O Sion').
INDELING = {
    (57, "1"): "Destroy not: by David, / for a memorial.",      # anders geen reciteernoot na de intonatie (Marco 27 dec.)
    (64, "2"): "Praise becomes thee, / O God, in Sion; † and to thee shall the vow be performed.",   # één melodie, drie regels (Marco 31 dec.)
    (64, "3"): "Hear my prayer; / to thee all flesh shall come.",
    (145, "4"): "His breath shall go forth, † and he shall return to his earth; / in that day all his thoughts shall perish.",
    (145, "8"): "the Lord gives wisdom to the blind: / The Lord sets up the broken down: / "
                "the Lord loves the righteous: / the Lord preserves the strangers;",
    (145, "10"): "The Lord shall reign for ever, / even thy God, O Sion, to all generations.",
    (146, "1"): "Praise ye the Lord: † for psalmody is a good thing; / let praise be sweetly sung to our God.",
    (146, "8"): "who covers the heaven with clouds, † who prepares rain for the earth, / "
                "who causes grass to spring up on the mountains, † [and green herb for the service of men;]",
    (150, "6"): "Let every thing / that has breath praise the Lord.",
    (151, "1"): "I was small among my brethren, † and youngest in my father's house: / I tended my father's sheep.",
    (151, "4"): "He sent forth his angel, † and took me from my father's sheep, / "
                "and he anointed me with the oil of his anointing.",
}


def lees():
    ps = {}
    for line in open(SRC, encoding="utf-8"):
        if "\t" not in line:
            continue
        ref, t = line.rstrip("\n").split("\t", 1)
        c, v = ref.split(":")
        ps.setdefault(int(c), []).append((v, t.strip()))
    return ps


def tonen():
    """{LXX-nummer: (MT, standaardtoon)} uit standaardtonen.md."""
    out = {}
    for line in open(os.path.join(ROOT, "standaardtonen.md"), encoding="utf-8"):
        m = re.match(r"^\|\s*(\d+)\s*\|\s*([\d–\-/ ]+?)\s*\|[^|]*\|\s*([IVX]+(?:\.\d+)?(?:-nl)?)\s*\|", line)
        if m:
            out[int(m.group(1))] = (m.group(2).replace(" ", ""), m.group(3))
    return out


def nl_toon(n):
    return nl_toon_bestand(f"psalm{n}")


def nl_toon_bestand(naam):
    p = os.path.join(ROOT, "bronnen", f"{naam}.txt")
    if not os.path.exists(p):
        return None
    for line in open(p, encoding="utf-8"):
        m = re.match(r"^toon\s*:\s*(\S+)", line)
        if m:
            return m.group(1)
    return None


def opschrift(verzen):
    """-> (opschrift, verzen zonder opschrift). Het opschrift loopt door over vers 2 als vers 1 op een
    komma eindigt (50:1-2 'For the end, a Psalm of David, / when Nathan ...')."""
    v1, t1 = verzen[0]
    if not TITEL.match(t1) or len(verzen) < 2:
        return "", verzen
    # het opschrift eindigt bij de eerste punt waarna de tekst begint
    zinnen = re.split(r"(?<=\.)\s+", t1)
    if len(zinnen) == 1:
        titel, rest = t1, verzen[1:]
        if titel.endswith(",") and rest and re.match(r"^(when|in|on|for|by|of|concerning)\b", rest[0][1]):
            titel = titel + " " + rest[0][1]
            rest = rest[1:]
        return titel.rstrip(",;"), rest
    k = 1
    while k < len(zinnen) and TITEL.match(zinnen[k]) and k < 2:
        k += 1
    if zinnen[0].startswith(("For the end.",)) and len(zinnen) > 2 and zinnen[1].startswith("Destroy not"):
        k = 2
    titel = " ".join(zinnen[:k])
    tekst = " ".join(zinnen[k:])
    if not tekst:
        return titel, verzen[1:]
    return titel, [(v1, tekst)] + verzen[1:]


def lgr(w):
    _, core, _ = palmer.kern(w)
    return max(1, len(engels.lettergrepen(core))) if core else 0


STERK = {";": 3.0, ":": 3.0, "?": 3.2, "!": 3.2, ".": 3.4, "—": 2.0, ",": 1.4}


def kracht(w):
    w = w.rstrip("’”'\")")
    if w.endswith((";—", ":—", ",—")):
        return 3.0
    return STERK.get(w[-1:], 0.0)


def splits(words, min_l=3, leesteken=False):
    """Beste breekpunt (index van het eerste woord van deel 2) in een rij woorden, of None."""
    syl = [lgr(w) for w in words]
    tot = sum(syl)
    best = None
    acc = 0
    for i in range(1, len(words)):
        acc += syl[i - 1]
        if acc < min_l or tot - acc < min_l:
            continue
        k = 2.5 * kracht(words[i - 1])
        if k and kracht(words[i - 1]) < 3 and i >= 2 and words[i - 2].lower() in ("o", "oh"):
            k *= 0.5                                # na een aanroep ('O Lord,') loopt de zin door (Ps 139:9)
        if not k and words[i].lower() in ("and", "but", "for", "that", "who", "which", "when", "because"):
            k = 1.2                                 # vóór een voegwoord (Kol. 1:19: 'the Father | that in him')
        if leesteken and kracht(words[i - 1]) < 1.4:
            continue
        c = abs(acc - (tot - acc)) / tot * 6 - k
        if best is None or c < best[0]:
            best = (c, i)
    return best[1] if best else None


FLEX = 16           # langere halfregel: buiging bij een leesteken (Marco 19 dec.: was 22, te lange regels)
FLEX_STERK = 12     # ... of al vanaf 12 lettergrepen als er een ; : ? ! in staat
FLEX_VOEGW = 20     # zonder leesteken: vóór and/but/for/... vanaf 20 lettergrepen
LANG = 30           # een vers vanaf 30 lettergrepen met drie sterke leestekens: vier halfregels (twee paren)


def stukken(words, flex=FLEX):
    """Een halfregel in stukken tussen buigingen: elk stuk dat te lang is wordt opnieuw gedeeld, ook het eerste
    (Kol. 1:16, Marco 19 dec.)."""
    tot = sum(lgr(w) for w in words)
    sterk = any(kracht(w) >= 3 for w in words[:-1])
    if tot > flex or (sterk and tot > FLEX_STERK):
        i = splits(words, 5, True)
        if i is None and tot > FLEX_VOEGW:
            i = splits(words, 6)
        if i is not None:
            return stukken(words[:i], flex) + stukken(words[i:], flex)
    return [words]


def halfregel(words, flex=FLEX):
    """-> [regels]; een lange halfregel krijgt een buiging: elke regel behalve de laatste eindigt op ' †'."""
    st = stukken(words, flex)
    # '|' vóór het laatste woord: gemarkeerd, palmer.py zet de echte pointering
    return [" ".join(p) + " †" for p in st[:-1]] + [" ".join(st[-1][:-1] + ["|" + st[-1][-1]])]


def _halfregels(a, b):
    return sum(1 for r in a + (b or []) if not r.endswith("†"))


def drie(t):
    """Een vers in drie halfregels bij twee leestekens (Joh. 1:1 'In the beginning was the Word, | and the Word was
    with God, | and the Word was God.'), of None."""
    words = t.split()
    syl = [lgr(w) for w in words]
    best = None
    for i in range(1, len(words)):
        for j in range(i + 1, len(words)):
            delen = [sum(syl[:i]), sum(syl[i:j]), sum(syl[j:])]
            if min(delen) < 4 or kracht(words[i - 1]) < 1.4 or kracht(words[j - 1]) < 1.4:
                continue
            if any(kracht(w) >= 1.4 for w in words[:i - 1] + words[i:j - 1]) and max(delen) > FLEX:
                continue
            c = (max(delen) - min(delen)) / sum(delen) - 0.3 * (kracht(words[i - 1]) + kracht(words[j - 1]))
            if best is None or c < best[0]:
                best = (c, i, j)
    if not best:
        return None
    _, i, j = best
    return halfregel(words[:i]) + halfregel(words[i:j]) + halfregel(words[j:]), None


def hand(indeling):
    """Regelverdeling met de hand (cantica.INDELING): ' / ' = nieuwe halfregel, ' † ' = buiging."""
    regels = []
    for h in indeling.split(" / "):
        st = [d.split() for d in h.split(" † ")]
        regels += [" ".join(p) + " †" for p in st[:-1]] + [" ".join(st[-1][:-1] + ["|" + st[-1][-1]])]
    return regels, None


REGELS = os.path.join(ROOT, "tekst", "engels")


def regelbestanden():
    """tekst/engels/*.md (Marco 29 dec.): de regelverdeling van een Engels canticle, met alleen enters, lege regels en
    plussen. -> {slug: (bestand, [(vers, tekst zonder tekens)], [regels per vers voor de bron])}. Welke regels een
    formule krijgen bepaalt latex2bron.roles, dezelfde regels als voor de Nederlandse gezangen."""
    import latex2bron
    out = {}
    for naam in sorted(os.listdir(REGELS)) if os.path.isdir(REGELS) else []:
        if not naam.endswith(".md"):
            continue
        rel = f"tekst/engels/{naam}"
        slug, body, eigenaar, nummers = None, [], [], []        # eigenaar[i] = index in nummers van body[i]
        for ln, line in enumerate(open(os.path.join(REGELS, naam), encoding="utf-8").read().splitlines(), 1):
            s = line.strip()
            m = re.match(r"^gezang\s*:\s*(\S+)$", s)
            if m and not nummers:
                slug = m.group(1)
                continue
            if s.startswith(("#", ">")):                        # titel en uitleg
                continue
            if not s:
                body.append("")
                eigenaar.append(None)
                continue
            stukjes = [d.strip() for d in re.split(r"(?=\[\d+\])", s) if d.strip()]
            for k, d in enumerate(stukjes):
                m = re.match(r"^\[(\d+)\]\s*(.*)$", d)
                if m:
                    nummers.append(m.group(1))
                    d = m.group(2)
                if not nummers:
                    raise SystemExit(f"{rel}:{ln}: tekst vóór het eerste versnummer (bv. [4])")
                delen = [" ".join(x.split()) for x in re.split(r"(?:^|(?<=\s))[+†](?=\s|$)", d)]
                door = delen[-1] == "" or k < len(stukjes) - 1  # eindigt op '+', of het volgende vers op dezelfde regel
                delen = [x for x in delen if x]
                if not delen:
                    # een losse '+' (op een eigen regel of vóór de tekst): de regel ervoor loopt door
                    vorige = next((i for i in range(len(body) - 1, -1, -1) if body[i]), None)
                    if vorige is not None and not m and not body[vorige].endswith("†"):
                        body[vorige] += " †"
                    continue
                for j, x in enumerate(delen):
                    body.append("   " + x + (" †" if door or j < len(delen) - 1 else ""))
                    eigenaar.append(len(nummers) - 1)
        if not slug:
            raise SystemExit(f"{rel}: de regel 'gezang: cant-...' ontbreekt")
        rol = latex2bron.roles(body)
        teksten, regels = [""] * len(nummers), [[] for _ in nummers]
        for i, k in enumerate(eigenaar):
            if k is None:
                continue
            x = body[i].strip()
            kaal = x.removesuffix(" †")
            teksten[k] = (teksten[k] + " " + kaal).strip()
            if rol[i]:
                *voor, laatste = kaal.split()
                regels[k].append(" ".join(voor + ["|" + laatste]))
            else:
                if x == kaal:
                    print(f"LET OP: {rel}: oneven aantal regels tussen twee lege regels; deze regel wordt gereciteerd: {kaal}")
                regels[k].append(kaal + " †")
        out[slug] = (rel, list(zip(nummers, teksten)), regels)
    return out


def noten(toon):
    """(aantal noten mediatie, aantal noten slot) van een toon uit modi.txt."""
    import psalmpoint as pp
    m = pp.load_modes(os.path.join(ROOT, "bronnen", "modi.txt"))[toon]
    return palmer.formule(m["mediation"])[0], palmer.formule(m["ending"])[0]


def te_kort(t, nm_ns):
    """Past het vers niet op mediatie + slot met elk minstens één gereciteerde lettergreep (Marco 26 dec., Ps 145:1)?"""
    return sum(lgr(w) for w in t.split()) < sum(nm_ns) + 2


def verdeel(teksten, vast_plan=None, nt=False):
    """-> [(regels, regels of None)] per vers. Elk vers krijgt een even aantal halfregels (mediatie + slot), anders
    zingt de rest van het gezang op de verkeerde helft van de melodie (Marco 19 dec., Ps 138:1). Een kort vers van
    één halfregel vormt een paar met een ander kort vers ernaast (Magnificat 46/47), of met een buurvers dat drie
    delen heeft (Marco 19 dec., Joh. 1:1-2: twee keer de melodie); anders wordt het zelf in tweeën gedeeld."""
    vast_plan = vast_plan or {}
    plan = [vast_plan.get(k) or _vers(t, eerste=(k == 0), nt=nt) for k, t in enumerate(teksten)]
    tel = [_halfregels(*x) for x in plan]
    vast = [k in vast_plan for k in range(len(plan))]   # al aan een paar besteed (of met de hand verdeeld)
    k = 0
    while k < len(plan):
        if tel[k] % 2 == 0:
            k += 1
            continue
        if k + 1 < len(plan) and tel[k + 1] % 2 == 1 and not (vast[k] and vast[k + 1]):
            vast[k] = vast[k + 1] = True
            k += 2
            continue
        stap = 1
        if vast[k]:                                 # met de hand verdeeld en oneven: het buurvers past zich aan
            k += 1
            continue
        if splits(teksten[k].split(), 4, True) is not None:   # het vers heeft zelf een leesteken om te delen
            plan[k] = _vers(teksten[k], k == 0, forceer=True, nt=nt)
            tel[k] = _halfregels(*plan[k])
            k += 1
            continue
        for n in (k - 1, k + 1):                    # eerst het vers ervoor (Joh. 1:1 bij 1:2)
            if 0 <= n < len(plan) and not vast[n] and tel[n] == 2:
                d = drie(teksten[n])
                if d:
                    plan[n], tel[n] = d, 3
                    vast[n] = vast[k] = True
                    stap = 2 if n > k else 1
                    break
        else:
            plan[k] = _vers(teksten[k], k == 0, forceer=True, nt=nt)
            tel[k] = _halfregels(*plan[k])
        k += stap
    return plan


LANG_NT = 24        # NT-canticles (Marco 19 dec.): een vers met vier delen mag over twee melodieën, ook bij komma's


def _vers(t, eerste=False, forceer=False, nt=False):
    words = t.split()
    if len(words) < 2:
        return [t], None
    i = splits(words, 7 if eerste else 4)          # vers 1: ruimte voor intonatie + mediatie (Fil. 2:6: was 9)
    if i is None and forceer:
        i = splits(words, 3) or splits(words, 2)
    kort = sum(lgr(w) for w in words) <= 14
    if kort and not forceer and (i is None or kracht(words[i - 1]) < 1.4):
        return halfregel(words), None               # kort vers zonder leesteken: één halfregel (Magnificat 46/47)
    if i is None:
        i = max(1, len(words) // 2)
    tot = sum(lgr(w) for w in words)
    if tot >= (LANG_NT if nt else LANG) and not eerste:   # 1 Kor. 13:8 en 12: twee paren mediatie + slot
        delen = []
        for d in (words[:i], words[i:]):
            j = splits(d, 5, True)
            if j is None or kracht(d[j - 1]) < 1.4:
                break
            a_, b_ = sum(lgr(w) for w in d[:j]), sum(lgr(w) for w in d[j:])
            if min(a_, b_) < 0.33 * (a_ + b_) and kracht(d[j - 1]) < 3:   # geen los staartje (Kol. 1:20 'or things in heaven')
                break
            delen.append((d[:j], d[j:]))
        if len(delen) == 2 and kracht(words[i - 1]) >= (1.4 if nt else 3):
            return sum((halfregel(a) + halfregel(b) for a, b in delen), []), None
    return halfregel(words[:i]), halfregel(words[i:])


def maak(n, verzen, mt, toon, alt=""):
    titel, verzen = opschrift(verzen)
    out = ["# GEGENEREERD door tools/brenton_psalmen.py uit bronnen/engels/lxx/psalmen.txt (Brenton 1851, publiek domein);",
           "# niet met de hand bewerken",
           "label:         Psalm",
           f"chapter:       {n}" + (f" ({mt})" if mt and mt != str(n) else ""),
           ]
    if titel:
        out.append(f"psalmtitle:    {titel}")
    out += [f"toon:          {toon}"] + ([f"alternatief:   {alt}"] if alt else []) \
         + ["pointering:    palmer", "transpose:     G", ""]
    schoon = [re.sub(r"\s*\bPause[.:]\s*", " ", t).strip() for v, t in verzen]
    gez = [(v, x) for (v, _), x in zip(verzen, schoon) if x]
    vast = {}
    for i, (v, x) in enumerate(gez):
        ind = INDELING.get((n, v))
        if ind:
            assert " ".join(ind.replace(" / ", " ").replace(" † ", " ").split()) == " ".join(x.split()), (n, v)
            vast[i] = hand(ind)
    teksten = [x for _, x in gez]
    plan, nr = verdeel(teksten, vast), 0
    kort = [i for i, x in enumerate(teksten[:-1])
            if i not in vast and te_kort(x, noten(toon)) and _halfregels(*plan[i]) == 2]
    if kort:                                       # te kort voor een eigen paar: met een buiging bij het vers erna
        vast.update((i, ([teksten[i] + " †"], None)) for i in kort)
        plan = verdeel(teksten, vast)
    for k, (v, t) in enumerate(verzen):
        pause = bool(re.search(r"\bPause[.:]", t))
        t = schoon[k]
        if not t:
            if pause:
                out.insert(len(out) - 1, "~ Pause")
            continue
        a, b = plan[nr]
        nr += 1
        regels = a + (b or [])
        if not v.isdigit() and out and out[-1] == "":     # onderverzen (115:4a): in hetzelfde vers
            out.pop()
            out += ["   " + r for r in regels]
            if pause:
                out.append("~ Pause")
            out.append("")
            continue
        out.append(f"{v}. " + regels[0])
        out += ["   " + r for r in regels[1:]]
        if pause:
            out.append("~ Pause")
        out.append("")
    out += DOXO
    return "\n".join(out) + "\n"


# De odes op de Engelse site (Marco 15 dec.: "uit de brenton+kjv"): NT-odes uit de KJV (bronnen/engels/nt/),
# de toon van de Nederlandse ode (psalmgewijs, zonder '-nl'). (slug, Engelse naam, deel, boek, hfst, eerste, laatste,
# vers met de inleiding (psalmtitle) of None, Engelse plaats)
ODEN = [
    ("zaligsprekingen", "The Beatitudes", "nt", "matteus", 5, 3, 12, None, "Matthew 5:3–12"),
    ("ode-mariam", "Ode of Mary", "nt", "lucas", 1, 46, 55, None, "Luke 1:46–55"),
    ("ode-zacharias", "Ode of Zacharias", "nt", "lucas", 1, 68, 79, 67, "Luke 1:68–79"),
    ("ode-sumeon", "Ode of Symeon", "nt", "lucas", 2, 29, 32, None, "Luke 2:29–32"),
    ("ode-filippenzen", "Philippians confession", "nt", "filippenzen", 2, 6, 11, None, "Philippians 2:6–11"),
    ("ode-kolossenzen", "Colossians confession", "nt", "kolossenzen", 1, 15, 20, None, "Colossians 1:15–20"),
]


def maak_ode(slug, naam, deel, boek, h, v1, v2, lead, plaats, toon):
    verzen, titel = [], ""
    for line in open(os.path.join(ROOT, "bronnen", "engels", deel, boek + ".txt"), encoding="utf-8"):
        if "\t" not in line:
            continue
        ref, t = line.rstrip("\n").split("\t", 1)
        c, v = ref.split(":")
        if int(c) == h and v.isdigit() and v1 <= int(v) <= v2:
            verzen.append((v, t.strip()))
        if lead and int(c) == h and v == str(lead):
            titel = t.strip()
    m = re.match(r"^(And \w+ said,)\s+(.*)$", verzen[0][1])      # Luke 1:46 'And Mary said, My soul ...'
    if m:
        titel, verzen[0] = m.group(1), (verzen[0][0], m.group(2)[:1].upper() + m.group(2)[1:])
        lead = lead or verzen[0][0]
    if titel:                                    # rode tekst boven een vers krijgt ook het versnummer (Marco 19 dec.)
        titel = f"{lead} {titel}"
    out = ["# GEGENEREERD door tools/brenton_psalmen.py uit bronnen/engels/ (KJV / Brenton, publiek domein);",
           "# niet met de hand bewerken", f"label:         {naam}", "chapter:       "]
    if titel:
        out.append(f"psalmtitle:    {titel}")
    out += [f"heading:       {plaats}", f"toon:          {toon}", "pointering:    palmer", "transpose:     G", ""]
    eerste = True
    import cantica
    vast = {}                                    # verzen met de hand verdeeld (cantica.INDELING, Marco 21 dec.)
    for k, (v, t) in enumerate(verzen):
        ind = cantica.INDELING.get((boek, f"{h}:{v}"))
        if ind:
            assert " ".join(ind.replace(" / ", " ").replace(" † ", " ").split()) == " ".join(t.split()), (boek, h, v)
            vast[k] = hand(ind)
    plan = verdeel([t for v, t in verzen], vast, nt=(deel == "nt"))
    for k, (v, t) in enumerate(verzen):
        a, b = plan[k]
        eerste = False
        regels = a + (b or [])
        out.append(f"{v}. " + regels[0])
        out += ["   " + r for r in regels[1:]]
        out.append("")
    out += DOXO                                  # Marco 27 dec.: de doxologie weer aan het eind van de NT-odes
    return "\n".join(out) + "\n"


# Afgekorte boeknamen bij elk hoofdstuk:vers-label in een canticle uit meer hoofdstukken (Marco 23 dec.: bv. "Op. 4:8").
AFK = {"1-korintiers": "1 Kor.", "1-kronieken": "1 Aanv.", "1-petrus": "1 Petr.", "1-samuel": "1 Koninkr.",
       "1-timoteus": "1 Tim.", "2-timoteus": "2 Tim.", "daniel": "Dan.", "deuteronomium": "Deut.",
       "efeziers": "Ef.", "exodus": "Ex.", "gebed-van-manasse": "Geb. v. Man.", "habakuk": "Amb.",
       "hebreeen": "Hebr.", "hooglied": "Hoogl.", "jeremia": "Jer.", "jesaja": "Esa.", "jona": "Jonas",
       "judit": "Jdt.", "klaagliederen": "Klaagl.", "lucas": "Luk.", "matteus": "Matt.", "openbaring": "Op.",
       "romeinen": "Rom.", "sirach": "Sir.", "titus": "Tit.", "tobit": "Tob.", "wijsheid": "Wijsh."}


def maak_cant(slug, naam, ranges, plaats, toon, eigen=None):
    """Een canticle uit tools/cantica.py (één of meer stukken). Zonder toon: recto tono (geen '|').
    Verhalende woorden (cantica.VERTELLING) worden een rubriek: cursief, niet gezongen."""
    import cantica
    verzen, titel = [], ""          # (label, gezongen tekst, rubriek ervoor, rubriek erna)
    handplan = {}                   # index in verzen -> regels met de hand (cantica.INDELING)
    koppen, wacht = {}, None        # index in verzen -> kop boven een stuk uit een ander hoofdstuk (Marco 19 dec.)
    hfdst = []                      # [(boek, h), [ranges]] in volgorde
    for r in ranges:
        if hfdst and hfdst[-1][0] == (r[1], r[2]):
            hfdst[-1][1].append(r)
        else:
            hfdst.append(((r[1], r[2]), [r]))
    zangers = cantica.ZANGERS.get(slug)  # alleen wie zingt (Marco 21 dec.)
    hv = slug in cantica.HV or len(hfdst) > 1   # "h:v" bij een nieuw hoofdstuk, geen hoofdstukkop (Marco 21 dec.)
    laatste_h = None                     # hoofdstuk van het laatst getoonde vers
    kop_van = {}
    if len(hfdst) > 1 and not hv:
        for (boek, h), rs in hfdst:
            kop_van[(boek, h, rs[0][3])] = f"{cantica.NAMEN_EN.get(boek, boek)} {h}"   # alleen het hoofdstuk (Marco 19 dec.)
    for deel, boek, h, v1, v2 in ranges:
        wacht = kop_van.get((boek, h, v1), wacht)
        for line in open(os.path.join(ROOT, "bronnen", "engels", deel, boek + ".txt"), encoding="utf-8"):
            if "\t" not in line:
                continue
            ref, t = line.rstrip("\n").split("\t", 1)
            c, v = ref.split(":")
            if int(c) == h and v.isdigit() and v1 <= int(v) <= v2:
                lab = v
                t, voor, na = t.strip(), "", ""
                if (boek, ref) in cantica.AANHANGEN:
                    l, tt, vv, nn = verzen[-1]
                    verzen[-1] = (l, tt + " " + cantica.AANHANGEN[(boek, ref)], vv, nn)
                    if len(verzen) - 1 in handplan:         # met de hand verdeeld: het aangehangen woord komt achteraan
                        handplan[len(verzen) - 1] += " " + cantica.AANHANGEN[(boek, ref)]
                weg = cantica.WEGLATEN.get((boek, ref))
                if weg == "*":
                    continue
                if weg:
                    assert t.startswith(weg), (boek, ref, weg)
                    t = t[len(weg):].strip()
                begin, eind = cantica.VERTELLING.get((boek, ref), ("", ""))
                if begin == "*":
                    voor, t = cantica.RUBRIEK_KORT.get((boek, ref), t), ""
                elif begin:
                    assert t.startswith(begin), (boek, ref, begin)
                    voor, t = begin, t[len(begin):].strip()
                if eind:
                    assert t.endswith(eind), (boek, ref, eind)
                    na, t = eind, t[:-len(eind)].strip()
                weg_eind = cantica.WEGLATEN_EIND.get((boek, ref))
                if weg_eind:
                    assert t.endswith(weg_eind), (boek, ref, weg_eind)
                    t = t[:-len(weg_eind)].rstrip() + "."
                vervang = cantica.VERVANG.get((boek, ref))
                if vervang:
                    oud, nieuw = vervang
                    assert oud in t, (boek, ref, oud)
                    t = t.replace(oud, nieuw, 1)
                if zangers is not None:
                    if not t:                       # alleen verhaal: vervalt
                        continue
                    voor, na = zangers.get((boek, ref), ""), ""
                t = t[:1].upper() + t[1:]
                if (boek, ref) in cantica.INDELING:
                    ind = cantica.INDELING[(boek, ref)]
                    assert " ".join(ind.replace(" / ", " ").replace(" † ", " ").split()) == " ".join(t.split()), (boek, ref)
                    handplan[len(verzen)] = ind
                if wacht:
                    koppen[len(verzen)], wacht = wacht, None
                if hv and (boek, h) != laatste_h:
                    afk = AFK.get(boek)
                    lab, laatste_h = (f"{afk} {h}:{v}" if afk else f"{h}:{v}"), (boek, h)
                verzen.append((lab, t, voor, na))
    # een inleidende zin ("Then Tobit wrote a prayer ..., and said,") wordt het opschrift
    lab0, t0, voor0, na0 = verzen[0]
    if not voor0:
        m = re.match(r"^((?:Then|And|and) .{3,110}?(?:said|saying|spoke),)\s+(.*)$", t0)
        m = m or re.match(r"^(After this manner .{3,40}?:)\s+(.*)$", t0)   # Mt. 6:9
        if m and m.group(1).lower() == "and said,":
            t0 = m.group(2)
        elif m:
            titel, t0 = m.group(1), m.group(2)
            titel = f"{lab0} {titel}"            # ook het versnummer (Marco 19 dec.)
        verzen[0] = (lab0, t0[:1].upper() + t0[1:], voor0, na0)
    out = ["# GEGENEREERD door tools/brenton_psalmen.py uit tools/cantica.py en bronnen/engels/ (KJV / Brenton, publiek domein);",
           "# niet met de hand bewerken", f"label:         {naam}", "chapter:       "]
    if titel:
        out.append(f"psalmtitle:    {titel}")
    out += [f"heading:       {plaats}"]
    out += ([f"toon:          {toon}", "pointering:    palmer"] if toon else []) + ["transpose:     G", ""]
    eerste = True
    gez = [k for k, x in enumerate(verzen) if x[1]]
    nt = all(r[0] == "nt" for r in ranges)
    if eigen:                                      # tekst/engels/: de regelverdeling van Marco, tekst zoals de bron
        rel, gegeven, regels = eigen
        bron = [(verzen[k][0], " ".join(verzen[k][1].split())) for k in gez]
        if [v for v, _ in gegeven] != [v for v, _ in bron]:
            raise SystemExit(f"{rel}: de versnummers moeten zijn: {' '.join(f'[{v}]' for v, _ in bron)}")
        for (v, a), (_, b) in zip(gegeven, bron):
            if a != b:
                raise SystemExit(f"{rel}: de tekst van vers {v} wijkt af van de bron (alleen enters en + wijzigen).\n"
                                 f"  bron:    {b}\n  bestand: {a}")
        plan, nr = [(r, None) for r in regels], 0
    else:
        plan, nr = verdeel([verzen[k][1] for k in gez],
                           {i: hand(handplan[k]) for i, k in enumerate(gez) if k in handplan}, nt), 0
    for k, (v, t, voor, na) in enumerate(verzen):
        if k in koppen:
            out.append(f"§ {koppen[k]}")
        if not t:                                   # alleen verhaal: rubriek met het versnummer
            out += [f"~ {v} {voor}", ""]
            continue
        if voor and zangers is not None:
            out.append(f"~ {voor}")                # wie zingt, zonder versnummer
        elif voor:
            out.append(f"~ {v} {voor}")            # met het versnummer, ook als het vers eronder hetzelfde is
        a, b = plan[nr]
        nr += 1
        eerste = False
        regels = a + (b or [])
        if not toon:
            regels = [r.replace("|", "") for r in regels]
        sep = ". " if re.fullmatch(r"\d+(?::\d+)?", v) else " "
        out.append(f"{v}{sep}" + regels[0])
        out += ["   " + r for r in regels[1:]]
        if na:
            out.append(f"~ {v} {na}")
        out.append("")
    if slug not in cantica.ZONDER_DOXOLOGIE:       # Marco 27 dec.: ook weer aan het eind van de NT-canticles
        out += DOXO if toon else [r.replace("|", "") for r in DOXO]
    while out and out[-1] == "":
        out.pop()
    return "\n".join(out) + "\n"


def main():
    os.makedirs(OUT, exist_ok=True)
    palmer.zet_taal("en")
    tt = tonen()
    ps = lees()
    for n in sorted(ps):
        mt, std = tt.get(n, ("", "VIII.1"))
        toon = TOON_OVERRIDE.get(n) or (nl_toon(n) or std).removesuffix("-nl")
        path = os.path.join(OUT, f"psalm{n}.txt")
        txt = maak(n, ps[n], mt, toon, ALTERNATIEF.get(n, ""))
        open(path, "w", encoding="utf-8").write(txt)
        palmer.herpointeer(path)
        import psalmpoint as pp
        m, vs = pp.parse_file(path)
        for v in vs:
            if v["number"] and v["number"][0].isdigit() and not v["marked"]:
                print(f"let op: {os.path.basename(path)} vers {v['number']}: {len(v['marked'])} halfregels met noten")
    for slug, naam, deel, boek, h, v1, v2, lead, plaats in ODEN:
        toon = (nl_toon_bestand(slug) or "VIII.1").removesuffix("-nl")
        path = os.path.join(OUT, f"{slug}.txt")
        open(path, "w", encoding="utf-8").write(maak_ode(slug, naam, deel, boek, h, v1, v2, lead, plaats, toon))
        palmer.herpointeer(path)
    import cantica
    eigen = regelbestanden()
    onbekend = set(eigen) - {c[0] for c in cantica.ALLE}
    if onbekend:
        raise SystemExit(f"tekst/engels/: onbekend gezang {', '.join(sorted(onbekend))} (zie tools/cantica.py)")
    for slug, naam_nl, naam_en, ranges in cantica.ALLE:
        toon = cantica.TONEN.get(slug)
        path = os.path.join(OUT, f"{slug}.txt")
        open(path, "w", encoding="utf-8").write(maak_cant(slug, naam_en, ranges, cantica.plaats(ranges, cantica.NAMEN_EN), toon, eigen.get(slug)))
        if toon:
            palmer.herpointeer(path)
    palmer.zet_taal("nl")
    print(f"gezet: bronnen/en/ ({len(ps)} psalmen, Brenton; {len(ODEN)} odes, KJV; {len(cantica.ALLE)} canticles)")


if __name__ == "__main__":
    main()
