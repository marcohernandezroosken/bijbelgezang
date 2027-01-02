"""Meezingen in de leespagina's van het leesrooster (Marco 29 dec. 2026: "maak alle gezangen geïntegreerd met zing mee").
Maakt docs/lezer/zing.css, zing.js en zing-en.js uit de opmaak en de speler van de meezing-pagina's (SING_CSS, INSTR_JS en SING_JS in
psalmpoint.py), zodat er één bron blijft. De tekst met noten haalt zing.js op uit de meezing-pagina zelf.

Op een meezing-pagina staat één gezang; hier staan er meer. Daarom krijgt elk gezang een eigen kader (div.zing, `D`), werken de regels
van de opmaak alleen daarbinnen, en gaat er één tegelijk: een ander gezang starten zet het vorige stil. Autoplay gaat door naar het
volgende gezang op de pagina. Boven elk gezang staan zijn toon en de notenbalk met de toonformule (Marco 31 dec. 2026), getekend met
het script uit de meezing-pagina zelf; tempo, toonhoogte, klank en 'toon noten' gelden voor alle gezangen tegelijk."""
import json
import re

import psalmpoint as pp

WEG = (".pnav", ".site-foot", ".keuze", ".psalm", ".top", ".kind", ".heading", ".sub", ".devbadge", "main", ".taalknop", ".audio",
       ".music", "#tone-staff", ":root", "*", "@media print")


def _regels(css):
    """[(kop, inhoud)] van het bovenste niveau."""
    css, uit, i = re.sub(r"/\*.*?\*/", "", css, flags=re.S), [], 0
    while (j := css.find("{", i)) >= 0:
        diep, k = 1, j + 1
        while diep:
            diep += {"{": 1, "}": -1}.get(css[k], 0)
            k += 1
        uit.append((css[i:j].strip(), css[j + 1:k - 1]))
        i = k
    return uit


def _kader(sel):
    s = sel.strip()
    if re.match(r"html\[data-rec=(?!fade)", s) or (s.startswith(WEG) and not s.startswith(".psalmtitle")) or s in ("html", "body"):
        return None
    s = re.sub(r"^html(\[data-rec=fade\])?\s+", "", s)
    return ".zing" + s[4:] if s.startswith("body.") else ".zing " + s


def _css(css):
    uit = []
    for kop, inh in _regels(css):
        if kop.startswith("@media"):
            binnen = "" if kop.startswith("@media print") else _css(inh)
            if binnen:
                uit.append(f"{kop}{{{binnen}}}")
            continue
        sel = [x for x in map(_kader, kop.split(",")) if x]
        if sel:
            uit.append(f"{','.join(sel)}{{{inh.strip()}}}")
    return "\n".join(uit)


OSMD_LAAD = ("var s=document.createElement('script');s.src=python_options.osmd_src;"        # uit osmd_fragment in psalmpoint.py
             "s.onload=function(){renderScore(window.opensheetmusicdisplay);};document.head.appendChild(s);")


def css(pagina):
    """pagina: een gebouwde meezing-pagina, met de ingevulde maten."""
    s = open(pagina, encoding="utf-8").read()
    if OSMD_LAAD not in s:
        raise SystemExit("tools/zingmee.py: het script van de notenbalk (osmd_fragment) is veranderd")
    s = re.search(r"<style>(.*?)</style>", s, re.S).group(1).split(pp.THEMA_CSS)[0]
    s, n = re.subn(r"(\.ln,\.mel,\.rc\{padding-top:)[\d.]+em", r"\1var(--lp,1.5em)", s)      # de enige maat die per gezang verschilt
    if n != 1:
        raise SystemExit("tools/zingmee.py: de opmaak van de meezing-pagina (LIJN_CSS) is veranderd")
    return ("/* gemaakt door tools/zingmee.py uit psalmpoint.py: niet bewerken */\n"
            "html:not([data-theme=dark]){--note:#49494b;--note-rgb:73,73,75}\n"
            ".zing{max-width:44em;margin:0 auto;text-align:left;line-height:normal;font-size:clamp(15px,1.5vw + 9.5px,17px)}\n"
            + _css(s) + "\n.zing.simpel .acc{font-weight:inherit}\n.zing .psalmtitle.intext{margin:.4em 0 .9em}\n"
            ".zing .verse:last-child{margin-bottom:0}\n"
            ".zing .music{text-align:center;margin:.1em auto .4em;max-width:640px;min-height:60px}\n"
            ".zing .music svg{display:inline-block;max-width:100%;height:auto}\n"
            "html[data-theme=dark] .zing .music svg [fill=\"#49494b\"]{fill:var(--note)}\n"
            "html[data-theme=dark] .zing .music svg [stroke=\"#49494b\"]{stroke:var(--note)}\n")


