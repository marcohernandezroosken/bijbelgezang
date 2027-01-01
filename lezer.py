#!/usr/bin/env python3
"""Lezer: de Septuaginta en het Nieuwe Testament in het Grieks, het Engels en (waar die er is) Marco's eigen
vertaling, naast elkaar en met voorlezen -> docs/lezer/ (aangeroepen door build.py).

Teksten (per vers uitgelijnd; versnummers van dezelfde uitgave):
  Grieks     bronnen/grieks/lxx/<slug>.txt  Brentons uitgave (1851, publiek domein)
             bronnen/grieks/nt/<slug>.txt   Nestle 1904 met lemma's (CC0)          (tools/grieks_bron.py)
  Engels     bronnen/engels/lxx/<slug>.txt  Brentons Engelse vertaling (1851, publiek domein; geen 3-4 Makk)
             bronnen/engels/nt/<slug>.txt   King James Version (publiek domein)    (tools/engels_bron.py)
  Nederlands de eigen vertaling uit tekst/ (via bijbel.load_chapters, dezelfde bron als de Voorleesbijbel)

Op de pagina kiest de lezer 1 of 2 van de 3 teksten (naast elkaar; op een smal scherm per vers onder elkaar),
en laat voorlezen in één taal of afwisselend (de twee getoonde teksten, in de getoonde volgorde, per vers of
per hoofdstuk), met hoofdstuk herhalen en autoplay naar het volgende hoofdstuk. Alles in lezer.js/lezer.css.

Voorlezen: als er voor een hoofdstuk een ingesproken mp3 is (docs/lezer/audio/<el|en|nl>/<slug>-<h>.mp3 + .json
met de tijden per vers, gemaakt met tools/lezer_audio.py), dan die; anders de stem van het apparaat (Web Speech).

Links naar de concordantie (Marco 27 dec. 2026): met de schakelaar in de instellingen (bg_vb_cw) maakt lezer.js van elk Grieks
woord een link naar zijn lemma in de volledige concordantie (docs/concordantie/lemma/<slug>.json, zie concordantie_vol.py).
De links staan niet in de HTML: dat zou de site ruim 100 MB groter maken.
Parse (Marco 27 dec. 2026): op dezelfde manier een venstertje per Grieks woord (bg_vb_parse; docs/concordantie/parse/<slug>.json).
"""
import glob
import html
import json
import os
import re

import bijbel
import psalmpoint as pp

HERE = os.path.dirname(os.path.abspath(__file__))

LXX = [('Genesis', 'genesis'), ('Exodus', 'exodus'), ('Leviticus', 'leviticus'), ('Numeri', 'numeri'),
       ('Deuteronomium', 'deuteronomium'), ('Jozua', 'jozua'), ('Richteren', 'richteren'), ('Ruth', 'ruth'),
       ('1 Samuël (1 Koninkrijken)', '1-samuel'), ('2 Samuël (2 Koninkrijken)', '2-samuel'),
       ('1 Koningen (3 Koninkrijken)', '1-koningen'), ('2 Koningen (4 Koninkrijken)', '2-koningen'),
       ('1 Kronieken', '1-kronieken'), ('2 Kronieken', '2-kronieken'), ('1 Esdras', '1-esdras'),
       ('2 Esdras (Ezra en Nehemia)', '2-esdras'), ('Esther', 'esther'), ('Judit', 'judit'), ('Tobit', 'tobit'),
       ('1 Makkabeeën', '1-makkabeeen'), ('2 Makkabeeën', '2-makkabeeen'), ('3 Makkabeeën', '3-makkabeeen'),
       ('4 Makkabeeën', '4-makkabeeen'), ('Psalmen', 'psalmen'), ('Gebed van Manasse', 'gebed-van-manasse'),
       ('Spreuken', 'spreuken'), ('Prediker', 'prediker'), ('Hooglied', 'hooglied'), ('Job', 'job'),
       ('Wijsheid', 'wijsheid'), ('Sirach', 'sirach'), ('Hosea', 'hosea'), ('Amos', 'amos'), ('Micha', 'micha'),
       ('Joël', 'joel'), ('Obadja', 'obadja'), ('Jona', 'jona'), ('Nahum', 'nahum'), ('Habakuk', 'habakuk'),
       ('Sefanja', 'sefanja'), ('Haggaï', 'haggai'), ('Zacharia', 'zacharia'), ('Maleachi', 'maleachi'),
       ('Jesaja', 'jesaja'), ('Jeremia', 'jeremia'), ('Baruch', 'baruch'), ('Klaagliederen', 'klaagliederen'),
       ('Brief van Jeremia', 'brief-van-jeremia'), ('Ezechiël', 'ezechiel'), ('Susanna', 'susanna'),
       ('Daniël', 'daniel'), ('Bel en de draak', 'bel'),
       ('Enoch', 'enoch')]   # Griekse delen van 1 Enoch, achteraan bij de profeten (Marco 16 dec.)
NT = [(n, s) for n, s, _ in bijbel.NT]
# Boeken met de naam van een persoon: onze Griekse transliteratie (Marco 15 dec.: "Judith is dan Joudith"),
# op de Nederlandse en de Engelse site. (Nederlandse naam, Engelse naam)
NAAM = {'jozua': ('Jezus Nave', 'Jesus Nave'), 'ruth': ('Ruth', 'Ruth'),
        # Marco 26 dec.: overal 1-4 Koninkrijken en 2 Esdras, zonder andere naam tussen haakjes (het zoekveld kent de oude namen nog)
        '1-samuel': ('1 Koninkrijken', '1 Kingdoms'), '2-samuel': ('2 Koninkrijken', '2 Kingdoms'),
        '1-koningen': ('3 Koninkrijken', '3 Kingdoms'), '2-koningen': ('4 Koninkrijken', '4 Kingdoms'),
        # Marco 27 dec.: Paraleipomenon = Aanvullingen (EN Supplements, zoals NETS)
        '1-kronieken': ('1 Aanvullingen', '1 Supplements'), '2-kronieken': ('2 Aanvullingen', '2 Supplements'),
        '1-esdras': ('1 Esdras', '1 Esdras'), '2-esdras': ('2 Esdras', '2 Esdras'),
        'esther': ('Esther', 'Esther'), 'judit': ('Judith', 'Judith'), 'tobit': ('Tobit', 'Tobit'),
        'gebed-van-manasse': ('Gebed van Manasses', 'Prayer of Manasses'), 'job': ('Job', 'Job'),
        'wijsheid': ('Wijsheid van Salomon', 'Wisdom of Salomon'), 'sirach': ('Sirach', 'Sirach'),
        'spreuken': ('Gezegdes', 'Proverbs'),      # Παροιμίαι (Marco 29 dec.)
        'hosea': ('Oseë', 'Oseë'), 'amos': ('Amos', 'Amos'), 'micha': ('Micheas', 'Micheas'), 'joel': ('Joël', 'Joël'),
        'obadja': ('Abdias', 'Abdias'), 'jona': ('Jonas', 'Jonas'), 'nahum': ('Naüm', 'Naüm'),
        'habakuk': ('Ambakum', 'Ambakum'), 'sefanja': ('Sofonias', 'Sophonias'), 'haggai': ('Aggeüs', 'Aggeüs'),
        'zacharia': ('Zacharias', 'Zacharias'), 'maleachi': ('Malachias', 'Malachias'), 'jesaja': ('Esaias', 'Esaias'),
        'jeremia': ('Jeremias', 'Jeremias'), 'baruch': ('Baruch', 'Baruch'),
        'brief-van-jeremia': ('Brief van Jeremias', 'Letter of Jeremias'), 'ezechiel': ('Jezekiël', 'Jezekiël'),
        'susanna': ('Susanna', 'Susanna'), 'daniel': ('Daniël', 'Daniël'), 'enoch': ('Enoch', 'Enoch')}
NAAM_EN_NT = {'matteus': 'Matthew', 'marcus': 'Mark', 'lucas': 'Luke', 'johannes': 'John',
              'jakobus': 'James', '1-petrus': '1 Peter', '2-petrus': '2 Peter', '1-johannes': '1 John',
              '2-johannes': '2 John', '3-johannes': '3 John', 'judas': 'Jude', '1-timoteus': '1 Timothy',
              '2-timoteus': '2 Timothy', 'titus': 'Titus', 'filemon': 'Philemon'}
OUDE_NAAM = {s: n for n, s in LXX}                 # voor het zoekveld: 'judit' vindt Joudith
LXX = [(NAAM.get(s, (n,))[0], s) for n, s in LXX]
EN_LXX = {'3-makkabeeen': '3 Maccabees', '4-makkabeeen': '4 Maccabees'}     # Brenton heeft ze niet in het Engels

# kolommen: g = Grieks, e = Engels, n = Nederlands; map van de ingesproken audio per taal
KOL = {'g': 'el', 'e': 'en', 'n': 'nl'}

BRON = {'lxx': 'Grieks van de Septuaginta-uitgave van Brenton (Londen, 1851; publiek domein).',
        'nt': 'Nestle 1904, met parse (biblicalhumanities.org, CC0).',
        'overig': 'Grieks van 1 Enoch: Online Critical Pseudepigrapha (CC BY 4.0; Akhmim, Syncellus, Vat. gr. 1809, '
                  'Chester Beatty–Michigan); versgrenzen en tekens bewerkt.'}
BRON_EN = {'lxx': 'Greek and English: Brenton’s edition of the Septuagint (London, 1851; public domain).',
           'nt': 'Greek: Nestle 1904, with parsing (biblicalhumanities.org, CC0). English: King James Version (public domain).',
           'overig': 'Greek of 1 Enoch: Online Critical Pseudepigrapha (CC BY 4.0; Akhmim, Syncellus, Vat. gr. 1809, '
                     'Chester Beatty–Michigan); verse divisions and signs adapted. English: AI translation from the Greek '
                     '(provisional); 97:1–5 after R. H. Charles (1917, from the Ethiopic; public domain).'}
# parse (tools/parse_bron.py), alleen bij Septuaginta en Enoch; CC BY 4.0 vraagt naam, licentie en vermelding van de bewerking
PARSE_NL = ('Parse: LXX-morfologie van Seth Kushniryk (github.com/OpenScriptorium/lxx-morph, CC BY 4.0; tekst van Rahlfs, deels met AI '
            'bepaald), met de computer op deze tekst overgezet en niet per plaats nagelezen.')
PARSE_EN = ('Parsing: LXX morphology data by Seth Kushniryk (github.com/OpenScriptorium/lxx-morph, CC BY 4.0; Rahlfs’ text, partly determined '
            'with AI), transferred to this text by computer and not proofread place by place.')
EN_BRON = {'lxx': 'Engels: Brentons vertaling (1851; publiek domein).',
           'nt': 'Engels: King James Version (publiek domein).',
           'overig': 'Engels: AI-vertaling uit het Grieks (voorlopig); 97:1–5 naar R. H. Charles (1917, uit het Ethiopisch; '
                     'publiek domein).'}
NL_BRON = 'Nederlands: vertaling van Marco Hernandez Roosken (CC BY-NC 4.0).'
NL_BRON_EN = 'Dutch: translation by Marco Hernandez Roosken (CC BY-NC 4.0).'
# Enoch (Marco 16 dec. 2026): de Nederlandse tekst is een AI-vertaling; Marco vertaalt Enoch zelf als eerste na de psalmen
AI_BOEKEN = {'enoch'}
OPMAAK_EN = {'enoch'}    # Engels met opmaak zoals tekst/ (*cursief*, [^voetnoot]); Brenton/KJV zijn platte tekst
AI_BRON = 'Nederlands: AI-vertaling (voorlopig), nog niet de vertaling van Marco Hernandez Roosken.'
AI_BRON_EN = 'Dutch: AI translation (provisional), not yet the translation by Marco Hernandez Roosken.'
AI_LET = ('De Nederlandse en Engelse tekst van Enoch zijn voorlopige vertalingen, gemaakt met AI uit het Grieks. '
          'Aangezien er geen Nederlandse of Engelse vertaling van Enoch uit het Grieks bestaat, ben ik (Marco) van plan '
          'dit boek als eerste te vertalen wanneer ik klaar ben met de Psalmen.')
