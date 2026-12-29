#!/usr/bin/env python3
"""mgs_hdpack.py - make an HD texture pack for Metal Gear Solid (PS1, American) from your own disc. Python 3, standard library only.

  mgs_hdpack.py <disc.cue | disc.bin> --out <pack dir> [--ai [<Real-ESRGAN dir>]] [--gpu N] [--jobs N]

The launcher runs it for you: Mods page, "HD Textures (from your disc)". This is the command line version.
Every texture of every stage of disc 1 is made 4 times larger. Keep the pack on your machine: it is made from the game's artwork. This tool
contains no game data. The two passes are explained in dualpass.py; pass 2 (--ai) needs a graphics card, pass 1 alone works without one."""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mgs_textures as t
from xxh3 import xxh3
import dualpass as d
VERSION = 1      # raise it when the pictures or the pack's settings change: the launcher then makes the pack again
# Read by the engine in the pack's folder: a texture page the game rewrites in part keeps its other textures.
CONFIG = 'MaxVRAMWriteSplits: 1024\n'
LINKS = []       # (picture, other names under which the engine asks for the same one)
BLOCKS = []      # (names, w, h, [(picture, x, y, w, h)]): an area that the game sends in one piece, laid together from finished pictures
PALETTES = {}    # source hash -> the palettes a name exists for (read by test_names.py)

# The game changes a texture's palette before it sends it to video memory (read in the running game, 319 of 320 captured names):
# black becomes an opaque black (bit 15), or stays a hole when it is the first entry, and the see-through textures get bit 15 on every colour.
def stp(clut): return tuple(c | 0x8000 if c else 0 for c in clut)
def black(clut): return tuple(c or 0x8000 for c in clut)
def every(clut): return tuple(c | 0x8000 for c in clut)

