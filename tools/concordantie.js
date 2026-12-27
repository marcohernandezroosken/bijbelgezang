/* Volledige concordantie (docs/concordantie/index.html); gegevens: zie concordantie_vol.py */
(function(){
var uit=document.getElementById('cv-uit'),q=document.getElementById('cvq');
if(!uit)return;
var D,B,L,N,T=[],DEEL,alfabet=[],sleutel=[],lat=[],vormen=null,vormenBezig=null,boekTekst={};
var letter='α',filter='alle',STAP=300,VSTAP=100;
var esc=function(s){return String(s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});};
var tw=function(nl,en){return nl===en?nl:'<span class="l-nl" lang="nl">'+nl+'</span><span class="l-en" lang="en">'+en+'</span>';};
var get=function(n){return tw(n.toLocaleString('nl-NL'),n.toLocaleString('en-GB'));};
var naam=function(i){return L[i].charAt(0)==='='?L[i].slice(1):L[i];};
function kaal(s){return s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/ς|ϲ/g,'σ').replace(/[^α-ωϛϟ]/g,'');}
// Griekse letters -> Latijnse zoeksleutel; de invoer gaat door dezelfde versimpeling (ch/h/kh, y/u, ph/f, ê/e ...)
var LET={'α':'a','β':'b','γ':'g','δ':'d','ε':'e','ζ':'z','η':'e','θ':'t','ι':'i','κ':'k','λ':'l','μ':'m','ν':'n','ξ':'ks','ο':'o','π':'p',
'ρ':'r','σ':'s','τ':'t','υ':'u','φ':'f','χ':'k','ψ':'ps','ω':'o'};
function latijn(gr){return gr.replace(/γ(?=[γκχξ])/g,'ν').replace(/./g,function(c){return LET[c]||'';}).replace(/ou/g,'u');}
function latInvoer(s){return s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z]/g,'').replace(/ch|kh/g,'k')
.replace(/gg/g,'ng').replace(/gk/g,'nk').replace(/ph/g,'f').replace(/th/g,'t').replace(/x/g,'ks').replace(/y/g,'u').replace(/j/g,'i').replace(/c/g,'k').replace(/ou/g,'u').replace(/h/g,'');}

fetch('data/index.json').then(function(r){if(!r.ok)throw 0;return r.json();}).then(function(d){
D=d;B=d.boeken;L=d.lemma;N=new Uint32Array(L.length);DEEL=[];
var i,j,k;
for(i=0;i<L.length;i++)DEEL.push(new Uint32Array(d.delen.length));
// per boek: [lemmanummers van alle woorden, begin van elk vers]; -1 = geen woord
for(i=0;i<B.length;i++){var rs=d.tekst[i].split('\n'),ids=[],st=[0];
for(j=0;j<rs.length;j++){var ws=rs[j].split(' ');for(k=0;k<ws.length;k++){var n=ws[k]===''?-1:parseInt(ws[k],36);ids.push(n);
if(n>=0){N[n]++;DEEL[n][B[i][3]]++;}}st.push(ids.length);}
T.push([Int32Array.from(ids),st]);}
d.tekst=null;
for(i=0;i<L.length;i++){sleutel.push(kaal(naam(i)));lat.push(latijn(sleutel[i]));alfabet.push(i);}
alfabet.sort(function(a,b){return sleutel[a]<sleutel[b]?-1:sleutel[a]>sleutel[b]?1:L[a]<L[b]?-1:1;});
addEventListener('hashchange',route);
document.querySelector('.cv-zoek').addEventListener('submit',function(e){e.preventDefault();var a=uit.querySelector('.cv-lijst a');if(a&&q.value.trim())location.hash=a.getAttribute('href');});
var t;q.addEventListener('input',function(){clearTimeout(t);t=setTimeout(function(){if(location.hash)history.pushState(null,'',location.pathname+location.search);lijst();},120);});
route();
}).catch(function(){uit.innerHTML='<p class="cv-info">'+tw('De concordantie kon niet worden geladen. Vernieuw de pagina om het opnieuw te proberen.',
'The concordance could not be loaded. Reload the page to try again.')+'</p>';});

