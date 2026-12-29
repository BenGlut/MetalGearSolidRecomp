#!/usr/bin/env python3
"""The dock from New Game (EASY) to the heliport with the pad only, in one run: the memory is read, never written.
The game is stepped frame by frame (PSX_X_DEBUG_PAUSE=1), so the run plays the same every time; every button pressed
ends up in logs/dock/proof-inputs.txt. Snake crawls under the structure, waits until the elevator has come down,
walks to it behind the guards' backs and rides it up.
PSX_X_DEBUG_PAUSE=1 CARDS=<new folder> tools/run/run.sh <kit folder>/build-release tools/run/dock_proof.py"""
import os, sys
import json
from dock import *
WAIT = int(sys.argv[1]) if len(sys.argv) > 1 else 4280           # frames spent hidden before the crossing
def alert(): return u16(0x800B75AC) != 0
def note(name):
    say(name, '| stage', stage(), '| at', (player()[0], player()[2]), 'life', u16(LIFE), 'alert', alert(), hd(stage())); look(name)
    if name == os.environ.get('GP0'): stop_at(name)
def stop_at(name):
    """GP0=<name of a note>: the same moment without and with the pack, a save state there for gp0_at.py, then stop"""
    for on in (False, True): call('hd_textures', replacements=on); step(2); look(f'{name}-hd{int(on)}')
    r = call('savestate', slot=3, op='save'); step(2)
    while call('savestate_status').get('pending'): step(1)
    say('GP0 state saved', r.get('ok')); call('quit'); sys.exit(0)
def dithering(name):
    """the same moment in the three dithering modes (rule C92), with a pack loaded"""
    if not HD: return
    for m in (0, 1, 2): call('dithering', mode=m); step(2); look(f'{name}-dither{m}')
    say('dithering', call('dithering'))
def end(why): save_inputs('proof-inputs.txt'); say('dispatch misses', call('dispatch_stats').get('miss_total')); say(why)
def lost(why): note('x-lost'); end('PROOF FAILED ' + why); sys.exit(1)
to_dock(); note('1-dock'); step(16)
under(); note('2-under')
step(WAIT); note('3-elevator-has-come'); say('guards', guards())
for n, (x, z) in enumerate([(-5450, -7600), (-5450, -9300), (-3100, -8700), (-200, -8500), (-100, -9500), (-100, -16000), (-100, -23300), (600, -25000), (850, -26900)]):
    walk(x, z, near=200, limit=600)
    if abs(player()[0] - x) + abs(player()[2] - z) >= 500 or alert(): lost(f'on leg {n}')
    say('leg', n, (x, z), 'life', u16(LIFE))
note('4-at-the-door'); dithering('door')
walk(850, -29500, near=200, limit=120); note('5-in-the-elevator')
if player()[2] > -28000: lost('at the door')
for i in range(30):
    if stage() != 's00a': break
    step(300); note(f'6-ride{i:02d}')
if stage() == 's00a': end('PROOF FAILED: the elevator did not leave'); sys.exit(1)
for i in range(120):
    if stage() == 's01a': break
    step(300)
    if i % 3 == 0: note(f'7-up{i:03d}')
if stage() != 's01a': end(f'PROOF FAILED: stuck on {stage()}'); sys.exit(1)
note('8-heliport')
for i in range(8):
    step(900); note(f'8-heliport{i}')
x0 = player(); step(60, 'UP'); step(30); say('moves in the heliport', x0, player()); note('9-heliport-moved')
say(f'PROOF PASSED: stage {stage()}')
for i in range(40):                                              # the Codec briefing, pressed on, then the heliport
    for _ in range(5): step(6, 'CIRCLE'); step(54)
    if i % 5 == 0: note(f'10-briefing{i:02d}')
step(30, 'UP'); step(30); note('11-heliport-walk'); dithering('heliport')
say('HD by stage (replaced / textured draws):', {k: f'{v[0]}/{v[1]} = {100 * v[0] // v[1]}%' for k, v in HD.items()})
say('HD JSON', json.dumps(HD))
end(f'END stage {stage()}')
if HD: call('quit')                                               # the engine writes its captured textures when it ends
