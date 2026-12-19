/* vandaag.js — het kaartje "Vandaag" (Bijbel in een jaar) op de beginpagina's van het Psalmboek en de Bijbel, Nederlands
 * en Engels (Marco 19 dec. 2026: kleiner en korter; eerst de lezingen en de gezangen, dan een knop naar alle lezingen).
 * Bron: tools/vandaag.js, gekopieerd naar docs/lezer/vandaag.js door lezer.py.
 * Gebruik: <div id="vandaag"></div><script src="<docs>/lezer/vandaag.js" data-root="<pad naar docs/>" data-site="nl|en"></script>
 * Drie vormen ter keuze (KAART): 1 = kaartje, 2 = smalle balk, 3 = datumblok; ?kaart=1|2|3 achter de URL om te vergelijken.
 */
(function () {
  'use strict';
  var me = document.currentScript, ROOT = me.dataset.root || '', SITE = me.dataset.site === 'en' ? 'en' : 'nl';
  var KAART = 1;
  var q = /[?&]kaart=([123])/.exec(location.search);
  if (q) KAART = +q[1];
  var T = {
    nl: { today: 'Vandaag', plan: 'Bijbel in een jaar', day: 'dag', read: 'Lezen', sing: 'Zingen', all: 'Alle lezingen van vandaag',
      open: 'Lees', en: 'Engels', page: 'lezer/plan/dag-', bible: 'lezer/' },
    en: { today: 'Today', plan: 'Bible in a year', day: 'day', read: 'Read', sing: 'Sing', all: 'All readings for today',
      open: 'Read', en: 'English', page: 'en/bible/plan/day-', bible: 'en/bible/' }
  }[SITE];
  var CSS = '' +
    '.vd{font-family:inherit;margin:1.1em auto 1.4em;max-width:40em;color:var(--ink,#26231f)}' +
    '.vd a{color:var(--accent)}.vd .vd-nw{white-space:nowrap}.vd .vd-en{font-size:.7em;color:var(--mute,#6b645a);border:1px solid rgba(var(--accent-rgb,140,43,31),.3);border-radius:999px;padding:0 .4em;margin-left:.25em;vertical-align:.1em}' +
    '.vd .vd-k{color:var(--mute,#6b645a);font-family:system-ui,-apple-system,"Segoe UI",sans-serif;font-size:.72em;text-transform:uppercase;letter-spacing:.08em;margin-right:.45em}' +
    '.vd .vd-knop{display:inline-block;text-decoration:none;font-family:system-ui,-apple-system,"Segoe UI",sans-serif;font-size:.8em;font-weight:600;' +
    'background:var(--accent);color:var(--paper,#fefefb);border-radius:999px;padding:.38em 1em}' +
    /* 1: kaartje */
    '.vd1{border:1px solid rgba(var(--accent-rgb,140,43,31),.3);border-radius:12px;padding:.8em 1em .9em}' +
    '.vd1 h2{margin:0 0 .4em;font-size:1em;font-weight:700;color:var(--accent);border:0;padding:0;text-transform:none;letter-spacing:0;text-align:left}' +
    '.vd1 h2 small{font-weight:400;color:var(--mute,#6b645a);margin-left:.4em;font-size:.85em}' +
    '.vd1 p{margin:.15em 0;line-height:1.5}.vd1 .vd-voet{margin-top:.65em}' +
    /* 2: smalle balk */
    '.vd2{display:flex;align-items:center;gap:.4em 1em;flex-wrap:wrap;background:rgba(var(--accent-rgb,140,43,31),.07);border-left:3px solid var(--accent);' +
    'border-radius:0 8px 8px 0;padding:.55em .9em;font-size:.95em;line-height:1.45}' +
    '.vd2 .vd-tekst{flex:1 1 18em}.vd2 b{color:var(--accent)}.vd2 .vd-sep{color:var(--mute,#6b645a);margin:0 .3em}' +
    /* 3: datumblok */
    '.vd3{display:flex;gap:1em;align-items:stretch;border:1px solid rgba(var(--accent-rgb,140,43,31),.25);border-radius:12px;overflow:hidden}' +
    '.vd3 .vd-dat{flex:0 0 5.2em;background:var(--accent);color:var(--paper,#fefefb);display:flex;flex-direction:column;align-items:center;justify-content:center;' +
    'padding:.6em .3em;text-align:center;font-family:system-ui,-apple-system,"Segoe UI",sans-serif;line-height:1.1}' +
    '.vd3 .vd-dat b{font-size:1.7em;font-family:Georgia,serif}.vd3 .vd-dat span{font-size:.72em;text-transform:uppercase;letter-spacing:.08em}' +
    '.vd3 .vd-dat small{font-size:.62em;opacity:.85;margin-top:.35em}' +
    '.vd3 .vd-in{flex:1;padding:.65em .9em .7em 0}.vd3 p{margin:.12em 0;line-height:1.45}.vd3 .vd-voet{margin-top:.5em}' +
    '.vd3 .vd-voet a{text-decoration:none;font-family:system-ui,-apple-system,"Segoe UI",sans-serif;font-size:.85em;font-weight:600}';

  function esc(x) { return String(x).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function dagnr(d) {               // 1 januari = 1; in een schrikkeljaar tellen 28 en 29 februari als dezelfde dag
    var y = d.getFullYear(), n = Math.round((new Date(y, d.getMonth(), d.getDate()) - new Date(y, 0, 1)) / 864e5) + 1;
    if (new Date(y, 1, 29).getMonth() === 1 && n > 59) n--;
    return Math.min(n, 365);
  }
  function lezingen(d, lijst) {      // [[slug, h], ...] -> links, opeenvolgende hoofdstukken samen (Genesis 1–3)
    var out = [], cur = null;
    lijst.forEach(function (x) {
      if (cur && cur.s === x[0]) cur.b = x[1]; else { cur = { s: x[0], a: x[1], b: x[1] }; out.push(cur); }
    });
    return out.map(function (g) {
      var b = d.boek[g.s], naam = b ? b[SITE === 'en' ? 1 : 0] : g.s, een = b && b[2] === 1;
      return '<a class="vd-nw" href="' + esc(ROOT + T.bible + g.s + '-' + g.a + '.html') + '">' + esc(naam + (een ? '' : ' ' + g.a + (g.b !== g.a ? '–' + g.b : ''))) + '</a>';
    });
  }
  function zang(d, k) {
    var z = d.zang[k][SITE];
    return '<span class="vd-nw"><a href="' + esc(ROOT + z[1]) + '">' + esc(z[0].replace(/ \(.*\)$/, '')) + '</a>' + (z[2] ? '<span class="vd-en">' + esc(T.en) + '</span>' : '') + '</span>';
  }
  function maak(box, d, n) {
    var x = d.dagen[n - 1], nu = new Date();
    var lees = lezingen(d, x.n).concat(lezingen(d, x.o)).join('; ');
    var zing = [x.c].concat(x.z).map(function (k) { return zang(d, k); }).join(' · ');
    var pag = esc(ROOT + T.page + n + '.html');
    var datum = '';
    try { datum = nu.toLocaleDateString(SITE === 'en' ? 'en-GB' : 'nl-NL', { day: 'numeric', month: 'long' }); } catch (e) { }
    var h;
    if (KAART === 2) {
      h = '<div class="vd vd2"><div class="vd-tekst"><b>' + esc(T.today) + '</b><span class="vd-sep">·</span>' + lees +
        '<span class="vd-sep">·</span>' + zing + '</div><a class="vd-knop" href="' + pag + '">' + esc(T.open) + ' ›</a></div>';
    } else if (KAART === 3) {
      var dg = '', mnd = '';
      try { dg = nu.getDate(); mnd = nu.toLocaleDateString(SITE === 'en' ? 'en-GB' : 'nl-NL', { month: 'short' }).replace('.', ''); } catch (e) { }
      h = '<div class="vd vd3"><div class="vd-dat"><b>' + esc(dg) + '</b><span>' + esc(mnd) + '</span><small>' + esc(T.day) + ' ' + n + '</small></div>' +
        '<div class="vd-in"><p><span class="vd-k">' + esc(T.read) + '</span>' + lees + '</p><p><span class="vd-k">' + esc(T.sing) + '</span>' + zing + '</p>' +
        '<p class="vd-voet"><a href="' + pag + '">' + esc(T.all) + ' ›</a></p></div></div>';
    } else {
      h = '<div class="vd vd1"><h2>' + esc(T.today) + '<small>' + esc(datum) + ' · ' + esc(T.plan) + ', ' + esc(T.day) + ' ' + n + '</small></h2>' +
        '<p><span class="vd-k">' + esc(T.read) + '</span>' + lees + '</p><p><span class="vd-k">' + esc(T.sing) + '</span>' + zing + '</p>' +
        '<p class="vd-voet"><a class="vd-knop" href="' + pag + '">' + esc(T.all) + ' ›</a></p></div>';
    }
    box.innerHTML = h;
  }
  var box = document.getElementById('vandaag');
  if (!box) return;
  var st = document.createElement('style'); st.textContent = CSS; document.head.appendChild(st);
  fetch(ROOT + 'lezer/jaarplan.json').then(function (r) { return r.json(); })
    .then(function (d) { maak(box, d, dagnr(new Date())); }).catch(function () { });
})();
