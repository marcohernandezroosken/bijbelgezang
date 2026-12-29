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
    ("cant-romeinen-11", "Ode van Paulus", "Ode of Paul", [("nt", "romeinen", 11, 33, 36)]),
    ("cant-liefde", "Hymne van de liefde", "Hymn of love", [("nt", "1-korintiers", 13, 4, 13)]),
    ("cant-timotheos", "Het Mysterie van de Godvrucht", "The Mystery of Godliness",   # Marco 27 dec. (1 Tim. 3:16); was "De getrouwe woorden"
     # Marco 27 dec.: 1 Tim. 1:15 en 6:15-16 eruit
     # Marco 27 dec. (avond): Titus 3:3-8 er weer uit (stond er sinds 24 dec. bij; de regels voor titus hieronder in
     # WEGLATEN, INDELING, VERTELLING en RUBRIEK_KORT zijn nu ongebruikt)
     [("nt", "1-timoteus", 3, 16, 16), ("nt", "2-timoteus", 2, 11, 13)]),
    # Marco 21 dec.: Hebreeën 11:4-40 als één hymne
    ("cant-geloof", "Hymne van het geloof", "Hymn of faith", [("nt", "hebreeen", 11, 4, 40)]),
    ("cant-petros", "Belijdenis uit 1 Petrus", "Confession from 1 Peter", [("nt", "1-petrus", 2, 22, 24)]),
    # Marco 21 dec.: de drie Openbaring-canticles (troon, overwinning, bruiloft) samengevoegd tot één
    # (beschrijvende titel; 23 dec.: "uit"); 26 dec.: gesplitst in I en II
    # Marco 29 dec.: I eindigt precies op de doxologie van 5:13 met het vaste "Amen" (VERVANG),
    # zoals DOXO bij de andere gezangen; 7:9-12 eruit (de regels voor 7:9-12 hieronder zijn nu ongebruikt)
    ("cant-openbaring-1", "Oden uit Openbaring I", "Odes from Revelation I",
     [("nt", "openbaring", 4, 8, 8), ("nt", "openbaring", 4, 11, 11), ("nt", "openbaring", 5, 9, 13)]),
    ("cant-openbaring-2", "Oden uit Openbaring II", "Odes from Revelation II",
     [("nt", "openbaring", 11, 15, 15), ("nt", "openbaring", 11, 17, 18),
      ("nt", "openbaring", 15, 3, 4)]),
    # Marco 29 dec.: II = hoofdstuk 11 t/m 15, III = hoofdstuk 19
    ("cant-openbaring-3", "Oden uit Openbaring III", "Odes from Revelation III", [("nt", "openbaring", 19, 1, 8)]),
    ("cant-engelen", "Heilig, heilig, heilig", "Holy, holy, holy",   # Marco 23 dec.: naam ingekort
     [("lxx", "jesaja", 6, 3, 3), ("nt", "lucas", 2, 14, 14), ("nt", "matteus", 21, 9, 9),
      ("nt", "openbaring", 4, 8, 8)]),                      # Openbaring 4 aan het eind (Marco 19 dec.)
]

