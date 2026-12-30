#!/usr/bin/env bash
# make_sfx.sh — the 12-sound SFX kit (ElevenLabs sound-generation) + optional music bed, normalized to -3 dB peak with lead silence trimmed.
# usage: ELEVENLABS_API_KEY=… make_sfx.sh <assets_dir> [--music <seconds> ["prompt"]] [--skip-generate]
#   writes <assets_dir>/sfx/raw/*.mp3 (as generated) and <assets_dir>/sfx/*.mp3 (normalized, what build.py uses), <assets_dir>/music/bed.mp3
#   --skip-generate : only (re)normalize what is already in sfx/raw (no API calls)
# About 1/3 of generations come back near-silent: the script prints peak levels — regenerate the duds with a "loud, punchy" prompt.
set -euo pipefail
A="$1"; shift; mkdir -p "$A/sfx/raw" "$A/music"; SKIP=0; MUSIC_S=""; MUSIC_P="minimal modern cinematic instrumental bed, soft pulsing low strings, subtle sub-bass hits, light ticking percussion, confident and focused mood, designed to sit quietly under a voiceover, no vocals, no melody hooks"
while [ $# -gt 0 ]; do case "$1" in --skip-generate) SKIP=1;; --music) MUSIC_S="$2"; shift; if [ $# -gt 1 ] && [[ "$2" != --* ]]; then MUSIC_P="$2"; shift; fi;; esac; shift; done
gen(){ curl -s -X POST "https://api.elevenlabs.io/v1/sound-generation" -H "xi-api-key: $ELEVENLABS_API_KEY" -H "Content-Type: application/json" -d "{\"text\":\"$3\",\"duration_seconds\":$2,\"prompt_influence\":0.3}" -o "$A/sfx/raw/$1.mp3" -w "  $1 http=%{http_code} size=%{size_download}\n"; }
if [ $SKIP = 0 ]; then
  [ -n "${ELEVENLABS_API_KEY:-}" ] || { echo "ELEVENLABS_API_KEY is not set (or use --skip-generate)"; exit 1; }
  echo "generating kit…"
  gen whoosh 0.7 "fast clean cinematic whoosh swipe transition, loud and punchy"
  gen whip 0.5 "quick whip crack swish transition, loud"
  gen pop 0.5 "loud punchy UI pop click, short, very loud and crisp, bubble pop"
  gen stamp 0.6 "heavy rubber stamp slam on paper, loud punchy impact"
  gen ticks 1.0 "fast mechanical counter ticking, rapid cash register ticks, loud"
  gen impact 0.8 "deep punchy bass impact hit, loud cinematic sub boom"
  gen fire 0.8 "fire ignite whoosh burst, loud"
  gen scratch 0.6 "quick pen scratch strike-through on paper, loud"
  gen chaching 0.8 "cash register cha-ching bell, loud and bright"
  gen shimmer 1.0 "bright magical shimmer sparkle rise, loud"
  gen ding 0.7 "loud bright notification bell ding, very loud, clean and sharp"
  gen riser 1.5 "short cinematic riser build up tension, loud"
  if [ -n "$MUSIC_S" ]; then
    curl -s -X POST "https://api.elevenlabs.io/v1/music" -H "xi-api-key: $ELEVENLABS_API_KEY" -H "Content-Type: application/json" -d "{\"prompt\":\"$MUSIC_P\",\"music_length_ms\":$(( MUSIC_S * 1000 ))}" -o "$A/music/bed.mp3" -w "  music bed http=%{http_code} size=%{size_download}\n"
  fi
fi
echo "normalizing to -3 dB peak (lead silence trimmed)…"
for f in "$A"/sfx/raw/*.mp3; do n=$(basename "${f%.mp3}")
  peak=$(ffmpeg -nostdin -i "$f" -af "silenceremove=start_periods=1:start_threshold=-45dB,volumedetect" -f null - 2>&1 | grep -oE 'max_volume: [-0-9.]+' | awk '{print $2}')
  gain=$(python3 -c "print(round(-3.0-($peak),2))")
  ffmpeg -nostdin -v error -y -i "$f" -af "silenceremove=start_periods=1:start_threshold=-45dB,volume=${gain}dB" -c:a libmp3lame -q:a 2 "$A/sfx/$n.mp3"
  printf "  %-10s raw peak %6s dB → gain %+6s dB\n" "$n" "$peak" "$gain"
done
echo "kit ready: $(ls "$A"/sfx/*.mp3 | wc -l | tr -d ' ') sounds in $A/sfx"
