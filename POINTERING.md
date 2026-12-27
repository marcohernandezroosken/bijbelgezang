# Pointering: gids voor Bijbelgezang

**Marco's voorkeuren** voor pointing, regelverdeling en adempauzes staan bij elkaar in
[POINTINGMANIFEST.md](POINTINGMANIFEST.md). Dat gaat voor op dit bestand; hier staat de technische uitwerking.

Hoe een halfregel op een psalmtoon wordt gezet. De regels komen uit Palmer,
*The Psalms & Canticles … pointed to the eight Gregorian Tones* (Wantage 1916), p. ix–xxiii
en p. 276–278. Hieronder staan ze in onze eigen notatie en met Nederlandse voorbeelden.
Een controle van de bestaande pointering staat aan het eind (§ 8). Je kunt die altijd opnieuw
draaien met `python3 tools/controleer_pointering.py`.

## 1. De bouwstenen

Elke toon heeft drie buigingen. Tussen die buigingen wordt op de **reciteertoon** gereciteerd.

| buiging | waar | in `modi.txt` |
|---|---|---|
| **intonatie** | eerste lettergrepen van het eerste vers | kolom 2, bv. `GA` |
| **mediatie** | einde van de eerste halfregel (vóór Palmers dubbelpunt, bij ons `*`) | kolom 4, bv. `^DC` |
| **slot** (*ending*, *difference*) | einde van de tweede halfregel | kolom 5, bv. `BC^AG` |

Palmer gebruikt drie tekens die wij overnemen:

* **Cijfers 1–8** boven de tekst: hier begint de mediatie of het slot van die toon.
  Bij ons is dat de eerste `|` van de halfregel.
* **Komma** boven een noot: het **muzikale accent**. Daar hoort een woordklemtoon op te vallen.
  In `modi.txt` schrijven we die als `^`, en op de pagina wordt de lettergreep **vet**.
* **Open noot** (○): de plaats waar **overtollige lettergrepen** worden gezongen, dus de zwakke
  lettergrepen tussen een accent en de volgende noot.

## 2. Onze notatie in de bronnen

| teken | betekenis |
|---|---|
| `\|` | volgende noot van de formule op deze lettergreep |
| `=` | zelfde noot als de vorige lettergreep (overtollige lettergreep) |
| `\|\|` | sla een formulenoot over, en neem dan de volgende |
| `/` | splitst alleen een woord, zonder noot (voor de intonatie: `om/dat`) |
| `*` `†` | pauze in de halfregel |
| `~ tekst` | rubriek (wordt niet gezongen) |

De formule begint bij de eerste `|`. Alles daarvóór is recitatie (of intonatie). Houdt de tekst
op voordat de formule klaar is, dan vallen de laatste noten weg. Zo ontstaat de afgebroken vorm (§ 4.2).

## 3. De intonatie

* **Psalmen:** alleen in het eerste vers, één noot per lettergreep (*strictly syllabic*).
  Is de eerste halfregel te kort voor intonatie én mediatie, dan doe je een van deze (Palmer p. ix–x):
  (a) de mediatie weglaten, (b) de intonatie inkorten, (c) beide inkorten, of (d) de intonatie
  helemaal weglaten. Bij toon IV is (d) altijd de oplossing.
* **Magnificat en Benedictus** (bij ons de Ode van Mariam en de Ode van Zacharias): de intonatie
  heeft een **sierlijker vorm** en komt in **elk vers** terug (p. ix). Zie § 6.
* **Benedicite, Quicunque en Nunc dimittis** (Sumeon) behandel je als psalm.

## 4. De mediatie

### 4.1 Soorten (p. x–xij)

| toon | accenten | regel |
|---|---|---|
| I, VI | geen vast accent | de eerste noot valt altijd op de **voorlaatste** lettergreep, met of zonder klemtoon |
| II, IV, V, VIII | één accent | de accentnoot op de laatste beklemtoonde lettergreep |
| III, VII | twee accenten | de twee laatste klemtonen |

### 4.2 Gewone en afgebroken vorm

* **Eén accent:** gebruik de **afgebroken vorm** (*abrupt*) als de laatste lettergreep vóór de `*`
  een **nadrukkelijk eenlettergrepig woord** is, of de **slotlettergreep van een woord met de klemtoon
  achteraan** (jambisch of anapestisch). Het accent valt dan op die laatste lettergreep en de slotnoot
  vervalt. Voorbeelden: *aan mij ge|DAAN*, *Zijn |NAAM*, *ver|HOOGD*. Bij ons zet je dan gewoon
  minder `|`: de slotnoot valt vanzelf weg.