# Marco 26 dec.: eenvoudige namen: delen uit één boek met Romeinse cijfers (zoals Openbaring), 'ode' waar het Grieks dat heeft
# (Ex. 15:1, Deut. 31:30), anders de soort tekst volgens het Grieks: gebed (προσευχή), zegening (εὐλογῶ/εὐλογητός), hymne (ὕμνος),
# lofprijzing (αἴνεσις), lied (ᾆσμα)
OT = [
    ("cant-mouses-zee", "Ode van Moyses bij de zee", "Ode of Moyses at the sea", [("lxx", "exodus", 15, 1, 19)]),
    ("cant-mouses-1", "Ode van Moyses I", "Ode of Moyses I", [("lxx", "deuteronomium", 32, 1, 21)]),
    ("cant-mouses-2", "Ode van Moyses II", "Ode of Moyses II", [("lxx", "deuteronomium", 32, 22, 43)]),
    ("cant-anna", "Gebed van Anna", "Prayer of Anna", [("lxx", "1-samuel", 2, 1, 10)]),
    ("cant-david", "Zegening van David", "Blessing of David", [("lxx", "1-kronieken", 29, 10, 13)]),
    ("cant-tobit-1", "Gebed van Tobit I", "Prayer of Tobit I", [("lxx", "tobit", 13, 1, 8)]),
    ("cant-tobit-2", "Gebed van Tobit II", "Prayer of Tobit II", [("lxx", "tobit", 13, 9, 18)]),
    ("cant-ioudith", "Lofprijzing van Judith", "Praise of Judith", [("lxx", "judit", 16, 2, 17)]),
    ("cant-wijsheid", "Gebed van Salomon", "Prayer of Salomon", [("lxx", "wijsheid", 9, 1, 12)]),
    ("cant-sirach", "Gebed van Jezus Sirach", "Prayer of Jesus Sirach", [("lxx", "sirach", 33, 1, 11), ("lxx", "sirach", 36, 17, 22)]),
    ("cant-wijngaard", "Lied van de wijngaard", "Song of the vineyard", [("lxx", "jesaja", 5, 1, 7)]),
    ("cant-esaias-12", "Zegening van Esaias", "Blessing of Esaias", [("lxx", "jesaja", 12, 1, 6)]),
    ("cant-esaias-26a", "Lied van de sterke stad", "Song of the strong city", [("lxx", "jesaja", 26, 1, 7)]),
    ("cant-esaias-26b", "Gebed van Esaias", "Prayer of Esaias", [("lxx", "jesaja", 26, 8, 20)]),
    ("cant-ezekias", "Gebed van Ezechias", "Prayer of Ezechias", [("lxx", "jesaja", 38, 10, 20)]),
    ("cant-esaias-42", "Hymne van Esaias", "Hymn of Esaias", [("lxx", "jesaja", 42, 10, 12)]),
    ("cant-ieremias-14", "Gebed van Jeremias", "Prayer of Jeremias", [("lxx", "jeremia", 14, 17, 21)]),
    ("cant-azarias", "Gebed van Azarias", "Prayer of Azarias", [("lxx", "daniel", 3, 26, 45)]),
    ("cant-gezegend", "Hymne van de drie jongemannen I", "Hymn of the three young men I", [("lxx", "daniel", 3, 52, 56)]),
    ("cant-drie-jongemannen", "Hymne van de drie jongemannen II", "Hymn of the three young men II", [("lxx", "daniel", 3, 57, 88)]),
    # Marco 21 dec.: heel Hooglied en Klaagliederen, in natuurlijke delen (Hooglied: tot elk refrein "I have charged you")
    ("cant-hooglied-1", "Hooglied I", "Song of Songs I",
     [("lxx", "hooglied", 1, 1, 17), ("lxx", "hooglied", 2, 1, 7)]),
    ("cant-hooglied-2", "Hooglied II", "Song of Songs II",
     [("lxx", "hooglied", 2, 8, 17), ("lxx", "hooglied", 3, 1, 5)]),
    ("cant-hooglied-3", "Hooglied III", "Song of Songs III",
     [("lxx", "hooglied", 3, 6, 11), ("lxx", "hooglied", 4, 1, 16), ("lxx", "hooglied", 5, 1, 1)]),
    ("cant-hooglied-4", "Hooglied IV", "Song of Songs IV",
     [("lxx", "hooglied", 5, 2, 16), ("lxx", "hooglied", 6, 1, 3)]),
    ("cant-hooglied-5", "Hooglied V", "Song of Songs V",
     [("lxx", "hooglied", 6, 4, 12), ("lxx", "hooglied", 7, 1, 14), ("lxx", "hooglied", 8, 1, 4)]),
    ("cant-hooglied-6", "Hooglied VI", "Song of Songs VI",
     [("lxx", "hooglied", 8, 5, 14)]),
    ("cant-klaagliederen-1", "Klaagliederen I", "Lamentations I",
     [("lxx", "klaagliederen", 1, 1, 22)]),
    ("cant-klaagliederen-2", "Klaagliederen II", "Lamentations II",
     [("lxx", "klaagliederen", 2, 1, 22)]),
    ("cant-klaagliederen-3", "Klaagliederen III", "Lamentations III",
     [("lxx", "klaagliederen", 3, 1, 66)]),
    ("cant-klaagliederen-4", "Klaagliederen IV", "Lamentations IV",
     [("lxx", "klaagliederen", 4, 1, 22)]),
    ("cant-klaagliederen-5", "Klaagliederen V", "Lamentations V",
     [("lxx", "klaagliederen", 5, 1, 22)]),
    ("cant-ionas", "Gebed van Jonas", "Prayer of Jonas", [("lxx", "jona", 2, 3, 10)]),
    ("cant-ambakoum", "Gebed van Ambakum", "Prayer of Ambakum", [("lxx", "habakuk", 3, 2, 19)]),
    ("cant-manasses", "Gebed van Manasses", "Prayer of Manasses", [("lxx", "gebed-van-manasse", 1, 1, 15)]),
]

