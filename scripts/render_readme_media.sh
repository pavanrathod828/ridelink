#!/usr/bin/env bash
# Render every README animation from docs/readme/src/.
#
#   scripts/render_readme_media.sh                        # everything, about 2 minutes
#   scripts/render_readme_media.sh hero demo              # only these: hero demo explainers results
#
# Writes docs/readme/*.webp, docs/readme/still/*.webp (shown under prefers-reduced-motion) and
# docs/readme/results.svg, plus full-quality MP4s in deliverables-media/ (git-ignored).
#
# Render-time tools, installed here on first use and never needed by the app:
#   HyperFrames and GSAP, with a static ffmpeg   docs/readme/src/hyperframes/node_modules
#   Manim Community                              docs/readme/src/manim/.venv
# You need first: Node 22.19+, Cairo and pkg-config for Manim (macOS: brew install cairo pkg-config,
# Debian: apt install libcairo2-dev libpango1.0-dev pkg-config), and the repo's .venv with
# requirements-dev.txt and `python -m playwright install chromium`.

set -euo pipefail
cd "$(dirname "$0")/.."
ROOT=$PWD
SRC=$ROOT/docs/readme/src
OUT=$ROOT/docs/readme
MP4=$ROOT/deliverables-media
HF=$SRC/hyperframes
MANIM=$SRC/manim/.venv
PY=${PYTHON:-$ROOT/.venv/bin/python}
FPS=24                                        # for the WebPs; the MP4s are 60
BUILD=$(mktemp -d)
trap 'rm -rf "$BUILD"' EXIT
mkdir -p "$OUT/still" "$MP4"

export HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1