* **Twee accenten:** gebruik de afgebroken vorm bij **te weinig lettergrepen**, of als er een
  **sterke klemtoon op de derde lettergreep van achteren** staat.
* De afgebroken vorm bij een **zwak** eenlettergrepig slotwoord (*him*, *it*) en bij Hebreeuwse
  eigennamen heeft Palmer afgeschaft: daar gebruik je de gewone vorm.

### 4.3 Overtollige lettergrepen (de open noot)

Tussen een accent en de volgende formulenoot kunnen zwakke lettergrepen staan: *VA-de-ren*,
*VIJ-an-den*. Palmer zingt die op zijn open noot. Waar die open noot ligt, verschilt per formule:

* **Meestal op de toon van de volgende noot.** Dat geldt voor de mediatie van II, IV, V en VIII,
  het slot van I, IV en VIII, en het eerste accent van III, V en VII. In onze notatie:
  `|ac|cent =...` wordt **`|VA|de=ren`**: `|` op de eerste overtollige lettergreep (die neemt de
  volgende noot), `=` op de rest.
* **Op de accenttoon zelf** bij het tweede accent van toon VII en bij het slot van II.1.
  Daar is **`|VIJ=an|den`** juist goed.
* **Toon V:** staan er twee zwakke lettergrepen tussen de twee accenten, dan zing je de eerste
  op de tussennoot met de `*` erboven (p. xviij).

### 4.4 Grenzen (keuze Marco, 6 december 2026)

Palmer legt het accent strikt op de laatste klemtoon. In het Nederlands staat de klemtoon vaak
vooraan in een lang woord (*NA-ti-ën*, *IJ-del-he-den*), en dan komen er veel lettergrepen
op één noot. Dat rekt de toon te ver uit. Daarom gelden bij ons deze grenzen:

* **Eén extra lettergreep op een noot** (één `=`) is gewoon.
* **Twee extra** (`==`) is zeldzaam. **Meer dan twee** komt niet voor.
* **Een kort woordje op het accent mag** (*de, en, van, Hem*). Dat is beter dan een uitgerekte noot.
* Lukt het zo niet, dan mag het accent op een **bijklemtoon** (*AF-ge-BRO-ken*, *ij-del-HE-den*)
  of op de laatste lettergreep van een woord (*na-ti-ËN*). Een voorvoegsel (*be-, ge-, ver-*)
  krijgt het accent vrijwel nooit.

Psalm 2:1 (III.4) wordt zo:

```
Waar/om hebben de nati|ën |ge|briesd,            (was: |na|ti=ën =ge|briesd)
en hebben de volken zich toegewijd aan ij|del|he|den?   (was: |aan |ij|del=he=den)
```

## 5. Het slot

### 5.1 Soorten (p. xiij)

* **Eén accent:** I, II, III, IV (behalve 7 en 9), VI, VIII, plus V.3 en VII.8. De voorbereidende
  noten vallen op de lettergrepen direct vóór de klemtoon, één noot per lettergreep.
* **Twee accenten:** V (behalve 3) en VII (behalve 8).
* **IV.7 en IV.9:** geen vast accent. De eerste noot valt op de voorlaatste lettergreep.

### 5.2 Bijzondere gevallen

* **Nadruk vlak vóór het accent** (II.1, III.4, III.5, III.8): staat er een nadrukkelijke lettergreep
  direct vóór de lettergreep met het muzikale accent, dan krijgt die er de reciteertoon bij
  (*thou art THÈRE al-so*: twee noten op *there*).
* **Klemtoon op de vierde lettergreep van achteren** gevolgd door twee zwakke (IV, VI, VIII): het accent
  schuift een noot naar voren, en de `*` boven de notenbalk wijst de plaats van de overtollige
  noot aan (p. xvij, xix, xxj).
* **Twee puntjes** boven een nadrukkelijke lettergreep direct vóór het accent (toon IV,
  slot 4, 5 en 10 en verder): negeer het cijfer 4 en point zoals bij toon VI.
* **Rijkere slotformules** passen vooral bij de evangeliecantica. Palmer raadt I.7, III.3, IV.2,
  IV.3 en VIII.4 af voor algemeen gebruik, omdat ze niet afsluiten (p. xxiij).
* **Toon VIII.3** is eigenlijk geen slot. Palmer gebruikt hem niet.

## 6. Plechtige vorm: Magnificat en Benedictus (p. 276–278)

Bij de Ode van Mariam en de Ode van Zacharias zet `plechtig: ja` in de header
de intonatie en de mediatie op Palmers plechtige vorm (`<toon>-plechtig` in `modi.txt`).
De intonatie klinkt dan in elk vers.