function route(){
var h='';try{h=decodeURIComponent(location.hash.slice(1)).normalize('NFC');}catch(e){}
if(h==='woordstudies'){var w=document.getElementById(h);w.open=true;lijst();w.scrollIntoView();return;}
var i=h?L.indexOf(h):-1;
if(i<0&&h)i=L.indexOf('='+h);
if(i>=0)woord(i);else lijst();}

function ot(i){var s=0;for(var k=0;k<5;k++)s+=DEEL[i][k];return s;}
function past(i){if(filter==='alle')return true;var o=ot(i),n=N[i]-o;
return filter==='lxx'?o>0&&!n:filter==='nt'?n>0&&!o:o>0&&n>0;}

function zoek(v){
var g=kaal(v),res=[],gez={},add=function(i){if(!gez[i]){gez[i]=1;res.push(i);}};
var vaak=function(a,b){return N[b]-N[a];};
if(g){
 var ex=[],be=[];
 for(var i=0;i<L.length;i++){if(sleutel[i]===g)ex.push(i);else if(sleutel[i].indexOf(g)===0)be.push(i);}
 ex.sort(vaak).forEach(add);
 if(vormen&&vormen[g])vormen[g].forEach(add);
 (D.ook&&Object.keys(D.ook)||[]).forEach(function(k){if(D.ook[k].split(' ').some(function(x){return kaal(x)===g;}))add(+k);});
 be.sort(vaak).forEach(add);
 if(!vormen&&!vormenBezig)vormenBezig=fetch('data/vormen.json').then(function(r){return r.json();}).then(function(d){vormen=d;if(!location.hash)lijst();}).catch(function(){vormenBezig=null;});
}else{
 var l=latInvoer(v),e=v.trim().toLowerCase(),a=[],b=[],c=[],d=[];
 var re=new RegExp('(^|[^a-z])'+e.replace(/[^a-z0-9 ]/g,'.')+'($|[^a-z])');
 for(var j=0;j<L.length;j++){
  if(l&&lat[j]===l)a.push(j);
  else if(e.length>1&&re.test(D.oms[j].toLowerCase()))b.push(j);
  else if(l.length>1&&lat[j].indexOf(l)===0)c.push(j);}
 [a,b,c].forEach(function(x){x.sort(vaak).forEach(add);});
}
return res;}

function rij(i){var o=ot(i),n=N[i]-o,t=[];
if(o)t.push('LXX '+get(o));if(n)t.push('NT '+get(n));if(!N[i])t.push(tw('alleen Rahlfs','Rahlfs only'));
return '<li><a href="#'+encodeURIComponent(L[i])+'"><b lang="grc">'+esc(naam(i))+'</b><span class="om" lang="en">'+esc(D.oms[i])+'</span><span class="n">'+t.join(' · ')+'</span></a></li>';}

