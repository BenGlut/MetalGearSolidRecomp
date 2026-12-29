#!/usr/bin/env python3
"""soak.py <minutes>: a long run on the dock as a player goes, without a stop: new game, then random walking, crawling, punches, first
person and Codec calls; a caught or dead Snake continues. Each minute goes to logs/soak.jsonl: the game's speed, pictures drawn, sound gaps,
memory, stage, unknown dispatches, and the clock time of every gap. Fails on unknown code, on a picture that stands still, on a game that
does not answer. Speed counts only on a computer doing nothing else.
tools/run/run.sh <build folder> tools/run/soak.py 20"""
import json, os, random, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
MINUTES = float(sys.argv[1]); sys.argv = [sys.argv[0], 'soak']
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'route.py')).read().split("\nto_menu()\nif PART")[0])   # the route's helpers
rng = random.Random(1)
def gaps():
    a = call('audio_stats'); o = a.get('out', {}); h = next(t for t in a['taps'] if t['name'] == 'host')
    return o.get('underruns'), h['frames'], {t['name']: t['peak'] for t in a['taps']}
def draws():
    """Textured draws a frame since the last call (counted only with a texture pack): a list that loops shows as a huge figure."""
    q, f = call('hd_textures').get('draw_queries', 0), frame(); d = (q - _draws[0]) // max(1, f - _draws[1]); _draws[:] = [q, f]
    return d
_draws = [0, 0]
def menu_sound():
    """Ten seconds at the title menu, no button pressed: whatever is heard there is its music alone. A player's build keeps no recording, only
    counters: the share of samples that are audible, and the peaks since the start (before the volume setting)."""
    def taps(): return {t['name']: t for t in call('audio_stats')['taps']}
    a = taps(); do('wait:600'); b = taps(); shot('menu-sound')
    say('MENU SOUND', {n: dict(samples=b[n]['frames'] - a[n]['frames'], audible=b[n]['audible'] - a[n]['audible'], peak_before=a[n]['peak'], peak=b[n]['peak']) for n in ('spu_out', 'cd_in')})
def new_game():
    do('wait:1200 start:6 wait:200 start:6 wait:300'); menu_sound(); do('start:6 wait:250 shot:menu'); do('circle:6 wait:300 wait:1500 turbo:1 wait:3600 wait:3600 wait:2400 turbo:0 wait:120')
    for i in range(20):
        if stage() == 's00a' and moves(): return
        do('turbo:1 wait:900 turbo:0 wait:60')
    fail(f'no control of Snake, stage {stage()!r}')
def stuck():
    """No arrow moves Snake: a lost START press left the game paused."""
    p = player()
    for d in ('up', 'down', 'left', 'right'):
        do(f'{d}:20 wait:10')
        if player() != p: return False
    return True
new_game()
draws(); most = 0
def state(op):
    r = call('savestate', slot=5, op=op); frames(2)
    while call('savestate_status').get('pending'): frames(1)
    if not r.get('ok'): fail(f'save state {op}')
# HOLD=<seconds>: the game is put back where Snake was given to the pad every so often, and no Codec or pause is opened, so that every minute
# is play (rule C98: a random walk alone drowns him and then spends minutes in Game Over, the title menu and the Codec)
hold = float(os.environ.get('HOLD') or 0); held = time.time(); reloads = 0
if hold: state('save')
pid = subprocess.run(['lsof', '-nP', f'-iTCP:{os.environ.get("PORT") or 4475}', '-sTCP:LISTEN', '-t'], capture_output=True, text=True).stdout.split()[0]
start = time.time(); minute = 0; f0, t0 = frame(), time.time(); g0 = gaps(); still, before, under, gaps_at, stages, deaths = 0, None, g0[0], [], set(), 0
open(f'{W}/logs/soak.jsonl', 'w').close()
while time.time() - start < MINUTES * 60:
    u = gaps()[0]
    d = draws(); most = max(most, d)
    if u != under: gaps_at.append([time.strftime('%Y-%m-%d %H:%M:%S'), u - under, d]); say('GAP', gaps_at[-1]); under = u
    stages.add(stage())
    if hold and time.time() - held >= hold:
        state('load'); held = time.time(); reloads += 1; say('RELOAD', time.strftime('%Y-%m-%d %H:%M:%S'))
    if u16(LIFE) == 0 or u16(LIFE) > 256:                        # Game Over: CIRCLE or START continues
        deaths += 1; do('wait:400 start:6 wait:200 circle:6 wait:600')
    r = rng.random()
    if r < 0.70:
        keys = rng.choice(['up', 'down', 'left', 'right', 'up+left', 'up+right', 'down+left', 'down+right'])
        do(f'{keys}:{rng.randint(20, 90)} wait:{rng.randint(4, 30)}')
    elif r < 0.78: do('cross:6 wait:40 up:60 cross:6 wait:30')   # down, crawl, up again
    elif r < 0.86: do('circle:6 wait:10 circle:6 wait:10 circle:6 wait:30')
    elif r < 0.92: do('triangle:90 wait:20')
    elif hold: do(f'{rng.choice(["up", "left", "right"])}:40 wait:10')
    elif r < 0.96: do('select:6 wait:240 select:6 wait:200')     # the Codec and back
    else:                                                        # pause
        do('start:6 wait:120 start:6 wait:60')
        if stuck(): say('still paused, START again'); do('start:6 wait:120')
    if time.time() - start >= (minute + 1) * 60:
        minute += 1; f1, t1 = frame(), time.time(); g1 = gaps()
        rss = int(subprocess.run(['ps', '-o', 'rss=', '-p', pid], capture_output=True, text=True).stdout or 0) // 1024
        new = pixels(shot(f'minute-{minute}')); still = still + 1 if same(before, new, 0.01) else 0; before = new
        perf = call('perf', window_ms=5000)
        row = dict(minute=minute, stage=stage(), vblanks_per_s=round((f1 - f0) / (t1 - t0), 2), perf=perf, gaps=g1[0] - g0[0],
                   host_s=round((g1[1] - g0[1]) / 44100, 1), peaks=g1[2], rss_mb=rss, continues=deaths, unknown=call('dispatch_stats').get('miss_total'),
                   at=time.strftime('%Y-%m-%d %H:%M:%S'), gaps_at=gaps_at); gaps_at = []
        open(f'{W}/logs/soak.jsonl', 'a').write(json.dumps(row) + '\n'); say('SOAK', row)
        if still >= 2: fail('the picture did not change for three minutes')
        f0, t0, g0 = f1, t1, g1
say('stages seen', sorted(stages), 'continues', deaths)
report()
say('most textured draws a frame', most)
say('HD', call('hd_textures'))          # with a texture pack: what it replaced during the run
say('SOAK OK')
