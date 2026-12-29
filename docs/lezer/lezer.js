/* lezer.js — de Voorleesbijbel (docs/lezer/ en docs/en/bible/, gebouwd door lezer.py; deze bron staat in tools/lezer.js).
 *
 * - Teksten: Grieks (g), Engels (e), Nederlands (n). Taal van de tekst (bg_vb_t1; Engelse site bg_vb_en_t1), Parallel aan/uit
 *   (bg_vb_par) en de taal van de parallelle tekst (bg_vb_t2). Parallel = per vers ONDER elkaar (Marco 19 dec.: naast elkaar
 *   brengt een voorlees-app zoals ElevenReader in de war).
 * - Geen voorleesfunctie meer op de site (Marco 19 dec.); in plaats daarvan het leesplan: blok "Vandaag" op de index met een
 *   leespagina voor de ochtend en een voor de avond (plan/dag-<n>-ochtend.html, Engels plan/day-<n>-morning.html), gemaakt door lezer.py.
 * - Concordantie (Marco 27 dec.): met de schakelaar bg_vb_cw wordt elk Grieks woord een link naar zijn lemma in de volledige
 *   concordantie; de lemma's per boek (concordantie/lemma/<slug>.json) worden dan pas opgehaald.
 * - Parse (Marco 27 dec.): bij aanwijzen of aantikken van een Grieks woord een venstertje met lemma, omschrijving en vorm;
 *   schakelaar bg_vb_parse (standaard aan), gegevens per boek in concordantie/parse/<slug>.json.
 * - Taal van de site: <html data-site>; elementen met data-i, data-i-title, data-i-aria, data-i-ph, data-en.
 */
