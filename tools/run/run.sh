#!/bin/bash
# run.sh <build folder> <script.py> [arguments]: start the game hidden and silent on port $PORT with its own memory cards, run the script, stop the game.
# A game run is heavy: tools/heavy_lock.sh mgs-first tools/run/run.sh build-release tools/run/first_run.py
# Started over SSH the game may get no window: it is then started again with --headless. The pictures come from the game's video memory, and it runs
# as fast as it can: no speed measured there counts. GAME_WINDOW=--headless asks for that at once.
# REAL_SOUND=1: through the sound device of the computer, to measure sound; the caller sets the volume to 0 first.
# PSX_VSYNC=0: with the screen of the computer asleep, a picture that waits for the screen never comes and the game stops after a few frames.
# PSX_X_INPUT_INJECT_FULL=1: the script may plug the pads in; without it a computer with no pad gives the game none.
source "$(dirname "$0")/env.sh"; DIR="$1"; SCRIPT="$2"; shift 2; export PORT="${PORT:-4475}"; [ "$PORT" = 4475 ] && rm -rf logs/shots logs/walk; mkdir -p logs/shots "${CARDS:-saves-test}"
if [ -n "${REAL_SOUND:-}" ]; then export SDL_AUDIO_DRIVER=coreaudio SDL_AUDIODRIVER=coreaudio; else export SDL_AUDIO_DRIVER=dummy SDL_AUDIODRIVER=dummy; fi
export PSX_VSYNC=0 PSX_X_INPUT_INJECT_FULL=1 PSX_DEBUG_SERVER=1
export PSX_INTERNAL_RESOLUTION="${IR:-native}" PSX_AA_MODE=off                  # IR=4x: the film, the pictures and the long run
[ -n "${IR:-}" ] || export PSX_SUPERSAMPLE=1.0
listening() { lsof -nP -iTCP:$PORT -sTCP:LISTEN >/dev/null 2>&1; }
listening && { echo "port $PORT is in use"; exit 1; }
CUE="$(ls ISO/*.cue | head -1)"; GL="$W/logs/game-$PORT.log"; G=""; trap '[ -n "$G" ] && { kill $G 2>/dev/null; wait $G 2>/dev/null; }' EXIT
start() {                                   # 0 = the game runs and its debug server listens
  echo "window: $1"
  ( cd "$DIR" && exec ./Metal_Gear_Solid --no-launcher "$1" --game game.toml --disc "$W/$CUE" --memcard-dir "$W/${CARDS:-saves-test}" --debug-port $PORT ) > "$GL" 2>&1 &
  G=$!
  for _ in $(seq 120); do listening && return 0; kill -0 $G 2>/dev/null || return 1; sleep 0.5; done
  return 1
}
MODE="${GAME_WINDOW:---hidden-window}"
if ! start "$MODE"; then
  echo "the game did not start:"; tail -5 "$GL"; cp "$GL" logs/game-first-try.log
  [ "$MODE" = --headless ] && exit 1
  kill $G 2>/dev/null; wait $G 2>/dev/null; start --headless || { tail -20 "$GL"; exit 1; }
fi
"$PY" "$SCRIPT" "$@"; RC=$?
tail -20 "$GL"; exit $RC
