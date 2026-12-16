/* lezer.js — de parallelle lezer (docs/lezer/, gebouwd door lezer.py; deze bron staat in tools/lezer.js).
 *
 * - Teksten: Grieks (g), Engels (e), Nederlands (n). Taal van de tekst (bg_vb_t1; Engelse site bg_vb_en_t1), Parallel aan/uit (bg_vb_par) en
 *   de taal van de parallelle tekst (bg_vb_t2), per vers naast elkaar met een scheiding in het midden (Marco 15 dec.).
 * - Voorlezen (bg_lz_mode): één taal, of 'alt' = de twee getoonde teksten afwisselend (per vers of per hoofdstuk,
 *   bg_lz_per), in de getoonde volgorde. Hoofdstuk herhalen (bg_lz_repeat), autoplay naar het volgende
 *   hoofdstuk (bg_lz_auto, laadt de pagina met fetch op dezelfde plek zodat het geluid door kan gaan).
 * - Stem: een ingesproken mp3 met tijden per vers (audio/<el|en|nl>/<pagina>.json) als die er is, anders de
 *   stem van het apparaat (speechSynthesis); per taal te kiezen (bg_lz_voice_<g|e|n>).
 * - Taal van de site (bg_taal): nl of en; elementen met data-i, data-i-title, data-i-aria, data-i-ph, data-en.
 */