# toon per canticle (keuze Marco 19 dec. 2026: voorstel versie 2, Claude-doc "Voorstel modi voor de nieuwe canticles");
# zonder toon: recto tono
TONEN = {
    # NT-cyclus
    "cant-engelen": "VII.3", "cant-onzevader": "VI", "cant-liefde": "IV.4",
    "cant-timotheos": "III.5", "cant-petros": "II.2", "cant-geloof": "I.5",   # toon voorgesteld door Claude 21 dec.
    "cant-openbaring-1": "VIII.5", "cant-openbaring-2": "VIII.5", "cant-openbaring-3": "VIII.5",   # één toon voor alle delen
    # NT buiten de cyclus
    "cant-romeinen-11": "VIII.3",
    # OT
    "cant-ionas": "I.3", "cant-tobit-1": "IV.5", "cant-tobit-2": "V.1",
    "cant-wijngaard": "IV.2", "cant-mouses-zee": "I.1", "cant-esaias-12": "VIII.2", "cant-esaias-26a": "V.2",
    "cant-esaias-26b": "VI", "cant-ezekias": "II.1",
    "cant-esaias-42": "V.1",
    "cant-ambakoum": "IV.1", "cant-ioudith": "VII.1", "cant-ieremias-14": "II.2",
    "cant-mouses-1": "I.8", "cant-mouses-2": "III.3", "cant-azarias": "II.1",
    "cant-gezegend": "VII.5", "cant-drie-jongemannen": "VIII.6", "cant-david": "I.4", "cant-anna": "VIII.4",
    "cant-manasses": "II.1", "cant-sirach": "III.6", "cant-wijsheid": "VIII.5",
    # Hooglied en Klaagliederen (Claude 21 dec., op verzoek van Marco "geef alle nieuwe canticles melodieën")
    "cant-hooglied-1": "VIII.1", "cant-hooglied-2": "V.2", "cant-hooglied-3": "VII.7", "cant-hooglied-4": "I.7",
    "cant-hooglied-5": "III.7", "cant-hooglied-6": "VIII.3",
    "cant-klaagliederen-1": "II.1", "cant-klaagliederen-2": "IV.6", "cant-klaagliederen-3": "VI",
    "cant-klaagliederen-4": "II.2", "cant-klaagliederen-5": "IV.7",
}

# Marco 16 dec.: een los "Amen" komt achter de vorige zangregel; de tekst ertussen vervalt (niet als rubriek).
# WEGLATEN: (boek, "h:v") -> begin dat stil vervalt, of "*" = hele vers vervalt.
# AANHANGEN: (boek, "h:v") -> tekst die achter het vorige gezongen vers komt.
WEGLATEN = {("openbaring", "7:11"): "*", ("openbaring", "7:12"): "Saying, Amen:",
            ("openbaring", "19:4"): "*", ("titus", "3:3"): "For "}   # Marco 24 dec.: begint bij "we ourselves also"
# WEGLATEN_EIND: (boek, "h:v") -> einde van het vers dat stil vervalt
WEGLATEN_EIND = {# Marco 23 dec.: Belijdenis van Petrus eindigt bij "should live unto righteousness" (de rest spreekt
                  # de lezer("s) aan met "ye").
                  ("1-petrus", "2:24"): ": by whose stripes ye were healed."}
AANHANGEN = {("openbaring", "7:12"): "Amen.", ("openbaring", "19:4"): "Amen; Alleluia."}
# VERVANG: (boek, "h:v") -> (oude tekst, nieuwe tekst), een stukje van het vers vervangen (Marco 23 dec.: "Who did no
# sin" -> "He who did not sin", zodat het vers op zichzelf kan staan nu vers 21 ervoor is weggelaten).
VERVANG = {("1-petrus", "2:22"): ("Who did no sin", "He who did not sin"),
           # Marco 29 dec.: Oden uit Openbaring I eindigt op de doxologie, met hetzelfde "Amen" als elders
           ("openbaring", "5:13"): ("for ever and ever.", "for ever and ever. Amen.")}

