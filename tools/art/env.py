"""Környezet: kaparófa-platformok, fal, ablak, képek, polc, távoli város, felhők."""
import math
import random
import numpy as np
from PIL import Image
from px import Canvas, Ramp, rgb

# ---------- kaparófa lapok ----------
FABRICS = [
    Ramp(['#4d3a78', '#6b54a3', '#8f78c9', '#b7a4e6'], '#2a1d47'),   # levendula
    Ramp(['#1f5e63', '#2f8a86', '#52b3a4', '#8fdcc4'], '#12383d'),   # türkiz
    Ramp(['#8c3b4a', '#c25a63', '#e58a84', '#ffc0ad'], '#4f1d2a'),   # lazac
]
PAD_WIDTHS = [110, 130, 150, 180, 220]
PAD_H = 12
PAD_CELL_W = 224
SISAL = Ramp(['#8a6230', '#b98d4c', '#dcb876', '#f3dca4'], '#4a3216')
WOOD = Ramp(['#5a3a20', '#80552f', '#a87644', '#c99a63'], '#33200f')


def pad_front(w, fab):
    c = Canvas(w, PAD_H)
    line = fab.line
    c.fill(c.rect(0, 0, w, PAD_H), line)
    # belső felület (1 px körvonal, lekerekített sarkok)
    inner = c.rect(1, 1, w - 1, PAD_H - 1)
    c.fill(inner, fab[2])
    c.fill(c.rect(1, 1, w - 1, 2), fab[3])                 # bolyhos felső él
    c.fill(c.rect(1, 2, w - 1, 3), fab[3])
    c.fill(c.rect(1, PAD_H - 4, w - 1, PAD_H - 2), fab[1])  # alsó árnyék
    c.fill(c.rect(1, PAD_H - 2, w - 1, PAD_H - 1), fab[0])
    # bolyhok a felső élen és öltések
    rnd = random.Random(w * 7 + len(fab.t[0]))
    for x in range(2, w - 2):
        if rnd.random() < 0.35:
            c.px(x, 3, fab[3])
        if rnd.random() < 0.18:
            c.px(x, 2, fab[2])
    for x in range(4, w - 4, 4):
        c.px(x, 6, fab[1]); c.px(x + 1, 6, fab[3])
    # lekerekített sarkok
    for (x, y) in ((0, 0), (w - 1, 0), (0, PAD_H - 1), (w - 1, PAD_H - 1)):
        c.a[y, x] = (0, 0, 0, 0)
    for (x, y) in ((1, 1), (w - 2, 1), (1, PAD_H - 2), (w - 2, PAD_H - 2)):
        c.a[y, x] = line
    # mancs-embléma középen
    mx = w // 2
    paw = fab[0]
    c.pxs([(mx - 1, 7), (mx, 7), (mx - 1, 8), (mx, 8), (mx - 2, 5), (mx + 1, 5), (mx - 3, 7), (mx + 2, 7)], paw)
    return c


def pad_mid(w, fab, variant, back=False):
    """Közbülső szelet: felül a lap teteje (világos plüss), alul az alja (sötét).

    Ezekből csak a kilógó perem látszik: felülről nézve a felső sorok (a lap
    teteje), alulról az alsók (a lap alja), oldalról a szélső oszlopok.
    """
    c = Canvas(w, PAD_H)
    half = PAD_H // 2
    top = fab[3] if variant == 0 else rgb_mix(fab[3], fab[2], 0.30)
    under = rgb_mix(fab[0], fab.line, 0.25) if variant == 0 else rgb_mix(fab[0], fab.line, 0.5)
    c.fill(c.rect(0, 0, w, half), top)
    c.fill(c.rect(0, half, w, PAD_H), under)
    rnd = random.Random(w * 13 + variant * 101)
    for x in range(1, w - 1):
        for y in range(0, half):
            if rnd.random() < 0.08:
                c.px(x, y, fab[2])
    if back:
        c.fill(c.rect(0, 0, w, 1), fab.line)
        c.fill(c.rect(0, PAD_H - 1, w, PAD_H), fab.line)
        c.fill(c.rect(0, 0, 1, PAD_H), fab.line)
        c.fill(c.rect(w - 1, 0, w, PAD_H), fab.line)
    return c


