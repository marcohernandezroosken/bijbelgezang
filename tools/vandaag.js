/* vandaag.js — het kaartje "Vandaag" (Bijbel in een jaar) op de beginpagina's van het Psalmboek en de Bijbel, Nederlands
 * en Engels. Bron: tools/vandaag.js, gekopieerd naar docs/lezer/vandaag.js door lezer.py.
 * Marco 19 dec. 2026: kort; elk hoofdstuk en elk gezang op een eigen rij; zichtbaar dat het Nieuwe Testament met de
 * canticle bij de ochtend hoort en het Oude Testament met de psalm bij de avond, en dat alles ook achter elkaar kan
 * (knop naar de dagpagina met alle teksten).
 * Gebruik: <div id="vandaag"></div><script src="<docs>/lezer/vandaag.js" data-root="<pad naar docs/>" data-site="nl|en"></script>
 * Drie vormen ter keuze (KAART): 1 = twee vakken, 2 = tijdlijn, 3 = lijst; ?kaart=1|2|3 achter de URL om te vergelijken.
 */
(function () {
  'use strict';
  var me = document.currentScript, ROOT = me.dataset.root || '', SITE = me.dataset.site === 'en' ? 'en' : 'nl';
  var KAART = 1;
  var q = /[?&]kaart=([123])/.exec(location.search);
  if (q) KAART = +q[1];
  var T = {
    nl: { today: 'Vandaag', yest: 'Gisteren', tom: 'Morgen', prev: 'Vorige dag', next: 'Volgende dag', plan: 'Bijbel in een jaar', day: 'dag', morning: 'Ochtend', evening: 'Avond', nt: 'Nieuwe Testament',
      ot: 'Oude Testament', read: 'lezing', song: 'gezang', all: 'Alles achter elkaar lezen', alt: 'of open hierboven elk onderdeel apart',
      en: 'Engels', page: 'lezer/plan/dag-', bible: 'lezer/' },
    en: { today: 'Today', yest: 'Yesterday', tom: 'Tomorrow', prev: 'Previous day', next: 'Next day', plan: 'Bible in a year', day: 'day', morning: 'Morning', evening: 'Evening', nt: 'New Testament',
      ot: 'Old Testament', read: 'reading', song: 'song', all: 'Read everything in one go', alt: 'or open each part above on its own',
      en: 'English', page: 'en/bible/plan/day-', bible: 'en/bible/' }
  }[SITE];
  var ZON = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4.2" fill="currentColor"/><g stroke="currentColor" stroke-width="2" stroke-linecap="round">' +
    '<path d="M12 2.5v2.6M12 18.9v2.6M2.5 12h2.6M18.9 12h2.6M5.3 5.3l1.8 1.8M16.9 16.9l1.8 1.8M5.3 18.7l1.8-1.8M16.9 7.1l1.8-1.8"/></g></svg>';
  var MAAN = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M20.5 14.6A8.6 8.6 0 0 1 9.4 3.5a8.6 8.6 0 1 0 11.1 11.1z"/></svg>';
  var BOEK = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" d="M12 6.5C10 5 7 4.6 3.5 5v13c3.5-.4 6.5 0 8.5 1.5 2-1.5 5-1.9 8.5-1.5V5C17 4.6 14 5 12 6.5zM12 6.5v13"/></svg>';
  var NOOT = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M9 17.5a3 3 0 1 1-2-2.83V5l11-2v12.5a3 3 0 1 1-2-2.83V7.4L9 8.7z"/></svg>';
  var S = 'font-family:system-ui,-apple-system,"Segoe UI",sans-serif;';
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
    /* 1: twee vakken */
    '.vd1{border:1px solid rgba(var(--accent-rgb,140,43,31),.3);border-radius:14px;padding:.9em 1em 1em}' +
    '.vd1 .vd-vakken{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,14em),1fr));gap:.7em}' +
    '.vd1 .vd-vak{background:rgba(var(--accent-rgb,140,43,31),.05);border-radius:10px;padding:.6em .8em .5em}' +
    '.vd1 .vd-vak .vd-dl{margin-bottom:.2em}' +
    '.vd1 .vd-rij+.vd-rij{border-top:1px solid rgba(var(--accent-rgb,140,43,31),.12)}' +
    /* 2: tijdlijn */
    '.vd2{padding:.2em 0}' +
    '.vd2 .vd-lijn{position:relative;margin-left:.75em;padding-left:1.5em;border-left:2px solid rgba(var(--accent-rgb,140,43,31),.25)}' +
    '.vd2 .vd-deel{position:relative;padding:.1em 0 .5em}' +
    '.vd2 .vd-deel .vd-dl{margin:0 0 .1em}.vd2 .vd-deel .vd-dl svg{position:absolute;left:-2.84em;top:-.15em;background:var(--paper,#fefefb);width:1.45em;height:1.45em;padding:.15em}' +
    '.vd2 .vd-rij{padding:.3em 0}' +
    '.vd2 .vd-voet{margin-left:.75em}' +
    /* 3: lijst */
    '.vd3{border:1px solid rgba(var(--accent-rgb,140,43,31),.3);border-radius:14px;overflow:hidden}' +
    '.vd3 .vd-kop{padding:.8em 1em 0}' +
    '.vd3 .vd-dl{background:rgba(var(--accent-rgb,140,43,31),.07);padding:.45em 1em;margin:0}' +
    '.vd3 .vd-rij{padding:.6em 1em;border-top:1px solid rgba(var(--accent-rgb,140,43,31),.12)}' +
    '.vd3 .vd-rij a{flex:1}.vd3 .vd-soort{' + S + 'font-size:.7em;color:var(--mute,#6b645a)}' +
    '.vd3 .vd-voet{padding:.7em 1em .9em;margin:0;border-top:1px solid rgba(var(--accent-rgb,140,43,31),.12)}';

  function esc(x) { return String(x).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function dagnr(d) {               // 1 januari = 1; in een schrikkeljaar tellen 28 en 29 februari als dezelfde dag
    var y = d.getFullYear(), n = Math.round((new Date(y, d.getMonth(), d.getDate()) - new Date(y, 0, 1)) / 864e5) + 1;
    if (new Date(y, 1, 29).getMonth() === 1 && n > 59) n--;
    return Math.min(n, 365);
  }
  function lezing(d, x) {            // [slug, h] -> link naar het hoofdstuk
    var b = d.boek[x[0]], naam = b ? b[SITE === 'en' ? 1 : 0] : x[0], een = b && b[2] === 1;
    return { html: '<a href="' + esc(ROOT + T.bible + x[0] + '-' + x[1] + '.html') + '">' + esc(naam + (een ? '' : ' ' + x[1] + (x[2] ? '–' + x[2] : ''))) + '</a>', soort: T.read, ic: BOEK };
  }
  function zang(d, k) {
    var z = d.zang[k][SITE];
    return { html: '<a href="' + esc(ROOT + z[1]) + '">' + esc(z[0].replace(/ \(.*\)$/, '')) + '</a>' + (z[2] ? '<span class="vd-en">' + esc(T.en) + '</span>' : ''), soort: T.song, ic: NOOT };
  }
  function rijen(lijst) {
    return lijst.map(function (r) {
      return '<div class="vd-rij">' + r.ic + '<span>' + r.html + '</span>' + (KAART === 3 ? '<span class="vd-soort">' + esc(r.soort) + '</span>' : '') + '</div>';
    }).join('');
  }
  function samenvoegen(lijst) {        // Marco 21 dec.: opeenvolgende hoofdstukken altijd als één regel ('Openbaring 2–3')
    var out = [];
    lijst.forEach(function (c) {
      var v = out[out.length - 1];
      if (v && v[0] === c[0] && /^\d+$/.test(c[1]) && +c[1] === +(v[2] !== null ? v[2] : v[1]) + 1) v[2] = c[1];
      else out.push([c[0], c[1], null]);
    });
    return out;
  }
  function maak(box, d, off) {         // off = dagen vanaf vandaag (Marco 19 dec.: knoppen gisteren en morgen)
    var nu = new Date(); nu.setDate(nu.getDate() + off);
    var n = dagnr(nu), x = d.dagen[n - 1];
    var ochtend = samenvoegen(x.n).map(function (c) { return lezing(d, c); }).concat([zang(d, x.c)]);
    var avond = samenvoegen(x.o).map(function (c) { return lezing(d, c); }).concat(x.z.map(function (k) { return zang(d, k); }));
    var datum = '';
    try { datum = nu.toLocaleDateString(SITE === 'en' ? 'en-GB' : 'nl-NL', { weekday: 'long', day: 'numeric', month: 'long' }); } catch (e) { }
    var naam = off === 0 ? T.today : off === -1 ? T.yest : off === 1 ? T.tom : datum.charAt(0).toUpperCase() + datum.slice(1);
    var kop = '<div class="vd-kop"><h2>' + esc(naam) + '</h2><small>' + esc(datum) + ' · ' + esc(T.plan) + ', ' + esc(T.day) + ' ' + n + '</small>' +
      '<span class="vd-nav"><button type="button" data-d="-1">‹ ' + esc(off === 1 ? T.today : off === 0 ? T.yest : T.prev) + '</button>' +
      '<button type="button" data-d="1">' + esc(off === -1 ? T.today : off === 0 ? T.tom : T.next) + ' ›</button></span></div>';
    var dl = function (ic, a, b) { return '<div class="vd-dl">' + ic + esc(a) + ' · ' + esc(b) + '</div>'; };
    var voet = '<div class="vd-voet"><a class="vd-knop" href="' + esc(ROOT + T.page + n + '.html') + '">' + esc(T.all) + ' ›</a><span>' + esc(T.alt) + '</span></div>';
    var h;
    if (KAART === 2) {
      h = '<div class="vd vd2">' + kop + '<div class="vd-lijn">' +
        '<div class="vd-deel">' + dl(ZON, T.morning, T.nt) + rijen(ochtend) + '</div>' +
        '<div class="vd-deel">' + dl(MAAN, T.evening, T.ot) + rijen(avond) + '</div></div>' + voet + '</div>';
    } else if (KAART === 3) {
      h = '<div class="vd vd3">' + kop + dl(ZON, T.morning, T.nt) + rijen(ochtend) + dl(MAAN, T.evening, T.ot) + rijen(avond) + voet + '</div>';
    } else {
      h = '<div class="vd vd1">' + kop + '<div class="vd-vakken">' +
        '<div class="vd-vak">' + dl(ZON, T.morning, T.nt) + rijen(ochtend) + '</div>' +
        '<div class="vd-vak">' + dl(MAAN, T.evening, T.ot) + rijen(avond) + '</div></div>' + voet + '</div>';
    }
    box.innerHTML = h;
    box.querySelectorAll('.vd-nav button').forEach(function (b) {
      b.onclick = function () { maak(box, d, off + (+b.dataset.d)); };
    });
  }
  var box = document.getElementById('vandaag');
  if (!box) return;
  var st = document.createElement('style'); st.textContent = CSS; document.head.appendChild(st);
  fetch(ROOT + 'lezer/jaarplan.json').then(function (r) { return r.json(); })
    .then(function (d) { maak(box, d, 0); }).catch(function () { });
})();
