"""mgs_textures.py: the textures of Metal Gear Solid (PS1), read from your own disc. Python 3, standard library only, no game data.

MGS/STAGE.DIR holds every stage: a table of {name[8], sector}, then each stage's files; MGS/BRF.DAT holds the files of the Briefing
mode. Their textures are PCX files (4 or 8 bits a dot)
with the game's own header fields: at 74 the word 0x3039, then flags, the place in video memory (px, py), the palette's place (cx, cy)
and the number of colours. The same picture is stored again in every stage that uses it."""
import os, re, struct

SS = 2352
class Disc:
    """the raw data track: .bin (2352 bytes a sector) or its .cue"""
    def __init__(self, path):
        if path.lower().endswith('.cue'):
            m = re.search(r'FILE\s+"([^"]+)"', open(path, encoding='utf-8', errors='replace').read())
            if not m: raise ValueError('This .cue names no file.')
            path = os.path.join(os.path.dirname(path), m[1])
        self.f = open(path, 'rb'); self.n = os.path.getsize(path) // SS
        if self.n < 17 or self.sector(16)[1:6] != b'CD001':
            raise ValueError('Not a raw disc image: pick the .bin or .cue of Metal Gear Solid.')
    def sector(self, lba):
        self.f.seek(lba * SS); s = self.f.read(SS)
        return s[16:2064] if s[15] == 1 else s[24:2072]
    def read(self, lba, size): return b''.join(self.sector(lba + i) for i in range((size + 2047) // 2048))[:size]
    def find(self, path):
        """(first sector, size) of a file, or None"""
        r = self.sector(16)[156:190]; lba, size = struct.unpack_from('<I', r, 2)[0], struct.unpack_from('<I', r, 10)[0]
        for part in path.split('/'):
            buf = self.read(lba, (size + 2047) // 2048 * 2048); p, found = 0, None
            while p < len(buf) and not found:
                n = buf[p]
                if n == 0: p = (p // 2048 + 1) * 2048; continue
                rec = buf[p:p + n]; p += n
                if rec[33:33 + rec[32]].split(b';')[0] == part.encode():
                    found = struct.unpack_from('<I', rec, 2)[0], struct.unpack_from('<I', rec, 10)[0]
            if not found: return None
            lba, size = found
        return lba, size

def stages(disc):
    """(name, bytes) of every stage of MGS/STAGE.DIR"""
    at = disc.find('MGS/STAGE.DIR')
    if not at: raise ValueError('MGS/STAGE.DIR is not on this disc: it is not Metal Gear Solid (American).')
    d = disc.read(*at)
    table = sorted((struct.unpack_from('<I', d, 12 + i * 12)[0] * 2048, d[4 + i * 12:12 + i * 12].rstrip(b'\0').decode('latin1'))
                   for i in range(struct.unpack_from('<I', d)[0] // 12))
    for (off, name), (end, _) in zip(table, table[1:] + [(len(d), '')]):
        yield name, d[off:end]

def c15(r, g, b): return r >> 3 | (g >> 3) << 5 | (b >> 3) << 10

def pcx(b, o):
    """one texture at b[o:], or None: dict(w, h, bits, px, py, cx, cy, flags, dots, clut)"""
    if o + 128 > len(b) or b[o:o + 3] != b'\x0a\x05\x01' or b[o + 74:o + 76] != b'\x39\x30': return None
    bpp, planes, line = b[o + 3], b[o + 65], struct.unpack_from('<H', b, o + 66)[0]
    x0, y0, x1, y1 = struct.unpack_from('<4H', b, o + 4)
    flags, px, py, cx, cy, ncol = struct.unpack_from('<6H', b, o + 76)
    w, h = x1 - x0 + 1, y1 - y0 + 1
    if (bpp, planes) not in ((1, 4), (8, 1)) or not (0 < w <= 1024 and 0 < h <= 512) or line < (w * bpp + 7) // 8: return None
    need, raw, p = line * planes * h, bytearray(), o + 128
    while len(raw) < need:
        if p >= len(b): return None
        v = b[p]; p += 1
        if v >= 0xC0: raw += b[p:p + 1] * (v & 0x3F); p += 1
        else: raw.append(v)
    dots = bytearray(w * h)
    if bpp == 8:
        for y in range(h): dots[y * w:(y + 1) * w] = raw[y * line:y * line + w]
        if p + 769 > len(b) or b[p] != 0x0C: return None
        rgb = b[p + 1:p + 769]
    else:
        for y in range(h):
            for k in range(4):
                row = raw[(y * 4 + k) * line:(y * 4 + k + 1) * line]
                for x in range(w):
                    if row[x >> 3] & (0x80 >> (x & 7)): dots[y * w + x] |= 1 << k
        rgb = b[o + 16:o + 64]
    clut = tuple(c15(*rgb[i:i + 3]) for i in range(0, len(rgb), 3))
    # A colour whose bytes have low bits is the artist's mark for bit 15 (see-through): the game sends some palettes to video memory with it.
    marked = tuple(c | (0x8000 if (rgb[3 * i] | rgb[3 * i + 1] | rgb[3 * i + 2]) & 7 else 0) for i, c in enumerate(clut))
    return dict(marked=marked, w=w, h=h, bits=4 if bpp == 1 else 8, px=px, py=py, cx=cx, cy=cy, flags=flags, ncol=ncol, dots=bytes(dots), clut=clut)

def words(t):
    """the bytes the game puts in video memory for this texture: 4 or 2 dots a 16 bit word, the leftmost in the low bits"""
    w, h, d = t['w'], t['h'], t['dots']; per = 16 // t['bits']; ww = (w + per - 1) // per; out = bytearray()
    for y in range(h):
        row = d[y * w:(y + 1) * w] + bytes(ww * per - w)
        out += bytes(row) if per == 2 else bytes(a | c << 4 for a, c in zip(row[::2], row[1::2]))
    return bytes(out)

def textures(disc, say=None):
    """[(stage, texture)] of the whole disc, one for each place a PCX is found. The pictures of the Briefing mode are in MGS/BRF.DAT,
    given here as a stage named "briefing"."""
    all_stages = list(stages(disc))
    at = disc.find('MGS/BRF.DAT')
    if at: all_stages.append(('briefing', disc.read(*at)))
    for i, (name, b) in enumerate(all_stages):
        if say: say(i, len(all_stages))
        o = b.find(b'\x0a\x05\x01')
        while o >= 0:
            t = pcx(b, o)
            if t: yield name, t
            o = b.find(b'\x0a\x05\x01', o + 1)

# Areas of video memory that the game sends again in one piece, made of several textures (the names captured in the running game match them
# to the bit): x, y, width in 16 bit words, height.
RECTS = ((0, 256, 64, 96), (0, 352, 64, 96), (896, 336, 64, 96), (112, 256, 16, 144), (112, 400, 16, 96), (528, 256, 16, 96))

def blocks(by_stage):
    """[(words, w in words, h, [(texture, x, y)])]: each area of RECTS as the textures of a stage fill it, over those of "init", which stay
    loaded. by_stage = {stage: its textures in the order of the disc}. x, y = where the texture begins, in words and lines from the corner of
    the area (below 0 when it begins outside). A word that no texture fills is 0, as the running game has it in the areas captured."""
    for name, own in by_stage.items():
        loaded = by_stage.get('init', []) + (own if name != 'init' else [])
        for rx, ry, rw, rh in RECTS:
            mem = bytearray(rw * 2 * rh); pieces = []
            for x in loaded:
                dx, dy = x['px'] - rx, x['py'] - ry
                if dx >= rw or dy >= rh or dy + x['h'] <= 0 or dx + (x['w'] * x['bits'] + 15) // 16 <= 0: continue
                w = words(x); ww = len(w) // (2 * x['h'])
                x0, x1 = max(dx, 0), min(dx + ww, rw)
                for y in range(max(dy, 0), min(dy + x['h'], rh)):
                    a, s = (y * rw + x0) * 2, ((y - dy) * ww + x0 - dx) * 2
                    mem[a:a + (x1 - x0) * 2] = w[s:s + (x1 - x0) * 2]
                pieces.append((x, dx, dy))
            if pieces: yield bytes(mem), rw, rh, pieces

def faces(disc):
    """the portraits of the Codec (MGS/FACE.DAT): [(dots, w, h, palette, x, y, face)] of every face picture, mouth and eyes; x, y is
    where a mouth or an eye is laid on its face, face = (w, h, dots) of that face.
    The file is a run of blocks, each on a sector: a count, then {id, size, offset} for each face. A face: eight offsets (the first is
    the palette, 256 colours as the console takes them; the others are pictures), then each picture as x, y, w, h (bytes) and w * h dots."""
    at = disc.find('MGS/FACE.DAT')
    if not at: return []
    b = disc.read(*at); out = {}
    for block in range(0, len(b), 2048):
        k = struct.unpack_from('<I', b, block)[0]
        if not 0 < k < 200 or block + 4 + k * 12 > len(b): continue
        entries = [struct.unpack_from('<III', b, block + 4 + j * 12) for j in range(k)]
        if entries[0][2] != 4 + k * 12 - 4 or any(x[2] + x[1] != y[2] for x, y in zip(entries, entries[1:])): continue
        for _, size, off in entries:
            d = b[block + 4 + off:block + 4 + off + size]; heads = struct.unpack_from('<8I', d)
            pal = struct.unpack_from('<256H', d, heads[0])
            face = None
            for o in heads[1:]:
                if not 0 < o <= len(d) - 4: continue
                x, y, w, h = d[o:o + 4]
                if not (w and h and not w & 1 and o + 4 + w * h <= len(d)): continue
                dots = d[o + 4:o + 4 + w * h]; face = face or (w, h, dots)
                out.setdefault((dots, pal), (dots, w, h, pal, x, y, face))
    return [out[k] for k in sorted(out)]

if __name__ == '__main__':
    import sys, collections
    seen, by_stage, n = set(), collections.Counter(), collections.Counter()
    for stage, t in textures(Disc(sys.argv[1])):
        key = (words(t), t['clut'], t['bits']); by_stage[stage] += 1; n[t['bits'], 'all'] += 1
        if key not in seen: seen.add(key); n[t['bits'], 'distinct'] += 1
    print(len(by_stage), 'stages,', dict(n)); print({s: by_stage[s] for s in ('s00a', 's01a', 's02a', 'd00a', 'd01a')})
