#!/bin/bash
# kit.sh <kit.zip> <new folder>: the macOS kit as a new player gets it, by clicks in its windows: unzip, open, "Generate & rebuild",
# "Confirm BIOS and Disc", PLAY. No file of the kit is replaced; only the copy's game.toml gets the port of our tests, because the
# setup starts the game again without our arguments. The disc is given with --disc (the system's file window cannot be scripted).
# The clicks are those of the Spyro and Crash Bandicoot 2 projects' kit.sh (same launcher). Pictures and logs in logs/kit.
# Afterwards the built program is <new folder>/build-release/Metal_Gear_Solid: tools/run/run.sh takes it as a build folder.
source "$(dirname "$0")/env.sh"; Z="$1"; K="$2"; L="$W/logs/kit"; CUE="$W/$(ls ISO/*.cue | head -1)"
[ -f "$Z" ] && [ -n "$K" ] && [ ! -e "$K" ] || { echo "kit.sh <kit.zip> <new folder>"; exit 2; }
rm -rf "$L"; mkdir -p "$L" "$K"; unzip -q "$Z" -d "$K"
"$PY" - "$K/game.toml" <<'PY'
import re, sys
p = sys.argv[1]; s = open(p).read(); s, n = re.subn(r'(?m)^\[runtime\][ \t]*$', '[runtime]\ndebug_port = 4475', s, count=1)
if not n: sys.exit('no [runtime] in ' + p)
open(p, 'w').write(s)
PY
busy() { lsof -nP -iTCP:4475 -sTCP:LISTEN >/dev/null 2>&1; }
busy && { echo "FAILED: port 4475 is taken"; exit 1; }
R=""; stop() { [ -n "$R" ] && { pkill -P $R 2>/dev/null; kill $R 2>/dev/null; wait $R 2>/dev/null; }; R=""
  for p in $(lsof -nP -t -iTCP:4475 -sTCP:LISTEN 2>/dev/null); do kill $p 2>/dev/null; done; return 0; }; trap stop EXIT
S="wait:120;shot:$L/1-open.png;click:374,783;wait:600;shot:$L/2.png;click:483,759;wait:600;shot:$L/3.png;click:969,820;wait:600;shot:$L/4.png;wait:100000000"
T=$(date +%s)
( cd "$K" && exec env -i HOME="$HOME" USER="$USER" TERM=xterm TMPDIR="$TMPDIR" PSX_VSYNC=0 LNG_TEST_HIDDEN=1 PSX_HIDDEN_WINDOW=1 PSX_DEBUG_SERVER=1 \
    SDL_AUDIO_DRIVER=dummy SDL_AUDIODRIVER=dummy LNG_SCRIPT="$S" \
    zsh -lc 'PATH="/opt/homebrew/bin:$PATH"; exec ./Metal_Gear_Solid "$@"' kit --disc "$CUE" ) > "$L/open.log" 2>&1 & R=$!
while [ $(( $(date +%s) - T )) -lt 2400 ]; do
  sleep 3
  busy && break
  kill -0 $R 2>/dev/null || break
done
busy || { echo "FAILED: the game did not start"; grep -v audiodiag "$L/open.log" | tail -30 | cut -c1-200; exit 1; }
echo "set up and running $(( $(date +%s) - T )) s after opening"; sleep 30; stop
B="$K/build-release"; ls -l "$B/Metal_Gear_Solid"; du -sh "$K" | cut -f1
[ -x "$B/overlay_toolchain/python/bin/python3" ] || { echo "FAILED: $B/overlay_toolchain has no Python (rule C67)"; exit 1; }
LC_ALL=C grep -aq 'histories are unavailable in player builds' "$B/Metal_Gear_Solid" || { echo "FAILED: not a player's build (rule C50)"; exit 1; }
echo "KIT OK"
