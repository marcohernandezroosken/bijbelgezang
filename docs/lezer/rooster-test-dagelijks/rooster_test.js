/* rooster_test.js — testversie van het nieuwe leesrooster (Marco 25 dec. 2026); gegevens en pagina's: tools/rooster_test.py.
 * Het kaartje heeft de vorm van het gewone kaartje Vandaag (tools/vandaag.js, vorm 1: dezelfde CSS), met de vakken Psalm van de week,
 * Zingen en Lezen in plaats van ochtend en avond. Duurt het rooster twee jaar (D.jaren), dan komt daar Lezen (optioneel) bij:
 * hetzelfde rooster, een half plan (precies een jaar) verder.
 * index.html = kaartje + overzicht; dag.html?n=<dag>&j=<jaar> = de hele lezing onder elkaar. Dit script staat vóór lezer.js, dat
 * daarna de hoofdstukken uit data-chs ophaalt. */
(function () {
  'use strict';
  var me = document.currentScript, ROOT = me.dataset.root, EN = me.dataset.site === 'en', D = window.BG_ROOSTER, N = D.dagen.length, JAAR = 365, TWEE = D.jaren === 2;
  var T = EN ? { today: 'Today', yest: 'Yesterday', tom: 'Tomorrow', prev: 'Previous day', next: 'Next day', opt: 'Read (optional)', optk: 'optional', plan: TWEE ? 'Bible in two years' : 'Bible in a year', day: 'day',
    week: 'Psalm of the week', sing: 'Sing', read: 'Read', all: 'Read everything in one go', alt: 'or open each part above on its own',
    begin: 'The schedule starts on {d}. This is the first day.', weer: 'second time', days: 'days', one: 'day', rooster: 'Schedule', en: 'English', bible: 'en/bible/', ps: 'en/psalms/psalm' }
    : { today: 'Vandaag', yest: 'Gisteren', tom: 'Morgen', prev: 'Vorige dag', next: 'Volgende dag', opt: 'Lezen (optioneel)', optk: 'optioneel', plan: TWEE ? 'Bijbel in twee jaar' : 'Bijbel in een jaar', day: 'dag',
      week: 'Psalm van de week', sing: 'Zingen', read: 'Lezen', all: 'Alles achter elkaar lezen', alt: 'of open hierboven elk onderdeel apart',
      begin: 'Het rooster begint op {d}. Dit is de eerste dag.', weer: 'tweede keer', days: 'dagen', one: 'dag', rooster: 'Rooster', en: 'Engels', bible: 'lezer/', ps: 'psalmen/psalm' };
  var BOEK = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" d="M12 6.5C10 5 7 4.6 3.5 5v13c3.5-.4 6.5 0 8.5 1.5 2-1.5 5-1.9 8.5-1.5V5C17 4.6 14 5 12 6.5zM12 6.5v13"/></svg>';
  var NOOT = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M9 17.5a3 3 0 1 1-2-2.83V5l11-2v12.5a3 3 0 1 1-2-2.83V7.4L9 8.7z"/></svg>';
  var WEEK = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M6 3h12v18l-6-4.5L6 21z"/></svg>';
  var S = 'font-family:system-ui,-apple-system,"Segoe UI",sans-serif;';
  // kaartje: gelijk aan tools/vandaag.js (vorm 1)
  var CSS = '' +
    '.vd{margin:1.1em auto 1.5em;max-width:40em;color:var(--ink,#26231f);line-height:1.4}' +
    '.vd a{color:var(--accent);text-decoration:none}.vd a:hover{text-decoration:underline}' +
    '.vd svg{width:1.05em;height:1.05em;vertical-align:-.15em;flex:none}' +
    '.vd .vd-en{' + S + 'font-size:.66em;color:var(--mute,#6b645a);border:1px solid rgba(var(--accent-rgb,140,43,31),.3);border-radius:999px;padding:.05em .45em;margin-left:.4em;vertical-align:.15em;white-space:nowrap}' +
    '.vd .vd-kop{display:flex;align-items:baseline;gap:.5em;flex-wrap:wrap;margin:0 0 .6em}' +
    '.vd .vd-kop h2{margin:0;font-size:1.15em;color:var(--accent);border:0;padding:0;text-transform:none;letter-spacing:0;text-align:left}' +
    '.vd .vd-kop small{color:var(--mute,#6b645a);font-size:.85em}' +
    '.vd .vd-nav{margin-left:auto;display:flex;gap:.35em}' +
    '.vd .vd-nav button{font:inherit;font-family:system-ui,sans-serif;font-size:.78em;cursor:pointer;background:none;color:var(--accent);' +
    'border:1px solid rgba(var(--accent-rgb,140,43,31),.45);border-radius:999px;padding:.15em .7em}' +
    '.vd .vd-nav button:hover{background:rgba(var(--accent-rgb,140,43,31),.08)}' +
    '.vd .vd-voet{display:flex;align-items:center;gap:.4em .8em;flex-wrap:wrap;margin-top:.8em;' + S + 'font-size:.82em;color:var(--mute,#6b645a)}' +
    '.vd .vd-knop{display:inline-block;font-weight:600;background:var(--accent);color:var(--paper,#fefefb)!important;border-radius:999px;padding:.5em 1.1em;text-decoration:none!important}' +
    '.vd .vd-rij{display:flex;align-items:center;gap:.55em;padding:.42em 0}' +
    '.vd .vd-rij svg{color:var(--mute,#6b645a);opacity:.8}' +
    '.vd .vd-dl{' + S + 'font-size:.72em;text-transform:uppercase;letter-spacing:.08em;color:var(--mute,#6b645a);display:flex;align-items:center;gap:.4em}' +
    '.vd .vd-dl svg{color:var(--accent);opacity:1;width:1.35em;height:1.35em}' +
    '.vd1{border:1px solid rgba(var(--accent-rgb,140,43,31),.3);border-radius:14px;padding:.9em 1em 1em}' +
    '.vd1 .vd-vakken{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,14em),1fr));gap:.7em}' +
    '.vd1 .vd-vak{background:rgba(var(--accent-rgb,140,43,31),.05);border-radius:10px;padding:.6em .8em .5em}' +
    '.vd1 .vd-vak .vd-dl{margin-bottom:.2em}' +
    '.vd1 .vd-rij+.vd-rij{border-top:1px solid rgba(var(--accent-rgb,140,43,31),.12)}' +
    '.vd1 .vd-week,.vd1.vd-twee .vd-zing{grid-column:1/-1}' +
    /* alleen in de testversie: dagpagina en overzicht */
    '.rt-nav{display:flex;justify-content:space-between;gap:.5em;margin:1em 0}' +
    '.rt-nav a{' + S + 'font-size:.82em;color:var(--accent);border:1px solid rgba(var(--accent-rgb),.45);border-radius:999px;padding:.4em .9em;text-decoration:none}' +
    '.rt-var{text-align:center;font-size:.9em}.rt-var a{color:var(--accent)}.rt-begin{text-align:center;font-style:italic;color:var(--mute)}.rt-datum{text-align:center;color:var(--mute);margin:-.3em 0 1.2em}' +
    '.rt-deel{max-width:40em;margin:.8em auto}.rt-deel a{color:var(--accent);text-decoration:none}.rt-deel a:hover{text-decoration:underline}' +
    '.rt-deel>summary{cursor:pointer;color:var(--accent);font-size:1.1em;padding:.3em 0}' +
    '.rt-deel table{width:100%;border-collapse:collapse;font-size:.9em}.rt-deel td{padding:.35em .4em;border-top:1px solid rgba(var(--accent-rgb),.15);vertical-align:top}' +
    '.rt-deel td:last-child{color:var(--mute);text-align:right}.rt-deel td.t{color:var(--mute);width:2.5em}.rt-w{margin:.2em 0}.rt-w>summary{cursor:pointer;padding:.25em 0}' +
    '.rt-w ol{list-style:none;margin:.2em 0 .8em;padding:0 0 0 1em;font-size:.9em}.rt-w li{padding:.25em 0}';
  var st = document.createElement('style'); st.textContent = CSS; document.head.appendChild(st);

  function esc(x) { return String(x).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function $(id) { return document.getElementById(id); }
  function lees(x) { x = x.split('-'); return new Date(+x[0], x[1] - 1, +x[2]); }
  function plus(d, k) { return new Date(d.getFullYear(), d.getMonth(), d.getDate() + k); }
  function tel(a, b) { return Math.round((Date.UTC(b.getFullYear(), b.getMonth(), b.getDate()) - Date.UTC(a.getFullYear(), a.getMonth(), a.getDate())) / 864e5); }
  function schrikkel(y) { return new Date(y, 1, 29).getMonth() === 1; }
  function ronde(j) { return ((j - START.getFullYear()) % D.jaren + D.jaren) % D.jaren; }     // 0 = eerste jaar van het rooster
  function dagnr(d) {                   // 1 januari = 1 (of 366); in een schrikkeljaar tellen 28 en 29 februari als dezelfde dag
    var j = d.getFullYear(), n = tel(new Date(j, 0, 1), d) + 1;
    return (schrikkel(j) && n > 59 ? n - 1 : n) + JAAR * ronde(j);
  }
  function datum(n, j) { n = (n - 1) % JAAR + 1; return new Date(j, 0, n + (schrikkel(j) && n > 59 ? 1 : 0)); }    // j = het jaar van dag n
  function optie(n) { return D.dagen[(n - 1 + N / 2) % N]; }
  var START = lees(D.start), MA = lees(D.maandag), NU = plus(new Date(), 0), BASIS = NU < START ? START : NU;
  function week(d) { return Math.max(0, Math.floor(tel(MA, d) / 7)); }              // elke maandag een nieuwe psalm
  function psalm(d) { return D.week[week(d) % D.week.length]; }
  function fmt(d, o) { return d.toLocaleDateString(EN ? 'en-GB' : 'nl-NL', o); }
  function boek(b) { return D.boek[b][EN ? 1 : 0]; }
  function groepen(l) {                 // hoofdstukken uit hetzelfde boek als één geheel, ook met een gat ertussen (Marco 26 dec.)
    var uit = [];
    l.forEach(function (c) {
      var v = uit[uit.length - 1];
      if (v && v.b === c[0]) v.h.push(c[1]); else uit.push({ b: c[0], h: [c[1]] });
    });
    return uit;
  }
  function reeks(h) {                   // 1, 2, 3, 5, 6 -> 1–3, 5–6
    var uit = [];
    h.forEach(function (c) { var v = uit[uit.length - 1]; if (v && +c === +v[1] + 1) v[1] = c; else uit.push([c, c]); });
    return uit.map(function (v) { return v[0] === v[1] ? v[0] : v[0] + '–' + v[1]; }).join(', ');
  }
  function naam(g) { return boek(g.b) + (D.boek[g.b][2] === 1 ? '' : ' ' + reeks(g.h)); }
  function lezing(x) { return groepen(x.l).map(naam).join('; '); }
  function lied(k) {
    var z = D.zang[k][EN ? 'en' : 'nl'];
    return '<a href="' + esc(ROOT + z[1]) + '">' + esc(z[0].replace(/ \(.*\)$/, '')) + '</a>' + (z[2] ? '<span class="vd-en">' + T.en + '</span>' : '');
  }
  function dagurl(n, j) { return 'dag.html?n=' + n + '&amp;j=' + j; }
  function vak(ic, kop, rijen, cls) {
    return '<div class="vd-vak' + (cls || '') + '"><div class="vd-dl">' + ic + kop + '</div>' +
      rijen.map(function (r) { return '<div class="vd-rij"><span>' + r + '</span></div>'; }).join('') + '</div>';
  }
  function zingen(x) { return vak(NOOT, T.sing, x.z.concat([x.c]).map(lied), ' vd-zing'); }
  function lezen(x, kop) {
    return vak(BOEK, kop || T.read, groepen(x.l).map(function (g) { return '<a href="' + ROOT + T.bible + g.b + '-' + g.h[0] + '.html">' + esc(naam(g)) + '</a>'; }));
  }
  function weekvak(d, cls) { return vak(WEEK, T.week, ['<a href="' + ROOT + T.ps + psalm(d) + '.html">Psalm ' + psalm(d) + '</a>'], cls); }

  function kaart(d) {
    var n = dagnr(d), x = D.dagen[n - 1], off = tel(NU, d), lang = fmt(d, { weekday: 'long', day: 'numeric', month: 'long' });
    var kop = off === 0 ? T.today : off === -1 ? T.yest : off === 1 ? T.tom : lang.charAt(0).toUpperCase() + lang.slice(1);
    var knop = function (k, t) { return '<button type="button" data-d="' + k + '">' + t + '</button>'; };
    $('rtKaart').innerHTML = (NU < START && tel(START, d) === 0 ? '<p class="rt-begin">' + esc(T.begin.replace('{d}', fmt(d, { day: 'numeric', month: 'long', year: 'numeric' }))) + '</p>' : '') +
      '<div class="vd vd1' + (TWEE ? ' vd-twee' : '') + '"><div class="vd-kop"><h2>' + esc(kop) + '</h2><small>' + (kop.toLowerCase() === lang.toLowerCase() ? '' : esc(lang) + ' · ') + T.plan + ', ' + T.day + ' ' + n + '</small><span class="vd-nav">' +
      (d > START ? knop(-1, '‹ ' + (off === 1 ? T.today : off === 0 ? T.yest : T.prev)) : '') + knop(1, (off === -1 ? T.today : off === 0 ? T.tom : T.next) + ' ›') + '</span></div>' +
      '<div class="vd-vakken">' + weekvak(d, ' vd-week') + zingen(x) + lezen(x) + (TWEE ? lezen(optie(n), T.opt) : '') + '</div>' +
      '<div class="vd-voet"><a class="vd-knop" href="' + dagurl(n, d.getFullYear()) + '">' + T.all + ' ›</a><span>' + T.alt + '</span></div></div>';
    $('rtKaart').querySelectorAll('button').forEach(function (b) { b.onclick = function () { kaart(plus(d, +b.dataset.d)); }; });
  }

  if ($('rtKaart')) {
    kaart(BASIS);
    var J = BASIS.getFullYear() - ronde(BASIS.getFullYear()), blok = [], gezien = {};          // één regel per boek; korte boeken kunnen een dag delen
    var NT = D.nt;
    D.dagen.forEach(function (x, i) {
      groepen(x.l).forEach(function (g) {
        var nt = NT.indexOf(g.b) >= 0, v = blok.filter(function (b) { return b.nt === nt; }).pop();       // OT en NT kunnen op dezelfde dag vallen
        if (v && v.b === g.b) { v.tot = i + 1; v.z = g.h[g.h.length - 1]; return; }
        blok.push({ b: g.b, nt: nt, van: i + 1, tot: i + 1, a: g.h[0], z: g.h[g.h.length - 1], weer: nt && gezien[g.b] });
        gezien[g.b] = true;
      });
    });
    var KORT = { day: 'numeric', month: 'short', year: 'numeric' };
    $('rtBoeken').innerHTML = '<table>' + blok.map(function (b) {
      var deel = b.b === '1-koningen' ? ' ' + b.a + '–' + b.z : '', n = b.tot - b.van + 1, r = b.van > JAAR ? 1 : 0;
      return '<tr><td class="t">' + (b.nt ? 'NT' : 'OT') + '</td><td><a href="' + dagurl(b.van, J + r) + '">' + esc(boek(b.b) + deel) + '</a>' +
        (b.weer ? ' <small>(' + T.weer + ')</small>' : '') + '</td><td>' + esc(fmt(datum(b.van, J + r), TWEE ? KORT : { day: 'numeric', month: 'short' })) + (TWEE ? ' (' + T.optk + ' ' + (J + 1 - r) + ')' : '') + ' · ' + n + ' ' + (n === 1 ? T.one : T.days) + '</td></tr>';
    }).join('') + '</table>';
    var weken = [];                      // per psalm van de week, van 1 januari tot en met 31 december (van het tweede jaar)
    for (var d = new Date(J, 0, 1); d.getFullYear() < J + D.jaren; d = plus(d, 1)) {
      if (!weken.length || week(d) !== weken[weken.length - 1].w) weken.push({ w: week(d), d: [] });
      weken[weken.length - 1].d.push(d);
    }
    $('rtWeken').innerHTML = weken.map(function (w) {
      var kort = function (x) { return fmt(x, TWEE ? KORT : { day: 'numeric', month: 'short' }); };
      return '<details class="rt-w"><summary>' + esc(kort(w.d[0]) + ' – ' + kort(w.d[w.d.length - 1])) + ' · Psalm ' + psalm(w.d[0]) + '</summary><ol>' + w.d.map(function (x) {
        var n = dagnr(x), y = D.dagen[n - 1];
        return '<li><a href="' + dagurl(n, x.getFullYear()) + '">' + esc(fmt(x, { weekday: 'short', day: 'numeric', month: 'short' })) + '</a>: ' +
          y.z.concat([y.c]).map(lied).join(' · ') + ' · <b>' + esc(lezing(y)) + '</b>' + (TWEE ? ' · ' + T.optk + ': ' + esc(lezing(optie(n))) : '') + '</li>';
      }).join('') + '</ol></details>';
    }).join('');
  }

  if ($('rtLied')) {
    var q = new URLSearchParams(location.search), n = +q.get('n') || dagnr(BASIS), j = +q.get('j');
    n = Math.min(Math.max(Math.round(n), 1), N);
    j = j || BASIS.getFullYear() - ronde(BASIS.getFullYear()) + Math.floor((n - 1) / JAAR);
    var x = D.dagen[n - 1], dt = datum(n, j), chs = [];
    var zet = function (l) {
      groepen(l).forEach(function (g) {
        g.h.forEach(function (h, i) { chs.push([g.b + '-' + h, i ? '' : naam(g)]); });
      });
    };
    zet(x.l);
    if (TWEE) {                          // de optionele lezing eronder, met een eigen kopje boven het eerste hoofdstuk
      st.textContent += '#plan .pldeel:nth-child(' + (chs.length + 1) + '){margin-top:3em;border-top:1px solid rgba(var(--accent-rgb),.3);padding-top:1.2em}' +
        '#plan .pldeel:nth-child(' + (chs.length + 1) + ')::before{content:"' + T.opt + '";display:block;text-align:center;' + S +
        'font-size:.8em;text-transform:uppercase;letter-spacing:.08em;color:var(--mute)}';
      zet(optie(n).l);
    }
    $('plan').dataset.chs = JSON.stringify(chs);
    $('rtTitel').textContent = lezing(x);
    $('rtLied').innerHTML = '<p class="rt-datum">' + esc(fmt(dt, { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' })) + ' · ' + T.day + ' ' + n + '</p>' +
      '<div class="vd vd1"><div class="vd-vakken">' + weekvak(dt) + zingen(x) + '</div></div>';
    document.querySelectorAll('.rt-nav').forEach(function (e) {
      e.innerHTML = '<a href="' + (n > 1 ? dagurl(n - 1, (n - 1) % JAAR ? j : j - 1) : dagurl(N, j - 1)) + '">‹ ' + T.prev + '</a><a href="index.html">' + T.rooster + '</a><a href="' +
        (n < N ? dagurl(n + 1, n % JAAR ? j : j + 1) : dagurl(1, j + 1)) + '">' + T.next + ' ›</a>';
      if (dt <= START) e.firstChild.style.visibility = 'hidden';
    });
    document.querySelectorAll('.taalknop a').forEach(function (a) { a.href = a.getAttribute('href') + '?n=' + n + '&j=' + j; });
  }
})();
