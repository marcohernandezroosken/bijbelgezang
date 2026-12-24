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
      home: 'Bijbel', cw: 'Woorden uit de concordantie aanwijzen (Grieks)', findbook: 'Zoek een boek…',
      notyet: 'nog niet vertaald', textlang: 'Taal van de tekst', partlang: 'Taal van de parallelle tekst', parallel: 'Parallel' },
    en: { greek: 'Greek', english: 'English', dutch: 'Dutch', swap: 'Swap order', settings: 'Settings',
      home: 'Bible', cw: 'Show words from the concordance (Greek)', findbook: 'Find a book…',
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

  var S = {}, arts = [], have;

  // dagpagina van het leesplan (Marco 19 dec.): de hoofdstukken van de dag uit de hoofdstukpagina's halen
  function laadPlan(box, klaar) {
    var chs = JSON.parse(box.dataset.chs);
    Promise.all(chs.map(function (c) {
      var url = '../' + c[0] + '.html';
      return fetch(url).then(function (r) { return r.text(); }).then(function (t) { return [c, url, t]; })
        .catch(function () { return [c, url, '']; });
    })).then(function (lijst) {
      lijst.forEach(function (x) {
        var c = x[0], url = new URL(x[1], location.href);
        var doc = new DOMParser().parseFromString(x[2], 'text/html'), a = doc.querySelector('article.par');
        var sec = document.createElement('section');
        sec.className = 'pldeel';
        sec.innerHTML = c[1] ? '<h2><a href="' + esc(x[1]) + '">' + esc(c[1]) + '</a> <small class="pl-en" hidden>' + esc(pt('en')) + '</small></h2>' : '<p class="pl-verv">' + esc(c[0].replace(/^.*-/, '')) + '</p>';   // leeg = vervolg (Openbaring 2–3): alleen het hoofdstuknummer
        if (a) {
          a.removeAttribute('data-page');
          a.querySelectorAll('[id]').forEach(function (e) { e.id = c[0] + '-' + e.id; });
          a.querySelectorAll('a[href]').forEach(function (e) {
            var h = e.getAttribute('href');
            if (!/^(#|[a-z]+:|\/)/.test(h)) e.setAttribute('href', new URL(h, url).href);
          });
          sec.appendChild(document.importNode(a, true));
        }
        box.appendChild(sec);
      });
      klaar();
    });
  }

  function init() {
    i18n(document);
    var plan = $('plan');
    if (plan) laadPlan(plan, initTekst); else initTekst();
  }

  function initTekst() {
    arts = Array.prototype.slice.call(document.querySelectorAll('article.par'));
    if (!arts.length) return;
    have = [];
    arts.forEach(function (a) { a.dataset.have.split(' ').forEach(function (k) { if (have.indexOf(k) < 0) have.push(k); }); });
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
    document.addEventListener('click', function (ev) {
      var fn = ev.target.closest('.par .fn');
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
  function other(k, hv) { hv = hv || have; return ['g', 'e', 'n'].filter(function (x) { return x !== k && hv.indexOf(x) >= 0; })[0] || ['g', 'e', 'n'].filter(function (x) { return x !== k; })[0]; }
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
    fillLang($('lzT1'), S.t1); fillLang($('lzT2'), S.t2);
    $('lzPar').checked = S.par; $('lzT2').hidden = !S.par;
    $('lzSwap').disabled = !S.par;
    var metN = false;
    arts.forEach(function (art) {              // per hoofdstuk (op een dagpagina: hoofdstukken met en zonder Nederlands)
      var hv = art.dataset.have.split(' ');
      var pref = VOORKEUR[lang()].filter(function (k) { return hv.indexOf(k) >= 0; });
      var a = hv.indexOf(S.t1) >= 0 ? S.t1 : (hv.indexOf(S.t2) >= 0 && S.par ? S.t2 : pref[0]);
      var b = hv.indexOf(S.t2) >= 0 && S.t2 !== a ? S.t2 : (hv.indexOf(S.t1) >= 0 && S.t1 !== a ? S.t1 : other(a, hv));
      var cols = S.par && hv.length > 1 ? [a, b] : [a];
      art.classList.toggle('one', cols.length === 1);
      art.classList.toggle('two', cols.length === 2);
      art.dataset.t = a;                    // de alinea-indeling van de eerste tekst (CSS)
      if (cols.indexOf('n') >= 0) metN = true;
      ['g', 'e', 'n'].forEach(function (k) {
        var i = cols.indexOf(k);
        art.querySelectorAll('.c.' + k).forEach(function (c) {
          c.hidden = i < 0; c.style.order = i < 0 ? '' : i + 1; c.classList.toggle('tweede', i === 1);
        });
      });
      var sec = art.closest('.pldeel'), en = sec && sec.querySelector('.pl-en');
      if (en) en.hidden = !(lang() === 'nl' && S.t1 === 'n' && a === 'e');
    });
    document.querySelectorAll('.nl-only').forEach(function (e) { e.hidden = !metN; });
  }

  // ---- leesplan: het kaartje "Vandaag" staat nu in tools/vandaag.js ----
  var PT = { nl: { en: 'Engels' }, en: { en: 'English' } };
  function pt(k) { return (PT[lang()] || PT.nl)[k]; }

  init();
})();