**Noten** (tonen II en VIII hebben dezelfde vorm, elk op de eigen reciteertoon):

| | intonatie | mediatie |
|---|---|---|
| VIII (reciteertoon C) | `G A (G-C)` | `(C-B) (C-D) D ^(C-D) ○C C` |
| II (reciteertoon F) | `C D (C-F)` | `(F-E) (F-G) G ^(F-G) ○F F` |

Tonen I, VI en IV hebben een eigen plechtige vorm. Die staat nog niet in `modi.txt`,
omdat geen ode ze gebruikt.

**Regels:**

* **Intonatie, 3 lettergrepen.** De derde lettergreep is een podatus naar de reciteertoon
  (*Bles-sed BE*). Heb je één lettergreep te weinig, dan zing je de eerste twee noten op één
  lettergreep (Palmer: *Mÿ soul*). Heb je er nog minder, dan laat je de intonatie weg (Palmer
  doet dat in Magnificat vers 2 en 3). De zetter beslist dit zelf (`fit_intro`). Splits woorden
  van de intonatie met `/`.
* **De mediatie volgt direct op de intonatie.** Een korte halfregel heeft dus geen recitatie.
* **Mediatie: 3 voorbereidende noten, dan het accent als podatus, dan de slotnoot.** Overtollige
  lettergrepen na het accent vallen op de slotnoot: `|VA|de=ren`. Bij een nadrukkelijk eenlettergrepig
  slotwoord gebruik je de afgebroken vorm: het accent valt op dat woord en de halfregel eindigt
  op de podatus.
* **Het slot** blijft de gewone formule van de gekozen modus.
* **Tweede halfregel:** Palmers voorbeeldbalken zetten ook een podatus op de eerste klemtoon
  van de tweede halfregel (*and my SPÍ-rit*, *for he hath VÍ-sited*). In de uitgepointe verzen
  staat daar geen teken voor. We hebben het dus niet overgenomen: dit is een open vraag.

**Zo pakt het uit in het Nederlands.** Het Nederlands heeft veel eenlettergrepige slotwoorden en
veel woorden met de klemtoon achteraan. Daardoor krijgt ongeveer de helft van de mediaties de
afgebroken vorm. De korte verzen gebruiken de ingekorte intonatie, net als Palmers *My soul*.

```
46  Mijn(G-A) ziel(G-C) | maakt(C-B) de(C-D) Heer(D) GROOT(C-D)          afgebroken, ingekorte intonatie
48  om dat Hij(G-C) ... Zijn | sla vin heeft AAN ge zien                 overtollig: ge, zien op C
71  red(C-D) ding(C-F) | van on ze VIJ an den                         Zacharias, toon II
75  met hei lig ... rechtvaar|dig heid voor HEM                       afgebroken
```

## 7. Werkwijze voor een nieuwe halfregel

1. **Lees de halfregel hardop en zoek de laatste klemtoon.** Bij tonen met twee accenten zoek je
   ook de voorlaatste. Bij I en VI (mediatie) en IV.7/IV.9 telt alleen de voorlaatste lettergreep.
2. **Kies de vorm.** Eindigt de halfregel op een nadrukkelijk eenlettergrepig woord of een
   eindbeklemtoond woord? Gebruik dan de afgebroken vorm (§ 4.2).
3. **Zet `|` op de voorbereidende lettergrepen** direct vóór het accent, één per noot.
   Splits woorden waar nodig: `ver|heugd`.
4. **Zet `|` op de accentlettergreep.**
5. **Overtollige lettergrepen** krijgen `|` op de eerste en `=` op de rest. Bij toon VII
   (tweede accent) en het slot van II.1 gebruik je in plaats daarvan direct `=` (§ 4.3).
   Komen er meer dan twee op één noot, schuif het accent dan op (§ 4.4).
6. **De slotnoot** valt op de laatste lettergreep. Bij de afgebroken vorm vervalt hij.
7. **Controleer.** Draai `python3 tools/controleer_pointering.py -v bronnen/<bestand>.txt`, bouw de site,
   en kijk of de **vette** lettergrepen op de pagina de klemtonen zijn.

## 8. Automatisch pointeren: `tools/palmer.py`

```
python3 tools/palmer.py bronnen/psalm16.txt          # herpointeert (zet 'pointering: palmer' in de kop)
python3 tools/palmer.py --toon bronnen/psalm12.txt   # laat alleen zien wat er zou veranderen
```