AI_LET_EN = ('The Dutch and English texts of Enoch are provisional translations, made with AI from the Greek. '
             'Since no Dutch or English translation of Enoch from the Greek exists, I (Marco) plan to translate '
             'this book first when I have finished the Psalms.')

CSS = """
:root{--accent-rgb:140,43,31;--note:#49494b}
.lz h1.ch{margin-bottom:0}
.lz .gtitel{text-align:center;color:var(--mute);letter-spacing:.08em;font-size:.85em;margin:.2em 0 1.2em}
.lz .text{font-size:1.12em;line-height:1.75}
.lz .text p{margin:0 0 .9em}
.lz sup.v{font-size:.55em}
/* links naar de volledige concordantie, gezet door lezer.js; bijna elk woord, dus een rustige stippellijn (Marco 27 dec.) */
.lz a.cw{color:inherit;text-decoration:underline dotted var(--accent);text-decoration-thickness:1px;text-underline-offset:4px}
.lz a.cw:hover{color:var(--accent);background:rgba(var(--accent-rgb),.12)}
/* parse van een Grieks woord (Marco 27 dec.), venstertje van lezer.js */
.lz .gw[data-p]{cursor:pointer;border-radius:3px;-webkit-tap-highlight-color:transparent}
.lz .gw[data-p]:hover,.lz .gw.aan{background:rgba(var(--accent-rgb),.14)}
.gwpop{position:absolute;z-index:20;box-sizing:border-box;width:max-content;max-width:min(21em,calc(100vw - 16px));padding:.7em 1em .75em;
 background:var(--paper);color:var(--ink);border:1px solid rgba(var(--accent-rgb),.35);border-radius:.7em;
 box-shadow:0 8px 24px -10px rgba(0,0,0,.5);font-size:.95rem;line-height:1.45;text-align:left}
.gwpop[hidden]{display:none}
.gwpop p{margin:0 0 .35em}
.gwpop .w{font-size:1.25em;padding-right:1.4em}
.gwpop .l b{color:var(--accent);font-weight:600}
.gwpop .om,.gwpop .meer{color:var(--mute);font-size:.9em}
.gwpop .p b{font-weight:600}
.gwpop .c{margin:.5em 0 0;font-size:.9em}
.gwpop .c a{color:var(--accent)}
.gwpop .x{position:absolute;top:.2em;right:.25em;width:1.9em;height:1.9em;border:0;background:none;color:var(--mute);font:inherit;
 font-size:1.1em;cursor:pointer}
.lz .uitleg{color:var(--mute);text-align:center;font-size:.85em;margin:-.4em 0 1.4em}
.lz .bron{color:var(--mute);font-size:.8em;text-align:center;margin-top:2em}
.lz .bron span{display:block}
.lz .ai-let{border:1px solid var(--accent);border-left-width:4px;border-radius:6px;padding:.6em .9em;margin:0 auto 1.4em;
 max-width:40em;font-size:.88em;line-height:1.5}
.lz .ai-let b{color:var(--accent)}
.lz .ai{display:inline-block;margin-left:.6em;padding:0 .5em;border:1px solid var(--accent);border-radius:999px;
 color:var(--accent);font-size:.72em;vertical-align:middle;letter-spacing:.03em}
.sitenav{display:flex;flex-wrap:wrap;justify-content:center;gap:.5em .8em;margin:.6em 0 0}
.sitenav a{color:var(--accent);text-decoration:none;border:1px solid var(--accent);border-radius:999px;
 padding:.25em .9em;font-size:.88em}
.sitenav a:hover{background:var(--accent);color:var(--paper)}
.wrap.lz.breed{max-width:66em}
/* keuze van de teksten + voorlezen */
.lzbar{position:relative;z-index:6;display:flex;flex-wrap:wrap;gap:.55em .8em;justify-content:center;align-items:center;
 margin:0 -1em 1.4em;padding:.55em 1em;background:var(--paper);font-size:.9em}
.lzbar.on{position:sticky;top:0;box-shadow:0 3px 12px -7px rgba(0,0,0,.45)}
.lzcols{display:inline-flex;border:1px solid rgba(var(--accent-rgb),.55);border-radius:999px;overflow:hidden}
.lzcols button{font:inherit;font-size:.92em;border:0;background:transparent;color:var(--accent);padding:.32em .85em;cursor:pointer}
.lzcols button+button{border-left:1px solid rgba(var(--accent-rgb),.3)}
.lzcols button[aria-pressed=true]{background:var(--accent);color:var(--paper)}
.lzcols button:disabled{color:var(--mute);opacity:.45;cursor:default}
.lzbtn{font:inherit;font-size:.92em;border:1px solid rgba(var(--accent-rgb),.55);background:transparent;color:var(--accent);
 border-radius:999px;padding:.32em .8em;cursor:pointer;white-space:nowrap}
.lzbtn:hover,.lzcols button:not(:disabled):not([aria-pressed=true]):hover{background:rgba(var(--accent-rgb),.1)}
.lzbtn.play{background:var(--accent);color:var(--paper);border-color:var(--accent);min-width:7.5em}
.lzbtn[hidden],.lzbtn.swap[disabled]{display:none}
.lzbtn svg{width:.8em;height:.8em;fill:currentColor;vertical-align:-.05em}
.lzbtn.play svg{margin-right:.4em}
.lzbar select{font:inherit;font-size:.88em;color:var(--ink);background:var(--paper);border:1px solid var(--line);
 border-radius:.5em;padding:.25em .4em;max-width:17em}
.lzbar .instel{position:relative}
.lzbar .instel summary{list-style:none;cursor:pointer;display:flex;align-items:center;justify-content:center;width:2.2em;height:2.2em;
 border-radius:50%;color:var(--accent);border:1px solid rgba(var(--accent-rgb),.45);user-select:none;-webkit-tap-highlight-color:transparent}
.lzbar .instel summary::-webkit-details-marker{display:none}
.lzbar .instel summary svg{width:1.2em;height:1.2em;fill:currentColor;transition:transform .25s}
.lzbar .instel[open] summary{background:rgba(var(--accent-rgb),.12)}
.lzbar .instel[open] summary svg{transform:rotate(60deg)}
.lzbar .instel-in{position:absolute;top:calc(100% + .5em);right:-.5em;z-index:8;display:flex;flex-direction:column;
 align-items:flex-start;gap:.8em;min-width:17em;max-width:min(22em,92vw);padding:1em 1.1em;background:var(--paper);
 border:1px solid rgba(var(--accent-rgb),.3);border-radius:.8em;box-shadow:0 8px 24px -10px rgba(0,0,0,.45);text-align:left}
.lzbar .instel-in label{font-size:.9em;color:var(--mute);display:flex;gap:.45em;align-items:center;flex-wrap:wrap}
.lzbar .instel-in label.chk{flex-wrap:nowrap;align-items:flex-start}
.lzbar .instel-in label.chk input{margin-top:.25em}
.lzbar .instel-in input{accent-color:var(--accent)}
.lzbar .instel-in .kop{font-size:.78em;letter-spacing:.06em;text-transform:uppercase;color:var(--accent);margin-bottom:-.4em}
.lzbar .instel-in .stemcred{font-size:.78em;color:var(--mute);margin:-.4em 0 0}
.lzg{display:inline-flex;align-items:center;gap:.45em;flex-wrap:nowrap}
.lzmsg{flex-basis:100%;text-align:center;font-size:.85em;color:var(--accent);margin:-.2em 0 0}
.lzmsg:empty{display:none}
/* de teksten, per vers een rij */
.par{font-size:1.08em;line-height:1.7}
.par .vr{position:relative;scroll-margin-top:6em;border-radius:6px}
.par .vn{color:var(--accent);font-weight:700;font-family:system-ui,-apple-system,"Segoe UI",sans-serif;
 user-select:none}
.par .c[lang=grc]{font-size:1.03em}
.par .c.leeg::before{content:"—";color:var(--line)}
.par .pb,.par .lb{display:none}
.par[data-t=g] .pb.pg,.par[data-t=e] .pb.pg,.par[data-t=n] .pb.pn,.par.one[data-t=n] .lb.pn{display:block}
.par .c .pb.pn{display:none}.par.one .c.n .pb.pn{display:block;height:.9em}
.par .ins{display:inline-block;width:1.6em}
.pl-eenv{text-align:center;font-family:system-ui,-apple-system,"Segoe UI",sans-serif;font-size:.85em;color:var(--mute);margin:.2em 0 1em}
.pl-eenv .lzbtn{display:inline-block;text-decoration:none;margin:0 .4em .3em 0}
.lz .pl-verv{text-align:center;color:var(--accent);font-size:1.3em;margin:1.2em 0 .4em;font-weight:600}
.pldeel h2{font-size:1.3em;margin:1.8em 0 .6em;color:var(--accent);text-align:center}
.pldeel h2 a{color:inherit;text-decoration:none}.pldeel h2 small{font-size:.6em;color:var(--mute);font-weight:400}
.pldeel h2,.pldeel h3{font-size:1.3em;margin:1.4em 0 .5em;color:var(--accent);text-align:center;font-weight:600}
.pldeel h2 a,.pldeel h3 a{color:inherit;text-decoration:none}.pldeel h2 .pl-en,.pldeel h3 .pl-en{font-weight:400;font-size:.55em;vertical-align:.25em}
.pl-dag{text-align:center;color:var(--mute);margin:-.4em 0 1em;font-size:.95em}
.pl-wissel{display:flex;justify-content:center;margin:0 0 1em;font-family:system-ui,-apple-system,"Segoe UI",sans-serif;font-size:.92em}
.pl-wissel a{color:var(--accent);text-decoration:none;border:1px solid var(--accent);padding:.4em 1.3em}
.pl-wissel a:first-child{border-radius:999px 0 0 999px;border-right:0}.pl-wissel a:last-child{border-radius:0 999px 999px 0}
.pl-wissel a.on{background:var(--accent);color:var(--paper)}
.pl-inh{display:flex;flex-wrap:wrap;justify-content:center;gap:.4em;margin:0 0 1em;font-family:system-ui,-apple-system,"Segoe UI",sans-serif;font-size:.84em}
.pl-inh a{color:var(--accent);text-decoration:none;background:rgba(var(--accent-rgb),.06);border-radius:999px;padding:.35em .85em}
.pl-soort{text-align:center;text-transform:uppercase;letter-spacing:.1em;font-family:system-ui,-apple-system,"Segoe UI",sans-serif;font-size:.78em;color:var(--mute);
 border-top:1px solid var(--line);margin:3em 0 0;padding-top:1.4em}
.pl-soort,.pldeel{scroll-margin-top:3.5em}
.par.one[data-t=n] .vr.ni::before{content:"";display:inline-block;width:1.6em}
/* één tekst: doorlopend als gewone tekst, alinea's uit het Grieks */
.par.one .vr,.par.one .c{display:inline}
.par.one .pb{height:.9em}
.par.one .vn{font-size:.58em;vertical-align:super;line-height:0;margin:0 .2em 0 .15em}
.par.one .c.leeg{display:none}
/* twee teksten: per vers naast elkaar */
.par.two .vr{display:flex;flex-direction:column;gap:.15em;padding:.15em 0 .15em 2em;margin:0 0 .6em}
.par.two .c.tweede{color:var(--mute)}
.par.two .vn{position:absolute;left:0;top:.45em;font-size:.62em}
.par.two .pb{height:.6em}
.par .c[hidden]{display:none!important}
.par .fn{color:var(--accent);cursor:pointer;font-size:.7em;padding:0 .15em}
.par .fnt{font-size:.85em;color:var(--mute);font-style:italic}
/* vertaalnoot (Marco 27 dec.): rustig grijs rondje achter het vers, opent de verdediging van een vertaalkeuze */
.par .vnb{appearance:none;border:0;background:none;padding:.35em .4em;margin:-.35em 0 -.35em .05em;cursor:pointer;font-size:.8em;line-height:1;vertical-align:.12em}
.par .vnb::before{content:"";display:block;width:.42em;height:.42em;border:1.5px solid var(--mute);border-radius:50%;opacity:.75}
.par .vnb:hover::before,.par .vnb[aria-expanded=true]::before{border-color:var(--accent);background:var(--accent);opacity:1}
.par .vnt{display:block;margin:.5em 0 .9em;padding:.1em 0 .1em .9em;border-left:2px solid var(--line);color:var(--mute);font-size:.85em;line-height:1.5}
.par .vnt[hidden]{display:none}
.par .vnt b{display:block;font-weight:600}
.par .vnt span{display:block;margin:.3em 0 0}
.par .zing{display:block;font-size:.85em;margin:.2em 0}
.par .zing a{color:var(--accent)}
.par .c.lit{background:rgba(var(--accent-rgb),.11);border-radius:5px;box-shadow:0 0 0 .2em rgba(var(--accent-rgb),.11)}
.lzbar .instel-in label.snel{margin:-.45em 0 0 .8em;font-size:.82em}
#lzT1,#lzT2{max-width:8.5em}
.lzpar{display:inline-flex;align-items:center;gap:.3em;color:var(--accent);cursor:pointer;user-select:none}
.lzpar input{accent-color:var(--accent)}
#lzT2[hidden]{display:none}
.plz+.lzbar{margin-top:2.6em}              /* leespagina's: de taalbalk staat tussen de gezangen en de lezingen */
@media (max-width:700px){
 .par{font-size:.95em;line-height:1.55}
 .par.two .vr{column-gap:1em;padding-left:1.35em}
 .lzbar{font-size:.85em}
}
.sitenav.hoofd a{font-size:1.02em;padding:.38em 1.4em}
.sitenav.hoofd a.on{background:var(--accent);color:var(--paper)}
/* Nederlandse site: wat (nog) niet vertaald is, grijs (Marco 15 dec.) */
.book.zonder summary .t{color:var(--mute);opacity:.75}
.cell.zonder{color:var(--mute);opacity:.55;border-style:dashed}
#boeken.alleen .cell.zonder{display:none}
.book .nlcnt{font-size:.78em;color:var(--accent);margin-left:.6em;white-space:nowrap}
.filter{display:flex;flex-wrap:wrap;gap:.6em 1.2em;align-items:center;justify-content:center}
.alleen-knop{font-size:.9em;color:var(--mute);display:inline-flex;gap:.4em;align-items:center;cursor:pointer}
.alleen-knop input{accent-color:var(--accent);width:auto!important;margin:0;padding:0;flex:none}
.filter input[type=search]{flex:1 1 16em}
.par.one .vr:has(> .c.leeg:not([hidden])){display:none}
.lz .naar{text-align:center;margin:-.6em 0 1.2em;font-size:.9em}
/* jaarplan (Marco 16 dec.): blok 'Vandaag' op de index, balk bovenaan een hoofdstuk */
.vandaag{margin:1.2em 0 1.6em;padding:1em 1.1em 1.1em;border:1px solid rgba(var(--accent-rgb),.35);border-radius:14px;
 background:rgba(var(--accent-rgb),.05)}
.vandaag:empty{display:none}
.pl-kop{display:flex;align-items:center;justify-content:space-between;gap:.6em}
.pl-kop h2{margin:0;border:0;padding:0;text-align:center;font-size:1.3em;text-transform:none;letter-spacing:0}
.pl-kop h2 small{display:block;font-size:.62em;color:var(--mute);font-weight:400;letter-spacing:.02em}
.pl-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,15em),1fr));gap:.8em 1.4em;margin:.8em 0 .4em}
.pl-deel h3{margin:0 0 .3em;color:var(--accent);font-size:1.08em}
.pl-deel h3 small{color:var(--mute);font-weight:400;font-size:.78em;margin-left:.3em}
.pl-deel p{margin:.2em 0}
.pl-deel .lzbtn{display:inline-block;margin-top:.55em;text-decoration:none}
.vandaag a{color:var(--accent)}
.vandaag a.lzbtn.play,.planbar a.lzbtn.play{color:var(--paper)}
.pl-k{color:var(--mute);font-size:.85em;margin-right:.2em}
.pl-en{font-size:.72em;color:var(--mute);border:1px solid var(--line);border-radius:999px;padding:0 .45em;vertical-align:.1em}
.pl-voet{text-align:center;margin:.7em 0 .2em}
.pl-voet .lzbtn{text-decoration:none;display:inline-block}
.pl-intro{color:var(--mute);font-size:.8em;text-align:center;margin:.6em 0 0}
.planbar{border:1px solid rgba(var(--accent-rgb),.35);border-radius:12px;padding:.55em .9em;margin:0 0 1em;font-size:.9em;
 background:rgba(var(--accent-rgb),.05);text-align:center}
.planbar p{margin:.15em 0}
.planbar a{color:var(--accent)}
.planbar .lzbtn{text-decoration:none;display:inline-block;padding:.1em .7em}
.planbar .pl-hint{color:var(--mute);font-size:.85em}
.planbar .pl-hint.klaar{color:var(--accent);font-weight:600}
.planbar a.pl-zing.klaar{background:var(--accent);color:var(--paper);border-radius:999px;padding:.2em .8em;text-decoration:none}
.lz .naar a{color:var(--accent)}
/* heel boek (Marco 1 jan. 2027) */
.heelknop{display:flex;flex-wrap:wrap;justify-content:center;gap:.5em;margin:.7em 0;font-family:system-ui,-apple-system,"Segoe UI",sans-serif;font-size:.9em}
.heelknop a.lzbtn{text-decoration:none;color:var(--accent)}
.book .heelknop{justify-content:flex-start;padding:0 .95em}
.laden{text-align:center;color:var(--mute)}
.par.one[data-t=n] .pb.pg.vul,.par.one .pb.wis{display:block;height:.9em}
"""