# Regelverdeling met de hand (Marco 19 dec., Belijdenissen aan Timotheüs): (boek, "h:v") -> de gezongen tekst met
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
    # Oden van Openbaring (Marco 21 dec.: lijnverdeling met de hand nagelopen; geen buigingen waar een eigen halfregel kan)
    ("openbaring", "4:8"): "Holy, holy, holy, LORD God Almighty, / which was, and is, and is to come.",
    ("openbaring", "4:11"): "Thou art worthy, O Lord, / to receive glory and honour and power: / for thou hast created all things, / "
                            "and for thy pleasure they are and were created.",
    ("openbaring", "5:9"): "Thou art worthy to take the book, and to open the seals thereof: / "
                           "for thou wast slain, and hast redeemed us to God by thy blood / out of every kindred, and tongue, / "
                           "and people, and nation;",
    ("openbaring", "5:10"): "And hast made us unto our God kings and priests: / and we shall reign on the earth.",
    ("openbaring", "5:12"): "Worthy is the Lamb that was slain / to receive power, and riches, and wisdom, / "
                            "and strength, and honour, / and glory, and blessing.",
    ("openbaring", "5:13"): "Blessing, and honour, and glory, and power, / be unto him that sitteth upon the throne, / "
                            "and unto the Lamb / for ever and ever. Amen.",
    ("openbaring", "7:10"): "Salvation to our God which sitteth upon the throne, / and unto the Lamb.",
    ("openbaring", "7:12"): "Blessing, and glory, and wisdom, and thanksgiving, / and honour, and power, and might, / "
                            "be unto our God / for ever and ever. Amen.",
    ("openbaring", "11:15"): "The kingdoms of this world are become the kingdoms of our Lord, and of his Christ; / "
                             "and he shall reign for ever and ever.",
    ("openbaring", "11:17"): "We give thee thanks, O LORD God Almighty, † which art, and wast, and art to come; / "
                             "because thou hast taken to thee thy great power, and hast reigned.",
    ("openbaring", "11:18"): "And the nations were angry, / and thy wrath is come, / and the time of the dead, that they should be judged, / "
                             "and that thou shouldest give reward unto thy servants the prophets, / "
                             "and to the saints, and them that fear thy name, small and great; / "
                             "and shouldest destroy them which destroy the earth.",
    ("openbaring", "19:1"): "Alleluia; Salvation, and glory, and honour, / and power, unto the Lord our God:",
    ("openbaring", "19:2"): "For true and righteous are his judgments: / for he hath judged the great whore, / "
                            "which did corrupt the earth with her fornication, / "
                            "and hath avenged the blood of his servants at her hand.",
    # NT-canticles nagelopen (Marco 21 dec.): buigingen alleen waar een halfregel anders te lang wordt
    ("matteus", "6:10"): "Thy kingdom come. / Thy will be done in earth, as it is in heaven.",
    ("matteus", "6:11"): "Give us this day / our daily bread.",
    ("johannes", "1:14"): "And the Word was made flesh, and dwelt among us, / (and we beheld his glory, "
                          "the glory as of the only begotten of the Father,) † full of grace and truth.",
    ("1-petrus", "2:23"): "Who, when he was reviled, reviled not again; / when he suffered, he threatened not; / "
                          "but committed himself / to him that judgeth righteously:",
    # Marco 23 dec.: 2 halfregels (één heel couplet) i.p.v. 3, nu het vers bij "righteousness" eindigt.
    ("1-petrus", "2:24"): "Who his own self bare our sins in his own body on the tree, / "
                          "that we, being dead to sins, should live unto righteousness.",
    ("matteus", "21:9"): "Hosanna to the son of David: / Blessed is he that cometh / in the name of the Lord; / "
                         "Hosanna in the highest.",
    ("romeinen", "16:25"): "Now to him that is of power to stablish you according to my gospel, / and the preaching of Jesus Christ, / "
                           "according to the revelation of the mystery, / which was kept secret since the world began,",
    ("hebreeen", "13:20"): "Now the God of peace, / that brought again from the dead our Lord Jesus, / "
                           "that great shepherd of the sheep, / through the blood of the everlasting covenant,",
    ("hebreeen", "13:21"): "Make you perfect in every good work to do his will, / working in you that which is wellpleasing in his sight, / "
                           "through Jesus Christ; to whom be glory / for ever and ever. Amen.",
    ("judas", "1:24"): "Now unto him that is able to keep you from falling, / and to present you faultless / "
                       "before the presence of his glory / with exceeding joy,",
    # NT-oden (Engels, KJV)
    ("lucas", "1:73"): "The oath which he sware / to our father Abraham,",
    ("lucas", "1:74"): "That he would grant unto us, † that we being delivered out of the hand of our enemies / "
                       "might serve him without fear,",
    ("lucas", "1:77"): "To give knowledge of salvation / unto his people by the remission of their sins,",
    ("matteus", "5:12"): "Rejoice, and be exceeding glad: for great is your reward in heaven: / "
                         "for so persecuted they the prophets which were before you.",
    ("kolossenzen", "1:16"): "For by him were all things created, / that are in heaven, and that are in earth, / "
                             "visible and invisible, / whether they be thrones, or dominions, or principalities, or powers: / "
                             "all things were created / by him, and for him:",
    ("kolossenzen", "1:20"): "And, having made peace through the blood of his cross, / by him to reconcile all things unto himself; / "
                             "by him, I say, / whether they be things in earth, or things in heaven.",
    # Hymne van het geloof (Hebreeën 11, Marco 21 dec.): zonder buigingen
    ("hebreeen", "11:4"): "By faith Abel offered unto God a more excellent sacrifice than Cain, / by which he obtained witness that he was righteous, / God testifying of his gifts: / and by it he being dead yet speaketh.",
    ("hebreeen", "11:5"): "By faith Enoch was translated that he should not see death; / and was not found, because God had translated him: / for before his translation he had this testimony, / that he pleased God.",
    ("hebreeen", "11:6"): "But without faith it is impossible to please him: / for he that cometh to God must believe that he is, / and that he is a rewarder / of them that diligently seek him.",
    ("hebreeen", "11:8"): "By faith Abraham, when he was called to go out into a place / which he should after receive for an inheritance, obeyed; / and he went out, / not knowing whither he went.",
    ("hebreeen", "11:11"): "Through faith also Sara herself received strength to conceive seed, / and was delivered of a child when she was past age, / because she judged him faithful / who had promised.",
    ("hebreeen", "11:12"): "Therefore sprang there even of one, and him as good as dead, / so many as the stars of the sky in multitude, / and as the sand / which is by the sea shore innumerable.",
    ("hebreeen", "11:19"): "Accounting that God was able to raise him up, even from the dead; / from whence also he received him in a figure.",
    ("hebreeen", "11:21"): "By faith Jacob, when he was a dying, blessed both the sons of Joseph; / and worshipped, leaning upon the top of his staff.",
    ("hebreeen", "11:22"): "By faith Joseph, when he died, made mention of the departing of the children of Israel; / and gave commandment concerning his bones.",
    ("hebreeen", "11:23"): "By faith Moses, when he was born, was hid three months of his parents, / because they saw he was a proper child; / and they were not afraid / of the king’s commandment.",
    ("hebreeen", "11:32"): "And what shall I more say? / for the time would fail me to tell of Gedeon, / and of Barak, and of Samson, and of Jephthae; / of David also, and Samuel, and of the prophets:",
    ("hebreeen", "11:34"): "Quenched the violence of fire, escaped the edge of the sword, / out of weakness were made strong, / waxed valiant in fight, / turned to flight the armies of the aliens.",
    ("hebreeen", "11:35"): "Women received their dead raised to life again: / and others were tortured, not accepting deliverance; / that they might obtain / a better resurrection:",
    ("hebreeen", "11:38"): "(Of whom the world was not worthy:) / they wandered in deserts, and in mountains, and in dens and caves of the earth.",
    ("1-timoteus", "3:16"): "God was manifest in the flesh, / justified in the Spirit, / seen of angels, / "
                            "preached unto the Gentiles, / believed on in the world, / received up into glory.",
    # Marco 24 dec.: zeer korte opsommingen (4+ parallellen) samengevoegd tot een redelijke minimumlengte
    # per halfregel, i.p.v. één woord per halfregel.
    ("titus", "3:3"): "We ourselves also were sometimes foolish, disobedient, deceived, serving divers lusts and pleasures, / "
                      "living in malice and envy, hateful, and hating one another.",
    ("titus", "3:5"): "Not by works of righteousness which we have done, but according to his mercy he saved us, / "
                      "by the washing of regeneration, and renewing of the Holy Ghost;",
    ("titus", "3:7"): "That being justified by his grace, / we should be made heirs according to the hope of eternal life.",
}

