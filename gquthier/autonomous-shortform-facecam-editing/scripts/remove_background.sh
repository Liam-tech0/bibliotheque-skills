#!/usr/bin/env bash
# remove_background.sh — cutout variant: person on transparent WebM (u2net via hyperframes remove-background), band then vert.
# usage: remove_background.sh <project_dir> [--device coreml|cpu|cuda] [--quality fast|balanced|best]
# Works on FROZEN copies (band-src.mp4 / vert-src.mp4): never overwrite band.mp4 while this runs, the reader stalls silently.
# Slow: ~15 min per 45 s of 1000x1000 on Apple Silicon (VP9 alpha encoding dominates). Run in the background.
set -euo pipefail
P="$1"; shift; DEV="coreml"; Q="balanced"
while [ $# -gt 0 ]; do case "$1" in --device) DEV="$2"; shift;; --quality) Q="$2"; shift;; esac; shift; done
for c in band vert; do cp "$P/media/$c.mp4" "$P/media/$c-src.mp4"; s=$(date +%s)
  ( cd "$P" && npx -y hyperframes remove-background "media/$c-src.mp4" -o "media/$c-cut.webm" --device "$DEV" --quality "$Q" 2>&1 | grep -v 'npm warn' | tail -2 )
  echo "[$c] $(( $(date +%s) - s ))s → $(ffprobe -v error -show_entries stream=codec_name,pix_fmt,width,height -of csv=p=0 "$P/media/$c-cut.webm" | head -1)"
done