GEAR = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M19.4 13a7.7 7.7 0 0 0 0-2l2.1-1.6-2-3.5-2.5 1a7.6 7.6 0 0 '
        '0-1.7-1L15 3.3h-4l-.4 2.6a7.6 7.6 0 0 0-1.7 1l-2.5-1-2 3.5L6.6 11a7.7 7.7 0 0 0 0 2l-2.1 1.6 2 3.5 2.5-1a7.6 7.6 0 '
        '0 0 1.7 1l.4 2.6h4l.4-2.6a7.6 7.6 0 0 0 1.7-1l2.5 1 2-3.5zM13 15.5a3.5 3.5 0 1 1 0-7 3.5 3.5 0 0 1 0 7z" '
        'transform="translate(-1 0)"/></svg>')
PLAY = '<svg viewBox="0 0 10 10" aria-hidden="true"><path d="M2 1l7 4-7 4z"/></svg>'

# de bediening; teksten via data-i -> lezer.js (Nederlands / Engels)
BAR = f"""<div class="lzbar" id="lzbar">
<div class="lzg lztaal"><select id="lzT1" aria-label="Taal van de tekst" data-i-aria="textlang"></select>
<label class="lzpar"><input type="checkbox" id="lzPar"> <span data-i="parallel">Parallel</span></label>
<button type="button" class="lzbtn swap" id="lzSwap" title="Volgorde omwisselen" data-i-title="swap">⇄</button><select id="lzT2" aria-label="Taal van de parallelle tekst" data-i-aria="partlang"></select></div>
<div class="lzg"><details class="instel"><summary aria-label="Instellingen" title="Instellingen" data-i-title="settings" data-i-aria="settings">{GEAR}</summary><div class="instel-in">
<label class="chk"><input type="checkbox" id="lzCw"> <span data-i="cw">Griekse woorden linken naar de concordantie</span></label>
<label class="chk"><input type="checkbox" id="lzParse"> <span data-i="parse">Parse tonen bij Griekse woorden (aanwijzen of aantikken)</span></label>
</div></details></div>
</div>"""



# Blok "Vandaag" (jaarplan) in de Voorleesbijbel. Marco 18 dec.: even uit; 19 dec.: weer aan, op beide sites, met per
# dag één eenvoudige pagina met alle teksten (plan/), om voor te laten lezen met een app zoals ElevenReader.
JAARPLAN_AAN = True
# Overzichten van de roosters (Marco 29 dec.; LIVE in tools/jaarplan.py is sinds 30 dec. het gewone rooster), nergens gelinkt behalve onderling: map (sleutel van ROOSTERS in tools/jaarplan.py) -> titel en uitleg (NL, EN)
TESTVERSIES = {
    'rooster-chronologisch': {
        'nl': ('Chronologisch leesrooster (testversie)', 'De ochtend loopt van Enoch tot en met 4 Koninkrijken; de avond begint met de Aanvullingen, als context bij '
               'de profeten, en loopt door tot en met Makkabeeën.'),
        'en': ('Chronological reading plan (test version)', 'The morning runs from Enoch to 4 Kingdoms; the evening begins with Supplements, as context for the '
               'prophets, and runs on to Maccabees.')},
    'rooster-geschiedenis-profeten': {
        'nl': ('Leesrooster geschiedenis en profeten', '’s Ochtends de geschiedenis, van Genesis tot en met Makkabeeën; ’s avonds de profeten en de '
               'wijsheid. Beide in tijdsvolgorde, met Enoch achteraan. De brieven staan in de ochtend, de evangeliën en Handelingen in de avond.'),
        'en': ('Reading plan: history and prophets', 'History in the morning, from Genesis to Maccabees; the prophets and wisdom in the evening. '
               'Both in chronological order, with Enoch at the end. The epistles are in the morning, the gospels and Acts in the evening.')},
}

def lees(path, lemmas=None):
    """bronnen/grieks|engels/<deel>/<slug>.txt -> (titel, {hoofdstuk: [(vers, tekst, lemma's, nieuwe alinea)]})
    lemmas = bronnen/grieks/lemma/<slug>.txt (één regel per versregel) in plaats van de lemma's in het bestand zelf."""
    extra = iter(open(lemmas, encoding='utf-8').read().splitlines()) if lemmas else None
    lines = open(path, encoding='utf-8').read().splitlines()
    titel = lines[0][2:] if lines and lines[0].startswith('# ') else ''
    chs = {}
    para = True
    for line in lines[1:]:
        if line == '¶':
            para = True
            continue
        p = line.split('\t')
        c, v = p[0].split(':', 1)
        lm = p[2].split() if len(p) > 2 else None
        if extra:
            ref, lm = next(extra).split('\t')
            lm = lm.split()
            if ref != p[0] or len(lm) != len(p[1].split()):
                raise SystemExit(f'{lemmas} past niet bij {path} ({p[0]}): draai tools/concordantie_lemmas.py (en parse_bron.py) opnieuw')
        rij = chs.setdefault(c, [])
        eerder = next((k for k, x in enumerate(rij) if x[0] == v), None)
        if eerder is not None:
            # hetzelfde versnummer twee keer (in de bron over een alinea heen gesplitst): samenvoegen; een kort
            # opschrift als 'Ἀλληλούϊα.' vóór vers 1 (psalm 118) wordt een kop (vers 0)
            ov, ot, ol, op = rij[eerder]
            if v == '1' and eerder == 0 and len(ot) < 40:
                rij[0] = ('0', ot, ol, op)
            else:
                rij[eerder] = (ov, ot + ' ' + p[1], (ol or []) + (lm or []) if ol is not None else None, op)
                para = False
                continue
        rij.append((v, p[1], lm, para))
        para = False
    return titel, chs


