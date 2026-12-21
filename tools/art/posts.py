"""Témához illő kaparófák: lapok, oszlopok, talpak, fejek és lógó játékok.

Minden szintnek (az öt szoba, a háztető és a felhőszintek) saját
kaparófa-készlete van az assets/posts/<id>/ mappában:

  pads.png       lapok atlasza: oszlopok = elöl, hátul, köztes A, köztes B;
                 sorok = színváltozat * 5 + szélesség-index (12 px magas sorok)
  post_body.png  az oszlop függőlegesen ismétlődő darabja
  post_top.png   az oszlop teteje (a lap alatt látszik ki)
  post_base.png  az oszlop talpa
  toys.png       három lógó játék, 11x22-es cellákban

Az elrendezés minden témában ugyanaz, így a pályagenerátor
(scripts/level_generator.gd) csak a mappát választja a szint szerint.
"""
import math
import random
import numpy as np
from PIL import Image
from px import Canvas, Ramp, rgb

PAD_WIDTHS = [110, 130, 150, 180, 220]
PAD_H = 12
PAD_CELL_W = 224
TOY_W, TOY_H = 11, 22
LIGHT = (-0.42, -0.72, 0.55)


# ---------------------------------------------------------------- segédek

def mix(a, b, t):
    return tuple(int(round(a[i] * (1 - t) + b[i] * t)) for i in range(3)) + (255,)


def dark(c, f):
    return tuple(int(c[i] * f) for i in range(3)) + (255,)


def cyl_light(x, cx, r):
    """Henger fényessége (0..1) egy oszlopban, balról-fentről jövő fénnyel."""
    d = max(-1.0, min(1.0, (x + 0.5 - cx) / r))
    nz = math.sqrt(max(0.0, 1 - d * d))
    ln = math.sqrt(sum(v * v for v in LIGHT))
    return ((d * LIGHT[0] + nz * LIGHT[2]) / ln + 1) / 2


def cyl_index(x, cx, r, thr=(0.30, 0.52, 0.86)):
    return int(np.digitize(cyl_light(x, cx, r), thr))


def post_canvas(w, h, x0, x1, color_at, line):
    """Hengeres oszlopdarab: color_at(x, y, i) adja a színt, i = fénytónus (0..3)."""
    c = Canvas(w, h)
    cx, r = (x0 + x1) / 2, (x1 - x0) / 2 + 0.5
    for y in range(h):
        for x in range(x0, x1):
            c.a[y, x] = color_at(x, y, cyl_index(x, cx, r))
        c.a[y, x0 - 1] = line
        c.a[y, x1] = line
    return c


def round_corners(c, line):
    w, h = c.w, c.h
    for (x, y) in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        c.a[y, x] = (0, 0, 0, 0)
    for (x, y) in ((1, 1), (w - 2, 1), (1, h - 2), (w - 2, h - 2)):
        c.a[y, x] = line


def mid_slice(w, top, under, line, back, speck=None, seed=0, shape=None):
    """Közbülső szelet: felül a lap teteje, alul az alja. Csak a kilógó pereme
    látszik a homloklap mögül, ezért egyszerű, de anyagszerű.
    shape(x) -> (felső, alsó) átlátszó sorok száma, a hullámos szélekhez."""
    c = Canvas(w, PAD_H)
    half = PAD_H // 2
    c.fill(c.rect(0, 0, w, half), top)
    c.fill(c.rect(0, half, w, PAD_H), under)
    if speck:
        rnd = random.Random(seed * 31 + w)
        for x in range(1, w - 1):
            for y in range(0, half):
                if rnd.random() < speck[1]:
                    c.px(x, y, speck[0])
    if back:
        c.fill(c.rect(0, 0, w, 1), line)
        c.fill(c.rect(0, PAD_H - 1, w, PAD_H), line)
        c.fill(c.rect(0, 0, 1, PAD_H), line)
        c.fill(c.rect(w - 1, 0, w, PAD_H), line)
    if shape:
        for x in range(w):
            t, b = shape(x)
            c.a[:t, x] = 0
            if b:
                c.a[PAD_H - b:, x] = 0
            if back:
                if t < PAD_H:
                    c.a[t, x] = line
                if b and PAD_H - b - 1 >= 0:
                    c.a[PAD_H - b - 1, x] = line
    return c


def toy_canvas(string_len, string=rgb('#3a2a20')):
    c = Canvas(TOY_W, TOY_H)
    c.fill(c.rect(5, 0, 6, string_len), string)
    return c


def toys_sheet(cells):
    out = Image.new('RGBA', (TOY_W * 3, TOY_H), (0, 0, 0, 0))
    for i, cv in enumerate(cells):
        out.paste(cv.image(), (i * TOY_W, 0))
    return out


def pads_atlas(front, mid, variants):
    """front(w, v) és mid(w, v, kind, back) rajzolja egy változat szeleteit."""
    out = Image.new('RGBA', (PAD_CELL_W * 4, PAD_H * len(variants) * len(PAD_WIDTHS)), (0, 0, 0, 0))
    for ci, v in enumerate(variants):
        for wi, w in enumerate(PAD_WIDTHS):
            y = (ci * len(PAD_WIDTHS) + wi) * PAD_H
            cells = (front(w, v), mid(w, v, 0, True), mid(w, v, 0, False), mid(w, v, 1, False))
            for k, cv in enumerate(cells):
                out.paste(cv.image(), (k * PAD_CELL_W, y))
    return out


def ball_toy(string_len, cy, r, ramp):
    c = toy_canvas(string_len)
    m = c.ellipse(5.5, cy, r, r)
    c.ball(m, 5.5, cy, r, r, ramp)
    return c


# ================================================================ Nagyi nappalija
# Virágos kárpitozott párna, alján horgolt csipkeszegély; az oszlopon kötött
# csíkos "zokni", diófa esztergált fej és oroszlánkarmos talp.

WALNUT = Ramp(['#3e2414', '#5c3720', '#7f4f2e', '#a06a42'], '#22130a')
LACE = rgb('#f7f0e0')
LACE_D = rgb('#d9ccb0')

NAGYI_VARIANTS = [
    # alap tónusok (sötét..világos), körvonal, virág, virágközép, levél
    dict(fab=Ramp(['#7a3446', '#9c4a5c', '#b9677a', '#d68e9e'], '#45182a'),
         flower=rgb('#fbe9d6'), center=rgb('#e8b04a'), leaf=rgb('#7d9a62')),
    dict(fab=Ramp(['#4c5f3e', '#647c52', '#7f9a6a', '#a3bb8c'], '#28341f'),
         flower=rgb('#f2a3b4'), center=rgb('#fff0c8'), leaf=rgb('#3d4f30')),
    dict(fab=Ramp(['#8a6420', '#b0842e', '#cfa244', '#e6c46c'], '#4c3510'),
         flower=rgb('#c7414f'), center=rgb('#ffe9a8'), leaf=rgb('#6b7a3a')),
]


