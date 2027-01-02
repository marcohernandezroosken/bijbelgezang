// gemaakt door tools/zingmee.py uit psalmpoint.py: niet bewerken
window.BG_INSTR=(function(){
 // Klanken voor de meezing-speler (Web Audio, zonder geluidsbestanden).
 // pluck: snaren/piano sterven uit; de recitatie is één aanslag (Marco 8 dec.: niet opnieuw aanslaan).
 var LIST=[["orgel","Orgel (zacht)"],["piano","Piano"],["koor","Koor (aah)"],["lier","Lier"],
           ["kanun","Kanun"],["oud","Oud"],["ney","Ney (fluit)"]];
 var KS={lier:{soft:.6,pos:.22,S:.4,t60:5.5,len:8,gain:.53,rel:.35},
         kanun:{soft:.16,pos:.27,S:.15,t60:4,len:7,gain:.56,rel:.3},
         oud:{soft:.3,pos:.13,S:.3,t60:1.8,len:4,gain:.85,rel:.18}};
 var INFO={orgel:{pluck:0},piano:{pluck:1},koor:{pluck:0},lier:{pluck:1},kanun:{pluck:1},oud:{pluck:1},ney:{pluck:0}};
 var cache={};
 function noise(ac){ if(ac.__bgNoise) return ac.__bgNoise; var n=ac.sampleRate*2, b=ac.createBuffer(1,n,ac.sampleRate),
   d=b.getChannelData(0); for(var i=0;i<n;i++) d[i]=Math.random()*2-1; return (ac.__bgNoise=b); }
 function verb(ac){ if(ac.__bgVerb) return ac.__bgVerb;      // kleine kerkruimte (nagalm)
  var sr=ac.sampleRate, n=Math.floor(sr*2.6), b=ac.createBuffer(2,n,sr), c, i;
  for(c=0;c<2;c++){ var d=b.getChannelData(c); for(i=0;i<n;i++){ var t=i/sr;
    d[i]=(Math.random()*2-1)*Math.exp(-t*2.7)*(t<0.012?t/0.012:1); } }
  var cv=ac.createConvolver(); cv.buffer=b; var g=ac.createGain(); g.gain.value=0.32;
  cv.connect(g); g.connect(ac.destination); return (ac.__bgVerb=cv); }
 function bus(ac,id){ ac.__bgBus=ac.__bgBus||{}; if(ac.__bgBus[id]) return ac.__bgBus[id];
  var inp=ac.createGain(), last=inp;
  function chain(type,f,q,gn){ var b=ac.createBiquadFilter(); b.type=type; b.frequency.value=f;
    if(q!=null) b.Q.value=q; if(gn!=null) b.gain.value=gn; last.connect(b); last=b; }
  if(id==="koor"){                                           // klinker 'aa': drie formanten parallel
   var sum=ac.createGain();
   [[750,7,1],[1150,8,.55],[2600,9,.28],[3300,10,.12]].forEach(function(F){ var b=ac.createBiquadFilter();
     b.type="bandpass"; b.frequency.value=F[0]; b.Q.value=F[1]; var g=ac.createGain(); g.gain.value=F[2]*3.2;
     inp.connect(b); b.connect(g); g.connect(sum); });
   var lowp=ac.createGain(); lowp.gain.value=.18; var lp=ac.createBiquadFilter(); lp.type="lowpass"; lp.frequency.value=900;
   inp.connect(lp); lp.connect(lowp); lowp.connect(sum); last=sum; }
  if(id==="lier"){ chain("lowpass",3200,.5); chain("peaking",260,1.2,4); }
  if(id==="kanun"){ chain("peaking",2600,1,3); chain("highpass",120,.7); }
  if(id==="oud"){ chain("peaking",220,1.4,6); chain("lowpass",2400,.7); }
  if(id==="piano"){ chain("lowpass",5000,.5); }
  if(id==="ney"){ chain("lowpass",2800,.6); }
  last.connect(ac.destination);
  if(id!=="orgel"){ var w=ac.createGain(); w.gain.value=(id==="koor"||id==="ney")?1:.75; last.connect(w); w.connect(verb(ac)); }
  return (ac.__bgBus[id]=inp); }
 function track(voices,o,cleanup){ voices.push(o); o.onended=function(){ var x=voices.indexOf(o);
   if(x>=0) voices.splice(x,1); if(cleanup) cleanup(); }; }
 function string(ac,id,f){                                   // Karplus-Strong: een getokkelde snaar
  var o=KS[id], sr=ac.sampleRate, key=id+":"+f.toFixed(2)+":"+sr; if(cache[key]) return cache[key];
  var N=Math.max(4,Math.round(sr/f-o.S)), len=Math.floor(sr*o.len), d=new Float32Array(N), out=new Float32Array(len), i;
  var prev=0; for(i=0;i<N;i++){ prev+= (1-o.soft)*((Math.random()*2-1)-prev); d[i]=prev; }   // aanslag: zacht/hard
  var P=Math.max(1,Math.round(N*o.pos)), e=new Float32Array(N);                               // plaats van het tokkelen
  for(i=0;i<N;i++) e[i]=d[i]-(i>=P?d[i-P]:0); d=e;
  var m=0; for(i=0;i<N;i++) m+=d[i]; m/=N; for(i=0;i<N;i++) d[i]-=m;
  var rho=Math.pow(10,-3/(o.t60*f)), p=0, last=d[N-1], pk=1e-9;   // verval: -60 dB na t60 s
  for(i=0;i<len;i++){ var cur=d[p]; d[p]=rho*((1-o.S)*cur+o.S*last); last=cur; out[i]=cur;
   if(Math.abs(cur)>pk) pk=Math.abs(cur); p=(p+1===N)?0:p+1; }
  var fade=Math.floor(sr*.05); for(i=0;i<len;i++){ out[i]/=pk; if(i>len-fade) out[i]*=(len-i)/fade; }
  var b=ac.createBuffer(1,len,sr); b.getChannelData(0).set(out);
  var r={buf:b, rate:f/(sr/(N+o.S))}; cache[key]=r; return r; }
 function play(ac,id,t,f,dur,vel,voices){ dur=Math.max(0.08,dur); vel=vel||1; var out=bus(ac,id), g, o;
  if(id==="orgel"||!INFO[id]){                               // de oorspronkelijke klank (sinus + boventonen)
   g=ac.createGain(); g.connect(out);
   g.gain.setValueAtTime(0,t); g.gain.linearRampToValueAtTime(0.13,t+0.04);
   g.gain.setValueAtTime(0.13,t+dur-0.06); g.gain.linearRampToValueAtTime(0,t+dur);
   [[1,1],[2,0.5],[3,0.28],[4,0.14]].forEach(function(h){ var o=ac.createOscillator();
    o.type="sine"; o.frequency.value=f*h[0]; var gg=ac.createGain(); gg.gain.value=h[1];
    o.connect(gg); gg.connect(g); o.start(t); o.stop(t+dur); track(voices,o,function(){ g.disconnect(); }); });
   return; }
  if(KS[id]){ var k=KS[id], s=string(ac,id,f); o=ac.createBufferSource(); o.buffer=s.buf; o.playbackRate.value=s.rate;
   g=ac.createGain(); g.gain.setValueAtTime(k.gain*vel,t); g.gain.setTargetAtTime(0,t+dur,k.rel/3);   // loslaten: uitklinken
   o.connect(g); g.connect(out); var end=Math.min(t+dur+k.rel*1.5, t+s.buf.duration/s.rate);
   o.start(t); o.stop(end); track(voices,o,function(){ g.disconnect(); }); return; }
  if(id==="piano"){                                          // boventonen die elk uitsterven (hoge sneller)
   g=ac.createGain(); g.connect(out); g.gain.setValueAtTime(0.0001,t); g.gain.linearRampToValueAtTime(0.21*vel,t+0.006);
   g.gain.setValueAtTime(0.21*vel,t+dur); g.gain.setTargetAtTime(0,t+dur,0.07);
   var T1=Math.min(7,3.2*Math.sqrt(440/f)), B=0.00035, end=t+dur+0.4;
   for(var n=1;n<=9;n++){ o=ac.createOscillator(); o.type="sine";
    o.frequency.value=f*n*Math.sqrt(1+B*n*n); if(n<=2) o.detune.value=(n===1?0.8:-0.6);
    var a=ac.createGain(), A=Math.pow(n,-1.25)*(n===1?1:0.9)*(n>5?0.6:1), Tn=T1/(1+0.55*(n-1));
    a.gain.setValueAtTime(A,t); a.gain.setTargetAtTime(A*0.35,t,0.12*Tn);   // eerst snel, daarna langzaam
    a.gain.setTargetAtTime(0,t+0.25,Tn/3);
    o.connect(a); a.connect(g); o.start(t); o.stop(end); track(voices,o,n===1?function(){ g.disconnect(); }:null); }
   var nz=ac.createBufferSource(); nz.buffer=noise(ac); var bp=ac.createBiquadFilter(); bp.type="bandpass";   // hamertje
   bp.frequency.value=Math.min(4000,f*4); bp.Q.value=1.5; var ng=ac.createGain();
   ng.gain.setValueAtTime(0.25*vel,t); ng.gain.exponentialRampToValueAtTime(0.001,t+0.04);
   nz.connect(bp); bp.connect(ng); ng.connect(g); nz.start(t,Math.random()); nz.stop(t+0.05); track(voices,nz,null);
   return; }
  if(id==="koor"){                                           // drie stemmen, iets ontstemd, met vibrato
   g=ac.createGain(); g.connect(out); var att=Math.min(0.14,dur/3);
   g.gain.setValueAtTime(0,t); g.gain.linearRampToValueAtTime(0.15*vel,t+att);
   g.gain.setValueAtTime(0.15*vel,t+Math.max(att,dur-0.03)); g.gain.setTargetAtTime(0,t+Math.max(att,dur-0.03),0.06);
   var lfo=ac.createOscillator(); lfo.frequency.value=5.1+Math.random()*.4; var ld=ac.createGain();
   ld.gain.setValueAtTime(0,t); ld.gain.linearRampToValueAtTime(14,t+0.6); lfo.connect(ld);
   var stop=t+dur+0.3; lfo.start(t); lfo.stop(stop); track(voices,lfo,null);
   [-7,0,6.5,-2.5].forEach(function(dt,ix){ var o=ac.createOscillator(); o.type="sawtooth";
    o.frequency.value=ix===3?f/2:f; o.detune.value=dt; ld.connect(o.detune);   // vierde stem: octaaf lager
    var vg=ac.createGain(); vg.gain.value=ix===3?0.55:1; o.connect(vg); vg.connect(g);
    o.start(t); o.stop(stop); track(voices,o,ix===0?function(){ g.disconnect(); }:null); });
   return; }
  if(id==="ney"){                                            // rietfluit: zachte toon + adem
   g=ac.createGain(); g.connect(out); var at=Math.min(0.12,dur/3);
   g.gain.setValueAtTime(0,t); g.gain.linearRampToValueAtTime(0.135*vel,t+at);
   g.gain.setValueAtTime(0.135*vel,t+Math.max(at,dur-0.03)); g.gain.setTargetAtTime(0,t+Math.max(at,dur-0.03),0.05);
   var vib=ac.createOscillator(); vib.frequency.value=4.6; var vd=ac.createGain();
   vd.gain.setValueAtTime(0,t); vd.gain.linearRampToValueAtTime(9,t+0.8); vib.connect(vd);
   var st=t+dur+0.25; vib.start(t); vib.stop(st); track(voices,vib,null);
   [[1,1],[2,0.22],[3,0.09]].forEach(function(h,ix){ var o=ac.createOscillator(); o.type="sine";
    o.frequency.value=f*h[0]; vd.connect(o.detune); var hg=ac.createGain(); hg.gain.value=h[1];
    o.connect(hg); hg.connect(g); o.start(t); o.stop(st); track(voices,o,ix===0?function(){ g.disconnect(); }:null); });
   var nz2=ac.createBufferSource(); nz2.buffer=noise(ac); nz2.loop=true; var bp2=ac.createBiquadFilter();
   bp2.type="bandpass"; bp2.frequency.value=f*2; bp2.Q.value=2; var ng2=ac.createGain(); ng2.gain.value=0.16;
   var bp3=ac.createBiquadFilter(); bp3.type="bandpass"; bp3.frequency.value=f; bp3.Q.value=25; var ng3=ac.createGain(); ng3.gain.value=0.9;
   nz2.connect(bp2); bp2.connect(ng2); ng2.connect(g); nz2.connect(bp3); bp3.connect(ng3); ng3.connect(g);
   nz2.start(t,Math.random()); nz2.stop(st); track(voices,nz2,null); return; } }
 return {list:LIST, pluck:function(id){ return !!(INFO[id]&&INFO[id].pluck); }, play:play,
   has:function(id){ return !!INFO[id]; }};
})();
window.BG_SPEEL=function(D,seq,baseM,OPN,H){
                       // OPN: eigen opname {src, t: begintijd per seq-stap, d: duur} of null
 var ac=null, playing=false, voices=[], raf=null, startT=0, lastEl=-1, curIdx=0;
 var cum=[], durs=[], total=0;
 var btn=D.getElementById("singBtn"), sel=D.getElementById("trSel"),
     tempo=D.getElementById("tempo"), tout=D.getElementById("tempoVal"),
     autoChk=D.getElementById("autoplay"), bar=D.querySelector(".sing");
 var els=Array.prototype.slice.call(D.querySelectorAll(".syl"));
 var elToSeq={};                                             // element index -> position in seq
 for(var q=0;q<seq.length;q++){ if(seq[q][0]>=0 && elToSeq[seq[q][0]]===undefined) elToSeq[seq[q][0]]=q; }
 function showTempo(){ if(tout) tout.textContent = tempo.value + " / 7"; }
 function save(k,v){ try{ localStorage.setItem(k,v); }catch(e){} H.keuze(); }
 try{ var t0=localStorage.getItem("bg_tempo");               // bewaarde voorkeuren terugzetten
   if(t0!==null && tempo) tempo.value=t0;
   var p0=localStorage.getItem("bg_pitch");                  // verschuiving -4..+4 (per psalm passend)
   if(sel){ var ix=(p0!==null ? +p0 : -2)+4; if(ix>=0 && ix<sel.options.length) sel.selectedIndex=ix; }   // nieuwe bezoekers: -2
   if(autoChk) autoChk.checked = localStorage.getItem("bg_autoplay")==="1";   // standaard uit
 }catch(e){}
 showTempo();
 function slotLen(){ return 0.47*Math.pow(1.08, 6-(+tempo.value)); }    // 1=traag .. 7=snel; factor 1,08 per stap; 7 dec. en 8 dec. telkens één stap trager
 function freq(m){ return 440*Math.pow(2,(m+(+sel.value)-baseM-69)/12); } // live transpose
 var IC_PLAY='<svg class="ic" viewBox="0 0 10 10" aria-hidden="true"><path d="M2 1l7 4-7 4z"/></svg>',
     IC_PAUSE='<svg class="ic" viewBox="0 0 10 10" aria-hidden="true"><path d="M2 1h2.2v8H2zM5.8 1H8v8H5.8z"/></svg>';
 function label(){
  if(zbtn){ var za=playing&&ZANG, ia=playing&&!ZANG;          // twee knoppen: vaste namen, alleen het teken wisselt
   btn.innerHTML=(ia?IC_PAUSE:IC_PLAY)+"Instrument"; zbtn.innerHTML=(za?IC_PAUSE:IC_PLAY)+"Zang";
   btn.setAttribute("aria-pressed",ia); zbtn.setAttribute("aria-pressed",za);
   btn.classList.toggle("playing",ia); zbtn.classList.toggle("playing",za);
   if(sel) sel.disabled=za; return; }                         // de toonhoogte van de opname ligt vast
  btn.innerHTML = playing ? IC_PAUSE+"Pauze" : IC_PLAY+(curIdx>0 ? "Verder" : "Zing mee");
  btn.classList.toggle("playing", playing); }
 function clearLit(){ if(lastEl>=0&&els[lastEl]) els[lastEl].classList.remove("lit"); }
 var userScroll=0;   // de gebruiker scrolt zelf: niet terugtrekken naar de oplichtende regel (8 s)
 ["wheel","touchmove"].forEach(function(t){ window.addEventListener(t,function(){ userScroll=Date.now(); },{passive:true}); });
 window.addEventListener("keydown",function(e){ if(/^(Arrow|Page|Home|End| )/.test(e.key)) userScroll=Date.now(); });
 function ensureVisible(node){ if(Date.now()-userScroll<8000) return; var r=node.getBoundingClientRect(),
   h=window.innerHeight||document.documentElement.clientHeight,
   toppad=(bar?bar.getBoundingClientRect().bottom:60)+12;
  if(r.top<toppad || r.bottom>h-24) node.scrollIntoView({block:"center"}); }
 function litNow(el){ if(el===lastEl) return; clearLit();
  if(el>=0&&els[el]){ els[el].classList.add("lit"); ensureVisible(els[el]); } lastEl=el; }
 var isel=D.getElementById("instrSel"), INS="ney";       // klank: standaard ney (Marco 9 dec.); keuze in het instellingenmenu
 try{ var i0=localStorage.getItem("bg_instr"); if(i0 && BG_INSTR.has(i0)) INS=i0; }catch(e){}   // keuze voor iedereen (Marco 10 dec.)
 // eigen zangopname (Marco 26 dec.): eigen knop "Zang" naast "Instrument" (#zangBtn, alleen op een pagina
 // met een opname); de andere knop indrukken wisselt op dezelfde plek in de tekst. ZANG = de laatst gebruikte knop
 var ZANG=false, aud=null, zbtn=D.getElementById("zangBtn");
 // Eén audio-element voor alle gezangen (window.__bgAud): Safari laat na een aantik alleen dat ene element vanzelf verder spelen
 function geluid(){ if(!window.__bgAud){ window.__bgAud=new Audio(); window.__bgAud.preload="none"; window.__bgAud.preservesPitch=true; } return window.__bgAud; }
 if(OPN) aud=geluid();
 function voorbij(){ return !!OPN.eind && aud.__van===OPN && aud.currentTime>=OPN.eind; }    // eind: op de leespagina's zonder doxologie
 function pakAud(){ if(aud.__van===OPN) return; aud.__van=OPN; aud.src=OPN.src;             // het element speelt nu dit gezang
  aud.onpause=function(){ if(ZANG && playing && aud.paused && !aud.ended) pause(); };        // koptelefoon, telefoontje
  aud.onerror=function(){ if(ZANG && playing) pause(); };
  aud.ontimeupdate=function(){ if(ZANG && voorbij()) finish(); };
  aud.onended=function(){ if(ZANG) finish(); }; }                                            // ook als het scherm uit is (dan geen stepUI)
 function ontgrendel(){ if(!autoChk || !autoChk.checked || window.__bgOpen) return; window.__bgOpen=true;   // bij een aantik: zang en
  var a=geluid(); if(!a.__van) a.load();                                                     // instrument mogen straks bij Autoplay allebei klinken
  if(!window.__bgAC) window.__bgAC=new (window.AudioContext||window.webkitAudioContext)(); window.__bgAC.resume(); }
 var AUTO=false;                                             // Autoplay begint met de zang als die er is (Marco 2 jan. 2027)
 function autoStart(){ ZANG=!!OPN; AUTO=true; playFrom(0); AUTO=false; }
 function zangTempo(){ if(aud) aud.playbackRate=aud.defaultPlaybackRate=0.47*Math.pow(1.08,2)/slotLen(); }   // stap 4 = zoals gezongen
 function tone(t,f,dur,vel){ BG_INSTR.play(ac,INS,t,f,dur,vel,voices); }
 function killVoices(){ voices.forEach(function(o){try{o.stop();}catch(e){}}); voices=[]; }
 function recompute(){ if(ZANG){ cum=OPN.t; total=OPN.d; durs=cum.map(function(t,k){ return (k+1<cum.length?cum[k+1]:total)-t; }); return; }
  var slot=slotLen(), acc=0, k; cum=[]; durs=[];
  for(k=0;k<seq.length;k++){ var r=seq[k][4];               // Marco 19 dec.: eerste klemtoon + 0,5 s (27 dec.: alleen Nederlands), Engels: slot 10% sneller
   cum.push(acc); durs.push(seq[k][2]*slot*(r==="e"?0.9:1)+(r==="o"?0.5:0)); acc+=durs[k]; } total=acc; }
 var nextIdx=0, AHEAD=window.__bgAhead||8, feed=null;                          // seconds of audio scheduled in advance
 var LEG=0.05;                                               // legato: a note overlaps the next a little
 var GAP=0.08;                                               // herhaalde noot: duidelijke onderbreking
 function tail(j){ var n=seq[j+1], c=seq[j][1]; if(!(n && n[1])) return -0.03;   // (crossfade), not before a breath
  return (n[1][0]===c[c.length-1] && (seq[j][3]||n[3])) ? -GAP : LEG; }   // herhaalde formulenoot: opnieuw aanzetten
 function schedule(from){ nextIdx=from; topUp(); }           // start scheduling at entry 'from'
 function topUp(){ if(ZANG) return; var slot=slotLen(), i=nextIdx, k, limit=ac.currentTime-startT+AHEAD;
  while(i<seq.length && cum[i]<limit){ var p=seq[i][1];     // only the next few seconds: a long
   if(p===null){ i++; continue; }                            // psalm would else start thousands of
   if(p.length===1){ var j=i, PL=BG_INSTR.pluck(INS);       // oscillators at once (mobile: silence)
     var again=PL && !seq[i][3] && i>0 && seq[i-1][1] && seq[i-1][1].length===1 && seq[i-1][1][0]===p[0];
     while(!seq[j][3] && j+1<seq.length && seq[j+1][1] && !seq[j+1][3] && seq[j+1][1].length===1
           && seq[j+1][1][0]===p[0]) j++;                    // recitatie: één doorlopende toon
     tone(startT+cum[i], freq(p[0]), (cum[j]+durs[j]-cum[i])+tail(j), again?0.72:1); i=j+1; }   // recitatie: één aanslag, die uitsterft
   else { var nn=p.length, lead=slot, lastStart=(nn-1)*lead, lastDur=durs[i]-lastStart;   // podatus
     if(lastDur<0.68*slot){ lead=durs[i]/nn; lastStart=(nn-1)*lead; lastDur=lead; }
     for(k=0;k<nn-1;k++) tone(startT+cum[i]+k*lead, freq(p[k]), lead+LEG);   // legato inside the neume
     tone(startT+cum[i]+lastStart, freq(p[nn-1]), lastDur+tail(i)); i++; } }
  nextIdx=i; }
 function stepUI(){ var e=ZANG ? aud.currentTime : ac.currentTime-startT, idx=-1, k;
  for(k=0;k<seq.length;k++){ if(e>=cum[k] && e<cum[k]+durs[k]){ idx=k; break; } }
  if(idx>=0){ curIdx=idx; litNow(seq[idx][0]); }
  if(playing) topUp();
  if(playing && (ZANG ? !aud.ended && !voorbij() : e<total+0.3)){ raf=requestAnimationFrame(stepUI); }
  else finish(); }
 function finish(){ if(!playing) return;                      // reached the end
  playing=false; curIdx=0; killVoices(); if(ZANG) aud.pause();
  if(raf)cancelAnimationFrame(raf); raf=null; clearLit(); lastEl=-1;
  if(LOOP){ playFrom(0); return; }                           // herhalen gaat voor Autoplay
  label(); songEnd(); }
 // herhaalknop (Marco 26 dec.): het hele gezang steeds opnieuw, instrument en zang; onthouden in bg_loop
 var LOOP=false, lbtn=D.getElementById("loopBtn");
 try{ LOOP=localStorage.getItem("bg_loop")==="1"; }catch(e){}
 if(lbtn){ lbtn.setAttribute("aria-pressed",LOOP);
  lbtn.addEventListener("click",function(){ LOOP=!LOOP; lbtn.setAttribute("aria-pressed",LOOP); save("bg_loop",LOOP?"1":"0"); }); }
 function playFrom(i){ H.start(); var bar=D.querySelector(".sing"); if(bar) bar.classList.add("on");
  if(ZANG){ zangFrom(i); return; } if(aud) aud.pause(); if(!ac) ac=window.__bgAC||(window.__bgAC=new (window.AudioContext||window.webkitAudioContext)()); ac.resume();
  killVoices(); if(raf)cancelAnimationFrame(raf); recompute();
  if(i<0||i>=seq.length) i=0; curIdx=i;
  startT=ac.currentTime+0.12-cum[i]; schedule(i);            // so entry i sounds now
  if(feed) clearInterval(feed);                              // keeps feeding when the tab is hidden
  feed=setInterval(function(){ if(playing){ topUp(); if(!ZANG && ac.currentTime-startT>=total+0.3) finish(); } else { clearInterval(feed); feed=null; } },1000);
  playing=true; label(); raf=requestAnimationFrame(stepUI); }
 function zangFrom(i){ killVoices(); if(raf)cancelAnimationFrame(raf); if(feed){ clearInterval(feed); feed=null; }
  recompute(); if(i<0||i>=seq.length) i=0; curIdx=i; pakAud(); zangTempo();
  var t=i ? cum[i] : 0, auto=AUTO;
  if(aud.readyState>=1) aud.currentTime=t;                   // op iOS kan springen pas als de opname geladen is
  else aud.addEventListener("loadedmetadata",function(){ if(aud.__van===OPN) aud.currentTime=t; },{once:true});
  playing=true; label(); raf=requestAnimationFrame(stepUI);
  var pr=aud.play(); if(pr) pr.catch(function(e){ if(!(ZANG && playing && aud.paused && aud.__van===OPN)) return;
   if(auto && e && e.name==="NotAllowedError"){ ZANG=false; playFrom(0); } else pause(); }); }   // de browser weigert de zang: dan het instrument
 function pause(){ killVoices(); if(aud) aud.pause(); if(raf)cancelAnimationFrame(raf); raf=null; playing=false;
  if(feed){ clearInterval(feed); feed=null; } label(); }
 btn.addEventListener("click", function(){ ontgrendel(); if(playing && !ZANG) pause(); else { ZANG=false; playFrom(curIdx); } });
 if(zbtn) zbtn.addEventListener("click", function(){ ontgrendel(); if(playing && ZANG) pause(); else { ZANG=true; playFrom(curIdx); } });
 var reTimer=null;                                           // live tempo change, coalesced
 if(tempo) tempo.addEventListener("input", function(){ showTempo(); save("bg_tempo",tempo.value);
   if(ZANG){ zangTempo(); return; }
   if(playing){ if(reTimer)clearTimeout(reTimer); reTimer=setTimeout(function(){ if(playing) playFrom(curIdx); },60); } });
 if(sel) sel.addEventListener("change", function(){ save("bg_pitch", sel.selectedIndex-4);  // live pitch
   if(playing) playFrom(curIdx); });
 if(isel) isel.addEventListener("change", function(){   // live van klank wisselen
   INS=isel.value; save("bg_instr",INS);
   if(playing && !ZANG) playFrom(curIdx); });
 if(autoChk) autoChk.addEventListener("change", function(){ save("bg_autoplay", autoChk.checked ? "1" : "0"); ontgrendel(); });
 // --- autoplay: na het einde verder met het volgende gezang, op dezelfde pagina geladen
 // (zodat de browser het geluid niet blokkeert, zoals bij een nieuwe pagina wel gebeurt) ---
 function songEnd(){ if(autoChk && autoChk.checked) setTimeout(H.volgende,1800); return; if(!autoChk || !autoChk.checked) return;
  var nx=D.querySelector(".pnav a.next"); if(!nx) return;
  btn.textContent="Volgende: "+(nx.title||"")+"…";
  setTimeout(function(){ if(!playing && autoChk.checked) loadNext(nx.href); },1800); }
 function loadNext(href,keep){ fetch(href).then(function(r){ if(!r.ok) throw 0; return r.text(); }).then(function(h){
   var d=new DOMParser().parseFromString(h,"text/html"), st=d.querySelector("head style");
   var pm=d.querySelector('meta[name="bg-pt"]');                // pointering (versimpeld / Palmer) zoals gekozen
   if(pm && !keep){ var pw="versimpeld"; try{ pw=localStorage.getItem("bg_pointering")||pw; }catch(e){}
    if(pw!==pm.getAttribute("content")){ loadNext(new URL(pm.getAttribute("data-ander"),href).href,true); return; } }
   var kz=d.querySelector(".keuze[data-key]"), w=null;          // onthouden keuze (toon / psalmgewijs) van het volgende gezang
   if(kz && !keep){ try{ if(localStorage.getItem("bg_keuze_aan")==="1") w=localStorage.getItem("bg_keuze_"+kz.getAttribute("data-key")); }catch(e){}
    var a=w && kz.querySelector('a[data-f="'+w+'"]:not(.on)');
    if(a){ loadNext(new URL(a.getAttribute("href"),href).href,true); return; } }
   if(st && D.querySelector("head style")) D.querySelector("head style").textContent=st.textContent;
   document.title=d.title; history.pushState({bg:1},"",href);
   document.body.innerHTML=d.body.innerHTML; window.scrollTo(0,0); window.__bgAutoGo=true;
   Array.prototype.forEach.call(document.body.querySelectorAll("script"),function(o){
    var s=document.createElement("script"); s.textContent=o.textContent; o.parentNode.replaceChild(s,o); });
  }).catch(function(){ location.href=href; }); }
 if(!window.__bgPop){ window.__bgPop=true;                   // terug-knop na autoplay: echte pagina
  window.addEventListener("popstate", function(){ location.reload(); }); }
 (function(){ var d=D.querySelector(".instel"); if(!d) return;          // instellingenmenu: sluit bij een klik ernaast of Esc
  document.addEventListener("click",function(e){ if(d.open && !d.contains(e.target)) d.open=false; });
  document.addEventListener("keydown",function(e){ if(e.key==="Escape") d.open=false; }); })();
 var notesChk=D.getElementById("showNotes");          // "Toon noten": aan = noten (standaard, Marco 9 dec.), uit = tekst
 function setView(v){ D.body.classList.remove("v-noten","v-klem","v-tekst");
   D.body.classList.add("v-"+v); if(notesChk) notesChk.checked=(v==="noten"); }
 var v0="noten"; try{ if(localStorage.getItem("bg_noten2")==="0") v0="tekst"; }catch(e){}
 setView(v0);
 if(notesChk) notesChk.addEventListener("change", function(){ setView(notesChk.checked ? "noten" : "tekst");
   save("bg_noten2", notesChk.checked ? "1" : "0"); });
 els.forEach(function(node, ix){ node.addEventListener("click", function(){   // click a word to jump
   var k=elToSeq[ix]; if(k===undefined) return; curIdx=k;
   if(playing){ playFrom(k); } else { litNow(ix); label(); } }); });
 if(window.__bgAutoGo){ window.__bgAutoGo=false; setTimeout(autoStart,400); }
 function voorkeuren(){ try{ var v;                           // een ander gezang op de pagina heeft een instelling veranderd
   if((v=localStorage.getItem("bg_tempo"))!==null && tempo){ tempo.value=v; showTempo(); }
   if((v=localStorage.getItem("bg_pitch"))!==null && sel && sel.options[+v+4]) sel.selectedIndex=+v+4;
   if((v=localStorage.getItem("bg_instr")) && BG_INSTR.has(v)) INS=v; if(isel) isel.value=INS;
   if(autoChk) autoChk.checked=localStorage.getItem("bg_autoplay")==="1";
   LOOP=localStorage.getItem("bg_loop")==="1"; if(lbtn) lbtn.setAttribute("aria-pressed",LOOP);
   setView(localStorage.getItem("bg_noten2")==="0"?"tekst":"noten"); }catch(e){} }
 voorkeuren();
 return { stop:function(){ if(playing) pause(); }, speel:autoStart, voorkeuren:voorkeuren, bezig:function(){ return playing; } };
};
// de gezangen op de leespagina: <section data-zang='["<meezing-pagina>", van, tot, doxologie]'> -> tekst met noten en speler
// (doxologie 0 = zonder)
(function(){
 var NAAR_NL=[["</svg>Sing along</button>", "</svg>Zing mee</button>"], ["aria-label=\"Repeat\" title=\"Repeat\"", "aria-label=\"Herhalen\" title=\"Herhalen\""], ["aria-label=\"Settings\" title=\"Settings\"", "aria-label=\"Instellingen\" title=\"Instellingen\""], ["<label class=\"trsel\">Pitch <", "<label class=\"trsel\">Toonhoogte <"], ["<label class=\"trsel instr\">Sound <", "<label class=\"trsel instr\">Klank <"], [">Ney (flute)<", ">Ney (fluit)<"], [">Lyre<", ">Lier<"], [">Organ (soft)<", ">Orgel (zacht)<"], [">Choir (aah)<", ">Koor (aah)<"], ["<label class=\"trsel\">Text <", "<label class=\"trsel\">Tekst <"], ["</span>Show notes</label>", "</span>Toon noten</label>"], ["</span>Autoplay: next chant</label>", "</span>Autoplay: volgend gezang</label>"], ["<div class=\"instel-thema\"><span>Display</span>", "<div class=\"instel-thema\"><span>Weergave</span>"], ["aria-label=\"Previous: ", "aria-label=\"Vorige: "], ["aria-label=\"Next: ", "aria-label=\"Volgende: "]];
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
   new Function(code.split('tone-staff').join(id).split("var s=document.createElement('script');s.src=python_options.osmd_src;s.onload=function(){renderScore(window.opensheetmusicdisplay);};document.head.appendChild(s);").join('BG_OSMD('+JSON.stringify(new URL(P,url).href)+',renderScore);'))(); }); }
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