# de bestaande oden in de NT-cyclus (Nederlandse pagina in docs/oden/, Engelse in docs/en/psalms/)
BESTAAND = {
    "zaligsprekingen": ("Zaligsprekingen", "The Beatitudes"),
    "ode-mariam": ("Ode van Maria", "Ode of Mary"),
    "ode-zacharias": ("Ode van Zacharias", "Ode of Zacharias"),
    "ode-sumeon": ("Ode van Symeon", "Ode of Symeon"),
    "ode-filippenzen": ("Filippenzen-belijdenis", "Philippians confession"),
    "ode-kolossenzen": ("Kolossenzen-belijdenis", "Colossians confession"),
}

# de NT-cyclus van 20, in deze volgorde (dag 1 = de eerste)
CYCLUS = ["ode-mariam", "ode-zacharias", "ode-sumeon", "cant-engelen", "zaligsprekingen", "cant-onzevader",
          "cant-liefde", "ode-filippenzen", "ode-kolossenzen", "cant-timotheos", "cant-petros",
          "cant-openbaring-1", "cant-openbaring-2", "cant-openbaring-3"]   # keuze Marco 16 dec. (+ Lied van de engelen);
                               # Openbaring sinds 26 dec. in twee delen, sinds 29 dec. in drie (I, II en III);
                               # Christus ons Pascha verwijderd (Marco 23 dec.)