def nederlands(odes=None):
    """De eigen vertaling per hoofdstuk: {(slug, hoofdstuk): {'v': {vers: html}, 'zing': [(href, label)]}}.
    Een opschrift vóór het eerste vers (psalmen) hoort bij vers 1 als het eerste vers 2 is (zoals Brenton
    het telt), anders bij een kop (vers 0)."""
    if odes is None:
        import build
        odes = [(os.path.join(build.SRC, slug + '.txt'), slug, name) for _, name, slug in build.ODES]
    out = {}
    for ch in bijbel.load_chapters(os.path.join(HERE, 'bronnen', 'bijbel'), odes):
        verzen, zing = {}, []
        # Marco 19 dec.: de alinea's en regels van zijn vertaling bewaren. Begint een alinea of regel bij een versnummer,
        # dan staat dat in alinea/regel/inspring (per vers); midden in een vers komt er een <span class="pb pn"> of <br>.
        alinea, regel, inspring = set(), set(), set()
        for part in ch['parts']:
            if part['sung']:
                h, lab = part['sung']
                zing.append((h, lab))
            cur = None                       # een alinea loopt door tot het volgende versnummer
            for para in part['paras']:
                for k, (ind, t) in enumerate(para):
                    stukken = re.split(r'\[(\d+)\]\s*', t)
                    voor = stukken[0].strip()
                    if voor:
                        if cur is None and verzen and (part['first'] or 0) > int(list(verzen)[-1]) + 1:
                            cur = str(part['first'] - 1)     # inleiding van een later stuk na een gat: het vers ervoor (Lucas 1:67)
                            alinea.add(cur)
                        if cur is None:          # anders achter het vorige vers
                            cur = list(verzen)[-1] if verzen else ('1' if part['first'] == 2 else '0')
                        if verzen.get(cur):
                            sep = '<span class="pb pn"></span>' if k == 0 else '<br>' + ('<span class="ins"></span>' if ind else '')
                        else:
                            sep = ''
                        verzen[cur] = verzen.get(cur, '') + sep + inline_nl(voor)
                    for j, (v, tv) in enumerate(zip(stukken[1::2], stukken[2::2])):
                        if j == 0 and not voor:
                            (alinea if k == 0 else regel).add(v)
                            if ind:
                                inspring.add(v)
                        cur = v
                        verzen[cur] = verzen.get(cur, '') + (' ' if verzen.get(cur) else '') + inline_nl(tv.strip())
        out[(ch['book'][1], ch['num'])] = {'v': verzen, 'zing': zing, 'a': alinea, 'l': regel, 'i': inspring}
    return out


def vertaalnoten():
    """tekst/vertaalnoten/<slug>.md (Marco 27 dec. 2026) -> {(slug, hoofdstuk): {vers: html}}. Geen voetnoot maar een
    verdediging van een keuze: '## 4:3 | woorden uit het vers', daaronder de tekst (lege regel = alinea, *cursief*)."""
    uit = {}
    for f in sorted(glob.glob(os.path.join(HERE, 'tekst', 'vertaalnoten', '*.md'))):
        slug = os.path.basename(f)[:-3]
        for stuk in re.split(r'^##\s+', open(f, encoding='utf-8').read(), flags=re.M)[1:]:
            kop, _, tekst = stuk.partition('\n')
            m = re.fullmatch(r'(\d+):(\d+)\s*(?:\|\s*(.*?))?\s*', kop)
            if not m or not tekst.strip():
                raise SystemExit(f"{os.path.relpath(f, HERE)}: een vertaalnoot is '## 4:3 | woorden' met tekst eronder (nu: '## {kop}')")
            over = f' bij “{html.escape(m.group(3), quote=False)}”' if m.group(3) else ''
            alineas = [bijbel.inline(' '.join(a.split()), []) for a in re.split(r'\n\s*\n', tekst.strip())]
            verzen = uit.setdefault((slug, int(m.group(1))), {})
            verzen[m.group(2)] = verzen.get(m.group(2), '') + (
                f'<button type="button" class="vnb" aria-expanded="false" title="Vertaalnoot" aria-label="Vertaalnoot{over}"></button>'
                f'<span class="vnt" hidden><b>Vertaalnoot{over}</b>' + ''.join(f'<span>{a}</span>' for a in alineas) + '</span>')
    return uit


def inline_nl(t):
    """Opmaak van de eigen vertaling (bijbel.inline), met voetnoten als klikbaar sterretje."""
    notes = []
    s = bijbel.inline(t, notes)

    def fn(m):
        k = int(m.group(1)) - 1
        kind, txt = notes[k]
        return f'<sup class="fn" tabindex="0" role="button" aria-label="voetnoot">*</sup><span class="fnt" hidden> ({txt})</span>'
    return re.sub(r'<sup class="fn" id="fnr(\d+)"><a href="#fn\d+">\d+</a></sup>', fn, s)


def page(title, body, wide=False, lang='nl', base='', knop='', onder=''):
    # onder: bron- en licentieregels, altijd onderaan de pagina (Marco 19 dec.)
    return f"""<!DOCTYPE html>
<html lang="{lang}" data-site="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{html.escape(title)}</title>
{pp.THEMA_HEAD}
<link rel="stylesheet" href="{base}lezer.css">
</head>
<body>
{knop}
<div class="wrap lz{' wide' if wide else ''}">
{body}
{pp.PNAV_JS}
{onder}
{pp.site_footer(taal=lang)}
</div>
<script src="{base}lezer.js"></script>
</body>
</html>
"""


def versvolgorde(grieks, en, nlv):
    """[(vers, nieuwe Griekse alinea)]: de Griekse volgorde, met verzen die alleen in het Engels of Nederlands staan op hun plaats ertussen."""
    orde = [(v, para) for v, _, _, para in grieks]
    gezien = {v for v, _ in orde}
    for extra in (list(en), list(nlv)):
        for k, v in enumerate(extra):
            if v in gezien:
                continue
            vorige = extra[k - 1] if k else None
            pos = next((j + 1 for j, (w, _) in enumerate(orde) if w == vorige), None)
            if pos is None:                  # geen voorganger: vóór het eerstvolgende vers dat er al staat
                na = next((w for w in extra[k + 1:] if w in gezien), None)
                pos = next((j for j, (w, _) in enumerate(orde) if w == na), 0 if v == '0' else len(orde))
            orde.insert(pos, (v, False))
            gezien.add(v)
    return orde


