#!/bin/sh
# Bouwt docs/lezer/piper/ (Piper in de browser): de module, onnxruntime-web en de espeak-fonemiseerder.
# Eenmalig nodig (of na een update van de pakketten): sh tools/piper_web/bouw.sh
set -e
cd "$(dirname "$0")"
npm install --no-save --no-package-lock
OUT=../../docs/lezer/piper
rm -rf "$OUT" && mkdir -p "$OUT"
npx esbuild piper.js --bundle --format=esm --splitting --minify --platform=browser \
  --external:fs --external:path --outdir="$OUT"
cp node_modules/onnxruntime-web/dist/ort-wasm-simd-threaded.wasm node_modules/onnxruntime-web/dist/ort-wasm-simd-threaded.mjs \
   node_modules/@diffusionstudio/piper-wasm/build/piper_phonemize.wasm node_modules/@diffusionstudio/piper-wasm/build/piper_phonemize.data "$OUT"/
echo "klaar: $OUT"