ALLE = NT + OT

# De doxologie Openb. 5:13 staat weer aan het eind van elk NT-gezang (Marco 27 dec.; weg sinds 21 dec.), behalve waar dat
# vers al in het gezang zelf staat
ZONDER_DOXOLOGIE = {"cant-openbaring-1"}

# Marco 21 dec.: in deze canticles geen verhalende zinnen als rubriek, maar alleen wie er zingt ("The great multitude:");
# verzen die helemaal verhaal zijn vervallen. Geen kop per hoofdstuk: het eerste vers van elk hoofdstuk krijgt "h:v".
# slug -> {(boek, "h:v"): wie zingt}
ZANGERS = {
    "cant-openbaring-1": {
        ("openbaring", "4:8"): "The four beasts:",
        ("openbaring", "4:11"): "The four and twenty elders:",
        ("openbaring", "5:9"): "The four beasts and the four and twenty elders:",
        ("openbaring", "5:12"): "Many angels:",
        ("openbaring", "5:13"): "Every creature:",
    },
    "cant-openbaring-2": {
        ("openbaring", "11:15"): "Great voices in heaven:",
        ("openbaring", "11:17"): "The four and twenty elders:",
        ("openbaring", "15:3"): "They that had gotten the victory over the beast:",
    },
    "cant-openbaring-3": {
        ("openbaring", "19:1"): "Much people in heaven:",
        ("openbaring", "19:5"): "A voice out of the throne:",
        ("openbaring", "19:6"): "The great multitude:",
    },
    # Marco 23 dec.: kort wie zingt, i.p.v. de volledige verhalende zin (LXX Jes. 6:2 noemt serafs, geen cherubs;
    # Luk. 2:13 "a multitude of the heavenly host"; Mt. 21:9 "the multitudes").
    "cant-engelen": {
        ("jesaja", "6:3"): "The seraphim:",
        ("lucas", "2:14"): "The angels:",
        ("matteus", "21:9"): "The multitude:",
        ("openbaring", "4:8"): "The four beasts:",
    },
}
# geen kop per hoofdstuk, maar "h:v" bij het eerste vers van elk hoofdstuk (Marco 21 dec.)
HV = set(ZANGERS) | {f"cant-hooglied-{i}" for i in range(1, 7)}


