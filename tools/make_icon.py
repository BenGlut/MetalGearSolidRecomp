#!/usr/bin/env python3
"""make_icon.py: draws this project's own icon (a radar scope with a red exclamation mark) into assets/psxrecomp.png and .ico,
the names the build reads. Drawn here, shape by shape: no picture of the game is used. Needs nothing but Python."""
import math, os, struct, zlib

N = 1024

def colour(x, y):
    """The colour and alpha of one point, or None outside the icon."""
    r = 200; cx, cy = min(max(x, r), N - r), min(max(y, r), N - r)
    if math.hypot(x - cx, y - cy) > r: return None
    c = tuple(round(a + (b - a) * y / N) for a, b in zip((24, 44, 36), (6, 14, 12)))              # dark ground
    d = math.hypot(x - 512, y - 512)
    if d <= 420:
        c = (10, 40, 28)
        turn = (math.degrees(math.atan2(y - 512, x - 512)) + 90) % 360                            # the sweep, clockwise from the top
        if turn < 80: c = tuple(round(a + (b - a) * turn / 80) for a, b in zip(c, (44, 150, 88)))
        if 80 <= turn < 81.5: c = (150, 255, 180)
        if any(abs(d - k) < 5 for k in (140, 280)) or abs(x - 512) < 4 or abs(y - 512) < 4: c = (52, 122, 82)
    if 420 < d <= 452: c = (110, 230, 150)
    def bar(x0, y0, x1, y1, w0, w1):                                                             # a tapering stroke with round ends
        t = min(max((y - y0) / (y1 - y0), 0), 1); w = w0 + (w1 - w0) * t
        return math.hypot(x - (x0 + (x1 - x0) * t), y - (y0 + (y1 - y0) * t)) - w
    mark = min(bar(512, 260, 512, 596, 78, 40), math.hypot(x - 512, y - 750) - 68)
    if mark <= 0: c = (232, 56, 48)
    elif mark <= 22: c = (255, 236, 224)
    return c

def png(size, big):
    k = len(big) // size; rows = []
    for y in range(size):
        row = bytearray([0])
        for x in range(size):
            hit = [p for j in range(k) for p in big[y * k + j][x * k:(x + 1) * k] if p]
            row += bytes((*(sum(p[i] for p in hit) // len(hit) for i in range(3)), 255 * len(hit) // (k * k))) if hit else bytes(4)
        rows.append(bytes(row))
    def chunk(kind, data): return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))
    return b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', size, size, 8, 6, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(b''.join(rows), 9)) + chunk(b'IEND', b'')

big = [[colour(x + 0.5, y + 0.5) for x in range(N)] for y in range(N)]
assets = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
sizes = (16, 32, 64, 128, 256); parts = [png(s, big) for s in sizes]
with open(os.path.join(assets, 'psxrecomp.png'), 'wb') as f: f.write(parts[-1])
with open(os.path.join(assets, 'psxrecomp.ico'), 'wb') as f:
    f.write(struct.pack('<HHH', 0, 1, len(sizes))); at = 6 + 16 * len(sizes)
    for s, p in zip(sizes, parts):
        f.write(struct.pack('<BBBBHHII', s % 256, s % 256, 0, 0, 1, 32, len(p), at)); at += len(p)
    f.write(b''.join(parts))
print('assets/psxrecomp.png and .ico written')