def read(source, only, say):
    disc = t.Disc(source); wanted = only and set(only.split(','))
    found, by_stage = {}, {}
    def key(x):
        # Some textures use a colour past the count of their header: the palette goes to video memory whole, so the name takes it too.
        n = max(1, min(max(x['ncol'], max(x['dots']) + 1), len(x['clut'])))
        return t.words(x), x['clut'][:n], x['bits'], bool(x['flags'] & 48), x['w'], x['h'], x['marked'][:n]
    for stage, x in t.textures(disc, lambda i, n: say(.1 + .02 * i / n, 'Reading the disc: %d of %d stages' % (i, n))):
        if wanted and stage not in wanted and stage != 'init': continue
        if stage != 'briefing': by_stage.setdefault(stage, []).append(x)
        found.setdefault(key(x), x)
    arts, names, done, kinds_of = [], [], set(), {}
    del LINKS[:]; del BLOCKS[:]; PALETTES.clear()
    for (words, clut, bits, see, w, h, marked), x in sorted(found.items()):
        per = 16 // bits; ww = len(words) // (2 * h); W = ww * per; src = '%016X' % xxh3(words)
        dots = [c for y in range(h) for c in x['dots'][y * w:(y + 1) * w] + bytes(W - w)]
        if max(dots) >= len(clut): continue                  # a dot without a colour: not a picture the game can draw
        def name(semi, pal):
            return 'texupload-%sP%d-%s-%016X-%dx%d-0-0-%dx%d-P0-%d.png' % ('ST' if semi else '', bits, src, xxh3(struct.pack('<%dH' % len(pal), *pal)), ww, h, W, h, len(pal) - 1)
        # one picture, the colours that are drawn, and every name it answers to
        kinds = []
        if 0 not in clut: kinds.append((stp(clut), [] if see else [name(False, clut)]))
        else:
            if see or clut[0] == 0: kinds.append((stp(clut), [] if see else [name(False, clut)]))
            kinds.append((every(clut), [] if see else [name(False, black(clut))]))
        if marked != clut and marked not in [pal for pal, _ in kinds]:              # the artist's marks, see mgs_textures.py
            # A picture drawn with one of the palettes above may already be this one (the entries that differ are not drawn): another name for it.
            twin = next((more for pal, more in kinds if all(pal[c] == marked[c] for c in set(dots))), None)
            if twin is None: kinds.append((marked, []))
            else: twin += [name(True, marked), name(False, marked)]; PALETTES.setdefault(src, set()).add(marked)
        # The game also draws opaque with the palette as it was sent for see-through draws: that name too, or those draws stay on the disc's picture.
        kinds = [(pal, list(dict.fromkeys(more + [name(False, pal)]))) for pal, more in kinds]
        kinds_of[words, clut, bits, see, w, h, marked] = src, [(name(True, pal), more) for pal, more in kinds]
        for pal, more in kinds:
            first = name(True, pal)
            PALETTES.setdefault(src, set()).update([pal] if see else [pal, clut if pal == stp(clut) else black(clut)])
            if first in done: continue                        # the same picture under the same name, from another texture
            more = [m for m in more if m not in done]; done.add(first); done.update(more)
            col = [pal[c] for c in dots]; used = sorted(set(col)); at = {c: i for i, c in enumerate(used)}
            names.append((first, len(arts), None, True)); arts.append(d.texture(W, h, [at[c] for c in col], used))
            if more: LINKS.append((first, more))
    # The Codec's portraits: 256 colours, sent as the file holds them (checked on the 28 face pictures captured in the running game).
    for dots, w, h, pal, x, y, (fw, fh, face) in t.faces(disc):
        src = '%016X' % xxh3(dots); ph = xxh3(struct.pack('<256H', *pal))
        first, other = ['texupload-%sP8-%s-%016X-%dx%d-0-0-%dx%d-P0-255.png' % (st, src, ph, w // 2, h, w, h) for st in ('ST', '')]
        if first in done: continue
        done.add(first); PALETTES.setdefault(src, set()).add(pal)
        col = [pal[c] for c in dots]; used = sorted(set(col)); at = {c: i for i, c in enumerate(used)}
        a = d.texture(w, h, [at[c] for c in col], used) if d.texture is not None else None
        if a and (w, h) != (fw, fh) and x + w <= fw and y + h <= fh:       # a mouth or an eye: the AI sees the face around it
            lay = lambda i, j: pal[dots[(j - y) * w + i - x]] if x <= i < x + w and y <= j < y + h else pal[face[j * fw + i]]
            a.around = [lay(min(max(i, 0), fw - 1), min(max(j, 0), fh - 1)) or 0x8000 for j in range(y - d.PAD, y + h + d.PAD) for i in range(x - d.PAD, x + w + d.PAD)]
        names.append((first, len(arts), None, True)); arts.append(a); LINKS.append((first, [other]))
    # The areas that the game sends in one piece: no new picture for the AI, the finished ones are laid side by side under the area's names.
    for mem, rw, rh, pieces in t.blocks(by_stage):
        src = '%016X' % xxh3(mem)
        for bits in (4, 8):
            per = 16 // bits; W = rw * per; mine = [(kinds_of[k], x, dx, dy) for x, dx, dy in pieces if x['bits'] == bits for k in [key(x)] if k in kinds_of]
            for v in range(max((len(q[0][1]) for q in mine), default=0)):
                want, parts = [], []
                for (own, kinds), x, dx, dy in mine:
                    first, more = kinds[min(v, len(kinds) - 1)]
                    parts.append((first, dx * per, dy, (x['w'] + per - 1) // per * per, x['h'])); PALETTES.setdefault(src, set()).update(PALETTES[own])
                    for n in [first] + more:
                        p = n.split('-'); p[2], p[4], p[7] = src, '%dx%d' % (rw, rh), '%dx%d' % (W, rh); n = '-'.join(p)
                        if n not in done: done.add(n); want.append(n)
                if want: BLOCKS.append((want, W, rh, parts))
    return arts, names

def lay(out):
    """the pictures of BLOCKS, from the finished pictures of the textures in them; then their other names as links"""
    seen = {}
    for want, W, H, parts in BLOCKS:
        if not all(os.path.exists(os.path.join(out, p[0])) for p in parts): continue
        big = bytearray(W * H * 64)
        for first, x, y, w, h in parts:
            if first not in seen:
                if len(seen) > 300: seen.clear()
                seen[first] = d.read_png(os.path.join(out, first))
            pw, ph, c, rgba = seen[first]
            if (pw, ph, c) != (w * 4, h * 4, 4): continue
            x0, x1 = max(x * 4, 0), min((x + w) * 4, W * 4)
            for r in range(max(-y * 4, 0), min(ph, (H - y) * 4)):
                a, s = ((y * 4 + r) * W * 4 + x0) * 4, (r * pw + x0 - x * 4) * 4
                big[a:a + (x1 - x0) * 4] = rgba[s:s + (x1 - x0) * 4]
        d.png(os.path.join(out, want[0]), W * 4, H * 4, bytes(big)); LINKS.append((want[0], want[1:]))

def link(out):
    """the other names of each picture, as hard links (a copy where the file system has none)"""
    for first, more in LINKS:
        a = os.path.join(out, first)
        if not os.path.exists(a): continue
        for m in more:
            b = os.path.join(out, m)
            if os.path.exists(b): continue
            try: os.link(a, b)
            except OSError:
                with open(a, 'rb') as f, open(b, 'wb') as g: g.write(f.read())
                st = os.stat(a); os.utime(b, (st.st_atime, st.st_mtime))

# The common tool gives the see-through texels of a drawing the background it was smoothed on, so that the model keeps the soft edge. It takes
# black for that background on 800 drawings of this game whose edge is no darker than their inside (the trusses of the dock), and the model then
# draws a dark, dotted rim. Black is left out: the colour of the nearest opaque texel fills the hole, which on a drawing that does fade to black
# is nearly black already.
_backdrop = d.backdrop
d.backdrop = lambda col, w, h: None if _backdrop(col, w, h) == 0x8000 else _backdrop(col, w, h)

TOOL = d.Tool('Metal Gear Solid','mgs_hdpack.py', VERSION, 'replacements', read, __doc__, only=('--stage', 'only these stages (s00a,title), for a test'), few=1000, config=CONFIG)
_write_ini = d.write_ini
def write_ini(tool, folder, *more):
    """made.txt is written last: a picture newer than it would pass for one that the player changed. So the laid pictures and the links come first."""
    out = os.path.join(folder, tool.images); lay(out); link(out); _write_ini(tool, folder, *more)
d.write_ini = write_ini
if __name__ == '__main__':
    d.run(TOOL)