Het script past § 4–7 toe op elke gemarkeerde halfregel. De lijnen met een formule blijven
dezelfde. De klemtoon schat het script per woord:

* een woord met een accentteken in de vertaling (*Jakob*, *Abraäm*) heeft daar de klemtoon;
* lidwoorden, voorzetsels, voornaamwoorden, hulpwerkwoorden en *o*, *noch*, *geen* dragen geen
  zinsklemtoon. Eindigt een halfregel op zo'n woord (*Hem*, *U*), dan valt het accent eerder
  en gebruik je de gewone vorm;
* een woord met een onbeklemtoond voorvoegsel (*be-, ge-, ver-, ont-, her-, er-, te-*) heeft de
  klemtoon op de lettergreep erna; verder op de eerste lettergreep;
* Griekse namen met een accent of trema worden per klinker gesplitst, behalve tweeklanken (au eu ou ai ei oi; een trema splitst wel): *Dau-íd*, *A-bra-ä́m*,
  *I-a-kób*, *Al-le-lóu-i-a* (`grieks` in psalmpoint.py; ook voor het oplichten bij het meezingen);
* de uitzonderingen staan in `tools/klemtoon.txt`, met de beklemtoonde lettergreep in hoofdletters
  (`recht-VAAR-dig`). **Klopt een klemtoon niet, zet het woord daar en draai het script opnieuw.**

**Keuze van het accent (§ 4.4).** Het script probeert elke plaats voor het accent (of de twee
accenten) en kiest de goedkoopste. Een lettergreep kost als accent: klemtoon 0, kort woordje 0,7,
bijklemtoon (twee lettergrepen na de klemtoon) 1,5, laatste lettergreep van een woord 2,5, andere
lettergreep 3, voorvoegsel 5. Extra lettergrepen op één noot kosten: één 1, twee 3,5, meer 10 per
stuk. Een overgeslagen noot (`||`) kost 2. De afgebroken vorm kost niets op een echte klemtoon en
veel op een onbeklemtoonde lettergreep. Bij gelijke kosten wint de laatste plaats. De bedragen
staan bovenin `tools/palmer.py` (`KOST_ACCENT`, `KOST_OVERTOLLIG`).

Een bron met `pointering: palmer` gebruikt `/` om woorden van de intonatie te splitsen.
De intonatie van vers 1 vervalt als de halfregel er te kort voor is (Palmer p. x, (d)).

## 9. Stand van zaken (6 december 2026)

* **Volgens Palmer gepointeerd met `tools/palmer.py`:** psalm 1–10, 15–18, 24, 33, 39, 94, 97, 104,
  116 en 118, de Ode van Sumeon, de Zaligsprekingen en de belijdenissen uit Filippenzen
  (VII.1) en Kolossenzen (VIII.1), keuze Marco. De Ode van Mariam en de Ode van Zacharias zijn met de
  hand gepointeerd in de plechtige vorm (§ 6).
* **Mediatie van toon I zonder accent:** het `^` is uit de mediatie van I.1–I.12 in `modi.txt`
  gehaald (p. xj). Daar wordt geen lettergreep meer vet gezet.
* **Psalm 11–14** zijn van de vertaler en ongewijzigd. De voorstellen staan in
  `suggesties-psalm-11-14.md` (projectbestanden). Je kunt ze opnieuw maken met
  `python3 tools/palmer.py --toon bronnen/psalm1[1-4].txt`.
* **Controle:** `tools/controleer_pointering.py` meldt ACCENT (voorvoegsel op het accent), REKT
  (twee of meer extra lettergrepen op één noot) en OPEN. Een kort woordje op het accent wordt niet
  meer gemeld (§ 4.4). Alleen psalm 11–14 geven nog meldingen.
* **Grenzen (§ 4.4):** na de nieuwe regels heeft geen enkele noot in de door het script gezette
  bronnen meer dan één extra lettergreep (was: 201 noten met twee tot acht). Van de ongeveer 1050
  accenten liggen er 225 op een kort woordje en 44 op een bijklemtoon of laatste lettergreep.

**Hoe het eerder was.** Psalm 1–10 kwamen uit de LaTeX: de laatste X lettergrepen, één noot per
lettergreep. De andere teksten waren mechanisch gezet, ook van achteren geteld. De controle vond
toen in 978 halfregels 123 accenten op een zwak woord en 220 overtollige lettergrepen op de
verkeerde toon.

## 10. Proef: Nederlandse klemtoon bij II.1 (Marco 9 december 2026)