want() { [[ " ${TARGETS[*]} " == *" $1 "* ]]; }
TARGETS=("$@")
[[ $# -gt 0 ]] || TARGETS=(hero demo explainers results)
size() { printf '  %-34s %6d KB\n' "${1#"$ROOT"/}" "$(($(wc -c <"$1") / 1024))"; }

setup_node() {
  [[ -d $HF/node_modules ]] || (cd "$HF" && npm ci)
  FFMPEG=$HF/node_modules/ffmpeg-static/ffmpeg
  local os arch
  os=$(node -p process.platform) arch=$(node -p process.arch)
  export HYPERFRAMES_FFMPEG_PATH=$FFMPEG
  export HYPERFRAMES_FFPROBE_PATH=$HF/node_modules/ffprobe-static/bin/$os/$arch/ffprobe
}

setup_project() {                             # copy what a composition needs next to it
  mkdir -p "$HF/$1/assets/fonts"
  cp "$SRC"/fonts/*.ttf "$HF/$1/assets/fonts/"
  cp "$HF"/node_modules/gsap/dist/{gsap,DrawSVGPlugin}.min.js "$HF/$1/assets/"
}

frames() {                                    # frames PROJECT DIR FPS [VARIABLES]: lossless PNGs
  local vars=${4:-}
  "$HF/node_modules/.bin/hyperframes" render "$HF/$1" -o "$2" --format png-sequence --fps "$3" \
    --variables "${vars:-"{}"}" --strict >"$BUILD/log" 2>&1 || { cat "$BUILD/log"; exit 1; }
}

mp4() {                                       # mp4 PATTERN FPS OUT CRF
  "$FFMPEG" -nostdin -v error -y -framerate "$2" -i "$1" -vf format=yuv420p -c:v libx264 -preset veryfast \
    -crf "$4" -color_primaries bt709 -color_trc bt709 -colorspace bt709 -movflags +faststart "$3"
  size "$3"
}

# Lossless: these are flat graphics, so it costs about 1 MB, and the lossy animation encoder leaves
# ghosts of anything that fades out. The demo is a photograph-like map and has its own encoder.
webp() {                                      # webp PATTERN IN_FPS OUT SIZE RADIUS STILL_AT
  local mask=$BUILD/mask-$4-$5.png alpha w=${4%x*} h=${4#*x}
  [[ -f $mask ]] || "$FFMPEG" -nostdin -v error -y -f lavfi -i "color=black:s=$((w * 2))x$((h * 2)),format=gray,geq=lum='255*lte(hypot(max(0,abs(X-$w+.5)-$w+2*$5),max(0,abs(Y-$h+.5)-$h+2*$5)),2*$5)',scale=$w:$h:flags=area" -frames:v 1 "$mask"
  alpha="[0]fps=$FPS,scale=$w:$h:flags=lanczos,format=rgba[a];[1]format=gray[m];[a][m]alphamerge=shortest=1"
  "$FFMPEG" -nostdin -v error -y -framerate "$2" -i "$1" -loop 1 -framerate "$FPS" -i "$mask" -filter_complex "$alpha" \
    -c:v libwebp_anim -lossless 1 -quality 80 -compression_level 6 -loop 0 -an "$3"
  still "$1" "$2" "$3" "$4" "$5" "$6"
  size "$3"
}

still() {                                     # the frame readers get under prefers-reduced-motion
  "$FFMPEG" -nostdin -v error -y -framerate "$2" -i "$1" -i "$BUILD/mask-$4-$5.png" -filter_complex \
    "[0]select='gte(t,$6)',scale=${4%x*}:${4#*x}:flags=lanczos,format=rgba[a];[1]format=gray[m];[a][m]alphamerge" \
    -frames:v 1 -c:v libwebp -quality 85 "$OUT/still/$(basename "$3")"
}

hero() {
  setup_node; setup_project hero
  "$PY" "$SRC/hero_data.py" "$HF/hero/assets/hero.js"
  for theme in dark light; do
    frames hero "$BUILD/hero-$theme" 60 "{\"theme\":\"$theme\"}"
    mp4 "$BUILD/hero-$theme/frame_%06d.png" 60 "$MP4/hero-$theme.mp4" 18
    rm -rf "$BUILD/hero-$theme"
    frames hero "$BUILD/hero-$theme" "$FPS" "{\"theme\":\"$theme\"}"
    webp "$BUILD/hero-$theme/frame_%06d.png" "$FPS" "$OUT/hero-$theme.webp" 1600x520 20 5.5
  done
  # One still for both themes: GitHub's theme switch overwrites a media query that mentions the color
  # scheme, so a dark-and-reduced-motion source would also freeze the hero for everyone else.
  rm -f "$OUT/still/hero-light.webp"
}

demo() {
  setup_node; setup_project demo
  "$PY" "$SRC/capture_app.py" "$HF/demo/assets"
  frames demo "$BUILD/demo60" 60
  mp4 "$BUILD/demo60/frame_%06d.png" 60 "$MP4/demo.mp4" 23
  rm -rf "$BUILD/demo60"
  frames demo "$BUILD/demo" "$FPS"
  "$PY" "$SRC/encode_webp.py" "$BUILD/demo" "$OUT/demo.webp" --width 1200 --fps "$FPS" --radius 15 --still 80 --moving 32
  "$PY" "$SRC/encode_webp.py" "$BUILD/demo" "$OUT/still/demo.webp" --width 1200 --fps "$FPS" --radius 15 --at 12.5
  size "$OUT/demo.webp"
}

explainers() {
  setup_node
  if [[ ! -x $MANIM/bin/manim ]]; then
    "${MANIM_PYTHON:-python3}" -m venv "$MANIM"
    "$MANIM/bin/pip" install -q -r "$SRC/manim/requirements.txt"
  fi
  local scene name at
  while read -r scene name at; do
    (cd "$SRC/manim" && PATH=$(dirname "$FFMPEG"):$PATH "$MANIM/bin/manim" render -t --format mov -v WARNING \
      --progress_bar none --media_dir "$BUILD/manim" scenes.py "$scene" >"$BUILD/log" 2>&1) || { cat "$BUILD/log"; exit 1; }
    local dir=$BUILD/$scene                    # -t is Manim's lossless output; the scenes paint their own background
    local pattern=$dir/%06d.png
    mkdir -p "$dir"
    "$FFMPEG" -nostdin -v error -i "$(find "$BUILD/manim" -name "$scene.mov")" -pix_fmt rgb24 "$pattern"
    mp4 "$pattern" 60 "$MP4/$name.mp4" 18
    webp "$pattern" 60 "$OUT/$name.webp" 1280x720 28 "$at"
  done <<<"ShortestPaths shortest_paths 8
GreedyVsFlow greedy_vs_flow 8.5
StableMatching stable_matching 7"
}

results() { "$PY" "$SRC/results_svg.py" "$OUT/results.svg"; }

for target in hero demo explainers results; do
  if want "$target"; then echo "$target"; "$target"; fi
done
