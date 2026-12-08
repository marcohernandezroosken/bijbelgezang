# De LaTeX-bron van de vertaling

Sinds 8 december 2026 is **de LaTeX in `latex/boeken/` de bron van de hele vertaling**: de Bijbel-PDF,
het psalmboek én de website komen daaruit. Je bewerkt alleen deze bestanden; de pointering voor het
zingen zet een script er automatisch bij.

```
latex/
  bijbel.tex            de Bijbel (alle boeken uit boeken/, in canonieke volgorde)
  psalmboek.tex         psalmen en oden op de Gregoriaanse psalmtonen
  boeken/<boek>.tex     één bestand per bijbelboek (jakobus.tex, lucas.tex, ...)
  boeken/psalmen/psalm003.tex   één bestand per psalm (LXX-nummer, drie cijfers)
  opmaak/               de vormgeving (lettertype, marges, kleuren)
  gen/                  GEGENEREERD voor het psalmboek: niet bewerken
  oud/                  de oude Anglican-chant-bestanden (alleen ter naslag)
```

## Werkwijze

1. Vertaal of verbeter in `latex/boeken/...`.
2. Draai `python3 tools/maak_pdf.py` (of `python3 build.py` voor de website). Het script
   - zet de LaTeX om naar `bronnen/` (de bestanden van de site) en pointeert elke halfregel met
     het algoritme van de site (`tools/palmer.py`, Palmers regels, zie `POINTERING.md`);
   - maakt `latex/gen/gezangen.tex` (de gepointeerde tekst met vet/cursief) en de notenbalken;
   - draait LuaLaTeX en zet `docs/bijbel.pdf` en `docs/psalmboek.pdf` klaar.

`bijbel.tex` kun je ook gewoon in je eigen LaTeX-editor bouwen (kies **LuaLaTeX**). Voor
`psalmboek.tex` moet het script eerst gedraaid hebben, anders zie je de vorige pointering.

Bewerk `bronnen/*.txt` niet meer met de hand: het script schrijft ze opnieuw en weigert als een bron
na het genereren is veranderd (zo gaat er niets stilletjes verloren).

## Opmaak in de tekst

| Wat | Schrijf |
| --- | --- |
| nieuw boek | `\boek{Iákobos}` |
| hoofdstuk | `\hoofdstuk{2}` |
| versnummer | `\vs{12}` (midden in de tekst mag) |
| nieuwe regel (poëzie) | `\\` aan het eind van de regel |
| regel springt in | `\inspr` aan het begin van de regel |
| nieuwe alinea | lege regel |
| toegevoegde woorden | `\textit{dan}` |
| citaat uit het OT | `\citaat{u zult uw naaste liefhebben}` |
| voetnoot | `\noot{Of \textit{tevergeefs}}` |
| verwijzing | `\verw{Gen. 1:16; Ps. 135:7}` |

Letters met accenten typ je gewoon (é, ë, Abraä́m); `--` wordt –.

### Psalmen

```latex
\psalm{3}{O Heer, waarom zijn zij vermenigvuldigd}     % nummer (LXX) en beginwoorden
%@ toon: VII.1                                         % de psalmtoon (bronnen/modi.txt)
%@ alternatief: VI                                     % andere toon om uit te proberen (site, devmodus)
%@ pointering: palmer                                  % automatisch; weglaten = met de hand (zie onder)
%@ transpose: G
\opschrift{Een psalm van Dauíd, toen hij wegvluchtte ...}

\vs{2} O Heer, waarom zijn zij vermenigvuldigd die Mij verdrukken? \\
  Velen staan tegen Mij op.

\vs{3} Velen zeggen van Mijn ziel: \\
  “Er is geen redding voor Hem in Zijn God.”
\rubriek{Diapsalma}
...
\doxologie
```

- Elke regel (gescheiden door `\\`) is een **halfregel**. Per vers wisselen mediatie en slot af; heeft
  een vers een oneven aantal halfregels, dan wordt de eerste gereciteerd (zonder formule).
- `†` midden in of aan het eind van een halfregel = korte pauze; de halfregel loopt door.
- Afwijken van de standaard: `\recitatie` aan het begin van een regel (geen formule) of `\formule`
  (wel een formule, bv. bij verzen van één halfregel die met het volgende vers een paar vormen).
- `\doxologie` zet Openb. 5:13 onder de psalm (alleen in het psalmboek en op de site).
- In de Bijbel-PDF verdwijnen `†`, `\doxologie`, `\recitatie` en `\formule` vanzelf; voetnoten bij een
  psalm verschijnen alleen in de Bijbel.

**Pointering met de hand** (psalm 11–14, Mariám, Zacharías: zonder `%@ pointering: palmer`): de
bestaande pointering in `bronnen/` blijft staan zolang de tekst van die halfregel niet verandert.
Verander je de tekst, dan pointeert het script die regel automatisch en meldt dat.

### Oden

Een ode staat op zijn bijbelplaats, in het boek:

```latex
\hoofdstuk{1}
\begin{ode}{ode-mariam}{Ode van Mariám}{Lóukas 1:46–55}
%@ toon: VIII.1
...
\end{ode}
```

De eerste naam (`ode-mariam`) is de bestandsnaam op de site (`ODES` in `build.py`).
