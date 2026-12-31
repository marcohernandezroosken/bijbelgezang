# De vertaling bewerken

**Dit is de bron van de hele vertaling** (sinds 9 december 2026). De website, de Bijbel-PDF en het
psalmboek komen allemaal uit deze bestanden. Je typt alleen tekst; de pointering voor het zingen
zet de computer er zelf bij.

```
tekst/<boek>.md              één bestand per bijbelboek (jakobus.md, lucas.md, ...)
tekst/psalmen/psalm003.md    één bestand per psalm (LXX-nummer, drie cijfers)
```

## Eén handeling

- **Op GitHub:** open een bestand in `tekst/`, klik op het potlood, pas aan en klik *Commit changes*.
  GitHub bouwt daarna alles opnieuw (tab *Actions*, ongeveer 5 minuten): de site, `docs/bijbel.pdf`
  en `docs/psalmboek.pdf`. Gaat er iets mis (bv. een tikfout in de notatie), dan staat de foutmelding
  met bestand en regelnummer in die tab en krijg je een e-mail.
- **Op je eigen computer:** `python3 build.py` doet hetzelfde (voor de PDF's is LuaLaTeX nodig).

Alles buiten `tekst/` wordt gemaakt; bewerk `latex/boeken/` of `bronnen/` dus niet met de hand
(de computer weigert dan te bouwen, zodat er niets stilletjes verloren gaat).

## Bijbelboek

```
# Iakobos

## 1
bron: jacobus.tex

[1] Iakobos, een slaaf van God en de Heer Iesous de Gezalfde,
Aan de twaalf stammen in de verstrooiing:
Gegroet!

[2] Beschouw het als enkel blijdschap, mijn broers, ... [3] wetende dat ...
```

| Wat | Schrijf |
| --- | --- |
| boek / hoofdstuk | `# Iakobos` / `## 2` |
| versnummer | `[12]`, ook midden in een regel |
| nieuwe alinea | lege regel |
| nieuwe regel (poëzie) | gewoon een nieuwe regel |
| regel springt in | begin de regel met spaties |
| toegevoegde woorden (cursief) | `*dan*` |
| citaat uit het OT (kleinkapitaal) | `{u zult uw naaste liefhebben}` |
| voetnoot | `[^Of *tevergeefs*]` |
| verwijzing | `[@Gen. 1:16; Ps. 135:7]` |

## Vertaalnoten

Een vertaalnoot is geen voetnoot, maar de verdediging van een vertaalkeuze. Vertaalnoten staan apart, per boek, in
`tekst/vertaalnoten/<boek>.md` (dezelfde bestandsnaam als het boek). Op de site staat achter het vers een klein grijs
rondje dat de noot opent; in de PDF staan ze niet.

```
# Iakobos

## 4:3 | uit te geven

“Opeten in uw genoegens” is hier ook mogelijk. ...
```

`4:3` = hoofdstuk en vers; achter `|` (mag weg) de woorden waar de noot over gaat. Lege regel = nieuwe alinea, `*cursief*`.

## Psalm

```
# Psalm 3 | O Heer, waarom zijn zij vermenigvuldigd
toon: VII.1
alternatief: VI
pointering: palmer
transpose: G

> Een psalm van Dauid, toen hij wegvluchtte van het aangezicht van zijn zoon Abessalom.

[2] O Heer, waarom zijn zij vermenigvuldigd die Mij verdrukken?
    Velen staan tegen Mij op.

[3] Velen zeggen van Mijn ziel:
    “Er is geen redding voor Hem in Zijn God.”
~ Diapsalma

[doxologie]
```

- Kop: `# Psalm <nummer> | <beginwoorden>`; bij een afwijkende Hebreeuwse telling `# Psalm 11 (12) | ...`.
- Gegevens direct onder de kop: `toon:` (de psalmtoon; laat u die weg, dan krijgt de psalm vanzelf de standaardtoon
  uit `standaardtonen.md` met `pointering: palmer` en `transpose: G`; `toon: recto tono` = bewust zonder melodie), `alternatief:` (om uit te proberen op de site),
  `pointering: palmer` (automatisch; zonder deze regel blijft je eigen pointering in psalm 11–14 staan
  zolang de tekst van die halfregel niet verandert), `transpose: G`.
- `>` = het opschrift. Inspringen is alleen voor het oog.
- **De melodie volgt uit enters, lege regels en plussen** (sinds 29 december 2026), niet uit de versnummers:
  - één enter = de volgende helft van de melodie (mediatie, slot, mediatie, slot ...);
  - een lege regel = de melodie begint opnieuw;
  - een losse `+` (of `†`), midden in of aan het eind van een regel = korte pauze, de zang blijft op de reciteertoon
    en gaat verder met dezelfde helft, ook over een lege regel of een versnummer heen;
  - staat er tussen twee lege regels een oneven aantal helften, dan wordt de eerste gereciteerd, alsof er een `+` achter staat. `~ Diapsalma` = rubriek. `[doxologie]` = Openb. 5:13 eronder
  (alleen gezongen, niet in de Bijbel).
- Zelden nodig, uitzondering op de afwisseling: `[recitatie]` (geen formule) of `[formule]` (wel een formule) aan het
  begin van de regel.
- **Eigen pointering:** een `|` in een halfregel zegt waar de formule (mediatie of slot) begint, tussen
  twee woorden (`oefent Hij Zich | dag en nacht`) of midden in een woord (`zal voor|spoedig zijn`).
  De computer zet de noten vanaf daar; een regel zonder `|` wordt helemaal automatisch gepointeerd.
  Hooguit één `|` per halfregel; in de leestekst en de Bijbel-PDF staat de streep niet.

## Engels gezang: alleen de regelverdeling

Van een Engels gezang (de tekst is de King James Version of Brenton) past u alleen de regelverdeling aan, in
`tekst/engels/`. Nu staat daar `hymne-van-de-liefde.md` (1 Korintiërs 13). Dezelfde regels als hierboven: enter,
lege regel en `+`. De regel `gezang: cant-liefde` en de versnummers `[4]` blijven staan, en de woorden zelf blijven
gelijk; verandert er per ongeluk een woord, dan stopt de bouw met een melding welk vers het is.

## Ode

Een gezongen ode staat in het boek, onder zijn hoofdstuk:

```
## 1

### ode-mariam | Ode van Mariam | Loukas 1:46–55
toon: VIII.1

> En Mariam zei:

[46] [formule] “Mijn ziel maakt de Heer groot,
...
```

De ode loopt tot de volgende kop (of tot een regel `---`, als er daarna gewone tekst van hetzelfde
hoofdstuk volgt). `ode-mariam` is de naam van de pagina op de site (`ODES` in `build.py`).

## Taalcontrole

Bij elke commit in `tekst/` kijkt GitHub ook de spelling en de vaste vertaalkeuzes na (workflow
*Taalcontrole*, tab *Actions*, ongeveer een halve minuut). Het rapport staat in de samenvatting van die
run; bij de gewijzigde bestanden verschijnen de meldingen ook als gele waarschuwingen. De controle
verandert niets aan je tekst en houdt de bouw van de site niet tegen.

- Een goed woord dat steeds gemeld wordt (een naam, een oude vorm): zet het in `tools/taalcontrole/woorden.txt`.
- Vaste vertaalkeuzes (bv. ὑπερασπιστής = Verdediger, 'zodat' en niet 'opdat'): `tools/taalcontrole/regels.txt`.
- Zelf draaien: `python3 tools/taalcontrole.py` (met `hunspell` en `hunspell-nl` geïnstalleerd).
