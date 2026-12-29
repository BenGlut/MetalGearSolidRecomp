#!/usr/bin/env python3
"""gp0.py <gp0.json>: what the drawing commands of a few pictures sample, and what has been drawn there just before.
The file is loadgap.py's dump of the debug server's gpu_frame_dump (a build with PSX_DEBUG_TOOLS)."""
import collections, json, sys
def s11(v): v &= 0x7FF; return v - 0x800 if v & 0x400 else v
def hit(a, b): return a and b and a[0] <= b[2] and b[0] <= a[2] and a[1] <= b[3] and b[1] <= a[3]
def box(xs, ys): return (min(xs), min(ys), max(xs), max(ys))
area, off, page = [0, 0, 1023, 511], [0, 0], 0
for frame in json.load(open(sys.argv[1])):
    prims, kinds, groups = [], collections.Counter(), collections.defaultdict(list)
    for e in frame.get('entries', []):
        w = [int(x, 16) for x in e['w']]; op = w[0] >> 24
        if op == 0xE1: page = w[0] & 0x1FF
        elif op == 0xE3: area[:2] = [w[0] & 0x3FF, (w[0] >> 10) & 0x1FF]
        elif op == 0xE4: area[2:] = [w[0] & 0x3FF, (w[0] >> 10) & 0x1FF]
        elif op == 0xE5: off[:] = [s11(w[0]), s11(w[0] >> 11)]
        kind = dest = src = clut = None; tp = page
        if 0x20 <= op < 0x40:
            n, tex, gour = 4 if op & 8 else 3, bool(op & 4), bool(op & 16)
            i, xs, ys, uv = 1, [], [], []
            for k in range(n):
                if k and gour: i += 1
                xs.append(s11(w[i]) + off[0]); ys.append(s11(w[i] >> 16) + off[1]); i += 1
                if tex:
                    if k == 0: clut = w[i] >> 16
                    if k == 1: tp = (w[i] >> 16) & 0x1FF
                    uv.append((w[i] & 0xFF, (w[i] >> 8) & 0xFF)); i += 1
            if tex: page = tp
            kind, dest = ('tex ' if tex else 'flat ') + 'polygon', box(xs, ys)
        elif 0x60 <= op < 0x80:
            tex, size = bool(op & 4), (op >> 3) & 3
            x, y = s11(w[1]) + off[0], s11(w[1] >> 16) + off[1]
            i = 2
            if tex: u, v, clut = w[i] & 0xFF, (w[i] >> 8) & 0xFF, w[i] >> 16; i += 1
            wd, ht = ((w[i] & 0x3FF, (w[i] >> 16) & 0x1FF) if size == 0 else ((1, 8, 16)[size - 1],) * 2)
            if tex: uv = [(u, v), (u + wd - 1, v + ht - 1)]
            kind, dest = ('tex ' if tex else 'flat ') + 'rect', (x, y, x + wd - 1, y + ht - 1)
        elif op == 0x02:
            x, y, wd, ht = w[1] & 0x3F0, (w[1] >> 16) & 0x1FF, w[2] & 0x3FF, (w[2] >> 16) & 0x1FF
            kind, dest = 'fill', (x, y, x + wd - 1, y + ht - 1)
        elif op in (0x80, 0xA0):
            kind = 'VRAM copy' if op == 0x80 else 'upload'
            x, y = w[2 if op == 0x80 else 1] & 0x3FF, (w[2 if op == 0x80 else 1] >> 16) & 0x1FF
            s = w[3 if op == 0x80 else 2]; dest = (x, y, x + (s & 0x3FF) - 1, y + ((s >> 16) & 0x1FF) - 1)
        if not kind: continue
        if kind.startswith(('tex ', 'flat ')):
            dest = (max(dest[0], area[0]), max(dest[1], area[1]), min(dest[2], area[2]), min(dest[3], area[3]))
        kinds[kind] += 1
        if kind.startswith('tex '):
            depth = min((tp >> 7) & 3, 2); bx, by = (tp & 15) * 64, ((tp >> 4) & 1) * 256
            us, vs = [a for a, _ in uv], [b for _, b in uv]
            src = (bx + (min(us) >> (2 - depth)), by + min(vs), bx + (max(us) >> (2 - depth)), by + max(vs))
            whole = (bx, by, bx + (64 << depth) - 1, by + 255)
            cl = (((clut & 0x3F) * 16, clut >> 6 & 0x1FF) if depth < 2 else None)
            cl = cl and (cl[0], cl[1], cl[0] + (15 if depth == 0 else 255), cl[1])
            groups[(kind, bx, by, (4, 8, 15)[depth])].append((dest, src))
        else: whole = cl = None
        prims.append((kind, dest, src, whole, cl))
    if not prims: continue
    union, real, byrule, exact = None, [], 0, 0      # union: the engine's one rectangle of what was drawn since its last copy
    for kind, dest, src, whole, cl in prims:
        if src and (hit(union, whole) or hit(union, cl)): byrule += 1; union = None
        if src:
            if any(hit(d, src) or hit(d, cl) for d in real): exact += 1; real = []
        if dest[0] <= dest[2] and dest[1] <= dest[3]:
            union = dest if not union else (min(union[0], dest[0]), min(union[1], dest[1]), max(union[2], dest[2]), max(union[3], dest[3]))
            real.append(dest)
    print(f"picture {frame['frame']}: {dict(kinds)}; copies forced by the engine's rule {byrule}, needed by what is really read {exact}")
    for key, l in sorted(groups.items(), key=lambda kv: -len(kv[1]))[:6]:
        d = box([a[0][0] for a in l] + [a[0][2] for a in l], [a[0][1] for a in l] + [a[0][3] for a in l])
        s = box([a[1][0] for a in l] + [a[1][2] for a in l], [a[1][1] for a in l] + [a[1][3] for a in l])
        print(f'   {len(l):4} {key[0]} page {key[1]},{key[2]} {key[3]} bits: reads {s}, draws {d}')