def build(out_dir, odes=None, site='nl', en_dir=None, brenton=()):
    """site='nl': docs/lezer/ (de Voorleesbijbel, met lezer.css/js en de audio); site='en': docs/en/bible/, die de
    bestanden van docs/lezer/ gebruikt. en_dir = de Engelse map (voor de taalschakelaar, vanuit de Nederlandse)."""
    src = os.path.join(HERE, 'bronnen', 'grieks')
    if not os.path.isdir(src):
        return
    os.makedirs(out_dir, exist_ok=True)
    nl_site = site == 'nl'
    lz_dir = out_dir if nl_site else os.path.join(os.path.dirname(os.path.dirname(out_dir)), 'lezer')
    base = '' if nl_site else os.path.relpath(lz_dir, out_dir).replace(os.sep, '/') + '/'
    ander = os.path.relpath(en_dir if nl_site else lz_dir, out_dir).replace(os.sep, '/') + '/' if (en_dir or not nl_site) else None
    root = os.path.relpath(os.path.dirname(lz_dir), out_dir).replace(os.sep, '/') + '/'   # docs/
    brenton = set(brenton)
    knop = (lambda name: pp.taal_knop(name, ander + name, 'nl')) if nl_site else (lambda name: pp.taal_knop(ander + name, name, 'en'))
    if not ander:
        knop = lambda name: ''
    if nl_site:
        open(os.path.join(out_dir, 'lezer.css'), 'w', encoding='utf-8').write(bijbel.CSS + CSS + pp.THEMA_CSS)
        open(os.path.join(out_dir, 'lezer.js'), 'w', encoding='utf-8').write(
            open(os.path.join(HERE, 'tools', 'lezer.js'), encoding='utf-8').read())
        open(os.path.join(out_dir, 'vandaag.js'), 'w', encoding='utf-8').write(
            open(os.path.join(HERE, 'tools', 'vandaag.js'), encoding='utf-8').read())
    nl = nederlands(odes)
    noten = vertaalnoten()
    for (s, h), vs in noten.items():
        for v in vs:
            if v not in nl.get((s, h), {'v': {}})['v']:
                raise SystemExit(f'tekst/vertaalnoten/{s}.md: {h}:{v} heeft (nog) geen vertaling')
    # Marco 19 dec.: geen voorleesfunctie meer op de site (hij gebruikt een app zoals ElevenReader)
    audio, stem = {k: set() for k in KOL}, {k: '' for k in KOL}
    boeken = []           # (deel, naam, slug, griekse titel, [hoofdstukken], chs, engelse titel, engelse chs)
    for deel, lijst in (('lxx', LXX), ('nt', NT)):
        for naam, slug in lijst:
            f = os.path.join(src, deel, slug + '.txt')
            if not os.path.exists(f):
                continue
            titel, chs = lees(f)
            fe = os.path.join(HERE, 'bronnen', 'engels', deel, slug + '.txt')
            etitel, echs = lees(fe) if os.path.exists(fe) else (EN_LXX.get(slug, naam), {})
            etitel = NAAM[slug][1] if slug in NAAM else NAAM_EN_NT.get(slug, etitel)
            boeken.append((deel, naam, slug, titel, list(chs), chs, etitel, echs))
    plandata = jaarplan_json(lz_dir, boeken, nl, root_dir=os.path.dirname(lz_dir))
    if JAARPLAN_AAN:
        leesplan(out_dir, site, plandata, boeken, nl, root)
        for test in TESTVERSIES:
            leesplan(out_dir, site, jaarplan_json(lz_dir, boeken, nl, root_dir=os.path.dirname(lz_dir), test=test), boeken, nl, root, test=test)
    heel = hele_boeken(out_dir, site, boeken, nl, base, ander)
    HT, PT = HEEL_T[site], PLAN_T[site]
    seq = [(b, c) for b in boeken for c in b[4]]
    href = lambda b, c: f'{b[2]}-{c}.html'
    label = lambda b, c: b[1] if len(b[4]) == 1 else f'{b[1]} {c}'
    label_en = lambda b, c: b[6] if len(b[4]) == 1 else f'{b[6]} {c}'
    n_nl = 0
    written = set(heel)
    for i, (b, c) in enumerate(seq):
        deel, naam, slug, titel, hfst, chs, etitel, echs = b
        en = {v: t for v, t, _, _ in echs.get(c, [])}
        nlh = nl.get((slug, int(c)) if c.isdigit() else None)
        nlv = nlh['v'] if nlh else {}
        n_nl += bool(nlh)
        orde = versvolgorde(chs[c], en, nlv)
        gr = {v: t for v, t, _, _ in chs[c]}
        rijen = []
        for v, para in orde:
            cel_g = ''
            if v in gr:
                cel_g = html.escape(' '.join(gr[v].split()))
            cel_e = (inline_nl(en[v]) if slug in OPMAAK_EN else html.escape(en[v])) if v in en else ''
            cel_n = nlv.get(v, '') + (noten.get((slug, int(c)), {}).get(v, '') if nlh else '')
            vn = '' if v == '0' else f'<span class="vn">{html.escape(v)}</span>'
            cel = lambda k, t, lang: (f'<div class="c {k}{"" if t else " leeg"}" lang="{lang}">{t}</div>')
            # alinea's (Marco 19 dec.): pg = Grieks/Engels (Brenton, Nestle 1904), pn = de eigen vertaling; lezer.js zet
            # data-t op het artikel, de CSS toont alleen de indeling van de eerste tekst
            if rijen:
                if para:
                    rijen.append('<span class="pb pg"></span>')
                if nlh and v in nlh['a']:
                    rijen.append('<span class="pb pn"></span>')
                elif nlh and v in nlh['l']:
                    rijen.append('<span class="lb pn"></span>')
            ins = ' ni' if nlh and v in nlh['i'] else ''
            rijen.append(f'<div class="vr{ins}" id="v{html.escape(v)}" data-v="{html.escape(v)}">{vn}'
                         + cel('g', cel_g, 'grc') + cel('e', cel_e, 'en') + cel('n', cel_n, 'nl') + '</div>')
        prev = seq[i - 1] if i > 0 else None
        nxt = seq[i + 1] if i + 1 < len(seq) else None

        def nav(cls=''):
            p = (f'<a class="prev" href="{href(*prev)}" title="{html.escape(label(*prev))}" data-en="{html.escape(label_en(*prev))}" '
                 f'aria-label="Vorige: {html.escape(label(*prev))}">‹</a>') if prev else '<span class="prev"></span>'
            n = (f'<a class="next" href="{href(*nxt)}" title="{html.escape(label(*nxt))}" data-en="{html.escape(label_en(*nxt))}" '
                 f'aria-label="Volgende: {html.escape(label(*nxt))}">›</a>') if nxt else '<span class="next"></span>'
            return (f'<nav class="pnav {cls}">{p}<a class="home" href="index.html#{slug}">{"Septuaginta Bijbel" if nl_site else "Septuagint Bible"}</a>'
                    f'{n}</nav>')
        strip = ''
        if len(hfst) > 1:
            strip = '<nav class="strip">' + ''.join(
                f'<span class="cell cur">{x}</span>' if x == c else
                f'<a class="cell{" zonder" if nl_site and (slug, int(x) if x.isdigit() else x) not in nl else ""}" href="{href(b, x)}">{x}</a>'
                for x in hfst) + '</nav>'
        have = 'g' + (' e' if en else '') + (' n' if nlh else '')
        name = href(b, c)
        stem_nl = f'{slug}-{c}'
        au = ' '.join(k for k in KOL if stem_nl in audio[k])
        cred = ' '.join(f'data-cred-{k}="{html.escape(stem[k])}"' for k in KOL if stem[k])
        naar = ''
        ps = slug == 'psalmen' and c.isdigit() and int(c) in brenton
        if nl_site and nlh and nlh['zing']:
            links = [f'<a href="{html.escape(root + h[3:] if h.startswith("../") else h)}">{"Zing mee" + (": " + html.escape(lab) if lab else "")}</a>'
                     for h, lab in nlh['zing']]
            naar = '<p class="naar nl-only">' + ' · '.join(links) + '</p>'
        elif not nl_site and ps:
            naar = f'<p class="naar"><a href="{root}en/psalms/psalm{c}.html">Sing along</a></p>'
        bd = 'overig' if slug == 'enoch' else deel       # Enoch: eigen bron (OCP), geen Brenton
        bron = (f'<p class="bron"><span data-en="{html.escape(BRON_EN[bd])}">{BRON[bd]} {EN_BRON[bd]}</span>'
                + (f'<span data-en="{html.escape(PARSE_EN)}">{PARSE_NL}</span>' if deel == 'lxx' else '')
                + ((f'<span data-en="{html.escape(AI_BRON_EN)}">{AI_BRON}</span>' if slug in AI_BOEKEN else
                    f'<span data-en="{html.escape(NL_BRON_EN)}">{NL_BRON}</span>') if nlh else '')
                + (f'<span data-en="Read aloud: {html.escape(" · ".join(stem[k] for k in KOL if k in au.split()))}">'
                   f'Voorgelezen: {html.escape(" · ".join(stem[k] for k in KOL if k in au.split()))}</span>' if au else '')
                + '</p>')
        body = (nav() + f'<h1 class="ch" data-en="{html.escape(label_en(b, c))}">{html.escape(label(b, c))}</h1>'
                + f'<p class="gtitel">{html.escape(titel)}</p>'
                + (f'<p class="ai-let"><b data-en="AI translation.">AI-vertaling.</b> <span data-en="{html.escape(AI_LET_EN)}">{html.escape(AI_LET)}</span></p>' if slug in AI_BOEKEN and (nlh or en) else '')
                + naar + strip
                + '<p class="heelknop"><a class="lzbtn" href="' + (heel_adres(slug, site) + f'">{HT["knop"]}' if len(hfst) > 1 else
                                                                  heel_adres(slug, site, 'e') + f'">{PT["eenvoudig"]}') + '</a></p>'
                + BAR
                + f'<article class="par one" data-have="{have}" data-page="{stem_nl}" data-audio="{au}" data-base="{base}" {cred}>'
                + ''.join(rijen) + '</article>'
                + nav('bottom'))
        written.add(name)
        doc = (page(f'{label(b, c)} — Bijbel', body, base=base, knop=knop(name), onder=bron) if nl_site else
               page(f'{label_en(b, c)} — Bible', body, lang='en', base=base, knop=knop(name), onder=bron))
        path = os.path.join(out_dir, name)
        if not os.path.exists(path) or open(path, encoding='utf-8').read() != doc:
            open(path, 'w', encoding='utf-8').write(doc)
    # index (Marco 15 dec.): Nederlandse site: boeken en hoofdstukken zonder Nederlandse vertaling grijs, en een
    # schakelaar "alleen vertaalde hoofdstukken" (standaard aan, bg_vb_alleen)
    nl_ch = {(sl, str(h)) for (sl, h) in nl}
    secties = []
    for deel, kop, kop_en in (('lxx', 'Septuaginta', 'Septuagint'), ('nt', 'Nieuwe Testament', 'New Testament')):
        items = []
        for b in boeken:
            if b[0] != deel:
                continue
            met = [x for x in b[4] if (b[2], x) in nl_ch]
            zonder = lambda x: nl_site and (b[2], x) not in nl_ch
            cells = ''.join(f'<a class="cell{" zonder" if zonder(x) else ""}" href="{href(b, x)}">{x}</a>' for x in b[4])
            bcls = 'book' + (' zonder' if nl_site and not met else '')
            n_tekst = (f'<span class="nlcnt">{len(met)} van {len(b[4])} vertaald</span>' if nl_site and met
                       and len(b[4]) > 1 and b[2] not in AI_BOEKEN else '')
            items.append(f'<details class="{bcls}" id="{b[2]}" data-name="{html.escape(bijbel.zoeknaam(b[1]) + " | " + bijbel.zoeknaam(b[6]) + " | " + bijbel.zoeknaam(OUDE_NAAM.get(b[2], b[1])) + ' | ' + bijbel.zoeknaam(b[1]).replace('j', 'i'))}">'
                         f'<summary><span class="t" data-en="{html.escape(b[6])}">{html.escape(b[1])}</span>'
                         + (f'<span class="ai" title="AI-vertaling (voorlopig)" data-en="AI translation">AI-vertaling</span>'
                            if b[2] in AI_BOEKEN else '') + f'{n_tekst}'
                         f'<span class="cnt">{html.escape(b[3])}</span></summary>'
                         '<p class="heelknop">' + (f'<a class="lzbtn" href="{heel_adres(b[2], site)}">{HT["knop"]}</a>' if len(b[4]) > 1 else '')
                         + f'<a class="lzbtn" href="{heel_adres(b[2], site, "e")}">{PT["eenvoudig"]}</a></p>'
                         f'<div class="grid">{cells}</div></details>')
        secties.append(f'<h2 data-en="{kop_en}">{kop}</h2>' + ''.join(items))
    # Marco 19 dec.: deze zin als kopregel
    uitleg_nl = 'Lees de Septuaginta Bijbel in het Nederlands, Grieks of Engels.'
    uitleg_en = 'Read the Septuagint Bible in English, Greek or Dutch.'
    alleen = ('<label class="alleen-knop"><input type="checkbox" id="alleenNl" checked> Alleen hoofdstukken met '
              'Nederlandse vertaling</label>' if nl_site else '')
    nav_site = (f'<a href="{root}index.html">Psalmboek</a><a href="index.html" class="on" aria-current="page">Bijbel</a>'
                if nl_site else
                f'<a href="{root}en/index.html">Psalter</a><a href="index.html" class="on" aria-current="page">Bible</a>')
    bronregel = (f'Septuaginta: {BRON["lxx"]} {EN_BRON["lxx"]} Nieuwe Testament: {BRON["nt"]} {EN_BRON["nt"]} Enoch: {BRON["overig"]} {PARSE_NL} {NL_BRON}'
                 if nl_site else f'Septuagint: {BRON_EN["lxx"]} New Testament: {BRON_EN["nt"]} Enoch: {BRON_EN["overig"]} {PARSE_EN} {NL_BRON_EN}')
    body = f"""<header class="site"><h1>{'Septuaginta Bijbel' if nl_site else 'Septuagint Bible'}</h1>
<nav class="sitenav hoofd">{nav_site}</nav></header>
<p class="uitleg">{uitleg_nl if nl_site else uitleg_en}</p>
{f'<div id="vandaag"></div><script src="{base}vandaag.js" data-root="{root}" data-site="{site}"></script>' if JAARPLAN_AAN else ''}
<div class="filter"><input id="q" type="search" placeholder="Zoek een boek…" aria-label="Zoek een boek" data-i-ph="findbook">{alleen}</div>
<div id="boeken">{''.join(secties)}</div>
<p class="empty" id="none" hidden>—</p>
<script>
(function(){{var q=document.getElementById('q'),none=document.getElementById('none'),al=document.getElementById('alleenNl'),bk=document.getElementById('boeken');
var h=location.hash.slice(1),d=h&&document.getElementById(h);if(d)d.open=true;
function filter(){{var v=q.value.trim().toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g,''),n=0,a=al&&al.checked;
bk.classList.toggle('alleen',!!a);
document.querySelectorAll('.book').forEach(function(b){{var hit=(!v||b.dataset.name.indexOf(v)>=0)&&!(a&&b.classList.contains('zonder'));
b.hidden=!hit;if(hit)n++;if((v||a)&&hit)b.open=true;}});
document.querySelectorAll('#boeken h2').forEach(function(h){{var e=h.nextElementSibling,any=false;
while(e&&e.classList.contains('book')){{if(!e.hidden)any=true;e=e.nextElementSibling;}}h.hidden=!any;}});
none.hidden=n>0;}}
if(al){{try{{al.checked=localStorage.getItem('bg_vb_alleen')!=='0';}}catch(e){{}}
al.addEventListener('change',function(){{try{{localStorage.setItem('bg_vb_alleen',al.checked?'1':'0');}}catch(e){{}}
if(!al.checked)document.querySelectorAll('.book').forEach(function(b){{b.open=false;}});filter();}});}}
q.addEventListener('input',filter);filter();}})();
</script>"""
    open(os.path.join(out_dir, 'index.html'), 'w', encoding='utf-8').write(
        page('Septuaginta Bijbel — Bijbel', body, base=base, knop=knop('index.html'), onder=f'<p class="bron">{bronregel}</p>') if nl_site else
        page('Septuagint Bible — Bible', body, lang='en', base=base, knop=knop('index.html'), onder=f'<p class="bron">{bronregel}</p>'))
    for f in glob.glob(os.path.join(out_dir, '*-*.html')):
        if os.path.basename(f) not in written:
            os.remove(f)
    print(f'gezet: {"lezer" if nl_site else "en/bible"} ({len(seq)} hoofdstukken, {n_nl} met eigen vertaling)')


