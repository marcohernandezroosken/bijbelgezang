/* vandaag.js — het kaartje "Vandaag" (Bijbel in een jaar) op de beginpagina's van het Psalmboek en de Bijbel, Nederlands
 * en Engels. Bron: tools/vandaag.js, gekopieerd naar docs/lezer/vandaag.js door lezer.py.
 * Marco 29 dec. 2026: bovenaan de psalm van de week, daaronder een vak Ochtend en een vak Avond, elk met wat er gezongen (psalmen
 * of OT-odes), gelezen (OT, NT) en weer gezongen wordt (NT-ode), en een knop naar de leespagina met alle teksten.
 * Gebruik: <div id="vandaag"></div><script src="<docs>/lezer/vandaag.js" data-root="<pad naar docs/>" data-site="nl|en"></script>
 * Op de leespagina's (lezer.py, leesplan): data-dag="<n>" met data-vorm="dag" of "kaal" (eenvoudige weergave): zet daar de tekst van
 * de psalm van de week neer, want die hangt van de datum af (data-p = de psalm die er al staat).
 */
(function () {
  'use strict';
  var me = document.currentScript, ROOT = me.dataset.root || '', SITE = me.dataset.site === 'en' ? 'en' : 'nl';
  var T = {
    nl: { today: 'Vandaag', yest: 'Gisteren', tom: 'Morgen', prev: 'Vorige dag', next: 'Volgende dag', plan: 'Bijbel in een jaar', day: 'dag', week: 'Psalm van de week',
      delen: ['Ochtend', 'Avond'], open: ['Ochtend openen', 'Avond openen'], en: 'Engels', page: 'lezer/plan/dag-', slugs: ['ochtend', 'avond'], bible: 'lezer/' },
    en: { today: 'Today', yest: 'Yesterday', tom: 'Tomorrow', prev: 'Previous day', next: 'Next day', plan: 'Bible in a year', day: 'day', week: 'Psalm of the week',
      delen: ['Morning', 'Evening'], open: ['Open morning', 'Open evening'], en: 'English', page: 'en/bible/plan/day-', slugs: ['morning', 'evening'], bible: 'en/bible/' }
  }[SITE];
  var WEEK = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M6 3h12v18l-6-4.5L6 21z"/></svg>';
  var BOEK = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" d="M12 6.5C10 5 7 4.6 3.5 5v13c3.5-.4 6.5 0 8.5 1.5 2-1.5 5-1.9 8.5-1.5V5C17 4.6 14 5 12 6.5zM12 6.5v13"/></svg>';
  var NOOT = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M9 17.5a3 3 0 1 1-2-2.83V5l11-2v12.5a3 3 0 1 1-2-2.83V7.4L9 8.7z"/></svg>';
  var ZON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" d="M3 18h18M7 18a5 5 0 0 1 10 0M12 5v3M4.6 10.6l1.8 1.8M19.4 10.6l-1.8 1.8"/></svg>';
  var MAAN = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/></svg>';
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
    '.vd1{border:1px solid rgba(var(--accent-rgb,140,43,31),.3);border-radius:14px;padding:.9em 1em 1em}' +
    '.vd1 .vd-vakken{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,14em),1fr));gap:.7em}' +
    '.vd1 .vd-vak{background:rgba(var(--accent-rgb,140,43,31),.05);border-radius:10px;padding:.6em .8em .5em}' +
    '.vd1 .vd-vak .vd-dl{margin-bottom:.2em}' +
    '.vd1 .vd-rij+.vd-rij{border-top:1px solid rgba(var(--accent-rgb,140,43,31),.12)}' +
    '.vd1 .vd-week{grid-column:1/-1}' +
    '.vd1 .vd-vak{display:flex;flex-direction:column}.vd1 .vd-vak .vd-knop{margin:auto 0 .3em;align-self:flex-start;' + S + 'font-size:.82em}' +
    '.vd1 .vd-rij:last-of-type{margin-bottom:.5em}.vd1 .vd-week .vd-rij{margin:0}';

  function esc(x) { return String(x).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function dagnr(d) {               // 1 januari = 1; in een schrikkeljaar tellen 28 en 29 februari als dezelfde dag
    var y = d.getFullYear(), n = Math.round((new Date(y, d.getMonth(), d.getDate()) - new Date(y, 0, 1)) / 864e5) + 1;
    if (new Date(y, 1, 29).getMonth() === 1 && n > 59) n--;
    return Math.min(n, 365);
  }
  function datumVan(n, nu) {        // dag n van het plan: de datum die het dichtst bij vandaag ligt (de dagpagina's kennen geen jaar)
    return [-1, 0, 1].map(function (k) {
      var y = nu.getFullYear() + k, dt = new Date(y, 0, n);
      return dagnr(dt) === n ? dt : new Date(y, 0, n + 1);
    }).sort(function (a, b) { return Math.abs(a - nu) - Math.abs(b - nu); })[0];
  }
  function weekpsalm(d, dt) {        // elke maandag de volgende psalm; tot en met de datum in d.eerst die psalm
    var m = d.maandag.split('-');
    var dagen = Math.round((Date.UTC(dt.getFullYear(), dt.getMonth(), dt.getDate()) - Date.UTC(+m[0], m[1] - 1, +m[2])) / 864e5);
    var p = d.week[Math.max(0, Math.floor(dagen / 7)) % d.week.length], e = d.eerst;
    if (e) { var t = e[1].split('-'); if (dt < new Date(+t[0], t[1] - 1, +t[2] + 1)) p = e[0]; }
    return p;
  }
  function lezingen(d, lijst) {      // hoofdstukken uit hetzelfde boek op één rij: 'Enoch 1–3, 5–6' (Marco 26 dec.)
    var boeken = [];
    lijst.forEach(function (c) {
      var v = boeken[boeken.length - 1];
      if (v && v.b === c[0]) v.h.push(c[1]); else boeken.push({ b: c[0], h: [c[1]] });
    });
    return boeken.map(function (g) {
      var b = d.boek[g.b], delen = [];
      g.h.forEach(function (h) {
        var v = delen[delen.length - 1];
        if (v && +h === +v[1] + 1) v[1] = h; else delen.push([h, h]);
      });
      var nrs = delen.map(function (v) { return v[0] === v[1] ? v[0] : v[0] + '–' + v[1]; }).join(', ');
      return '<a href="' + esc(ROOT + T.bible + g.b + '-' + g.h[0] + '.html') + '">' + esc(b[SITE === 'en' ? 1 : 0] + (b[2] === 1 ? '' : ' ' + nrs)) + '</a>';
    });
  }
  function zang(d, lijst) {           // psalmen achter elkaar op één rij ('Psalm 18, 19, 20'), odes ook; Engels en Nederlands apart
    var rijen = [];
    lijst.forEach(function (k) {
      var z = d.zang[k][SITE], ps = /^ps/.test(k), v = rijen[rijen.length - 1], naam = z[0].replace(/ \(.*\)$/, '');
      if (!v || v.ps !== ps || v.en !== z[2]) rijen.push(v = { ps: ps, en: z[2], l: [] });
      v.l.push('<a href="' + esc(ROOT + z[1]) + '">' + esc(ps && v.l.length ? naam.replace('Psalm ', '') : naam) + '</a>');
    });
    return rijen.map(function (r) { return [NOOT, r.l.join(', ') + (r.en ? '<span class="vd-en">' + esc(T.en) + '</span>' : '')]; });
  }
  function vak(ic, kop, rijen, cls, voet) {
    return '<div class="vd-vak' + (cls || '') + '"><div class="vd-dl">' + ic + esc(kop) + '</div>' +
      rijen.map(function (r) { return '<div class="vd-rij">' + r[0] + '<span>' + r[1] + '</span></div>'; }).join('') + (voet || '') + '</div>';
  }
  function dagdeel(d, n, i) {
    var x = d.dagen[n - 1][i], boek = function (r) { return [BOEK, r]; };
    return vak(i ? MAAN : ZON, T.delen[i], zang(d, x.z).concat(lezingen(d, x.o).map(boek), lezingen(d, x.n).map(boek), zang(d, [x.c])), '',
      '<a class="vd-knop" href="' + esc(ROOT + T.page + n + '-' + T.slugs[i] + '.html') + '">' + esc(T.open[i]) + ' ›</a>');
  }
  function maak(box, d, off) {         // off = dagen vanaf vandaag (Marco 19 dec.: knoppen gisteren en morgen)
    var nu = new Date(); nu.setDate(nu.getDate() + off);
    var n = dagnr(nu);
    var datum = '';
    try { datum = nu.toLocaleDateString(SITE === 'en' ? 'en-GB' : 'nl-NL', { weekday: 'long', day: 'numeric', month: 'long' }); } catch (e) { }
    var naam = off === 0 ? T.today : off === -1 ? T.yest : off === 1 ? T.tom : datum.charAt(0).toUpperCase() + datum.slice(1);
    box.innerHTML = '<div class="vd vd1"><div class="vd-kop"><h2>' + esc(naam) + '</h2><small>' + (naam.toLowerCase() === datum.toLowerCase() ? '' : esc(datum) + ' · ') + esc(T.plan) + ', ' + esc(T.day) + ' ' + n + '</small>' +
      '<span class="vd-nav"><button type="button" data-d="-1">‹ ' + esc(off === 1 ? T.today : off === 0 ? T.yest : T.prev) + '</button>' +
      '<button type="button" data-d="1">' + esc(off === -1 ? T.today : off === 0 ? T.tom : T.next) + ' ›</button></span></div>' +
      '<div class="vd-vakken">' + vak(WEEK, T.week, zang(d, ['ps' + weekpsalm(d, nu)]), ' vd-week') + dagdeel(d, n, 0) + dagdeel(d, n, 1) + '</div></div>';
    box.querySelectorAll('.vd-nav button').forEach(function (b) {
      b.onclick = function () { maak(box, d, off + (+b.dataset.d)); };
    });
  }
  var box = document.getElementById('vandaag');
  if (!box) return;
  var DAG = +box.dataset.dag, KAAL = box.dataset.vorm === 'kaal';
  if (!DAG) { var st = document.createElement('style'); st.textContent = CSS; document.head.appendChild(st); }
  fetch(ROOT + 'lezer/jaarplan.json').then(function (r) { return r.json(); })
    .then(function (d) {
      if (!DAG) { maak(box, d, 0); return; }
      var p = weekpsalm(d, datumVan(DAG, new Date()));
      if (box.dataset.p === String(p)) return;
      return fetch('../zang/ps' + p + (KAAL ? '-kaal' : '') + '.html').then(function (r) { if (!r.ok) throw r.status; return r.text(); })
        .then(function (t) { box.innerHTML = t; box.dataset.p = p; });
    }).catch(function () { });
})();
