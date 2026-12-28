#!/usr/bin/env python3
"""film.py <folder>: 30 seconds on the dock, one picture for every picture the game makes (f0000.png and up, 30 a second), its sound
(sound.wav) and take.txt. The walk is played from a save state picture by picture, then again from that state at a stretch for the
sound; both plays must end on the same picture. Needs a build that keeps its sound (tools/run/build.sh quick).
IR=4x PSX_X_DEBUG_PAUSE=1 tools/run/run.sh build-quick tools/run/film.py <folder>"""
import os, struct, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
TAKE = os.path.abspath(sys.argv[1]); sys.argv = [sys.argv[0], 'film']
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'route.py')).read().split("\nto_menu()\nif PART")[0])   # the route's helpers
os.makedirs(f'{TAKE}/frames', exist_ok=True)
IR = os.environ.get('IR', ''); SHOT = 'screenshot_hires' if IR else 'screenshot_file'
# the walk: (buttons, VBlanks); 1800 VBlanks = 30 s. Changed by hand after looking at the pictures.
PLAN = [l.split(':') for l in open(os.environ.get('PLAN', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'film_plan.txt'))).read().split()]
def mask(keys): return hex(0xFFFF ^ sum(KEYS[x] for x in keys.split('+') if x != 'wait'))
def state(op):
    r = call('savestate', slot=4, op=op)
    if not r.get('ok'): fail(f'state {op}: {r}')
    call('step', frames=2, wait=True); end = time.time() + 20
    while call('savestate_status').get('pending'):
        if time.time() > end: fail(f'state {op} never happened')
        time.sleep(0.05)
def tap(): return call('audio_wav', path=f'{W}/logs/one.wav', tap=0, start=-1, count=1)['tap_total']
def play(one_by_one):
    state('load'); first = tap(); at = 0
    for keys, n in PLAN:
        call('set_input', port=1, buttons=mask(keys))
        if one_by_one:
            for _ in range(int(n) // 2):
                if not call('step', frames=2, wait=True).get('ok'): fail('no step')
                if not call(SHOT, path=f'{TAKE}/frames/f{at:04d}.png').get('ok'): fail('no picture')
                at += 1
        elif not call('step', frames=int(n) // 2 * 2, wait=True).get('ok'): fail('no step')
    return first, tap(), at
to_menu(); do('circle:6 wait:300 wait:1500 turbo:1 wait:3600 wait:3600 wait:2400 turbo:0 wait:120')
for i in range(20):
    if stage() == 's00a' and moves(): break
    do('turbo:1 wait:900 turbo:0 wait:60')
if os.environ.get('BEFORE'): do(os.environ['BEFORE'])          # steps to the place where the take begins
if not call('pause').get('ok'): fail('no pause (PSX_X_DEBUG_PAUSE=1 is missing)')
state('save'); state('load'); call('step', frames=100, wait=True)   # the first load in a run of the program does not replay the same
_, _, pictures = play(True)
first, last, _ = play(False)
if not call(SHOT, path=f'{TAKE}/again.png').get('ok'): fail('no picture')
same_end = open(f'{TAKE}/again.png', 'rb').read() == open(f'{TAKE}/frames/f{pictures - 1:04d}.png', 'rb').read()
r = call('audio_wav', path=f'{TAKE}/sound.wav', tap=0, start=str(first), count=str(last - first))
if not r.get('ok'): fail(f'no sound: {r}')
call('continue')
miss = call('dispatch_stats').get('miss_total')
w, h = struct.unpack('>II', open(f'{TAKE}/frames/f0000.png', 'rb').read()[16:24])
open(f'{TAKE}/take.txt', 'w').write(f'''Metal Gear Solid (USA) on macOS
pictures: frames/f0000.png to f{pictures - 1:04d}.png, {pictures}, every picture of the game, 30 a second, {w}x{h}, internal resolution {IR or "native"}
sound: sound.wav, 44100 Hz stereo, {last - first} samples ({(last - first) / 44100:.2f} s), the same buttons played again from the same save state
the second play {"ends on the same picture, byte for byte" if same_end else "DOES NOT END on the same picture"}
the dock, stage {stage()}, played by a script, not a person
unknown dispatches: {miss}
''')
print(open(f'{TAKE}/take.txt').read())
if miss != 0: fail('code was called that nobody translated')
print('FILM OK')