# Verhalende woorden worden niet gezongen (Marco 16 dec.): ze staan als rubriek (cursief, niet gezongen) boven het vers.
# (boek, "h:v") -> (begin, eind): begin/eind = letterlijke tekst aan het begin/eind van het vers die niet gezongen wordt;
# "*" als begin = het hele vers is verhaal.
VERTELLING = {
    ("1-korintiers", "5:7"): ("Purge out therefore the old leaven, that ye may be a new lump, as ye are unleavened. For even", ""),
    ("1-timoteus", "3:16"): ("And without controversy great is the mystery of godliness:", ""),
    ("2-timoteus", "2:11"): ("It is a faithful saying:", ""),
    ("titus", "3:8"): ("*", ""),   # niet gezongen; ingekort in RUBRIEK_KORT
    ("hooglied", "1:1"): ("*", ""),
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
    ("openbaring", "15:3"): ("And they sing the song of Moses the servant of God, and the song of the Lamb, saying,", ""),
    ("openbaring", "19:1"): ("And after these things I heard a great voice of much people in heaven, saying,", ""),
    ("openbaring", "19:3"): ("And again they said,", ""),
    ("openbaring", "19:5"): ("And a voice came out of the throne, saying,", ""),
    ("openbaring", "19:6"): ("And I heard as it were the voice of a great multitude, and as the voice of many waters, and as "
                            "the voice of mighty thunderings, saying,", ""),
}

# RUBRIEK_KORT: (boek, "h:v") -> kortere rubriek voor een vers dat in VERTELLING helemaal verhaal ("*") is
# (Marco 27 dec.: van Titus 3:8 alleen "This is a faithful saying", vóór 3:3-7).
RUBRIEK_KORT = {("titus", "3:8"): "This is a faithful saying:"}

NAMEN_NL = {"johannes": "Johannes", "romeinen": "Romeinen", "1-korintiers": "1 Korinthiërs", "efeziers": "Efeziërs",
            "1-timoteus": "1 Timotheüs", "2-timoteus": "2 Timotheüs", "titus": "Titus", "hebreeen": "Hebreeën",
            "1-petrus": "1 Petrus", "1-johannes": "1 Johannes", "openbaring": "Openbaring", "judas": "Judas", "lucas": "Lukas", "matteus": "Mattheüs",
            "exodus": "Exodus", "deuteronomium": "Deuteronomium", "1-samuel": "1 Koninkrijken", "1-kronieken": "1 Aanvullingen",
            "tobit": "Tobit", "judit": "Judith", "wijsheid": "Wijsheid", "sirach": "Sirach", "jesaja": "Esaias",
            "jeremia": "Jeremias", "ezechiel": "Jezechiël", "daniel": "Daniël", "jona": "Jonas", "habakuk": "Ambakum",
            "gebed-van-manasse": "Gebed van Manasses", "hooglied": "Hooglied", "klaagliederen": "Klaagliederen"}
NAMEN_EN = dict(NAMEN_NL, romeinen="Romans", efeziers="Ephesians", hebreeen="Hebrews", openbaring="Revelation", lucas="Luke", matteus="Matthew",
                deuteronomium="Deuteronomy", wijsheid="Wisdom", hooglied="Song of Songs", klaagliederen="Lamentations", **{"1-korintiers": "1 Corinthians", "1-samuel": "1 Kingdoms",
                "1-kronieken": "1 Supplements", "gebed-van-manasse": "Prayer of Manasses",
                "johannes": "John", "1-timoteus": "1 Timothy", "2-timoteus": "2 Timothy", "1-petrus": "1 Peter", "1-johannes": "1 John", "judas": "Jude"})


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


def _letters():
    """Klaagliederen: de Hebreeuwse letter vooraan een vers ("Aleph.") wordt een rubriek, zoals in Psalm 118."""
    import os
    pad = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bronnen", "engels", "lxx", "klaagliederen.txt")
    for line in open(pad, encoding="utf-8"):
        if "\t" in line:
            ref, t = line.split("\t", 1)
            m = __import__("re").match(r"^([A-Z][a-z]{1,6}\.)\s", t)
            if m and m.group(1)[:-1] in LETTERNAMEN:
                VERTELLING[("klaagliederen", ref)] = (m.group(1), "")


LETTERNAMEN = {"Aleph", "Beth", "Gimel", "Daleth", "He", "Vau", "Zain", "Heth", "Teth", "Jod", "Chaph", "Lamed", "Mem",
               "Nun", "Samech", "Ain", "Phe", "Tsade", "Koph", "Rechs", "Rhechs", "Chsen", "Thau"}
_letters()
