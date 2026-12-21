"""Nieuwe canticles voor het jaarplan (Marco 16 dec. 2026): de nieuwtestamentische cyclus (20 stuks, waarvan 6 al
bestonden) en 31 oudtestamentische canticles (Septuaginta-boek Oden + het katholieke getijdengebed).

Ze staan (voorlopig) alleen in het Engels: KJV voor het NT, Brenton voor het OT, gemaakt door tools/brenton_psalmen.py
(bronnen/en/<slug>.txt -> docs/en/psalms/ en docs/brenton/). Marco vertaalt ze later zelf.
Toon: TONEN hieronder (keuze Marco 19 dec. 2026); tonen nooit zelf wijzigen, eerst voorstellen. Zonder toon: recto tono.

Elk item: (slug, Nederlandse naam, Engelse naam (Marco 19 dec.: geen bedachte namen, maar de eerste deelzin van de tekst; zolang er
alleen Engels is ook als Nederlandse naam), [(deel, boek, hoofdstuk, eerste, laatste), ...])
Versnummers volgen de bronnen in bronnen/engels/ (Brenton-telling voor de LXX).
"""

NT = [
    ("cant-onzevader", "Het gebed van de Heer", "The Lord's Prayer", [("nt", "matteus", 6, 9, 13)]),
    ("cant-pascha", "Paaslied (Christus ons Pascha)", "Christ our Passover",
     [("nt", "1-korintiers", 5, 7, 8), ("nt", "romeinen", 6, 9, 11), ("nt", "1-korintiers", 15, 20, 22)]),
    ("cant-proloog", "Proloog van Ioánnes", "Prologue of Ioánnes", [("nt", "johannes", 1, 1, 14)]),
    ("cant-romeinen-11", "O the depth of the riches", "O the depth of the riches", [("nt", "romeinen", 11, 33, 36)]),
    ("cant-liefde", "Lied van de liefde", "Song of love", [("nt", "1-korintiers", 13, 4, 13)]),
    ("cant-efeziers-1", "Blessed be the God and Father of our Lord Jesus Christ", "Blessed be the God and Father of our Lord Jesus Christ", [("nt", "efeziers", 1, 3, 14)]),
    ("cant-efeziers-2", "For he is our peace", "For he is our peace", [("nt", "efeziers", 2, 14, 18)]),
    ("cant-timotheos", "Christ Jesus came into the world", "Christ Jesus came into the world",
     [("nt", "1-timoteus", 1, 15, 17), ("nt", "1-timoteus", 2, 5, 6), ("nt", "1-timoteus", 3, 16, 16),
      ("nt", "1-timoteus", 6, 15, 16), ("nt", "2-timoteus", 2, 11, 13)]),
    ("cant-titos", "The grace of God that bringeth salvation hath appeared", "The grace of God that bringeth salvation hath appeared", [("nt", "titus", 2, 11, 14), ("nt", "titus", 3, 4, 7)]),
    ("cant-hebreeen", "God, who at sundry times and in divers manners", "God, who at sundry times and in divers manners", [("nt", "hebreeen", 1, 1, 4)]),
    ("cant-petros", "Christ also suffered for us", "Christ also suffered for us", [("nt", "1-petrus", 2, 21, 25)]),
    ("cant-god-is-liefde", "Beloved, let us love one another", "Beloved, let us love one another", [("nt", "1-johannes", 4, 7, 16)]),
    # Marco 21 dec.: de drie Openbaring-canticles (troon, overwinning, bruiloft) samengevoegd tot één
    ("cant-openbaring", "Holy, holy, holy, Lord God Almighty", "Holy, holy, holy, Lord God Almighty",
     [("nt", "openbaring", 4, 8, 8), ("nt", "openbaring", 4, 11, 11), ("nt", "openbaring", 5, 9, 14),
      ("nt", "openbaring", 7, 9, 12), ("nt", "openbaring", 11, 15, 15), ("nt", "openbaring", 11, 17, 18),
      ("nt", "openbaring", 12, 10, 12), ("nt", "openbaring", 15, 3, 4), ("nt", "openbaring", 19, 1, 8)]),
    ("cant-engelen", "Lied van de engelen (Sanctus en Gloria)", "Song of the angels (Sanctus and Gloria)",
     [("lxx", "jesaja", 6, 3, 3), ("nt", "lucas", 2, 14, 14), ("nt", "matteus", 21, 9, 9),
      ("nt", "openbaring", 4, 8, 8)]),                      # Openbaring 4 aan het eind (Marco 19 dec.)
    ("cant-doxologieen", "Now to him that is of power to stablish you", "Now to him that is of power to stablish you",
     [("nt", "romeinen", 16, 25, 27), ("nt", "hebreeen", 13, 20, 21), ("nt", "judas", 1, 24, 25)]),
]