def jaarplan_json(lz_dir, boeken, nl, root_dir, test=None):
    """docs/lezer/jaarplan.json voor het blok 'Vandaag' en het doorlopen van de lezingen (tools/jaarplan.py, lezer.js).
    Zang-links zijn relatief aan docs/; zonder Nederlandse zangpagina linkt de Nederlandse site naar de Engelse tekst met Nederlandse bediening (brenton/, Marco 19 dec.)."""
    import sys
    sys.path.insert(0, os.path.join(HERE, 'tools'))
    import jaarplan
    import cantica
    import brenton_psalmen
    dagen = jaarplan.plan(test)
    boek = {b[2]: [b[1], b[6], len(b[4])] for b in boeken}
    plaats_oud = {o[0]: o[8] for o in brenton_psalmen.ODEN}
    bestaat = lambda rel: os.path.exists(os.path.join(root_dir, rel))
    zang = {}

    def ps_key(p, a=None, b=None):
        k = f'ps{p}' + (f':{a}-{b}' if a else '')
        if k not in zang:
            vs = f':{a}–{b}' if a else ''
            nlv = nl.get(('psalmen', p), {}).get('v', {})
            nums = [int(v) for v in nlv if v.isdigit()]
            ned = bestaat(f'psalmen/psalm{p}.html') and nums and max(nums) >= (b or 0)
            zang[k] = {'nl': [f'Psalm {p}{vs}',
                              f'psalmen/psalm{p}.html' if ned else f'brenton/psalm{p}.html' if bestaat(f'brenton/psalm{p}.html')
                              else f'en/psalms/psalm{p}.html', 0 if ned else 1],      # Psalm 118 vanaf vers 17: alleen op de Engelse site
                       'en': [f'Psalm {p}{vs}', f'en/psalms/psalm{p}.html', 0]}
        return k

    def c_key(slug):
        if slug not in zang:
            if slug in cantica.BESTAAND:
                nlnaam, ennaam = cantica.BESTAAND[slug]
                pl = plaats_oud.get(slug, '')
                pl_nl = pl.replace('Philippians', 'Filippenzen').replace('Colossians', 'Kolossenzen')
                ned = bestaat(f'oden/{slug}.html')
                zang[slug] = {'nl': [f'{nlnaam} ({pl_nl})', f'oden/{slug}.html' if ned else f'brenton/{slug}.html', 0 if ned else 1],
                              'en': [f'{ennaam} ({pl})', f'en/psalms/{slug}.html', 0]}
            else:
                c = next(x for x in cantica.ALLE if x[0] == slug)
                ned = bestaat(f'oden/{slug}.html')      # canticle met eigen Nederlandse pagina (Onze Vader, 19 dec.)
                zang[slug] = {'nl': [f'{c[1]} ({cantica.plaats(c[3], cantica.NAMEN_NL)})',
                                     f'oden/{slug}.html' if ned else f'brenton/{slug}.html', 0 if ned else 1],
                              'en': [f'{c[2]} ({cantica.plaats(c[3], cantica.NAMEN_EN)})', f'en/psalms/{slug}.html', 0]}
        return slug
    uit = []
    for d in dagen:
        uit.append([{'z': [ps_key(*x[1:]) if x[0] == 'ps' else c_key(x[1]) for x in deel['z']],
                     'o': deel['o'], 'n': deel['n'], 'c': c_key(deel['c'])} for deel in d])      # [ochtend, avond]
    for p in {*jaarplan.WEEKPSALMEN, jaarplan.EERST[0]}:
        ps_key(p)
    data = {'boek': boek, 'zang': zang, 'maandag': jaarplan.MAANDAG, 'week': jaarplan.WEEKPSALMEN, 'eerst': jaarplan.EERST, 'dagen': uit}
    txt = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
    path = os.path.join(lz_dir, f'{test or "jaarplan"}.json')
    if not os.path.exists(path) or open(path, encoding='utf-8').read() != txt:
        open(path, 'w', encoding='utf-8').write(txt)
    return data


PLAN_T = {
    'nl': dict(titel='Bijbel in een jaar', dag='dag', delen=('Ochtend', 'Avond'), slugs=('ochtend', 'avond'), bestand='dag',
               rooster='Rooster', psalmen='Psalmen', odes='Odes', psodes='Psalmen en odes', ot='Oude Testament',
               nt='Nieuwe Testament', ode='Ode', terug='Bijbel', engels='Engels', grieks='met Grieks eronder',
               zonder='zonder Grieks', eenvoudig='Eenvoudige weergave', gewoon='Gewone weergave', e_bestand='eenvoudig',
               maanden='januari februari maart april mei juni juli augustus september oktober november december'.split(),
               hint='Zonder versnummers en opmaak: handig om voor te laten lezen met een app zoals ElevenReader.'),
    'en': dict(titel='Bible in a year', dag='day', delen=('Morning', 'Evening'), slugs=('morning', 'evening'), bestand='day',
               rooster='Plan', psalmen='Psalms', odes='Odes', psodes='Psalms and odes', ot='Old Testament',
               nt='New Testament', ode='Ode', terug='Bible', engels='English', grieks='with Greek below',
               zonder='without Greek', eenvoudig='Simple view', gewoon='Normal view', e_bestand='simple',
               maanden='January February March April May June July August September October November December'.split(),
               hint='Without verse numbers and layout: handy for a read-aloud app such as ElevenReader.'),
}


KAAL_CSS = (':root{color-scheme:light dark}body{font-family:Georgia,"Times New Roman",serif;max-width:40em;margin:0 auto;'
            'padding:1.2em 1.1em 3em;line-height:1.6;font-size:1.08em}h1{font-size:1.5em;margin:.2em 0 .1em}'
            'h2{font-size:1.25em;margin:1.8em 0 .3em}h3{font-size:1.08em;margin:1.3em 0 .4em}h3 small{font-weight:400;font-size:.8em}p{margin:0 0 .7em}'
            'p.gr{font-style:italic;opacity:.8;margin-bottom:.9em}nav{font-family:system-ui,sans-serif;font-size:.85em;margin:0 0 1em}'
            'nav a{margin-right:1em}a{color:#a33}@media(prefers-color-scheme:dark){a{color:#e08a7c}}')


def kaal_maker(site, boeken, nl):
    """-> (naam(slug, c), kaal_hoofdstuk(slug, c, grieks, vul, h)): de kale tekst van een hoofdstuk voor de eenvoudige weergaven (leesrooster, heel boek).
    vul = verzen die in een deels vertaald hoofdstuk nog geen Nederlands hebben, in het Engels (anders vallen ze weg)."""
    T = PLAN_T[site]
    info = {b[2]: b for b in boeken}
    nlsite = site == 'nl'
    esc = html.escape

    def schoon_en(slug, t):
        if slug in OPMAAK_EN:
            t = re.sub(r'\[\^[^\]]*\]', '', t).replace('*', '')
        return t.strip()

    def naam(slug, c):
        b = info[slug]
        return b[1 if nlsite else 6] + ('' if len(b[4]) == 1 else f' {c}')

    def plat_nl(h):            # de eigen vertaling met alinea's (\n\n) en regels (\n)
        h = h.replace('<span class="pb pn"></span>', '\n\n').replace('<br>', '\n')
        return '\n'.join(plat(x) for x in h.split('\n'))

    def kaal_hoofdstuk(slug, c, grieks, vul=False, h='h3'):
        b = info[slug]
        c = str(c)
        nlh = nl.get((slug, int(c))) if nlsite and c.isdigit() else None
        vers_taal = {}
        alinea = {v: x for v, _, _, x in b[5].get(c, [])}
        if nlh:
            tekst = []
            for v, t in nlh['v'].items():
                pre = '\n\n' if v in nlh['a'] else '\n' if v in nlh['l'] else ' '
                tekst.append((v, pre, plat_nl(t)))
            taal = 'nl'
            if vul:                      # heel boek: verzen zonder Nederlands in het Engels, op hun plaats
                en = {v: schoon_en(slug, t) for v, t, _, _ in b[7].get(c, [])}
                met, tekst, vorig = {v: (pre, t) for v, pre, t in tekst}, [], None
                for v, _ in versvolgorde(b[5].get(c, []), en, nlh['v']):
                    tl = 'nl' if met.get(v, ('', ''))[1] else 'en'
                    pre, t = met[v] if tl == 'nl' else ('\n\n' if alinea.get(v) else ' ', en.get(v, ''))
                    if t:
                        pre, vorig = ('\n\n' if vorig != tl else pre), tl
                        vers_taal[v] = tl
                    tekst.append((v, pre, t))
        else:
            tekst = [(v, '\n\n' if alinea.get(v) else ' ', schoon_en(slug, t)) for v, t, _, _ in b[7].get(c, [])]
            taal = 'en'
        gr = {v: t for v, t, _, _ in b[5].get(c, [])}
        kop = esc(naam(slug, c)) + (f' <small>({T["engels"]})</small>' if nlsite and taal == 'en' else '')
        out = [f'<{h}>{kop}</{h}>']
        if grieks:                       # per vers, met het Grieks eronder
            for v, _, t in tekst:
                if t:
                    out.append(f'<p lang="{vers_taal.get(v, taal)}">{esc(t.replace(chr(10), " ")).strip()}</p>')
                if v in gr:
                    out.append(f'<p lang="grc" class="gr">{esc(gr[v])}</p>')
        else:                            # doorlopend, in de alinea's en regels van de tekst
            alineas = []                 # [taal, tekst]
            for v, pre, t in tekst:
                if not t:
                    continue
                tl = vers_taal.get(v, taal)
                if alineas and alineas[-1][0] == tl:
                    alineas[-1][1] += pre + t
                else:
                    alineas.append([tl, t])
            for tl, doc in alineas:
                for al in re.split(r'\n\s*\n', doc.strip()):
                    regels = [esc(x.strip()) for x in al.split('\n') if x.strip()]
                    if regels:
                        out.append(f'<p lang="{tl}">' + '<br>\n'.join(regels) + '</p>')
        if not tekst and gr:            # geen vertaling (bv. 3 Makkabeeën in het Engels): het Grieks
            out += [f'<p lang="grc" class="gr">{esc(t)}</p>' for t in gr.values()]
        return '\n'.join(out)

    return naam, kaal_hoofdstuk


HEEL_T = {
    'nl': dict(suf='heel', knop='Heel het boek lezen', laden='De hoofdstukken worden geladen…', merk='Bijbel'),
    'en': dict(suf='whole', knop='Read the whole book', laden='Loading the chapters…', merk='Bible'),
}


def heel_adres(slug, site, suf=''):
    """suf: '' = gewone weergave, 'e' = eenvoudig, 'g' = eenvoudig met Grieks."""
    e = PLAN_T[site]['e_bestand']
    return f'{slug}-{HEEL_T[site]["suf"]}' + {'': '', 'e': f'-{e}', 'g': f'-{e}-gr'}[suf] + '.html'


