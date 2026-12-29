#!/usr/bin/env python3
"""The dock played with the pad only: the game is stepped frame by frame (PSX_X_DEBUG_PAUSE=1), memory is only read.
Used as a module by dock_proof.py, which keeps every button it presses (dock_inputs.txt is the run that passed)."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import *
R = f'{W}/logs/dock'; os.makedirs(R, exist_ok=True)
STAGE, WHERE, LIFE = 0x800B7500, 0x800AE188, 0x800B7528
INPUTS = []
def stage(): return ram(STAGE, 8).split(b'\0')[0].decode('ascii', 'replace')
def player(): return tuple(int.from_bytes(ram(WHERE + i, 2), 'little', signed=True) for i in (0, 2, 4))
def step(n, keys=''):
    """n VBlanks with these buttons held ('UP+CROSS'; '' = none)."""
    b = NONE
    for k in filter(None, keys.split('+')): b &= ~(1 << BIT[k])
    for i in range(0, n, 300):                                  # a long step would outlast the socket's 30 s
        r = call('step', frames=min(300, n - i), buttons=hex(b), wait=True)
        if not r.get('ok'): fail(f'step: {r}')
    if INPUTS and INPUTS[-1][1] == keys: INPUTS[-1][0] += n
    else: INPUTS.append([n, keys])
def save_inputs(name='inputs.txt'):
    with open(f'{R}/{name}', 'w') as f: f.writelines(f'{n} {k or "-"}\n' for n, k in INPUTS)
def look(name):
    """The picture of the next frame, in logs/dock/<name>.png."""
    p = f'{R}/{name}.png'
    if os.path.exists(p): os.remove(p)
    if os.environ.get('IR'): call('screenshot_hires', path=p)          # IR=4x: the picture at the size it is drawn at
    else: picture(p)
    step(2); end = time.time() + 5
    while time.time() < end and not (os.path.exists(p) and open(p, 'rb').read()[-8:-4] == b'IEND'): time.sleep(0.02)
    return p
def to_dock(level_up=1):
    """Logos and film skipped, New Game on EASY, the opening run through: returns when the pad moves Snake, paused."""
    call('pause'); call('turbo', enabled=1)
    for n, k in ((1200, ''), (6, 'START'), (200, ''), (6, 'START'), (300, ''), (6, 'START'), (250, '')): step(n, k)
    say('start and title', hd('start and title'))
    for _ in range(level_up): step(6, 'UP'); step(20)
    say('at the level choice', hd('menus')); look('level'); step(6, 'CIRCLE'); step(300); step(1500); step(7200); step(2400)
    say('after the opening', hd('opening and first Codec call'))
    for i in range(40):
        if stage() == 's00a':
            a = player(); step(40); b = player(); step(20, 'UP'); step(20, 'LEFT'); step(20)
            if a == b and player() != b: break
        say('not yet', stage(), player()); step(300)
    else: fail('the dock never gave Snake to the pad')
    say('control of Snake: stage', stage(), 'at', player(), 'life', u16(LIFE))
GUARDS = (0x80168A60, 0x80169FA0)                               # read only: x, y, z at +0, the way they look at +10 (4096 a turn, 0 = +z, 1024 = +x)
def s16(b, i): return int.from_bytes(b[i:i + 2], 'little', signed=True)
def guards():
    out = []
    for a in GUARDS:
        b = ram(a, 12); out.append((s16(b, 0), s16(b, 2), s16(b, 4), s16(b, 10) & 4095))
    return out
def arrows(dx, dz):
    """The pad's arrows for a move of dx, dz: right = +x, up = -z."""
    k = []
    if abs(dz) > 0.4 * abs(dx): k.append('UP' if dz < 0 else 'DOWN')
    if abs(dx) > 0.4 * abs(dz): k.append('RIGHT' if dx > 0 else 'LEFT')
    return '+'.join(k)
def walk(x, z, near=150, limit=900):
    """Run towards x, z. False when Snake stops moving or the frames are over."""
    last, still = None, 0
    for _ in range(limit // 4):
        p = player(); dx, dz = x - p[0], z - p[2]
        if abs(dx) < near and abs(dz) < near: return True
        step(4, arrows(dx, dz))
        still = still + 1 if last and abs(p[0] - last[0]) + abs(p[2] - last[2]) < 12 else 0; last = p
        if still > 8: return False
    return False
def under():
    """From the start: flat on his belly under the structure to the north, and up again on the dock."""
    walk(-6900, -2100, near=120); step(20); step(6, 'CROSS'); step(12); step(20); step(12)
    for i in range(6):                                          # UP in long presses: it is a crawl, not a run
        step(40, 'UP'); step(12)
        if player()[2] < -4700: break
    if player()[2] > -4000: fail(f'the crawl stops at {player()}')
    step(12); step(6, 'CROSS'); step(40)
HD = {}; _hd = [0, 0]                                          # stage -> [replaced draws, textured draws]
def hd(where):
    """What the texture pack replaced since the last call, counted for this stage; '' without a pack."""
    r = call('hd_textures'); a, q = r.get('applied_draws', 0), r.get('draw_queries', 0)
    d = (a - _hd[0], q - _hd[1]); _hd[:] = [a, q]
    if d[1] <= 0: return ''
    t = HD.setdefault(where, [0, 0]); t[0] += d[0]; t[1] += d[1]
    return f'| hd {d[0]}/{d[1]}'