OT = [
    ("cant-mouses-zee", "Lied van Moüsés bij de zee", "Song of Moüsés at the sea", [("lxx", "exodus", 15, 1, 19)]),
    ("cant-mouses-1", "Lied van Moüsés I", "Song of Moüsés I", [("lxx", "deuteronomium", 32, 1, 21)]),
    ("cant-mouses-2", "Lied van Moüsés II", "Song of Moüsés II", [("lxx", "deuteronomium", 32, 22, 43)]),
    ("cant-anna", "Lied van Anna", "Song of Anna", [("lxx", "1-samuel", 2, 1, 10)]),
    ("cant-david", "Lofprijzing van David", "Blessing of David", [("lxx", "1-kronieken", 29, 10, 13)]),
    ("cant-tobit-1", "Lofzang van Tobít I", "Song of Tobít I", [("lxx", "tobit", 13, 1, 8)]),
    ("cant-tobit-2", "Lofzang van Tobít II", "Song of Tobít II", [("lxx", "tobit", 13, 9, 18)]),
    ("cant-ioudith", "Lied van Ioudíth", "Song of Ioudíth", [("lxx", "judit", 16, 2, 17)]),
    ("cant-wijsheid", "O God of my fathers, and Lord of mercy", "O God of my fathers, and Lord of mercy", [("lxx", "wijsheid", 9, 1, 12)]),
    ("cant-sirach", "Have mercy upon us, O Lord God of all", "Have mercy upon us, O Lord God of all", [("lxx", "sirach", 33, 1, 11), ("lxx", "sirach", 36, 17, 22)]),
    ("cant-esaias-2", "In the last days the mountain of the Lord shall be glorious", "In the last days the mountain of the Lord shall be glorious", [("lxx", "jesaja", 2, 2, 5)]),
    ("cant-wijngaard", "Lied van de wijngaard", "Song of the vineyard", [("lxx", "jesaja", 5, 1, 9)]),
    ("cant-esaias-12", "I will bless thee, O Lord", "I will bless thee, O Lord", [("lxx", "jesaja", 12, 1, 6)]),
    ("cant-esaias-26a", "Behold a strong city", "Behold a strong city", [("lxx", "jesaja", 26, 1, 7)]),
    ("cant-esaias-26b", "The way of the Lord is judgment", "The way of the Lord is judgment", [("lxx", "jesaja", 26, 8, 20)]),
    ("cant-esaias-33", "They that are afar off shall hear what I have done", "They that are afar off shall hear what I have done", [("lxx", "jesaja", 33, 13, 16)]),
    ("cant-ezekias", "Lied van Ezekías", "Song of Ezekías", [("lxx", "jesaja", 38, 10, 20)]),
    ("cant-esaias-40", "Behold the Lord! The Lord is coming with strength", "Behold the Lord! The Lord is coming with strength", [("lxx", "jesaja", 40, 10, 17)]),
    ("cant-esaias-42", "Sing a new hymn to the Lord", "Sing a new hymn to the Lord", [("lxx", "jesaja", 42, 10, 16)]),
    ("cant-esaias-45", "Thou art God, yet we knew it not", "Thou art God, yet we knew it not", [("lxx", "jesaja", 45, 15, 25)]),
    ("cant-sion", "They shall greatly rejoice in the Lord", "They shall greatly rejoice in the Lord", [("lxx", "jesaja", 61, 10, 11), ("lxx", "jesaja", 62, 1, 5)]),
    ("cant-jerusalem", "Rejoice, O Jerusalem", "Rejoice, O Jerusalem", [("lxx", "jesaja", 66, 10, 14)]),
    ("cant-ieremias-14", "Let your eyes shed tears day and night", "Let your eyes shed tears day and night", [("lxx", "jeremia", 14, 17, 21)]),
    ("cant-herder", "Hear the words of the Lord, ye nations", "Hear the words of the Lord, ye nations", [("lxx", "jeremia", 38, 10, 14)]),
    ("cant-nieuw-hart", "I will take you out from the nations", "I will take you out from the nations", [("lxx", "ezechiel", 36, 24, 28)]),
    ("cant-azarias", "Gebed van Azarías", "Prayer of Azarías", [("lxx", "daniel", 3, 26, 45)]),
    ("cant-gezegend", "Gezegend bent U", "Blessed art thou", [("lxx", "daniel", 3, 52, 56)]),
    ("cant-drie-jongemannen", "Lied van de drie jongemannen", "Song of the three young men", [("lxx", "daniel", 3, 57, 88)]),
    ("cant-ionas", "Gebed van Ionás", "Prayer of Ionás", [("lxx", "jona", 2, 3, 10)]),
    ("cant-ambakoum", "Gebed van Ambakóum", "Prayer of Ambakóum", [("lxx", "habakuk", 3, 2, 19)]),
    ("cant-manasses", "Gebed van Manassés", "Prayer of Manassés", [("lxx", "gebed-van-manasse", 1, 1, 15)]),
]