function lijst(){
var v=q.value.trim(),ids,kop='';
if(v){ids=zoek(v).filter(past);}
else{ids=alfabet.filter(function(i){var z=L[i].charAt(0)==='=';return (letter==='='?z:!z&&sleutel[i].charAt(0)===letter)&&past(i);});}
if(!v){kop='<div class="cv-rij letters">'+'αβγδεζηθικλμνξοπρστυφχψω'.split('').map(function(c){
 return '<button type="button" data-l="'+c+'" aria-pressed="'+(c===letter)+'">'+c.toUpperCase()+'</button>';}).join('')+
 '<button type="button" data-l="=" aria-pressed="'+(letter==='=')+'">'+tw('Zonder lemma','No lemma')+'</button></div>';}
kop+='<div class="cv-rij filter">'+[['alle','Alle woorden','All words'],['lxx','Alleen in de Septuaginta','Only in the Septuagint'],
['nt','Alleen in het Nieuwe Testament','Only in the New Testament'],['beide','In beide','In both']].map(function(f){
 return '<button type="button" data-f="'+f[0]+'" aria-pressed="'+(f[0]===filter)+'">'+tw(f[1],f[2])+'</button>';}).join('')+'</div>';
kop+='<p class="cv-info">'+(ids.length?get(ids.length)+' '+(ids.length===1?tw('woord','word'):tw('woorden','words')):tw('Geen woord gevonden. Zoek op een Grieks woord, in Griekse of Latijnse letters, of op een Engelse betekenis.',
'No word found. Search for a Greek word, in Greek or Latin letters, or for an English meaning.'))+'</p>';
uit.innerHTML=kop+'<ul class="cv-lijst"></ul>';
var ul=uit.querySelector('ul'),n=0;
var meer=function(){ul.insertAdjacentHTML('beforeend',ids.slice(n,n+STAP).map(rij).join(''));n+=STAP;
 if(n<ids.length&&!uit.querySelector('.cv-meer')){var b=document.createElement('button');b.type='button';b.className='cv-meer';b.innerHTML=tw('Meer woorden','More words');b.onclick=meer;uit.appendChild(b);}
 else if(n>=ids.length){var x=uit.querySelector('.cv-meer');if(x)x.remove();}};
meer();
uit.querySelectorAll('[data-l]').forEach(function(b){b.onclick=function(){letter=b.dataset.l;lijst();};});
uit.querySelectorAll('[data-f]').forEach(function(b){b.onclick=function(){filter=b.dataset.f;lijst();};});}

// de verzen van een boek waar het woord in staat: [versnummer in het boek, [plaatsen in het vers]]
function plaatsen(i,b){var ids=T[b][0],st=T[b][1],r=[],v=0,laatst=-1;
for(var k=ids.indexOf(i);k>=0;k=ids.indexOf(i,k+1)){while(st[v+1]<=k)v++;if(v!==laatst){r.push([v,[]]);laatst=v;}r[r.length-1][1].push(k-st[v]);}
return r;}

function tekst(b){var s=B[b][0];return boekTekst[s]||(boekTekst[s]=fetch('data/'+s+'.json').then(function(r){if(!r.ok)throw 0;return r.json();}).catch(function(e){delete boekTekst[s];throw e;}));}

