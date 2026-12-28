#!/usr/bin/env python3
"""make_overlay_recipe.py: write aot/overlays.json from the American disc 1 in ISO/. Addresses, sizes and hashes only, no game data.
MGS/STAGE.DIR holds the stages; each stage has one code file (cache mode 's', extension 'b') that the program loads at 0x800C5968
(all 94 agree: their calls land on their own function starts only at that base). It begins with a table of {actor id, function}
closed by a zero pair: those functions are the entry points. An image is listed up to the end of its code; data follows it."""
import glob, hashlib, json, os, struct, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'study'))
from psxfile import Disc
BASE, JR = 0x800C5968, 0x03E00008
path = glob.glob(f'{ROOT}/ISO/*.bin')[0]; disc = Disc(path)
files = {p: (l, s) for p, l, s, _ in disc.files()}
d = disc.read(*files['MGS/STAGE.DIR'])
sha = lambda b: hashlib.sha256(b).hexdigest()
words = lambda b: struct.unpack(f'<{len(b) // 4}I', b[:len(b) // 4 * 4])

def stages():
    for i in range(struct.unpack_from('<I', d)[0] // 12):
        name, sector = struct.unpack_from('<8sI', d, 4 + i * 12)
        yield name.rstrip(b'\0').decode(), sector * 2048

def code_files(stage):
    """(offset in STAGE.DIR, size) of the stage's code files. Files follow the header sector, each padded to a sector;
    cache entries ('c') share one block whose size is in the entry with extension 0xFF."""
    off, k = stage + 2048, 0
    while True:
        h, mode, ext, size = struct.unpack_from('<HBBI', d, stage + 4 + k * 8); k += 1
        if not h and not mode: return
        if mode == ord('c') and ext != 0xFF: continue
        if mode == ord('s') and ext == ord('b'): yield off, size
        off += (size + 2047) // 2048 * 2048

images, seen = [], {}
for name, stage in stages():
    for off, size in code_files(stage):
        body = d[off:off + size]; w = words(body)
        end = max(i * 4 for i, x in enumerate(w) if x == JR) + 8
        entries = []
        for i in range(0, len(w) - 1, 2):
            if not w[i] and not w[i + 1]: break
            if BASE <= w[i + 1] < BASE + end: entries.append(w[i + 1])
        key = sha(body[:end])
        if key in seen: continue
        seen[key] = name
        # 'address' is the image's offset in STAGE.DIR: the pipeline names an image by file, address and size.
        images.append({'file': 'MGS/STAGE.DIR', 'file_offset': '0x0', 'base': '0x0', 'address': hex(off), 'size': hex(end),
                       'sha256': key, 'load_addr': hex(BASE).upper().replace('X', 'x'), 'entries': [f'0x{a:08X}' for a in sorted(set(entries))],
                       'stage': name})

whole = hashlib.sha256()
with open(path, 'rb') as f:
    for block in iter(lambda: f.read(1 << 22), b''): whole.update(block)
profile = {'schema': 'psxrecomp AOT methods v1', 'game_id': 'SLUS-00594',
           '_comment': ['Metal Gear Solid (USA) disc 1. One overlay slot, 0x800C5968: the code file of each stage of MGS/STAGE.DIR.',
                        'Written by tools/study/make_overlay_recipe.py.'],
           'disc_hashes': {'sha256': whole.hexdigest()}, 'static_output': 'generated/overlays_static.c',
           'expected_records': len(images),
           'checks': [{'method': 'words', 'file': 'SLUS_005.94', 'file_offset': '0x800', 'base': '0x80010000',
                       'values': {'0x8008F024': '0x3C02800C', '0x8008F028': '0x24425968'}}],
           'images': [{'method': 'fixed_address_extents', 'allow_missing': True, 'extents': images}]}
json.dump(profile, open(f'{ROOT}/aot/overlays.json', 'w'), indent=1)
print(len(images), 'distinct images,', sum(int(i['size'], 16) for i in images), 'bytes of code and its tables,',
      sum(len(i['entries']) for i in images), 'entries')
