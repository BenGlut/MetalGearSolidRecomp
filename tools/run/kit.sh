#!/bin/bash
# kit.sh <kit.zip> <new folder>: the macOS kit as a new player gets it, by clicks in its windows: unzip, open, "Generate & rebuild",
# "Check tools", "Generate & rebuild", until the built game opens its own window. No file of the kit is touched. The disc is given with
# --disc (the system's file window cannot be scripted). The clicks and their places per window size are those of the Wipeout 3
# project's player.sh (same launcher). Pictures and logs in logs/kit.
# Afterwards the built program is <new folder>/build-release/Metal_Gear_Solid: tools/run/run.sh takes it as a build folder.
source "$(dirname "$0")/env.sh"; Z="$1"; K="$2"; L="$W/logs/kit"; CUE="$W/$(ls ISO/*.cue | head -1)"
[ -f "$Z" ] && [ -n "$K" ] && [ ! -e "$K" ] || { echo "kit.sh <kit.zip> <new folder>"; exit 2; }
rm -rf "$L"; mkdir -p "$L" "$K"; unzip -q "$Z" -d "$K"
K="$(cd "$K" && pwd)"; R=""; trap '[ -n "$R" ] && { pkill -P $R 2>/dev/null; kill $R 2>/dev/null; }; pkill -f "$K/build-release/" 2>/dev/null' EXIT
open_kit() {   # open_kit <launcher script>: what a double click does, with the PATH of a terminal
  cd "$K" && exec env -i HOME="$HOME" USER="$USER" TERM=xterm TMPDIR="$TMPDIR" PSX_VSYNC=0 LNG_TEST_HIDDEN=1 PSX_HIDDEN_WINDOW=1 \
    SDL_AUDIO_DRIVER=dummy SDL_AUDIODRIVER=dummy LNG_SCRIPT="$1" CUE="$CUE" \
    zsh -lc 'export PATH="$HOME/.local/bin:/opt/homebrew/bin:$PATH"; exec ./Metal_Gear_Solid --disc "$CUE"'; }
( open_kit "wait:60;shot:$L/probe.png;quit" ) > "$L/probe.log" 2>&1
size="$("$PY" -c 'import struct,sys; print("%dx%d" % struct.unpack(">II", open(sys.argv[1],"rb").read()[16:24]))' "$L/probe.png")"; echo "window $size"
case "$size" in                                    # "Check tools", then "Generate & rebuild"
  1100x880) CLICKS="323,548 366,766" ;; 1016x812) CLICKS="281,514 324,766" ;;
  *) echo "FAILED: no click positions for a window of $size (see $L/probe.png)"; exit 1 ;;
esac
S="wait:120;shot:$L/setup1.png"; n=1; for c in $CLICKS; do n=$((n+1)); S="$S;click:$c;wait:600;shot:$L/setup$n.png"; done
T=$(date +%s); ( open_kit "$S;wait:54000" ) > "$L/setup.log" 2>&1 & R=$!
for i in $(seq 720); do
  sleep 5; grep -q "game config .*build-release" "$L/setup.log" && break; kill -0 $R 2>/dev/null || break
  [ "$i" = 360 ] && [ ! -d "$K/build-release" ] && { echo "nothing is being built after 30 minutes: see $L/setup*.png"; break; }
done
grep -q "game config .*build-release" "$L/setup.log" || { echo "FAILED: the built game did not open"; grep -v audiodiag "$L/setup.log" | tail -20 | cut -c1-200; exit 1; }
echo "built, and the game's window opened by itself: $(( $(date +%s) - T )) s"; sleep 10
B="$K/build-release"; ls -l "$B/Metal_Gear_Solid"; du -sh "$K" | cut -f1
[ -x "$B/overlay_toolchain/python/bin/python3" ] || { echo "FAILED: $B/overlay_toolchain has no Python (rule C67)"; exit 1; }
LC_ALL=C grep -aq 'histories are unavailable in player builds' "$B/Metal_Gear_Solid" || { echo "FAILED: not a player's build (rule C50)"; exit 1; }
echo "KIT OK"