def hele_boeken(out_dir, site, boeken, nl, base, ander_site):
    """Een heel boek op één pagina (Marco 1 jan. 2027). <slug>-heel.html (EN -whole) = de gewone weergave: lezer.js haalt de hoofdstukken uit de
    hoofdstukpagina's (`laadPlan`), zodat de site klein blijft; niet voor boeken met één hoofdstuk, dat is al een heel boek.
    <slug>-heel-eenvoudig.html (EN -whole-simple) en ...-gr.html = kale tekst in de pagina zelf, voor een voorleesapp, voor elk boek."""
    T, H, nlsite, esc = PLAN_T[site], HEEL_T[site], site == 'nl', html.escape
    _, kaal = kaal_maker(site, boeken, nl)
    geschreven = set()

    def schrijf(naam_, doc):
        path = os.path.join(out_dir, naam_)
        geschreven.add(naam_)
        if not os.path.exists(path) or open(path, encoding='utf-8').read() != doc:
            open(path, 'w', encoding='utf-8').write(doc)

    titel = lambda b: b[1 if nlsite else 6]
    gewoon = lambda b: heel_adres(b[2], site) if len(b[4]) > 1 else f'{b[2]}-{b[4][0]}.html'
    for i, b in enumerate(boeken):
        slug, hfst = b[2], b[4]
        prev, nxt = boeken[i - 1] if i else None, boeken[i + 1] if i + 1 < len(boeken) else None
        ai = f'<p>{esc(AI_LET if nlsite else AI_LET_EN)}</p>\n' if slug in AI_BOEKEN else ''
        for g in ('e', 'g'):
            links = ([f'<a href="{gewoon(b)}">{T["gewoon"]}</a>', f'<a href="{heel_adres(slug, site, "g" if g == "e" else "e")}">{T["grieks" if g == "e" else "zonder"]}</a>']
                     + ([f'<a href="{heel_adres(prev[2], site, g)}">‹ {esc(titel(prev))}</a>'] if prev else [])
                     + ([f'<a href="{heel_adres(nxt[2], site, g)}">{esc(titel(nxt))} ›</a>'] if nxt else []))
            schrijf(heel_adres(slug, site, g),
                    f'<!DOCTYPE html>\n<html lang="{site}">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1">\n'
                    f'<title>{esc(titel(b))}</title>\n<style>{KAAL_CSS}</style>\n</head>\n<body>\n<nav>{"".join(links)}</nav>\n<main>\n<h1>{esc(titel(b))}</h1>\n{ai}'
                    + '\n'.join(kaal(slug, c, g == 'g', True, 'h2') for c in hfst) + '\n</main>\n</body>\n</html>\n')
        if len(hfst) == 1:
            continue
        nav = lambda cls='': (f'<nav class="pnav {cls}">'
                              + (f'<a class="prev" href="{gewoon(prev)}" title="{esc(titel(prev))}" aria-label="{esc(titel(prev))}">‹</a>' if prev else '<span class="prev"></span>')
                              + f'<a class="home" href="index.html#{slug}">{"Septuaginta Bijbel" if nlsite else "Septuagint Bible"}</a>'
                              + (f'<a class="next" href="{gewoon(nxt)}" title="{esc(titel(nxt))}" aria-label="{esc(titel(nxt))}">›</a>' if nxt else '<span class="next"></span>') + '</nav>')
        chs = esc(json.dumps([[f'{slug}-{c}', f'{titel(b)} {c}'] for c in hfst], ensure_ascii=False))
        body = (nav() + f'<h1 class="ch">{esc(titel(b))}</h1><p class="gtitel">{esc(b[3])}</p>'
                + (f'<p class="ai-let"><b>{"AI-vertaling" if nlsite else "AI translation"}.</b> {esc(AI_LET if nlsite else AI_LET_EN)}</p>' if slug in AI_BOEKEN else '')
                + f'<p class="pl-eenv"><a class="lzbtn" href="{heel_adres(slug, site, "e")}">{T["eenvoudig"]}</a> <span>{T["hint"]}</span></p>'
                + '<nav class="strip">' + ''.join(f'<a class="cell" href="#{slug}-{c}">{c}</a>' for c in hfst) + '</nav>'
                + BAR + f'<div class="plandag heel" data-map="" data-chs="{chs}"><p class="laden" role="status">{H["laden"]}</p></div>' + nav('bottom'))
        bd = 'overig' if slug == 'enoch' else b[0]
        eigen = any(s == slug for s, _ in nl)
        bron = ('<p class="bron"><span>' + (f'{BRON[bd]} {EN_BRON[bd]}' if nlsite else BRON_EN[bd]) + '</span>'
                + (f'<span>{PARSE_NL if nlsite else PARSE_EN}</span>' if b[0] == 'lxx' else '')
                + (f'<span>{(AI_BRON if nlsite else AI_BRON_EN) if slug in AI_BOEKEN else (NL_BRON if nlsite else NL_BRON_EN)}</span>' if eigen else '') + '</p>')
        ad = heel_adres(slug, site)
        kn = ''
        if ander_site:
            a_ = ander_site + heel_adres(slug, 'en' if nlsite else 'nl')
            kn = pp.taal_knop(ad, a_, 'nl') if nlsite else pp.taal_knop(a_, ad, 'en')
        schrijf(ad, page(f'{titel(b)} — {H["merk"]}', body, lang=site, base=base, knop=kn, onder=bron))
    return geschreven                    # build() ruimt de rest op


def leesplan(out_dir, site, data, boeken, nl, root, test=None):
    """Bijbel in een jaar: per dag een leespagina voor de ochtend en een voor de avond, met alles achter elkaar, ook de tekst die
    gezongen wordt (Marco 29 dec.). Volgorde: psalmen of OT-odes, OT-lezing, NT-lezing, NT-ode; de psalm
    van de week staat alleen op het kaartje Vandaag (Marco 29 dec., 14:42 en 14:48).
    - plan/dag-<n>-ochtend.html en -avond.html (Engels day-<n>-morning, -evening): de gewone weergave. lezer.js haalt de hoofdstukken
      op uit de hoofdstukpagina's en de gezangen, met toon, notenbalk, noten en "Zing mee", uit de meezing-pagina's (zing.js, tools/zingmee.py);
      zo blijft de site klein;
    - ...-eenvoudig.html (-simple.html) en ...-gr.html: kale tekst zonder versnummers, in alinea's, om voor te laten lezen met een
      app zoals ElevenReader, alles in de pagina zelf; -gr met het Grieks onder elk vers van de lezingen (niet onder de gezangen, Marco 31 dec.);
    - plan/dag-<n>.html (het adres van vóór 29 dec.) stuurt door naar de ochtend of, vanaf 15 uur, de avond.
    Nederlands: de eigen vertaling waar die er is, anders Engels; Engels: Brenton/KJV.
    test = de map van een testversie: dezelfde pagina's in die map, zonder -gr (omvang), met een eigen index.html."""
    import datetime
    import zangtekst
    import zingmee
    T = PLAN_T[site]
    if test:
        T = {**T, 'titel': TESTVERSIES[test][site][0], 'terug': T['rooster']}
    d_out = os.path.join(out_dir, test or 'plan')
    os.makedirs(d_out, exist_ok=True)
    docs = os.path.normpath(os.path.join(out_dir, root))
    nlsite = site == 'nl'
    esc = html.escape
    proot = '../' + root                                   # docs/, gezien vanuit plan/
    base = '../' if nlsite else '../' + root + 'lezer/'      # lezer.css/js
    ander = proot + ('en/bible/' if nlsite else 'lezer/') + (test or 'plan') + '/'

    naam, kaal_hoofdstuk = kaal_maker(site, boeken, nl)

    geschreven = set()

    def schrijf(naam_, doc, map_=d_out):
        path = os.path.join(map_, naam_)
        geschreven.add(path)
        if not os.path.exists(path) or open(path, encoding='utf-8').read() != doc:
            open(path, 'w', encoding='utf-8').write(doc)

    # de gezongen teksten voor de eenvoudige weergave, uit de meezing-pagina's
    nodig = {k for dag in data['dagen'] for x in dag for k in (*x['z'], x['c'])}
    zkaal = {}                           # (gezang, met doxologie) -> html
    zfile = lambda k: k.replace(':', '-')
    deel = lambda k: list(map(int, re.fullmatch(r'ps\d+:(\d+)-(\d+)', k).groups())) if ':' in k else []
    for k in sorted(nodig):
        naam_, pad, eng = data['zang'][k]['nl' if nlsite else 'en']
        alles = zangtekst.lees(os.path.join(docs, pad), *(deel(k) or (None, None)))
        zonder = alles[:-1] if zangtekst.is_doxologie(alles[-1]) else alles
        kop_ = (f'<h3>{esc(re.sub(r" [(].*[)]$", "", naam_))}' + (f' <small>({T["engels"]})</small>' if eng else '') + '</h3>\n')
        for dox in (False, True):
            zkaal[k, dox] = kop_ + zangtekst.als_kaal(alles if dox else zonder, 'en' if eng or not nlsite else 'nl')
    # het meezingen in de gewone weergave: tools/zingmee.py
    if nlsite:
        schrijf('zing.css', zingmee.css(os.path.join(docs, 'psalmen', 'psalm3.html')), out_dir)
        schrijf('zing.js', zingmee.js('nl'), out_dir)
        schrijf('zing-en.js', zingmee.js('en'), out_dir)
    zscript = f'<link rel="stylesheet" href="{base}zing.css"><script src="{base}zing{"" if nlsite else "-en"}.js"></script>'

    def koppen(lijst):                   # Marco 21 dec.: opeenvolgende hoofdstukken altijd als één kop ('Openbaring 2–3')
        chs, head = [[f'{sl}-{c}', naam(sl, c)] for sl, c in lijst], 0
        for k in range(1, len(chs)):
            (s0, c0), (s1, c1) = lijst[k - 1], lijst[k]
            if s0 == s1 and c0.isdigit() and c1.isdigit() and int(c1) == int(c0) + 1:
                chs[head][1] = naam(s0, lijst[head][1]) + f'–{c1}'
                chs[k][1] = ''
            else:
                head = k
        return chs

    e = '-' + T['e_bestand']
    A = PLAN_T['en' if nlsite else 'nl']
    reeks = [(n, d) for n in range(1, len(data['dagen']) + 1) for d in (0, 1)]
    adres = lambda i, suf='', P=T: f'{P["bestand"]}-{reeks[i % len(reeks)][0]}-{P["slugs"][reeks[i % len(reeks)][1]]}{suf}.html'
    for i, (n, d) in enumerate(reeks):
        x = data['dagen'][n - 1][d]
        datum = datetime.date(int(data['maandag'][:4]), 1, 1) + datetime.timedelta(n - 1)       # geen schrikkeljaar: 28 feb. = dag 59
        dagnaam = f'{datum.day} {T["maanden"][datum.month - 1]}'
        titel = f'{T["delen"][d]}, {dagnaam}'
        buur = lambda j: f'{T["delen"][reeks[j % len(reeks)][1]]}, {T["dag"]} {reeks[j % len(reeks)][0]}'
        psalm = [k.startswith('ps') for k in x['z']]
        zkop = T['psalmen'] if all(psalm) else T['psodes'] if any(psalm) else T['odes']
        # de eenvoudige weergave (kaal), met en zonder Grieks
        for grieks in (False,) if test else (False, True):
            g = '-gr' if grieks else ''
            lees_ = lambda lijst: '\n'.join(kaal_hoofdstuk(sl, c, grieks) for sl, c in lijst)
            doc = (f'<!DOCTYPE html>\n<html lang="{site}">\n<head>\n<meta charset="utf-8">\n'
                   f'<meta name="viewport" content="width=device-width,initial-scale=1">\n'
                   f'<title>{titel}</title>\n<style>{KAAL_CSS}</style>\n</head>\n<body>\n'
                   f'<nav><a href="{adres(i)}">{T["gewoon"]}</a><a href="{adres(i - 1, e + g)}">‹ {buur(i - 1)}</a>'
                   f'<a href="{adres(i + 1, e + g)}">{buur(i + 1)} ›</a>'
                   + ('' if test else f'<a href="{adres(i, e + ("" if grieks else "-gr"))}">{T["zonder"] if grieks else T["grieks"]}</a>')
                   + f'</nav>\n<main>\n<h1>{titel}</h1>\n'
                   f'<h2>{zkop}</h2>\n' + '\n'.join(zkaal[k, j == len(x['z']) - 1] for j, k in enumerate(x['z']))
                   + f'\n<h2>{T["ot"]}</h2>\n{lees_(x["o"])}\n<h2>{T["nt"]}</h2>\n{lees_(x["n"])}\n'
                   + f'<h2>{T["ode"]}</h2>\n{zkaal[x["c"], True]}\n</main>\n</body>\n</html>\n')
            schrijf(adres(i, e + g), doc)
        # de gewone weergave
        js = lambda v: esc(json.dumps(v, ensure_ascii=False))
        ot, nt = koppen(x['o']), koppen(x['n'])
        kort = lambda k: re.sub(r' \(.*\)$', '', data['zang'][k][site][0])
        kop = lambda id_, t: f'<p class="pl-soort" id="{id_}">{t}</p>'
        inhoud = ([(zfile(k), kort(k)) for k in x['z']] + [(c, t) for c, t in ot + nt if t]
                  + [(zfile(x['c']) + '-nt', kort(x['c']))])
        nav = lambda cls='': (f'<nav class="pnav {cls}"><a class="prev" href="{adres(i - 1)}" title="{buur(i - 1)}" aria-label="{buur(i - 1)}">‹</a>'
                              f'<a class="home" href="{"" if test else "../"}index.html">{T["terug"]}</a>'
                              f'<a class="next" href="{adres(i + 1)}" title="{buur(i + 1)}" aria-label="{buur(i + 1)}">›</a></nav>')
        wissel = ''.join(f'<a href="{adres(i - d + j)}"' + (' class="on" aria-current="page"' if j == d else '') + f'>{T["delen"][j]}</a>' for j in (0, 1))
        def zang(ks, suf=''):
            uit = ''
            for j, k in enumerate(ks):      # de doxologie alleen na het laatste gezang (Marco 29 dec., 15:01)
                naam_, pad, eng = data['zang'][k][site]
                label = f' <small class="pl-en">{T["engels"]}</small>' if eng else ''
                uit += (f'<section class="pldeel plz" id="{zfile(k)}{suf}" data-zang="{js([proot + pad, *(deel(k) or (0, 0)), int(j == len(ks) - 1)])}">'
                        f'<h3><a href="{esc(proot + pad)}">{esc(kort(k))}</a>{label}</h3></section>')
            return uit
        body = (nav() + f'<h1 class="ch">{titel}</h1><p class="pl-dag">{T["titel"]}, {T["dag"]} {n}</p>'
                f'<p class="pl-wissel">{wissel}</p>'
                + '<nav class="pl-inh">' + ''.join(f'<a href="#{id_}">{esc(t)}</a>' for id_, t in inhoud) + '</nav>'
                + f'<p class="pl-eenv"><a class="lzbtn" href="{adres(i, e)}">{T["eenvoudig"]}</a> <span>{T["hint"]}</span></p>'
                + kop('gezang', zkop) + zang(x['z'])
                + BAR + kop('ot', T['ot']) + f'<div class="plandag" data-chs="{js(ot)}"></div>'
                + kop('nt', T['nt']) + f'<div class="plandag" data-chs="{js(nt)}"></div>'
                + kop('ode', T['ode']) + zang([x['c']], '-nt') + zscript
                + nav('bottom'))
        ander_ = ander + adres(i, P=A)
        knop = pp.taal_knop(adres(i), ander_, 'nl') if nlsite else pp.taal_knop(ander_, adres(i), 'en')
        schrijf(adres(i), page(titel, body, lang=site, base=base, knop=knop))
        if d == 0:                       # het oude adres
            schrijf(f'{T["bestand"]}-{n}.html', f'<!DOCTYPE html>\n<html lang="{site}">\n<head>\n<meta charset="utf-8">\n<title>{T["titel"]}, {T["dag"]} {n}</title>\n'
                    f'<script>location.replace(new Date().getHours()<15?"{adres(i)}":"{adres(i + 1)}");</script>\n</head>\n<body>\n'
                    f'<p><a href="{adres(i)}">{T["delen"][0]}</a> · <a href="{adres(i + 1)}">{T["delen"][1]}</a></p>\n</body>\n</html>\n')
    if test:
        schrijf('index.html', chrono_index(site, data, T, lambda n, d: adres(2 * (n - 1) + d), base, proot, test,
                                           lambda lijst: [t for _, t in koppen(lijst) if t], ander))
    for f in glob.glob(os.path.join(d_out, '*.html')):
        if f not in geschreven:
            os.remove(f)


