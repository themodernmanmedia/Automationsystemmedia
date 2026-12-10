#!/usr/bin/env bash
# One-time setup for Rook Studio: local TTS (Kokoro-82M, Apache-2.0) + voice pack.
# Needs: python3, ffmpeg, node + the preinstalled Playwright/Chromium.
set -euo pipefail
CACHE="${ROOK_STUDIO_CACHE:-$HOME/.cache/rook-studio}"
M="$CACHE/kokoro"
mkdir -p "$M/voices"
python3 -c "import kokoro_onnx, soundfile" 2>/dev/null || pip install -q kokoro-onnx soundfile
B=https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX/resolve/main
[ -s "$M/model.onnx" ] || curl -fsSL -o "$M/model.onnx" "$B/onnx/model.onnx"
for v in am_michael am_fenrir am_onyx am_puck am_eric am_adam am_liam bm_george bm_fable bm_lewis bm_daniel \
         af_heart af_bella af_nicole af_sky af_sarah af_nova bf_emma bf_isabella bf_alice; do
  [ -s "$M/voices/$v.bin" ] || curl -fsSL -o "$M/voices/$v.bin" "$B/voices/$v.bin"
done
python3 - "$M" <<'PY'
import sys, glob, os, numpy as np
m = sys.argv[1]
v = {os.path.basename(p)[:-4]: np.fromfile(p, dtype=np.float32).reshape(-1, 1, 256)
     for p in glob.glob(m + '/voices/*.bin')}
np.savez(m + '/voices.npz', **v)
print('voices:', len(v))
PY
command -v ffmpeg >/dev/null || { echo "ffmpeg missing"; exit 1; }
node -e "require('playwright')" 2>/dev/null || echo "WARN: playwright not resolvable from node; set NODE_PATH or npm i playwright"
echo "Rook Studio ready: $CACHE"