Een eerste voorstel voor II.1, III en VII stond kort live en is teruggedraaid (bewaard op branch
`natuurlijke-klemtoon`). Nu alleen een proef voor **II.1**, als extra keuze `II.1-nl` in devmodus
(`alternatief: II.1-nl` bij psalm 5, 6, 12 en 24); de standaardpagina's blijven Palmer.

* `modi.txt`: `II.1-nl` = Palmers slot `E^CD`, maar het accent op E (in toonhoogte G: F D E,
  accent op F). De C (bij G: D) is verplicht, alleen de laatste D (bij G: E) mag wegvallen.
  Regel (`slot_ii1_nl` in `tools/palmer.py`, naar Marco's voorbeeld psalm 6:2-7):
  - de E op de laatste klemtoon, de C erna, de D op de lettergreep daarna als die er is:
    `ge|na|de`, `|tra|nen`, `|lang |nog` (*nog* is zwak), `be|schaamd |wor|den`;
  - eindigt de halfregel op een klemtoon, dan krijgt die de D, die dan ook een accent is, en de
    twee lettergrepen ervoor E en C: `|in |Uw |^toorn`, `|ver|ont|^rust` (`|^` = vet op deze
    lettergreep in plaats van op de E). Zo staat het vet altijd op de echte klemtoon, één per slot.
* `°` = Palmers open noot (eerste toon van de volgende formulenoot, zonder die te verbruiken);
  alleen nodig bij twee accenten naast elkaar, bij II.1-nl niet gebruikt.
* `tools/palmer.py` past deze regels (`toon_nl`, `REGEL_B`) alleen toe bij een modus die op
  `-nl` eindigt; alle andere tonen houden Palmers pointering.

## 11. Proef: accent op de stijgende noten (`-nk`, Marco 10 december 2026)

Marco vond bij psalm 9 (VII.7) dat Palmers accent niet natuurlijk voelt: de noot die **omhoog**
gaat klinkt als de Nederlandse klemtoon, terwijl Palmer het accent op het dal legt (de derde noot
van het slot). Daarom staat er bij **elke psalm en ode** (behalve de plechtige vorm) in devmodus
een extra keuze **`Toon <toon>-nk`** (natuurlijke klemtoon), bv. `psalm9-VII.7-nk.html`.
De standaardpagina's en de bronnen blijven ongewijzigd; ook de handmatige pointering van
psalm 11–14 blijft staan (de `-nk`-pagina's zijn daar automatisch opnieuw gezet).

* **Accenten** (`stijgend` in psalmpoint.py; `modi.txt` hoeft niet te veranderen, `load_modes` maakt
  bij elke modus een `-nk`-vorm): een noot is een accent als hij hoger is dan de noot ervoor (de
  eerste noot: dan de reciteertoon), of als hij zelf een stijgende groep is (podatus). Bij een
  stijgende loop telt alleen de top. Voorbeelden: VII-mediatie `^FED^E`, VII.7 `^EDC^D`,
  VIII.1 `B^CAG`, IV.4 `GA^BGE`, II.1 `EC^D`, I-mediatie `G^A`. Uitzondering: het slot van **I.4** houdt
  Palmers accent op noot 3 (`GF^GA`, Marco 10 dec.; `NK_PALMER_SLOT` in psalmpoint.py). Er zijn dus soms twee of drie
  accenten, en niet altijd één onbeklemtoonde noot ertussen.
* **Te veel lettergrepen:** de noot **na** het accent wordt herhaald (`=`; op de pagina een **witte
  noot**). Staat er geen noot tussen twee accenten, dan wordt het accent zelf herhaald.
* **Te weinig lettergrepen:** alleen de noten **na het laatste accent** mogen vervallen. Tussen het
  eerste en het laatste accent valt nooit iets weg. Herhalen gaat vóór weglaten. Uitzondering
  (Marco 10 dec.): de **allerlaatste noot** mag ook vervallen als hij een accent is
  (VII.7-mediatie: *met recht|VAAR|dig|heid*, de slot-E valt weg).
* **Notenbalk bovenaan** (Marco 10 dec.; `nk_marks` in psalmpoint.py): een noot die herhaald mag
  worden is **hol** (halve noot, klinkt in het voorbeeld gewoon één tel); een noot die mag vervallen
  staat **tussen haakjes** (OSMD tekent geen haakjes bij nootkoppen: `osmd_fragment` voegt ze na het
  tekenen toe). Alle andere noten zijn kwartnoten, ook de slotnoot.
* Keuze van de plaats (`plaats_nk` in `tools/palmer.py`): alle plaatsingen worden geprobeerd, de
  goedkoopste wint. Kosten: zie `KOST_ACCENT_NK`, `KOST_HERHAAL`, `KOST_WEG`, `KOST_KLEM_LOS` (een
  klemtoon op een noot zonder accent).

## 12. Eigen pointering van de vertaler (`|` in tekst/, Marco 12 december 2026)

In `tekst/` mag de vertaler in een halfregel één `|` zetten: **hier begint de formule** (Palmers cijfer,
§ 1), tussen woorden (`Zich | dag en nacht toe`) of in een woord (`recht|vaardigen`). `tools/latex2bron.py`
haalt de streep uit de tekst (`palmer.hand_begin`) en geeft de plaats door aan `tools/palmer.py`
(`herpointeer(..., vast=...)`, `vast_begin`). **Sinds 13 december (Marco):** vanaf de `|` één noot per lettergreep, zonder
accentregels; is de halfregel te kort, dan vallen de laatste noten weg; is hij te lang, dan komen de
extra lettergrepen op de laatste noot (herhaald, `=`).
Regels zonder `|` en psalmen zonder `|` gaan helemaal automatisch. De handmatige `|` gaat altijd voor.
Een `|` in een regel die volgens de afwisseling gereciteerd wordt, geeft die regel een formule (met melding).
De keuzepagina's (`alternatief:`, `-nk`) worden opnieuw automatisch gezet en volgen de `|` niet.
Eerste toepassing: psalm 1 (de slotregels van vers 2–6).

## 14. Versimpelde pointing, de standaard (Marco 13 december 2026)

Sinds 13 december is de **versimpelde pointing** de standaard op de site, in de bronnen en in de PDF.
De formule loopt één noot per lettergreep door: nooit een `=` of `||` midden in de formule.
**Herzien 13 december (avond, Marco):** alleen de **eerste noot** van de formule telt als accent, ook
bij formules zonder `^` (die mogen onbeklemtoond blijven, maar liever niet op een lidwoord: `de |Heer`,
niet `|de |Heer`). Volgorde van voorkeur:

1. precies passend (de formule eindigt op de laatste lettergreep);
2. **één noot erbij**: één lettergreep eerder beginnen, de laatste noot wordt herhaald;
3. **één noot weg**: één lettergreep later beginnen, de laatste noot valt weg;
4. **twee noten erbij**.

Kosten in `tools/palmer.py` (`begin_versimpeld`, bijgesteld na Marco's feedback 13 dec. 18.22: niet
herhalen weegt zwaarder dan de perfecte klemtoon): verschuiving 0 / 1,2 (één erbij) / 1,6 (één weg;
0,8 als die laatste noot een melisme is) / 3,2 (twee erbij) (`KOST_VERSIMPELD`, `KOST_MELISME_WEG`)
plus de lettergreep onder de eerste noot (`KOST_EERSTE_NOOT`: klemtoon 0, zwak woordje 1,0, lidwoord/
voorzetsel/voegwoord 2,0 (`HEEL_ZWAK`), nevenklemtoon 1,2, achtervoegsel 3,0, midden 3,0, voorvoegsel
5,0), plus 1,5 als de formule daardoor vóór een leesteken begint. Zo: `|Er |is |geen |God` (niet
`ge|zegd: Er ...`), `|geen |vre|ze |was`, `de |Heer`, `sprekende |met |Zijn |hart` (het melisme valt weg). Bij formules van één of twee noten (Marco 18.38) gaat
één weg vóór één erbij (`KOST_KORT`: 1,0 / 1,6): `verstandig |maakt`, niet `ver|stan|dig =maakt`.

**Bijgesteld 13 dec. 21.55 (Marco):** liever de eerste noot op een onbelangrijk woord dan een noot erbij
of weg (`tegen |Mij opstellen`, `die |Mijn hoofd opheft`): zwak woordje 0,5, lidwoord/voorzetsel/
voegwoord 1,0 (bij formules van 1–2 noten 2,0: `de |Heer`). Maar nooit op een onbeklemtoonde lettergreep
van een inhoudswoord (achtervoegsel en midden 3,5): `aangezicht |van het land`, `|ge|ven op Zijn tijd`.
Klemtonen erbij in tools/klemtoon.txt: GE-ven (en vormen), tien-DUI-zen-den. Een
eigen `|` in `tekst/` (§ 12) gaat voor. In de versimpelde pointing staan de klemtonen niet vet (site
en PDF), en in de notenbalk staat het accentstreepje alleen op de eerste noot (bij formules met een
accent). Palmers pointing blijft ongewijzigd.

**Bijgesteld 15 dec. (Marco: in psalm 16 en de doxologie werden goede klemtonen gemist):** een
lidwoord, voorzetsel of voegwoord onder de eerste noot kost nu 1,7 (`KOST_HEEL_ZWAK`; *voor* en *na*
horen er nu ook bij), zodat een echte klemtoon met één noot erbij of weg wint: `Neig Uw |oor tot Mijn
gebed`, `wees hen voor en |werp hen neer`, `verzadigd met |kinderen`, `voor de |povere`. Een voornaamwoord
blijft 0,5 (`die |Mijn hoofd opheft`). Twee noten erbij kost 3,4 (was 3,2), zodat `tienduizenden |van het
volk` niet `tien|DUIzenden van =het =volk` wordt. Klemtonen erbij in tools/klemtoon.txt: GLO-rie,
pu-PIL, el-LEN-de, aan-SCHOU-wen, BE-ker, BE-ving, hoog-MOE-dig en andere.

**Bijgesteld 18 dec. (Marco: te vaak een verkorte slotformule, o.a. bij Zacharias):** bij formules van
meer dan twee noten gaan **twee noten erbij** (laatste noot twee keer herhaald, 2,0) vóór **één noot weg**
(2,6; ook bij een slotmelisme, 2,2): `in de |weg |van |de =vre=de`, `|zal |voor|spoe|dig =zijn`. Een
lidwoord, voorzetsel of voegwoord onder de eerste noot kost nu 2,8. Bij de **korte formules** (1–2 noten,
`G… A G`) juist vaker één weg: de eerste noot op de laatste klemtoon als die belangrijker is dan het woord
ervoor (0,4, alleen op een echte klemtoon): `o |Heer`, `Mijn |God`, `in Mijn |hart`, `Ik ben |ziek`.

**Bijgesteld 18 dec. (avond, Marco):** bij lange formules mag de eerste noot vaker op een onbelangrijk woord
vallen als dat een weglating of twee extra noten voorkomt: een lidwoord, voorzetsel of voegwoord onder de
eerste noot kost nu 1,5 (was 2,8): `zij de zegen |en de eer`, `om Zijn genade |te gedenken`. Eén noot erbij
(1,2) om een belangrijk woord te benadrukken blijft: `Neig Uw |oor tot Mijn gebed`. Korte formules ongewijzigd.

**Engels (Marco 19 dec., Song of Love):** bij formules van meer dan twee noten kost een zwak woord (lidwoord,
voorzetsel, voornaamwoord, hulpwerkwoord) onder de eerste noot 2,8 (`KOST_ZWAK_EN`), zodat het slot niet een heel
woord te vroeg begint: `it shall |va|nish |a|way`, `they shall |trem|ble |in |it`, `then that which is in |part shall
be done a=way`. Oude werkwoordsvormen op -eth/-est krijgen lettergrepen en klemtoon van de stam (`re|joi|ceth`,
`en|vi|eth`, tools/engels.py `_archaisch`); `perfect`, `desert`, `present` met de klemtoon vooraan.

**Engels, bijgesteld 19 dec. (middag, Marco, Ps 138):** te veel inkortingen. Bij formules van meer dan twee noten
gaat een noot weg nu pas als niets anders bij een klemtoon past (4,0; een slotmelisme weg 5,0); één of twee noten erbij
gaan voor, ook met een zwak woord onder de eerste noot (weer 1,5): `and |mine |up-|ris=ing`, `it |shall |va|nish
|a|way`, `Rejoiceth not |in |i|ni|qui=ty`. Inkortingen bij lange formules in het Engels: 547 -> 2. Korte formules
(1-2 noten) ongewijzigd.

**Reciteernoot (Marco 26 dec.):** de reciteernoot mag niet worden overgeslagen, tenzij het niet anders kan. Elke halfregel
begint met minstens één gereciteerde lettergreep (`KOST_GEEN_RECITATIE`; ook na een buiging); is de tekst te kort, dan wordt
het slot ingekort: `to |save |sin|ners`, `and |bless |the |Lord`. Uitzonderingen: na de intonatie, en een halfregel van
hooguit twee lettergrepen. Een Engels psalmvers dat te kort is voor mediatie én slot met elk een reciteernoot wordt met een
buiging aan het vers erna verbonden (`te_kort` in tools/brenton_psalmen.py): `My soul, praise the Lord. †` (Ps 145:1), ook
Ps 65:1. Regelverdeling met de hand voor de Engelse psalmen: `INDELING` in hetzelfde bestand.

**Eén noot erbij (Marco 26 dec.; herzien 27 dec., zie hieronder), formules van meer dan twee noten:** één lettergreep eerder beginnen om op een klemtoon te
vallen gaat voor als die klemtoon in een woord van meer lettergrepen ligt (`KOST_ERBIJ_LANG_WOORD` 0,3: `Zich|zelf |heeft |ver|ne=derd`),
maar niet van het ene eenlettergrepige woord naar het andere (`KOST_ERBIJ_KORT_WOORD` 1,6: `Neig Uw oor |tot |Mijn |ge|bed`;
dat vervangt het voorbeeld `|oor tot Mijn gebed` hierboven). Korte formules ongewijzigd.

**Eén noot erbij, herzien (Marco 27 dec.), formules van meer dan twee noten:** de beperking van 26 dec. tot langere woorden is
vervallen. Eén lettergreep eerder beginnen om op een klemtoon te vallen kost nu altijd 0,3 (`KOST_ERBIJ_KLEMTOON`), dus minder dan
een zwak woord onder de eerste noot (0,5 of 1,5): `Neig Uw |oor |tot |Mijn |ge=bed`, `in de |wet |van |de =Heer`. Past de formule
al precies op een klemtoon (0), dan verschuift zij niet; beginnen vóór een leesteken kost nog steeds 1,5 extra. Mediatie en slot,
Nederlands en Engels.

**Reciteernoot heeft voorrang (Marco 27 dec., avond):** de uitzondering "na de intonatie" van 26 dec. is vervallen. Begint de
formule het liefst op de eerste lettergreep na de intonatie (of van de regel), dan wordt opnieuw gekozen zonder die plek, en
kost één noot weg nog maar 1,0 (`KOST_WEG_RECITATIE`): het slot wordt ingekort. `God was manifest |in |the |flesh` (was
`God was |ma|ni|fest |in =the =flesh`), `O Lord, thou |hast |proved |me`, `Hallowed |be |thy |name`. Vervangt
`KOST_GEEN_RECITATIE`. De plechtige vorm van de oden van Mariam en Zacharias houdt de oude pointering.

**Palmer** (de vorige standaard) is de andere optie. `tools/latex2bron.py` schrijft beide:
`bronnen/<naam>.txt` (versimpeld) en `bronnen/palmer/<naam>.txt` (Palmer); build.py maakt van de tweede
`<naam>-palmer.html`. In het instellingenmenu (tandwiel) kiest iedereen "Pointing: Versimpeld |
Palmer" (Marco: in de site heet het "pointing"), onthouden in `bg_pointering`; ook autoplay volgt die keuze. De keuzepagina's voor andere
tonen (`alternatief:`) zijn versimpeld, de `-nk`-proef blijft zoals hij was.

**Notenbalk bovenaan** (Marco 13 december): de noten die herhaald mogen worden staan als open halve noot,
de noten die mogen wegvallen tussen haakjes, volgens de pointing van de pagina (`stijl_marks` in
psalmpoint.py). Versimpeld: de laatste noot van mediatie en slot (beide). Palmer: herhalen op de noot na
het eerste accent (twee accenten met een noot ertussen) en op de laatste noot (bij II.1-slot en VII met
twee accenten op het laatste accent); wegvallen de voorbereidende noten vóór het eerste accent en de
noten na het laatste accent (mechanische mediaties van I en VI: alle noten behalve de laatste). De
`-nk`-proef houdt zijn eigen tekens; met de hand gepointeerde pagina's krijgen geen tekens.

**Melismen zonder herhaalde noot** (Marco 20 dec.): in de versimpelde pointing zingt een melisme nooit twee keer
dezelfde noot achter elkaar: III.5 `(B-A-A)` wordt `(B-A)` (getransponeerd: (F-E-E) -> (F-E)), I.8 `(G-F-F)` -> `(G-F)`,
IV.2 `(E-D,-D,)` -> `(E-D,)`. Dat gebeurt bij het renderen (`zonder_herhaling` in psalmpoint.py); het aantal neumen
en dus de pointering blijven gelijk, modi.txt en Palmers pointering houden de oorspronkelijke groepen.

## 13. Psalm 11–14 op Palmer (Marco 13 december 2026)

Psalm 11–14 hadden de eigen pointering van de vertaler. Sinds 13 december staan ze, net als de andere
psalmen, op `pointering: palmer`. De oude pointering is bewaard in `bronnen/eigen/psalm<N>.txt` en
verschijnt in devmodus als keuze **Eigen (toon)** (`psalm<N>-eigen.html`). Die bestanden worden niet
gegenereerd: verandert de tekst in `tekst/`, dan loopt de eigen versie achter.
