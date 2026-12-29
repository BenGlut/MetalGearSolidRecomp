#!/usr/bin/env python3
"""loadgap.py: a player's new game at the console's speed (no turbo), the sound gaps counted twice a second: does a load make one, and which?
SCRIPT=tools/run/loadgap.py tools/run/sound_soak.sh <build folder> 1   (real sound device, volume 0, empty compile cache)"""
import json, os, sys, time
sys.argv = [sys.argv[0], 'loadgap']
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'route.py')).read().split("\nto_menu()\nif PART")[0])   # the route's helpers
def under(): return call('audio_stats').get('out', {}).get('underruns')
to_menu(); say('LOADGAP menu', under()); do('circle:6')
u0, last, f, t, opening = under(), None, frame(), time.time(), 0
for i in range(420):                                    # 420 x 30 vblanks: the load, the opening, the first minute of control
    do('wait:30')
    u, s, f1, t1 = under(), stage(), frame(), time.time()
    if s != last or u != u0: say('LOAD', dict(at=time.strftime('%H:%M:%S'), stage=s, gaps=u - u0, vblanks_per_s=round((f1 - f) / (t1 - t), 1)))
    u0, last, f, t = u, s, f1, t1
    opening += s == 'd00a'
    if s == 'd00a' and opening in (8, 16, 24):          # pictures of the opening, to set two builds side by side
        picture(f'{R}/{os.environ.get("SHOT", "opening")}-{opening}.png')
    if s == 'd00a' and opening == 8 and os.environ.get('DUMP_ONLY'):    # the drawing commands there, for gp0.py
        n = call('gpu_ring_stats')['newest_frame']
        json.dump([call('gpu_frame_dump', frame=n - k, count=20000) for k in range(8, 0, -1)], open(f'{W}/logs/gp0.json', 'w'))
        break
say('LOADGAP total', under())
report()
say('LOADGAP OK')
