/* rooster_test.js — testversie van het nieuwe leesrooster (Marco 25 dec. 2026); gegevens en pagina's: tools/rooster_test.py.
 * Volgorde per dag: memoriseren (psalm van de week), zingen (OT-lied, dan NT-lied, zonder dat erbij te zeggen), lezing. Geen ochtend/avond.
 * index.html = kaartje van vandaag + overzicht; dag.html?n=<dag> = de hele lezing onder elkaar. Dit script staat vóór lezer.js,
 * dat daarna de hoofdstukken uit data-chs ophaalt. */
(function () {
  'use strict';
  var me = document.currentScript, ROOT = me.dataset.root, EN = me.dataset.site === 'en', D = window.BG_ROOSTER, N = D.dagen.length;
  var T = EN ? { today: 'Today', day: 'day', of: 'of', week: 'Week', dev: 'Memorise', devx: 'psalm of the week', sing: 'Sing',
    read: 'Reading', open: 'Open the reading', prev: 'Previous day', next: 'Next day', begin: 'The schedule starts on {d}. Below is the first day.', weer: 'second time', days: 'days', one: 'day', all: 'Schedule', en: 'English', map: 'en/bible/' }
    : { today: 'Vandaag', day: 'dag', of: 'van', week: 'Week', dev: 'Memoriseren', devx: 'psalm van de week', sing: 'Zingen',
      read: 'Lezing', open: 'Open de lezing', prev: 'Vorige dag', next: 'Volgende dag', begin: 'Het rooster begint op {d}. Hieronder staat de eerste dag.', weer: 'tweede keer', days: 'dagen', one: 'dag', all: 'Rooster', en: 'Engels', map: 'lezer/' };
  var CSS = '.rt{margin:1.1em auto 1.5em;max-width:36em;border:1px solid rgba(var(--accent-rgb),.3);border-radius:14px;padding:1em 1.1em 1.1em}' +
    '.rt a,.rt-lied a,.rt-deel a{color:var(--accent);text-decoration:none}.rt a:hover,.rt-lied a:hover,.rt-deel a:hover{text-decoration:underline}' +
    '.rt h2{margin:0;font-size:1.2em;color:var(--accent);border:0;padding:0;text-align:left;text-transform:none;letter-spacing:0}' +
    '.rt-sub,.rt-l{font-family:system-ui,-apple-system,"Segoe UI",sans-serif;font-size:.8em;color:var(--mute)}' +
    '.rt-sub{margin:.1em 0 .8em}.rt-r{padding:.5em 0;border-top:1px solid rgba(var(--accent-rgb),.15)}.rt-l{display:block}' +
    '.rt-dev{background:rgba(var(--accent-rgb),.07);border-radius:10px;padding:.6em .8em;margin-bottom:.6em}.rt-dev+.rt-r{border-top:0}' +
    '.rt-z{padding:.12em 0}.rt-les{font-size:1.15em}.rt-en{font:.68em system-ui,sans-serif;color:var(--mute);border:1px solid rgba(var(--accent-rgb),.3);border-radius:999px;padding:.05em .45em;margin-left:.4em}' +
    '.rt-voet{display:flex;gap:.5em;flex-wrap:wrap;align-items:center;margin-top:.8em}' +
    '.rt-k{font:600 .85em system-ui,sans-serif;background:var(--accent);color:var(--paper)!important;border-radius:999px;padding:.55em 1.1em}' +
    '.rt-voet button,.rt-nav a{font:.82em system-ui,sans-serif;cursor:pointer;background:none;color:var(--accent);border:1px solid rgba(var(--accent-rgb),.45);border-radius:999px;padding:.4em .9em;text-decoration:none}' +
    '.rt-nav{display:flex;justify-content:space-between;gap:.5em;margin:1em 0}.rt-begin{text-align:center;font-style:italic;color:var(--mute)}' +
    '.rt-lied{max-width:36em;margin:0 auto 1.5em}.rt-datum{text-align:center;color:var(--mute);margin:-.3em 0 1.2em}' +
    '.rt-deel{max-width:40em;margin:.8em auto}.rt-deel>summary{cursor:pointer;color:var(--accent);font-size:1.1em;padding:.3em 0}' +
    '.rt-deel table{width:100%;border-collapse:collapse;font-size:.9em}.rt-deel td{padding:.35em .4em;border-top:1px solid rgba(var(--accent-rgb),.15);vertical-align:top}' +
    '.rt-deel td:last-child{color:var(--mute);text-align:right}.rt-deel td.t{color:var(--mute);width:2.5em}.rt-w{margin:.2em 0}.rt-w>summary{cursor:pointer;padding:.25em 0}' +
    '.rt-w ol{list-style:none;margin:.2em 0 .8em;padding:0 0 0 1em;font-size:.9em}.rt-w li{padding:.25em 0}';
  var st = document.createElement('style'); st.textContent = CSS; document.head.appendChild(st);

  function esc(x) { return String(x).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function $(id) { return document.getElementById(id); }
  var s = D.start.split('-'), nu = new Date();
  function dagnr(y, m, d) { return Math.round(Date.UTC(y, m, d) / 864e5); }     // UTC: geen last van zomertijd
  var verschil = dagnr(nu.getFullYear(), nu.getMonth(), nu.getDate()) - dagnr(+s[0], s[1] - 1, +s[2]);
  var ronde = Math.max(0, Math.floor(verschil / N)), VANDAAG = verschil < 0 ? 1 : verschil % N + 1;
  function datum(n) { return new Date(+s[0], s[1] - 1, +s[2] + ronde * N + n - 1); }
  function fmt(d, o) { return d.toLocaleDateString(EN ? 'en-GB' : 'nl-NL', o); }
  function lang(n) { return fmt(datum(n), { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' }); }
  function kort(n) { return fmt(datum(n), { day: 'numeric', month: 'short', year: 'numeric' }); }
  function boek(b) { return D.boek[b][EN ? 1 : 0]; }
  function groepen(l) {                 // opeenvolgende hoofdstukken als één geheel (Marco 21 dec.)
    var uit = [];
    l.forEach(function (c) {
      var v = uit[uit.length - 1];
      if (v && v[0] === c[0] && +c[1] === +v[2] + 1) v[2] = c[1]; else uit.push([c[0], c[1], c[1]]);
    });
    return uit;
  }
  function naam(g) { return boek(g[0]) + (D.boek[g[0]][2] === 1 ? '' : ' ' + g[1] + (g[2] !== g[1] ? '–' + g[2] : '')); }
  function lezing(x) { return groepen(x.l).map(naam).join('; '); }
  function lied(k) {
    var z = D.zang[k][EN ? 'en' : 'nl'];
    return '<a href="' + esc(ROOT + z[1]) + '">' + esc(z[0].replace(/ \(.*\)$/, '')) + '</a>' + (z[2] ? '<span class="rt-en">' + T.en + '</span>' : '');
  }
  function memoriseren(x) { return '<a href="' + ROOT + (EN ? 'en/psalms/' : 'psalmen/') + 'psalm' + x.w + '.html">Psalm ' + x.w + '</a>'; }
  function rij(l, h, c) { return '<div class="' + (c || 'rt-r') + '"><span class="rt-l">' + l + '</span>' + h + '</div>'; }
  function liederen(x) {
    return rij('<b>' + T.dev + '</b> · ' + T.devx, memoriseren(x), 'rt-dev') +
      rij('<b>' + T.sing + '</b>', x.z.concat([x.c]).map(function (k) { return '<div class="rt-z">' + lied(k) + '</div>'; }).join(''));
  }
  function om(n) { return (n - 1 + N) % N + 1; }
  function plek(n) { return T.week + ' ' + Math.ceil(n / 7) + ' · ' + T.day + ' ' + n + ' ' + T.of + ' ' + N; }

  function kaart(n) {
    var x = D.dagen[n - 1], h = '';
    if (verschil < 0) h = '<p class="rt-begin">' + esc(T.begin.replace('{d}', lang(1))) + '</p>';
    var d = lang(n);
    h += '<div class="rt"><h2>' + esc(verschil >= 0 && n === VANDAAG ? T.today : d.charAt(0).toUpperCase() + d.slice(1)) + '</h2><p class="rt-sub">' +
      (verschil >= 0 && n === VANDAAG ? esc(d) + ' · ' : '') + plek(n) + '</p>' + liederen(x) +
      rij('<b>' + T.read + '</b>', '<a class="rt-les" href="dag.html?n=' + n + '">' + esc(lezing(x)) + '</a>') +
      '<div class="rt-voet"><a class="rt-k" href="dag.html?n=' + n + '">' + T.open + ' ›</a><button type="button" data-d="-1">‹ ' + T.prev +
      '</button><button type="button" data-d="1">' + T.next + ' ›</button></div></div>';
    $('rtKaart').innerHTML = h;
    $('rtKaart').querySelectorAll('button').forEach(function (b) { b.onclick = function () { kaart(om(n + (+b.dataset.d))); }; });
  }

  if ($('rtKaart')) {
    kaart(VANDAAG);
    var blok = [], gezien = {};          // één regel per boek; korte boeken kunnen een dag delen
    D.dagen.forEach(function (x, i) {
      groepen(x.l).forEach(function (g) {
        var v = blok[blok.length - 1];
        if (v && v.b === g[0]) { v.tot = i + 1; v.z = g[2]; return; }
        blok.push({ b: g[0], t: x.t, van: i + 1, tot: i + 1, a: g[1], z: g[2], weer: x.t === 'n' && gezien[g[0]] });
        gezien[g[0]] = true;
      });
    });
    $('rtBoeken').innerHTML = '<table>' + blok.map(function (b) {
      var deel = b.b === '1-koningen' ? ' ' + b.a + '–' + b.z : '', n = b.tot - b.van + 1;
      return '<tr><td class="t">' + (b.t === 'n' ? 'NT' : 'OT') + '</td><td><a href="dag.html?n=' + b.van + '">' + esc(boek(b.b) + deel) + '</a>' +
        (b.weer ? ' <small>(' + T.weer + ')</small>' : '') + '</td><td>' + esc(kort(b.van)) + ' · ' + n + ' ' + (n === 1 ? T.one : T.days) + '</td></tr>';
    }).join('') + '</table>';
    var w = '';
    for (var i = 0; i < N; i += 7) {
      w += '<details class="rt-w"><summary>' + T.week + ' ' + (i / 7 + 1) + ' · ' + esc(kort(i + 1)) + ' · ' + T.dev + ': Psalm ' + D.dagen[i].w + '</summary><ol>' +
        D.dagen.slice(i, i + 7).map(function (x, j) {
          return '<li><a href="dag.html?n=' + (i + j + 1) + '">' + esc(fmt(datum(i + j + 1), { weekday: 'short', day: 'numeric', month: 'short' })) + '</a>: ' +
            x.z.map(lied).join(' · ') + ' · ' + lied(x.c) + ' · <b>' + esc(lezing(x)) + '</b></li>';
        }).join('') + '</ol></details>';
    }
    $('rtWeken').innerHTML = w;
  }

  if ($('rtLied')) {
    var q = /[?&]n=(\d+)/.exec(location.search), n = q ? om(+q[1]) : VANDAAG, x = D.dagen[n - 1], chs = [];
    groepen(x.l).forEach(function (g) {
      var van = x.l.findIndex(function (c) { return c[0] === g[0] && c[1] === g[1]; });
      x.l.slice(van, van + (g[2] - g[1] || 0) + 1).forEach(function (c, i) { chs.push([c[0] + '-' + c[1], i ? '' : naam(g)]); });
    });
    $('plan').dataset.chs = JSON.stringify(chs);
    $('rtTitel').textContent = lezing(x);
    $('rtLied').innerHTML = '<p class="rt-datum">' + esc(lang(n)) + '<br><small>' + plek(n) + '</small></p><div class="rt-lied">' + liederen(x) + '</div>';
    document.querySelectorAll('.rt-nav').forEach(function (e) {
      e.innerHTML = '<a href="?n=' + om(n - 1) + '">‹ ' + T.prev + '</a><a href="index.html">' + T.all + '</a><a href="?n=' + om(n + 1) + '">' + T.next + ' ›</a>';
    });
    document.querySelectorAll('.taalknop a').forEach(function (a) { a.href = a.getAttribute('href') + '?n=' + n; });
  }
})();