def nagyi_front(w, v):
    fab = v['fab']
    c = Canvas(w, PAD_H)
    c.fill(c.rect(0, 0, w, 10), fab.line)
    c.fill(c.rect(1, 1, w - 1, 9), fab[2])
    c.fill(c.rect(1, 1, w - 1, 2), fab[3])                 # paszpól a tetején
    c.fill(c.rect(1, 2, w - 1, 3), mix(fab[3], fab[2], 0.5))
    c.fill(c.rect(1, 8, w - 1, 9), fab[1])                 # alsó árnyék
    for x in range(2, w - 2, 3):                           # paszpól csavarodása
        c.px(x, 1, fab[2])
    # apró virágminta, soronként eltolva
    for i, x in enumerate(range(5, w - 4, 9)):
        y = 4 if i % 2 == 0 else 6
        c.pxs([(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], v['flower'])
        c.px(x, y, v['center'])
        c.px(x + 2, y + 1, v['leaf'])
        if i % 2:
            c.px(x - 2, y - 1, v['leaf'])
    round_corners_top(c, fab.line)
    # horgolt csipke az alján: fehér cakkok, köztük átlátszó
    for x in range(0, w):
        c.a[9, x] = LACE if 0 < x < w - 1 else fab.line
        k = x % 4
        if 0 < x < w - 1:
            if k in (1, 2):
                c.a[10, x] = LACE
            elif k == 3:
                c.a[10, x] = LACE_D
            else:
                c.a[10, x] = (0, 0, 0, 0)
            c.a[11, x] = LACE_D if k in (1, 2) else (0, 0, 0, 0)
        else:
            c.a[10, x] = (0, 0, 0, 0)
            c.a[11, x] = (0, 0, 0, 0)
    for x in range(2, w - 2, 4):
        c.px(x, 9, LACE_D)                                 # lyukak a csipkében
    return c


def round_corners_top(c, line):
    w = c.w
    c.a[0, 0] = c.a[0, w - 1] = (0, 0, 0, 0)
    c.a[1, 1] = c.a[1, w - 2] = line


def nagyi_mid(w, v, kind, back):
    fab = v['fab']
    top = fab[3] if kind == 0 else mix(fab[3], fab[2], 0.35)
    return mid_slice(w, top, mix(fab[0], fab.line, 0.3), fab.line, back,
                     speck=(v['flower'], 0.05), seed=kind)


def nagyi_post_body():
    red = Ramp(['#6e1e2a', '#962c3a', '#bb4552', '#d9707a'], '#3a0e16')
    cream = Ramp(['#b8a98a', '#d8cbab', '#efe5cc', '#fffaf0'], '#5e5440')
    w, h = 16, 12

    def col(x, y, i):
        ramp = cream if y >= 8 else red
        k = (x - 2) % 4
        if k in (0, 3) and (y % 2 == 0):           # kötött szemek "V" alakja
            i -= 1
        if k == 3:
            i -= 1
        return ramp[i]
    return post_canvas(w, h, 2, 14, col, red.line)


def nagyi_post_top():
    w, h = 18, 4
    c = Canvas(w, h)
    m = c.rect(1, 0, w - 1, h)
    c.tube(m, w / 2, -2, w / 2, h + 2, w / 2 - 0.5, WALNUT)
    c.fill(c.rect(1, h - 1, w - 1, h), WALNUT[1])
    c.fill(c.rect(0, 0, 1, h), WALNUT.line)
    c.fill(c.rect(w - 1, 0, w, h), WALNUT.line)
    c.fill(c.rect(0, h - 1, w, h), WALNUT.line)
    return c


def nagyi_post_base():
    """Esztergált diófa talp, két kis oroszlánkarommal."""
    w, h = 24, 7
    c = Canvas(w, h)
    m = c.rect(3, 0, w - 3, 3) | c.rect(1, 3, w - 1, 5)
    c.tube(m, w / 2, -2, w / 2, h + 2, w / 2 - 1, WALNUT)
    c.fill(c.rect(3, 2, w - 3, 3), WALNUT[3])
    for fx in (1, w - 6):                                  # karmok
        c.fill(c.rect(fx, 5, fx + 5, 7), WALNUT[1])
        c.pxs([(fx + 1, 5), (fx + 3, 5)], WALNUT[3])
        c.pxs([(fx, 6), (fx + 2, 6), (fx + 4, 6)], WALNUT[0])
    c.outline()
    return c


def nagyi_toys():
    red = Ramp(['#7a1e28', '#b0313d', '#d9545c', '#f59192'], '#3f0c14')
    blue = Ramp(['#27467a', '#3a66a8', '#5f8fd0', '#9cc1f0'], '#142645')
    pink = Ramp(['#b0496e', '#d86b92', '#f497b6', '#ffd0e0'], '#5a1f36')
    # gombolyag, lógó szállal
    a = toy_canvas(12)
    m = a.ellipse(5.5, 16, 4.2, 4.2)
    a.ball(m, 5.5, 16, 4.2, 4.2, red)
    for (x, y) in ((3, 14), (4, 15), (6, 17), (7, 18), (4, 18), (7, 14)):
        a.px(x, y, red[0])
    a.pxs([(9, 18), (10, 19), (9, 20), (10, 21)], red[2])
    a.outline()
    # kék gombolyag kötőtűkkel
    b = toy_canvas(11)
    m = b.ellipse(5.5, 16, 4.0, 4.0)
    b.ball(m, 5.5, 16, 4.0, 4.0, blue)
    for i in range(9):
        b.px(1 + i, 12 + i // 1 if i < 8 else 20, rgb('#c9ccd4'))
    b.pxs([(1, 12), (9, 12)], rgb('#e0b04a'))
    for i in range(8):
        b.px(9 - i, 12 + i, rgb('#a9adb8'))
    b.outline()
    # pomponbojt
    p = toy_canvas(13)
    m = p.ellipse(5.5, 17, 3.4, 3.4)
    p.ball(m, 5.5, 17, 3.4, 3.4, pink)
    for (x, y) in ((2, 15), (9, 16), (3, 20), (8, 19), (5, 13)):
        p.px(x, y, pink[3])
    p.outline()
    return toys_sheet([a, b, p])


# ================================================================ Halas konyha
# Bükkfa vágódeszka tető, elöl kockás abrosz; az oszlopon kék-fehér
# csíkos konyhai zsineg, a talp öntöttvas serpenyő.

BEECH = Ramp(['#9a6a38', '#bf8c52', '#ddb075', '#f0cf9a'], '#4f3216')
STEEL = Ramp(['#5c6670', '#87929c', '#b5bfc8', '#e4eaef'], '#2a3138')
IRON = Ramp(['#1c1e22', '#2c2f35', '#43474f', '#666b75'], '#0b0c0e')

KONYHA_VARIANTS = [
    dict(cloth=rgb('#2f63a8'), line=rgb('#173459')),
    dict(cloth=rgb('#c23a3a'), line=rgb('#5c1616')),
    dict(cloth=rgb('#3d8a4e'), line=rgb('#1a4223')),
]


def konyha_front(w, v):
    c = Canvas(w, PAD_H)
    line = v['line']
    c.fill(c.rect(0, 0, w, PAD_H), line)
    # felül a deszka éle
    c.fill(c.rect(1, 1, w - 1, 3), BEECH[2])
    c.fill(c.rect(1, 1, w - 1, 2), BEECH[3])
    rnd = random.Random(w)
    for x in range(2, w - 2):
        if rnd.random() < 0.2:
            c.px(x, 2, BEECH[1])
    # kockás abrosz (2 px-es kockák)
    white = rgb('#f7f5ee')
    tint = mix(white, v['cloth'], 0.45)
    for y in range(3, 10):
        for x in range(1, w - 1):
            a = (x // 2) % 2
            b = ((y - 3) // 2) % 2
            col = v['cloth'] if a and b else (tint if a or b else white)
            if y == 9:
                col = dark(col, 0.8)
            c.a[y, x] = col
    # az abrosz alja: cakkos szegély
    for x in range(1, w - 1):
        c.a[10, x] = dark(v['cloth'], 0.85) if x % 3 else line
        c.a[11, x] = line if x % 3 == 1 else (0, 0, 0, 0)
    c.a[11, 0] = c.a[11, w - 1] = (0, 0, 0, 0)
    round_corners_top(c, line)
    return c


def konyha_mid(w, v, kind, back):
    top = BEECH[3] if kind == 0 else BEECH[2]
    return mid_slice(w, top, dark(v['cloth'], 0.55), BEECH.line, back,
                     speck=(BEECH[1], 0.12), seed=kind)


def konyha_post_body():
    blue = Ramp(['#1f4f8c', '#2f69b0', '#4f8ad0', '#86b6ec'], '#112a4d')
    white = Ramp(['#a9b4c2', '#cdd6e0', '#eef2f6', '#ffffff'], '#4b5563')
    w, h = 16, 12

    def col(x, y, i):
        band = ((y + (x - 2) // 2) // 3) % 2          # ferdén tekert zsineg
        ramp = blue if band else white
        if (y + (x - 2) // 2) % 3 == 2:
            i -= 1
        return ramp[i]
    return post_canvas(w, h, 2, 14, col, blue.line)


def konyha_post_top():
    w, h = 18, 3
    c = Canvas(w, h)
    m = c.rect(1, 0, w - 1, h)
    c.tube(m, w / 2, -2, w / 2, h + 2, w / 2 - 0.5, STEEL)
    c.outline()
    c.fill(c.rect(0, 0, w, 1), STEEL.line)
    c.fill(c.rect(0, h - 1, w, h), STEEL.line)
    return c


def konyha_post_base():
    """Öntöttvas serpenyő oldalról, nyéllel."""
    w, h = 34, 6
    c = Canvas(w, h)
    pan = c.poly([(2, 0), (24, 0), (23, 5), (3, 5)])
    c.fill(pan, IRON[2])
    c.fill(c.rect(2, 0, 24, 1), IRON[3])
    c.fill(c.rect(3, 4, 23, 5), IRON[1])
    c.pxs([(5, 2), (6, 2)], IRON[3])
    c.fill(c.rect(24, 1, 33, 3), IRON[1])            # nyél
    c.fill(c.rect(24, 1, 33, 2), IRON[2])
    c.px(31, 2, rgb('#8a5a2a'))
    c.fill(c.rect(29, 1, 33, 3), rgb('#7a4a22'))       # fa markolat
    c.fill(c.rect(29, 1, 33, 2), rgb('#a86a34'))
    c.outline((10, 10, 12, 255), sel=False)
    # a serpenyő közepe kerüljön a kép közepére (oda áll az oszlop)
    out = Canvas(w + 8, h)
    out.a[:, 8:] = c.a
    return out


def konyha_toys():
    fish = Ramp(['#3e5f7a', '#5d8aa8', '#8cb7d2', '#d3ecf8'], '#1d3243')
    # hal a farkánál fogva
    a = toy_canvas(10)
    m = a.ellipse(5.5, 16, 2.8, 4.6)
    a.ball(m, 5.5, 16, 2.8, 4.6, fish)
    a.fill(a.poly([(3, 10), (8, 10), (5.5, 12.5)]), fish[1])
    a.px(4, 18, (20, 20, 30, 255))
    a.px(5, 20, fish[0])
    a.outline()
    # halszálka
    b = toy_canvas(10)
    bone = rgb('#f2efe6')
    b.fill(b.rect(5, 10, 6, 20), bone)
    for y in (12, 14, 16):
        b.pxs([(3, y), (4, y), (7, y), (8, y)], bone)
    b.fill(b.ellipse(5.5, 20, 2.0, 1.6), bone)
    b.pxs([(3, 10), (4, 11), (8, 10), (7, 11)], bone)
    b.px(5, 20, (40, 40, 50, 255))
    b.outline((120, 120, 130, 255), sel=False)
    # habverő
    k = toy_canvas(7)
    k.fill(k.rect(5, 7, 6, 12), rgb('#a8633a'))
    loops = k.ellipse(5.5, 16, 3.2, 4.6) & ~k.ellipse(5.5, 16, 2.2, 3.6)
    loops |= k.ellipse(5.5, 16, 1.4, 4.6) & ~k.ellipse(5.5, 16, 0.6, 3.6)
    k.fill(loops, STEEL[3])
    k.fill(loops & (k.X > 6), STEEL[1])
    k.outline()
    return toys_sheet([a, b, k])


# ================================================================ Macskadiszkó
# Fekete bársony flitterekkel, elöl-hátul neoncsővel; az oszlop
# tükörmozaik, mint a diszkógömb, a talp hangfal.

DISCO_VARIANTS = [
    dict(neon=rgb('#ff4fa3'), glow=rgb('#ffb3da'), alt=rgb('#35d0ff')),
    dict(neon=rgb('#35d0ff'), glow=rgb('#b8f0ff'), alt=rgb('#ffd23f')),
    dict(neon=rgb('#3df28b'), glow=rgb('#c2ffd9'), alt=rgb('#ff4fa3')),
]
VELVET = Ramp(['#120a22', '#1e1238', '#2c1c4f', '#3d2a6a'], '#07040e')


def disco_front(w, v):
    c = Canvas(w, PAD_H)
    c.fill(c.rect(0, 0, w, PAD_H), VELVET.line)
    c.fill(c.rect(1, 1, w - 1, 2), v['glow'])          # felső neoncső
    c.fill(c.rect(1, 2, w - 1, 3), v['neon'])
    c.fill(c.rect(1, 3, w - 1, 9), VELVET[2])
    c.fill(c.rect(1, 3, w - 1, 4), VELVET[3])
    c.fill(c.rect(1, 8, w - 1, 9), VELVET[1])
    rnd = random.Random(w * 3 + v['neon'][0])
    for x in range(2, w - 2):                         # flitterek
        for y in range(4, 8):
            r = rnd.random()
            if r < 0.05:
                c.px(x, y, (255, 255, 255, 255))
            elif r < 0.11:
                c.px(x, y, v['neon'])
            elif r < 0.15:
                c.px(x, y, v['alt'])
    c.fill(c.rect(1, 9, w - 1, 10), v['alt'])          # alsó neoncsík
    for x in range(3, w - 3, 6):                       # LED-pontok
        c.px(x, 9, (255, 255, 255, 255))
    c.fill(c.rect(1, 10, w - 1, 11), VELVET[0])
    round_corners(c, VELVET.line)
    return c


def disco_mid(w, v, kind, back):
    top = VELVET[3] if kind == 0 else VELVET[2]
    s = mid_slice(w, top, VELVET[0], VELVET.line, back, speck=(v['neon'], 0.07), seed=kind)
    if back:
        s.fill(s.rect(1, 0, w - 1, 1), v['neon'])       # a hátsó él is világít
    return s


def disco_post_body():
    w, h = 16, 8
    mirror = [rgb('#4a4f63'), rgb('#7d8399'), rgb('#b8bdd0'), rgb('#eef0f8')]
    tints = [rgb('#ff7ac0'), rgb('#6ee0ff'), rgb('#ffe066')]
    rnd = random.Random(7)
    spots = {(rnd.randrange(2, 14) // 2, rnd.randrange(0, h) // 2): tints[rnd.randrange(3)] for _ in range(5)}

    def col(x, y, i):
        tx, ty = (x - 2 + (ty_shift(y))) // 2, y // 2
        if (x - 2 + ty_shift(y)) % 2 == 1 and y % 2 == 1:
            return dark(mirror[max(0, i - 1)], 0.75)   # fugák a tükörlapok közt
        if (tx, ty) in spots and i >= 1:
            return spots[(tx, ty)]
        j = i + (1 if (tx + ty) % 3 == 0 else 0) - (1 if (tx * 2 + ty) % 5 == 0 else 0)
        return mirror[max(0, min(3, j))]
    return post_canvas(w, h, 2, 14, col, rgb('#1a1c26'))


def ty_shift(y):
    return 1 if (y // 2) % 2 else 0


def disco_post_top():
    w, h = 18, 3
    c = Canvas(w, h)
    c.fill(c.rect(0, 0, w, h), VELVET.line)
    c.fill(c.rect(1, 0, w - 1, 2), rgb('#ff4fa3'))
    c.fill(c.rect(1, 0, w - 1, 1), rgb('#ffb3da'))
    return c


def disco_post_base():
    """Kis hangfal: fekete doboz hangszóróval."""
    w, h = 22, 10
    c = Canvas(w, h)
    c.fill(c.rect(0, 0, w, h), rgb('#06060a'))
    c.fill(c.rect(1, 1, w - 1, h - 1), rgb('#22222c'))
    c.fill(c.rect(1, 1, w - 1, 2), rgb('#3a3a48'))
    cone = c.ellipse(w / 2, 5.5, 3.4, 3.4)
    c.ball(cone, w / 2, 5.5, 3.4, 3.4, Ramp(['#2a2a34', '#454555', '#6a6a80', '#9a9ab0'], '#000000'))
    c.fill(c.ellipse(w / 2, 5.5, 1.2, 1.2), rgb('#0e0e14'))
    for (x, y) in ((3, 3), (w - 4, 3), (3, h - 3), (w - 4, h - 3)):
        c.px(x, y, rgb('#8a8aa0'))
    c.pxs([(1, h - 2), (2, h - 2)], rgb('#ff4fa3'))
    c.pxs([(w - 3, h - 2), (w - 2, h - 2)], rgb('#35d0ff'))
    return c


def disco_toys():
    # mini diszkógömb
    a = toy_canvas(12)
    m = a.ellipse(5.5, 16.5, 4.0, 4.0)
    a.ball(m, 5.5, 16.5, 4.0, 4.0, Ramp(['#5a5f73', '#8a90a6', '#c3c8d8', '#ffffff'], '#22242e'))
    for y in range(13, 21):
        for x in range(2, 10):
            if m[y, x] and (x + y) % 2 == 0 and (x % 3 == 0 or y % 3 == 0):
                a.px(x, y, dark(tuple(int(v) for v in a.a[y, x]), 0.7))
    a.pxs([(4, 14), (7, 17)], rgb('#ff7ac0'))
    a.px(3, 15, rgb('#6ee0ff'))
    a.outline()
    # arany csillag
    b = toy_canvas(11)
    gold = Ramp(['#a6700f', '#d89a1e', '#f6c93f', '#fff3a8'], '#5a3a08')
    pts = []
    for k in range(10):
        r = 4.6 if k % 2 == 0 else 2.0
        ang = -math.pi / 2 + k * math.pi / 5
        pts.append((5.5 + r * math.cos(ang), 16 + r * math.sin(ang)))
    m = b.poly(pts)
    b.ball(m, 5.5, 16, 4.6, 4.6, gold)
    b.outline()
    # bakelitlemez
    r = toy_canvas(11)
    m = r.ellipse(5.5, 16.5, 4.4, 4.4)
    r.fill(m, rgb('#16161c'))
    r.fill(r.ellipse(5.5, 16.5, 3.4, 3.4) & ~r.ellipse(5.5, 16.5, 2.8, 2.8), rgb('#2c2c36'))
    r.fill(r.ellipse(5.5, 16.5, 1.6, 1.6), rgb('#ff4fa3'))
    r.px(5, 16, rgb('#16161c'))
    r.pxs([(3, 13), (4, 13)], rgb('#6a6a80'))
    r.outline((0, 0, 0, 255), sel=False)
    return toys_sheet([a, b, r])


# ================================================================ Cicagaléria
# Bársony múzeumi pad aranyozott, díszes keretléccel; az oszlop hornyolt
# fehér márványoszlop fejezettel és lépcsős talapzattal.

GOLD = Ramp(['#8a5f12', '#b88420', '#e0b23e', '#fbe08a'], '#4a3006')
MARBLE = Ramp(['#9ea2aa', '#c6c9cf', '#e4e6ea', '#fbfbfc'], '#565a63')

GALERIA_VARIANTS = [
    dict(velvet=Ramp(['#5a0f1c', '#801a2a', '#a82a3c', '#cc4a58'], '#2e0610')),
    dict(velvet=Ramp(['#0f3d2c', '#17573f', '#237556', '#3a9672'], '#071e15')),
    dict(velvet=Ramp(['#1a2456', '#26367a', '#3550a3', '#5574c8'], '#0b1130')),
]


def galeria_front(w, v):
    vel = v['velvet']
    c = Canvas(w, PAD_H)
    c.fill(c.rect(0, 0, w, PAD_H), GOLD.line)
    c.fill(c.rect(1, 1, w - 1, 3), vel[2])             # bársonypárna pereme
    c.fill(c.rect(1, 1, w - 1, 2), vel[3])
    c.fill(c.rect(1, 3, w - 1, 4), GOLD[3])            # aranyléc
    c.fill(c.rect(1, 4, w - 1, 10), GOLD[2])
    c.fill(c.rect(1, 9, w - 1, 10), GOLD[1])
    c.fill(c.rect(1, 10, w - 1, 11), GOLD[0])
    for x in range(2, w - 2):                          # tojás-és-nyíl díszítés
        k = x % 6
        if k in (1, 2, 3):
            c.px(x, 6, GOLD[3] if k == 1 else GOLD[2])
            c.px(x, 7, GOLD[1])
            if k == 2:
                c.px(x, 5, GOLD[3])
        elif k == 4:
            c.px(x, 5, GOLD[1]); c.px(x, 6, GOLD[0]); c.px(x, 7, GOLD[0])
        else:
            c.px(x, 8, GOLD[1])
    for x in range(2, w - 2, 2):                       # gyöngysor alul
        c.px(x, 9, GOLD[3])
    round_corners(c, GOLD.line)
    return c


def galeria_mid(w, v, kind, back):
    vel = v['velvet']
    top = vel[3] if kind == 0 else vel[2]
    s = mid_slice(w, top, GOLD[0], GOLD.line, back, speck=(vel[1], 0.08), seed=kind)
    return s


def galeria_post_body():
    w, h = 16, 12
    rnd = random.Random(11)
    veins = set()
    x, y = 6, 0
    for _ in range(h):                                 # halvány márványér
        veins.add((x, y))
        y += 1
        x = max(3, min(12, x + rnd.choice((-1, 0, 0, 1))))
    veins.add((10, 3)); veins.add((11, 4)); veins.add((11, 5))

    def col(x, y, i):
        if (x - 2) % 3 == 0:                           # hornyok
            i -= 1
        c = MARBLE[i]
        if (x, y) in veins:
            c = dark(c, 0.88)
        return c
    return post_canvas(w, h, 2, 14, col, MARBLE.line)


def galeria_post_top():
    """Ión fejezet: két csiga, középen tojássor."""
    w, h = 24, 6
    c = Canvas(w, h)
    c.fill(c.rect(0, 0, w, 2), MARBLE[3])              # fedőlap
    c.fill(c.rect(0, 1, w, 2), MARBLE[2])
    c.fill(c.rect(3, 2, w - 3, 5), MARBLE[2])
    c.fill(c.rect(3, 4, w - 3, 5), MARBLE[1])
    for cx in (3.5, w - 3.5):                          # csigák
        m = c.ellipse(cx, 3.5, 2.6, 2.6)
        c.ball(m, cx, 3.5, 2.6, 2.6, MARBLE)
        c.px(int(cx), 3, MARBLE[0])
    for x in range(7, w - 7, 2):
        c.px(x, 3, MARBLE[0])
    c.fill(c.rect(5, 5, w - 5, 6), MARBLE[1])
    c.outline()
    return c


def galeria_post_base():
    w, h = 26, 7
    c = Canvas(w, h)
    c.fill(c.rect(4, 0, w - 4, 2), MARBLE[2])          # párnatag
    c.fill(c.rect(4, 0, w - 4, 1), MARBLE[3])
    c.fill(c.rect(2, 2, w - 2, 4), MARBLE[2])
    c.fill(c.rect(2, 3, w - 2, 4), MARBLE[1])
    c.fill(c.rect(1, 4, w - 1, 7), MARBLE[1])          # lábazat
    c.fill(c.rect(1, 4, w - 1, 5), MARBLE[3])
    c.pxs([(6, 5), (7, 6), (15, 5), (16, 5), (20, 6)], MARBLE[0])
    c.outline()
    return c


def galeria_toys():
    # aranybojt
    a = toy_canvas(10, string=GOLD[1])
    a.fill(a.ellipse(5.5, 11.5, 1.8, 1.8), GOLD[2])
    a.fill(a.rect(4, 13, 8, 14), GOLD[1])
    tas = a.poly([(4, 14), (7, 14), (9, 21), (2, 21)])
    a.fill(tas, GOLD[2])
    for x in range(2, 10, 2):
        a.fill(a.rect(x, 16, x + 1, 21) & tas, GOLD[1])
    a.px(4, 15, GOLD[3])
    a.outline()
    # érem szalagon
    b = toy_canvas(0)
    b.fill(b.poly([(2, 0), (5, 0), (6, 12), (4, 12)]), rgb('#2f5fb0'))
    b.fill(b.poly([(6, 0), (9, 0), (7, 12), (5, 12)]), rgb('#c23a3a'))
    m = b.ellipse(5.5, 16, 3.6, 3.6)
    b.ball(m, 5.5, 16, 3.6, 3.6, GOLD)
    b.px(5, 16, GOLD[1]); b.px(6, 15, GOLD[1])
    b.outline()
    # pici aranykeretes kép (Cini portréja)
    p = toy_canvas(11)
    p.fill(p.rect(1, 11, 10, 21), GOLD[2])
    p.fill(p.rect(1, 11, 10, 12), GOLD[3])
    p.fill(p.rect(2, 12, 9, 20), rgb('#7fb6d8'))
    p.fill(p.ellipse(5.5, 17.5, 2.6, 2.2), rgb('#e8913a'))
    p.pxs([(3, 15), (8, 15)], rgb('#e8913a'))
    p.pxs([(5, 18), (6, 18)], rgb('#ffffff'))
    p.outline()
    return toys_sheet([a, b, p])


# ================================================================ Állatorvosi rendelő
# Steppelt műbőr vizsgálóasztal-párna acél kerettel; az oszlop fehér
# géz kötszerrel van betekerve, a talp kerekes acéllábazat.

RENDELO_VARIANTS = [
    dict(vinyl=Ramp(['#3f8f7a', '#5bb39a', '#86d3bc', '#c0f0e0'], '#1f4d40')),
    dict(vinyl=Ramp(['#3d6f9e', '#5590c4', '#82b5e2', '#c2e0fa'], '#1c3a58')),
    dict(vinyl=Ramp(['#b05a74', '#d47b95', '#eca4b8', '#ffd6e2'], '#5c2a3a')),
]


def rendelo_front(w, v):
    vin = v['vinyl']
    c = Canvas(w, PAD_H)
    c.fill(c.rect(0, 0, w, PAD_H), STEEL.line)
    c.fill(c.rect(1, 1, w - 1, 8), vin[2])             # párna
    c.fill(c.rect(1, 1, w - 1, 2), vin[3])
    c.fill(c.rect(1, 7, w - 1, 8), vin[1])
    for x in range(3, w - 3, 2):                       # varrás
        c.px(x, 2, vin[1])
    for x in range(8, w - 6, 14):                      # steppelő gombok
        c.px(x, 4, vin[0]); c.px(x + 1, 5, vin[0])
        c.px(x - 1, 5, vin[1]); c.px(x, 5, vin[3]); c.px(x, 6, vin[1])
        c.px(x - 3, 3, vin[3]); c.px(x + 3, 6, vin[1])
    c.fill(c.rect(1, 8, w - 1, 9), STEEL.line)
    c.fill(c.rect(1, 9, w - 1, 10), STEEL[3])          # acélkeret
    c.fill(c.rect(1, 10, w - 1, 11), STEEL[1])
    for x in (3, w - 4):
        c.px(x, 9, STEEL[0]); c.px(x, 10, STEEL[0])    # csavarok
    round_corners(c, STEEL.line)
    return c


def rendelo_mid(w, v, kind, back):
    vin = v['vinyl']
    top = vin[3] if kind == 0 else vin[2]
    return mid_slice(w, top, STEEL[0], STEEL.line, back)


def rendelo_post_body():
    gauze = Ramp(['#a9b0b8', '#cfd5db', '#eef1f4', '#ffffff'], '#5a6068')
    w, h = 16, 16

    def col(x, y, i):
        t = (y - (x - 2) // 3) % 8                     # ferde, átfedő kötszerrétegek
        if t == 0:
            i -= 2
        elif t == 1:
            i -= 1
        c = gauze[i]
        if (x + y) % 4 == 0 and t > 2:                 # gézszövés
            c = dark(c, 0.95)
        if 5 <= y <= 7 and 2 <= x < 14 and (y == 6 or x % 5):     # piros kereszt a ragtapaszon
            pass
        return c
    c = post_canvas(w, h, 2, 14, col, gauze.line)
    # bézs ragtapasz csík piros kereszttel
    for y in (10, 11, 12):
        for x in range(2, 14):
            i = cyl_index(x, 8, 6.5)
            c.a[y, x] = [rgb('#b28a5e'), rgb('#d1a676'), rgb('#e9c597'), rgb('#f7deb8')][i]
    c.pxs([(7, 10), (7, 11), (7, 12), (6, 11), (8, 11)], rgb('#d23a3a'))
    return c


def rendelo_post_top():
    w, h = 18, 3
    c = Canvas(w, h)
    m = c.rect(1, 0, w - 1, h)
    c.tube(m, w / 2, -2, w / 2, h + 2, w / 2 - 0.5, STEEL)
    c.fill(c.rect(0, 0, 1, h), STEEL.line)
    c.fill(c.rect(w - 1, 0, w, h), STEEL.line)
    c.fill(c.rect(0, h - 1, w, h), STEEL.line)
    return c


def rendelo_post_base():
    """Acél csillagtalp két görgővel."""
    w, h = 28, 8
    c = Canvas(w, h)
    c.fill(c.rect(9, 0, 19, 2), STEEL[2])
    c.fill(c.rect(9, 0, 19, 1), STEEL[3])
    c.fill(c.poly([(9, 1), (19, 1), (27, 4), (1, 4)]), STEEL[1])
    c.fill(c.rect(1, 3, 27, 4), STEEL[0])
    c.fill(c.poly([(9, 1), (19, 1), (20, 2), (8, 2)]), STEEL[3])
    wheel = Ramp(['#16181c', '#2a2d33', '#474b54', '#6a707c'], '#000000')
    for cx in (4.5, 23.5):
        m = c.ellipse(cx, 6, 2.0, 2.0)
        c.ball(m, cx, 6, 2.0, 2.0, wheel)
        c.px(int(cx), 6, STEEL[2])
    c.outline()
    return c


def rendelo_toys():
    bone = Ramp(['#b9ab8c', '#d9ccae', '#f0e6cf', '#fffbf0'], '#665c48')
    a = toy_canvas(11)
    shaft = a.rect(4.5, 13, 6.5, 19)
    knobs = a.ellipse(4.2, 13, 1.6, 1.6) | a.ellipse(6.8, 13, 1.6, 1.6) | a.ellipse(4.2, 19.5, 1.6, 1.6) | a.ellipse(6.8, 19.5, 1.6, 1.6)
    a.fill(shaft | knobs, bone[2])
    a.fill((shaft | knobs) & (a.X < 5), bone[3])
    a.fill((shaft | knobs) & (a.X > 7.4), bone[1])
    a.outline()
    # kapszula
    b = toy_canvas(11)
    top = b.capsule(5.5, 13.5, 5.5, 16.5, 2.4)
    bot = b.capsule(5.5, 16.5, 5.5, 19.5, 2.4)
    b.fill(bot, rgb('#f4f4f4'))
    b.fill(top & (b.Y < 16.5), rgb('#d23a3a'))
    b.fill(top & (b.Y < 16.5) & (b.X < 5), rgb('#f07070'))
    b.fill(bot & (b.Y >= 16.5) & (b.X > 6.5), rgb('#cfcfd6'))
    b.outline((60, 30, 30, 255), sel=False)
    # lázmérő
    t = toy_canvas(10)
    t.fill(t.rect(4.5, 10, 6.5, 19), rgb('#eef4f8'))
    t.fill(t.rect(5, 14, 6, 19), rgb('#d23a3a'))
    t.fill(t.ellipse(5.5, 19.5, 1.8, 1.8), rgb('#d23a3a'))
    t.pxs([(4, 12), (4, 14), (4, 16)], rgb('#6a7480'))
    t.outline((50, 60, 70, 255), sel=False)
    return toys_sheet([a, b, t])


# ================================================================ Háztető
# Viharvert deszkák szögekkel; az oszlop rozsdás bádog lefolyócső
# bilincsekkel, a talp téglatömb.

ROOF_VARIANTS = [
    dict(wood=Ramp(['#5f5a52', '#7e786d', '#a09a8c', '#c4beae'], '#2f2b26'), paint=None),
    dict(wood=Ramp(['#5a3a20', '#80552f', '#a87644', '#c99a63'], '#33200f'), paint=None),
    dict(wood=Ramp(['#5a3a20', '#80552f', '#a87644', '#c99a63'], '#33200f'),
         paint=Ramp(['#2f5a4a', '#3f7a62', '#5b9c80', '#86c2a4'], '#16302a')),
]
NAIL = Ramp(['#3a3c40', '#5a5d63', '#8a8e96', '#c0c4cc'], '#1a1b1e')
BRICKS = Ramp(['#7a2f22', '#a4432f', '#c65d3f', '#e0835c'], '#3d1711')


def roof_front(w, v):
    wood = v['wood']
    c = Canvas(w, PAD_H)
    c.fill(c.rect(0, 0, w, PAD_H), wood.line)
    rnd = random.Random(w * 5 + (1 if v['paint'] else 0))
    for (y0, y1) in ((1, 6), (6, 11)):                  # két deszka egymás fölött
        c.fill(c.rect(1, y0, w - 1, y1), wood[2])
        c.fill(c.rect(1, y0, w - 1, y0 + 1), wood[3])
        c.fill(c.rect(1, y1 - 1, w - 1, y1), wood[1])
        for _ in range(w // 6):                         # erezet
            x = rnd.randrange(2, w - 8)
            y = rnd.randrange(y0 + 1, y1 - 1)
            for k in range(rnd.randrange(3, 8)):
                c.px(x + k, y, wood[1])
        kx = rnd.randrange(8, w - 8)                    # göcs
        c.pxs([(kx, y0 + 2), (kx + 1, y0 + 2)], wood[0])
        c.px(kx + 1, y0 + 1, wood[1])
    if v['paint']:                                      # pattogzó zöld festék
        p = v['paint']
        for y in range(1, 11):
            for x in range(1, w - 1):
                n = math.sin(x * 0.37 + y * 0.9) + math.sin(x * 0.13 - y * 0.4) * 1.3
                if n > -0.6:
                    base = tuple(int(q) for q in c.a[y, x])
                    i = 3 if base == wood[3] else (1 if base in (wood[1], wood[0]) else 2)
                    c.a[y, x] = p[i]
    c.fill(c.rect(1, 6, w - 1, 7), wood.line)           # rés a deszkák közt
    for x in list(range(4, w - 4, 34)) + [w - 5]:       # szögek
        for y in (3, 8):
            c.px(x, y, NAIL[3]); c.px(x + 1, y, NAIL[1])
            c.px(x, y + 1, (60, 40, 30, 255))           # rozsdacsík
    round_corners(c, wood.line)
    return c


def roof_mid(w, v, kind, back):
    wood = v['paint'] or v['wood']
    top = wood[3] if kind == 0 else wood[2]
    return mid_slice(w, top, dark(v['wood'][0], 0.8), wood.line, back, speck=(wood[1], 0.1), seed=kind)


def roof_post_body():
    tin = Ramp(['#4f6672', '#718b97', '#9ab2bc', '#c9dbe2'], '#27353c')
    rust = Ramp(['#5a2d1a', '#84462a', '#ad6238', '#d08a55'], '#2e160c')
    w, h = 14, 16
    rnd = random.Random(4)
    spots = {(rnd.randrange(3, 11), rnd.randrange(3, 14)) for _ in range(9)}

    def col(x, y, i):
        if y in (0, 1, 2):                              # bilincs
            return [NAIL[0], NAIL[1], NAIL[2], NAIL[3]][min(3, i + (1 if y == 0 else 0))] if y < 2 else NAIL[0]
        if (x, y) in spots or (x - 1, y) in spots or (x, y - 1) in spots and y < 10:
            return rust[i]
        if (x, y - 2) in spots and (x + y) % 2:
            return rust[max(0, i - 1)]                  # lefolyó rozsdacsík
        if y == 9:
            return tin[max(0, i - 1)]                   # cső illesztése
        return tin[i]
    c = post_canvas(w, h, 2, 12, col, tin.line)
    for x in range(1, 13):                              # a bilincs kicsit szélesebb
        c.a[0, x] = NAIL[2] if x > 1 else NAIL.line
        c.a[1, x] = NAIL[1] if x > 1 else NAIL.line
    c.a[0, 0] = c.a[1, 0] = c.a[0, 13] = c.a[1, 13] = NAIL.line
    return c


def roof_post_top():
    w, h = 18, 3
    c = Canvas(w, h)
    c.fill(c.rect(0, 0, w, h), NAIL.line)
    c.fill(c.rect(1, 0, w - 1, 2), NAIL[2])
    c.fill(c.rect(1, 0, w - 1, 1), NAIL[3])
    c.pxs([(3, 1), (w - 4, 1)], NAIL[0])
    return c


def roof_post_base():
    w, h = 24, 9
    c = Canvas(w, h)
    c.fill(c.rect(0, 0, w, h), BRICKS.line)
    mortar = rgb('#d9c3a5')
    c.fill(c.rect(1, 1, w - 1, h - 1), mortar)
    for row, y in enumerate((1, 5)):
        off = 0 if row == 0 else 5
        x = 1 - off
        while x < w - 1:
            x0, x1 = max(1, x), min(w - 1, x + 9)
            c.fill(c.rect(x0, y, x1, y + 3), BRICKS[2])
            c.fill(c.rect(x0, y, x1, y + 1), BRICKS[3])
            c.fill(c.rect(x0, y + 2, x1, y + 3), BRICKS[1])
            x += 10
    c.pxs([(4, 2), (15, 6), (19, 3)], BRICKS[0])
    return c


def roof_toys():
    # ruhacsipesz
    a = toy_canvas(11)
    wood = Ramp(['#9a6a38', '#bf8c52', '#ddb075', '#f0cf9a'], '#4f3216')
    a.fill(a.poly([(4, 11), (6, 11), (6, 21), (5, 21)]), wood[2])
    a.fill(a.poly([(6, 11), (8, 11), (7, 21), (6, 21)]), wood[3])
    a.fill(a.rect(3, 14, 9, 16), NAIL[2])
    a.fill(a.rect(3, 14, 9, 15), NAIL[3])
    a.outline()
    # galambtoll
    b = toy_canvas(10)
    fe = b.ellipse(5.5, 16, 2.4, 5.8, 0.25)
    b.fill(fe, rgb('#a3a7b8'))
    b.fill(fe & (b.X < 5.2), rgb('#cfd2de'))
    b.fill(fe & (b.Y > 19), rgb('#56596a'))
    for i in range(10):
        b.px(5 + (i > 6), 11 + i, rgb('#e8eaf0'))
    b.outline((40, 42, 56, 255), sel=False)
    # konzervdoboz
    t = toy_canvas(12)
    can = t.rect(2, 13, 10, 21)
    t.tube(can, 6, 10, 6, 24, 4.0, Ramp(['#5d6670', '#8a939c', '#bcc4cc', '#eef2f6'], '#2a3036'))
    t.fill(t.rect(2, 15, 10, 19), rgb('#c23a3a'))
    t.fill(t.rect(2, 16, 10, 17), rgb('#f2d24a'))
    t.fill(t.rect(2, 15, 4, 19), rgb('#e06060'))
    t.outline()
    return toys_sheet([a, b, t])


# ================================================================ Felhők között
# Pihe-puha felhőpárnák hullámos széllel; az oszlop fehér-égszínkék
# csavart felhőkötél csillámokkal, a fej és a talp egy-egy kis felhőpamacs.

CLOUD_VARIANTS = [
    dict(c=Ramp(['#a9c6e0', '#cfe2f2', '#ecf5fc', '#ffffff'], '#7e9fc0')),
    dict(c=Ramp(['#d9a3c0', '#f0c4da', '#fde0ee', '#fff6fa'], '#b07894')),
    dict(c=Ramp(['#d6bd7a', '#eedb9e', '#fbf0c8', '#fffbea'], '#a8904c')),
]


def cloud_shape(w, seed=0):
    """Felső és alsó átlátszó sorok száma oszloponként (pamacsos szél)."""
    tops, bots = [], []
    for x in range(w):
        p = (x + seed) % 10
        t = [2, 1, 1, 0, 0, 0, 0, 1, 1, 2][p]
        q = (x + seed + 5) % 8
        b = [1, 0, 0, 0, 0, 0, 0, 1][q]
        if x in (0, w - 1):
            t, b = t + 2, b + 2
        elif x in (1, w - 2):
            t, b = t + 1, b + 1
        tops.append(t)
        bots.append(b)
    return lambda x: (tops[x], bots[x])


def cloud_front(w, v):
    cl = v['c']
    c = Canvas(w, PAD_H)
    shape = cloud_shape(w)
    for x in range(w):
        t, b = shape(x)
        for y in range(PAD_H):
            if y < t or y >= PAD_H - b:
                continue
            rel = (y - t) / max(1, (PAD_H - b - t))
            i = 3 if rel < 0.35 else (2 if rel < 0.6 else (1 if rel < 0.85 else 0))
            c.a[y, x] = cl[i]
    # kis pamacsok a test közepén
    for x in range(6, w - 6, 10):
        c.pxs([(x, 5), (x + 1, 5), (x + 2, 6)], cl[2])
        c.pxs([(x - 1, 6), (x, 7), (x + 1, 7)], cl[3])
    c.outline(cl.line, sel=False)
    return c


def cloud_mid(w, v, kind, back):
    cl = v['c']
    top = cl[3] if kind == 0 else cl[2]
    shape = cloud_shape(w, seed=3 + kind * 4)
    return mid_slice(w, top, cl[1], cl.line, back, shape=shape)


def cloud_post_body():
    white = Ramp(['#b6cde2', '#d6e6f4', '#f0f7fd', '#ffffff'], '#7e9fc0')
    blue = Ramp(['#7fa6cc', '#9cc0e2', '#bcd8f2', '#dcecfa'], '#5a7ea6')
    w, h = 14, 12

    def col(x, y, i):
        band = ((y + (x - 2)) // 3) % 2                 # csavart kötél
        c = (blue if band else white)[i]
        if (x, y) in ((5, 2), (9, 8)):
            return rgb('#fff3a8')                       # csillám
        return c
    return post_canvas(w, h, 2, 12, col, white.line)


def puff(w, h, blobs, ramp):
    c = Canvas(w, h)
    m = np.zeros(c.a.shape[:2], bool)
    for (cx, cy, r) in blobs:
        m |= c.ellipse(cx, cy, r, r * 0.8)
    c.ball(m, w / 2, h * 0.4, w / 2, h * 0.9, ramp, thr=(0.25, 0.45, 0.7))
    c.outline(ramp.line, sel=False)
    return c


def cloud_post_top():
    ramp = CLOUD_VARIANTS[0]['c']
    return puff(22, 6, [(5, 3, 3.5), (11, 2.5, 4.5), (17, 3, 3.5)], ramp)


def cloud_post_base():
    ramp = CLOUD_VARIANTS[0]['c']
    return puff(30, 9, [(6, 5.5, 4.5), (14, 4.5, 6.0), (23, 5.5, 5.0)], ramp)


def cloud_toys():
    gold = Ramp(['#c08a18', '#e6b030', '#ffd95a', '#fff6c0'], '#6a4a08')
    # csillag
    a = toy_canvas(11, string=rgb('#c9d6e4'))
    pts = []
    for k in range(10):
        r = 4.6 if k % 2 == 0 else 2.0
        ang = -math.pi / 2 + k * math.pi / 5
        pts.append((5.5 + r * math.cos(ang), 16 + r * math.sin(ang)))
    m = a.poly(pts)
    a.ball(m, 5.5, 16, 4.6, 4.6, gold)
    a.outline()
    # holdsarló
    b = toy_canvas(11, string=rgb('#c9d6e4'))
    m = b.ellipse(5.5, 16.5, 4.2, 4.2) & ~b.ellipse(7.5, 15.0, 3.6, 3.6)
    b.ball(m, 5.5, 16.5, 4.2, 4.2, gold)
    b.outline()
    # angyaltoll
    t = toy_canvas(10, string=rgb('#c9d6e4'))
    fe = t.ellipse(5.5, 16, 2.6, 5.8, -0.25)
    t.fill(fe, rgb('#f4f8fc'))
    t.fill(fe & (t.X > 6), rgb('#d6e4f2'))
    for i in range(10):
        t.px(5 - (i > 6), 11 + i, rgb('#c2d4e8'))
    t.outline(rgb('#7e9fc0'), sel=False)
    return toys_sheet([a, b, t])


# ---------------------------------------------------------------- összesítés

THEMES = {
    'nagyi': (nagyi_front, nagyi_mid, NAGYI_VARIANTS, nagyi_post_body, nagyi_post_top, nagyi_post_base, nagyi_toys),
    'konyha': (konyha_front, konyha_mid, KONYHA_VARIANTS, konyha_post_body, konyha_post_top, konyha_post_base, konyha_toys),
    'disco': (disco_front, disco_mid, DISCO_VARIANTS, disco_post_body, disco_post_top, disco_post_base, disco_toys),
    'galeria': (galeria_front, galeria_mid, GALERIA_VARIANTS, galeria_post_body, galeria_post_top, galeria_post_base, galeria_toys),
    'rendelo': (rendelo_front, rendelo_mid, RENDELO_VARIANTS, rendelo_post_body, rendelo_post_top, rendelo_post_base, rendelo_toys),
    'teto': (roof_front, roof_mid, ROOF_VARIANTS, roof_post_body, roof_post_top, roof_post_base, roof_toys),
    'felho': (cloud_front, cloud_mid, CLOUD_VARIANTS, cloud_post_body, cloud_post_top, cloud_post_base, cloud_toys),
}


def as_image(x):
    return x if isinstance(x, Image.Image) else x.image()


def build_all():
    """{téma-id: {fájlnév: kép}}"""
    out = {}
    for tid, (front, mid, variants, body, top, base, toys) in THEMES.items():
        out[tid] = {
            'pads.png': pads_atlas(front, mid, variants),
            'post_body.png': as_image(body()),
            'post_top.png': as_image(top()),
            'post_base.png': as_image(base()),
            'toys.png': as_image(toys()),
        }
    return out