def rgb_mix(a, b, t):
    return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3)) + (255,)


def pads_atlas():
    """Oszlopok: elöl, hátul, köztes A, köztes B. Sorok: szín*6 + szélesség-index."""
    out = Image.new('RGBA', (PAD_CELL_W * 4, PAD_H * len(FABRICS) * len(PAD_WIDTHS)), (0, 0, 0, 0))
    for ci, fab in enumerate(FABRICS):
        for wi, w in enumerate(PAD_WIDTHS):
            y = (ci * len(PAD_WIDTHS) + wi) * PAD_H
            for k, cv in enumerate((pad_front(w, fab), pad_mid(w, fab, 0, back=True), pad_mid(w, fab, 0), pad_mid(w, fab, 1))):
                out.paste(cv.image(), (k * PAD_CELL_W, y))
    return out


def post_body():
    """Szizálkötéllel tekert oszlop függőlegesen csempézhető darabja (18x12)."""
    w, h = 18, 12
    c = Canvas(w, h)
    x0, x1 = 3, 15
    body = c.rect(x0, 0, x1, h)
    c.tube(body, (x0 + x1) / 2, -5, (x0 + x1) / 2, h + 5, 6.0, SISAL, thr=(0.28, 0.5, 0.86))
    # kötélmenetek: ferde sötét vonalak, 4 pixelenként ismétlődnek
    for y in range(-8, h + 8, 4):
        for x in range(x0, x1):
            yy = y + (x - x0) // 3
            if 0 <= yy < h:
                cur = tuple(int(v) for v in c.a[yy, x])
                idx = SISAL.t.index(cur) if cur in SISAL.t else 1
                c.px(x, yy, SISAL[max(0, idx - 1)])
    c.fill(c.rect(x0 - 1, 0, x0, h), SISAL.line)
    c.fill(c.rect(x1, 0, x1 + 1, h), SISAL.line)
    return c


def post_base():
    """Az oszlop fa talpa (18x5)."""
    w, h = 18, 5
    c = Canvas(w, h)
    c.fill(c.rect(0, 0, w, h), WOOD.line)
    c.fill(c.rect(1, 1, w - 1, h - 1), WOOD[2])
    c.fill(c.rect(1, 1, w - 1, 2), WOOD[3])
    c.fill(c.rect(1, h - 2, w - 1, h - 1), WOOD[1])
    for (x, y) in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        c.a[y, x] = (0, 0, 0, 0)
    return c


def toys():
    """Lógó játékok: labda, toll, csengő. 11x22-es cellák."""
    cw, ch = 11, 22
    out = Image.new('RGBA', (cw * 3, ch), (0, 0, 0, 0))
    red = Ramp(['#8e1f2a', '#c8323c', '#ee5a5f', '#ff9a94'], '#4d1018')
    gold = Ramp(['#9a6a12', '#d49a1e', '#f6c93f', '#fff09a'], '#5a3a08')
    blue = Ramp(['#234a8a', '#3672c4', '#62a3ea', '#a9d4ff'], '#152a52')
    # labda
    c = Canvas(cw, ch)
    c.fill(c.rect(5, 0, 6, 12), rgb('#3a2a20'))
    b = c.ellipse(5.5, 16, 3.6, 3.6)
    c.ball(b, 5.5, 16, 3.6, 3.6, red)
    c.outline()
    out.paste(c.image(), (0, 0))
    # toll
    c = Canvas(cw, ch)
    c.fill(c.rect(5, 0, 6, 9), rgb('#3a2a20'))
    f = c.ellipse(5.5, 14.5, 2.6, 5.6)
    c.ball(f, 5.5, 14.5, 2.6, 5.6, blue)
    c.fill(c.rect(5, 9, 6, 20), blue[3])
    c.pxs([(4, 12), (6, 14), (4, 16), (6, 18)], blue[0])
    c.outline()
    out.paste(c.image(), (cw, 0))
    # csengő
    c = Canvas(cw, ch)
    c.fill(c.rect(5, 0, 6, 11), rgb('#3a2a20'))
    b = c.ellipse(5.5, 15, 3.4, 3.4)
    c.ball(b, 5.5, 15, 3.4, 3.4, gold)
    c.fill(c.rect(3, 16, 8, 17), gold[0])
    c.px(5, 17, gold.line)
    c.outline()
    out.paste(c.image(), (cw * 2, 0))
    return out


