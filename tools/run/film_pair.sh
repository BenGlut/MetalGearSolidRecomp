#!/bin/bash
# film_pair.sh [HD pack folder, default: build-release's]: the same 16 seconds of film_pair_plan.txt twice on build-quick, with the pack and dithering off (logs/film-hd),
# then the disc's textures with the console's dithering (logs/film-org). logs/film-pick holds both films, their take.txt and nine pictures of each.
set -u; cd "$(dirname "$0")/../.."; export PATH="$PATH:/opt/homebrew/bin"
PACK="${1:-build-release/mods/texture-packs/SLUS-00594-dualpass}"
[ -d "$PACK/replacements" ] || { echo "no pack in $PACK" >&2; exit 1; }; P="$(cd "$PACK" && pwd)"
export IR=4x PSX_X_DEBUG_PAUSE=1 PLAN=tools/run/film_pair_plan.txt BEFORE='turbo:1 wait:3600 wait:3600 wait:3600 turbo:0 wait:60'
rm -rf logs/film-hd logs/film-org logs/film-pick
for t in hd org; do
  rm -rf saves-film build-quick/mods/state.toml
  if [ $t = hd ]; then tools/run/hd_state.sh build-quick "$P" true false; else export PSX_DITHERING=1; fi
  CARDS=saves-film tools/run/run.sh build-quick tools/run/film.py logs/film-$t > logs/film-$t.log 2>&1; echo "$t $?"
  grep -E "FILM OK|FAIL|the second play|unknown dispatches" logs/film-$t.log
  python3 tools/run/media.py mp4 logs/film-$t; mkdir -p logs/film-pick/$t
  cp logs/film-$t/take.mp4 logs/film-$t/take.txt logs/film-pick/$t/
  for i in 0000 0060 0120 0180 0240 0300 0360 0420 0479; do cp logs/film-$t/frames/f$i.png logs/film-pick/$t/; done
done
rm -f build-quick/mods/state.toml