def chrono_index(site, data, T, adres, base, proot, test, kopjes, ander):
    """De beginpagina van de testversie: het kaartje, de vier boekenleggers met data per boek, en het hele jaar per maand."""
    import datetime
    nlsite = site == 'nl'
    esc = html.escape
    dag1 = datetime.date(int(data['maandag'][:4]), 1, 1)
    datum = lambda n: (lambda x: f'{x.day} {T["maanden"][x.month - 1]}')(dag1 + datetime.timedelta(n - 1))
    boek = lambda s: data['boek'][s][0 if nlsite else 1]

    def reeks(d, k):                      # [(boek, eerste dag, laatste dag, eerste en laatste hoofdstuk)], aaneengesloten stukken
        uit = []
        for n, dag in enumerate(data['dagen'], 1):
            for s, c in dag[d][k]:
                if uit and uit[-1][0] == s and not (c == '1' and uit[-1][4] != '1'):
                    uit[-1][2], uit[-1][4] = n, c
                else:
                    uit.append([s, n, n, c, c])
        return uit

    def lijst(d, k):
        r = reeks(d, k)
        namen_ = [s for s, *_ in r]
        dubbel = {s for s in namen_ if k == 'o' and namen_.count(s) > 1}       # in twee stukken gelezen (vóór en na de boeken van Salomo)
        return '<ol>' + ''.join(
            f'<li><a href="{adres(a, d)}">{esc(boek(s))}{f" {h0}–{h1}" if s in dubbel else ""}</a> <small>{datum(a)}{"" if a == b else " – " + datum(b)}</small></li>'
            for s, a, b, h0, h1 in r) + '</ol>'
    import jaarplan
    if nlsite:
        uitleg = (TESTVERSIES[test][site][1] + (' Dit is het gewone leesrooster van de site. '
                  if test == jaarplan.LIVE else ' Dit is een testversie, niet het gewone leesrooster van de site. ')
                  + 'De gezangen en het tempo zijn in alle roosters gelijk.')
        namen = [('Ochtend, Oude Testament', 'o', 0), ('Avond, Oude Testament', 'o', 1), ('Ochtend, Nieuwe Testament', 'n', 0), ('Avond, Nieuwe Testament', 'n', 1)]
        k1, k2, gewoon = 'De vier boekenleggers', 'Het hele jaar', 'Het gewone rooster'
    else:
        uitleg = (TESTVERSIES[test][site][1] + (' This is the regular reading plan of the site. '
                  if test == jaarplan.LIVE else ' This is a test version, not the regular reading plan of the site. ')
                  + 'The songs and the pace are the same in all plans.')
        namen = [('Morning, Old Testament', 'o', 0), ('Evening, Old Testament', 'o', 1), ('Morning, New Testament', 'n', 0), ('Evening, New Testament', 'n', 1)]
        k1, k2, gewoon = 'The four bookmarks', 'The whole year', 'The regular plan'
    maanden = ['' for _ in range(12)]
    for n, dag in enumerate(data['dagen'], 1):
        x = dag1 + datetime.timedelta(n - 1)
        cel = lambda d: f'<td><a href="{adres(n, d)}">{esc("; ".join(kopjes(dag[d]["o"]) + kopjes(dag[d]["n"])))}</a></td>'
        maanden[x.month - 1] += f'<tr><th scope="row">{x.day}</th>{cel(0)}{cel(1)}</tr>'
    css = ('<style>.ch-bl{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,17em),1fr));gap:.2em 1.6em}.ch-bl h3{margin:.8em 0 .2em}'
           '.ch-bl ol{margin:0;padding-left:1.6em}.ch-bl small{color:var(--mute);white-space:nowrap}.ch-bl a,.ch-j a{color:var(--accent);text-decoration:none}'
           '.ch-j summary{cursor:pointer;padding:.35em 0;text-transform:capitalize}.ch-j table{border-collapse:collapse;width:100%;font-size:.92em}'
           '.ch-j td,.ch-j th{border-top:1px solid var(--line);padding:.35em .5em;text-align:left;vertical-align:top}.ch-j td{width:47%}</style>')
    body = (f'<nav class="pnav"><a class="home" href="../index.html">{PLAN_T[site]["terug"]}</a></nav><h1 class="ch">{T["titel"]}</h1>'
            f'<p class="uitleg">{uitleg}</p>{css}'
            + '<p class="uitleg">' + ' · '.join(f'<b>{t[site][0]}</b>' if v == test else f'<a href="../{v}/index.html">{t[site][0]}</a>' for v, t in TESTVERSIES.items()) + '</p>'
            + f'<div id="vandaag"></div><script src="{base}vandaag.js" data-root="{proot}" data-site="{site}" data-plan="{test}"></script>'
            f'<h2>{k1}</h2><div class="ch-bl">' + ''.join(f'<section><h3>{t}</h3>{lijst(d, k)}</section>' for t, k, d in namen) + '</div>'
            f'<h2>{k2}</h2><div class="ch-j">' + ''.join(
                f'<details><summary>{T["maanden"][m]}</summary><table><thead><tr><th></th><th>{T["delen"][0]}</th><th>{T["delen"][1]}</th></tr></thead>'
                f'<tbody>{r}</tbody></table></details>' for m, r in enumerate(maanden)) + '</div>')
    knop = pp.taal_knop('index.html', ander + 'index.html', 'nl') if nlsite else pp.taal_knop(ander + 'index.html', 'index.html', 'en')
    return page(T['titel'], body, lang=site, base=base, knop=knop)


def verzen(slug, c, taal, odes=None, _cache={}):
    """Voor tools/lezer_audio.py: [(vers, platte tekst)] van een hoofdstuk in taal 'g', 'e' of 'n'."""
    if taal == 'n':
        if 'nl' not in _cache:
            _cache['nl'] = nederlands(odes)
        h = _cache['nl'].get((slug, int(c)))
        if not h:
            return []
        return [(v, plat(t)) for v, t in h['v'].items()]
    deel = 'nt' if slug in {s for _, s in NT} else 'lxx'
    f = os.path.join(HERE, 'bronnen', 'grieks' if taal == 'g' else 'engels', deel, slug + '.txt')
    if not os.path.exists(f):
        return []
    return [(v, t) for v, t, _, _ in lees(f)[1].get(str(c), [])]


def plat(h):
    h = re.sub(r'<span class="fnt"[^>]*>.*?</span>', '', h)
    h = re.sub(r'<sup[^>]*>.*?</sup>', '', h)
    h = re.sub(r'<br>', ' ', h)
    return html.unescape(re.sub(r'<[^>]+>', '', h)).strip()


if __name__ == '__main__':
    build(os.path.join(HERE, 'docs', 'lezer'))
