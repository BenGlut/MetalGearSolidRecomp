#!/bin/bash
# build.sh [measure|quick]: the program, in build-release/. Heavy: start it with tools/heavy_lock.sh mgs-build tools/run/build.sh
# measure: a second, slower program in build-measure/, whose debug server counts calls (tools/run/measure.py needs it).
# quick: the program in build-quick/, which keeps the sound it made (audio_wav): for the film and the music check.
set -eo pipefail
source "$(dirname "$0")/env.sh"
DIR=build-release; EXTRA=("--cmake-extra=-DPython3_EXECUTABLE=$PY"); [ "$1" = measure ] && { DIR=build-measure; EXTRA+=(--cmake-extra=-DPSX_DEBUG_TOOLS=ON); }
[ "$1" = quick ] && { DIR=build-quick; EXTRA+=(--cmake-extra=-DPSX_BUILD_MODE=quick); }
T=$(date +%s)
"$PY" psxrecomp/psxrecomp_cli.py rebuild --config game.toml --project-root . --build-dir $DIR --exe-basename Metal_Gear_Solid --no-pgo --no-toolchain-download "${EXTRA[@]}" 2>&1 | tee logs/$DIR.log | tail -40
[ "$(stat -f %m $DIR/Metal_Gear_Solid)" -ge "$T" ] || { echo "$DIR/Metal_Gear_Solid is not new" >&2; exit 1; }
echo "BUILD done"
