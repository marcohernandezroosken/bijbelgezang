/* lezer.js — de Voorleesbijbel (docs/lezer/ en docs/en/bible/, gebouwd door lezer.py; deze bron staat in tools/lezer.js).
 *
 * - Teksten: Grieks (g), Engels (e), Nederlands (n). Taal van de tekst (bg_vb_t1; Engelse site bg_vb_en_t1), Parallel aan/uit
 *   (bg_vb_par) en de taal van de parallelle tekst (bg_vb_t2). Parallel = per vers ONDER elkaar (Marco 19 dec.: naast elkaar
 *   brengt een voorlees-app zoals ElevenReader in de war).
 * - Geen voorleesfunctie meer op de site (Marco 19 dec.); in plaats daarvan het leesplan: blok "Vandaag" op de index met een
 *   link naar één eenvoudige pagina per dag (plan/dag-<n>.html, Engels plan/day-<n>.html), gemaakt door lezer.py.
 * - Taal van de site: <html data-site>; elementen met data-i, data-i-title, data-i-aria, data-i-ph, data-en.
 */
(function () {
  'use strict';
  var T = {
    nl: { greek: 'Grieks', english: 'Engels', dutch: 'Nederlands', swap: 'Volgorde omwisselen', settings: 'Instellingen',
      home: 'Voorleesbijbel', cw: 'Woorden uit de concordantie aanwijzen (Grieks)', findbook: 'Zoek een boek…',
      notyet: 'nog niet vertaald', textlang: 'Taal van de tekst', partlang: 'Taal van de parallelle tekst', parallel: 'Parallel' },
    en: { greek: 'Greek', english: 'English', dutch: 'Dutch', swap: 'Swap order', settings: 'Settings',
      home: 'Read-aloud Bible', cw: 'Show words from the concordance (Greek)', findbook: 'Find a book…',
      notyet: 'not translated yet', textlang: 'Text language', partlang: 'Parallel text language', parallel: 'Parallel' }
  };
  var NAME = { g: 'greek', e: 'english', n: 'dutch' };

  function get(k, d) { try { var v = localStorage.getItem(k); return v === null ? d : v; } catch (e) { return d; } }
  function put(k, v) { try { localStorage.setItem(k, v); } catch (e) { } }
  function $(id) { return document.getElementById(id); }
  function lang() { var d = document.documentElement.dataset.site; return d ? d : (get('bg_taal', 'nl') === 'en' ? 'en' : 'nl'); }
  function K(k) { return (lang() === 'en' ? 'bg_vb_en_' : 'bg_vb_') + k; }
  var VOORKEUR = { nl: ['n', 'e', 'g'], en: ['e', 'g', 'n'] };
  function t(k) { return (T[lang()] || T.nl)[k] || T.nl[k] || k; }
  function esc(x) { return String(x).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }

  function i18n(root) {
    var L = lang();
    document.documentElement.lang = L;
    root.querySelectorAll('[data-i]').forEach(function (e) { e.textContent = t(e.dataset.i); });
    root.querySelectorAll('[data-i-title]').forEach(function (e) { e.title = t(e.dataset.iTitle); });
    root.querySelectorAll('[data-i-aria]').forEach(function (e) { e.setAttribute('aria-label', t(e.dataset.iAria)); });
    root.querySelectorAll('[data-i-ph]').forEach(function (e) { e.placeholder = t(e.dataset.iPh); e.setAttribute('aria-label', t(e.dataset.iPh)); });
    root.querySelectorAll('[data-en]').forEach(function (e) {
      if (e.dataset.nl === undefined) e.dataset.nl = (e.tagName === 'A' && e.title) ? e.title : e.textContent;
      var v = L === 'en' ? e.dataset.en : e.dataset.nl;
      if (e.matches('.pnav a.prev,.pnav a.next')) { e.title = v; } else { e.textContent = v; }
    });
    var h = root.querySelector('h1.ch');
    if (h) document.title = h.textContent + ' — ' + t('home');
  }

  var S = {}, art, cols, have;

  function init() {
    art = document.querySelector('article.par');
    i18n(document);
    vandaag(dagnr(new Date()));
    if (!art) return;
    have = art.dataset.have.split(' ');
    var en = lang() === 'en';
    S.t1 = get(K('t1'), en ? 'e' : 'n'); S.t2 = get(K('t2'), 'g'); S.par = get(K('par'), en ? '1' : '0') !== '0';
    if (S.t2 === S.t1) S.t2 = other(S.t1);
    var s1 = $('lzT1'), s2 = $('lzT2'), cp = $('lzPar');
    s1.addEventListener('change', function () { S.t1 = s1.value; if (S.t2 === S.t1) S.t2 = other(S.t1); saveCols(); apply(); });
    s2.addEventListener('change', function () { S.t2 = s2.value; if (S.t2 === S.t1) S.t1 = other(S.t2); saveCols(); apply(); });
    cp.addEventListener('change', function () { S.par = cp.checked; saveCols(); apply(); });
    $('lzSwap').addEventListener('click', function () { var x = S.t1; S.t1 = S.t2; S.t2 = x; saveCols(); apply(); });
    var cw = $('lzCw');
    if (cw) {
      cw.checked = get('bg_vb_cw', '0') === '1';
      document.documentElement.classList.toggle('cw-aan', cw.checked);
      cw.addEventListener('change', function () { put('bg_vb_cw', cw.checked ? '1' : '0'); document.documentElement.classList.toggle('cw-aan', cw.checked); });
    }
    art.addEventListener('click', function (ev) {
      var fn = ev.target.closest('.fn');
      if (fn && fn.nextElementSibling) fn.nextElementSibling.hidden = !fn.nextElementSibling.hidden;
    });
    var det = document.querySelector('.lzbar .instel');
    if (det) {
      document.addEventListener('click', function (ev) { if (det.open && !det.contains(ev.target)) det.open = false; });
      document.addEventListener('keydown', function (ev) { if (ev.key === 'Escape') det.open = false; });
    }
    apply();
  }

  function saveCols() { put(K('t1'), S.t1); put(K('t2'), S.t2); put(K('par'), S.par ? '1' : '0'); }
  function other(k) { return ['g', 'e', 'n'].filter(function (x) { return x !== k && have.indexOf(x) >= 0; })[0] || ['g', 'e', 'n'].filter(function (x) { return x !== k; })[0]; }
  function fillLang(sel, val) {
    sel.innerHTML = '';
    ['g', 'e', 'n'].forEach(function (k) {
      var o = document.createElement('option'); o.value = k;
      o.textContent = t(NAME[k]); if (have.indexOf(k) < 0) o.title = t('notyet');
      o.disabled = have.indexOf(k) < 0; sel.appendChild(o);
    });
    sel.value = val;
  }
  function apply() {
    var pref = VOORKEUR[lang()].filter(function (k) { return have.indexOf(k) >= 0; });
    var a = have.indexOf(S.t1) >= 0 ? S.t1 : (have.indexOf(S.t2) >= 0 && S.par ? S.t2 : pref[0]);
    var b = have.indexOf(S.t2) >= 0 && S.t2 !== a ? S.t2 : (have.indexOf(S.t1) >= 0 && S.t1 !== a ? S.t1 : other(a));
    cols = S.par && have.length > 1 ? [a, b] : [a];
    fillLang($('lzT1'), S.t1); fillLang($('lzT2'), S.t2);
    $('lzPar').checked = S.par; $('lzT2').hidden = !S.par;
    art.classList.toggle('one', cols.length === 1);
    art.classList.toggle('two', cols.length === 2);
    ['g', 'e', 'n'].forEach(function (k) {
      var i = cols.indexOf(k);
      art.querySelectorAll('.c.' + k).forEach(function (c) {
        c.hidden = i < 0; c.style.order = i < 0 ? '' : i + 1; c.classList.toggle('tweede', i === 1);
      });
    });
    $('lzSwap').disabled = !S.par;
    document.querySelectorAll('.nl-only').forEach(function (e) { e.hidden = cols.indexOf('n') < 0; });
  }

  // ---- leesplan (Marco 16 en 19 dec.): per dag één pagina met alle teksten, daarna de twee gezangen ----
  var PT = {
    nl: { today: 'Vandaag', day: 'dag', read: 'Lezen', sing: 'Daarna zingen', plan: 'Bijbel in een jaar', en: 'Engels',
      prev: 'Vorige dag', next: 'Volgende dag', back: 'Terug naar vandaag', open: 'Open de tekst van deze dag',
      gr: 'met Grieks eronder', file: 'plan/dag-',
      intro: 'In een jaar het Nieuwe Testament twee keer en de Septuaginta één keer, in de volgorde waarin de boeken geschreven zijn of zich afspelen; alle psalmen en canticles twee keer. De dagpagina is eenvoudig gehouden, zodat een voorlees-app zoals ElevenReader hem kan voorlezen.' },
    en: { today: 'Today', day: 'day', read: 'Read', sing: 'Then sing', plan: 'Bible in a year', en: 'English',
      prev: 'Previous day', next: 'Next day', back: 'Back to today', open: 'Open the text of this day',
      gr: 'with Greek below', file: 'plan/day-',
      intro: 'In one year the New Testament twice and the Septuagint once, in the order in which the books were written or take place; all psalms and canticles twice. The day page is kept simple, so that a read-aloud app such as ElevenReader can read it.' }
  };
  function pt(k) { return (PT[lang()] || PT.nl)[k]; }
  function JSON_URL() { return lang() === 'en' ? '../../lezer/jaarplan.json' : 'jaarplan.json'; }
  function ROOT() { return lang() === 'en' ? '../../' : '../'; }
  function planData(cb) {
    if (S.pd) return cb(S.pd);
    fetch(JSON_URL()).then(function (r) { return r.json(); }).then(function (d) { S.pd = d; cb(d); }).catch(function () { });
  }
  function dagnr(d) {               // 1 januari = 1; in een schrikkeljaar tellen 28 en 29 februari als dezelfde dag
    var y = d.getFullYear(), n = Math.round((new Date(y, d.getMonth(), d.getDate()) - new Date(y, 0, 1)) / 864e5) + 1;
    if (new Date(y, 1, 29).getMonth() === 1 && n > 59) n--;
    return Math.min(n, 365);
  }
  function boekNaam(d, slug) { var b = d.boek[slug]; return b ? b[lang() === 'en' ? 1 : 0] : slug; }
  function hoofdstukken(d, lijst) {        // [[slug, h], ...] -> 'Genesis 1–3; Exodus 1'
    var out = [], cur = null;
    lijst.forEach(function (x) {
      if (cur && cur.s === x[0]) cur.b = x[1]; else { cur = { s: x[0], a: x[1], b: x[1] }; out.push(cur); }
    });
    return out.map(function (g) {
      var een = d.boek[g.s] && d.boek[g.s][2] === 1;
      return boekNaam(d, g.s) + (een ? '' : ' ' + g.a + (g.b !== g.a ? '–' + g.b : ''));
    }).join('; ');
  }
  function zangLink(d, k) {
    var z = d.zang[k][lang() === 'en' ? 'en' : 'nl'];
    return '<a href="' + esc(ROOT() + z[1]) + '">' + esc(z[0]) + '</a>' +
      (z[2] ? ' <span class="pl-en">' + esc(pt('en')) + '</span>' : '');
  }
  function datum(n) {
    var y = new Date().getFullYear(), d = new Date(y, 0, n);
    if (new Date(y, 1, 29).getMonth() === 1 && n >= 60) d = new Date(y, 0, n + 1);
    try { return d.toLocaleDateString(lang() === 'en' ? 'en-GB' : 'nl-NL', { weekday: 'long', day: 'numeric', month: 'long' }); } catch (e) { return ''; }
  }
  function vandaag(n) {
    var box = $('vandaag'); if (!box) return;
    planData(function (d) {
      var x = d.dagen[n - 1], tn = dagnr(new Date()), pag = pt('file') + n;
      box.innerHTML = '<div class="pl-kop"><button type="button" class="lzbtn" id="plPrev" title="' + esc(pt('prev')) + '" aria-label="' + esc(pt('prev')) + '">‹</button>' +
        '<h2>' + esc(n === tn ? pt('today') : datum(n)) + ' <small>' + esc(pt('plan')) + ', ' + esc(pt('day')) + ' ' + n + (n === tn ? ' · ' + esc(datum(n)) : '') + '</small></h2>' +
        '<button type="button" class="lzbtn" id="plNext" title="' + esc(pt('next')) + '" aria-label="' + esc(pt('next')) + '">›</button></div>' +
        '<p><span class="pl-k">' + esc(pt('read')) + '</span> ' + esc(hoofdstukken(d, x.n)) + '; ' + esc(hoofdstukken(d, x.o)) + '</p>' +
        '<p><span class="pl-k">' + esc(pt('sing')) + '</span> ' + [x.c].concat(x.z).map(function (z) { return zangLink(d, z); }).join(' · ') + '</p>' +
        '<p class="pl-voet"><a class="lzbtn play" href="' + esc(pag) + '.html">' + esc(pt('open')) + '</a> ' +
        '<a href="' + esc(pag) + '-gr.html">' + esc(pt('gr')) + '</a>' +
        (n !== tn ? ' <button type="button" class="lzbtn" id="plNu">' + esc(pt('back')) + '</button>' : '') + '</p>' +
        '<p class="pl-intro">' + esc(pt('intro')) + '</p>';
      $('plPrev').onclick = function () { vandaag(n === 1 ? 365 : n - 1); };
      $('plNext').onclick = function () { vandaag(n === 365 ? 1 : n + 1); };
      if ($('plNu')) $('plNu').onclick = function () { vandaag(tn); };
    });
  }

  init();
})();