# ---------- fal ----------
WALL = ['#d9c7a0', '#e3d2ac', '#ecdcb8', '#f3e6c8']
WALL_MOTIF = '#cdb98e'
TILE = 32


def wallpaper_tile():
    c = Canvas(TILE, TILE)
    c.fill(c.rect(0, 0, TILE, TILE), rgb(WALL[2]))
    # függőleges sávok
    c.fill(c.rect(0, 0, 6, TILE), rgb(WALL[1]))
    c.fill(c.rect(16, 0, 22, TILE), rgb(WALL[1]))
    c.fill(c.rect(6, 0, 7, TILE), rgb(WALL[3])); c.fill(c.rect(22, 0, 23, TILE), rgb(WALL[3]))
    c.fill(c.rect(15, 0, 16, TILE), rgb(WALL[0])); c.fill(c.rect(31, 0, 32, TILE), rgb(WALL[0]))
    # apró mancsminták, eltolva
    def paw(x, y):
        m = rgb(WALL_MOTIF)
        c.pxs([(x, y + 2), (x + 1, y + 2), (x + 2, y + 2), (x, y + 3), (x + 1, y + 3), (x + 2, y + 3), (x + 1, y + 4),
               (x - 1, y + 1), (x + 1, y), (x + 3, y + 1)], m)
    paw(10, 5)
    paw(26, 21)
    # halvány pöttyök
    for (x, y) in ((2, 12), (18, 28), (11, 22), (27, 6)):
        c.px(x, y, rgb(WALL[0]))
    return c


def tiled(tile, tw, th):
    out = Canvas(tw * tile.w, th * tile.h)
    for j in range(th):
        for i in range(tw):
            out.a[j * tile.h:(j + 1) * tile.h, i * tile.w:(i + 1) * tile.w] = tile.a
    return out


FRAME = Ramp(['#b8ac98', '#ddd3c2', '#f4eee2', '#ffffff'], '#5c5143')
CURTAIN = Ramp(['#8a2f3a', '#b84a50', '#dc6e68', '#f59a8a'], '#4d1820')


