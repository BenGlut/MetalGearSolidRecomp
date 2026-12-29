#!/usr/bin/env python3
"""The Briefing mode from the title menu, with the texture pack: how many textured draws are replaced, and pictures in logs/dock/brief-*.png."""
from dock import *
call('pause'); call('turbo', enabled=1)
for n in (1200, 200): step(n); step(6, 'START')
step(300)
for _ in range(3): step(6, 'DOWN'); step(40)
hd('title menu'); step(6, 'CIRCLE')
for i in range(6):
    step(300); look(f'brief-{i}'); say(f'briefing {i}', stage(), hd('briefing'))
    if i % 2: step(6, 'CIRCLE')
a, q = HD.get('briefing', [0, 0]); say('Briefing', f'{a}/{q} =', f'{100 * a // max(q, 1)}%')
call('quit')
