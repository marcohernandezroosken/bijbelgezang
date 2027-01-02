# CLAUDE.md — Bijbelgezang

Projectsamenvatting voor volgende Claude-sessies. Lees dit eerst.

## Wat is dit
Een **meezing-site** voor **de 151 psalmen** (Septuaginta-telling) en **de geestelijke
liederen / odes**. Alle tekst komt uit de Schrift. Elke psalm is een HTML-pagina waar
de gebruiker meezingt: de tekst licht lettergreep voor lettergreep op terwijl de toon
klinkt (Web Audio), met de pointering (noten) boven/onder de tekst en de gegraveerde
toonformule (notenbalk) erboven. Live op GitHub Pages (domein `bijbelgezang`).

Repo: `marcohernandezroosken/bijbelgezang`. Eigenaar/gebruiker spreekt Nederlands;
UI-teksten en commits in het Nederlands.

## Structuur
```
psalmpoint.py      de zetter (zie uitvoerige docstring bovenin)
build.py           bouwt de hele site naar docs/
requirements.txt   reportlab (PDF+noten), music21 + showscore (notenbalk via OSMD, inline)
bronnen/psalm<N>.txt   bronbestanden; <N> = LXX-nummer (bv. psalm11.txt = LXX 11 / MT 12)
bronnen/modi.txt   de modi (psalmtonen) centraal: modus, intonatie, reciteertoon, mediatie, slot
bronnen/<ode>.txt  hymnes/odes; bestandsnaam = 3e veld in `ODES` (build.py), bv. ode-kolossenzen
tekst/             DE BRON VAN DE VERTALING (Marco 9 dec. 2026; notatie in tekst/LEESMIJ.md, parser tools/tekstbron.py):
  <boek>.md, psalmen/psalm<NNN>.md   eenvoudige tekst die Marco bewerkt (ook op github.com), geen pointering
  engels/<naam>.md   alleen de regelverdeling van een Engels canticle (Marco 29 dec.: enter = volgende helft van de melodie, lege
                   regel = melodie opnieuw, `+` = doorgaan op dezelfde helft, ook over een versgrens); gaat voor `INDELING` in
                   tools/cantica.py; `regelbestanden` in tools/brenton_psalmen.py. Dezelfde regels gelden voor heel tekst/
                   (`roles` in tools/latex2bron.py: per blok tussen lege regels, niet meer per vers)
.github/workflows/taalcontrole.yml  bij een push naar tekst/: tools/taalcontrole.py (hunspell-nl + woorden.txt/regels.txt in
                   tools/taalcontrole/) meldt spelling, vaste vertaalkeuzes, accenten in namen, Die/die, d/t, opmaak en
                   versnummers in de job summary; verandert niets, blokkeert niets (Marco 9 dec.)
.github/workflows/bouw.yml  bij een push naar main (tekst/, tools/, *.py, latex-opmaak): build.py draaien en
                   bronnen/, docs/, latex/, notenbalk/ terugcommitten (github-actions[bot]); Pages publiceert daarna
latex/             de PDF-documenten (LuaLaTeX):
  boeken/<boek>.tex, boeken/psalmen/psalm<NNN>.tex   GEGENEREERD uit tekst/ (controleregel bovenaan)
  bijbel.tex, psalmboek.tex, opmaak/   de twee PDF-documenten (LuaLaTeX)
  gen/               gegenereerd voor het psalmboek (tools/psalmboek.py), niet bewerken
  oud/               de oude Anglican-chant-LaTeX (psalmen.tex, cantica.tex, ...), alleen naslag
tools/latex2bron.py  tekst/ -> latex/boeken/ + bronnen/*.txt + bronnen/bijbel/*.txt, met automatische pointering
                   (palmer.py); build.py roept het zelf aan. Weigert als een bron met de hand is bewerkt
                   (controleregel bovenaan elke bron).
tools/psalmboek.py   bronnen -> latex/gen/gezangen.tex (vet/cursief/rode streep zoals de site) + notenbalk-PDF's
tools/maak_pdf.py    alles: latex2bron, psalmboek, lualatex -> docs/bijbel.pdf, docs/psalmboek.pdf
tools/bron2latex.py, tools/latex2tekst.py  eenmalige omzettingen (8 en 9 dec.); niet meer nodig
build.py           ÉÉN HANDELING: tekst -> latex + bronnen -> site -> PDF's (als lualatex er is)
tools/punteer.py   geeft een recto-tono-bron een modus + mechanische pointering
                   (`python3 tools/punteer.py bronnen/psalm16.txt III.5 VII.7`)
tools/tex2bron.py  VEROUDERD (oude LaTeX in latex/oud/); alleen nog als bibliotheek (point_line) gebruikt
docs/              GitHub Pages-root (committen!)
  index.html         landingspagina 'Bijbelgezang': rooster (151 psalmen) + lijst 'Hymnes en odes'
  psalmen/psalm<N>.html   de meezing-pagina per psalm (ENIGE gepubliceerde HTML-vorm)
  oden/<ode>.html         idem per hymne/ode (alleen als bronnen/<ode>.txt bestaat)
  psalmen.pdf        één gecombineerde PDF van alle psalmen (doorlopend, geen pagina-einde per psalm)
notenbalk/psalm<N>.svg  de OSMD-notenbalk van de website, uitgelezen door tools/notenbalk.js
                   (Playwright) tijdens build.py; de PDF zet die als vector (svglib) bovenaan
                   elke psalm. Zonder Playwright: bestaande SVG's; zonder SVG: de eigen PDF-notenbalk.
  .nojekyll
```

