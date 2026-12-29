"""Every name the engine asked for (a capture: <pack>/dumps) has a picture in the pack made from the disc. test_names.py <disc> <dumps folder>"""
import os, struct, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mgs_hdpack as m
from xxh3 import xxh3
import dualpass as d
d.texture = lambda w, h, px, pal, redraw=False: None
arts, names = m.read(sys.argv[1], None, lambda *a: None)
n = collections.Counter(); out = []
for f in os.listdir(sys.argv[2]):
    p = f[:-4].split('-')
    if p[1].lstrip('ST')[:1] != 'P': continue
    src, pal, k = p[2], p[3], int(p[-1]) - int(p[-2][1:]) + 1
    if src not in m.PALETTES: n['not a texture of STAGE.DIR'] += 1; out.append(f)
    elif any('%016X' % xxh3(struct.pack('<%dH' % min(k, len(c)), *c[:k])) == pal for c in m.PALETTES[src]): n['found'] += 1
    else: n['palette unknown'] += 1; out.append(f)
print(len(arts), 'pictures,', len(names) + sum(len(x) for _, x in m.LINKS), 'names;', dict(n))
print('\n'.join(sorted(out)[:12]))