def window_base(tile=None, shadow=None, frame=FRAME, knob='#8a7a5a'):
    """3x4 csempényi fal, benne ablak átlátszó üveggel és párkánnyal (függöny nélkül).

    Visszaadja a vásznat és az üveg téglalapját (x0, x1, y0, y1).
    """
    tile = tile if tile is not None else wallpaper_tile()
    c = Canvas(96, 128)
    c.a[:, :] = np.tile(tile.a, (128 // tile.h + 1, 96 // tile.w + 1, 1))[:128, :96]
    shadow = rgb(shadow) if shadow else rgb(WALL[0])
    x0, x1, y0, y1 = 20, 76, 18, 98
    # árnyék a keret körül a falon
    c.fill(c.rect(x0 - 5, y0 - 5, x1 + 5, y1 + 5), shadow)
    # külső keret
    c.fill(c.rect(x0 - 4, y0 - 4, x1 + 4, y1 + 4), frame.line)
    c.fill(c.rect(x0 - 3, y0 - 3, x1 + 3, y1 + 3), frame[2])
    c.fill(c.rect(x0 - 3, y0 - 3, x1 + 3, y0 - 2), frame[3])
    c.fill(c.rect(x0 - 3, y0 - 3, x0 - 2, y1 + 3), frame[3])
    c.fill(c.rect(x1 + 2, y0 - 3, x1 + 3, y1 + 3), frame[1])
    c.fill(c.rect(x0 - 3, y1 + 2, x1 + 3, y1 + 3), frame[1])
    c.fill(c.rect(x0 - 1, y0 - 1, x1 + 1, y1 + 1), frame.line)
    # üveg: átlátszó, halvány kékes árnyalat és csillanások
    c.a[y0:y1, x0:x1] = (190, 225, 245, 46)
    for k in range(0, 80):
        for (off, al) in ((10, 70), (11, 70), (12, 70), (17, 50), (30, 34), (31, 34)):
            x = x0 + off + k - 28
            y = y1 - 1 - k
            if x0 <= x < x1 and y0 <= y < y1:
                c.a[y, x] = (255, 255, 255, al)
    # osztók
    mx = (x0 + x1) // 2
    my = y0 + 28
    for ra in (c.rect(mx - 2, y0, mx + 2, y1), c.rect(x0, my - 2, x1, my + 2)):
        c.fill(ra, frame.line)
    c.fill(c.rect(mx - 1, y0, mx + 1, y1), frame[2]); c.fill(c.rect(mx - 1, y0, mx, y1), frame[3])
    c.fill(c.rect(x0, my - 1, x1, my + 1), frame[2]); c.fill(c.rect(x0, my - 1, x1, my), frame[3])
    # kilincs
    c.pxs([(mx + 3, my + 20), (mx + 4, my + 20), (mx + 3, my + 21), (mx + 3, my + 22)], rgb(knob))
    # párkány
    c.fill(c.rect(x0 - 8, y1 + 4, x1 + 8, y1 + 10), frame.line)
    c.fill(c.rect(x0 - 7, y1 + 5, x1 + 7, y1 + 9), frame[2])
    c.fill(c.rect(x0 - 7, y1 + 5, x1 + 7, y1 + 6), frame[3])
    c.fill(c.rect(x0 - 7, y1 + 8, x1 + 7, y1 + 9), frame[1])
    c.fill(c.rect(x0 - 6, y1 + 10, x1 + 6, y1 + 12), shadow)
    return c, (x0, x1, y0, y1)


ROD = Ramp(['#4a2f1a', '#6e4826', '#94673a', '#b98a55'], '#2b1a0c')


def curtain_rod(c, geom, rod=ROD):
    x0, x1, y0, y1 = geom
    c.fill(c.rect(x0 - 14, y0 - 11, x1 + 14, y0 - 7), rod.line)
    c.fill(c.rect(x0 - 13, y0 - 10, x1 + 13, y0 - 8), rod[2])
    c.fill(c.rect(x0 - 13, y0 - 10, x1 + 13, y0 - 9), rod[3])
    for fx in (x0 - 15, x1 + 14):
        b = c.ellipse(fx + 0.5, y0 - 9, 2.6, 2.6)
        c.ball(b, fx + 0.5, y0 - 9, 2.6, 2.6, rod)


def drapes(c, geom, curtain=CURTAIN, rod=ROD, ring='#e9d28a', ring_d='#b3963f'):
    """Karnis és kétoldali, redőzött függöny hullámos szegéllyel."""
    x0, x1, y0, y1 = geom
    curtain_rod(c, geom, rod)
    for side in (0, 1):
        cx0 = x0 - 12 if side == 0 else x1 - 4
        cw = 16
        for i in range(cw):
            x = cx0 + i
            fold = [2, 3, 2, 1, 0, 1, 2, 3, 2, 1, 1, 2, 3, 2, 1, 0][i]
            yb = y1 + 14 + (1 if i % 4 in (1, 2) else 0)
            for y in range(y0 - 7, yb):
                c.px(x, y, curtain[fold])
            c.px(x, yb, curtain.line)
            c.px(x, yb - 1, curtain[0])
        for y in range(y0 - 7, y1 + 15):
            c.px(cx0 - 1, y, curtain.line); c.px(cx0 + cw, y, curtain.line)
        # karikák
        for i in range(1, cw, 4):
            c.px(cx0 + i, y0 - 8, rgb(ring)); c.px(cx0 + i, y0 - 7, rgb(ring_d))


def window_block():
    """A nagyi ablaka: krémszín keret, piros függöny."""
    c, geom = window_base()
    drapes(c, geom)
    return c


def picture(kind):
    """Bekeretezett kép: 0 = halcsontváz, 1 = cicaportré, 2 = gombolyag."""
    w, h = (30, 24) if kind != 1 else (24, 30)
    c = Canvas(w + 2, h + 4)
    gold = Ramp(['#7a5212', '#b07c1e', '#dba83a', '#f6d778'], '#3f2a08')
    wood = WOOD
    fr = gold if kind != 2 else wood
    ox, oy = 1, 3
    c.fill(c.rect(ox, oy, ox + w, oy + h), fr.line)
    c.fill(c.rect(ox + 1, oy + 1, ox + w - 1, oy + h - 1), fr[2])
    c.fill(c.rect(ox + 1, oy + 1, ox + w - 1, oy + 2), fr[3]); c.fill(c.rect(ox + 1, oy + 1, ox + 2, oy + h - 1), fr[3])
    c.fill(c.rect(ox + 1, oy + h - 2, ox + w - 1, oy + h - 1), fr[1]); c.fill(c.rect(ox + w - 2, oy + 1, ox + w - 1, oy + h - 1), fr[1])
    c.fill(c.rect(ox + 3, oy + 3, ox + w - 3, oy + h - 3), fr.line)
    ix0, iy0, ix1, iy1 = ox + 4, oy + 4, ox + w - 4, oy + h - 4
    cx, cy = (ix0 + ix1) / 2, (iy0 + iy1) / 2
    if kind == 0:
        c.fill(c.rect(ix0, iy0, ix1, iy1), rgb('#2f7f86'))
        c.fill(c.rect(ix0, iy1 - 3, ix1, iy1), rgb('#256a70'))
        bone = rgb('#f4ecd8')
        c.fill(c.rect(int(cx) - 7, int(cy), int(cx) + 6, int(cy) + 1), bone)
        for k in range(-5, 5, 2):
            c.pxs([(int(cx) + k, int(cy) - 2), (int(cx) + k, int(cy) - 1), (int(cx) + k, int(cy) + 1), (int(cx) + k, int(cy) + 2)], bone)
        hd = c.ellipse(cx + 7.5, cy + 0.5, 3.2, 3.2) & c.rect(ix0, iy0, ix1, iy1)
        c.fill(hd, bone); c.px(int(cx) + 8, int(cy) - 1, rgb('#2f7f86'))
        c.pxs([(int(cx) - 8, int(cy) - 3), (int(cx) - 9, int(cy) - 4), (int(cx) - 8, int(cy) + 3), (int(cx) - 9, int(cy) + 4), (int(cx) - 8, int(cy) - 2), (int(cx) - 8, int(cy) + 2)], bone)
    elif kind == 1:
        c.fill(c.rect(ix0, iy0, ix1, iy1), rgb('#d9a441'))
        c.fill(c.rect(ix0, iy0, ix1, iy0 + 3), rgb('#e9bd5f'))
        dark = Ramp(['#2a2530', '#3d3745', '#58506a', '#7a7090'], '#17131c')
        bust = c.ellipse(cx, iy1 + 2, 7.5, 8) & c.rect(ix0, iy0, ix1, iy1)
        c.ball(bust, cx, iy1 + 2, 7.5, 8, dark)
        hd = c.ellipse(cx, cy - 1, 5.6, 5.0)
        ears = c.poly([(cx - 5.5, cy - 2), (cx - 4.5, cy - 9), (cx - 1, cy - 5)]) | c.poly([(cx + 5.5, cy - 2), (cx + 4.5, cy - 9), (cx + 1, cy - 5)])
        c.ball((hd | ears) & c.rect(ix0, iy0, ix1, iy1), cx, cy - 1, 6.5, 6.5, dark)
        c.px(int(cx) - 3, int(cy) - 1, rgb('#f6e27a')); c.px(int(cx) + 2, int(cy) - 1, rgb('#f6e27a'))
        c.px(int(cx), int(cy) + 1, rgb('#f29aa8'))
        # csokornyakkendő
        c.pxs([(int(cx) - 2, int(cy) + 5), (int(cx) - 1, int(cy) + 5), (int(cx) + 1, int(cy) + 5), (int(cx) + 2, int(cy) + 5), (int(cx) - 2, int(cy) + 6), (int(cx) + 2, int(cy) + 6), (int(cx), int(cy) + 5)], rgb('#c8323c'))
    else:
        c.fill(c.rect(ix0, iy0, ix1, iy1), rgb('#f3d9c9'))
        pink = Ramp(['#9a3a5e', '#c9577f', '#ea86a4', '#ffc0d0'], '#5a1c36')
        b = c.ellipse(cx - 1, cy, 5.6, 5.6)
        c.ball(b, cx - 1, cy, 5.6, 5.6, pink)
        for k in range(-4, 5, 2):
            c.pxs([(int(cx) - 1 + k, int(cy) - 4 + abs(k) // 2), (int(cx) + k, int(cy) + abs(k) // 2 - 1)], pink[0])
        c.pxs([(int(cx) + 5, int(cy) + 4), (int(cx) + 6, int(cy) + 5), (int(cx) + 7, int(cy) + 5), (int(cx) + 8, int(cy) + 4), (int(cx) + 9, int(cy) + 5)], pink[1])
    # akasztó
    c.px((w + 2) // 2, 1, rgb('#5a4a3a')); c.px((w + 2) // 2 - 1, 2, rgb('#5a4a3a')); c.px((w + 2) // 2 + 1, 2, rgb('#5a4a3a'))
    return c


def shelf():
    """Fali polc cserepes macskamentával, könyvekkel és konzervvel."""
    w, h = 56, 34
    c = Canvas(w, h)
    green = Ramp(['#2c5a2a', '#3f8038', '#62a84c', '#9bd46e'], '#1a3519')
    pot = Ramp(['#8a3f22', '#b85c30', '#dc8046', '#f4aa72'], '#4a1f0f')
    by = 24
    # növény
    for (lx, ly, r, a) in ((12, 9, 4.6, 0.3), (17, 7, 4.2, -0.4), (9, 13, 3.6, 0.8), (20, 12, 3.6, -0.9), (14.5, 5, 3.4, 0.0)):
        leaf = c.ellipse(lx, ly, r, r * 0.62, a)
        c.ball(leaf, lx, ly, r, r * 0.62, green, ang=a)
    c.fill(c.rect(14, 10, 15, 17), green[0])
    p = c.poly([(9, 16), (20.5, 16), (18.5, by), (11, by)])
    c.ball(p, 14.5, 20, 7, 6, pot)
    c.fill(c.rect(8, 15, 21, 17), pot[2]); c.fill(c.rect(8, 15, 21, 16), pot[3])
    # könyvek
    bx = 27
    for (bw, bh, colr) in ((4, 14, ['#234a8a', '#3672c4', '#62a3ea']), (3, 12, ['#8e1f2a', '#c8323c', '#ee5a5f']), (5, 15, ['#6b5a1e', '#a88e2e', '#d8bd4c']), (3, 11, ['#2c5a2a', '#3f8038', '#62a84c'])):
        c.fill(c.rect(bx, by - bh, bx + bw, by), rgb(colr[1]))
        c.fill(c.rect(bx, by - bh, bx + 1, by), rgb(colr[2]))
        c.fill(c.rect(bx + bw - 1, by - bh, bx + bw, by), rgb(colr[0]))
        c.fill(c.rect(bx + 1, by - bh + 2, bx + bw - 1, by - bh + 3), rgb('#f4ecd8'))
        bx += bw
    # halkonzerv
    can = Ramp(['#6f7684', '#99a1b0', '#c3cad6', '#eef2f7'], '#353a45')
    cm = c.rect(45, by - 7, 53, by)
    c.tube(cm, 49, by - 7, 49, by, 4.2, can)
    c.fill(c.rect(45, by - 5, 53, by - 2), rgb('#3672c4'))
    c.pxs([(47, by - 4), (48, by - 4), (49, by - 4), (50, by - 3), (50, by - 5), (48, by - 3)], rgb('#f4ecd8'))
    c.outline()
    # polclap + konzolok
    c.fill(c.rect(1, by, w - 1, by + 5), WOOD.line)
    c.fill(c.rect(2, by + 1, w - 2, by + 4), WOOD[2])
    c.fill(c.rect(2, by + 1, w - 2, by + 2), WOOD[3])
    c.fill(c.rect(2, by + 3, w - 2, by + 4), WOOD[1])
    for bxk in (8, w - 11):
        tri = c.poly([(bxk, by + 5), (bxk + 3, by + 5), (bxk + 3, by + 10), (bxk, by + 7)])
        c.fill(tri, WOOD[1])
        c.fill(c.rect(bxk - 1, by + 5, bxk, by + 8), WOOD.line)
        c.fill(c.rect(bxk + 3, by + 5, bxk + 4, by + 10), WOOD.line)
    return c


def radiator():
    w, h = 50, 30
    c = Canvas(w, h)
    met = Ramp(['#9a9c9e', '#c9cbcc', '#eceeee', '#ffffff'], '#55585c')
    for i in range(8):
        x = 2 + i * 6
        m = c.rect(x, 3, x + 5, h - 4)
        c.tube(m, x + 2.5, 3, x + 2.5, h, 2.6, met)
        c.fill(c.rect(x, 3, x + 5, 4), met[3]); c.fill(c.rect(x, h - 5, x + 5, h - 4), met[0])
    c.fill(c.rect(1, 6, w - 1, 8), met[1]); c.fill(c.rect(1, h - 9, w - 1, h - 7), met[1])
    c.outline()
    # lábak, szelep
    c.fill(c.rect(5, h - 4, 7, h), met.line); c.fill(c.rect(w - 7, h - 4, w - 5, h), met.line)
    c.fill(c.rect(0, 9, 2, 12), rgb('#c8323c'))
    return c


def trim_tile():
    """Emeletelválasztó párkány (csempézhető), alatta árnyék."""
    c = Canvas(TILE, 14)
    c.fill(c.rect(0, 0, TILE, 10), WOOD.line)
    c.fill(c.rect(0, 1, TILE, 9), WOOD[2])
    c.fill(c.rect(0, 1, TILE, 2), WOOD[3])
    c.fill(c.rect(0, 4, TILE, 5), WOOD[1])
    c.fill(c.rect(0, 5, TILE, 6), WOOD[3])
    c.fill(c.rect(0, 7, TILE, 9), WOOD[1])
    for x in (5, 21):
        c.px(x, 3, WOOD[1]); c.px(x + 7, 6, WOOD[0])
    c.a[10:12, :] = (60, 40, 20, 70)
    c.a[12:14, :] = (60, 40, 20, 34)
    return c


def baseboard_tile():
    c = Canvas(TILE, 12)
    c.fill(c.rect(0, 0, TILE, 12), FRAME.line)
    c.fill(c.rect(0, 1, TILE, 12), FRAME[2])
    c.fill(c.rect(0, 1, TILE, 2), FRAME[3])
    c.fill(c.rect(0, 3, TILE, 4), FRAME[1])
    c.fill(c.rect(0, 9, TILE, 12), FRAME[1])
    c.fill(c.rect(0, 11, TILE, 12), FRAME[0])
    return c


def sign_plate():
    """Zománcozott kék emelettábla (a szöveget a játék írja rá)."""
    w, h = 96, 16
    c = Canvas(w, h)
    blue = Ramp(['#16335e', '#1f4a8a', '#2b62b3', '#4a86d8'], '#0d1f3a')
    c.fill(c.rect(0, 0, w, h), blue.line)
    c.fill(c.rect(1, 1, w - 1, h - 1), rgb('#f4f1e6'))
    c.fill(c.rect(2, 2, w - 2, h - 2), blue[2])
    c.fill(c.rect(2, 2, w - 2, 3), blue[3])
    c.fill(c.rect(2, h - 3, w - 2, h - 2), blue[1])
    for (x, y) in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        c.a[y, x] = (0, 0, 0, 0)
    for (x, y) in ((4, h // 2), (w - 5, h // 2)):
        c.px(x, y, rgb('#c9cbcc')); c.px(x, y - 1, rgb('#f4f1e6'))
    return c


# ---------- kilátás az ablakból ----------
def skyline_tile():
    """Távoli panelházak párás kékben; vízszintesen csempézhető."""
    w, h = 192, 120
    c = Canvas(w, h)
    rnd = random.Random(42)
    far = ['#9cc3dc', '#8db6d2']
    near = ['#7fa4c4', '#6f95b8', '#5f86aa']
    lit = '#f6e7a8'
    # hátsó sor
    x = 0
    while x < w:
        bw = rnd.choice([18, 22, 26, 30])
        bh = rnd.randint(40, 78)
        c.fill(c.rect(x, h - bh, min(w, x + bw), h), rgb(far[0]))
        c.fill(c.rect(x + bw - 3, h - bh, min(w, x + bw), h), rgb(far[1]))
        for yy in range(h - bh + 4, h - 4, 6):
            for xx in range(x + 3, min(w, x + bw) - 4, 5):
                c.fill(c.rect(xx, yy, xx + 2, yy + 3), rgb(far[1]))
        x += bw + rnd.choice([0, 2, 6])
    # első sor: panelházak ablakrácsokkal
    x = -6
    while x < w:
        bw = rnd.choice([34, 40, 46])
        bh = rnd.randint(34, 64)
        x1 = min(w, x + bw)
        c.fill(c.rect(max(0, x), h - bh, x1, h), rgb(near[0]))
        c.fill(c.rect(max(0, x), h - bh, x1, h - bh + 2), rgb(near[1]))
        c.fill(c.rect(x1 - 4, h - bh, x1, h), rgb(near[1]))
        # panelhézagok és ablakok
        for yy in range(h - bh + 5, h - 3, 8):
            c.fill(c.rect(max(0, x), yy + 6, x1, yy + 7), rgb(near[1]))
            for xx in range(x + 3, x + bw - 6, 7):
                if xx < 0 or xx + 4 > w:
                    continue
                colr = lit if rnd.random() < 0.14 else near[2]
                c.fill(c.rect(xx, yy, xx + 4, yy + 4), rgb(colr))
                c.px(xx, yy, rgb(near[1]) if colr != lit else rgb('#fff6cf'))
        # antenna / víztartály
        if rnd.random() < 0.6 and x + 8 > 0 and x + 10 < w:
            c.fill(c.rect(x + 8, h - bh - 7, x + 9, h - bh), rgb(near[2]))
            c.fill(c.rect(x + 6, h - bh - 6, x + 11, h - bh - 5), rgb(near[2]))
        x += bw + rnd.choice([2, 4, 8])
    return c


def clouds():
    """Három felhő egy 72x24-es cellákból álló lapon."""
    cw, ch = 72, 24
    out = Image.new('RGBA', (cw * 3, ch), (0, 0, 0, 0))
    cl = Ramp(['#b9d7ea', '#d5e8f4', '#eef7fc', '#ffffff'], '#b9d7ea')
    specs = [
        [(18, 15, 12, 7), (32, 11, 13, 9), (48, 15, 14, 7), (36, 17, 22, 5)],
        [(22, 14, 10, 6), (36, 12, 11, 8), (30, 17, 18, 4)],
        [(14, 16, 10, 5), (28, 12, 12, 8), (44, 10, 13, 9), (58, 15, 10, 6), (36, 18, 28, 4)],
    ]
    for i, sp in enumerate(specs):
        c = Canvas(cw, ch)
        m = np.zeros((ch, cw), bool)
        for (x, y, rx, ry) in sp:
            m |= c.ellipse(x, y, rx, ry)
        m &= c.rect(0, 0, cw, 21)
        c.fill(m, cl[3])
        def below_free(k):
            sh = np.zeros_like(m)
            sh[:-k, :] = m[k:, :]
            return m & ~sh
        c.fill(below_free(4), cl[2])
        c.fill(below_free(2), cl[1])
        c.fill(below_free(1), cl[0])
        out.paste(c.image(), (i * cw, 0))
    return out


def sky_gradient():
    cols = ['#58a6e0', '#66b0e6', '#77bbea', '#8ac6ee', '#9fd1f1', '#b4dbf4', '#c9e6f7', '#dcf0fa']
    h = 8 * len(cols)
    c = Canvas(8, h)
    for i, col in enumerate(cols):
        c.fill(c.rect(0, i * 8, 8, i * 8 + 8), rgb(col))
        if i + 1 < len(cols):   # szórt átmenet a sávok között
            for x in range(0, 8, 2):
                c.px(x + (i % 2), i * 8 + 7, rgb(cols[i + 1]))
                c.px(x + 1 - (i % 2), i * 8 + 5, rgb(cols[i + 1])) if x % 4 == 0 else None
    return c
