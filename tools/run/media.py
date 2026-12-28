#!/usr/bin/env python3
"""media.py: the README's pictures and the film, from a take of tools/run/film.py. Needs Pillow and ffmpeg
(uv run --no-project --with pillow python tools/run/media.py ...).
  media.py mp4   <take folder>              <take>/take.mp4: every picture of the take, 30 a second, with its sound
  media.py hero  <pictures folder> <first>  docs/readme/hero.webp: 6 s from picture <first>, 15 a second, 760 wide
  media.py still <picture> <name>           docs/screenshots/<name>.jpg, 960 wide"""
import glob, os, subprocess, sys
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
def four_by_three(p, width):
    from PIL import Image
    return Image.open(p).convert('RGB').resize((width, width * 3 // 4), Image.LANCZOS)
a = sys.argv[1:]
if len(a) == 2 and a[0] == 'mp4':
    ext = 'jpg' if glob.glob(f'{a[1]}/jpg/*.jpg') else 'png'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '30', '-i', f'{a[1]}/{ext if ext == "jpg" else "frames"}/f%04d.{ext}',
                    '-i', f'{a[1]}/sound.wav', '-vf', 'scale=1280:960:flags=lanczos,setsar=1', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p',
                    '-c:a', 'aac', '-b:a', '192k', '-shortest', f'{a[1]}/take.mp4'], check=True)
    print(f'{a[1]}/take.mp4')
elif len(a) == 3 and a[0] == 'hero':
    pictures = sorted(glob.glob(f'{a[1]}/*.jpg') + glob.glob(f'{a[1]}/*.png'))[int(a[2]):int(a[2]) + 180:2]
    out = [four_by_three(p, 760) for p in pictures]
    os.makedirs(f'{W}/docs/readme', exist_ok=True); p = f'{W}/docs/readme/hero.webp'
    out[0].save(p, save_all=True, append_images=out[1:], duration=67, loop=0, quality=70, method=4); print(p, os.path.getsize(p) // 1024, 'KB')
elif len(a) == 3 and a[0] == 'still':
    os.makedirs(f'{W}/docs/screenshots', exist_ok=True); p = f'{W}/docs/screenshots/{a[2]}.jpg'
    four_by_three(a[1], 960).save(p, quality=84); print(p, os.path.getsize(p) // 1024, 'KB')
else: sys.exit(__doc__)
