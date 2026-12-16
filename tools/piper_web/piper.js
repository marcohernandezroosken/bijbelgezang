// Piper in de browser (Voorleesbijbel: Engels en Nederlands buiten de ingesproken hoofdstukken). Gebundeld met esbuild
// naar docs/lezer/piper/piper.js door tools/piper_web/bouw.sh.
// Eigen lus (in plaats van TtsSession van @mintplex-labs/piper-tts-web): elk model uit rhasspy/piper-voices, ook de nieuwe
// Piper 1.5-modellen (ronnie, pim): de fonemen komen uit espeak-ng (wasm), de nummering uit het eigen model
// (phoneme_id_map, vowel_clusters). Model eenmalig van Hugging Face, daarna in OPFS bewaard.
import * as ort from 'onnxruntime-web/wasm';
import { createPiperPhonemize } from './node_modules/@mintplex-labs/piper-tts-web/dist/piper-o91UDS6e.js';

const here = new URL('.', import.meta.url).href;
const HF = 'https://huggingface.co/rhasspy/piper-voices/resolve/main/';
ort.env.wasm.wasmPaths = here;
ort.env.wasm.numThreads = self.crossOriginIsolated ? Math.min(navigator.hardwareConcurrency || 2, 4) : 1;

function pad(id) {            // en_US-john-medium -> en/en_US/john/medium/en_US-john-medium
  const [loc, naam, kw] = id.split('-');
  return `${loc.split('_')[0]}/${loc}/${naam}/${kw}/${id}`;
}
async function opfs(naam) {
  try {
    const dir = await (await navigator.storage.getDirectory()).getDirectoryHandle('piper', { create: true });
    return dir.getFileHandle(naam, { create: true });
  } catch (e) { return null; }
}
async function haal(url, progress) {
  const naam = url.split('/').pop(), fh = await opfs(naam);
  if (fh) { const f = await fh.getFile(); if (f.size > 0) return f; }
  const r = await fetch(url);
  if (!r.ok) throw new Error('download ' + r.status);
  const tot = +(r.headers.get('Content-Length') || 0), rd = r.body.getReader(), delen = [];
  let n = 0;
  for (;;) {
    const { done, value } = await rd.read();
    if (done) break;
    delen.push(value); n += value.length;
    if (progress) progress({ url, loaded: n, total: tot });
  }
  const b = new Blob(delen);
  if (fh) { try { const w = await fh.createWritable(); await w.write(b); await w.close(); } catch (e) { } }
  return b;
}

// fonemen via espeak-ng; de wasm-module draait één keer per aanroep (callMain), de data blijft in de browsercache
export function fonemen(text, voice) {
  return new Promise(async (ok, fout) => {
    try {
      const m = await createPiperPhonemize({
        print: (d) => ok(JSON.parse(d)),
        printErr: (e) => fout(new Error(e)),
        locateFile: (u) => here + (u.endsWith('.wasm') ? 'piper_phonemize.wasm' : u.endsWith('.data') ? 'piper_phonemize.data' : u),
      });
      m.callMain(['-l', voice, '--input', JSON.stringify([{ text }]), '--espeak_data', '/espeak-ng-data']);
    } catch (e) { fout(e); }
  });
}
function nummers(cfg, uit) {
  const map = cfg.phoneme_id_map, id = (p) => map[p];
  // geen losse fonemen beschikbaar: dan de nummering van de fonemiseerder zelf (oude modellen)
  const zinnen = uit.phonemes || null;
  if (!zinnen || !cfg.vowel_clusters) return uit.phoneme_ids;
  const ids = [];
  const clusters = cfg.vowel_clusters.map((c) => c.join(''));
  for (const zin of (Array.isArray(zinnen[0]) ? zinnen : [zinnen])) {
    let ph = Array.from(Array.isArray(zin) ? zin : String(zin));
    const samen = [];
    for (let i = 0; i < ph.length; i++) {
      const twee = ph[i] + (ph[i + 1] || '');
      if (clusters.includes(twee) && map[twee]) { samen.push(twee); i++; } else samen.push(ph[i]);
    }
    if (!ids.length) ids.push(...id('^'));
    for (const p of samen) { if (map[p]) { ids.push(...id(p)); ids.push(...id('_')); } }
  }
  ids.push(...id('$'));
  return ids;
}
function wav(pcm, sr) {
  const b = new ArrayBuffer(44 + pcm.length * 2), d = new DataView(b);
  const w = (o, s) => { for (let i = 0; i < 4; i++) d.setUint8(o + i, s.charCodeAt(i)); };
  w(0, 'RIFF'); d.setUint32(4, 36 + pcm.length * 2, true); w(8, 'WAVE'); w(12, 'fmt '); d.setUint32(16, 16, true);
  d.setUint16(20, 1, true); d.setUint16(22, 1, true); d.setUint32(24, sr, true); d.setUint32(28, sr * 2, true);
  d.setUint16(32, 2, true); d.setUint16(34, 16, true); w(36, 'data'); d.setUint32(40, pcm.length * 2, true);
  for (let i = 0; i < pcm.length; i++) d.setInt16(44 + i * 2, Math.max(-1, Math.min(1, pcm[i])) * 32767, true);
  return new Blob([b], { type: 'audio/wav' });
}
// lange teksten in zinnen (piper leest anders te snel/haperend)
function stukken(t) {
  const z = t.replace(/\s+/g, ' ').trim().match(/[^.!?;:·]+[.!?;:·]*\s*/g) || [];
  const uit = [];
  for (const s of z) { if (uit.length && (uit[uit.length - 1] + s).length < 200) uit[uit.length - 1] += s; else uit.push(s); }
  return uit.map((s) => s.trim()).filter(Boolean);
}

const modellen = {};
function model(id, progress) {
  if (!modellen[id]) {
    modellen[id] = (async () => {
      const cfg = JSON.parse(await (await haal(HF + pad(id) + '.onnx.json')).text());
      const buf = await (await haal(HF + pad(id) + '.onnx', progress)).arrayBuffer();
      const sess = await ort.InferenceSession.create(buf, { executionProviders: ['wasm'] });
      return { cfg, sess };
    })();
    modellen[id].catch(() => { delete modellen[id]; });
  }
  return modellen[id];
}

let rij = Promise.resolve();
export function synth(id, text, progress) {
  const p = rij.then(async () => {
    const { cfg, sess } = await model(id, progress);
    const inf = cfg.inference || {}, sr = cfg.audio.sample_rate, delen = [];
    for (const s of stukken(text)) {
      const uit = await fonemen(s, cfg.espeak.voice);
      const ids = nummers(cfg, uit);
      const feeds = {
        input: new ort.Tensor('int64', BigInt64Array.from(ids.map(BigInt)), [1, ids.length]),
        input_lengths: new ort.Tensor('int64', BigInt64Array.from([BigInt(ids.length)]), [1]),
        scales: new ort.Tensor('float32', Float32Array.from([inf.noise_scale ?? 0.667, inf.length_scale ?? 1, inf.noise_w ?? 0.8]), [3]),
      };
      if (cfg.num_speakers > 1) feeds.sid = new ort.Tensor('int64', BigInt64Array.from([0n]), [1]);
      const r = await sess.run(feeds);
      delen.push(r.output.data, new Float32Array(Math.round(sr * 0.25)));
    }
    const n = delen.reduce((a, d) => a + d.length, 0), pcm = new Float32Array(n);
    let k = 0; for (const d of delen) { pcm.set(d, k); k += d.length; }
    return wav(pcm, sr);
  });
  rij = p.catch(() => {});
  return p;
}