# toon per canticle (keuze Marco 19 dec. 2026: voorstel versie 2, Claude-doc "Voorstel modi voor de nieuwe canticles");
# zonder toon: recto tono
TONEN = {
    # NT-cyclus
    "cant-engelen": "VII.3", "cant-onzevader": "VI", "cant-pascha": "V.1", "cant-liefde": "IV.4",
    "cant-timotheos": "III.5", "cant-petros": "II.2",
    "cant-openbaring": "VIII.5",   # toon van het eerste deel (eerder cant-troon); overwinning was I.2, bruiloft VI
    # NT buiten de cyclus
    "cant-proloog": "III.4", "cant-romeinen-11": "VIII.3", "cant-efeziers-1": "VII.5",
    "cant-efeziers-2": "IV.1", "cant-titos": "I.5", "cant-hebreeen": "VII.4", "cant-god-is-liefde": "VI",
    "cant-doxologieen": "VIII.6",
    # OT
    "cant-ionas": "I.3", "cant-tobit-1": "IV.5", "cant-tobit-2": "V.1", "cant-esaias-2": "VII.6",
    "cant-wijngaard": "IV.2", "cant-mouses-zee": "I.1", "cant-esaias-12": "VIII.2", "cant-esaias-26a": "V.2",
    "cant-esaias-26b": "VI", "cant-esaias-33": "III.2", "cant-ezekias": "II.1", "cant-esaias-40": "VIII.4",
    "cant-esaias-42": "V.1", "cant-esaias-45": "VII.2", "cant-sion": "VI", "cant-jerusalem": "I.6",
    "cant-ambakoum": "IV.1", "cant-ioudith": "VII.1", "cant-ieremias-14": "II.2", "cant-herder": "V.2",
    "cant-mouses-1": "I.8", "cant-mouses-2": "III.3", "cant-nieuw-hart": "VI", "cant-azarias": "II.1",
    "cant-gezegend": "VII.5", "cant-drie-jongemannen": "VIII.6", "cant-david": "I.4", "cant-anna": "VIII.4",
    "cant-manasses": "II.1", "cant-sirach": "III.6", "cant-wijsheid": "VIII.5",
}

# Marco 16 dec.: een los "Amen" komt achter de vorige zangregel; de tekst ertussen vervalt (niet als rubriek).
# WEGLATEN: (boek, "h:v") -> begin dat stil vervalt, of "*" = hele vers vervalt.
# AANHANGEN: (boek, "h:v") -> tekst die achter het vorige gezongen vers komt.
WEGLATEN = {("openbaring", "5:14"): "*", ("openbaring", "7:11"): "*", ("openbaring", "7:12"): "Saying, Amen:",
            ("openbaring", "19:4"): "*", ("1-timoteus", "1:16"): "*"}   # 1 Tim. 1:16 niet tonen (Marco 19 dec.)
AANHANGEN = {("openbaring", "5:14"): "Amen.", ("openbaring", "7:12"): "Amen.", ("openbaring", "19:4"): "Amen; Alleluia."}