(function () {
  'use strict';
  var T = {
    nl: { greek: 'Grieks', english: 'Engels', dutch: 'Nederlands', swap: 'Volgorde omwisselen', settings: 'Instellingen',
      home: 'Bijbel', cw: 'Griekse woorden linken naar de concordantie', parse: 'Parse tonen bij Griekse woorden (aanwijzen of aantikken)', findbook: 'Zoek een boek…',
      notyet: 'nog niet vertaald', textlang: 'Taal van de tekst', partlang: 'Taal van de parallelle tekst', parallel: 'Parallel' },
    en: { greek: 'Greek', english: 'English', dutch: 'Dutch', swap: 'Swap order', settings: 'Settings',
      home: 'Bible', cw: 'Link Greek words to the concordance', parse: 'Show parsing of Greek words (hover or tap)', findbook: 'Find a book…',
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

  var CONC = new URL('../concordantie/', document.currentScript.src).href;
  var S = {}, arts = [], have, gegevens = {};

  function aan(k) { return get(k[0], k[1]) === '1'; }
  var CW = ['bg_vb_cw', '0'], PARSE = ['bg_vb_parse', '1'];
  function haal(map, naam) {                // per boek één keer: lemma's (map lemma) of parses (map parse)
    var k = map + '/' + naam;
    if (!gegevens[k]) {
      gegevens[k] = fetch(CONC + k + '.json').then(function (r) { if (!r.ok) throw r.status; return r.json(); });
      gegevens[k].catch(function () { delete gegevens[k]; });
    }
    return gegevens[k];
  }

  // elk Grieks woord een eigen element: het n-de lemma en de n-de parse van een vers horen bij het n-de woord
  // ('-' = leesteken of geen parse, '=vorm' = zonder lemma)
  function woorden(art, cw, parse) {
    var p = art.dataset.page, i = p.lastIndexOf('-'), slug = p.slice(0, i), h = p.slice(i + 1), wens = (cw ? 'c' : '') + (parse ? 'p' : '');
    if ((art.dataset.gw || '') === wens) return;
    art.dataset.gw = wens;
    if (!wens) { kaal(art); return; }
    Promise.all([haal('lemma', slug), parse ? haal('parse', slug) : {}]).then(function (d) {
      if (art.dataset.gw !== wens) return;                          // intussen omgezet
      kaal(art);
      art.querySelectorAll('.vr').forEach(function (vr) {
        var c = vr.querySelector('.c.g'), v = vr.dataset.v, ws = c ? c.textContent.split(' ') : [];
        var l = ((d[0][h] || {})[v] || '').split(' '), q = ((d[1][h] || {})[v] || '').split(' ');
        if (l.length !== ws.length) return;
        c.innerHTML = ws.map(function (w, k) {
          var m = /^([^\p{L}]*)(.*?)([^\p{L}\p{M}’᾽ʼ']*)$/u.exec(w), x = l[k].replace(/_/g, ' ');
          if (x === '-' || !m[2]) return esc(w);
          var tag = cw ? 'a' : 'span';
          return esc(m[1]) + '<' + tag + ' class="gw' + (cw ? ' cw' : '') + '"' + (cw ? ' href="' + adres(x) + '"' : '') +
            (parse ? ' data-l="' + esc(x) + '" data-p="' + esc(q.length === ws.length ? q[k] : '-') + '"' : ' title="' + esc(x.replace(/^=/, '')) + '"') +
            '>' + esc(m[2]) + '</' + tag + '>' + esc(m[3]);
        }).join(' ');
      });
    }).catch(function () { if (art.dataset.gw === wens) delete art.dataset.gw; });
  }
  function kaal(art) {
    sluit();
    art.querySelectorAll('.c.g').forEach(function (c) { if (c.querySelector('.gw')) c.textContent = c.textContent; });
  }
  function adres(lemma) { return CONC + 'index.html#' + encodeURIComponent(lemma); }
  function grieks() {
    arts.forEach(function (art) {
      if (art.querySelector('.c.g:not([hidden]):not(.leeg)')) woorden(art, aan(CW), aan(PARSE));
    });
    document.querySelectorAll('.zpar').forEach(function (z) { if (z.querySelector('.c.g:not([hidden]):not(.leeg)')) woorden(z, aan(CW), aan(PARSE)); });
  }

  // ---- parse (Marco 27 dec.): venstertje bij aanwijzen of aantikken; codes in tools/parse_bron.py ----
  var G = {
    nl: {
      soort: { N: 'zelfstandig naamwoord', A: 'bijvoeglijk naamwoord', T: 'lidwoord', M: 'telwoord', MI: 'telwoord, onverbuigbaar', NI: 'eigennaam, onverbuigbaar',
        P: 'persoonlijk voornaamwoord', Q: 'bezittelijk voornaamwoord', F: 'wederkerend voornaamwoord', R: 'betrekkelijk voornaamwoord',
        D: 'aanwijzend voornaamwoord', I: 'vragend voornaamwoord', X: 'onbepaald voornaamwoord', K: 'voornaamwoord van hoeveelheid of hoedanigheid',
        W: 'wederkerig voornaamwoord', O: 'voornaamwoord', V: 'werkwoord', E: 'voorzetsel', C: 'voegwoord', B: 'bijwoord', Y: 'partikel',
        J: 'tussenwerpsel', H: 'onverbuigbaar woord' },
      tijd: { P: 'presens', I: 'imperfectum', F: 'futurum', A: 'aoristus', R: 'perfectum', L: 'plusquamperfectum' },
      genus: { A: 'activum', M: 'medium', P: 'passivum' },
      wijs: { I: 'indicativus', S: 'conjunctivus', O: 'optativus', M: 'imperativus', N: 'infinitivus', P: 'participium' },
      naamval: { N: 'nominativus', V: 'vocativus', A: 'accusativus', G: 'genitivus', D: 'dativus' },
      getal: { S: 'enkelvoud', P: 'meervoud', D: 'dualis' }, geslacht: { M: 'mannelijk', F: 'vrouwelijk', N: 'onzijdig' },
      trap: { C: 'vergrotende trap', S: 'overtreffende trap' }, pers: { 1: '1e persoon', 2: '2e persoon', 3: '3e persoon' },
      of: ' of ', dep: 'deponens', geen: 'Geen parse beschikbaar.', meer: 'Mogelijke vormen:', conc: 'Concordantie', sluit: 'Sluiten', titel: 'Parse' },
    en: {
      soort: { N: 'noun', A: 'adjective', T: 'article', M: 'numeral', MI: 'numeral, indeclinable', NI: 'proper noun, indeclinable',
        P: 'personal pronoun', Q: 'possessive pronoun', F: 'reflexive pronoun', R: 'relative pronoun', D: 'demonstrative pronoun',
        I: 'interrogative pronoun', X: 'indefinite pronoun', K: 'correlative pronoun', W: 'reciprocal pronoun', O: 'pronoun', V: 'verb',
        E: 'preposition', C: 'conjunction', B: 'adverb', Y: 'particle', J: 'interjection', H: 'indeclinable word' },
      tijd: { P: 'present', I: 'imperfect', F: 'future', A: 'aorist', R: 'perfect', L: 'pluperfect' },
      genus: { A: 'active', M: 'middle', P: 'passive' },
      wijs: { I: 'indicative', S: 'subjunctive', O: 'optative', M: 'imperative', N: 'infinitive', P: 'participle' },
      naamval: { N: 'nominative', V: 'vocative', A: 'accusative', G: 'genitive', D: 'dative' },
      getal: { S: 'singular', P: 'plural', D: 'dual' }, geslacht: { M: 'masculine', F: 'feminine', N: 'neuter' },
      trap: { C: 'comparative', S: 'superlative' }, pers: { 1: '1st person', 2: '2nd person', 3: '3rd person' },
      of: ' or ', dep: 'deponent', geen: 'No parse available.', meer: 'Possible forms:', conc: 'Concordance', sluit: 'Close', titel: 'Parse' }
  };
  function uitleg(code) {                   // 'V.A.A.I.3S' -> ['werkwoord', 'aoristus · activum · indicativus · 3e persoon enkelvoud']
    var g = G[lang()], f = code.split('.'), uit = [];
    function een(tabel, letters) { return letters.split('').map(function (x) { return tabel[x]; }).filter(Boolean).join(g.of); }
    function naam(a) { uit.push(een(g.naamval, a[0]), een(g.getal, a[1]), een(g.geslacht, a[2] || '')); }
    if (f[0] === 'V') {
      uit.push(een(g.tijd, f[1]), een(g.genus, f[2].replace('d', '')) + (/d/.test(f[2]) ? ' (' + g.dep + ')' : ''), een(g.wijs, f[3]));
      if (f[3] === 'P') naam(f.slice(4));
      else if (f[4]) uit.push(g.pers[f[4][0]] + ' ' + g.getal[f[4][1]]);
    } else if ('PQF'.indexOf(f[0]) >= 0 && f.length > 1) {
      if (f[1] !== '0') uit.push(g.pers[f[1]]);
      naam(f.slice(2));
    } else if (f.length > 1) {
      naam(f.slice(1));
      if (f[4]) uit.push(g.trap[f[4]]);
    }
    return [g.soort[f[0]] || '', uit.filter(Boolean).join(' · ')];
  }

  var pop = null, bij = null, vast = false, wacht = 0, aanwijzer = 'mouse';
  function sluit() {
    clearTimeout(wacht);
    if (bij) bij.classList.remove('aan');
    if (pop) pop.hidden = true;
    bij = null; vast = false;
  }
  function toon(w, houd) {
    clearTimeout(wacht);
    if (bij === w) { vast = vast || houd; return; }
    sluit();
    var g = G[lang()], l = w.dataset.l, zonder = l.charAt(0) === '=', codes = w.dataset.p === '-' ? [] : w.dataset.p.split('/');
    if (!pop) {
      pop = document.createElement('div');
      pop.className = 'gwpop'; pop.id = 'gwpop';
      pop.setAttribute('role', 'dialog');
      document.body.appendChild(pop);
      pop.addEventListener('pointerenter', function () { clearTimeout(wacht); });
      pop.addEventListener('pointerleave', function () { if (!vast) wacht = setTimeout(sluit, 250); });
    }
    pop.setAttribute('aria-label', g.titel);
    pop.innerHTML = '<button type="button" class="x" aria-label="' + g.sluit + '">×</button>' +
      '<p class="w" lang="grc">' + esc(w.textContent) + '</p>' +
      (zonder ? '' : '<p class="l"><b lang="grc">' + esc(l) + '</b><span class="om" lang="en"></span></p>') +
      (codes.length > 1 ? '<p class="meer">' + g.meer + '</p>' : '') +
      (codes.length ? codes.map(function (c) { var u = uitleg(c); return '<p class="p"><b>' + esc(u[0]) + '</b>' + (u[1] ? '<br>' + esc(u[1]) : '') + '</p>'; }).join('')
        : '<p class="p">' + g.geen + '</p>') +
      '<p class="c"><a href="' + adres(l) + '">' + g.conc + ' ›</a></p>';
    pop.hidden = false; bij = w; vast = houd;
    w.classList.add('aan');
    plaats();
    if (!zonder) haal('parse', '_oms').then(function (o) {
      if (bij === w && o[l]) { pop.querySelector('.om').textContent = ' ' + o[l]; plaats(); }
    }).catch(function () { });
  }
  function plaats() {                       // onder het woord, of erboven als daar geen ruimte is
    var r = bij.getClientRects()[0], B = document.documentElement.clientWidth, b = pop.offsetWidth, h = pop.offsetHeight;
    if (!r) return;
    var x = Math.max(8, Math.min(r.left + r.width / 2 - b / 2, B - b - 8));
    var y = r.bottom + 6 + h > window.innerHeight && r.top - 6 - h > 0 ? r.top - 6 - h : r.bottom + 6;
    pop.style.left = (x + window.pageXOffset) + 'px'; pop.style.top = (y + window.pageYOffset) + 'px';
  }
  function parseVenster() {
    var doel = function (ev) { return ev.target.closest && ev.target.closest('.gw[data-p]'); };
    document.addEventListener('pointerdown', function (ev) { aanwijzer = ev.pointerType || 'mouse'; }, true);
    document.addEventListener('pointerover', function (ev) {
      var w = doel(ev);
      if (!w || ev.pointerType !== 'mouse' || vast || ev.buttons) return;
      clearTimeout(wacht);
      wacht = setTimeout(function () { toon(w, false); }, bij ? 60 : 180);
    });
    document.addEventListener('pointerout', function (ev) {
      if (!doel(ev) || ev.pointerType !== 'mouse' || vast) return;
      clearTimeout(wacht);
      wacht = setTimeout(sluit, 250);
    });
    document.addEventListener('click', function (ev) {
      var w = doel(ev), sel = window.getSelection();
      if (w) {
        // met de links naar de concordantie aan: klikken met de muis volgt de link, aantikken geeft het venstertje (met de link erin)
        if (w.tagName === 'A') { if (aanwijzer === 'mouse') return; ev.preventDefault(); }
        if (sel && !sel.isCollapsed) return;
        if (bij === w && vast) sluit(); else toon(w, true);
      } else if (bij && (!pop.contains(ev.target) || ev.target.closest('.x'))) sluit();
    });
    document.addEventListener('keydown', function (ev) { if (ev.key === 'Escape') sluit(); });
    document.addEventListener('focusin', function (ev) { var w = doel(ev); if (w && w.matches(':focus-visible')) toon(w, false); });
    window.addEventListener('resize', sluit);
  }

  // leespagina van het leesplan (Marco 19 dec.; ochtend en avond 29 dec.): de hoofdstukken uit de hoofdstukpagina's halen
  function laadPlan(box) {
    var chs = JSON.parse(box.dataset.chs);
    return Promise.all(chs.map(function (c) {
      var url = '../' + c[0] + '.html';
      return fetch(url).then(function (r) { return r.text(); }).then(function (t) { return [c, url, t]; })
        .catch(function () { return [c, url, '']; });
    })).then(function (lijst) {
      lijst.forEach(function (x) {
        var c = x[0], url = new URL(x[1], location.href);
        var doc = new DOMParser().parseFromString(x[2], 'text/html'), a = doc.querySelector('article.par');
        var sec = document.createElement('section');
        sec.className = 'pldeel';
        if (c[1]) sec.id = c[0];
        sec.innerHTML = c[1] ? '<h3><a href="' + esc(x[1]) + '">' + esc(c[1]) + '</a> <small class="pl-en" hidden>' + esc(pt('en')) + '</small></h3>' : '<p class="pl-verv">' + esc(c[0].replace(/^.*-/, '')) + '</p>';   // leeg = vervolg (Openbaring 2–3): alleen het hoofdstuknummer
        if (a) {
          a.querySelectorAll('[id]').forEach(function (e) { e.id = c[0] + '-' + e.id; });
          a.querySelectorAll('a[href]').forEach(function (e) {
            var h = e.getAttribute('href');
            if (!/^(#|[a-z]+:|\/)/.test(h)) e.setAttribute('href', new URL(h, url).href);
          });
          sec.appendChild(document.importNode(a, true));
        }
        box.appendChild(sec);
      });
    });
  }

  function init() {
    i18n(document);
    var alle = function (sel, f) { return Array.prototype.map.call(document.querySelectorAll(sel), f); };
    voorkeur();
    var plan = alle('.plandag[data-chs], #plan[data-chs]', laadPlan), zang = window.BG_ZANG ? alle('[data-zang]', function (sec) {      // gezangen met Zing mee: zing.js (tools/zingmee.py)
      return BG_ZANG(sec).then(function () { zangen.push(sec); return zangPar(sec); });
    }) : [];
    if (!plan.length) { initTekst(); return; }
    Promise.all(plan).then(initTekst);
    Promise.all(plan.concat(zang)).then(function () {        // een #adres klopt pas als alle teksten er staan
      var doel = location.hash && document.getElementById(decodeURIComponent(location.hash.slice(1)));
      if (doel) doel.scrollIntoView();
    });
  }

  // ---- parallelle tekst onder de gezongen verzen op een leespagina (Marco 29 dec.): uit de hoofdstukpagina's, per bijbelplaats (data-b) ----
  var zangen = [], hoofdstuk = {};
  function haalHoofdstuk(p) {
    var url = new URL('../' + p + '.html', location.href);
    return hoofdstuk[p] = hoofdstuk[p] || fetch(url).then(function (r) { return r.text(); }).then(function (t) {
      var a = new DOMParser().parseFromString(t, 'text/html').querySelector('article.par');
      a.querySelectorAll('[id]').forEach(function (e) { e.removeAttribute('id'); });
      a.querySelectorAll('a[href]').forEach(function (e) { e.setAttribute('href', new URL(e.getAttribute('href'), url).href); });
      return a;
    });
  }
  function zangPar(sec) {
    if (!S.par) { sec.querySelectorAll('.zpar').forEach(function (z) { z.hidden = true; }); return; }
    if (!sec._par) {
      var els = Array.prototype.slice.call(sec.querySelectorAll('[data-b]'));
      els = els.filter(function (e, i) { return !els[i + 1] || els[i + 1].dataset.b !== e.dataset.b; });      // na het laatste stuk van een vers
      sec._par = Promise.all(els.map(function (e) {
        var m = /^(.*):(\d+)(?:-(\d+))?$/.exec(e.dataset.b);
        return haalHoofdstuk(m[1]).then(function (a) {
          var z = document.createElement('div');
          z.className = 'par zpar'; z.dataset.page = m[1]; z.dataset.have = a.dataset.have; z.hidden = true;
          for (var v = +m[2]; v <= +(m[3] || m[2]); v++) {
            var vr = a.querySelector('.vr[data-v="' + v + '"]');
            if (vr) z.appendChild(document.importNode(vr, true));
          }
          if (z.firstChild) e.after(z);
        });
      })).catch(function () { sec._par = null; });
    }
    return sec._par.then(function () {
      if (!S.par) { zangPar(sec); return; }
      var k = sec.querySelector('.zing'), L = k && k.lang === 'en' ? 'e' : 'n';
      sec.querySelectorAll('.zpar').forEach(function (z) {
        var hv = z.dataset.have.split(' '), w = [S.t2, S.t1, 'g', 'e', 'n'].filter(function (x) { return x !== L && hv.indexOf(x) >= 0; })[0], leeg = true;
        z.querySelectorAll('.c').forEach(function (c) {
          c.hidden = !c.classList.contains(w);
          if (!c.hidden && !c.classList.contains('leeg')) leeg = false;
        });
        z.hidden = leeg;
        if (!leeg && w === 'g') woorden(z, aan(CW), aan(PARSE));
      });
    });
  }

  function voorkeur() {
    var en = lang() === 'en';
    S.t1 = get(K('t1'), en ? 'e' : 'n'); S.t2 = get(K('t2'), 'g'); S.par = get(K('par'), en ? '1' : '0') !== '0';
    if (S.t2 === S.t1) S.t2 = other(S.t1, ['g', 'e', 'n']);
  }

  function initTekst() {
    arts = Array.prototype.slice.call(document.querySelectorAll('article.par'));
    if (!arts.length) return;
    have = [];
    arts.forEach(function (a) { a.dataset.have.split(' ').forEach(function (k) { if (have.indexOf(k) < 0) have.push(k); }); });
    var s1 = $('lzT1'), s2 = $('lzT2'), cp = $('lzPar');
    s1.addEventListener('change', function () { S.t1 = s1.value; if (S.t2 === S.t1) S.t2 = other(S.t1); saveCols(); apply(); });
    s2.addEventListener('change', function () { S.t2 = s2.value; if (S.t2 === S.t1) S.t1 = other(S.t2); saveCols(); apply(); });
    cp.addEventListener('change', function () { S.par = cp.checked; saveCols(); apply(); });
    $('lzSwap').addEventListener('click', function () { var x = S.t1; S.t1 = S.t2; S.t2 = x; saveCols(); apply(); });
    var cw = $('lzCw');
    if (cw) {
      cw.checked = aan(CW);
      cw.addEventListener('change', function () { put(CW[0], cw.checked ? '1' : '0'); grieks(); });
    }
    var ps = $('lzParse');
    if (ps) {
      ps.checked = aan(PARSE);
      ps.addEventListener('change', function () { put(PARSE[0], ps.checked ? '1' : '0'); grieks(); });
    }
    parseVenster();
    document.addEventListener('click', function (ev) {
      var fn = ev.target.closest('.par .fn');
      if (fn && fn.nextElementSibling) fn.nextElementSibling.hidden = !fn.nextElementSibling.hidden;
      var vn = ev.target.closest('.par .vnb');        // vertaalnoot (tekst/vertaalnoten/)
      if (vn) { var open = vn.nextElementSibling.hidden; vn.nextElementSibling.hidden = !open; vn.setAttribute('aria-expanded', String(open)); }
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
    if (bij) sluit();
    grieks();
    zangen.forEach(zangPar);
  }

  // ---- leesplan: het kaartje "Vandaag" staat nu in tools/vandaag.js ----
  var PT = { nl: { en: 'Engels' }, en: { en: 'English' } };
  function pt(k) { return (PT[lang()] || PT.nl)[k]; }

  init();
})();
