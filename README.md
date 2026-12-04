# Bijbelgezang

Een meezing-site voor **de 151 psalmen** en **de geestelijke liederen (de oden)**,
alles rechtstreeks uit de Schrift (Septuaginta-telling). Elke psalm is een
pagina waarop je kunt meezingen: de tekst licht lettergreep voor lettergreep op
terwijl de toon klinkt, met de pointering (noten) boven en onder de tekst en de
gegraveerde toonformule bovenaan.

De gebouwde site staat in [`docs/`](docs/) en is bedoeld voor **GitHub Pages**.

## Bouwen

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 build.py
```

Dit zet:

- `docs/psalmen/psalm<N>.html` &mdash; de meezing-pagina per psalm;
- `docs/psalmen.pdf` &mdash; één gecombineerde PDF met alle psalmen;
- `docs/index.html` &mdash; de landingspagina: een rooster van de 151 psalmen
  (10 breed) en de lijst met oden.

Extra opties worden doorgegeven aan de zetter, bijv.
`python3 build.py --style numbers --size 12`. Zie `python3 psalmpoint.py --help`.

## Een psalm toevoegen

Zet een bestand `bronnen/psalm<N>.txt` neer (met `<N>` het psalmnummer in de
Septuaginta-telling) en draai `python3 build.py` opnieuw. De landingspagina
linkt het nieuwe nummer dan automatisch in het rooster.

## Invoerformaat

Zie `bronnen/psalm11.txt` als voorbeeld en de uitleg bovenin `psalmpoint.py`.
In het kort:

```
label:         Psalm
chapter:       11 (12)
subtitle:      Toon I.2
intonation:    FG          # de eerste lettergrepen van vers 1
reciting note: A           # de reciteertoon (tenor)
mediation:     GA          # de formule van de mediatie (eerste helft)
ending:        GF(G-A)G    # de formule van de slotwending (tweede helft)
transpose:     G           # werkelijk gezongen reciteertoon

1. Red Mij, o Heer, want de vrome is |ver|gaan;
   want waarheden zijn ... onder de zo|nen |der |men|sen.
```

- Een `|` markeert een lettergreep die een noot draagt. Markeer de **laatste X
  lettergrepen** van een halfregel, waarbij `X` het aantal noten van de formule is.
- Binnen een vers wisselen de halfregels elkaar af: 1e = mediatie, 2e = slot,
  3e = mediatie, &hellip;
- Geef je **geen** `=> ...` op, dan wordt automatisch de normale mediatie/slot
  gebruikt &mdash; zonder herhaalde noten of podatus. Wil je een regel zelf
  precies uitschrijven, dan kan dat nog steeds met `=> ...` (dat heeft voorrang).
- `(G-A)` = meerdere noten op één lettergreep. `*` = pauze in de regel.

## GitHub Pages

Zet onder **Settings &rarr; Pages**: *Deploy from a branch*, branch `main`,
map `/docs`. Na `python3 build.py` de wijzigingen in `docs/` committen en pushen.
