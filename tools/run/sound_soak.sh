#!/bin/bash
# sound_soak.sh <built folder> <minutes>: soak.py on the computer's real sound device, the game's volume at 0 (nothing is heard), with the
# picture settings of a new player (4x) and an empty compile cache, as in a first play. The folder's settings are put back at the end.
source "$(dirname "$0")/env.sh"; B="$1"; T="$B/settings.toml"; [ -e "$T" ] && cp "$T" "$T.keep"
trap 'rm -f "$T"; [ -e "$T.keep" ] && mv "$T.keep" "$T"' EXIT
"$PY" - "$T" <<'PY'
import os, re, sys
p = sys.argv[1]; s = open(p).read() if os.path.exists(p) else ''
if not re.search(r'(?m)^\[audio\]', s): s += '\n[audio]\n'
body = re.search(r'(?ms)^\[audio\]\n(.*?)(?=^\[|\Z)', s); kept = ''.join(l for l in body[1].splitlines(True) if not l.startswith('volume'))
open(p, 'w').write(s[:body.start(1)] + 'volume = 0\n' + kept + s[body.end(1):])
PY
rm -rf "$B/cache" saves-soak
REAL_SOUND=1 IR="${IR:-4x}" CARDS=saves-soak tools/run/run.sh "$B" "${SCRIPT:-tools/run/soak.py}" "$2"
