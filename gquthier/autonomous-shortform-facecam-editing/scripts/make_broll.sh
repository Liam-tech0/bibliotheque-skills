#!/usr/bin/env bash
# make_broll.sh — synthesize smooth "site scroll" B-roll clips from a 1080-wide full-page PNG (no browser recording, no cookie banners).
# usage: make_broll.sh <page-1080.png> <out_dir> name:y0:y1:seconds [name:y0:y1:seconds ...]
#   y0/y1 = scroll positions (px from the top of the 1080-wide page); VH (env) = viewport height, default 760.
#   example: make_broll.sh assets/broll/page-1080.png assets/broll hero:0:620:5 pricing:1400:1900:4
set -euo pipefail
PNG="$1"; OUT="$2"; shift 2; VH="${VH:-760}"; mkdir -p "$OUT"
H=$(ffprobe -v error -show_entries stream=height -of csv=p=0 "$PNG")
for spec in "$@"; do IFS=: read -r name y0 y1 T <<<"$spec"
  y1=$(( y1 > H - VH ? H - VH : y1 ))
  ffmpeg -nostdin -v error -y -loop 1 -framerate 30 -i "$PNG" -t "$T" -vf "crop=1080:$VH:0:'$y0+($y1-$y0)*(1-cos(PI*min(t/$T\,1)))/2',format=yuv420p" -c:v libx264 -preset medium -crf 17 -g 30 -keyint_min 30 -sc_threshold 0 -an "$OUT/$name.mp4"
  echo "${name}.mp4  ${T}s  scroll ${y0}→${y1}"
done