def _speler():
    """SING_JS als functie met een eigen kader: BG_SPEEL(D, seq, baseM, OPN, H)."""
    js = pp.SING_JS % ("@@", 0, "@@")

    def ruil(a, b, keer=1):
        nonlocal js
        if (js.count(a) != keer) if keer else (a not in js):
            raise SystemExit(f"tools/zingmee.py: SING_JS is veranderd bij {a!r}")
        js = js.replace(a, b)
    ruil("(function(){\n var seq=@@, baseM=0, OPN=@@;", "window.BG_SPEEL=function(D,seq,baseM,OPN,H){\n")
    ruil("document.getElementById(", "D.getElementById(", 0)
    ruil("document.querySelector(", "D.querySelector(", 0)
    ruil("document.querySelectorAll(", "D.querySelectorAll(", 0)
    ruil("document.body.classList", "D.body.classList", 0)
    ruil("localStorage.setItem(k,v); }catch(e){} }", "localStorage.setItem(k,v); }catch(e){} H.keuze(); }")
    ruil(" function playFrom(i){", " function playFrom(i){ H.start();")
    ruil(" function songEnd(){", " function songEnd(){ if(autoChk && autoChk.checked) setTimeout(H.volgende,1800); return;")
    i = js.rindex("})();")
    return js[:i] + """ function voorkeuren(){ try{ var v;                           // een ander gezang op de pagina heeft een instelling veranderd
   if((v=localStorage.getItem("bg_tempo"))!==null && tempo){ tempo.value=v; showTempo(); }
   if((v=localStorage.getItem("bg_pitch"))!==null && sel && sel.options[+v+4]) sel.selectedIndex=+v+4;
   if((v=localStorage.getItem("bg_instr")) && BG_INSTR.has(v)) INS=v; if(isel) isel.value=INS;
   if(autoChk) autoChk.checked=localStorage.getItem("bg_autoplay")==="1";
   LOOP=localStorage.getItem("bg_loop")==="1"; if(lbtn) lbtn.setAttribute("aria-pressed",LOOP);
   setView(localStorage.getItem("bg_noten2")==="0"?"tekst":"noten"); }catch(e){} }
 voorkeuren();
 return { stop:function(){ if(playing) pause(); }, speel:autoStart, voorkeuren:voorkeuren, bezig:function(){ return playing; } };
};"""