(function () {
  'use strict';
  var T = {
    nl: { greek: 'Grieks', english: 'Engels', dutch: 'Nederlands', read: 'Voorlezen', pause: 'Pauze', resume: 'Verder',
      swap: 'Volgorde omwisselen', prevv: 'Vorig vers', nextv: 'Volgend vers', readin: 'Voorlezen in', settings: 'Instellingen',
      repeat: 'Hoofdstuk herhalen', auto: 'Autoplay: daarna het volgende hoofdstuk', per: 'Afwisselen per', verse: 'vers',
      chapter: 'hoofdstuk', rate: 'Snelheid', voices: 'Stemmen', uilang: 'Taal van de site', home: 'Voorleesbijbel', cw: 'Woorden uit de concordantie aanwijzen (Grieks)',
      texts: 'Teksten', fromhere: 'Lees vanaf hier', tovb: 'Voorleesbijbel', findbook: 'Zoek een boek…',
      alt: 'Afwisselend', autovoice: 'automatisch', recorded: 'ingesproken stem', novoice: 'Geen stem voor het {l} op dit apparaat; dat deel wordt overgeslagen.',
      prep: 'Voorbereiden…', notext: 'Deze tekst is (nog) niet beschikbaar voor dit hoofdstuk.', nospeech: 'Voorlezen wordt door deze browser niet ondersteund.',
      notyet: 'nog niet vertaald', piperload: 'Stem laden ({p}%); dit gebeurt maar één keer.', piperfail: 'De Piper-stem kon niet laden; de stem van het apparaat leest voor.', piper: 'Piper (in de browser)', textlang: 'Taal van de tekst', partlang: 'Taal van de parallelle tekst', parallel: 'Parallel' },
    en: { greek: 'Greek', english: 'English', dutch: 'Dutch', read: 'Read aloud', pause: 'Pause', resume: 'Resume',
      swap: 'Swap order', prevv: 'Previous verse', nextv: 'Next verse', readin: 'Read in', settings: 'Settings',
      repeat: 'Repeat chapter', auto: 'Autoplay: continue with the next chapter', per: 'Alternate per', verse: 'verse',
      chapter: 'chapter', rate: 'Speed', voices: 'Voices', uilang: 'Site language', home: 'Read-aloud Bible', cw: 'Show words from the concordance (Greek)',
      texts: 'Texts', fromhere: 'Read from here', tovb: 'Dutch audio Bible', findbook: 'Find a book…',
      alt: 'Alternating', autovoice: 'automatic', recorded: 'recorded voice', novoice: 'No {l} voice on this device; that part is skipped.',
      prep: 'Preparing…', notext: 'This text is not (yet) available for this chapter.', nospeech: 'This browser does not support reading aloud.',
      notyet: 'not translated yet', piperload: 'Loading voice ({p}%); this happens only once.', piperfail: 'The Piper voice could not be loaded; the device voice is used.', piper: 'Piper (in the browser)', textlang: 'Text language', partlang: 'Parallel text language', parallel: 'Parallel' }
  };
  var NAME = { g: 'greek', e: 'english', n: 'dutch' };
  var DIR = { g: 'el', e: 'en', n: 'nl' };
  var PRE = { g: ['el'], e: ['en-gb', 'en'], n: ['nl-nl', 'nl'] };
  // Engels zonder ingesproken audio: Piper in de browser (Marco 15 dec.: mannelijk, licht). Alleen stemmen met een vrije
  // licentie: John, Norman en Bryce (publiek domein), Northern English Male (CC BY-SA 4.0, OpenSLR 83).
  // Nederlands (Marco 16 dec.): ronnie (dezelfde stem als de ingesproken hoofdstukken), Pim en Alex; alle drie CC0.
  var PIPERS = {
    e: [['en_US-john-medium', 'John (US)', 'public domain'], ['en_US-norman-medium', 'Norman (US)', 'public domain'],
      ['en_US-bryce-medium', 'Bryce (US)', 'public domain'], ['en_GB-northern_english_male-medium', 'Northern English Male (GB)', 'CC BY-SA 4.0, OpenSLR 83']],
    n: [['nl_NL-ronnie-medium', 'Ronnie', 'CC0'], ['nl_NL-pim-medium', 'Pim', 'CC0'], ['nl_NL-alex-medium', 'Alex', 'CC0']]
  };
  // mannelijke stemmen van het apparaat (terugval); vrouwelijke overslaan waar de naam het verraadt
  var MAN = /\bmale\b|daniel|arthur|oliver|fred\b|alex\b|aaron|gordon|rishi|thomas|guy\b|ryan|christopher|eric\b|brian|george|stefanos|nathan|evan\b|tom\b|reed|rocko|eddy|grandpa|ralph|lee\b|james|william|liam|andrew|davis|roger|steffan|tony|jacob|nikos|giorgos|xander|frank|ruben|maarten|bart|colin|noah|matthew|mark\b|david|paul|richard|sean|connor|mitchell|prabhat|ravi|william|roger/i;
  var VROUW = /female|woman|zira|hazel|susan|libby|sonia|maisie|jenny|aria|samantha|karen|moira|tessa|kate|serena|martha|fiona|victoria|melina|claire|ellen|fenna|colette|xenia|joanna|salli|kimberly|ivy|emma|amy|olivia|natasha|catherine|heera|veena|neerja|ava\b|allison|nicky|zoe|siri|google\b(?! uk english male)/i;
  function piperId(k) {
    if (!PIPERS[k]) return null;
    var w = get('bg_lz_voice_' + k, '');
    if (w.indexOf('piper:') === 0) return w.slice(6);
    return w === '' ? PIPERS[k][0][0] : null;
  }
  var synth = window.speechSynthesis || null;

  function get(k, d) { try { var v = localStorage.getItem(k); return v === null ? d : v; } catch (e) { return d; } }
  function put(k, v) { try { localStorage.setItem(k, v); } catch (e) { } }
  function $(id) { return document.getElementById(id); }
  function BASE() { return (art && art.dataset.base) || ''; }   // map van lezer.css/audio (Engelse site: ../../lezer/)
  // taal van de site: vast per adres (Nederlands: docs/lezer/, Engels: docs/en/bible/, Marco 15 dec.)
  function lang() { var d = document.documentElement.dataset.site; return d ? d : (get('bg_taal', 'nl') === 'en' ? 'en' : 'nl'); }
  // tekstkeuze per site, met nieuwe sleutels (bg_vb_*): Nederlands begint met de eigen vertaling, Engels met Engels + Grieks
  function K(k) { return (lang() === 'en' ? 'bg_vb_en_' : 'bg_vb_') + k; }
  var VOORKEUR = { nl: ['n', 'e', 'g'], en: ['e', 'g', 'n'] };
  function t(k) { return (T[lang()] || T.nl)[k] || T.nl[k] || k; }

  // ---- taal van de site ----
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

  // ---- Grieks voor een modern-Griekse stem: monotonisch, geen hoofdletterwoorden ----
  function grieks(s) {
    s = s.normalize('NFD').replace(/[\u0313\u0314\u0345\u0306\u0304]/g, '').replace(/[\u0300\u0342]/g, '\u0301').normalize('NFC');
    s = s.replace(/[\u02bc\u2019]/g, "'").replace(/(^|\s)'/g, '$1').replace(/\u00b7|\u0387/g, ',');
    return s.replace(/[\u0391-\u03a9\u0386-\u038f]{2,}/g, function (w) { return w[0] + w.slice(1).toLowerCase(); });
  }
  function plain(cell, k) {
    var c = cell.cloneNode(true);
    c.querySelectorAll('sup,.fnt,.zing').forEach(function (e) { e.remove(); });
    var s = c.textContent.replace(/[\[\]“”„«»"]/g, '').replace(/\s+[–—]\s+/g, ', ').replace(/\s+/g, ' ').trim();
    return k === 'g' ? grieks(s) : s;
  }
  function chunks(s) {          // korte stukken: lange uitingen breken in sommige browsers af
    var out = [], parts = s.match(/[^.;:!?·;]+[.;:!?·;]*\s*/g) || [s];
    parts.forEach(function (p) {
      while (p.length > 220) {
        var i = p.lastIndexOf(',', 200); if (i < 60) i = p.lastIndexOf(' ', 200); if (i < 1) i = 200;
        out.push(p.slice(0, i + 1)); p = p.slice(i + 1);
      }
      if (p.trim()) out.push(p);
    });
    return out;
  }

  // ---- stemmen van het apparaat ----
  function voices(k) {
    if (!synth) return [];
    var vs = synth.getVoices(), pre = PRE[k][PRE[k].length - 1];
    return vs.filter(function (v) { return v.lang.toLowerCase().replace('_', '-').indexOf(pre) === 0; });
  }
  function voiceFor(k) {
    var vs = voices(k), want = get('bg_lz_voice_' + k, '');
    for (var i = 0; i < vs.length; i++) if (vs[i].voiceURI === want) return vs[i];
    for (var p = 0; p < PRE[k].length; p++) {
      var m = vs.filter(function (v) { return v.lang.toLowerCase().replace('_', '-').indexOf(PRE[k][p]) === 0; });
      var good = m.filter(function (v) { return /natural|neural|premium|enhanced|google|online/i.test(v.name); });
      var man = function (l) { return l.filter(function (v) { return MAN.test(v.name) && !/female/i.test(v.name); }); };
      if (man(good).length) return man(good)[0];
      if (man(m).length) return man(m)[0];
      good = good.filter(function (v) { return !VROUW.test(v.name); });
      if (good.length) return good[0];
      var nv = m.filter(function (v) { return !VROUW.test(v.name); });
      if (nv.length) return nv[0];
      if (m.length) return m[0];
    }
    return null;
  }

  // ---- toestand: blijft bestaan als autoplay de volgende pagina laadt ----
  var S = window.__lz || (window.__lz = { au: {}, man: {}, gen: 0, playing: false, steps: [], i: 0, userScroll: 0 });
  var art, cols, have;

  function init() {
    art = document.querySelector('article.par');
    i18n(document);
    planInit();
    if (!art) return;
    have = art.dataset.have.split(' ');
    // taal van de tekst, Parallel aan/uit en de taal van de parallelle tekst (per site, zie K)
    var en = lang() === 'en';
    S.t1 = get(K('t1'), en ? 'e' : 'n'); S.t2 = get(K('t2'), 'g'); S.par = get(K('par'), en ? '1' : '0') !== '0';
    if (S.t2 === S.t1) S.t2 = other(S.t1);
    var s1 = $('lzT1'), s2 = $('lzT2'), cp = $('lzPar');
    s1.addEventListener('change', function () { S.t1 = s1.value; if (S.t2 === S.t1) S.t2 = other(S.t1); saveCols(); apply(); restartIfPlaying(); });
    s2.addEventListener('change', function () { S.t2 = s2.value; if (S.t2 === S.t1) S.t1 = other(S.t2); saveCols(); apply(); restartIfPlaying(); });
    cp.addEventListener('change', function () { S.par = cp.checked; saveCols(); apply(); restartIfPlaying(); });
    $('lzSwap').addEventListener('click', function () { var x = S.t1; S.t1 = S.t2; S.t2 = x; saveCols(); apply(); restartIfPlaying(); });
    $('lzPlay').addEventListener('click', toggle);
    $('lzPrev').addEventListener('click', function () { jump(-1); });
    $('lzNext').addEventListener('click', function () { jump(1); });
    var mode = $('lzMode');
    mode.addEventListener('change', function () { put('bg_lz_mode', mode.value); restartIfPlaying(); });
    var rep = $('lzRepeat'), auto = $('lzAuto'), per = $('lzPer');
    rep.checked = get('bg_lz_repeat', '0') === '1';
    auto.checked = get('bg_lz_auto', '0') === '1';
    per.value = get('bg_lz_per', 'v');
    rep.addEventListener('change', function () { put('bg_lz_repeat', rep.checked ? '1' : '0'); if (rep.checked) { auto.checked = false; put('bg_lz_auto', '0'); } });
    auto.addEventListener('change', function () { put('bg_lz_auto', auto.checked ? '1' : '0'); if (auto.checked) { rep.checked = false; put('bg_lz_repeat', '0'); } });
    per.addEventListener('change', function () { put('bg_lz_per', per.value); restartIfPlaying(); });
    // snelheid per taal (Marco 15 dec.: Grieks standaard langzamer)
    ['g', 'e', 'n'].forEach(function (k) {
      var r = $('lzR' + k), o = $('lzRo' + k);
      r.value = rate(k); o.textContent = Math.round(rate(k) * 100) + '%';
      r.addEventListener('input', function () {
        put('bg_lz_rate_' + k, r.value); o.textContent = Math.round(r.value * 100) + '%';
        if (S.a && S.target) S.a.playbackRate = rate(k);
      });
    });
    // woorden uit de concordantie aanwijzen (Marco 15 dec.: schakelaar; de concordantie staat niet meer in het menu)
    var cw = $('lzCw');
    if (cw) {
      cw.checked = get('bg_vb_cw', '0') === '1';
      document.documentElement.classList.toggle('cw-aan', cw.checked);
      cw.addEventListener('change', function () { put('bg_vb_cw', cw.checked ? '1' : '0'); document.documentElement.classList.toggle('cw-aan', cw.checked); });
    }
    ['g', 'e', 'n'].forEach(function (k) {
      var s = $('lzV' + k);
      s.addEventListener('change', function () { put('bg_lz_voice_' + k, s.value); cred(); restartIfPlaying(); });
    });
    if (synth) synth.addEventListener ? synth.addEventListener('voiceschanged', fillVoices) : (synth.onvoiceschanged = fillVoices);
    fillVoices(); cred();
    art.addEventListener('click', function (ev) {
      var vn = ev.target.closest('.vn');
      if (vn) { unlock(); startAt(vn.parentNode); return; }
      var fn = ev.target.closest('.fn');
      if (fn && fn.nextElementSibling) { fn.nextElementSibling.hidden = !fn.nextElementSibling.hidden; return; }
      // klik op de tekst van een vers (niet op een link, niet bij tekst selecteren): voorlezen vanaf dat vers, in die taal
      var cel = ev.target.closest('.c');
      if (!cel || ev.target.closest('a') || cel.classList.contains('leeg')) return;
      var sel = window.getSelection && getSelection(); if (sel && String(sel).length) return;
      var k = ['g', 'e', 'n'].filter(function (x) { return cel.classList.contains(x); })[0];
      unlock(); startAt(cel.parentNode, k);
    });
    var det = document.querySelector('.lzbar .instel');
    document.addEventListener('click', function (ev) { if (det.open && !det.contains(ev.target)) det.open = false; });
    document.addEventListener('keydown', function (ev) { if (ev.key === 'Escape') det.open = false; });
    apply();
    setBtn();
  }

  var RATE = { g: '0.7', e: '1', n: '1' };
  function rate(k) { return +get('bg_lz_rate_' + k, RATE[k]); }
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
    // wat er getoond wordt: de gekozen taal, of (niet beschikbaar in dit hoofdstuk) de eerste die er wel is
    var pref = VOORKEUR[lang()].filter(function (k) { return have.indexOf(k) >= 0; });
    var a = have.indexOf(S.t1) >= 0 ? S.t1 : (have.indexOf(S.t2) >= 0 && S.par ? S.t2 : pref[0]);
    var b = have.indexOf(S.t2) >= 0 && S.t2 !== a ? S.t2 : (have.indexOf(S.t1) >= 0 && S.t1 !== a ? S.t1 : other(a));
    cols = S.par && have.length > 1 ? [a, b] : [a];
    fillLang($('lzT1'), S.t1); fillLang($('lzT2'), S.t2);
    $('lzPar').checked = S.par; $('lzT2').hidden = !S.par;
    art.classList.toggle('one', cols.length === 1);
    art.classList.toggle('two', cols.length === 2);
    document.querySelector('.wrap').classList.toggle('breed', cols.length === 2);
    ['g', 'e', 'n'].forEach(function (k) {
      var i = cols.indexOf(k);
      art.querySelectorAll('.c.' + k).forEach(function (c) {
        c.hidden = i < 0; c.style.order = i < 0 ? '' : i + 1;
      });
    });
    $('lzSwap').disabled = !S.par;
    document.querySelectorAll('.nl-only').forEach(function (e) { e.hidden = cols.indexOf('n') < 0; });
    fillMode(); cred();
  }

  function fillMode() {
    if (!art) return;
    var m = $('lzMode'), cur = get('bg_lz_mode', 'alt'), opts = [];
    if (cols.length === 2) opts.push(['alt', t(NAME[cols[0]]) + ' → ' + t(NAME[cols[1]])]);
    have.forEach(function (k) { opts.push([k, t(NAME[k])]); });
    m.innerHTML = '';
    opts.forEach(function (o) { var e = document.createElement('option'); e.value = o[0]; e.textContent = o[1]; m.appendChild(e); });
    var ok = opts.some(function (o) { return o[0] === cur; });
    m.value = ok ? cur : (cols.length === 2 ? 'alt' : cols[0]);
  }

  function fillVoices() {
    if (!art) return;
    ['g', 'e', 'n'].forEach(function (k) {
      var s = $('lzV' + k), want = get('bg_lz_voice_' + k, '');
      var rec = (art.dataset.audio || '').split(' ').indexOf(k) >= 0;
      s.innerHTML = '';
      var a = document.createElement('option'); a.value = ''; a.textContent = rec ? t('recorded') : t('autovoice'); s.appendChild(a);
      (PIPERS[k] || []).forEach(function (p) {
        var o = document.createElement('option'); o.value = 'piper:' + p[0]; o.textContent = 'Piper: ' + p[1]; s.appendChild(o);
      });
      voices(k).forEach(function (v) {
        var o = document.createElement('option'); o.value = v.voiceURI; o.textContent = v.name + ' (' + v.lang + ')'; s.appendChild(o);
      });
      s.value = want; if (s.value !== want) s.value = '';
      s.parentNode.hidden = have.indexOf(k) < 0;
    });
  }

  function cred() {
    if (!art) return;
    var out = [];
    var au = (art.dataset.audio || '').split(' ');
    ['g', 'e', 'n'].forEach(function (k) { var c = art.getAttribute('data-cred-' + k); if (c && au.indexOf(k) >= 0) out.push(t(NAME[k]) + ': ' + c); });
    Object.keys(PIPERS).forEach(function (k) {
      var pid = piperId(k), rec = au.indexOf(k) >= 0 && !get('bg_lz_voice_' + k, '');
      if (pid && !rec && (cols || []).indexOf(k) >= 0) PIPERS[k].forEach(function (p) { if (p[0] === pid) out.push(t(NAME[k]) + ': ' + t('piper') + ', ' + p[1] + ' (' + p[2] + ')'); });
    });
    $('lzCred').textContent = out.join(' · ');
  }

  // ---- afspelen ----
  function msg(s) { var m = $('lzMsg'); if (m) m.textContent = s || ''; }
  function rows() { return Array.prototype.slice.call(art.querySelectorAll('.vr')); }
  function buildSteps() {
    var mode = $('lzMode').value, per = get('bg_lz_per', 'v'), R = rows(), st = [];
    var langs = mode === 'alt' ? cols.slice() : [mode];
    if (langs.length === 2 && per === 'h') langs.forEach(function (k) { R.forEach(function (r) { st.push([r, k]); }); });
    else R.forEach(function (r) { langs.forEach(function (k) { st.push([r, k]); }); });
    return st.filter(function (s) { var c = s[0].querySelector('.c.' + s[1]); return c && !c.classList.contains('leeg'); });
  }
  function setBtn() {
    var b = $('lzPlay'); if (!b) return;
    b.querySelector('span').textContent = S.playing ? t('pause') : (S.paused ? t('resume') : t('read'));
    b.querySelector('svg').innerHTML = S.playing ? '<path d="M2 1h2.2v8H2zM5.8 1H8v8H5.8z"/>' : '<path d="M2 1l7 4-7 4z"/>';
    document.querySelector('.lzbar').classList.toggle('on', S.playing || !!S.paused);   // ook bij pauze in beeld (Marco 15 dec.)
  }
  function unlit() { art.querySelectorAll('.lit').forEach(function (e) { e.classList.remove('lit'); }); }
  function stopSound() {
    S.gen++;
    if (synth) synth.cancel();
    S.target = null; S.brug = false; if (S.a) { S.a.pause(); S.a.loop = false; S.a.muted = false; }
    clearInterval(S.poll);
  }
  // iOS: geluid en spraak mogen alleen starten vanuit een tik; ontgrendel ze dus meteen bij de eerste tik
  var STIL = 'data:audio/wav;base64,UklGRiQAAABXQVZFZm10IBAAAAABAAEARKwAAIhYAQACABAAZGF0YQAAAAA=';
  function unlock() {
    if (S.unlocked) return;
    S.unlocked = true;
    var a = el(), p = a.play(); if (p && p.then) p.then(function () { if (a.src === STIL) a.pause(); }).catch(function () { });
    if (synth) { try { var u = new SpeechSynthesisUtterance(' '); u.volume = 0; synth.speak(u); } catch (e) { } }
  }
  function toggle() {
    unlock();
    if (S.playing) { S.playing = false; S.paused = true; stopSound(); setBtn(); return; }
    if (!S.steps.length || S.i >= S.steps.length) { S.steps = buildSteps(); S.i = 0; }
    play();
  }
  function startAt(row, k) {
    stopSound();
    S.steps = buildSteps();
    var i = k ? S.steps.findIndex(function (s) { return s[0] === row && s[1] === k; }) : -1;
    if (i < 0) i = S.steps.findIndex(function (s) { return s[0] === row; });
    S.i = i < 0 ? 0 : i;
    play();
  }
  function restartIfPlaying() {
    if (!art) return;
    var row = S.steps[S.i] && S.steps[S.i][0];
    S.steps = buildSteps();
    if (S.playing && row) startAt(row); else { S.i = 0; setBtn(); }
  }
  function jump(d) {
    if (!S.steps.length) S.steps = buildSteps();
    var R = rows(), cur = S.steps[S.i] ? R.indexOf(S.steps[S.i][0]) : -1, n = R[Math.max(0, Math.min(R.length - 1, cur + d))];
    if (n) { if (S.playing) startAt(n); else { S.i = Math.max(0, S.steps.findIndex(function (s) { return s[0] === n; })); unlit(); n.querySelectorAll('.c:not([hidden])').forEach(function (c) { c.classList.add('lit'); }); n.scrollIntoView({ block: 'center', behavior: 'smooth' }); setBtn(); } }
  }
  function play() {
    if (!S.steps.length) { msg(t('notext')); return; }
    S.playing = true; S.paused = false; setBtn(); msg(''); mediaSession();
    var gen = S.gen;
    combineer(function () { if (gen === S.gen && S.playing) { msg(''); step(); } });
  }
  // Afwisselend voorlezen met twee ingesproken talen (Marco 16 dec.: stopte met vergrendeld scherm in parallelmodus):
  // in plaats van per vers van mp3 te wisselen (nieuwe bron laden lukt niet als de telefoon de pagina heeft stilgezet)
  // worden de verzen vooraf in de juiste volgorde aan elkaar geplakt tot één geluidsbestand. Dan speelt er één bestand
  // door en hoeft op de achtergrond alleen de snelheid per taal te wisselen.
  function combineer(cb) {
    S.comb = null;
    var page = art.dataset.page, au = (art.dataset.audio || '').split(' ');
    var AC = window.OfflineAudioContext || window.webkitOfflineAudioContext;
    if (!AC || !window.Promise || !S.steps.length) return cb();
    // per stap de bron: ingesproken mp3 (r), Piper (p); de stem van het apparaat kan niet mee (dan niet samenvoegen)
    var srt = S.steps.map(function (s) {
      var k = s[1];
      if (au.indexOf(k) >= 0 && !get('bg_lz_voice_' + k, '')) return 'r';
      return piperId(k) && !S.piperKapot ? 'p' : null;
    });
    if (srt.indexOf(null) >= 0) return cb();
    var piper = srt.indexOf('p') >= 0, ks = [];
    S.steps.forEach(function (s) { if (ks.indexOf(s[1]) < 0) ks.push(s[1]); });
    if (!piper && ks.length < 2) return cb();       // één ingesproken taal: speelt al als één mp3
    var key = page + '|' + S.steps.map(function (s) { return s[0].dataset.v + s[1]; }).join(',');
    if (S.combs && S.combs[key]) { S.comb = S.combs[key]; return cb(); }
    var SR = 22050, ctx = new AC(1, 1, SR);
    var dec = function (b) { return new Promise(function (y, n) { var r = ctx.decodeAudioData(b, y, n); if (r && r.then) r.then(y, n); }); };
    var mp3 = {};
    var rec = function (k) {
      if (!mp3[k]) mp3[k] = new Promise(function (y, n) { manifest(k, function (m) { m && m.v ? y(m) : n(); }); }).then(function (m) {
        return fetch(new URL(BASE() + 'audio/' + DIR[k] + '/' + m.src, location.href).href)
          .then(function (r) { if (!r.ok) throw 0; return r.arrayBuffer(); }).then(dec)
          .then(function (buf) { return { m: m, d: buf.getChannelData(0) }; });
      });
      return mp3[k];
    };
    var stap = function (i) {
      var s = S.steps[i], k = s[1];
      if (srt[i] === 'r') return rec(k).then(function (x) {
        var seg = x.m.v[s[0].dataset.v]; if (!seg) throw 0;
        return x.d.subarray(Math.floor(seg[0] * SR), Math.min(x.d.length, Math.ceil(seg[1] * SR)));
      });
      return piperWav(piperId(k), piperText(i)).then(function (u) { return fetch(u); }).then(function (r) { return r.arrayBuffer(); })
        .then(dec).then(function (buf) { return buf.getChannelData(0); });
    };
    // Piper: alle verzen van het hoofdstuk op volgorde maken (terwijl het eerste al speelt); ingesproken: alles tegelijk
    var gen = S.gen, delen = [];
    var volg = function (i) {
      if (i >= S.steps.length) return Promise.resolve();
      return stap(i).then(function (d) { delen[i] = d; if (piper && S.gen === gen && !S.comb) msg(t('prep') + ' ' + Math.round((i + 1) * 100 / S.steps.length) + '%'); return volg(i + 1); });
    };
    var maak = function () {
      var gap = Math.round(0.35 * SR), n = 0, map = {};
      delen.forEach(function (d, i) { map[i] = [n / SR, (n + d.length) / SR]; n += d.length + gap; });
      var buf = new ArrayBuffer(44 + n * 2), dv = new DataView(buf), w = function (o, z) { for (var j = 0; j < 4; j++) dv.setUint8(o + j, z.charCodeAt(j)); };
      w(0, 'RIFF'); dv.setUint32(4, 36 + n * 2, true); w(8, 'WAVE'); w(12, 'fmt '); dv.setUint32(16, 16, true); dv.setUint16(20, 1, true);
      dv.setUint16(22, 1, true); dv.setUint32(24, SR, true); dv.setUint32(28, SR * 2, true); dv.setUint16(32, 2, true); dv.setUint16(34, 16, true);
      w(36, 'data'); dv.setUint32(40, n * 2, true);
      var pcm = new Int16Array(buf, 44, n), o = 0;
      delen.forEach(function (d) { for (var j = 0; j < d.length; j++) { var v = d[j]; pcm[o + j] = v >= 1 ? 32767 : v <= -1 ? -32768 : v * 32767; } o += d.length + gap; });
      if (S.combs) Object.keys(S.combs).forEach(function (q) { URL.revokeObjectURL(S.combs[q].url); });
      S.combs = {};
      return (S.combs[key] = { key: key, page: page, url: URL.createObjectURL(new Blob([buf], { type: 'audio/wav' })), map: map });
    };
    if (piper) {
      // meteen beginnen (per vers); is het hele hoofdstuk klaar, dan verder met één bestand (blijft spelen met vergrendeld scherm)
      cb();
      volg(0).then(function () {
        if (S.gen !== gen && (!S.steps.length || S.steps.map(function (s) { return s[0].dataset.v + s[1]; }).join(',') !== key.split('|')[1])) return;
        var c = maak(); if (art.dataset.page === page) { S.comb = c; msg(''); }
      }).catch(function () { msg(''); });
      return;
    }
    msg(t('prep'));
    if (el().paused || S.a.src === STIL) { stilte(); S.brug = true; }
    Promise.all(S.steps.map(function (s, i) { return stap(i).then(function (d) { delen[i] = d; }); }))
      .then(function () { S.comb = maak(); cb(); }).catch(function () { cb(); });
  }
  function step() {
    if (!S.playing) return;
    if (S.i >= S.steps.length) return finish();
    var s = S.steps[S.i], row = s[0], k = s[1], cell = row.querySelector('.c.' + k);
    unlit(); cell.classList.add('lit');
    if (Date.now() - S.userScroll > 8000) {
      var r = row.getBoundingClientRect(), bar = document.querySelector('.lzbar').getBoundingClientRect().bottom;
      if (r.top < bar + 4 || r.bottom > innerHeight - 4) row.scrollIntoView({ block: 'center', behavior: 'smooth' });
    }
    var gen = ++S.gen, done = function () { if (gen !== S.gen || !S.playing) return; S.i++; step(); };
    var rec = (art.dataset.audio || '').split(' ').indexOf(k) >= 0 && !get('bg_lz_voice_' + k, '');
    var dev = function () { speak(k, plain(cell, k), gen, done); };
    var pid = piperId(k), viaPiper = pid && !S.piperKapot ? function () { playPiper(pid, k, S.i, gen, done, dev); } : dev;
    var c = S.comb;
    if (c && c.page === art.dataset.page && c.map[S.i] && c.key.split('|')[1] === S.steps.map(function (s) { return s[0].dataset.v + s[1]; }).join(','))
      return playSeg(c.url, c.map[S.i], k, gen, done, viaPiper);
    if (rec) return playRec(k, row.dataset.v, gen, done, viaPiper);
    viaPiper();
  }
  function speak(k, text, gen, done) {
    if (!synth) { msg(t('nospeech')); S.playing = false; setBtn(); return; }
    var v = voiceFor(k);
    if (!v && !voices(k).length && synth.getVoices().length) { msg(t('novoice').replace('{l}', t(NAME[k]))); return setTimeout(done, 50); }
    var parts = chunks(text), j = 0;
    (function next() {
      if (gen !== S.gen) return;
      if (j >= parts.length) return done();
      var u = new SpeechSynthesisUtterance(parts[j++]);
      if (v) { u.voice = v; u.lang = v.lang; } else u.lang = { g: 'el-GR', e: 'en-GB', n: 'nl-NL' }[k];
      u.rate = rate(k);
      u.onend = next;
      u.onerror = function (e) { if (e.error !== 'interrupted' && e.error !== 'canceled') next(); };
      S.u = u;                                   // anders ruimt Chrome hem op en komt onend nooit
      synth.speak(u);
    })();
  }
  function manifest(k, cb) {
    var page = art.dataset.page, key = k + '/' + page;
    if (S.man[key] !== undefined) return cb(S.man[key]);
    fetch(BASE() + 'audio/' + DIR[k] + '/' + page + '.json').then(function (r) { return r.ok ? r.json() : null; })
      .then(function (m) { S.man[key] = m; cb(m); }).catch(function () { S.man[key] = null; cb(null); });
  }
  // Ingesproken audio: één audio-element voor alle talen (blijft ook met vergrendeld scherm spelen: iOS en Android
  // laten een element dat al met een tik is gestart doorgaan). Het einde van een vers wordt bewaakt met timeupdate (dat
  // vuurt ook op de achtergrond) en een interval; volgt het volgende vers in dezelfde mp3 direct, dan speelt hij gewoon
  // door zonder te pauzeren of te springen (Marco 15 dec.: doorlezen bij vergrendeld scherm).
  function el() {
    if (S.a) return S.a;
    var a = S.a = new Audio(STIL);
    a.addEventListener('timeupdate', check); a.addEventListener('ended', check);
    a.addEventListener('ended', function () { if (S.brug) stilte(); });
    return a;
  }
  // Brug tussen twee stukken (andere taal laden, Piper rekent, volgend hoofdstuk): het element NIET pauzeren, want met een
  // vergrendeld scherm schort iOS/Android de pagina dan op en komt er geen volgend stuk meer (Marco 15 dec.). Hij speelt
  // gedempt door, en als de mp3 op is een stille lus, tot het volgende stuk begint.
  function stilteUrl() {
    if (S.stil) return S.stil;
    var n = 16000, b = new ArrayBuffer(44 + n), d = new DataView(b), w = function (o, x) { for (var i = 0; i < 4; i++) d.setUint8(o + i, x.charCodeAt(i)); };
    w(0, 'RIFF'); d.setUint32(4, 36 + n, true); w(8, 'WAVE'); w(12, 'fmt '); d.setUint32(16, 16, true); d.setUint16(20, 1, true);
    d.setUint16(22, 1, true); d.setUint32(24, 8000, true); d.setUint32(28, 8000, true); d.setUint16(32, 1, true); d.setUint16(34, 8, true);
    w(36, 'data'); d.setUint32(40, n, true); for (var i = 0; i < n; i++) d.setUint8(44 + i, 128);
    return (S.stil = URL.createObjectURL(new Blob([b], { type: 'audio/wav' })));
  }
  function stilte() {
    var a = el();
    a.dataset.url = ''; a.loop = true; a.muted = false; a.src = stilteUrl();
    var p = a.play(); if (p && p.catch) p.catch(function () { });
  }
  function brug() {
    var a = S.a;
    if (!a || a.paused) return;
    S.brug = true;
    if (a.ended || a.loop) return;
    a.muted = true;
  }
  function klaar(a) { S.brug = false; a.loop = false; a.muted = false; }
  function check() {
    var a = S.a, t = S.target;
    if (!t || t.gen !== S.gen) return;
    if (a.currentTime >= t.end || a.ended) {
      S.target = null;
      t.done();
      if (!S.target && S.a && !S.a.paused) { if (S.playing) brug(); else S.a.pause(); }
    }
  }
  function blob(url, cb, fail) {
    S.blobs = S.blobs || {};
    if (S.blobs[url]) return cb(S.blobs[url]);
    // de hele mp3 als blob: dan kan er altijd per vers gesprongen worden (ook zonder Range-ondersteuning)
    fetch(url).then(function (r) { if (!r.ok) throw 0; return r.blob(); })
      .then(function (bl) { S.blobs[url] = URL.createObjectURL(bl); cb(S.blobs[url]); }).catch(fail);
  }
  function playRec(k, v, gen, done, fallback) {
    manifest(k, function (m) {
      if (gen !== S.gen) return;
      if (!m || !m.v || !m.v[v]) return fallback();
      playSeg(new URL(BASE() + 'audio/' + DIR[k] + '/' + m.src, location.href).href, m.v[v], k, gen, done, fallback);
    });
  }
  function playSeg(url, seg, k, gen, done, fallback) {
    {
      var a = el();
      var target = { gen: gen, end: seg[1], done: done };
      // doorlopend: zelfde mp3, speelt al, en dit vers begint (bijna) waar hij nu is
      if (a.dataset.url === url && !a.paused && seg[0] > a.currentTime - 0.8 && seg[0] < a.currentTime + 1) {
        klaar(a); S.target = target; a.playbackRate = rate(k); return;
      }
      var go = function () {
        if (gen !== S.gen) return;
        klaar(a); a.currentTime = seg[0]; a.playbackRate = rate(k);
        S.target = target;
        var p = a.play(); if (p && p.catch) p.catch(function () { if (gen === S.gen) { S.target = null; fallback(); } });
        clearInterval(S.poll); S.poll = setInterval(check, 100);
      };
      if (a.dataset.url === url) return go();
      if (a.paused || a.src === STIL) { stilte(); S.brug = true; }
      if (url.indexOf('blob:') === 0) S.blobs = S.blobs || {}, S.blobs[url] = url;
      blob(url, function (b) {
        if (gen !== S.gen) return;
        a.dataset.url = url; a.src = b;
        a.addEventListener('loadedmetadata', function f() { a.removeEventListener('loadedmetadata', f); go(); });
        a.load();
      }, function () { fallback(); });
    }
  }
  // Piper: per vers een wav in de browser maken (het volgende vers alvast), afspelen met hetzelfde audio-element
  function piperMod() {
    if (!S.piperP) S.piperP = import(new URL(BASE() + 'piper/piper.js', location.href).href);
    return S.piperP;
  }
  function piperWav(id, text) {
    S.pw = S.pw || {};
    var key = id + '|' + text;
    if (!S.pw[key]) {
      S.pw[key] = piperMod().then(function (m) {
        return m.synth(id, text, function (p) {
          if (p.total && /\.onnx$/.test(p.url)) msg(t('piperload').replace('{p}', Math.round(p.loaded * 100 / p.total)));
        });
      }).then(function (b) { return URL.createObjectURL(b); });
      S.pw[key].catch(function () { delete S.pw[key]; });
    }
    return S.pw[key];
  }
  function piperText(i) {
    var s = S.steps[i]; if (!s) return null;
    var c = s[0].querySelector('.c.' + s[1]); return c ? plain(c, s[1]) : null;
  }
  function playPiper(id, k, i, gen, done, fallback) {
    if (el().paused || S.a.src === STIL) { stilte(); S.brug = true; }       // sessie levend houden terwijl Piper rekent
    piperWav(id, piperText(i)).then(function (url) {
      if (gen !== S.gen) return;
      msg('');
      // het volgende Engelse stuk alvast maken
      for (var j = i + 1; j < S.steps.length && j < i + 4; j++) if (piperId(S.steps[j][1]) === id) { piperWav(id, piperText(j)).catch(function () { }); break; }
      var a = el();
      klaar(a); a.dataset.url = ''; a.src = url; a.playbackRate = rate(k);
      S.target = { gen: gen, end: 1e9, done: done };
      var p = a.play(); if (p && p.catch) p.catch(function () { if (gen === S.gen) { S.target = null; fallback(); } });
      a.addEventListener('playing', function f() { a.removeEventListener('playing', f); a.playbackRate = rate(k); });
      clearInterval(S.poll); S.poll = setInterval(check, 100);
    }).catch(function () {
      if (gen !== S.gen) return;
      S.piperKapot = true; msg(t('piperfail')); fallback();
    });
  }

  // bediening op het vergrendelscherm / in de meldingen
  function mediaSession() {
    if (!('mediaSession' in navigator)) return;
    try {
      var h = document.querySelector('h1.ch');
      navigator.mediaSession.metadata = new MediaMetadata({ title: h ? h.textContent : document.title, artist: 'Septuaginta Bijbel' });
      navigator.mediaSession.setActionHandler('play', function () { if (!S.playing) toggle(); });
      navigator.mediaSession.setActionHandler('pause', function () { if (S.playing) toggle(); });
      navigator.mediaSession.setActionHandler('nexttrack', function () { jump(1); });
      navigator.mediaSession.setActionHandler('previoustrack', function () { jump(-1); });
    } catch (e) { }
  }
  function finish() {
    unlit();
    if ($('lzRepeat').checked) { S.i = 0; S.steps = buildSteps(); return step(); }
    if (S.plan) return planVerder();
    if ($('lzAuto').checked) return nextChapter();
    S.playing = false; S.i = 0; setBtn();
  }
  function nextChapter(naar) {
    var n = document.querySelector('.pnav a.next');
    if (!n && !naar) { S.playing = false; setBtn(); return; }
    var url = naar || n.href;
    fetch(url).then(function (r) { return r.text(); }).then(function (txt) {
      var d = new DOMParser().parseFromString(txt, 'text/html'), w = document.querySelector('.wrap'), nw = d.querySelector('.wrap');
      if (!nw) { location.href = url; return; }
      w.innerHTML = nw.innerHTML; document.title = d.title; history.pushState({}, '', url); window.scrollTo(0, 0);
      w.querySelectorAll('script').forEach(function (o) { if (o.src) return; var s = document.createElement('script'); s.textContent = o.textContent; o.replaceWith(s); });
      init();
      S.steps = buildSteps(); S.i = 0; play();
    }).catch(function () { location.href = url; });
  }

  // ---- jaarplan (Marco 16 dec.): 's ochtends het NT + een NT-canticle, 's avonds het OT + een psalm of OT-canticle ----
  var PT = {
    nl: { today: 'Vandaag', day: 'dag', morning: 'Ochtend', evening: 'Avond', read: 'Lezen', sing: 'Zingen',
      startm: 'Begin de ochtend', starte: 'Begin de avond', both: 'Beide lezingen achter elkaar', plan: 'Bijbel in een jaar',
      of: 'van', then: 'Daarna zingen', en: 'Engels', prev: 'Vorige dag', next: 'Volgende dag', back: 'Terug naar vandaag',
      hint: 'Druk op Voorlezen: de volgende hoofdstukken van vandaag volgen vanzelf.', done: 'De lezing van vandaag is klaar; zing nu het lied hierboven.',
      nt: 'Nieuwe Testament', ot: 'Oude Testament',
      intro: 'In een jaar het Nieuwe Testament twee keer en de Septuaginta één keer, in de volgorde waarin de boeken geschreven zijn of zich afspelen; alle psalmen en canticles twee keer.' },
    en: { today: 'Today', day: 'day', morning: 'Morning', evening: 'Evening', read: 'Read', sing: 'Sing',
      startm: 'Start the morning', starte: 'Start the evening', both: 'Both readings one after the other', plan: 'Bible in a year',
      of: 'of', then: 'Then sing', en: 'English', prev: 'Previous day', next: 'Next day', back: 'Back to today',
      hint: 'Press Read aloud: the next chapters of today follow by themselves.', done: 'Today’s reading is finished; now sing the song above.',
      nt: 'New Testament', ot: 'Old Testament',
      intro: 'In one year the New Testament twice and the Septuagint once, in the order in which the books were written or take place; all psalms and canticles twice.' }
  };
  function pt(k) { return (PT[lang()] || PT.nl)[k]; }
  function PBASE() { return art ? BASE() : (lang() === 'en' ? '../../lezer/' : ''); }
  function ROOT() { return lang() === 'en' ? '../../' : '../'; }
  function esc(x) { return String(x).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function planData(cb) {
    if (S.pd) return cb(S.pd);
    fetch(PBASE() + 'jaarplan.json').then(function (r) { return r.json(); }).then(function (d) { S.pd = d; cb(d); }).catch(function () { });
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
  function zangLink(d, k, cls) {
    var z = d.zang[k][lang() === 'en' ? 'en' : 'nl'];
    return '<a class="' + (cls || '') + '" href="' + esc(ROOT() + z[1]) + '">' + esc(z[0]) + '</a>' +
      (z[2] ? ' <span class="pl-en">' + esc(pt('en')) + '</span>' : '');
  }
  function lijst(d, n, deel) { var x = d.dagen[n - 1]; return deel === 'n' ? x.n : deel === 'o' ? x.o : x.n.concat(x.o); }
  function href(x, n, deel) { return x[0] + '-' + x[1] + '.html?plan=' + n + deel; }
  function datum(n) {
    var y = new Date().getFullYear(), d = new Date(y, 0, n);
    if (new Date(y, 1, 29).getMonth() === 1 && n >= 60) d = new Date(y, 0, n + 1);
    try { return d.toLocaleDateString(lang() === 'en' ? 'en-GB' : 'nl-NL', { weekday: 'long', day: 'numeric', month: 'long' }); } catch (e) { return ''; }
  }
  function vandaag(n) {
    var box = $('vandaag'); if (!box) return;
    planData(function (d) {
      var x = d.dagen[n - 1], deel = function (k, titel, lezing, zang, start) {
        var l = lijst(d, n, k);
        return '<div class="pl-deel"><h3>' + esc(titel) + ' <small>' + esc(k === 'n' ? pt('nt') : pt('ot')) + '</small></h3>' +
          '<p><span class="pl-k">' + esc(pt('read')) + '</span> <a href="' + esc(href(l[0], n, k)) + '">' + esc(hoofdstukken(d, l)) + '</a></p>' +
          '<p><span class="pl-k">' + esc(pt('sing')) + '</span> ' + zang.map(function (z) { return zangLink(d, z); }).join(' · ') + '</p>' +
          '<a class="lzbtn play" href="' + esc(href(l[0], n, k)) + '">' + PLAYSVG + esc(start) + '</a></div>';
      };
      var tn = dagnr(new Date());
      box.innerHTML = '<div class="pl-kop"><button type="button" class="lzbtn" id="plPrev" title="' + esc(pt('prev')) + '" aria-label="' + esc(pt('prev')) + '">‹</button>' +
        '<h2>' + esc(n === tn ? pt('today') : datum(n)) + ' <small>' + esc(pt('plan')) + ', ' + esc(pt('day')) + ' ' + n + (n === tn ? ' · ' + esc(datum(n)) : '') + '</small></h2>' +
        '<button type="button" class="lzbtn" id="plNext" title="' + esc(pt('next')) + '" aria-label="' + esc(pt('next')) + '">›</button></div>' +
        '<div class="pl-grid">' + deel('n', pt('morning'), x.n, [x.c], pt('startm')) + deel('o', pt('evening'), x.o, x.z, pt('starte')) + '</div>' +
        '<p class="pl-voet"><a class="lzbtn" href="' + esc(href(x.n[0], n, 'a')) + '">' + PLAYSVG + esc(pt('both')) + '</a>' +
        (n !== tn ? ' <button type="button" class="lzbtn" id="plNu">' + esc(pt('back')) + '</button>' : '') + '</p>' +
        '<p class="pl-intro">' + esc(pt('intro')) + '</p>';
      $('plPrev').onclick = function () { vandaag(n === 1 ? 365 : n - 1); };
      $('plNext').onclick = function () { vandaag(n === 365 ? 1 : n + 1); };
      if ($('plNu')) $('plNu').onclick = function () { vandaag(tn); };
    });
  }
  var PLAYSVG = '<svg viewBox="0 0 10 10" aria-hidden="true"><path d="M2 1l7 4-7 4z"/></svg>';
  function planInit() {
    if ($('vandaag')) { vandaag(dagnr(new Date())); return; }
    var m = /[?&]plan=(\d+)([noa])/.exec(location.search);
    S.plan = null;
    if (!m || !art) return;
    var n = Math.max(1, Math.min(365, +m[1])), deel = m[2], page = art.dataset.page;
    S.plan = { n: n, deel: deel };
    planData(function (d) {
      var l = lijst(d, n, deel), i = l.findIndex(function (x) { return x[0] + '-' + x[1] === page; });
      if (i < 0) { S.plan = null; return; }
      S.plan.lijst = l; S.plan.i = i;
      var x = d.dagen[n - 1], zang = deel === 'n' ? [x.c] : deel === 'o' ? x.z : [x.c].concat(x.z);
      var bar = document.createElement('div');
      bar.className = 'planbar';
      var titel = deel === 'n' ? pt('morning') : deel === 'o' ? pt('evening') : pt('morning') + ' + ' + pt('evening');
      bar.innerHTML = '<p class="pl-r1"><a href="index.html#vandaag">' + esc(pt('plan')) + '</a> · ' + esc(pt('day')) + ' ' + n + ' · <b>' + esc(titel) + '</b> · ' +
        (i + 1) + ' ' + esc(pt('of')) + ' ' + l.length + ': ' + esc(hoofdstukken(d, l)) + '</p>' +
        '<p class="pl-r2">' + (i > 0 ? '<a class="lzbtn" href="' + esc(href(l[i - 1], n, deel)) + '">‹</a> ' : '') +
        (i + 1 < l.length ? '<a class="lzbtn" href="' + esc(href(l[i + 1], n, deel)) + '">›</a> ' : '') +
        '<span class="pl-k">' + esc(pt('then')) + ':</span> ' + zang.map(function (z) { return zangLink(d, z, 'pl-zing'); }).join(' · ') + '</p>' +
        '<p class="pl-hint" id="plHint">' + esc(i + 1 < l.length ? pt('hint') : '') + '</p>';
      var old = document.querySelector('.planbar'); if (old) old.remove();
      var h = document.querySelector('h1.ch'); h.parentNode.insertBefore(bar, h);
    });
  }
  function planVerder() {
    var p = S.plan;
    if (p && p.lijst && p.i + 1 < p.lijst.length) {
      var x = p.lijst[p.i + 1];
      return nextChapter(new URL(href(x, p.n, p.deel), location.href).href);
    }
    S.playing = false; S.i = 0; setBtn();
    var hint = $('plHint');
    if (hint) { hint.textContent = pt('done'); hint.classList.add('klaar'); }
    document.querySelectorAll('.planbar .pl-zing').forEach(function (a) { a.classList.add('klaar'); });
    var b = document.querySelector('.planbar'); if (b) b.scrollIntoView({ block: 'center', behavior: 'smooth' });
  }

  ['wheel', 'touchmove'].forEach(function (e) { addEventListener(e, function () { S.userScroll = Date.now(); }, { passive: true }); });
  addEventListener('keydown', function (e) { if (/Arrow|Page|Home|End/.test(e.key)) S.userScroll = Date.now(); });
  addEventListener('popstate', function () { location.reload(); });
  addEventListener('pagehide', function () { if (synth) synth.cancel(); });
  init();
})();
