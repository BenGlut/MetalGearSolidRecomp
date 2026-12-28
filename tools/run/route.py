#!/usr/bin/env python3
"""route.py dock|save|load: the route of the American disc 1, played by the script and checked in the game's memory.
  dock  new game, the opening, the dock: Snake walks, the sound plays, the Codec opens.
  save  new game sent to the heliport by a shortcut in memory, Mei Ling (Codec 140.96) saves on card 1.
  load  in a new process: Load game, the save of `save`, Snake walks at the heliport.
tools/run/run.sh build-release tools/run/route.py <part>    CARDS=<folder> gives `save` and `load` a card of their own.
Pictures, and figures.txt, in logs/route."""
import glob, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import *
PART = sys.argv[1]; R = f'{W}/logs/route'; os.makedirs(R, exist_ok=True)
CARDS = os.path.join(W, os.environ.get('CARDS', 'saves-test'))
STAGE, WHERE, LIFE, DOCK_SECTOR = 0x800B7500, 0x800AE188, 0x800B7528, 0x80116C0C   # WHERE: the live position; 0x800B7520 only holds where the stage was entered
KEYS = dict(select=0x1, start=0x8, up=0x10, right=0x20, down=0x40, left=0x80, l2=0x100, r2=0x200, l1=0x400, r1=0x800,
            triangle=0x1000, circle=0x2000, cross=0x4000, square=0x8000)
KEEP = {}
def note(*a):
    say(*a)
    with open(f'{R}/figures.txt', 'a') as f: print(PART, *a, file=f)
def go(n):
    end = frame() + n; limit = time.time() + 5 + n / 5
    while frame() < end:
        for a, v in KEEP.items(): call('write_ram', addr=hex(a), val=hex(v))
        time.sleep(0.04)
        if time.time() > limit: fail('the game stands still')
def do(steps):
    """The steps of pad.py: buttons:frames, wait:frames, turbo:0|1, shot:<name>."""
    for step in steps.split():
        name, _, n = step.partition(':')
        if name == 'shot': picture(f'{R}/{PART}-{n}.png')
        elif name == 'turbo': call('turbo', enabled=int(n))
        else:
            if name != 'wait': call('set_input', port=1, buttons=hex(0xFFFF ^ sum(KEYS[x] for x in name.split('+'))))
            go(int(n or 20)); call('clear_input')
def stage(): return ram(STAGE, 8).split(b'\0')[0].decode('ascii', 'replace')
def player(): return tuple(int.from_bytes(ram(WHERE + i, 2), 'little', signed=True) for i in (0, 2, 4))
def sound():
    a = call('audio_stats')
    return {t['name']: t['peak'] for t in a['taps']}, a.get('out', {}).get('underruns')
def playing(name):
    """The player has Snake in stage `name`: life full, the pad moves him, and ten seconds at the console's speed with their sound."""
    if stage() != name: fail(f'stage {stage()!r}, not {name}')
    if u16(LIFE) != 256: fail(f'life {u16(LIFE)}')
    before = player(); _, u0 = sound()
    do('up:40 wait:30 left:40 wait:30')
    after = player()
    if before == after: fail(f'the pad does not move the player: {before}')
    do(f'wait:420 shot:{name}-walk wait:30')              # the picture is written with the next one
    peaks, u1 = sound(); perf = call('perf', window_ms=5000); pace = call('pacer_stats'); pace.pop('events', None)
    note(f'stage {name}: player {before} -> {after}; sound peaks {peaks}; underruns in this window {u1 - u0}')
    note('perf', perf); note('pacer', pace)
    if not any(peaks.values()): fail('no sound')
def to_menu():
    """Logos and film skipped: a new game stops at the choice of the level, a load at the title menu."""
    do('wait:1200 start:6 wait:200 start:6 wait:300 start:6 wait:250 shot:menu')
    note('menu, stage', repr(stage()))
def black():
    """True on a screen that is mostly black: the Codec."""
    px = pixels(shot('look')); return sum(max(px[i:i + 3]) < 16 for i in range(0, len(px), 3)) > 0.6 * len(px) / 3
def moves():
    """The pad, and nothing else, moves the player: still without it, elsewhere after a press."""
    a = player(); do('wait:40'); b = player(); do('up:30 left:30 wait:20'); return a == b and player() != b
def saved():
    """The card file that holds the game's save, or None."""
    return next((p for p in glob.glob(f'{CARDS}/**/*.mcd', recursive=True) if os.path.isfile(p) and b'BASLUS-00594G' in open(p, 'rb').read()), None)
def heliport():
    """Before "New game": the dock's entry of the stage table gets the heliport's sector."""
    KEEP.update({DOCK_SECTOR: 0xDC, DOCK_SECTOR + 1: 0x0E})

to_menu()
if PART == 'dock':
    do('circle:6 wait:300 shot:difficulty wait:1500 turbo:1 wait:3600 wait:3600')
    do('wait:2400 turbo:0 wait:120')
    for i in range(20):                                    # the opening credits run on the dock: wait until the pad moves Snake
        if stage() == 's00a' and moves(): break
        do('turbo:1 wait:900 turbo:0 wait:60')
    note('control of Snake after', i, 'more waits')
    do('shot:area'); playing('s00a')
    do('select:6 wait:240 shot:codec select:6 wait:240 shot:codec-closed')
elif PART == 'save':
    heliport()
    do('circle:6 wait:300 turbo:1 wait:3600 wait:3600 turbo:0 wait:60 shot:opening')
    do('circle:12 wait:400 turbo:1 wait:3000 wait:3000 wait:3000 turbo:0 wait:60 shot:arrival')
    do('wait:600 turbo:1 wait:3000 wait:3000 turbo:0 wait:120 shot:heliport')
    note('heliport, stage', repr(stage()), 'life', u16(LIFE))
    if stage() != 's01a': fail(f'stage {stage()!r}, not the heliport')
    KEEP.clear()
    do('turbo:1 wait:4000 turbo:0 wait:120')
    for i in range(12):                                    # SELECT opens the Codec once the arrival is over; a scope in the hand is put away with L2
        if not black():
            do('select:8 wait:180')
            if black(): break
            do('l2:5 wait:120')
        else: do('turbo:1 wait:900 turbo:0 wait:60')       # a call that the game started
    else: fail('the Codec never opened')
    do('shot:codec')
    do(' '.join(['right:5 wait:8'] * 11) + ' wait:30 shot:tuned up:6 wait:500 shot:called')
    for i in range(12):
        if saved(): break
        do(f'circle:6 wait:400 shot:save{i}')
    do('wait:300 shot:complete')
    held = saved()
    if not held: fail(f'no save on the card in {CARDS}')
    if b's01a' not in open(held, 'rb').read(): fail('the save does not name the heliport')
    note('saved:', os.path.relpath(held, CARDS), 'holds BASLUS-00594G and s01a, after', i, 'presses')
elif PART == 'load':
    do('circle:6 wait:300 shot:files circle:6 wait:400 shot:loaded circle:6 wait:600 shot:log-question')   # card 1, the file, "Complete"
    do('right:6 wait:30 circle:6 wait:900 shot:game')                                                       # "Read mission log?" No
    playing('s01a')
else: sys.exit(__doc__)
note('unknown dispatches', call('dispatch_stats').get('miss_total'), '| interpreted', call('dirty_ram_stats').get('insns_run'))
report()