# Regelverdeling met de hand (Marco 19 dec., Belijdenissen aan Timótheos): (boek, "h:v") -> de gezongen tekst met
# " / " tussen de halfregels en " † " bij een buiging. Zonder de tekens moet de tekst gelijk zijn aan de bron.
INDELING = {
    # Lied van de liefde (Marco 19 dec.): korte zinsdelen niet elk een eigen halfregel, maar twee halfregels met buigingen
    ("1-korintiers", "13:4"): "Charity suffereth long, and is kind; † charity envieth not; / "
                              "charity vaunteth not itself, is not puffed up,",
    ("1-korintiers", "13:5"): "Doth not behave itself unseemly, † seeketh not her own, / "
                              "is not easily provoked, † thinketh no evil;",
    ("1-korintiers", "13:7"): "Beareth all things, believeth all things, / hopeth all things, endureth all things.",
    ("1-korintiers", "13:8"): "Charity never faileth: / but whether there be prophecies, they shall fail; / "
                              "whether there be tongues, they shall cease; / whether there be knowledge, it shall vanish away.",
    ("1-korintiers", "13:11"): "When I was a child, I spake as a child, / I understood as a child, I thought as a child: / "
                               "but when I became a man, / I put away childish things.",
    ("1-korintiers", "13:12"): "For now we see through a glass, darkly; † but then face to face: / "
                               "now I know in part; † but then shall I know even as also I am known.",
    ("1-timoteus", "1:17"): "Now unto the King eternal, immortal, invisible, † the only wise God, / "
                            "be honour and glory for ever and ever. Amen.",
    ("1-timoteus", "3:16"): "God was manifest in the flesh, / justified in the Spirit, / seen of angels, / "
                            "preached unto the Gentiles, / believed on in the world, / received up into glory.",
}

# de bestaande oden in de NT-cyclus (Nederlandse pagina in docs/oden/, Engelse in docs/en/psalms/)
BESTAAND = {
    "zaligsprekingen": ("Zaligsprekingen", "The Beatitudes"),
    "ode-mariam": ("Ode van Mariám", "Ode of Mariám"),
    "ode-zacharias": ("Ode van Zacharías", "Ode of Zacharías"),
    "ode-sumeon": ("Ode van Sumeón", "Ode of Sumeón"),
    "ode-filippenzen": ("Belijdenis uit Filippenzen", "Confession from Philippians"),
    "ode-kolossenzen": ("Belijdenis uit Kolossenzen", "Confession from Colossians"),
}

# de NT-cyclus van 20, in deze volgorde (dag 1 = de eerste)
CYCLUS = ["ode-mariam", "ode-zacharias", "ode-sumeon", "cant-engelen", "zaligsprekingen", "cant-onzevader",
          "cant-pascha", "cant-liefde", "ode-filippenzen", "ode-kolossenzen", "cant-timotheos", "cant-petros",
          "cant-openbaring"]   # keuze Marco 16 dec. (+ Lied van de engelen); Openbaring sinds 21 dec. één canticle

ALLE = NT + OT

# Marco 21 dec.: in deze canticles geen verhalende zinnen als rubriek, maar alleen wie er zingt ("The great multitude:");
# verzen die helemaal verhaal zijn vervallen. Geen kop per hoofdstuk: het eerste vers van elk hoofdstuk krijgt "h:v".
# slug -> {(boek, "h:v"): wie zingt}
ZANGERS = {
    "cant-openbaring": {
        ("openbaring", "4:8"): "The four beasts:",
        ("openbaring", "4:11"): "The four and twenty elders:",
        ("openbaring", "5:9"): "The four beasts and the four and twenty elders:",
        ("openbaring", "5:12"): "Many angels:",
        ("openbaring", "5:13"): "Every creature:",
        ("openbaring", "7:10"): "The great multitude:",
        ("openbaring", "7:12"): "All the angels:",
        ("openbaring", "11:15"): "Great voices in heaven:",
        ("openbaring", "11:17"): "The four and twenty elders:",
        ("openbaring", "12:10"): "A loud voice in heaven:",
        ("openbaring", "15:3"): "They that had gotten the victory over the beast:",
        ("openbaring", "19:1"): "Much people in heaven:",
        ("openbaring", "19:5"): "A voice out of the throne:",
        ("openbaring", "19:6"): "The great multitude:",
    },
}