KADER = r"""
// de gezangen op de leespagina: <section data-zang='["<meezing-pagina>", van, tot, doxologie]'> -> tekst met noten en speler
// (doxologie 0 = zonder)
(function(){
 var NAAR_NL=@@;
 window.__bgPop=true;                                         // geen herladen bij een sprong naar een #adres
 var alle=[];                                                 // {D: kader, s: speler}, in de volgorde van de pagina
 function volg(ik){ return { start:function(){ alle.forEach(function(x){ if(x!==ik && x.s) x.s.stop(); }); },
   keuze:function(){ alle.forEach(function(x){ if(x!==ik && x.s) x.s.voorkeuren(); lijn(x.k); }); },
   volgende:function(){ if(alle.some(function(x){ return x.s && x.s.bezig(); })) return;
     var n=alle.slice(alle.indexOf(ik)+1).filter(function(x){ return x.s; })[0]; if(n) n.s.speel(); } }; }
 function lijn(k){                                            // hoogte van de lijn boven de tekst (zoals LIJN_JS)
  var l=k && k.querySelector('.ln'), s=l && l.querySelector('.syl'); if(!s) return;
  var fs=parseFloat(getComputedStyle(l).fontSize), c=document.createElement('span'); c.className='s'; c.textContent='x';
  s.parentNode.insertBefore(c,s); var y=(c.getBoundingClientRect().top-l.getClientRects()[0].top)/fs; c.remove();
  k.style.setProperty('--lnD',y.toFixed(3)+'em'); }
 var tm; function lijnen(){ clearTimeout(tm); tm=setTimeout(function(){ alle.forEach(function(x){ lijn(x.k); }); },60); }
 addEventListener('resize',lijnen); addEventListener('load',lijnen); if(document.fonts) document.fonts.ready.then(lijnen);
 function haal(url,palmer){ return fetch(url).then(function(r){ if(!r.ok) throw r.status; return r.text(); }).then(function(t){
   var d=new DOMParser().parseFromString(t,'text/html'), pm=d.querySelector('meta[name="bg-pt"]'), w=null;   // pointing zoals gekozen
   try{ w=localStorage.getItem('bg_pointering'); }catch(e){}
   if(pm && palmer!==false && w && w!==pm.content) return haal(new URL(pm.dataset.ander,url).href,false);
   return [d,t,url]; }); }
 // de notenbalk: het script van de meezing-pagina, met een eigen id per gezang en OSMD maar één keer geladen
 var osmd=null, nr_=0;
 window.BG_OSMD=function(src,f){ osmd=osmd || new Promise(function(ok,mis){ var s=document.createElement('script'); s.src=src;
   s.onload=function(){ ok(window.opensheetmusicdisplay); }; s.onerror=mis; document.head.appendChild(s); });
   osmd.then(f).catch(function(e){ console.warn('notenbalk niet geladen',e); }); };
 function balk(k,code,url){ var el=k.querySelector('.music > div'); if(!el || !code) return;
  var id='toonbalk-'+(++nr_), P=JSON.parse(/"osmd_src": ("[^"]*")/.exec(code)[1]); el.id=id;
  return new Promise(function(ok){ var mo=new MutationObserver(function(){ if(el.querySelector('svg')){ mo.disconnect(); ok(); } });
   mo.observe(el,{childList:true,subtree:true}); setTimeout(ok,4000);       // de pagina wacht hierop vóór een sprong naar een #adres
   new Function(code.split('tone-staff').join(id).split(LAAD).join('BG_OSMD('+JSON.stringify(new URL(P,url).href)+',renderScore);'))(); }); }
 window.BG_ZANG=function(sec){ var a=JSON.parse(sec.dataset.zang), ik={}, adres=new URL(a[0],location.href).href; alle.push(ik);
  return haal(adres).then(function(r){
   var d=r[0], t=r[1], m=/var seq=(\[\[.*?\]\]), baseM=(\d+), OPN=(null|\{.*?\});/.exec(t), main=d.querySelector('main');
   var seq=JSON.parse(m[1]), opn=JSON.parse(m[3]), k=document.createElement('div'); k.className='zing';
   var lp=/\.ln,\.mel,\.rc\{padding-top:([\d.]+em)/.exec(t); if(lp) k.style.setProperty('--lp',lp[1]);
   if(t.indexOf('<style>.acc{font-weight:inherit}</style>')>=0) k.classList.add('simpel');
   if(main.lang || d.documentElement.lang) k.lang=main.lang || d.documentElement.lang;
   var bar=main.querySelector('.sing'), pt=bar.querySelector('#ptSel');
   if(pt) pt.closest('label').remove();
   bar.querySelectorAll('.instel-thema,datalist,script').forEach(function(e){ e.remove(); });
   if(d.documentElement.lang==='en') NAAR_NL.forEach(function(x){ bar.innerHTML=bar.innerHTML.split(x[0]).join(x[1]); });   // Engelse pagina op de NL-site
   bar.querySelectorAll('[list]').forEach(function(e){ e.removeAttribute('list'); });
   bar.querySelectorAll('[id]').forEach(function(e){ e.dataset.z=e.id; e.removeAttribute('id'); });
   var toon=main.querySelector('.tone'), mus=main.querySelector('.music'), code=mus && mus.nextElementSibling;
   if(toon){ toon.className='tone'; if(NAAR_NL.length) toon.textContent=toon.textContent.replace(/^Tone /,'Toon '); k.appendChild(toon); }
   if(mus) k.appendChild(mus);
   k.appendChild(bar);
   var clef=main.querySelector('.clef'), los=[], nr=0;        // verzen a[1]-a[2] (Psalm 118), met de letterkoppen erboven en de doxologie
   var delen=main.querySelectorAll('.psalmtitle,.rubric,.perikoop,.verse');
   var dox=a[3]===0 && delen[delen.length-1]; if(dox && !(dox.classList.contains('glo') && /5:13$/.test(dox.querySelector('.vnum').textContent.trim()))) dox=null;
   delen.forEach(function(e){ if(e===dox) return;
    if(!a[1]){ k.appendChild(e); return; }
    if(!e.classList.contains('verse')){ los.push(e); return; }
    if(!e.classList.contains('glo')){ var n=e.querySelector('.vnum'); if(n && /^\d/.test(n.textContent)) nr=parseInt(n.textContent,10);
     if(Math.max(nr,1)<a[1] || Math.max(nr,1)>a[2]){ los=[]; return; }
     los.forEach(function(x){ k.appendChild(x); }); }
    los=[]; k.appendChild(e); });
   if(clef && !k.querySelector('.clef')){ var h=k.querySelector('.half'); h.classList.add('hasclef'); h.insertBefore(clef,h.querySelector('.ln')); }
   if(a[1] || dox){ var idx={}, houd=false, blijft=[];                 // alleen de noten van deze verzen, opnieuw genummerd
    k.querySelectorAll('.syl').forEach(function(e,i){ idx[e.dataset.i]=i; e.dataset.i=i; });
    seq=seq.filter(function(s){ if(s[0]>=0){ houd=s[0] in idx; if(houd) s[0]=idx[s[0]]; } blijft.push(houd); return houd; });
    var n=seq.length;                                         // de zangopname: tot aan de weggelaten doxologie
    if(opn && blijft.indexOf(false)===n && opn.t[n]){ opn.eind=opn.d=opn.t[n]-0.05; opn.t=opn.t.slice(0,n); } else opn=null;
    var zb=k.querySelector('[data-z="zangBtn"]'); if(zb && !opn) zb.remove(); }
   if(opn) opn.src=new URL(opn.src,r[2]).href;
   sec.appendChild(document.importNode(k,true)); k=sec.lastChild; ik.k=k;
   var D={ getElementById:function(i){ return k.querySelector('[data-z="'+i+'"]'); }, body:k,
     querySelector:function(s){ return k.querySelector(s); }, querySelectorAll:function(s){ return k.querySelectorAll(s); } };
   ik.s=BG_SPEEL(D,seq,+m[2],opn,volg(ik)); lijn(k);
   return balk(k,code && code.textContent,r[2]);
  }).catch(function(e){ console.warn('gezang niet geladen',a[0],e); }); };       // dan blijft de kop met de link staan
})();
"""


def js(taal):
    speler = pp.INSTR_JS + _speler()
    terug = []
    if taal == "en":
        speler = pp.vertaal_en(speler)
    else:                                    # de delen van Psalm 118 komen op de NL-site van de Engelse pagina: bediening terug naar het Nederlands
        terug = [[b, a] for a, b in pp.UI_EN if a[0] != '"' and not a.startswith("[")]
    return ("// gemaakt door tools/zingmee.py uit psalmpoint.py: niet bewerken\n" + speler
            + KADER.replace("@@", json.dumps(terug, ensure_ascii=False)).replace("LAAD", json.dumps(OSMD_LAAD)))