function vul(el,i,b){
if(el.dataset.klaar)return;el.dataset.klaar=1;
var pl=plaatsen(i,b),ul=document.createElement('ul');ul.className='cv-verzen';ul.innerHTML='<li class="cv-info">…</li>';el.appendChild(ul);
tekst(b).then(function(vs){ul.innerHTML='';var n=0;
 var meer=function(){var h='';pl.slice(n,n+VSTAP).forEach(function(p){
  var x=vs[p[0]],cv=x[0].split(':'),slug=B[b][0]+'-'+cv[0]+'.html#v'+cv[1];
  var ref=B[b][4]===1?(cv[1]==='0'?'':cv[1]):cv[0]+(cv[1]==='0'?'':':'+cv[1]);
  var gr=x[1].split(' ').map(function(w,k){if(p[1].indexOf(k)<0)return esc(w);
   var m=/^([^\u0370-\u03ff\u1f00-\u1fff]*)(.*?)([.,·;:!"»”)\]…]*)$/.exec(w);return m?esc(m[1])+'<b>'+esc(m[2])+'</b>'+esc(m[3]):'<b>'+esc(w)+'</b>';}).join(' ');
  var a=function(map,nm,t){return '<a class="ref" href="../'+map+'/'+slug+'">'+esc(nm)+(ref?' '+ref:'')+'</a>';};
  h+='<li><span class="gr"><span class="l-nl">'+a('lezer',B[b][1])+'</span><span class="l-en">'+a('en/bible',B[b][2])+'</span><span lang="grc">'+gr+'</span></span>'+(x[2]?'<span class="en" lang="en">'+esc(x[2])+'</span>':'')+'</li>';});
  ul.insertAdjacentHTML('beforeend',h);n+=VSTAP;var o=el.querySelector('.cv-meer');if(o)o.remove();
  if(n<pl.length){var k=document.createElement('button');k.type='button';k.className='cv-meer';k.innerHTML=tw('Meer verzen','More verses')+' ('+get(pl.length-n)+')';k.onclick=meer;el.appendChild(k);}};
 meer();
}).catch(function(){delete el.dataset.klaar;ul.innerHTML='<li class="cv-info">'+tw('De verzen konden niet worden geladen. Klap het boek dicht en weer open.','The verses could not be loaded. Close the book and open it again.')+'</li>';
 el.addEventListener('toggle',function f(){if(!el.open){ul.remove();el.removeEventListener('toggle',f);}});});}

function woord(i){
var per=D.delen.map(function(){return[];}),verzen=0,b;
for(b=0;b<B.length;b++){var pl=plaatsen(i,b);if(!pl.length)continue;
 var n=0;pl.forEach(function(p){n+=p[1].length;});verzen+=pl.length;per[B[b][3]].push([b,n]);}
var open=verzen<=40,h='<p><button type="button" class="cv-terug">‹ '+tw('Alle woorden','All words')+'</button></p>'+
'<h2 class="cv-lemma" lang="grc">'+esc(naam(i))+'</h2>'+(D.oms[i]?'<p class="cv-oms" lang="en">'+esc(D.oms[i])+'</p>':'')+
'<p class="cv-info">'+(N[i]?get(N[i])+' × '+tw('in '+get(verzen)+(verzen===1?' vers':' verzen'),'in '+get(verzen)+(verzen===1?' verse':' verses')):tw('Alleen in de tekst van Rahlfs','Only in Rahlfs’ text'))+
(L[i].charAt(0)==='='?' · '+tw('geen lemma gevonden: dit is de vorm in de tekst','no lemma found: this is the form in the text'):'')+
(D.ook[i]?' · '+tw('ook','also')+': <span lang="grc">'+esc(D.ook[i].replace(/ /g,', '))+'</span>':'')+
(D.studie[i]?' · <a href="'+D.studie[i]+'.html">'+tw('Woordstudie','Word study')+'</a>':'')+
(L[i].charAt(0)==='='?'':' · <a href="https://logeion.uchicago.edu/'+encodeURIComponent(L[i])+'">'+tw('Woordenboek (Logeion)','Dictionary (Logeion)')+'</a>')+'</p>'+(D.gids&&D.gids[i]||'');
per.forEach(function(bs,d){if(!bs.length)return;
 h+='<details class="cv-deel"'+(open?' open':'')+'><summary>'+tw(D.delen[d][1],D.delen[d][2])+'<span class="n">'+get(DEEL[i][d])+'</span></summary>'+
 bs.map(function(x){return '<details class="cv-boek" data-b="'+x[0]+'"'+(open?' open':'')+'><summary>'+tw(esc(B[x[0]][1]),esc(B[x[0]][2]))+'<span class="n">'+get(x[1])+'</span></summary></details>';}).join('')+'</details>';});
var r=D.alleen[i];
if(r){var tot=0,s=r.map(function(x){var vs=x[1].split(' ');tot+=vs.length;var nm=x[0]<0?D.rahlfs[-1-x[0]]:[B[x[0]][1],B[x[0]][2]];return tw(esc(nm[0]),esc(nm[1]))+' '+vs.join(', ');}).join('; ');
 h+='<details class="cv-deel"'+(N[i]?'':' open')+'><summary>'+tw('Alleen in de tekst van Rahlfs','Only in Rahlfs’ text')+'<span class="n">'+get(tot)+'</span></summary><p class="cv-rahlfs">'+s+'</p></details>';}
uit.innerHTML=h;
uit.querySelector('.cv-terug').onclick=function(){history.pushState(null,'',location.pathname+location.search);lijst();};
uit.querySelectorAll('.cv-boek').forEach(function(el){var f=function(){if(el.open)vul(el,i,+el.dataset.b);};el.addEventListener('toggle',f);f();});
document.getElementById('cv').scrollIntoView({block:'start'});
document.title=naam(i)+' — Concordantie';}
addEventListener('popstate',function(){if(D)route();});
})();
