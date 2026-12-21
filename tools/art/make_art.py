#!/usr/bin/env python3
"""Legenerálja a játék összes pixelgrafikáját az assets/ mappába.

Futtatás a projekt gyökeréből:  python3 tools/art/make_art.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from PIL import Image
from px import sheet
import cat, critters, env, hud, themes, roof, posts

OUT = os.path.normpath(os.path.join(HERE, '..', '..', 'assets'))
os.makedirs(OUT, exist_ok=True)


def save(img, name):
    if not isinstance(img, Image.Image):
        img = img.image()
    img.save(os.path.join(OUT, name))
    print(f'{name:16s} {img.width}x{img.height}')


save(sheet(cat.frames(), cols=8), 'cat.png')
save(sheet(critters.dog_frames()), 'dog.png')
save(sheet(critters.vacuum_frames()), 'vacuum.png')
save(sheet(critters.thief_frames()), 'thief.png')
save(sheet(critters.mouse_frames()), 'mouse.png')
save(sheet(critters.treat_frames()), 'treat.png')
save(env.sign_plate(), 'sign.png')
save(env.skyline_tile(), 'skyline.png')
save(env.clouds(), 'clouds.png')
save(env.sky_gradient(), 'sky.png')
save(hud.hearts_sheet(), 'hearts.png')
save(hud.panels(), 'panels.png')
save(hud.bar_fill(), 'bar_fill.png')
save(hud.icons(), 'icons.png')

# szobatémák: assets/themes/<id>/...
for tid, files in themes.build_all().items():
    os.makedirs(os.path.join(OUT, 'themes', tid), exist_ok=True)
    for name, cv in files.items():
        (cv if isinstance(cv, Image.Image) else cv.image()).save(os.path.join(OUT, 'themes', tid, name))
    print(f'themes/{tid}: {len(files)} kép')

# témához illő kaparófák szintenként: assets/posts/<id>/...
for tid, files in posts.build_all().items():
    os.makedirs(os.path.join(OUT, 'posts', tid), exist_ok=True)
    for name, img in files.items():
        img.save(os.path.join(OUT, 'posts', tid, name))
    print(f'posts/{tid}: {len(files)} kép')

# háztető és felhőszintek: assets/roof/...
os.makedirs(os.path.join(OUT, 'roof'), exist_ok=True)
for name, cv in roof.build_all().items():
    (cv if isinstance(cv, Image.Image) else cv.image()).save(os.path.join(OUT, 'roof', name))
print('roof: kész')

# alkalmazásikon: a cica feje felnagyítva, színes háttéren
f = cat.frame(0.0, 'walk', 'open').image().crop((22, 1, 46, 25))
icon = Image.new('RGBA', (32, 32), (111, 195, 234, 255))
icon.alpha_composite(f, (4, 5))
icon = icon.resize((256, 256), Image.NEAREST)
icon.save(os.path.normpath(os.path.join(OUT, '..', 'icon.png')))
print('icon.png')
