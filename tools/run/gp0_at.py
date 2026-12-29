#!/usr/bin/env python3
"""The drawing commands of four pictures and the whole video memory at the heliport, from the save state that GP0=1 dock_proof.py leaves
(a build with PSX_DEBUG_TOOLS): PSX_X_DEBUG_PAUSE=1 CARDS=<the same folder> tools/run/run.sh build-measure tools/run/gp0_at.py"""
import json
from dock import *
step(600)
r = call('savestate', slot=3, op='load'); step(2)
while call('savestate_status').get('pending'): step(1)
step(60)
say('loaded', r.get('ok'), stage())
n = call('gpu_ring_stats')['newest_frame']
json.dump([call('gpu_frame_dump', frame=n - k, count=20000) for k in range(4, 0, -1)], open(f'{W}/logs/gp0.json', 'w'))
open(f'{W}/logs/vram.hex', 'w').write('\n'.join(call('vram_peek', x=x, y=y, w=128, h=128)['hex'] for y in range(0, 512, 128) for x in range(0, 1024, 128)))
look('gp0-at'); say('GP0 dumped'); call('quit')
