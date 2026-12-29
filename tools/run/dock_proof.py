#!/usr/bin/env python3
"""The dock from New Game (EASY) to the heliport with the pad only, in one run: the memory is read, never written.
The game is stepped frame by frame (PSX_X_DEBUG_PAUSE=1), so the run plays the same every time; every button pressed
ends up in logs/dock/proof-inputs.txt. Snake crawls under the structure, waits until the elevator has come down,
walks to it behind the guards' backs and rides it up.
PSX_X_DEBUG_PAUSE=1 CARDS=<new folder> tools/run/run.sh <kit folder>/build-release tools/run/dock_proof.py"""
import sys
from dock import *
WAIT = int(sys.argv[1]) if len(sys.argv) > 1 else 4280           # frames spent hidden before the crossing
def alert(): return u16(0x800B75AC) != 0
def note(name): say(name, '| stage', stage(), '| at', (player()[0], player()[2]), 'life', u16(LIFE), 'alert', alert()); look(name)
def end(why): save_inputs('proof-inputs.txt'); say('dispatch misses', call('dispatch_stats').get('miss_total')); say(why)
def lost(why): note('x-lost'); end('PROOF FAILED ' + why); sys.exit(1)
to_dock(); note('1-dock'); step(16)
under(); note('2-under')
step(WAIT); note('3-elevator-has-come'); say('guards', guards())
for n, (x, z) in enumerate([(-5450, -7600), (-5450, -9300), (-3100, -8700), (-200, -8500), (-100, -9500), (-100, -16000), (-100, -23300), (600, -25000), (850, -26900)]):
    walk(x, z, near=200, limit=600)
    if abs(player()[0] - x) + abs(player()[2] - z) >= 500 or alert(): lost(f'on leg {n}')
    say('leg', n, (x, z), 'life', u16(LIFE))
note('4-at-the-door')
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
for i in range(8): step(900); note(f'8-heliport{i}')
x0 = player(); step(60, 'UP'); step(30); say('moves in the heliport', x0, player()); note('9-heliport-moved')
end(f'PROOF PASSED: stage {stage()}')
