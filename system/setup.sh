#!/usr/bin/env bash
# Reels Studio bootstrap: installs everything the scripts need into ~/reels-tools (override with REELS_TOOLS).
# Idempotent: re-running skips what is already there. ~3-5 min on a fresh cloud workspace (~700 MB download).
# Only uses hosts that are normally reachable from a Claude workspace: PyPI, npm, GitHub (+ media.githubusercontent).
# HuggingFace / OpenAI model CDNs are usually blocked, which is why models come from GitHub releases.
set -euo pipefail
T="${REELS_TOOLS:-$HOME/reels-tools}"; mkdir -p "$T/models" "$T/fonts"; cd "$T"
say(){ printf '\n== %s\n' "$*"; }

say "system tools"
for b in ffmpeg ffprobe node npm python3; do command -v $b >/dev/null || { echo "MISSING: $b"; exit 1; }; done
node -e 'process.exit(+process.versions.node.split(".")[0]>=22?0:1)' || echo "WARN: HyperFrames wants Node 22+"
CHROME=$(command -v google-chrome || command -v chromium || command -v chromium-browser || true); echo "chrome: ${CHROME:-none (Remotion/HyperFrames will try to download one)}"

say "python packages"
pip install -q --break-system-packages kokoro-onnx sherpa-onnx soundfile opencv-python-headless numpy fonttools brotli 2>&1 | grep -v -i "warning" || true

say "models (GitHub releases)"
get(){ [ -s "$2" ] || { echo "  downloading $(basename "$2")"; curl -fsSL --retry 3 -o "$2.part" "$1" && mv "$2.part" "$2"; }; }
get https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.int8.onnx models/kokoro-v1.0.int8.onnx
get https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin models/voices-v1.0.bin
get https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx models/yunet.onnx
P=models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8
if [ ! -s "$P/encoder.int8.onnx" ]; then
  get https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8.tar.bz2 models/parakeet.tar.bz2
  tar xjf models/parakeet.tar.bz2 -C models && rm models/parakeet.tar.bz2
fi

say "node packages (Remotion, HyperFrames, GSAP, fonts)"
[ -f package.json ] || npm init -y >/dev/null
npm i --silent remotion@4 @remotion/cli@4 @remotion/renderer@4 react@19 react-dom@19 hyperframes gsap@3 \
  @fontsource/poppins @fontsource/montserrat @fontsource/anton @fontsource/bebas-neue @fontsource/inter

say "caption fonts -> TTF (libass needs TTF/OTF)"
python3 -I - "$T" <<'EOF'
import os, sys
from fontTools.ttLib import TTFont
T = sys.argv[1]
for fam, w in [("poppins","800"),("poppins","900"),("montserrat","900"),("montserrat","800"),("anton","400"),("bebas-neue","400"),("inter","800")]:
    src = f"{T}/node_modules/@fontsource/{fam}/files/{fam}-latin-{w}-normal.woff2"; dst = f"{T}/fonts/{fam}-{w}.ttf"
    if os.path.exists(src) and not os.path.exists(dst):
        f = TTFont(src); f.flavor = None; f.save(dst); print("  font", fam, w)
EOF
mkdir -p ~/.fonts && cp -n fonts/*.ttf ~/.fonts/ 2>/dev/null || true; fc-cache -f >/dev/null 2>&1 || true

say "optional: reference skills (read, don't blindly run)"
mkdir -p vendor
for r in remotion-dev/skills heygen-com/hyperframes browser-use/video-use; do
  d="vendor/$(echo $r | tr / _)"; [ -d "$d" ] || git clone -q --depth 1 "https://github.com/$r.git" "$d" || echo "  skip $r"
done

say "self-test"
python3 -I -c "import kokoro_onnx, sherpa_onnx, cv2; print('python ok')"
echo "export PATH=\"$T/node_modules/.bin:\$PATH\"   # adds remotion + hyperframes CLIs"
echo "READY: $T"