# Verhalende woorden worden niet gezongen (Marco 16 dec.): ze staan als rubriek (cursief, niet gezongen) boven het vers.
# (boek, "h:v") -> (begin, eind): begin/eind = letterlijke tekst aan het begin/eind van het vers die niet gezongen wordt;
# "*" als begin = het hele vers is verhaal.
VERTELLING = {
    ("1-korintiers", "5:7"): ("Purge out therefore the old leaven, that ye may be a new lump, as ye are unleavened. For even", ""),
    ("1-timoteus", "1:15"): ("This is a faithful saying, and worthy of all acceptation, that", ""),
    ("1-timoteus", "3:16"): ("And without controversy great is the mystery of godliness:", ""),
    ("1-timoteus", "6:15"): ("Which in his times he shall shew,", ""),
    ("2-timoteus", "2:11"): ("It is a faithful saying:", ""),
    ("1-petrus", "2:21"): ("For even hereunto were ye called:", ""),
    ("jesaja", "6:3"): ("And one cried to the other, and they said,", ""),
    ("matteus", "21:9"): ("And the multitudes that went before, and that followed, cried, saying,", ""),
    ("openbaring", "4:8"): ("And the four beasts had each of them six wings about him; and they were full of eyes within: "
                           "and they rest not day and night, saying,", ""),
    ("openbaring", "5:9"): ("And they sung a new song, saying,", ""),
    ("openbaring", "5:11"): ("*", ""),
    ("openbaring", "5:12"): ("Saying with a loud voice,", ""),
    ("openbaring", "5:13"): ("And every creature which is in heaven, and on the earth, and under the earth, and such as are in "
                            "the sea, and all that are in them, heard I saying,", ""),
    ("openbaring", "7:9"): ("*", ""),
    ("openbaring", "7:10"): ("And cried with a loud voice, saying,", ""),
    ("openbaring", "11:15"): ("And the seventh angel sounded; and there were great voices in heaven, saying,", ""),
    ("openbaring", "11:17"): ("Saying,", ""),
    ("openbaring", "12:10"): ("And I heard a loud voice saying in heaven,", ""),
    ("openbaring", "15:3"): ("And they sing the song of Moses the servant of God, and the song of the Lamb, saying,", ""),
    ("openbaring", "19:1"): ("And after these things I heard a great voice of much people in heaven, saying,", ""),
    ("openbaring", "19:3"): ("And again they said,", ""),
    ("openbaring", "19:5"): ("And a voice came out of the throne, saying,", ""),
    ("openbaring", "19:6"): ("And I heard as it were the voice of a great multitude, and as the voice of many waters, and as "
                            "the voice of mighty thunderings, saying,", ""),
}

NAMEN_NL = {"johannes": "Ioánnes", "romeinen": "Romeinen", "1-korintiers": "1 Korintiërs", "efeziers": "Efeziërs",
            "1-timoteus": "1 Timótheos", "2-timoteus": "2 Timótheos", "titus": "Títos", "hebreeen": "Hebreeën",
            "1-petrus": "1 Pétros", "1-johannes": "1 Ioánnes", "openbaring": "Openbaring", "judas": "Ióudas", "lucas": "Lóukas", "matteus": "Matthaíos",
            "exodus": "Exodus", "deuteronomium": "Deuteronomium", "1-samuel": "1 Koninkrijken", "1-kronieken": "1 Kronieken",
            "tobit": "Tobít", "judit": "Ioudíth", "wijsheid": "Wijsheid", "sirach": "Sirách", "jesaja": "Esaḯas",
            "jeremia": "Ieremías", "ezechiel": "Iezekiél", "daniel": "Daniél", "jona": "Ionás", "habakuk": "Ambakóum",
            "gebed-van-manasse": "Gebed van Manassés"}
NAMEN_EN = dict(NAMEN_NL, romeinen="Romans", efeziers="Ephesians", hebreeen="Hebrews", openbaring="Revelation", lucas="Luke", matteus="Matthew",
                deuteronomium="Deuteronomy", wijsheid="Wisdom", **{"1-korintiers": "1 Corinthians", "1-samuel": "1 Kingdoms",
                "1-kronieken": "1 Chronicles", "gebed-van-manasse": "Prayer of Manassés"})


def plaats(ranges, namen):
    """'Romeinen 16:25–27; Hebreeën 13:20–21' uit de ranges; namen = {boekslug: naam}."""
    out, vorig = [], None
    for deel, boek, h, a, b in ranges:
        v = f"{a}" if a == b else f"{a}–{b}"
        if (boek, h) == vorig:
            out[-1] += f", {v}"
        elif vorig and boek == vorig[0]:
            out.append(f"{h}:{v}")
        else:
            out.append(f"{namen.get(boek, boek)} {h}:{v}")
        vorig = (boek, h)
    return "; ".join(out)
