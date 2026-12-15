// Piper in de browser (voorleesbijbel, Engels buiten de ingesproken hoofdstukken). Gebundeld met esbuild naar
// docs/lezer/piper/piper.js door tools/piper_web/bouw.sh. Model: Hugging Face (eenmalig, daarna in OPFS bewaard).
import { TtsSession } from '@mintplex-labs/piper-tts-web';
const here = new URL('.', import.meta.url).href;
const paths = { onnxWasm: here, piperData: here + 'piper_phonemize.data', piperWasm: here + 'piper_phonemize.wasm' };
let sess = null, sessId = null, rij = Promise.resolve();
// één tegelijk: de sessie is niet herintreedbaar
export function synth(id, text, progress) {
  const p = rij.then(async () => {
    if (sessId !== id) {
      TtsSession._instance = null;
      sess = await TtsSession.create({ voiceId: id, progress, wasmPaths: paths });
      sessId = id;
    }
    return sess.predict(text);
  });
  rij = p.catch(() => {});
  return p;
}