## Bijbel-pagina (gewone, niet gezongen teksten)
`bijbel.py` (aangeroepen door `build.py`) zet `bronnen/bijbel/<slug>-<hoofdstuk>.txt` om naar
`docs/bijbel/<slug>-<hoofdstuk>.html` plus `docs/bijbel/index.html`: een browser per boek met alle
hoofdstuknummers (beschikbare rood en klikbaar, de rest grijs), zoekveld op boeknaam, per hoofdstuk
vorige/volgende, een hoofdstukstrook, voetnoten onderaan. Boeken en aantallen hoofdstukken: `BOOKS` in
bijbel.py (Griekse boeknamen Matthaios, Markos, Loukas, Joannes, Jakobos, Petros, Joudas, Timotheos, Titos, Filemon, keuze Marco 7 dec.; slugs/URL's ongewijzigd; oude namen werken via `ALIAS` en in het zoekveld; Korintiërs enz. blijven) (psalmen in LXX-telling, `hoofdstuk: 116 (117)`). Formaat: elke bronregel = weergaveregel,
lege regel = alinea, inspringen = poëzie, `[12]` vers, `*..*` cursief, `{..}` OT-citaat (kleinkapitaal),
`[^..]` voetnoot, `[@..]` verwijzing. Dit formaat wordt nu gegenereerd uit latex/boeken/ (tools/latex2bron.py);
het oude tools/tex2bijbel.py (vervangt 'ulieden'/'jullie' door 'u allen' (sinds 27 dec. juist 'ulieden'), Heere door Heer, Jezus door Jesous) is verouderd.
Liturgie-fragmenten (Matt 6, Joh 6, 1 Kor 11, Num 6) staan er als losse hoofdstukken; Ps 116 (117) is een gezongen psalm
(V.1, uit de liturgie). Alle gezongen psalmen staan ook als leestekst in de browser (`from_psalter`).
De odes/cantica (`ODES` in build.py) staan ook op hun bijbelplaats (`from_ode`, plaats uit `heading:`,
bv. Lukas 1:46–55 -> Lucas 1); meerdere bronnen voor één hoofdstuk worden samengevoegd (`merge`, Lucas 1 =
Mariam + Zacharias), met per stuk een link "Zing mee: <naam>". **Eén bron per tekst:** hetzelfde vers in
twee bronnen geeft een bouwfout. De vertaling pas je aan in **tekst/** (Marco 9 dec.: eenvoudige tekst is leidend); `latex/boeken/`, `bronnen/*.txt` en
`bronnen/bijbel/*.txt` zijn gegenereerd door tools/latex2bron.py (niet met de hand bewerken; het script
stopt als een bron na het genereren veranderd is). Kop-gegevens van een psalm/ode (toon, alternatief,
pointering, plechtig, psalmgewijs, transpose) staan als `sleutel: waarde` onder de kop in tekst/.
**Voorlezen:** `tools/voorlezen.py <stem.onnx> "<bronvermelding>"` spreekt per hoofdstuk een mp3 in met Piper
(`docs/bijbel/audio/`, alleen gewijzigde hoofdstukken, hash in `index.json`; bronvermelding in `STEM.txt`); een
hoofdstuk met mp3 krijgt een speler onder de titel. Gekozen stem (6 dec. 2026): Piper nl_NL ronnie (medium), model in de GitHub-release `stem-ronnie` (mls_5809 haperde). Namen worden voor de stem fonetisch gespeld (`UITSPRAAK` in voorlezen.py), de titel wordt niet voorgelezen.
Elke psalm- en odepagina linkt in de tekst, boven vers 1 (zoals "Zing mee" in de Voorleesbijbel), naar zijn bijbelplaats ("Luister in Voorleesbijbel", `nav["read"]` uit build.py).
Namen (keuze Marco 6 dec.): beginpagina "Bijbelse gezangen", Bijbel-browser "Septuaginta Voorleesbijbel". Psalmpagina's hebben
geen ondertitel (heading) meer; het bijbelse opschrift (`psalmtitle`) staat rood en klein boven vers 1 (`.psalmtitle.intext`).
Autoplay in de Voorleesbijbel (`READ_JS` in bijbel.py, `#readAuto`, `bg_read_autoplay`): na de mp3 laadt het volgende hoofdstuk op dezelfde pagina en speelt verder.

## Bouwen
`python3 build.py` doet alles, ook de PDF's (Bijbel + psalmboek; LuaLaTeX, fonts-texgyre, librsvg2-bin).
Alleen de PDF's: `python3 tools/maak_pdf.py`. GitHub Actions doet het bij elke push (bouw.yml).
```bash
pip install -r requirements.txt
python3 build.py            # extra opties worden doorgegeven: --style numbers --size 12 ...
```
`build.py` globt `bronnen/psalm*.txt`, rendert per psalm de meezing-HTML
(`render_sing_html`) naar `docs/psalmen/`, bouwt de gecombineerde PDF
(`render_combined_pdf`) en schrijft `docs/index.html`.
Let op: de gewone (niet-meezing) `render_html` wordt NIET meer gebruikt in de site;
de meezing-versie is de hoofdvorm. `render_html`/enkel-`render_pdf` bestaan nog in de code.

## Invoerformaat (kort; volledige uitleg in psalmpoint.py)
Header `sleutel: waarde`, dan genummerde verzen. Voorbeeld: `bronnen/psalm11.txt`.
- `toon: III.1` = de modus; intonatie, reciteertoon, mediatie en slot komen dan uit
  `bronnen/modi.txt` (en de ondertitel wordt "Toon III.1"). Zo staan de noten van elke modus
  op één plek. **Keuzeknop bovenaan** (Marco 8 dec.): `alternatief: I.1` (of meer tonen) in de kop = Palmers andere keuze of de eigen keuze van Marco; build.py (`melodieen`/`variant`) maakt per extra toon een pagina `psalm<N>-<toon>.html`, opnieuw gepointeerd met tools/palmer.py (de bron blijft zoals hij is), en zet bovenaan knoppen "Toon I.4 | Toon I.1" (`keuze_html`). De knoppen zijn VERBORGEN voor gewone bezoekers (Marco 8 dec.: alleen om zelf uit te proberen; bezoekers zien gewoon "Toon ..."): `?keuze=aan` achter een psalm-URL zet ze aan (onthouden in `bg_keuze_aan`), `?keuze=uit` weer uit. Alleen als ze aanstaan wordt de keuze onthouden (`bg_keuze_psalm<N>`): de standaardpagina springt dan meteen door (`keuze_head`), autoplay laadt ook de gekozen variant. Psalm 5 staat sinds 8 dec. op VIII.2 (keuze Marco). Nu bij psalm 1, 2, 3, 5, 7, 9, 11, 12, 14, 16, 17, 33, 94, 97, 104, 116 (opties uit het modi-overzicht). `toon:` samen met `intonation:`/`mediation:`/`ending:`/`reciting note:` geeft
  een fout; een onbekende modus ook. Overzicht van Palmers modus-suggesties per psalm: het
  Claude-document "Modi-overzicht Bijbelgezang (Sarum, Palmer)".
- Zonder `toon:` kan het nog los: `reciting note:` (= `tenor:`) de eigen reciteertoon van de toon; `transpose: G` voor alle psalmen.
- `intonation:` noten op de EERSTE lettergrepen van vers 1.
- `mediation:` / `ending:` de formules, ALLEEN in de header (geen `=>` meer; geeft een fout).
  In de tekst alleen scheidingstekens (nooit afgedrukt), ook midden in een woord:
  `|` = volgende noot van de formule, `=` = zelfde noot als de vorige (verlenging),
  `||` = sla een formulenoot over, `/` = splits alleen (geen noot). De formule begint bij het eerste scheidingsteken van
  de (laatste pauze-deel van de) halfregel en loopt van links naar rechts; houdt de tekst
  eerder op, dan vallen de slotnoten weg (abruptus impliciet). Scheidingstekens in de
  woorden van de intonatie splitsen alleen (`Ge|luk|zalig`).
  Rollen wisselen af over het HELE gezang (ook over versnummers heen, bv. Kol. 1:19/20):
  1e gemarkeerde halfregel = mediatie (krijgt `*`), 2e = slot, enz. Ongemarkeerde regels =
  recitatie en tellen niet mee (psalm14 v.3/4); zo'n regel hoort bij de halfregel eronder en
  krijgt altijd een † aan het eind (automatisch als de bron er geen pauze heeft). Zonder mediation/ending in de header:
  recto tono (alles op de reciteertoon) en elke regel telt als halfregel, behalve een regel
  die eindigt op `*`/`†`: die loopt door in de volgende (ook over een versnummer, Luk. 1:73/74).
- `*` en `†` = pauze in de halfregel (beide gedrukt als †); na ELKE pauze begint een nieuwe
  weergaveregel op dezelfde inspringing (het gedrukte `*` na de mediatie geeft het slot op niveau 1).
- Inspringing (`song_layout`) volgt de zang over het hele gezang: een mediatie-halfregel begint
  tegen de kantlijn, een slot-halfregel op niveau 1 (na de mediatie wordt dus altijd teruggesprongen,
  wat de mediatie zelf ook deed). Loopt de zang over een versnummer heen (vers begint met een slot,
  of de vorige regel eindigde op een pauze), dan vervalt de witruimte tussen die verzen (`verse join`).
- `~ Diapsalma` = rubriek (cursief na het vers erboven, niet gezongen).
- `§ Romans 6` = kop boven een stuk (`.perikoop`, klein kapitaal, rood); tools/brenton_psalmen.py zet die bij een canticle uit meer hoofdstukken bij elke hoofdstukwissel, de verzen houden dan alleen hun nummer; de kop noemt alleen boek en hoofdstuk (Marco 19 dec.).
- Rode verteltekst (rubriek of opschrift) in canticles begint met het versnummer (`~ 15 This is a faithful saying, ...`); heeft het gezongen vers eronder hetzelfde nummer, dan toont parse_file het daar niet nogmaals (Marco 19 dec.; niet bij een letterkop van één woord zoals `~ 1 Alf`).
- Staff/formule bovenaan komt uit `mediation:`/`ending:` in de header als die er staan.

## Psalm 1–10 (uit LaTeX)
Tekst letterlijk uit `latex/psalmen.tex` (geen vertaalwijzigingen). Pointering volgens de
Sarum-keuzes van de gebruiker: chanta/chantc = mediatie, chantb/chantd = slot; tex2bron
markeert de laatste X lettergrepen (X = aantal neumen) met `|`, dus precies één noot per
lettergreep; `=`/`||` voegt de gebruiker zelf toe waar nodig.
`\chantpauze` = `*`, met `\chantparlong/short` = `†`; `\gloria` -> doxologie Op. 5:13.
(Historisch; nu komt alles uit tekst/ via tools/latex2bron.py.)

## Sarum-modi (Palmer) en open keuzes
`bronnen/modi.txt` bevat alle modi uit Palmers Table of Tones (neumen-extractie dec. 2026).
De gebruiker koos op 5 dec. 2026 per twijfelgeval (commentaar `gekozen:` in modi.txt): bij
I.1, I.2, II.2, IV.6 en VIII.5 Palmers lezing (de oude eigen invoer staat erachter als "was").
De TOONKEUZE per psalm voor 1–15 is van de gebruiker zelf: niet aanpassen.
**Standaardtoon voor alle 150 psalmen** (Marco 11 dec.; sinds 20 dec. automatisch voor een psalm in tekst/ zonder `toon:`, met `pointering: palmer` en `transpose: G`, `standaard_meta` in tools/tekstbron.py; `toon: recto tono` = zonder melodie): `standaardtonen.md` (Palmers opties; criteria: geen gelijk slot bij
opeenvolgende psalmen, evenwicht over de modi, liefst geen gelijk slot binnen 5 psalmen). Nieuwe psalmen krijgen die toon als `toon:`.
Psalm 16, 17 en 97 zijn daarop omgezet (VII.7, V.2, VI; de oude toon is nu `alternatief:`).
Psalmen 16–18, 24, 33, 94, 97, 104 kregen Palmers eerste keuze; psalm 118 (uit
`latex/psalm17-118.tex`, v. 1–24, letterkoppen als rubriek `~ 2 Beth`; `~` vóór vers 1 = `lead_rubrics`)
heeft voorlopig Palmers keuze III.5 (TONEN[118] in tex2bron; de afdelingen hebben bij Palmer eigen, onleesbare suggesties);
psalm 39 heeft toon VI (Palmer, opgegeven door Marco 6 dec.). Odes (keuze gebruiker 5 dec. 2026): Máriam VIII.1,
Zacharias II.1, Sumeon III.1, Zaligsprekingen I.1; 'Filippenzen-hymne' VII.1 en 'Kolossenzen-hymne'
VIII.1 (keuze Marco 6 dec. uit voorstellen; tonen nooit zelf doorvoeren, eerst voorstellen)
(cantica uit LaTeX via CANTICA_TONEN in tex2bron, de andere via tools/punteer.py).
Wijzigt het aantal noten van een modus, dan moet de pointering mee (aantal `|`).
**II.1-nl** (Marco 9 dec., POINTERING.md § 10): Nederlandse klemtoon in het slot van II.1 (bij G: F accent, D verplicht, E mag weg; eindklemtoon krijgt de E); standaard bij psalm 6, 24 en Zacharias psalmgewijs. III/VII-nl en de Byzantijnse tonen zijn teruggedraaid (branch `natuurlijke-klemtoon`). Psalm 12 (met de hand) en de plechtige vorm blijven Palmer.
**`-nk`** (Marco 10 dec., POINTERING.md § 11): proef met het accent op de stijgende noten (`stijgend` in psalmpoint.py, `plaats_nk` in tools/palmer.py); build.py zet bij elke psalm/ode met `toon:` automatisch een extra devmodus-keuze `Toon <toon>-nk` (`psalm<N>-<toon>-nk.html`); herhaalde noten (`=`) zijn daar wit. Standaardpagina's en bronnen ongewijzigd.
**Pointing nalopen of verbeteren: lees eerst `POINTINGMANIFEST.md` (Marco 26 dec.: al zijn voorkeuren; nieuwe feedback daar bijschrijven). Vertaalkeuzes: `VERTAALMANIFEST.md`.** **Pointering: zie `POINTERING.md`** (Palmers regels in onze notatie, werkwijze per halfregel, controle). Grenzen (6 dec.): kort woordje op het accent mag, hooguit één extra lettergreep per noot (POINTERING.md § 4.4). Alle bronnen behalve
Mariam/Zacharias (met de hand) zijn gezet met `tools/palmer.py`; psalm 11–14 sinds 13 dec. ook (Marco), zijn oude eigen pointering staat in `bronnen/eigen/psalm<N>.txt` en wordt door build.py (`melodieen`) een devmodus-keuze "Eigen (<toon>)" op `psalm<N>-eigen.html` (niet gegenereerd, volgt tekstwijzigingen niet)
(`pointering: palmer` in de kop; klemtoon-uitzonderingen in `tools/klemtoon.txt`, hoofdletters = klemtoon). **Eigen `|` in tekst/** (Marco 12 dec., POINTERING.md § 12): één `|` in een halfregel = daar begint de formule (ook midden in een woord); vanaf daar één noot per lettergreep (13 dec.: te kort = laatste noten weg, te lang = laatste noot herhaald, `vast_begin`); losse `+` in tekst/ = `†`; **Standaard sinds 13 dec.: de VERSIMPELDE pointering** (POINTERING.md § 14, `begin_versimpeld`): één noot per lettergreep, alleen de eerste noot is accent (13 dec. avond), voorkeur: precies > 1 erbij > 1 weg > 2 erbij; 18 dec. (Marco): formules > 2 noten liever 2 erbij (2,0) dan 1 weg (2,6), lidwoord e.d. op de eerste noot 1,5 (18 dec. avond; was 2,8); korte formules (1-2 noten) vaker 1 weg naar de laatste klemtoon (0,4) (POINTERING.md § 14); geen herhaalde noot binnen een melisme (Marco 20 dec.: III.5 (B-A-A) -> (B-A), ook I.8 en IV.2; `zonder_herhaling`/`versimpel_melismen` in psalmpoint.py, bij het renderen van de versimpelde pagina's; modi.txt en Palmers pagina's ongewijzigd); geen vet (site en PDF), accentstreepje alleen op de eerste noot; Palmers pointering staat in `bronnen/palmer/` en op `<naam>-palmer.html`, te kiezen in het instellingenmenu ("Pointing", zo heet het in de site, `bg_pointering`, `pt_head`/`pt_menu` in psalmpoint.py); in de notenbalk bovenaan: herhaalbare noten als open halve noot, weglaatbare tussen haakjes, per pointing (`stijl_marks`, POINTERING.md § 14); regels zonder `|` gaan automatisch. **26 dec. (Marco): de reciteernoot nooit overslaan tenzij onvermijdelijk; een te kort vers krijgt een † en hoort bij het vers erna (POINTERING.md § 14); handmatige regelverdeling Engelse psalmen: `INDELING` in tools/brenton_psalmen.py.** Psalm 1 en 11 hadden Marco's eigen `|`; sinds 13 dec. (avond) ook automatisch, zijn versies staan in `archief/eigen-pointing/` (niet gebouwd). Daarnaast
`tools/controleer_pointering.py` (meldt accent op zwakke woordjes en `=` waar Palmers open noot op de volgende noot ligt).
Máriam (Magnificat) en Zacharias (Benedictus) hebben `plechtig: ja`: intonatie en mediatie uit `II-plechtig` /
`VIII-plechtig` in modi.txt (Palmer p. 276–278; het woord 'plechtig' staat niet op de pagina), intonatie in elk vers (begin van elke mediatie-halfregel); `fit_intro`
neemt de hele intonatie, of de eerste twee noten op één lettergreep als er één te weinig is, of laat hem weg.
`/` splitst alleen een woord (geen noot); in die odes zijn alle `|` na de intonatie formulenoten (`strict`).
`psalmgewijs: standaard` (Máriam, Zacharias; Marco 8 dec.): de standaardpagina is psalmgewijs (dezelfde toon zonder `plechtig`, gepointeerd met tools/palmer.py), de plechtige vorm staat op `<ode>-plechtig.html` (knop Psalmgewijs | Plechtig). `psalmgewijs: ja` = plechtig blijft standaard, psalmgewijs als tweede knop.
Palmers sierlijker B&M-intonatie bij toon VII = (C-B)(C-D) D; bij toon III nog onbekend.

## Belangrijke ontwerpkeuzes (niet terugdraaien zonder reden)
- **Transpositie = echte transpositie in halve tonen** (`transpose_delta`, `step_to_midi`,
  `true_pitch_name`). GEEN opgelegde toonsoort. Intervallen blijven
  exact behouden, dus het klinkt gelijk aan het origineel, alleen hoger/lager. Voortekens
  volgen uit de transpositie en staan als voortekening na de G-sleutel (`key_fifths_of`, keuze gebruiker 6 dec.; botst een noot ermee, dan weer bij de noten) (C-toon→G houdt F♯; A-toon→G krijgt natuurlijke F + een E♭).
  De oude `key_fifths`/`alteration` worden niet meer gebruikt (reden: ze sharpten modale
  tonen waarvan de reciteertoon niet de grondtoon is). Toonhoogte-selector: diatonische
  opties −4..+4, `baseM` = getransponeerde reciteertoon; de optie die terug op de
  eigen reciteertoon valt reproduceert de oorspronkelijke toon noot voor noot.
- **Zangtempo Nederlands** (Marco 26 dec.; `zangtempo_nl` in psalmpoint.py): alle Nederlandse gezangen volgen het tempo uit zijn eigen opname van Psalm 1, op tempostap 4 alles 10% trager (`TEMPO_NL`): elke gereciteerde lettergreep even lang, 0,268 s zoals gezongen (`REC_NL`; Marco 27 dec.: ongeacht aantal letters of woordlengte; was als spraak, 0,13–0,45 s), formulenoot 0,36 (mediatie) / 0,41 s (slot), slotlettergreep 1,06 / 1,25 s, adem 2,3 / 2,6 s, † samen 1,28 s. De eerste klemtoon van een regel blijft WEL lang (±1,2 s, zoals hieronder; Marco 26 dec.: helpt mensen in te stemmen). De overige waarden hieronder gelden alleen nog voor de ENGELSE tekst.
- **Timing** (`html_line_sing`): elke gereciteerde lettergreep
  even lang, `REC_TEL` = 0,57 tel (Marco 27 dec.; was medeklinker-gewogen, 0,55–0,65); gemarkeerde
  noot = 1,0 tel per noot (podatus dus 2 tellen); slothoud = 2,6 (enkel) / 3,4 (podatus);
  ademhaling na elke regel = 2,2 tel; **de lange eerste klemtoon geldt sinds 27 dec. (Marco) niet meer voor het Engels**, alleen nog voor het Nederlands: de eerste klemtoon in de recitatie aan het begin van een regel (niet als de regel met de intonatie begint) duurt 0,55 × 2,3 = 1,27 tel, niet meer naar het aantal letters (19 dec.; min. 1,25 tel; 8 dec. verlengd; `OPSTART`, `opstart_klemtoon` met klemtoonregels uit tools/palmer.py), zodat de zanger kan opstarten (Marco 7 dec.); in de speler krijgt die klemtoon nog 0,5 s extra en lopen de slotnoten (ending) 10% sneller (Marco 19 dec.; `song_layout.rollen`, entry-veld 4 = o/e, `recompute` in SING_JS); rust bij een †-teken = 1,4 tel. Legato: opeenvolgende noten overlappen 0,05 s (`LEG`),
  niet vóór een ademhaling; nog steeds losse tonen per noot (geen glijdende oscillator). Recitatie op de reciteertoon
  klinkt als één doorlopende toon; een herhaalde noot in de formule (mediatie/slot, `=`; entry-veld 3 = `pointed`)
  wordt opnieuw aangezet met 0,08 s onderbreking (`GAP`, keuze gebruiker 6 dec.). (Deze waarden zijn meermaals
  bijgesteld; dit is de huidige/oorspronkelijke keuze van de gebruiker.)
- **Klemtonen vet**: een lettergreep die op een benadrukte formulenoot (`^` in modi.txt) valt
  wordt `Acc` (str-subklasse, `build_words`) en vet gezet in PDF en HTML (`.acc`, in alle weergaven).
  (12 dec. kort weggehaald en op verzoek van Marco teruggezet: voor de Palmer-chants nog nodig.)
  Cursief (`.slur`) alleen voor een lettergreep met meer noten (slur/podatus), keuze Marco 7 dec.; de oude
  `.mov` (alle formulelettergrepen cursief) geldt alleen nog voor de PDF/oude notatie.
  **Instellingenmenu** (Marco 10 dec.): naast "Zing mee" alleen een tandwiel (`details.instel`); daarin Toonhoogte, Klank,
  Tempo, Toon noten, Autoplay (`#autoplay`, weer zichtbaar) en Weergave (licht/donker/auto; op de meezing-pagina niet meer onderaan, `site_footer(thema=False)`), voor iedereen (ook buiten devmodus). Sluit bij klik ernaast/Esc.
  **Weergave** op de meezing-pagina (Marco 7 dec.): alleen een schakelaar "Toon noten" (`#showNotes`, `bg_noten2`
  in localStorage), standaard AAN (Marco 9 dec.; was uit, nieuwe sleutel zodat iedereen opnieuw begint); uit = tekstweergave (`body.v-tekst`). Het menu "Meer", de Klemtonen-knop en Autoplay
  zijn weg (de autoplay-code in SING_JS blijft, maar zonder knop doet hij niets). In beide weergaven staat een rood
  `|` (`.sep`) op elke overgang recitatie <-> melodie (binnen een woord: ver|trouwen; tussen woorden: "die | Mij"; Marco 7 dec.).
- **Schuine nootkoppen**: `TILT = 20` (HTML + PDF), als in gegraveerde bladmuziek.
- **Notatie met één lijn** (meezing-HTML, keuze Marco 7 dec.; `NOTATIE_LIJN`, uit met `NOTATIE=oud`; de PDF
  heeft nog de oude notatie): de lijn = de reciteertoon, boven de tekst, in de hele psalm op dezelfde afstand
  (`st["L"]`, net genoeg voor de laagste noot; uitgelijnd door `LIJN_JS`). De lijn staat ALLEEN onder de melodieën
  (`span.mel`: intonatie/mediatie/slot, van eerste tot laatste noot) en aan het begin van elke regel, waar de
  reciteertoon als hele noot (`html_whole`) staat; tijdens de recitatie loopt de lijn door op 70% dekking (`--fa`, keuze
  Marco 7 dec.), de volle lijn faadt daarin over (`.mel.s0`/`.s1`, `html[data-rec=fade]`; andere geteste varianten
  stip/stiplicht/vaag staan nog in de CSS). De intonatie loopt zonder fade door naar de hele noot (`.sep.mel`). Elke formulenoot (ook op
  de reciteertoon) is een kop op/boven/onder de lijn. Hulplijnen (`neume_geometry(..., skip_tenor=True)`) alleen op
  ±2, ±4..., alleen binnen één boogje (slur-groep) doorgetrokken, niet over de hele melodie (Marco 7 dec., na proef met
  doortrekken per melodie; de code daarvoor, `g()` in `LIJN_JS` met `div.lgx`, staat er nog maar wordt niet aangeroepen). Verticale
  afstand tussen de nootposities `VK_LIJN = 1.1` (ruimer dan `VK`; 0,9 -> 1,1 op 8 dec.). Een lettergreep met noten is minstens zo breed als
  zijn noten (`--mw`, alleen als de noten aanstaan), zodat boogjes van buren niet overlappen ("maan|lo ze nacht"). Hoofdlijn en hulplijnen even dik
  (`LINE_W_LIJN`). G-sleutel (VexFlow-glyph, `G_CLEF`, `CLEF_SIZE`) alleen aan het begin van het gezang, hangt links
  (neemt geen breedte); de lijn begint aan zijn rechterkant. Woorden blijven heel (`span.w`, nowrap); een afsluitend
  † of * staat buiten de lijn. Regels met noten krijgen ruimte via `.half.mh` (`--LH`, `--PT`), binnen een vers
  0,45em extra zodat de lijn bij de tekst eronder hoort; regels zonder noten gewone regelafstand.
- **Meezing-speler** (`SING_JS`/`SING_CSS`): tonen worden steeds ~8 s vooruit ingepland
  (`topUp`, ook via een 1-s-interval als het tabblad verborgen is), niet alles tegelijk: een lange
  psalm (104) startte anders duizenden oscillatoren en bleef op mobiel stil. Bediening wordt *sticky* zodra er afgespeeld is (`.sing.on`; daarvoor scrollt de balk gewoon mee met de pagina);
  pauze/hervatten bewaart de plek (`curIdx`); klik op een lettergreep om te springen;
  tempo (slider 1–7 met uitlezing `x/7`; `slotLen` = 0,47 × 1,08^(6−stap), kleine stappen op verzoek van Marco 6 dec.; 7 dec. en 8 dec. telkens alles één stap trager: 4 = de 2 van vóór 7 dec.) en toonhoogte passen tijdens het zingen live toe;
  auto-scroll alleen als de oplichtende regel buiten beeld is (gecentreerd), en niet binnen 8 s nadat de
  gebruiker zelf scrolde (`userScroll`: wheel/touchmove/pijltjes), anders trekt de pagina terug en schokt hij.
- **Klank** (`#instrSel`, `bg_instr`, Marco 8 dec.; `INSTR_JS` = `window.BG_INSTR` in psalmpoint.py, vóór SING_JS in de
  pagina): **standaard Ney** (Marco 9 dec.; was Lier); de keuzelijst staat sinds 10 dec. voor iedereen in het instellingenmenu. Orgel (zacht) = de oorspronkelijke sinus+boventonen (zonder nagalm), Piano (boventonen die elk
  uitsterven + hamertje), Koor (aah; zaagtanden door formantfilters, vibrato, vierde stem octaaf lager), Lier, Kanun en Oud
  (Karplus-Strong-snaar, verval via `t60`, stemming exact via playbackRate), Ney (fluit + adem). Alles zonder
  geluidsbestanden; alle klanken behalve orgel krijgen een kleine kerknagalm (ConvolverNode). Snaren en piano
  sterven natuurlijk uit; de recitatie is bij alle klanken één aanslag/doorlopende toon (Marco 8 dec.: niet per
  lettergreep opnieuw aanslaan). Luidheid per klank gelijkgetrokken op ±-18 LUFS. Offline renderen (mp3-
  voorbeelden): zet vóór het laden `window.__bgAC` = een OfflineAudioContext en `window.__bgAhead` groot, klik `#singBtn`
  en roep `startRendering()` aan (`tools/klankvoorbeeld.js`).
- **Eigen zangopname** (Marco 26 dec.): `bronnen/opnamen/<psalm<N>>.mp3` + `.json` (gezongen letters en tijden per lettergreep) geeft op de
  standaardpagina twee knoppen naast elkaar, "Instrument" en "Zang" (Marco 26 dec.: aparte knoppen, niet bij Klank; `#singBtn`/`#zangBtn`),
  in plaats van "Zing mee" (`opname` in build.py, `opname_js` in psalmpoint.py, `OPN`/`ZANG` in SING_JS). Tekst licht op volgens de tijden, klikken en tempo (stap 4 = zoals gezongen) werken, toonhoogte
  ligt vast. Verandert de tekst van de psalm, dan verdwijnt de zangknop met een melding in de bouw. Nu Psalm 1–5 (opnamen van 1 jan. 2027; kapelgalm op -23 dB, Marco: -17 dB was te veel). Bij Psalm 3, 4 en 5 staat zijn gesproken opschrift vóór de zang in dezelfde mp3 (`intro` in de json = seconden; `tijden` zijn verschoven): klinkt alleen bij starten vanaf het begin. Een push naar `bronnen/opnamen/` alleen start de bouw niet: `bouw.yml` met de hand starten (workflow_dispatch).
- **Devmodus** (Marco 8 dec.; `DEV_HEAD`, achter `THEMA_HEAD`, dus op elke pagina): `?dev=aan` (of `?keuze=aan`) achter
  een willekeurige URL zet hem aan, onthouden in `bg_keuze_aan`, zodat hij blijft staan tijdens het browsen; `?dev=uit` of het
  knopje "dev ×" linksonder zet hem uit. In devmodus (`html.dev`): klankkeuze (`.sing .instr`) en moduskeuzeknop zichtbaar;
  de klankkeuze staat sinds 10 dec. voor iedereen in het instellingenmenu.
- **Autoplay** (`#autoplay`, `bg_autoplay`, standaard uit): aan het eind wordt het volgende gezang
  (`.pnav a.next`) met fetch op dezelfde pagina geladen (body + style vervangen, scripts opnieuw
  uitgevoerd, `pushState`) en gestart; een echte paginawissel zou het geluid laten blokkeren
  (autoplay-beleid). AudioContext wordt gedeeld via `window.__bgAC`. Terug-knop = herladen.
  Het volgende gezang begint met de **zang** als er een opname is, ook als het vorige met het instrument klonk; anders het instrument
  (Marco 2 jan. 2027; `autoStart`, ook op de leespagina's). Eén gedeeld audio-element (`window.__bgAud`, `pakAud`), bij een aantik ontgrendeld
  (`ontgrendel`) voor Safari; weigert de browser de zang toch, dan het instrument.
  Op de leespagina's stopt de opname vóór de weggelaten doxologie (`OPN.eind`, tools/zingmee.py).
- **Herhaalknop** (`#loopBtn`, `bg_loop`, standaard uit; Marco 26 dec.): rond knopje naast de afspeelknop(pen), op elk gezang (NL en EN),
  herhaalt het hele gezang, ook bij de zangopname; gaat voor Autoplay (`finish` in SING_JS).
- **Vorige/volgende**: boven en onder elke pagina knoppen met alleen een pijl (‹ / ›, Marco 8 dec.: rustiger;
  ook in de Voorleesbijbel), de naam van het vorige/volgende gezang staat in `title`/`aria-label`
  (autoplay leest `title`), en in het midden een link naar de beginpagina
  (`nav_html`; volgorde in `build.py`: psalmen oplopend, daarna de odes zodra die pagina's hebben).
- **Donkere modus** (Marco 8 dec.; `THEMA_HEAD`/`THEMA_CSS`/`THEMA_KNOP` in psalmpoint.py, gebruikt door alle pagina's
  via `site_footer()` en de `<head>`): keuze onderaan elke pagina als drie symbolen: zon (licht), maan (donker),
  halve cirkel (automatisch); geen knop bovenaan (Marco 8 dec.) (`bg_thema`, standaard auto). Automatisch = donker van zonsondergang
  tot zonsopkomst (Marco 27 dec.; was een uur eerder), berekend voor Utrecht (buiten tijdzone Amsterdam/Brussel ruwe schatting uit de tijdzone; geen
  locatievraag), elke minuut opnieuw. Palet sinds 27 dec. (keuze Marco): zwart met helder rood. `<html data-theme=dark|light>` = wat er getoond wordt; donkere kleuren via de
  CSS-variabelen (`--note-rgb`/`--accent-rgb` voor de rgba's; nieuwe kleuren dus altijd als variabele). De OSMD-notenbalk
  krijgt in donker `--note` via CSS op `[fill="#49494b"]` (stokken zijn bewust transparant).
- **Voorkeuren in `localStorage`**: `bg_tempo` (1–7) en `bg_pitch` (verschuiving −4..+4, standaard −2 voor nieuwe bezoekers (Marco 7 dec.),
  niet absoluut, zodat het per psalm past). Gedeeld over alle pagina's (zelfde domein).

## Concordantie (woordstudies, Marco 14 dec. 2026)
`concordantie/<naam>.md` = één Grieks woord per bestand, eenvoudige Markdown die Marco zelf bewerkt (opbouw in de
docstring van `concordantie.py`). `concordantie.py` (aangeroepen door build.py) maakt `docs/concordantie/index.html`
+ één pagina per woord; knop "Concordantie" naast "Septuaginta Voorleesbijbel" bovenaan de beginpagina (`.sitenav`). Per woord: alle verzen (LXX Rahlfs, NT Nestle 1904)
met de volledige Griekse verstekst (woord vet; Marco 15 dec.) en daaronder (ingesprongen regel) Brenton (LXX) of KJV (NT), het weergevende Engelse woord `<u>onderstreept</u>`, op volgorde van de Bijbelboeken, en onderaan menselijke lexiconanalyse (LSJ via Perseus, Abbott-Smith; Hebreeuws
eruit). **Marco 1 jan. 2027: geen AI-tekst in de woordstudies**: de betekenisgroepen A, B, C, "Mogelijke vertalingen" en de toelichting bij de woordfamilie zijn weg
en komen ook bij nieuwe woorden niet terug (tenzij Marco ze zelf schrijft). Gegenereerd met de scripts in de projectmap `woordstudie/concordantie/` (spec.py = indeling per vers); daarna is de
.md leidend. Vindplaatsen = exacte zoektocht op lemma (geen woordenboeken, geen semantische zoektocht), gecontroleerd met
een zoektocht op woordvorm in Rahlfs, Nestle, Brenton-Grieks en 1 Henoch (Swete, First1KGreek tlg1463: hfst. 1–32, 89; 97–107 uit bronnen/grieks/lxx/enoch.txt);
Marco wil dat ALLES gevonden wordt, ook deuterocanoniek/orthodox en Henoch. Lemmafouten in de LXX-database: `LEMMAFIX`
in woordstudie.py (ἴσνος -> ἴχνος, Gez 5:5 en 30:19), losse tokens in `TOKFIX` (Jes 9:10 ἐπανιστανομένους). Eerste vijf (psalm 17:36–44): συμποδίζω, νῶτος, ἀνορθόω, ἴχνος, ἀντιλογία; 15 dec.: περιζώννυμι, καταρτίζω, πυρόω, ἀντιλαμβάνω, πλατύνω, ἐπανίστημι, καταδιώκω, ὑπερασπισμός, διάβημα. Daarna (Marco 15 dec.: woorden uit Ps 17:31–51 zonder Strong's-nummer op Blue Letter Bible; verder niets van BLB overnemen): ὑπερασπιστής, ἔλαφος, χάλκεος (met χαλκοῦς/χάλκειος), ἐκθλίβω, ἐξολοθρεύω (met ἐξολεθρεύω), λεπτύνω, λεαίνω, χωλαίνω, ῥύστης. Verzen die alleen in de Griekse tekst van Brenton staan (andere lezing dan Rahlfs) komen erbij met een NB-regel en tellen als `Brenton N`; 1 Henoch als `Henoch N`. 
**Jakobos 4:1–2 en verwante woorden** (Marco 26 dec. 2026): 12 lemma's uit de tekst en 36 verwante woorden (zelfstandig naamwoord, werkwoord,
bijvoeglijk naamwoord, bijwoord), elk met een eigen pagina en een kop "Verwante woorden" met links naar de familie; zeldzame familieleden staan daar
alleen genoemd, met telling. `concordantie/jakobos-4-1-2.md` = overzichtspagina (kop `titel:`/`titel en:` in plaats van `lemma`): tekst, alle lemma's
en de tien woordfamilies; staat in de index bovenaan onder "Per bijbelgedeelte". Kopregel `jakobos 4: 1, 2` naast `psalm 17`. Links in de .md:
`[woord](naam.md)` of `[tekst](../lezer/...html)`; lijstregels met een link beginnen met `- [`, niet met `- **` (dat leest lezer.py als vers).
Ingesprongen `EN: ` onder een lijstregel = Engelse versie van die regel. Scripts in de projectmap `woordstudie/concordantie/jakobos4/`: spec4.py, maak_md4.py, verwant.py, maak_overzicht.py.
**Tweetalig** (Marco 15 dec.: alle beschrijvingen ook in het Engels, voor een latere Engelse site): in de .md staat onder elke kop een regel `EN: ...`, naast `*Bron:` een `*Source:`, en bij een vers `NB:`/`Note:`; de kop heeft `soort` en `kind`. De regel onder de titel en de bronregel onderaan maakt concordantie.py uit de kop (de uitleg bovenaan is weg, Marco 1 jan. 2027). Schakelaar NL | EN bovenaan (`bg_taal` in localStorage, `html[data-taal]`, klassen `.l-nl`/`.l-en`); boekafkortingen in het Engels via `BOEK_EN`.

**Volledige concordantie** (Marco 27 dec. 2026: hele Bijbel, geen AI-classificatie of betekenisgroepen, gesorteerd op deel van de Bijbel, één pagina):
`concordantie_vol.py` (aangeroepen door concordantie.py) + `tools/concordantie.js` -> bovenaan `docs/concordantie/index.html`, gegevens in
`docs/concordantie/data/` (index.json met per woord het lemmanummer, vormen.json, per boek de verzen; samen ±18 MB, pas opgehaald als het nodig is);
de woordstudies staan ingeklapt onderaan. Adres van een woord: `concordantie/index.html#λόγος`. Tekst = Brenton/Nestle/Enoch zoals in de lezer,
NIET Rahlfs (licentie); plaatsen die alleen in Rahlfs staan, worden als versnummer genoemd. Lemma per woord: `bronnen/grieks/lemma/<slug>.txt`
(regel voor regel gelijk aan de Griekse tekst; `=vorm` = zonder lemma), gemaakt met `tools/concordantie_lemmas.py <bronnenmap>` (docstring:
bronnen en werkwijze; `SAMEN`, `VORM`, `HAND` = verbeteringen op de lemmalijst). Verandert een Griekse tekst, dan dat script opnieuw
draaien, anders stopt de bouw. Een fout lemma verbeteren: in het script (het overschrijft de lemma-bestanden).

**Vertaalgids** (Marco 27 dec. 2026): `docs/concordantie/vertaalgids.html`, gelinkt bovenaan de concordantie. Uitgangspunten (NL/EN) in
`concordantie/vertaalgids.md`; de vaste weergaven en uitdrukkingen komen rechtstreeks uit § 4 van `VERTAALMANIFEST.md` (`concordantie_gids.py`) en
staan ook als vak bij het woord in de volledige concordantie en op zijn woordstudie. Een nieuwe keuze dus alleen in het manifest zetten; verandert een
uitgangspunt (§ 2), dan ook vertaalgids.md aanpassen. Werkafspraken, open punten (§ 5) en aantekeningen als "(Marco 26 dec.)" komen niet op de site.

## Griekse lezer (Marco 15 dec. 2026), parallel en met voorlezen
**19 dec. (Marco): de voorleesfunctie is van de site gehaald; de "Voorleesbijbel" heet nu op de site "Bijbel" (EN "Bible").**
**Alinea's** (Marco 19 dec.): de eigen vertaling houdt zijn alinea's en regels (`nederlands()`: per vers `a`/`l`/`i`, midden in een vers
`<span class="pb pn">`/`<br>`); Grieks/Engels volgen de Griekse alinea's (`pb pg`; LXX Brenton, NT Nestle 1904 via tools/nt_alineas.py);
lezer.js zet `data-t` (eerste tekst) op het artikel en de CSS toont alleen die indeling.
 (geen speler, stemmen, docs/lezer/audio, docs/lezer/piper of
docs/bijbel/audio meer; tools/lezer.js is ingekort). Parallel staat nu per vers ONDER elkaar (naast elkaar brengt ElevenReader in de
war). Wat hieronder over voorlezen/stemmen staat is historisch; de scripts (tools/lezer_audio.py, tools/piper_web/) staan er nog.
`lezer.py` (aangeroepen door build.py, na concordantie) maakt `docs/lezer/index.html` (boeken, uitklapbaar, zoekveld) +
`docs/lezer/<slug>-<hoofdstuk>.html` (1363 hoofdstukken) met gedeelde `lezer.css` en `lezer.js` (bron: `tools/lezer.js`).
Teksten per vers uitgelijnd (rij per vers, `.vr` met cellen `.c.g/.c.e/.c.n`):
- Grieks: `bronnen/grieks/lxx/*.txt` = het Grieks van Brentons LXX (1851, publiek domein, ebible grcbrent; 52 boeken incl.
  deuterocanoniek, 3–4 Makk, Gebed van Manasse, Ps 151; Daniël = Theodotion); `bronnen/grieks/nt/*.txt` = Nestle 1904 met
  lemma's (CC0); eenmalig gemaakt met `tools/grieks_bron.py`. NIET de Rahlfs-tekst publiceren (CCAT: niet in zijn geheel verspreiden).
- Engels (Marco 15 dec.): `bronnen/engels/lxx/*.txt` = Brentons Engelse vertaling (zelfde uitgave, dus dezelfde versnummers;
  onderverzen als Esther 1:1b gesplitst; de regel '<Boek> < h > ... Public Domain' achter het laatste vers eruit; geen Engels voor 3–4 Makk), `bronnen/engels/nt/*.txt` = KJV; eenmalig met
  `tools/engels_bron.py` uit github ctatum20/brenton-septuagint-data en aruljohn/Bible-kjv.
- **Enoch** (Marco 16 dec.): de Griekse delen van 1 Enoch, achteraan bij de profeten (Marco 16 dec.; laatste in `LXX` in
  lezer.py, eigen bronregel via `BRON['overig']`). Grieks: `bronnen/grieks/lxx/enoch.txt` uit de Online Critical Pseudepigrapha (CC BY 4.0; Akhmim 1–32,
  Syncellus 6:6, Vat. gr. 1809 89:42–49, Chester Beatty–Michigan 97–107, P.Oxy. 2069-snippers weggelaten op verzoek van Marco), eenmalig uit
  verzen-parallel.json van Marco's pakket; editietekens ([ ], { }, . . .) bewust laten staan. Nederlands: `tekst/enoch.md`
  (⟦…⟧ = vertaalde editieaanvulling, […] = gat). Het Nederlands is een AI-vertaling (Marco 16 dec.: zo aangeven; hij vertaalt
  Enoch zelf als eerste na de psalmen): `AI_BOEKEN`/`AI_LET`/`AI_BRON` in lezer.py geven een melding boven de tekst, een
  badge "AI-vertaling" in de index (zonder "x van y vertaald") en een eigen bronregel.
  97:1–5 (Marco 16 dec.): inleiding vóór de Brief, alleen Nederlands, vertaald uit Charles' Engels (Ethiopisch), met voetnoot. Alleen hoofdstukken met Grieks; in bijbel.py als ("Enoch", "enoch", 107).
  Engels (Marco 16 dec.): `bronnen/engels/lxx/enoch.txt`, AI-werkvertaling uit het Grieks die Marco aanleverde (gemaakt op basis van
  projectmap henoch/enoch-vertaling-feedback.md), 97:1–5 naar Charles; met opmaak (*cursief*, [^voetnoot], ⟦…⟧), daarom via
  `OPMAAK_EN` in lezer.py door inline_nl. Ethiopische aanvullingen via Charles uit het pakket zijn niet opgenomen.
- Nederlands: Marco's vertaling via `bijbel.load_chapters` (zelfde bron als de Voorleesbijbel); psalmopschrift = vers 1 als
  de psalm bij vers 2 begint (Brenton-telling). De Voorleesbijbel linkt per hoofdstuk naar de lezer ("Lees naast het Grieks en Engels").
Op de pagina (Marco 15 dec., 2e versie na zijn feedback): keuzelijst "taal van de tekst" (`bg_lz_t1`), schakelaar Parallel
(`bg_lz_par`) en een aparte keuzelijst voor de parallelle taal (`bg_lz_t2`), ⇄ wisselt ze om. Parallel = per vers naast elkaar
met een scheidingslijn in het midden, OOK op mobiel (niet onder elkaar); zonder Parallel doorlopende tekst met de Griekse alinea's.
Mannelijke voorleesstemmen (Marco 15 dec.: altijd mannelijk).
Voorlezen (`bg_lz_mode`): één taal of afwisselend de twee getoonde teksten in de getoonde volgorde, per vers of per hoofdstuk
(`bg_lz_per`); hoofdstuk herhalen (`bg_lz_repeat`), autoplay naar het volgende hoofdstuk (`bg_lz_auto`, fetch op dezelfde
pagina), snelheid PER TAAL (`bg_lz_rate_<g|e|n>`, Grieks standaard 70%, Marco 15 dec.), stem per taal, klik op een versnummer of op de tekst van een vers = lees vanaf daar (in die taal). Stem: ingesproken mp3 per hoofdstuk met tijden per vers
(`docs/lezer/audio/<el|en|nl>/<slug>-<h>.mp3/.json`, gemaakt met `tools/lezer_audio.py <taal> <stem.onnx> "<bron>" <hoofdstukken>`,
Piper; Grieks wordt monotonisch gemaakt) als die er is, anders de stem van het apparaat (Web Speech; Grieks ook monotonisch).
Nederlands ingesproken met ronnie voor alle 40 hoofdstukken met eigen vertaling (opnieuw draaien na tekstwijzigingen:
`python3 tools/lezer_audio.py nl <ronnie.onnx> "Stem: Piper nl_NL ronnie (medium)" nl`). Grieks en Engels (15 dec., keuze op klank
en licentie): Grieks `pocket:kostas` = Pocket TTS Greek (huggingface myned-ai/pocket-tts-greek, CC BY 4.0, naamsvermelding staat
onder elk hoofdstuk), Engels `kokoro:bm_george` = Kokoro-82M (Apache 2.0, via kokoro-onnx; modelbestanden uit github
thewh1teagle/kokoro-onnx release model-files-v1.0 in ~/kokoro). Ingesproken: dezelfde 40 hoofdstukken (`nl` als argument).
Downloaden van Hugging Face vraagt in de Claude-omgeving ook de hosts *.hf.co (toegestaan 15 dec.). Omvang ±0,25 MB per minuut
(32 kbit/s): de hele Bijbel ingesproken past niet op Pages. De rest: Engels en Nederlands met **Piper in de browser** (Marco 15/16 dec.; eigen lus in tools/piper_web/piper.js, modellen rechtstreeks uit rhasspy/piper-voices, ook Piper 1.5 (phoneme_id_map + vowel_clusters); Nederlands: Ronnie (standaard), Pim, Alex, alle CC0;
`docs/lezer/piper/`, gebouwd met `sh tools/piper_web/bouw.sh` uit @mintplex-labs/piper-tts-web + onnxruntime-web + espeak-wasm,
alles zelf gehost; model eenmalig van Hugging Face, bewaard in OPFS; per vers een wav, het volgende vers alvast; stemkeuze
`piper:<id>` in `bg_lz_voice_e`, standaard John; alleen mannelijk en vrije licentie: John, Norman, Bryce (publiek domein),
Northern English Male (CC BY-SA); NIET alan (alle rechten voorbehouden) of ryan (NC)). Grieks/Nederlands zonder mp3 en
Engels als Piper faalt: stem van het apparaat, bij voorkeur mannelijk (`MAN`/`VROUW` in lezer.js).
Taal van de site (`bg_taal`, nl/en, dezelfde sleutel als de NL | EN-schakelaar van de concordantie): alle bediening en koppen via `data-i`/`data-en` in lezer.js (voorbereiding Engelse site).
Links naar de concordantie: zie `bg_vb_cw` hieronder (sinds 27 dec. elk Grieks woord, naar de volledige concordantie).
Beginpagina `.sitenav`: Septuaginta Voorleesbijbel · Griekse lezer · Concordantie.

## Nederlandse en Engelse site, Zingen + Voorleesbijbel (Marco 15 dec. 2026)
- Naam/banier: **Septuaginta Bijbel** (EN: Septuagint Bible) met twee helften: **Psalmboek** (EN: Psalter; tot 15 dec. "Zingen") (beginpagina, docs/index.html)
  en **Voorleesbijbel** (docs/lezer/; EN: Read-aloud Bible). Concordantie niet meer in het menu.
- Nederlands op het gewone adres, Engels onder **docs/en/** (index.html, psalms/, bible/). Schakelaar NL | EN rechtsboven op
  elke pagina (`pp.taal_knop`, CSS `TAAL_CSS` in THEMA_CSS) naar dezelfde pagina in de andere taal; zet ook `bg_taal`.
- **Brenton zingen**: `tools/brenton_psalmen.py` maakt bronnen/en/psalm<N>.txt (alle 151) uit bronnen/engels/lxx/psalmen.txt:
  opschrift -> psalmtitle, "Pause." -> `~ Pause`, vers in twee halfregels bij het sterkste leesteken (buiging † bij >16
  lettergrepen, >12 bij een ; of :; een vers vanaf 30 lettergrepen met drie sterke leestekens = twee paren mediatie + slot; Marco 19 dec., Song of Love); elk vers een EVEN aantal halfregels (anders zingt de rest op de verkeerde helft van de melodie; twee korte verzen na elkaar vormen samen een paar, Magnificat 46/47; een kort vers zonder leesteken mag ook samen met een buurvers in drie delen, Joh. 1:1-2, `verdeel`/`drie`, Marco 19 dec.), te lange stukken ook vóór een buiging opnieuw gedeeld, geen deling vlak na een aanroep ('O Lord,'), Marco 19 dec. avond, Ps 138:1, toon = die van de Nederlandse bron (zonder -nl) of standaardtonen.md, doxologie Openb. 5:13 KJV, pointering met
  palmer.py (`palmer.zet_taal("en")`, lettergrepen/klemtoon uit `tools/engels.py`, cmudict; drie of meer medeklinkers vóór st/sp/sc/sk(r): daarvóór knippen, un-der-stood, in-struct, Marco 19 dec.). build.py (`brenton`) roept het aan en
  zet docs/en/psalms/ (Engelse bediening, `vertaal_en`/`UI_EN` in psalmpoint.py). **Marco 16 dec. (avond): de Nederlandse site toont
  alleen Nederlandse inhoud** (geen docs/brenton/, geen tekstkeuze in het zangmenu of op de beginpagina, geen Engelse canticles);
  de enige uitzondering is Engels/Grieks kiezen in de Voorleesbijbel. **Marco 19 dec. (avond):** op de NL-beginpagina zijn psalmen en canticles die alleen in het
  Engels bestaan wél klikbaar (naar docs/en/psalms/; psalmen als grijze cel zoals vroeger (Marco 19 dec.: gestippeld te onduidelijk), canticles met label "Engels", Nederlandse naam uit
  cantica); sinds 19 dec. (Marco: in de NL-site blijven) naar docs/brenton/ = de Engelse tekst met Nederlandse bediening, alleen voor wat geen NL-pagina heeft (ook in het jaarplan); de OT-canticles staan ingeklapt (`details.ot`). `write_index` in build.py.
- OSMD staat één keer in docs/osmd.min.js (`nav["osmd"]`), niet meer in elke pagina.
- **Voorleesbijbel = de lezer**: docs/bijbel/*.html zijn doorverwijzingen naar docs/lezer/ (`doorverwijzen` in build.py).
  lezer.py bouwt twee keer: `site='nl'` (docs/lezer/, met lezer.css/js en audio) en `site='en'` (docs/en/bible/, gebruikt
  ../../lezer/). `<html data-site>` bepaalt de taal in lezer.js; tekstkeuze per site in `bg_vb_*` (NL: Nederlands, geen
  parallel; EN: Engels + Grieks parallel); zonder Nederlands in een hoofdstuk eerst Engels. NL-index: zonder vertaling grijs
  (`.zonder`), schakelaar "Alleen hoofdstukken met Nederlandse vertaling" standaard aan (`bg_vb_alleen`). Met de schakelaar
  "Griekse woorden linken naar de concordantie" in de instellingen (`bg_vb_cw`, standaard uit) wordt elk Grieks woord (LXX, NT, Enoch) een
  link naar zijn lemma in de volledige concordantie (Marco 27 dec.: ook de woorden met een woordstudie; die is daar gelinkt). De links
  zet lezer.js (`links`) met docs/concordantie/lemma/<slug>.json, niet in de HTML (scheelt ruim 100 MB); ook op de dagpagina's.
- **Parse** (Marco 27 dec.: "werkwoordsvorm, persoon, tense, etc., mouse hover/clickable pop-up"): elk Grieks woord in de Bijbel (LXX, NT, Enoch, ook
  de dagpagina's) toont bij aanwijzen of aantikken een venstertje met lemma, korte omschrijving (Engels), woordsoort en vorm, en een link naar de
  concordantie; schakelaar in de instellingen (`bg_vb_parse`, standaard aan). Staan ook de links (`bg_vb_cw`) aan: muisklik volgt de link, aantikken
  geeft het venstertje. Codes: `bronnen/grieks/parse/<slug>.txt` (regel voor regel gelijk aan de lemma-bestanden), gemaakt met
  `tools/parse_bron.py <bronnenmap>` (docstring: codes, bronnen, werkwijze); concordantie_vol.py zet ze in docs/concordantie/parse/, `uitleg` in lezer.js
  maakt er tekst van. NT: Nestle 1904 (CC0). LXX: OpenScriptorium/lxx-morph (CC BY 4.0, deels met AI bepaald, tekst van Rahlfs), op Brentons tekst
  overgezet; NIET de codes van CCAT (mogen niet vrij worden verspreid). Verandert een Griekse tekst: eerst concordantie_lemmas.py, dan parse_bron.py.
- Boeknamen die persoonsnamen zijn: Griekse transliteratie (`NAAM` in lezer.py: Joudith, Tobit, Job, Esajas, ...).

- **Vertaalnoten** (Marco 27 dec.: "niet een voetnoot maar een verdediging", apart opgeslagen, subtiel benaderbaar): `tekst/vertaalnoten/<slug>.md`
  (`## 4:3 | woorden`, notatie in tekst/LEESMIJ.md) -> `vertaalnoten()` in lezer.py: grijs rondje (`.vnb`) achter het vers dat de noot (`.vnt`)
  opent; niet in de PDF of de eenvoudige dagweergave. Tekst van Marco zelf: alleen spelling en grammatica verbeteren.

- **Heel boek** (Marco 1 jan. 2027): knop "Heel het boek lezen" bij elk boek op de index en op elke hoofdstukpagina -> `<slug>-heel.html` (EN `-whole`),
  alle hoofdstukken onder elkaar (lezer.js haalt ze op met `laadPlan`, `data-map=""`). Knop "Eenvoudige weergave" -> `<slug>-heel-eenvoudig.html`
  (EN `-whole-simple`), met `-gr` het Grieks eronder: kale tekst in de pagina zelf (`hele_boeken` en `kaal_maker` in lezer.py). Op de Nederlandse site staat
  wat nog niet vertaald is er in het Engels, ook losse verzen in een deels vertaald hoofdstuk (`vul` in lezer.py en lezer.js), zodat er niets wegvalt.
  Boeken met één hoofdstuk hebben alleen de eenvoudige weergave.

## Jaarplan: Bijbel in een jaar (Marco 16 dec. 2026; ochtend en avond in BCP-tempo sinds 29 dec. 2026)
- `tools/jaarplan.py` = het plan (besluit Marco 29 dec., tempo van het BCP 1662; vervangt de indeling Psalm van de week, Zingen, Lezen van
  26 dec.). `plan()` geeft per dag `[ochtend, avond]`. **Volgorde van een dagdeel** (Marco 29 dec., 14:48): psalmen of OT-odes, OT-lezing,
  NT-lezing, NT-ode. Dag 1 = 1 januari (28/29 feb. = zelfde dag).
  - Vier boekenleggers, sinds 30 dec. (Marco: "zet maar live") in tijdsvolgorde (`LIVE` en `ROOSTERS`): ochtend OT = geschiedenis (Genesis t/m Makkabeeën, Aanvullingen na 4 Koninkrijken, Judith na Esther); avond OT = Job, wijsheid, profeten, Sirach, Enoch (Enoch achteraan sinds 31 dec.: Marco vertrouwt de AI-transcriptie en -vertaling nog niet) (OT 1x, zonder 4 Makk en zonder psalmen, Hooglied, Klaagliederen en Gebed van Manasses: die worden gezongen, Marco 29 dec.);
    ochtend NT = brieven, avond NT = de vier evangeliën, dan Handelingen (elk 3x); Openbaring 18–31 december.
  - Zingen: `ZANGCYCLUS` = 39 dagen (78 porties, sinds 29 dec. (keuze Marco) gelijkmatig verdeeld op woorden van de zangtekst in plaats van de BCP-dagporties;
    Psalm 77 en 118 gesplitst, `GESPLITST`; LXX-telling, met de 34 OT-odes chronologisch na psalm 40, 71,
    88, 105 en 151), begint elk jaar op 1 januari opnieuw. Twee NT-odes per dag in de volgorde van `CYCLUS` in tools/cantica.py.
  - Psalm van de week: `WEEKPSALMEN`, elke maandag de volgende; t/m maandag 4 jan. 2027 Psalm 24 (`EERST`), daarna Psalm 1; alleen op het kaartje, niet op de
    leespagina's (Marco 29 dec.).
- `lezer.py`: `jaarplan_json` -> docs/lezer/jaarplan.json (boeknamen, zang-links, dagen); `leesplan` -> per dag **twee leespagina's**, mét de
  tekst die gezongen wordt: docs/lezer/plan/dag-<n>-ochtend.html en -avond.html (EN docs/en/bible/plan/day-<n>-morning.html, -evening.html).
  lezer.js haalt de hoofdstukken uit de hoofdstukpagina's (`laadPlan`). **De gezangen staan er met noten en "Zing mee" in** (Marco 29 dec., 14:48):
  `tools/zingmee.py` maakt docs/lezer/zing.css, zing.js en zing-en.js uit SING_CSS/SING_JS/INSTR_JS in psalmpoint.py (één bron; de bouw stopt als een
  vervangen stukje daar verandert) en haalt de tekst uit de meezing-pagina zelf (bij Psalm 118 alleen de verzen van die dag). Elk gezang een eigen
  kader `.zing`; één speelt tegelijk, Autoplay gaat door naar het volgende gezang op de pagina, instellingen gelden voor alle. Boven elk gezang staan zijn toon en de notenbalk met de toonformule (Marco 31 dec.; `balk` in tools/zingmee.py voert het OSMD-script van de meezing-pagina uit, ook bij een andere pointing).
  **Doxologie** op de leespagina's (Marco 29 dec., 15:01) alleen na het laatste gezang van het psalmendeel en na de NT-ode (vierde waarde in `data-zang`); de
  losse psalm- en odepagina's houden hem. **Parallel** geldt alleen voor de gelezen tekst, niet voor de gezangen (Marco 31 dec.; vervangt 29 dec.):
  de taalbalk staat vlak boven de lezingen. Lettertype van de gezangen hier hoogstens 17px (Marco 29 dec.: kleiner op laptop), op de meezing-pagina's ongewijzigd.
  Knop "Eenvoudige weergave" -> `-eenvoudig.html` (EN `-simple`), met `-gr` het Grieks onder elk vers: alleen de lezingen, geen psalmen en odes (Marco 2 jan. 2027),
  kale tekst zonder versnummers, alles in de pagina zelf, voor een voorleesapp zoals ElevenReader. `dag-<n>.html` stuurt door (vanaf 15 uur
  naar de avond). Zonder Nederlandse zangpagina (en bij de delen van psalm 118 na vers 24) staat er Engels, met label.
- **Kaartje Vandaag** (`tools/vandaag.js` -> docs/lezer/vandaag.js, `<div id="vandaag">` + script met data-root/data-site) op de beginpagina's
  van Psalmboek en Bijbel, NL en EN: Psalm van de week, Ochtend, Avond, elk dagdeel met een knop naar zijn leespagina; opeenvolgende
  hoofdstukken op één rij; knoppen ‹ Gisteren / Morgen ›. Uit te zetten met `JAARPLAN_AAN` in lezer.py.
- **Overzichten en testversie van het rooster** (Marco 29 en 30 dec.): `ROOSTERS` in tools/jaarplan.py (boeken per dagdeel; `NT_GEWISSELD` = brieven 's ochtends) + `TESTVERSIES` in
  lezer.py (alleen titels; uitleg weg, Marco 1 jan. 2027), meegebouwd naar docs/lezer/<map>/ en docs/en/bible/<map>/ (index.html = kaartje, boekenleggers met data, hele jaar), alleen onderling gelinkt; zonder `-gr`.
  - `rooster-geschiedenis-profeten`: gelijk aan het gewone rooster (`LIVE`).
  - `rooster-chronologisch`: testversie; ochtend Enoch t/m 4 Koninkrijken; avond Aanvullingen, profeten, 1–2 Esdras, Aggeüs, Zacharias, Esther, Judith, Malachias t/m 2 Makkabeeën.
  Het rooster van vóór 30 dec. (ochtend Enoch, Wet, Profeten; avond Job, geschiedenis, wijsheid) staat in de git-geschiedenis (commit 594c3dee).
- **Testversie nieuw leesrooster** (Marco 25 dec.; sinds 29 dec. bevroren: de pagina's staan er nog, maar worden niet meer gebouwd): `tools/rooster_test.py` (plan + pagina's) en
  `tools/rooster_test.js` -> docs/lezer/rooster-test/ en docs/en/bible/rooster-test/ (index.html, dag.html?n=), nergens gelinkt. Per dag:
  OT-lied, NT-lied, één lezing uit één boek (OT/NT om en om, zelfde volgorde als het jaarplan); per week (ma-zo) een
  psalm van de week (`WEEKPSALMEN`; Psalm 1 loopt t/m zondag 10 jan. 2027). Kaartje = de look van `tools/vandaag.js` vorm 1 met de
  vakken Psalm van de week (bovenaan), Zingen, Lezen, zonder OT/NT erbij. 365 dagen vanaf 1 januari, geen psalmen in de lezingen, vier
  varianten (`VARIANTEN`): rooster-test/ (OT 1x, NT 2x) en rooster-test-nt1/ (beide 1x), met het NT langzamer, en rooster-test-gelijk/ (beide 1x, gelijk tempo).
  Vierde variant rooster-test-2jaar/ (Marco 26 dec.): OT 1x en NT 2x in twee jaar (730 dagen), gelijk tempo, met een vak "Lezen (optioneel)" =
  hetzelfde rooster 365 dagen verder; samen is dat elk kalenderjaar OT 1x en NT 2x. In jaar 2 begint het NT halverwege (`NT_HELFT`), zodat beide lezingen nooit in hetzelfde NT-boek zitten. Het eerste jaar eindigt met 4 Koninkrijken (`HELFT`), zodat de
  optionele lezing bij Efeziërs begint; hoofdstukken uit hetzelfde boek op één rij ("Enoch 1–3, 5–6").
  OT-canticles (Marco 26 dec.): in blokken na de vijf psalmboeken, LXX-telling 40, 71, 88, 105, 151 (`PSALMBOEKEN`), niet op de leesdag.
  Vijfde testvariant rooster-test-dagelijks/: hetzelfde plan met het NT 1x (hoogstens één NT-hoofdstuk per dag, 106 dagen zonder NT).
- `tools/cantica.py`: 14 nieuwe NT- en 31 OT-canticles, alleen in het Engels (KJV/Brenton) via tools/brenton_psalmen.py
  (`maak_cant`) -> bronnen/en/cant-*.txt -> docs/en/psalms/; Engelse beginpagina: "Hymns and odes" en "Old Testament
  canticles". Verhalende woorden ("And they sung a new song, saying,", "It is a faithful saying:") zijn rubrieken, niet gezongen (Marco 16 dec.; `VERTELLING` in tools/cantica.py). Rubrieken (rood) staan altijd links uitgelijnd (`.rubric`, Marco 19 dec.). **Doxologie** Openb. 5:13 sluit sinds 27 dec. (Marco) weer elk NT-gezang af (Engels: `DOXO`; Nederlands: `[doxologie]` in tekst/), behalve Odes uit Openbaring I, waar het vers al in staat (`ZONDER_DOXOLOGIE`). **NT-canticles en -odes** (Marco 19 dec.): niet strikt één melodie per vers; een vers met vier delen mag over twee melodieën, ook bij komma's (`LANG_NT` = 24, `nt` in `_vers`/`verdeel`). Regelverdeling met de hand: `INDELING` in tools/cantica.py (` / ` = halfregel, ` † ` = buiging; 1 Tim. 1:17 en 3:16 = zes halfregels; 1 Kor. 13 staat sinds 29 dec. in tekst/engels/hymne-van-de-liefde.md); 1 Tim. 1:16 vervalt (`WEGLATEN`). NT-cyclus = keuze Marco 16 dec. (Openbaring sinds 29 dec. in drie delen: `cant-openbaring-1` = 4:8–5:13, eindigt op de doxologie, `-2` = 11:15–15:4, `-3` = 19:1–8). **Het gebed van de Heer** staat sinds 19 dec. (Marco) ook in het Nederlands: ode `cant-onzevader` in tekst/matteus.md (toon VI, "Amen" op de slotregel) en in `ODES`; jaarplan en taalknop linken dan naar oden/cant-onzevader.html. Tonen: `TONEN` in tools/cantica.py = keuze Marco 19 dec. (voorstel versie 2: sfeer van de modus, katholiek gebruik waar bekend, veel variatie, geen nieuw VIII.1); tonen nooit zelf wijzigen, eerst voorstellen.

## Conventies
- **Nummering = Septuaginta.** Bestandsnaam `psalm<N>` gebruikt het LXX-nummer; in de
  header staat `chapter: N (MT)` (bv. `11 (12)`). Het rooster op index gebruikt 1..151.
- **Doxologie i.p.v. Gloria Patri:** de bijbelse doxologie **Openb. 5:13** (label `Op. 5:13`),
  zoals in psalm14. (Gloria Patri is niet bijbels; alles moet uit de Schrift komen.)
- **Git:** de repo heeft object-formaat **sha256** (de GitHub-repo is zo aangemaakt). Een
  verse clone van GitHub is automatisch sha256 — goed. De `push negotiation failed`-waar-
  schuwing bij pushen is onschuldig. Commit-/PR-attributieregels volgens de sessie-instructie.
- **Geen Hebreeuws (regel van de gebruiker, 9 dec. 2026):** bij woordstudies, concordanties en
  vertaaladvies géén Hebreeuws of MT-argumenten gebruiken, ook niet uit eigen kennis. Alleen de
  Griekse tekst (LXX Rahlfs 1935, NT Nestle 1904) en de eigen vertaling tellen.
- **Feedback op de vertaling (Marco 14 dec. 2026):** geen inhoudelijke feedback op vertaalkeuzes geven tenzij
  Marco erom vraagt. Spelling, grammatica, ontbrekende hoofdletters en dergelijke kleine zaken gewoon zelf corrigeren.
- **GitHub Pages:** Deploy from a branch → `main` → map `/docs`.

## Nog te verifiëren met de gebruiker (aannames bij de toegevoegde psalmen 11–13)
1. **Mediatie/slot-afwisseling**: aangenomen dat binnen elk vers de halfregels afwisselen
   (chanta/chantc = mediatie, chantb/chantd = slot). `|`-markeringen staan op de laatste
   X lettergrepen. Makkelijk te verschuiven als een cadens net anders moet vallen.
2. **Doxologie Openb. 5:13** is bij elke nieuwe psalm toegevoegd (keuze, niet door gebruiker
   bevestigd).
3. **Hymnes en odes**: 7 stuks in bijbelse volgorde (`ODES` in `build.py`). Zaligsprekingen,
   Filippenzen en Kolossenzen hebben een pagina (recto tono; de gebruiker geeft de toon later;
   in de LaTeX staan transpositie-hints `| -7` / `| -5`). Moüses, Máriam, Zacharias, Sumeon
   (Máriam, Zacharias, Sumeon inmiddels ook toegevoegd, recto tono; Moüses heeft nog geen bron).

## Werkwijze / verificatie
- Na wijzigingen: `python3 build.py`, visueel controleren met het voorgeïnstalleerde
  Playwright (`require('playwright')`, `chromium.launch()`), screenshot + console-check.
  Voor geluid/speler: start playback via klik op `#singBtn` en inspecteer `.syl.lit`.
- Lever wijzigingen aan de gebruiker als weer te geven bestanden (de meezing-HTML).
- Committen en pushen naar `main`; Pages werkt dan vanzelf bij.

- **Bron- en licentieregels altijd onderaan** (Marco 19 dec.): in de lezer via `page(..., onder=...)` vlak boven de footer, onder de vorige/volgende-knoppen.
- **Canticle-lijsten op de beginpagina's** (Marco 19 dec.): OT boven NT, canonieke volgorde (`canon_sleutel` in build.py), onder elke naam de bron (`bron_kort`: boek + hoofdstuk, of alleen de boeken). Canticle-namen: traditionele naam; OT (Marco 26 dec.) eenvoudig: Romeinse cijfers per boek (Hooglied I–VI, Klaagliederen I–V), verder de soort tekst volgens het Grieks: ode, gebed, zegening, hymne, lofprijzing of lied (`OT` in tools/cantica.py).

## Naamgeving (Marco 29 en 31 dec. 2026: Latijns via het Grieks, versie A, met z)
**1–2 Aanvullingen** (EN Supplements; Paraleipomenon, was Kronieken; concordantie `1 Aanv`, EN `1 Suppl`; Marco 27 dec.), **Gezegdes** (Παροιμίαι, was Spreuken; afkorting `Gez`, EN Proverbs; Marco 29 dec.; meervoud van ode = "odes", niet "oden"; map docs/oden/ ongewijzigd), **1–4 Koninkrijken** (EN Kingdoms) en **2 Esdras** overal zonder andere naam tussen haakjes; concordantie `3 Koninkr 9:9` (Marco 26 dec.; slugs ongewijzigd,
zoekveld kent de oude namen). Op de Nederlandse site staat de boekverwijzing boven een Engelse canticle in het Nederlands (`plaats_nl` in build.py).
**Sinds 29 dec. 2026 (Marco), opnieuw bevestigd 31 dec.: alle namen Latijns via het Grieks = versie A** (kolom A in `tools/naamgeving/namen.txt`), in tekst/, de code en op de
site. **z waar het Nederlands die gewoonlijk heeft** (Marco 31 dec.): Moÿzes (met trema; was Moÿses), Jezus, Jozef, Izaäk; ook op de Engelse site Moÿzes. Symeon (niet Simeon): keuze Marco 29 dec. Geen klemtoontekens. Een kappa wordt k (of c als dat in het Latijn gewoon was), nooit ch; ch is alleen de chi (Marco 29 dec.): Jezekiël, Ezekias. De h tussen klinkers blijft, zoals de Romeinen die herstelden: Abraham, Rahab, Nehemias (Marco 29 dec.), maar Naüm (Marco 29 dec.). Plaatsnamen volgen dezelfde weg (Marco 29 dec.): Libanus, Sina. De engel Ἐζεκιήλ in 1 Enoch: Ezekiël. Dit vervangt de Griekse transliteratie (versie D, 25–29 dec.: Jesous, Dauid, Jakobos), die elders in dit bestand nog in oudere notities staat.
- de gewone Latijns-Nederlandse naam (Jezus, David, Jakobus, Mattheüs, Maria, Jozef); waar die uit het Hebreeuws komt: Grieks -> Latijn ->
  Nederlands (Jezus Nave, Moÿzes, Esaias, Jezekiël, Ezekias, Ambakum, Aggeüs, Abessalom, Chusi). Theta = th (Korinthiërs, Thessalonicenzen).
- Engelse site: dezelfde keuze in Engelse spelling (aanname): Matthew, John, James, Mary, Joseph, maar Jesus Nave, Moÿzes, Esaias, Ambakum.
  De geciteerde bijbeltekst (Brenton, KJV) blijft zoals hij is.
- Afkortingen in de concordantie: `AFK_NL` in concordantie.py (Nave, Esa, Amb ...); de .md-bestanden houden de oude afkorting.
Lettergrepen en klemtoon van de namen staan in `tools/klemtoon.txt` (nieuwe naam: daar toevoegen). De oude spelling (D en met accent)
wordt door de taalcontrole gemeld (`regels.txt`); boekkoppen met de oude naam werken nog (`ALIAS` in bijbel.py). URL's ongewijzigd.
**Versie E** (Griekse transliteratie met i en klemtoontekens: Iesóus, Dauíd, Éwa) stond alleen op 31 dec. 2026 op de site; Marco vindt die namen mooi, maar in gesprekken te moeilijk en onbekend. Stand: commit 046a8da9d.
**Terugdraaien** (alle naamcommits van 29 dec.): branch `namen-voor-latijns` = de stand van vóór de omzetting; draai de commit "Namen Latijns via het Grieks" terug (`git revert`) en laat
build.py opnieuw bouwen.
Testversies `docs/versie-a/` (Latijns-Nederlands), `-b/` (-os), `-c/` (Byzantijns), `-d/` (de Griekse vorm van 25–29 dec.): momentopnamen, niet
ververst door build.py, samen ±450 MB (Pages: max. 1 GB). Gemaakt met `tools/naamgeving.py` uit de oude namen: dat script werkt
alleen op de repo van vóór de omzetting (commit e20d3045). Mogen weg zodra Marco dat goedvindt.
