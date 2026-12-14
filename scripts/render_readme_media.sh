#!/usr/bin/env bash
# Render every README animation from docs/readme/src/.
#
#   scripts/render_readme_media.sh                        # everything, about 10 minutes
#   scripts/render_readme_media.sh hero demo              # only these, see TARGETS below
#
# Writes docs/readme/*.webp, docs/readme/still/* (shown under prefers-reduced-motion) and
# docs/readme/presentation-poster.png, plus full-quality MP4s in deliverables-media/ (git-ignored).
# `talk` (the poster and the trailer) needs the class recording: RECORDING=/path/to.mp4, or it is
# downloaded once from the presentation-recording release (51 MB).
#
# What each film uses, and the licenses: docs/readme/src/README.md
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
RELEASE=https://github.com/pavanrathod828/ridelink/releases/download/presentation-recording/RideLink_Presentation_Recording_trimmed.mp4
# Lemo-Opuscar's isometric engine (MIT), fetched at a fixed commit and checked
LEMO_ISO=https://raw.githubusercontent.com/lemomo-ai/lemo-opuscar/439b98af08b04400f8fd8a8dd19cd773c0c96532/styles/iso-infographic/demo/engine.js
LEMO_ISO_SHA=0c2fd6fb834acda6bbe708caa3360e59e4c1573e34bf3d5edb6f624c9f2a3eae
BUILD=$(mktemp -d)
trap 'rm -rf "$BUILD"' EXIT
mkdir -p "$OUT/still" "$MP4"

export HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1

TARGETS=("$@")
[[ $# -gt 0 ]] || TARGETS=(hero demo pipeline explainers results talk)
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
  cp "$HF/kit/kit.css" "$HF/node_modules/gsap/dist/gsap.min.js" "$HF/$1/assets/"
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

film() {                                      # film PROJECT NAME STILL_AT ENCODER_OPTIONS... [-- VARIABLES]
  local project=$1 name=$2 at=$3 vars='' opts=()
  shift 3
  while (($#)); do [[ $1 == -- ]] && { vars=$2; break; }; opts+=("$1"); shift; done
  frames "$project" "$BUILD/$name-60" 60 "$vars"
  mp4 "$BUILD/$name-60/frame_%06d.png" 60 "$MP4/$name.mp4" 18
  rm -rf "$BUILD/$name-60"
  frames "$project" "$BUILD/$name" "$FPS" "$vars"
  "$PY" "$SRC/encode_webp.py" "$BUILD/$name" "$OUT/$name.webp" --fps "$FPS" "${opts[@]}"
  "$PY" "$SRC/encode_webp.py" "$BUILD/$name" "$OUT/still/$name.webp" --fps "$FPS" "${opts[@]}" --at "$at"
}

# Lossless, for Manim's flat graphics: about 0.5 MB each.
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
    film hero "hero-$theme" 5.5 --width 1600 --radius 20 --still 86 --moving 60 --start 5.2 -- "{\"theme\":\"$theme\"}"
  done
  # One still for both themes: GitHub's theme switch overwrites a media query that mentions the color
  # scheme, so a dark-and-reduced-motion source would also freeze the hero for everyone else.
  rm -f "$OUT/still/hero-light.webp"
}

demo() {
  setup_node; setup_project demo
  "$PY" "$SRC/capture_app.py" "$HF/demo/assets"
  film demo demo 12.5 --width 1200 --radius 15 --still 80 --moving 30
}

pipeline() {
  setup_node; setup_project pipeline
  "$PY" "$SRC/pipeline_data.py" "$HF/pipeline/assets/pipeline.js"
  local engine=$HF/pipeline/assets/lemo-iso.js
  [[ -f $engine ]] || curl -fsSL "$LEMO_ISO" -o "$engine"
  [[ $(openssl dgst -sha256 -r "$engine" | cut -d' ' -f1) == "$LEMO_ISO_SHA" ]] || { echo "$engine: wrong checksum" >&2; exit 1; }
  film pipeline pipeline 0 --width 1600 --radius 20 --still 84 --moving 45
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

results() {
  setup_node; setup_project results
  "$PY" "$SRC/results_data.py" "$HF/results/assets/results.js"
  film results results 5 --width 1600 --radius 20 --still 88 --moving 70 --start 4.2
  "$FFMPEG" -nostdin -v error -y -i "$OUT/still/results.webp" "$OUT/still/results.png"
  rm "$OUT/still/results.webp"
  size "$OUT/still/results.png"
}

talk() {                                      # the presentation poster and trailer
  setup_node; setup_project poster; setup_project trailer
  local recording=${RECORDING:-$MP4/presentation-recording.mp4} master=$BUILD/trailer.mp4 pass
  [[ -f $recording ]] || curl -fL "$RELEASE" -o "$recording"
  FFMPEG=$FFMPEG "$PY" "$SRC/talk_clips.py" "$recording" "$HF/trailer/assets" "$HF/poster/assets"

  frames poster "$BUILD/poster" 1
  "$PY" "$SRC/encode_webp.py" "$BUILD/poster" "$OUT/presentation-poster.png" --width 1600 --fps 1 --radius 20 --at 0
  size "$OUT/presentation-poster.png"

  "$HF/node_modules/.bin/hyperframes" render "$HF/trailer" -o "$master" --fps 25 --quality high --strict \
    >"$BUILD/log" 2>&1 || { cat "$BUILD/log"; exit 1; }
  for pass in 1 2; do                         # two passes, to land under 9.5 MB: what GitHub accepts on any plan
    local out=(-an -f null /dev/null)
    [[ $pass == 1 ]] || out=(-c:a aac -b:a 128k -movflags +faststart "$MP4/presentation-trailer.mp4")
    "$FFMPEG" -nostdin -v error -y -i "$master" -c:v libx264 -preset slower -tune animation -b:v 740k -pass "$pass" \
      -passlogfile "$BUILD/x264" -pix_fmt yuv420p "${out[@]}"
  done
  size "$MP4/presentation-trailer.mp4"
}

for target in "${TARGETS[@]}"; do
  case $target in
    hero | demo | pipeline | explainers | results | talk) echo "$target"; "$target" ;;
    *) echo "unknown target: $target" >&2; exit 2 ;;
  esac
done
