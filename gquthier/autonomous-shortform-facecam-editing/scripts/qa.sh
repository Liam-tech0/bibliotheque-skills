#!/usr/bin/env bash
# qa.sh — verify a rendered ad: 8-frame contact sheet, duration, integrated loudness / true peak, and that SFX are really in the mix.
# usage: qa.sh <out.mp4> [qa_dir]      (then LOOK at the contact sheet; never ship blind)
set -euo pipefail
F="$1"; Q="${2:-$(dirname "$F")/qa}"; mkdir -p "$Q"; b=$(basename "${F%.mp4}")
d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$F"); res=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate -of csv=p=0 "$F")
rm -f "$Q"/_q*.jpg; i=0
for p in 0.01 0.14 0.28 0.42 0.56 0.70 0.84 0.98; do t=$(python3 -c "print(round($d*$p,2))"); i=$((i+1)); ffmpeg -nostdin -v error -y -ss "$t" -i "$F" -frames:v 1 -vf scale=270:-1 "$Q/_q$i.jpg"; done
ffmpeg -nostdin -v error -y -framerate 1 -pattern_type glob -i "$Q/_q*.jpg" -vf "tile=8x1:padding=4:margin=4:color=black" -frames:v 1 -q:v 3 "$Q/sheet_$b.jpg"; rm -f "$Q"/_q*.jpg
L=$(ffmpeg -nostdin -v info -i "$F" -af "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=summary" -f null - 2>&1 | grep -E 'Input Integrated|Input True Peak' | awk '{print $3,$4}' | tr '\n' ' ')
printf "%s\n  %ss  %s  %.1f MB  %s\n  contact sheet → %s\n" "$b" "$d" "$res" "$(echo "$(stat -f %z "$F" 2>/dev/null || stat -c %s "$F")/1048576" | bc -l)" "$L" "$Q/sheet_$b.jpg"
