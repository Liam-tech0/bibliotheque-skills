#!/usr/bin/env bash
# setup_assets.sh — fetch the local runtime assets a composition needs (HyperFrames blocks CDNs at render time).
# usage: setup_assets.sh <project_dir>
#   assets/vendor/gsap.min.js  from npm (gsap ≥ 3.13 is free for all uses — https://gsap.com/licensing/)
#   assets/fonts/              Tinos (Times-metric serif, Apache 2.0) + Libre Franklin (OFL) latin woff2 from Google Fonts
#   To use a system font instead (e.g. Times New Roman on macOS), copy its .ttf into assets/fonts and list it in brand.json → fonts.files.
set -euo pipefail
P="$1"; mkdir -p "$P/assets/vendor" "$P/assets/fonts" "$P/assets/sfx" "$P/assets/music" "$P/assets/site" "$P/assets/broll"
if [ ! -f "$P/assets/vendor/gsap.min.js" ]; then
  T=$(mktemp -d); ( cd "$T" && npm init -y >/dev/null 2>&1 && npm i gsap --silent >/dev/null 2>&1 ); cp "$T/node_modules/gsap/dist/gsap.min.js" "$P/assets/vendor/gsap.min.js"; rm -rf "$T"; echo "gsap.min.js OK"
fi
UA="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0 Safari/537.36"
fetch(){ fam="$1"; tag="$2"; css=$(curl -sL -A "$UA" "https://fonts.googleapis.com/css2?family=$fam&display=swap")
  # one latin block per style; a variable font shows "font-weight: 400 900" → file name carries the range
  echo "$css" | python3 -c '
import re,sys
for blk in sys.stdin.read().split("@font-face"):
    if "/* latin */" not in blk: continue
    w=re.search(r"font-weight:\s*([0-9 ]+)",blk).group(1).strip().replace(" ","-"); s=re.search(r"font-style:\s*(\w+)",blk).group(1); u=re.search(r"url\((https[^)]+\.woff2)\)",blk).group(1)
    print(u,w,s)' | while read -r u w s; do curl -sL "$u" -o "$P/assets/fonts/$tag-$w-$s.woff2"; echo "  $tag-$w-$s.woff2"; done; }
[ -f "$P/assets/fonts/tinos-400-normal.woff2" ] || fetch "Tinos:ital,wght@0,400;0,700;1,400" tinos
[ -f "$P/assets/fonts/librefranklin-400-900-normal.woff2" ] || fetch "Libre+Franklin:wght@400..900" librefranklin
ls "$P/assets/fonts"
