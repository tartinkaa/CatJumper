"""Szobatémák: minden emelet más szoba, saját fallal, ablakkal, képekkel,
fali díszekkel és bútorokkal.

Egy téma képei az assets/themes/<id>/ mappába kerülnek:
  wall.png (32x32, csempézhető), baseboard.png (32x12), window.png (96x128),
  pic0..2.png, decor0..1.png (fali vagy mennyezeti dísz), furn0..1.png (padlón álló bútor).
A játék a scripts/zones.gd THEMES listája alapján tölti be őket.
"""
import math
import random
import numpy as np
from px import Canvas, Ramp, rgb, scaled
import env
from env import WOOD, FRAME, rgb_mix

GOLD = Ramp(['#7a5212', '#b07c1e', '#dba83a', '#f6d778'], '#3f2a08')
DARKWOOD = Ramp(['#2e1c12', '#4a2f1c', '#6b4528', '#8c6038'], '#1a0f08')
STEEL = Ramp(['#6f7684', '#99a1b0', '#c3cad6', '#eef2f7'], '#353a45')
WHITE = Ramp(['#b9bfc9', '#dfe3ea', '#f4f6f9', '#ffffff'], '#5b6270')
BLACK = Ramp(['#17131c', '#2a2530', '#3d3745', '#58506a'], '#0c0a10')
GINGER = Ramp(['#a8480f', '#d06a1c', '#f08c2e', '#ffb65c'], '#55250f')
CREAMFUR = Ramp(['#b3a096', '#dccdc0', '#f7efe6', '#ffffff'], '#6a5346')
GREYCAT = Ramp(['#5f6270', '#868a99', '#adb1bf', '#d3d6e0'], '#2f3040')
RED = Ramp(['#8e1f2a', '#c8323c', '#ee5a5f', '#ff9a94'], '#4d1018')
BLUE = Ramp(['#234a8a', '#3672c4', '#62a3ea', '#a9d4ff'], '#152a52')
GREEN = Ramp(['#2c5a2a', '#3f8038', '#62a84c', '#9bd46e'], '#1a3519')
PINK = Ramp(['#9a3a5e', '#c9577f', '#ea86a4', '#ffc0d0'], '#5a1c36')
MAGENTA = Ramp(['#7a1466', '#b0238f', '#e044b8', '#ff8fdc'], '#3d0a33')
PURPLE = Ramp(['#2b1c4d', '#432c78', '#6442a8', '#8f6ad8'], '#160c2e')
MINT = Ramp(['#5f9c88', '#8cc7b2', '#bfe8d8', '#e6fbf3'], '#356354')
YELLOW = Ramp(['#9a6a12', '#d49a1e', '#f6c93f', '#fff09a'], '#5a3a08')
INK = rgb('#2b1b1f')
PAPER = rgb('#f4ecd8')


# ---------------------------------------------------------------- segédek

def bevel(c, x0, y0, x1, y1, ramp, base=2):
    """Körvonalas, domború téglalap (bal-felső él világos, jobb-alsó sötét)."""
    c.fill(c.rect(x0, y0, x1, y1), ramp.line)
    c.fill(c.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1), ramp[base])
    c.fill(c.rect(x0 + 1, y0 + 1, x1 - 1, y0 + 2), ramp[base + 1])
    c.fill(c.rect(x0 + 1, y0 + 1, x0 + 2, y1 - 1), ramp[base + 1])
    c.fill(c.rect(x0 + 1, y1 - 2, x1 - 1, y1 - 1), ramp[base - 1])
    c.fill(c.rect(x1 - 2, y0 + 1, x1 - 1, y1 - 1), ramp[base - 1])


def framed(w, h, fr, thick=3, hanger=True):
    """Képkeret. Visszaadja a vásznat és a belső festmény téglalapját (x0, y0, x1, y1)."""
    c = Canvas(w + 2, h + 4)
    ox, oy = 1, 3
    bevel(c, ox, oy, ox + w, oy + h, fr)
    c.fill(c.rect(ox + thick, oy + thick, ox + w - thick, oy + h - thick), fr.line)
    if hanger:
        mx = (w + 2) // 2
        c.px(mx, 1, rgb('#5a4a3a')); c.px(mx - 1, 2, rgb('#5a4a3a')); c.px(mx + 1, 2, rgb('#5a4a3a'))
    return c, (ox + thick + 1, oy + thick + 1, ox + w - thick - 1, oy + h - thick - 1)


def ornate(c, w, h, fr):
    """Díszes aranykeret: sarokdíszek és pöttyök a keret közepén."""
    ox, oy = 1, 3
    for (x, y) in ((ox + 1, oy + 1), (ox + w - 3, oy + 1), (ox + 1, oy + h - 3), (ox + w - 3, oy + h - 3)):
        c.fill(c.rect(x, y, x + 2, y + 2), fr[3])
    for x in range(ox + 6, ox + w - 6, 4):
        c.px(x, oy + 2, fr[0]); c.px(x, oy + h - 3, fr[0])
    for y in range(oy + 6, oy + h - 6, 4):
        c.px(ox + 2, y, fr[0]); c.px(ox + w - 3, y, fr[0])


def cat_face(c, cx, cy, r, ramp, clip=None, eye=INK, nose=rgb('#f29aa8'), muzzle=None):
    """Szemből nézett cicafej fülekkel; a clip maszkon kívülre nem fest."""
    hd = c.ellipse(cx, cy, r, r * 0.86)
    ears = (c.poly([(cx - r * 1.0, cy - r * 0.2), (cx - r * 0.85, cy - r * 1.55), (cx - r * 0.1, cy - r * 0.7)])
            | c.poly([(cx + r * 1.0, cy - r * 0.2), (cx + r * 0.85, cy - r * 1.55), (cx + r * 0.1, cy - r * 0.7)]))
    m = hd | ears
    if clip is not None:
        m &= clip
    c.ball(m, cx, cy - r * 0.2, r * 1.3, r * 1.4, ramp)
    if muzzle is not None:
        mm = (c.ellipse(cx, cy + r * 0.38, r * 0.62, r * 0.5) | c.poly([(cx - r * 0.3, cy + r * 0.2), (cx, cy - r * 0.55), (cx + r * 0.3, cy + r * 0.2)])) & m
        c.fill(mm, muzzle[2])
    ex = max(1, int(round(r * 0.45)))
    c.px(int(cx) - ex, int(cy), eye); c.px(int(cx) + ex - (0 if cx % 1 else 1), int(cy), eye)
    if nose is not None:
        c.px(int(cx) - (0 if cx % 1 else 1) // 2, int(cy + r * 0.35), nose)
    return m


FONT = {
    'A': ['010', '101', '111', '101', '101'], 'B': ['110', '101', '110', '101', '110'],
    'C': ['111', '100', '100', '100', '111'], 'D': ['110', '101', '101', '101', '110'],
    'E': ['111', '100', '110', '100', '111'], 'I': ['1', '1', '1', '1', '1'],
    'J': ['001', '001', '001', '101', '111'], 'L': ['100', '100', '100', '100', '111'],
    'M': ['10001', '11011', '10101', '10001', '10001'], 'N': ['1001', '1101', '1011', '1001', '1001'],
    'O': ['111', '101', '101', '101', '111'], 'T': ['111', '010', '010', '010', '010'],
    'U': ['101', '101', '101', '101', '111'], '9': ['111', '101', '111', '001', '111'],
    '.': ['0', '0', '0', '0', '1'],
}
ACCENT = {'Ú': ('U', 'acute'), 'É': ('E', 'acute'), 'Ü': ('U', 'uml')}


def text_w(s, scale=1):
    n = 0
    for ch in s:
        n += 2 if ch == ' ' else len(FONT[ACCENT.get(ch, (ch,))[0]][0]) + 1
    return (n - 1) * scale


def text(c, x, y, s, color, scale=1):
    """Apró, 5 pixel magas betűk (az ékezet a betű fölé kerül)."""
    for ch in s:
        if ch == ' ':
            x += 2 * scale
            continue
        base, acc = ACCENT.get(ch, (ch, None))
        g = FONT[base]
        w = len(g[0])
        for j, row in enumerate(g):
            for i, v in enumerate(row):
                if v == '1':
                    c.fill(c.rect(x + i * scale, y + j * scale, x + (i + 1) * scale, y + (j + 1) * scale), color)
        if acc == 'acute':
            c.fill(c.rect(x + (w // 2) * scale, y - 2 * scale, x + (w // 2 + 1) * scale, y - scale), color)
            c.fill(c.rect(x + (w // 2 + 1) * scale, y - 3 * scale, x + (w // 2 + 2) * scale, y - 2 * scale), color)
        elif acc == 'uml':
            c.fill(c.rect(x, y - 2 * scale, x + scale, y - scale), color)
            c.fill(c.rect(x + (w - 1) * scale, y - 2 * scale, x + w * scale, y - scale), color)
        x += (w + 1) * scale
    return x


FISH = {
    13: (['1000000111000', '1100001111100', '1110011111110', '0111111111111', '1110011111110', '1100001111100', '1000000111000'], (10, 2)),
    9: (['100001110', '110011111', '011111111', '110011111', '100001110'], (6, 1)),
    6: (['101110', '011111', '101110'], None),
    4: (['1010', '0111', '1010'], None),
}


def fish(c, x, y, n, color, eye=None):
    """Kis hal oldalnézetből (jobbra néz); x a bal széle, y a középső sora.
    Négy méret van: 13, 9, 6 és 4 pixel hosszú; n-hez a legnagyobb beleférő jár."""
    size = max(k for k in FISH if k <= max(4, n))
    rows, eye_at = FISH[size]
    top = int(y) - len(rows) // 2
    for j, row in enumerate(rows):
        for i, v in enumerate(row):
            if v == '1':
                c.px(int(x) + i, top + j, color)
    if eye is not None and eye_at is not None:
        c.px(int(x) + eye_at[0], top + eye_at[1], eye)


def heart(c, x, y, color, hi=None):
    """7x6-os szívecske, bal felső sarka (x, y)."""
    rows = ['0110110', '1111111', '1111111', '0111110', '0011100', '0001000']
    for j, row in enumerate(rows):
        for i, v in enumerate(row):
            if v == '1':
                c.px(x + i, y + j, color)
    if hi is not None:
        c.px(x + 1, y + 1, hi)


def baseboard(ramp, stripe=None):
    c = Canvas(32, 12)
    c.fill(c.rect(0, 0, 32, 12), ramp.line)
    c.fill(c.rect(0, 1, 32, 12), ramp[2])
    c.fill(c.rect(0, 1, 32, 2), ramp[3])
    c.fill(c.rect(0, 3, 32, 4), ramp[1])
    c.fill(c.rect(0, 9, 32, 12), ramp[1])
    c.fill(c.rect(0, 11, 32, 12), ramp[0])
    if stripe is not None:
        c.fill(c.rect(0, 5, 32, 7), rgb(stripe))
    return c


def glow(c, mask, color, alpha=90):
    """Halvány fényudvar egy maszk körül (csak üres pixelekre)."""
    g = np.zeros_like(mask)
    for dx, dy in ((0, 1), (1, 0), (0, -1), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1), (0, 2), (2, 0), (0, -2), (-2, 0)):
        sh = np.roll(np.roll(mask, dy, axis=0), dx, axis=1)
        g |= sh
    g &= ~mask & (c.a[:, :, 3] == 0)
    col = rgb(color) if isinstance(color, str) else color
    c.a[g] = (col[0], col[1], col[2], alpha)


# ================================================================ 1. Nagyi nappalija

def cuckoo_clock():
    """Kakukkos óra, amelyből kakukk helyett egér néz ki."""
    c = Canvas(30, 50)
    bevel(c, 6, 13, 24, 33, WOOD)
    roof = c.poly([(15, 1), (28, 14), (2, 14)])
    c.fill(roof, DARKWOOD[2])
    c.fill(c.edge_of(roof, ((0, -1), (-1, 0))), DARKWOOD[3])
    c.fill(c.rect(3, 13, 27, 14), DARKWOOD[1])
    # ajtócska az egérrel
    c.fill(c.rect(12, 8, 18, 13), BLACK[0])
    c.fill(c.ellipse(15, 11.2, 2.4, 1.9), GREYCAT[2])
    c.px(13, 9, GREYCAT[3]); c.px(16, 9, GREYCAT[3])
    c.px(14, 11, INK); c.px(15, 12, rgb('#f29aa8'))
    # számlap
    c.fill(c.ellipse(15, 23, 6.6, 6.6), WOOD.line)
    c.fill(c.ellipse(15, 23, 5.6, 5.6), PAPER)
    for (x, y) in ((14, 18), (14, 27), (10, 22), (19, 22)):
        c.px(x, y, DARKWOOD[1])
    c.pxs([(14, 22), (14, 21), (14, 20), (15, 23), (16, 24), (17, 24)], INK)
    c.outline()
    # láncok, fenyőtoboz-súlyok, inga
    for y in range(34, 41):
        c.px(10, y, DARKWOOD[1] if y % 2 else GOLD[1])
    for y in range(34, 44):
        c.px(19, y, DARKWOOD[1] if y % 2 else GOLD[1])
    for (x, y) in ((10, 41), (19, 44)):
        c.fill(c.rect(x - 1, y, x + 2, y + 5), DARKWOOD[2])
        c.fill(c.rect(x - 1, y, x, y + 5), DARKWOOD[3])
        c.px(x, y + 5, DARKWOOD[0])
    for y in range(34, 38):
        c.px(15, y, GOLD[1])
    c.fill(c.ellipse(15.5, 39.5, 2.4, 2.4), GOLD[2]); c.px(14, 38, GOLD[3])
    return c


def armchair():
    """Virágos fotel horgolt terítővel és gombolyaggal."""
    c = Canvas(50, 46)
    fab = Ramp(['#7d4a5a', '#a86a78', '#cf929a', '#efc0c0'], '#4a2732')
    back = c.ellipse(25, 13, 15, 10) | c.rect(10, 13, 40, 32)
    c.ball(back, 25, 16, 22, 24, fab)
    rnd = random.Random(7)
    for _ in range(16):
        x, y = rnd.randint(13, 36), rnd.randint(8, 26)
        if c.at(back, x, y):
            c.px(x, y, RED[2]); c.px(x + 1, y, RED[1]); c.px(x, y + 1, GREEN[2])
    # horgolt terítő a háttámlán
    lace = c.poly([(16, 3), (34, 3), (25, 15)]) & back
    c.fill(lace, rgb('#fbf7ee'))
    for (x, y) in ((22, 6), (27, 6), (25, 9), (24, 12), (19, 5), (30, 5)):
        if c.at(lace, x, y):
            c.px(x, y, fab[2])
    # ülés és karfák
    c.fill(c.rect(11, 27, 39, 31), fab[3])
    c.fill(c.rect(11, 31, 39, 34), fab[2])
    for (x0, x1) in ((3, 13), (37, 47)):
        arm = c.ellipse((x0 + x1) / 2, 23, 5, 4) | c.rect(x0, 23, x1, 40)
        c.tube(arm, (x0 + x1) / 2, 18, (x0 + x1) / 2, 42, 5.2, fab)
    c.fill(c.rect(13, 34, 37, 40), fab[1])
    c.fill(c.rect(13, 39, 37, 40), fab[0])
    for x in range(14, 37, 3):
        c.px(x, 40, rgb('#fbf7ee')); c.px(x, 41, rgb('#e6dcc8'))
    # gombolyag kötőtűkkel
    b = c.ellipse(27, 24.5, 4, 4)
    c.ball(b, 27, 24.5, 4, 4, BLUE)
    c.pxs([(25, 23), (26, 24), (27, 25), (28, 26), (28, 22), (29, 23)], BLUE[0])
    c.pxs([(22, 18), (23, 19), (24, 20), (32, 18), (31, 19), (30, 20)], STEEL[3])
    # lábak
    c.fill(c.rect(6, 40, 10, 45), WOOD[1]); c.fill(c.rect(40, 40, 44, 45), WOOD[1])
    c.outline()
    return c


# ================================================================ 2. Halas konyha

def tile_grid(base, hi, shade, grout, n=4, t=16):
    """n x n darab t pixeles csempe domború élekkel."""
    c = Canvas(n * t, n * t)
    for ty in range(0, n * t, t):
        for tx in range(0, n * t, t):
            c.fill(c.rect(tx, ty, tx + t, ty + t), rgb(base))
            c.fill(c.rect(tx, ty, tx + t - 1, ty + 1), rgb(hi)); c.fill(c.rect(tx, ty, tx + 1, ty + t - 1), rgb(hi))
            c.fill(c.rect(tx, ty + t - 2, tx + t - 1, ty + t - 1), rgb(shade)); c.fill(c.rect(tx + t - 2, ty, tx + t - 1, ty + t - 1), rgb(shade))
            c.fill(c.rect(tx, ty + t - 1, tx + t, ty + t), rgb(grout)); c.fill(c.rect(tx + t - 1, ty, tx + t, ty + t), rgb(grout))
    return c


def konyha_wall():
    """Fehér csempe, néhol kék halas, hullámos és sima kék csempével (64x64)."""
    c = tile_grid('#eaf1f4', '#ffffff', '#d9e5ea', '#b9cbd6')
    fish(c, 3, 7, 9, rgb('#5b93c7'), eye=rgb('#ffffff'))
    fish(c, 35, 39, 9, rgb('#5b93c7'), eye=rgb('#ffffff'))
    for (ox, oy) in ((32, 0), (16, 48)):
        for k, (x, y) in enumerate(((3, 7), (4, 6), (5, 7), (6, 8), (7, 7), (8, 6), (9, 7), (10, 8), (11, 7))):
            c.px(ox + x, oy + y, rgb('#8fb9dc'))
    for (tx, ty) in ((48, 16), (0, 32)):
        c.fill(c.rect(tx + 1, ty + 1, tx + 14, ty + 14), rgb('#a9cdea'))
        c.fill(c.rect(tx + 1, ty + 1, tx + 14, ty + 2), rgb('#cfe5f6'))
    return c


def konyha_window():
    c, (x0, x1, y0, y1) = env.window_base(konyha_wall(), '#c9d8e0', WHITE, knob='#6f7684')
    env.curtain_rod(c, (x0, x1, y0, y1), STEEL)
    red, white, mid = rgb('#d8454d'), rgb('#fbf7f2'), rgb('#eb9a9c')

    def gingham(xa, xb, ya, yb, wavy=True):
        for x in range(xa, xb):
            end = yb + (1 if wavy and (x // 2) % 2 else 0)
            for y in range(ya, end):
                a, b = (x // 3) % 2, (y // 3) % 2
                col = red if a and b else (white if not a and not b else mid)
                # redők: minden hetedik oszlop sötétebb
                if (x - xa) % 7 == 6:
                    col = rgb_mix(col, (120, 40, 50, 255), 0.25)
                c.px(x, y, col)
            c.px(x, end, rgb('#8a2f3a'))
    gingham(x0 - 10, x1 + 10, y0 - 7, y0 + 7)                    # felső fodor
    c.fill(c.rect(x0 - 2, y0 + 38, x1 + 2, y0 + 40), STEEL[1])   # vitrázsrúd
    gingham(x0 - 2, x1 + 2, y0 + 40, y1 + 1, wavy=False)         # alsó kisfüggöny
    return c


def pic_tuna_cans():
    """Pop-art: négy tonhalkonzerv négy színben."""
    c, (x0, y0, x1, y1) = framed(34, 34, WHITE)
    bgs = ['#ff7fb0', '#ffd23f', '#52d6e8', '#8de36a']
    labels = [BLUE, RED, MAGENTA, PURPLE]
    hw, hh = (x1 - x0) // 2, (y1 - y0) // 2
    for k in range(4):
        px0, py0 = x0 + (k % 2) * hw, y0 + (k // 2) * hh
        c.fill(c.rect(px0, py0, px0 + hw, py0 + hh), rgb(bgs[k]))
        cx0, cy0 = px0 + 3, py0 + 3
        can = c.rect(cx0, cy0, cx0 + 7, cy0 + 8)
        c.tube(can, cx0 + 3.5, cy0, cx0 + 3.5, cy0 + 8, 3.8, STEEL)
        c.fill(c.rect(cx0, cy0 + 2, cx0 + 7, cy0 + 6), labels[k][2])
        c.fill(c.rect(cx0, cy0 + 2, cx0 + 1, cy0 + 6), labels[k][3])
        fish(c, cx0 + 1, cy0 + 4, 4, PAPER)
        c.fill(c.rect(cx0, cy0, cx0 + 7, cy0 + 1), STEEL[3])
        c.fill(c.rect(cx0, cy0 + 8, cx0 + 7, cy0 + 9), INK)
    return c


def pic_still_life():
    """Csendélet: hal a tányéron citrommal."""
    c, (x0, y0, x1, y1) = framed(38, 28, GOLD)
    c.fill(c.rect(x0, y0, x1, y1), rgb('#3a2a22'))
    c.fill(c.rect(x0, y0, x1, y0 + 5), rgb('#4a362b'))
    c.fill(c.rect(x0, y1 - 6, x1, y1), rgb('#7a4f2a'))
    c.fill(c.rect(x0, y1 - 6, x1, y1 - 5), rgb('#a87644'))
    cx, cy = (x0 + x1) / 2, y1 - 7
    clip = c.rect(x0, y0, x1, y1)
    c.fill(c.ellipse(cx, cy + 1, 12, 3.2) & clip, rgb('#c9cdd6'))
    c.fill(c.ellipse(cx, cy, 12, 3) & clip, rgb('#f4f6f9'))
    c.fill(c.ellipse(cx, cy, 8, 1.6) & clip, rgb('#dfe3ea'))
    body = c.ellipse(cx + 1, cy - 2.5, 7, 2.6) & clip
    c.ball(body, cx + 1, cy - 2.5, 7, 2.6, Ramp(['#3f6f8f', '#5d93b3', '#8fbdd6', '#d0e8f4'], '#1f3a4d'))
    c.fill(c.poly([(cx - 9, cy - 5.5), (cx - 5, cy - 2.5), (cx - 9, cy + 0.5)]) & clip, rgb('#5d93b3'))
    c.px(int(cx) + 6, int(cy) - 3, INK)
    lem = c.ellipse(cx + 9, cy - 1, 2.6, 2.6) & clip
    c.fill(lem, YELLOW[2]); c.px(int(cx) + 9, int(cy) - 2, YELLOW[3]); c.px(int(cx) + 8, int(cy) - 1, YELLOW[3])
    # gyertya
    c.fill(c.rect(x0 + 3, y1 - 14, x0 + 5, y1 - 6), PAPER)
    c.px(x0 + 3, y1 - 16, YELLOW[2]); c.px(x0 + 4, y1 - 15, rgb('#ff8a3c')); c.px(x0 + 3, y1 - 15, YELLOW[3])
    return c


def pic_menu_board():
    """Krétás tábla: a mai menü hal, egér és jutifali."""
    c, (x0, y0, x1, y1) = framed(30, 40, WOOD, thick=2)
    c.fill(c.rect(x0, y0, x1, y1), rgb('#22382f'))
    c.fill(c.rect(x0, y0, x1, y0 + 1), rgb('#2c473c'))
    chalk = rgb('#f2f0e6')
    tw = text_w('MENÜ')
    text(c, (x0 + x1 - tw) // 2 + 1, y0 + 5, 'MENÜ', chalk)
    c.fill(c.rect(x0 + 3, y0 + 12, x1 - 3, y0 + 13), rgb('#9ab5a6'))
    yy = y0 + 17
    fish(c, x0 + 1, yy, 9, rgb('#8fd0f0'), eye=INK)
    # egér
    c.fill(c.ellipse(x0 + 6, yy + 7.5, 3.5, 2), rgb('#c9cbd6'))
    c.px(x0 + 8, yy + 5, rgb('#f5aebb')); c.pxs([(x0 + 1, yy + 8), (x0 + 0, yy + 7)], rgb('#f5aebb'))
    # jutifali
    c.fill(c.rect(x0 + 3, yy + 13, x0 + 9, yy + 16), rgb('#e3a443'))
    c.px(x0 + 2, yy + 14, rgb('#e3a443')); c.px(x0 + 9, yy + 14, rgb('#e3a443'))
    for k in range(3):
        y = yy + k * 7
        for x in range(x0 + 12, x1 - 6, 2):
            c.px(x, y + 1, rgb('#6f8a7c'))
        c.fill(c.rect(x1 - 5, y - 1, x1 - 2, y), chalk); c.fill(c.rect(x1 - 5, y + 1, x1 - 3, y + 2), chalk)
    return c


def jar_shelf():
    """Polc befőttesüvegekkel: halacska, jutifali, egérfarok."""
    w, h = 56, 32
    c = Canvas(w, h)
    by = 22
    glass = rgb('#cfe9f2')
    for i, (lid, kind) in enumerate(((RED, 'fish'), (GREEN, 'treat'), (YELLOW, 'tail'))):
        x = 6 + i * 16
        c.fill(c.rect(x, by - 15, x + 12, by), glass)
        c.fill(c.rect(x, by - 15, x + 2, by), rgb('#eefaff'))
        c.fill(c.rect(x + 10, by - 15, x + 12, by), rgb('#a9cfdc'))
        c.fill(c.rect(x - 1, by - 18, x + 13, by - 15), lid[2])
        c.fill(c.rect(x - 1, by - 18, x + 13, by - 17), lid[3])
        if kind == 'fish':
            c.fill(c.rect(x + 2, by - 11, x + 10, by), rgb('#b6e0c9'))
            fish(c, x + 3, by - 7, 6, rgb('#f08c2e'))
            fish(c, x + 5, by - 3, 4, rgb('#e8545a'))
        elif kind == 'treat':
            rnd = random.Random(3)
            for yy in range(by - 10, by, 2):
                for xx in range(x + 2, x + 10, 2):
                    c.px(xx + rnd.randint(0, 1), yy + rnd.randint(0, 1), rgb('#bf7a2c') if rnd.random() < 0.6 else rgb('#e3a443'))
        else:
            c.fill(c.rect(x + 2, by - 9, x + 10, by), rgb('#f2d9df'))
            for (px_, py_) in ((3, 8), (4, 7), (5, 6), (6, 6), (7, 5), (8, 4), (5, 2), (6, 3), (7, 2), (4, 3)):
                c.px(x + px_, by - py_, rgb('#e0879b'))
        c.fill(c.rect(x + 3, by - 13, x + 9, by - 11), PAPER)
    c.outline()
    c.fill(c.rect(1, by, w - 1, by + 5), WOOD.line)
    c.fill(c.rect(2, by + 1, w - 2, by + 4), WOOD[2])
    c.fill(c.rect(2, by + 1, w - 2, by + 2), WOOD[3])
    c.fill(c.rect(2, by + 3, w - 2, by + 4), WOOD[1])
    for bx in (8, w - 11):
        c.fill(c.poly([(bx, by + 5), (bx + 3, by + 5), (bx + 3, by + 10), (bx, by + 7)]), WOOD[1])
        c.fill(c.rect(bx - 1, by + 5, bx, by + 8), WOOD.line); c.fill(c.rect(bx + 3, by + 5, bx + 4, by + 10), WOOD.line)
    return c


def utensil_rack():
    """Akasztós sín: fakanál, merőkanál, hal alakú lapát és serpenyő."""
    c = Canvas(54, 38)
    # fakanál (a néni fegyvere)
    c.fill(c.rect(8, 6, 10, 24), WOOD[2]); c.fill(c.rect(8, 6, 9, 24), WOOD[3])
    sp = c.ellipse(9, 28, 3.6, 5)
    c.ball(sp, 9, 28, 3.6, 5, WOOD)
    # merőkanál
    c.fill(c.rect(19, 6, 21, 24), STEEL[2]); c.fill(c.rect(19, 6, 20, 24), STEEL[3])
    lad = c.ellipse(20, 27, 4.5, 4.2) & c.rect(14, 26, 26, 34)
    c.ball(lad, 20, 25, 5, 6, STEEL)
    # hal alakú lapát
    c.fill(c.rect(30, 6, 32, 18), BLACK[2])
    spat = c.ellipse(31, 25, 4, 6.5)
    c.fill(spat, STEEL[2])
    c.fill(c.poly([(27, 33), (31, 29), (35, 33)]), STEEL[2])
    for (x, y) in ((30, 22), (32, 22), (30, 25), (32, 25), (30, 28), (32, 28)):
        c.px(x, y, STEEL[0])
    c.px(30, 20, INK)
    # serpenyő
    c.fill(c.rect(43, 6, 45, 18), BLACK[2])
    pan = c.ellipse(44, 25, 7, 7)
    c.ball(pan, 44, 25, 7, 7, BLACK)
    c.fill(c.ellipse(44, 25, 4.5, 4.5), BLACK[0])
    c.outline()
    # sín és kampók
    c.fill(c.rect(1, 2, 53, 6), STEEL.line)
    c.fill(c.rect(2, 3, 52, 5), STEEL[2]); c.fill(c.rect(2, 3, 52, 4), STEEL[3])
    for x in (8, 19, 30, 43):
        c.fill(c.rect(x, 5, x + 2, 8), STEEL[0])
    c.px(3, 4, STEEL[0]); c.px(50, 4, STEEL[0])
    return c


def fridge():
    """Hűtő mágnesekkel, a tetején fekete cica őrködik."""
    c = Canvas(44, 98)
    top = 16
    bevel(c, 3, top, 41, 94, WHITE)
    c.fill(c.rect(4, top + 26, 40, top + 28), WHITE.line)
    c.fill(c.rect(4, top + 28, 40, top + 29), WHITE[3])
    # fogantyúk
    for (ya, yb) in ((top + 8, top + 22), (top + 34, top + 56)):
        c.fill(c.rect(7, ya, 10, yb), STEEL.line); c.fill(c.rect(8, ya + 1, 9, yb - 1), STEEL[3])
    # mágnesek és cetlik
    fish(c, 16, top + 9, 9, rgb('#f08c2e'), eye=INK)
    heart(c, 29, top + 6, RED[2], RED[3])
    c.fill(c.rect(27, top + 15, 37, top + 24), rgb('#fff09a')); c.fill(c.rect(27, top + 15, 37, top + 16), RED[2])
    for y in (top + 18, top + 20, top + 22):
        c.fill(c.rect(29, y, 35, y + 1), rgb('#b9a04a'))
    # gyerekrajz: cica
    c.fill(c.rect(15, top + 36, 31, top + 54), PAPER)
    cat_face(c, 23, top + 46, 4.5, GINGER, muzzle=CREAMFUR)
    c.px(23, top + 37, BLUE[2]); c.px(16, top + 37, GREEN[2]); c.px(29, top + 37, GREEN[2])
    c.fill(c.rect(16, top + 52, 30, top + 53), GREEN[2])
    c.px(32, top + 40, BLUE[2]); c.px(33, top + 40, BLUE[2]); c.px(33, top + 41, BLUE[1])
    # lábak
    c.fill(c.rect(5, 94, 9, 97), BLACK[1]); c.fill(c.rect(35, 94, 39, 97), BLACK[1])
    # cica a tetején (kenyér-póz), lelógó farokkal
    loaf = c.ellipse(23, 11, 11, 5.5) & c.rect(0, 0, 44, top)
    c.ball(loaf, 23, 11, 11, 6, BLACK)
    cat_face(c, 13, 8, 4.6, BLACK, eye=rgb('#c8f25a'), nose=rgb('#f29aa8'))
    tail = c.curve([(33, 12), (37, 14), (38, 20), (36, 25)], 1.4)
    c.fill(tail, BLACK[1])
    c.outline()
    return c


def stove():
    """Tűzhely, a fazékból halfarok lóg ki."""
    c = Canvas(46, 60)
    top = 22
    bevel(c, 2, top, 44, 58, WHITE)
    c.fill(c.rect(2, top, 44, top + 3), BLACK[1])
    c.fill(c.rect(3, top + 1, 43, top + 2), BLACK[3])
    for x in (8, 16, 24, 32):
        c.fill(c.ellipse(x + 1, top + 8, 2, 2), BLACK[2]); c.px(x, top + 7, WHITE[3])
    c.fill(c.rect(37, top + 6, 41, top + 10), rgb('#2d6b3a')); c.px(38, top + 7, rgb('#8de36a'))
    bevel(c, 7, top + 13, 39, top + 32, BLACK)
    c.fill(c.rect(9, top + 15, 37, top + 30), rgb('#2a1a14'))
    c.fill(c.rect(11, top + 24, 35, top + 26), rgb('#ff8a3c')); c.fill(c.rect(13, top + 25, 33, top + 26), YELLOW[3])
    c.fill(c.rect(9, top + 11, 37, top + 13), STEEL[2]); c.fill(c.rect(9, top + 11, 37, top + 12), STEEL[3])
    # fazék
    pot = c.rect(12, top - 13, 32, top)
    c.tube(pot, 22, top - 13, 22, top, 10.5, STEEL)
    c.fill(c.rect(11, top - 14, 33, top - 12), STEEL[3])
    c.fill(c.rect(8, top - 10, 12, top - 8), STEEL[1]); c.fill(c.rect(32, top - 10, 36, top - 8), STEEL[1])
    # halfarok és halfej
    c.fill(c.poly([(24, top - 14), (27, top - 21), (31, top - 19), (28, top - 14)]), rgb('#5d93b3'))
    c.fill(c.poly([(27, top - 21), (31, top - 23), (31, top - 19)]), rgb('#8fbdd6'))
    c.fill(c.ellipse(16.5, top - 15, 3, 2.6), rgb('#8fbdd6')); c.px(16, top - 16, INK)
    c.outline()
    # gőz
    for (x, y) in ((20, 6), (21, 5), (21, 4), (20, 3), (20, 2), (13, 3), (14, 2), (14, 1), (34, 4), (35, 3), (35, 2)):
        c.px(x, y, (255, 255, 255, 150))
    return c


# ================================================================ 3. Macskadiszkó

def disco_wall():
    """Sötétlila, átlós csíkos fal apró csillagokkal (64x64)."""
    c = Canvas(64, 64)
    c.fill(c.rect(0, 0, 64, 64), rgb('#2b1c4d'))
    for y in range(64):
        for x in range(64):
            if (x + y) % 16 < 5:
                c.px(x, y, rgb('#31205a'))
    for (x, y, col) in ((4, 5, '#ff8fdc'), (52, 12, '#7fe7ff'), (12, 40, '#fff09a'), (27, 27, '#8f6ad8'), (40, 55, '#ff8fdc'),
                        (9, 20, '#8f6ad8'), (58, 36, '#8f6ad8'), (30, 8, '#8f6ad8'), (22, 58, '#7fe7ff'), (45, 30, '#fff09a')):
        c.px(x, y, rgb(col))
    for (sx, sy, col) in ((18, 22, '#7fe7ff'), (48, 47, '#ff8fdc')):
        for (dx, dy) in ((0, 1), (-1, 0), (1, 0), (0, -1)):
            c.px(sx + dx, sy + dy, rgb(col))
        c.px(sx, sy, rgb('#ffffff'))
    return c


def disco_window():
    c, geom = env.window_base(disco_wall(), '#1e1338', GOLD, knob='#fff09a')
    env.drapes(c, geom, MAGENTA, GOLD, ring='#fff09a', ring_d='#b07c1e')
    return c


def pic_dj():
    """Plakát: DJ Cini fejhallgatóban és napszemüvegben."""
    c, (x0, y0, x1, y1) = framed(32, 42, BLACK, thick=2)
    clip = c.rect(x0, y0, x1, y1)
    cx = (x0 + x1) / 2
    for y in range(y0, y1):
        t = (y - y0) / (y1 - y0)
        c.fill(c.rect(x0, y, x1, y + 1), rgb_mix(rgb('#ff4fa3'), rgb('#3a1c7a'), t))
    for k in range(-5, 6):
        ray = c.poly([(cx, y0 + 16), (cx + k * 8 - 2, y0 - 2), (cx + k * 8 + 2, y0 - 2)]) & clip
        if k % 2 == 0:
            c.fill(ray, rgb('#ffd23f'))
    cy = y0 + 17
    cat_face(c, cx, cy, 8.5, GINGER, clip=clip, muzzle=CREAMFUR)
    # napszemüveg
    c.fill(c.rect(int(cx) - 7, cy - 2, int(cx) + 7, cy + 2), INK)
    c.fill(c.rect(int(cx) - 1, cy - 2, int(cx) + 1, cy + 1), GINGER[2])
    c.fill(c.rect(int(cx) - 1, cy - 2, int(cx) + 1, cy - 1), INK)
    c.px(int(cx) - 5, cy - 1, rgb('#7fe7ff')); c.px(int(cx) + 3, cy - 1, rgb('#7fe7ff'))
    # fejhallgató
    band = (c.ellipse(cx, cy - 2, 11, 12) & ~c.ellipse(cx, cy - 1, 9.5, 10.5)) & c.rect(x0, y0, x1, cy - 2) & clip
    c.fill(band, rgb('#35d0ff'))
    for sx in (-1, 1):
        cup = c.ellipse(cx + sx * 10, cy + 1, 2.6, 4.2) & clip
        c.ball(cup, cx + sx * 10, cy + 1, 2.6, 4.2, BLUE)
    tw = text_w('DJ CINI')
    text(c, int(cx - tw / 2) + 1, y1 - 8, 'DJ CINI', rgb('#fff09a'))
    return c


def pic_gold_record():
    """Aranylemez a falon, kis emléktáblával."""
    c, (x0, y0, x1, y1) = framed(34, 40, BLACK, thick=2)
    c.fill(c.rect(x0, y0, x1, y1), rgb('#1b1430'))
    cx, cy = (x0 + x1) / 2, y0 + 14
    disc = c.ellipse(cx, cy, 12, 12)
    c.ball(disc, cx, cy, 13, 13, GOLD, thr=(0.25, 0.5, 0.9))
    for r in (10.5, 8.5, 6.5):
        ring = c.ellipse(cx, cy, r, r) & ~c.ellipse(cx, cy, r - 0.9, r - 0.9)
        c.fill(ring, GOLD[1])
    for k in range(12):
        c.px(int(cx - 9 + k * 0.8), int(cy - 9 + k * 0.8), GOLD[3])
    c.fill(c.ellipse(cx, cy, 4, 4), PINK[2])
    c.fill(c.ellipse(cx, cy, 1, 1), rgb('#1b1430'))
    bevel(c, int(cx) - 8, y1 - 7, int(cx) + 8, y1 - 1, GOLD)
    for x in range(int(cx) - 5, int(cx) + 6, 2):
        c.px(x, y1 - 4, GOLD[0])
    return c


def neon_miau():
    """Neonfelirat: MIAÚ."""
    c = Canvas(48, 26)
    bevel(c, 0, 0, 48, 26, PURPLE, base=1)
    c.fill(c.rect(2, 2, 46, 24), rgb('#1b1233'))
    tmp = Canvas(48, 26)
    tw = text_w('MIAÚ', 2)
    text(tmp, (48 - tw) // 2, 10, 'MIAÚ', rgb('#ff5fc0'), scale=2)
    m = tmp.filled()
    halo = np.zeros_like(m)
    for dx, dy in ((0, 1), (1, 0), (0, -1), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)):
        halo |= np.roll(np.roll(m, dy, axis=0), dx, axis=1)
    c.fill(halo & ~m, rgb('#7a1e66'))
    c.fill(m, rgb('#ff5fc0'))
    # világos mag a csövek közepén
    core = m & np.roll(m, 1, axis=0) & np.roll(m, 1, axis=1)
    c.fill(core & c.edge_of(m, ((0, 1), (1, 0))), rgb('#ffd0f0'))
    c.px(3, 3, STEEL[1]); c.px(44, 3, STEEL[1]); c.px(3, 22, STEEL[1]); c.px(44, 22, STEEL[1])
    return c


def disco_ball():
    """Tükörgömb láncon (a mennyezetről lóg)."""
    c = Canvas(30, 46)
    cx, cy, r = 15, 31, 12
    ball = c.ellipse(cx, cy, r, r)
    c.ball(ball, cx, cy, r, r, STEEL, thr=(0.3, 0.5, 0.82))
    rnd = random.Random(11)
    cols = [rgb('#ffffff'), rgb('#7fe7ff'), rgb('#ff8fdc'), rgb('#fff09a'), rgb('#b7a4e6')]
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            if 0 <= y < c.h and 0 <= x < c.w and c.at(ball, x, y):
                if x % 3 == 0 or y % 3 == 1:
                    c.px(x, y, STEEL[0])
                elif rnd.random() < 0.16:
                    c.px(x, y, rnd.choice(cols))
    c.fill(c.rect(13, 17, 17, 20), STEEL[1])
    c.outline()
    for y in range(0, 17):
        c.px(14 + (y % 2), y, STEEL[2] if y % 2 else STEEL[0])
    # csillanás
    for (x, y) in ((8, 23), (8, 22), (8, 24), (7, 23), (9, 23), (8, 21), (8, 25), (6, 23), (10, 23)):
        c.px(x, y, rgb('#ffffff'))
    return c


def neon_paw():
    """Cián neon mancs fényudvarral."""
    c = Canvas(28, 28)
    pad = c.ellipse(14, 18, 6, 5) & ~c.ellipse(14, 18, 4.4, 3.4)
    m = pad.copy()
    for (x, y) in ((6, 11), (11, 6), (17, 6), (22, 11)):
        m |= c.ellipse(x, y, 2.6, 3) & ~c.ellipse(x, y, 1.2, 1.6)
    glow(c, m, '#35d0ff', 110)
    c.fill(m, rgb('#7fe7ff'))
    c.fill(c.edge_of(m, ((0, -1),)), rgb('#e6fbff'))
    return c


def speaker():
    """Hangfaltorony, a tetején szundikáló cicával."""
    c = Canvas(38, 84)
    top = 12
    bevel(c, 3, top, 35, 82, BLACK)
    for (cy, r) in ((top + 48, 12), (top + 20, 9)):
        c.fill(c.ellipse(19, cy, r, r), BLACK[0])
        cone = c.ellipse(19, cy, r - 2, r - 2)
        c.ball(cone, 19 + 2, cy + 2, r, r, Ramp(['#2a2530', '#3d3745', '#58506a', '#7a7090'], '#0c0a10'))
        c.fill(c.ellipse(19, cy, r * 0.35, r * 0.35), BLACK[1])
        c.px(19 - int(r * 0.2), cy - int(r * 0.2), BLACK[3])
    c.fill(c.ellipse(19, top + 5.5, 2.5, 2.5), BLACK[0]); c.px(18, top + 5, STEEL[1])
    # LED-csík
    for i, col in enumerate(('#3df28b', '#3df28b', '#ffd23f', '#ffd23f', '#ff4fa3')):
        c.fill(c.rect(27, top + 9 - i * 2, 31, top + 10 - i * 2), rgb(col))
    c.fill(c.rect(5, 82, 9, 84), BLACK[0]); c.fill(c.rect(29, 82, 33, 84), BLACK[0])
    # alvó szürke cica a tetején
    loaf = c.ellipse(20, 8.5, 10, 4.5) & c.rect(0, 0, 38, top)
    c.ball(loaf, 20, 8, 10, 5, GREYCAT)
    cat_face(c, 11, 7, 3.8, GREYCAT, eye=GREYCAT[0], nose=None)
    c.px(10, 8, rgb('#f29aa8'))
    c.outline()
    c.px(27, 2, rgb('#ffffff')); c.px(28, 2, rgb('#ffffff')); c.px(28, 1, rgb('#ffffff')); c.px(29, 1, rgb('#ffffff'))   # zZ
    return c


def dj_booth():
    """DJ-pult két lemezjátszóval és mancsos előlappal."""
    c = Canvas(70, 46)
    top = 12
    bevel(c, 2, top, 68, 44, PURPLE)
    c.fill(c.rect(4, top + 6, 66, top + 8), rgb('#ff4fa3'))
    c.fill(c.rect(4, top + 26, 66, top + 28), rgb('#35d0ff'))
    # mancs embléma
    c.fill(c.ellipse(35, top + 19, 4.5, 3.6), rgb('#ffd23f'))
    for (x, y) in ((29, top + 14), (33, top + 11), (37, top + 11), (41, top + 14)):
        c.fill(c.ellipse(x, y + 0.5, 1.6, 1.8), rgb('#ffd23f'))
    # kiegyenlítő oszlopok
    for i, hgt in enumerate((4, 9, 6, 11, 5)):
        c.fill(c.rect(8 + i * 3, top + 24 - hgt, 10 + i * 3, top + 24), rgb('#3df28b'))
        c.fill(c.rect(50 + i * 3, top + 24 - (12 - hgt), 52 + i * 3, top + 24), rgb('#3df28b'))
    # asztallap
    c.fill(c.rect(0, top - 2, 70, top + 2), BLACK.line)
    c.fill(c.rect(1, top - 1, 69, top + 1), BLACK[2]); c.fill(c.rect(1, top - 1, 69, top), BLACK[3])
    # lemezjátszók (lapos korongok) és keverő
    for cx in (15, 55):
        c.fill(c.ellipse(cx, top - 4, 10, 2.6), BLACK[0])
        c.fill(c.ellipse(cx, top - 4.5, 9, 2), BLACK[2])
        c.fill(c.ellipse(cx, top - 4.5, 3, 0.9), rgb('#ff4fa3'))
        c.px(cx - 6, top - 5, BLACK[3]); c.px(cx - 5, top - 5, BLACK[3])
    bevel(c, 27, top - 9, 43, top - 2, STEEL, base=1)
    for x in (30, 34, 38):
        c.px(x, top - 7, rgb('#ff4fa3')); c.px(x + 1, top - 5, BLACK[0])
    c.outline()
    return c


# ================================================================ 4. Cicagaléria

def galeria_wall():
    c = Canvas(32, 32)
    c.fill(c.rect(0, 0, 32, 32), rgb('#ece9e2'))
    rnd = random.Random(5)
    for _ in range(26):
        c.px(rnd.randint(0, 31), rnd.randint(0, 31), rgb('#e4e0d8') if rnd.random() < 0.7 else rgb('#f3f1ec'))
    return c


def galeria_window():
    dark = Ramp(['#2f333b', '#454a55', '#5f6572', '#858c9a'], '#191b20')
    c, (x0, x1, y0, y1) = env.window_base(galeria_wall(), '#d6d2c8', dark, knob='#c3cad6')
    # félig leengedett fehér roló
    c.fill(c.rect(x0 - 2, y0 - 8, x1 + 2, y0 - 3), WHITE.line)
    c.fill(c.rect(x0 - 1, y0 - 7, x1 + 1, y0 - 4), WHITE[2])
    c.fill(c.rect(x0, y0, x1, y0 + 20), rgb('#f6f4ee'))
    for y in range(y0 + 3, y0 + 20, 4):
        c.fill(c.rect(x0, y, x1, y + 1), rgb('#e2ded4'))
    c.fill(c.rect(x0, y0 + 20, x1, y0 + 22), rgb('#cfcabd'))
    mx = (x0 + x1) // 2
    c.fill(c.rect(mx, y0 + 22, mx + 1, y0 + 27), rgb('#cfcabd')); c.fill(c.rect(mx - 1, y0 + 27, mx + 2, y0 + 29), WHITE[1])
    return c


def pic_mona_cica():
    """Mona Cica: sejtelmes mosoly, összetett mancsok."""
    w, h = 36, 46
    c, (x0, y0, x1, y1) = framed(w, h, GOLD, thick=4)
    ornate(c, w, h, GOLD)
    clip = c.rect(x0, y0, x1, y1)
    cx = (x0 + x1) / 2
    # táj: zöldes ég, hegyek, kanyargó út
    for y in range(y0, y1):
        t = (y - y0) / (y1 - y0)
        c.fill(c.rect(x0, y, x1, y + 1), rgb_mix(rgb('#9fb59a'), rgb('#5a6b4a'), min(1.0, t * 1.3)))
    c.fill(c.poly([(x0, y0 + 16), (x0 + 7, y0 + 9), (x0 + 12, y0 + 16)]) & clip, rgb('#6f8a7c'))
    c.fill(c.poly([(x1 - 12, y0 + 17), (x1 - 5, y0 + 8), (x1, y0 + 15), (x1, y0 + 17)]) & clip, rgb('#6f8a7c'))
    c.fill(c.curve([(x1 - 2, y0 + 30), (x1 - 6, y0 + 25), (x1 - 3, y0 + 20)], 0.8) & clip, rgb('#c9b98a'))
    # ruha és haj
    dress = c.ellipse(cx, y1 + 2, 13, 17) & clip
    c.ball(dress, cx, y1 - 2, 14, 18, Ramp(['#1f2a22', '#2f3d30', '#44573f', '#5f7552'], '#121a14'))
    hair = (c.ellipse(cx, y0 + 15, 9.5, 11) | c.rect(cx - 9.5, y0 + 15, cx + 9.5, y0 + 26)) & clip
    c.fill(hair, rgb('#3a2418'))
    cy = y0 + 15
    cat_face(c, cx, cy, 6.4, Ramp(['#b98a5a', '#d9ac78', '#efcf9e', '#fbe6c2'], '#5e4630'), clip=clip, nose=rgb('#c9657c'))
    # mosoly
    c.pxs([(int(cx) - 2, cy + 3), (int(cx) - 1, cy + 4), (int(cx), cy + 4), (int(cx) + 1, cy + 3)], rgb('#7a4a3a'))
    # összetett mancsok
    for sx in (-1, 1):
        paw = c.ellipse(cx + sx * 2.5, y1 - 5 - (0.5 if sx < 0 else 0), 5, 2.2) & clip
        c.ball(paw, cx + sx * 2.5, y1 - 5, 5, 2.4, Ramp(['#b98a5a', '#d9ac78', '#efcf9e', '#fbe6c2'], '#5e4630'))
    return c


def pic_sikoly():
    """A sikoly, cicával: a tálka megint üres."""
    w, h = 32, 42
    c, (x0, y0, x1, y1) = framed(w, h, DARKWOOD, thick=3)
    clip = c.rect(x0, y0, x1, y1)
    sky = ['#ff7a2e', '#ffb03a', '#e8453c', '#ffd66b', '#d9572e']
    for y in range(y0, y0 + 14):
        for x in range(x0, x1):
            k = int((y - y0 + 2.2 * math.sin((x - x0) * 0.55 + (y - y0) * 0.3)) // 2.4) % len(sky)
            c.px(x, y, rgb(sky[k]))
    for y in range(y0 + 14, y1):
        for x in range(x0, x1):
            k = int((y + 2.0 * math.sin((x - x0) * 0.4 + y * 0.5)) // 3) % 3
            c.px(x, y, rgb(['#27407a', '#3a5fa8', '#1c2c56'][k]))
    # híd
    bridge = c.poly([(x0, y0 + 20), (x1, y1 - 3), (x1, y1), (x0, y1)]) & clip
    c.fill(bridge, rgb('#7a4f2a'))
    for k in range(0, 40, 4):
        c.fill(c.poly([(x0, y0 + 24 + k), (x1, y1 + k), (x1, y1 + k + 1), (x0, y0 + 25 + k)]) & bridge, rgb('#5a3a20'))
    c.fill(c.poly([(x0, y0 + 16), (x1, y1 - 8), (x1, y1 - 6), (x0, y0 + 18)]) & clip, rgb('#a87644'))
    # a sikoltó cica
    cx, cy = (x0 + x1) / 2 + 1, y0 + 20
    robe = c.curve([(cx, cy + 4), (cx - 1, cy + 10), (cx + 1, y1 + 2)], 4.5, 5.5) & clip
    c.fill(robe, rgb('#1a1a24'))
    pale = Ramp(['#8f9a78', '#b9c49a', '#dfe6bf', '#f4f7dc'], '#4a5238')
    cat_face(c, cx, cy, 5.2, pale, clip=clip, nose=None)
    c.fill(c.ellipse(cx, cy + 3, 1.3, 2.0) & clip, rgb('#2b1b1f'))
    for sx in (-1, 1):
        c.fill(c.ellipse(cx + sx * 5, cy + 2, 1.6, 2.8) & clip, pale[2])
    return c


def pic_gyongy():
    """Cica gyöngy fülbevalóval."""
    w, h = 32, 40
    c, (x0, y0, x1, y1) = framed(w, h, GOLD, thick=4)
    ornate(c, w, h, GOLD)
    clip = c.rect(x0, y0, x1, y1)
    c.fill(clip, rgb('#15171c'))
    cx, cy = (x0 + x1) / 2 - 1, y0 + 14
    # váll (barna kabát)
    sh = c.ellipse(cx + 1, y1 + 3, 11, 11) & clip
    c.ball(sh, cx + 1, y1, 12, 12, Ramp(['#5a3a14', '#86601f', '#b3872c', '#d9b24a'], '#2f1c0d'))
    c.fill(c.rect(int(cx) - 2, y1 - 9, int(cx) + 4, y1 - 7) & clip, WHITE[2])
    cat_face(c, cx, cy, 7, GINGER, clip=clip, muzzle=CREAMFUR)
    # kék turbán és lelógó sárga kendő
    turban = (c.ellipse(cx, cy - 4.5, 8.2, 5.2) & c.rect(x0, y0, x1, cy - 2)) & clip
    c.ball(turban, cx, cy - 5, 9, 6, BLUE)
    c.fill(c.poly([(cx + 6, cy - 6), (cx + 10, cy - 4), (cx + 9, cy + 9), (cx + 6, cy + 7)]) & clip, YELLOW[2])
    c.fill(c.poly([(cx + 8, cy - 4), (cx + 10, cy - 4), (cx + 9, cy + 9)]) & clip, YELLOW[1])
    # a gyöngy
    c.px(int(cx) - 6, cy + 5, rgb('#ffffff')); c.px(int(cx) - 6, cy + 6, rgb('#c3cad6')); c.px(int(cx) - 7, cy + 5, rgb('#dfe3ea'))
    return c


def security_camera():
    """Biztonsági kamera: a műkincseket karmolás ellen őrzi."""
    c = Canvas(30, 22)
    c.fill(c.rect(2, 1, 8, 5), STEEL[1])
    c.fill(c.curve([(5, 4), (8, 9), (13, 11)], 1.4), STEEL[1])
    body = c.poly([(8, 9), (25, 12), (24, 19), (7, 16)])
    c.fill(body, WHITE[2])
    c.fill(c.poly([(8, 9), (25, 12), (25, 13), (8, 10)]), WHITE[3])
    c.fill(c.poly([(7, 15), (24, 18), (24, 19), (7, 16)]), WHITE[0])
    c.fill(c.poly([(22, 11), (28, 12), (27, 20), (21, 19)]), BLACK[1])
    c.fill(c.ellipse(25, 15.5, 2, 2.6), BLUE[1]); c.px(24, 14, BLUE[3])
    c.px(11, 12, rgb('#ff3b3b')); c.px(12, 12, rgb('#ff9a94'))
    c.outline()
    return c


def no_scratch_sign():
    """Tiltótábla: karmolni tilos!"""
    c = Canvas(24, 24)
    disc = c.ellipse(12, 12, 10.5, 10.5)
    c.fill(disc, rgb('#f6f4ee'))
    ring = disc & ~c.ellipse(12, 12, 8.2, 8.2)
    c.fill(ring, RED[1])
    c.fill(c.edge_of(disc, ((0, -1), (-1, 0))) , RED[2])
    c.fill(c.ellipse(12, 14, 3.4, 2.8), INK)
    for (x, y) in ((7.5, 10.5), (10.5, 8), (13.5, 8), (16.5, 10.5)):
        c.fill(c.ellipse(x, y, 1.4, 1.6), INK)
    slash = c.poly([(5, 17), (17, 5), (19, 7), (7, 19)]) & disc
    c.fill(slash, RED[1])
    c.outline()
    return c


def bust():
    """Márvány cicamellszobor talapzaton, babérkoszorúval."""
    c = Canvas(34, 84)
    marble = Ramp(['#a9afba', '#cfd4dc', '#eceff3', '#ffffff'], '#5b6270')
    # talapzat
    bevel(c, 5, 44, 29, 80, marble)
    bevel(c, 2, 78, 32, 83, marble)
    bevel(c, 3, 40, 31, 46, marble)
    for (x, y, n) in ((9, 52, 9), (20, 60, 7), (12, 68, 8)):
        for k in range(n):
            c.px(x + k // 2, y + k, marble[1])
    bevel(c, 10, 54, 24, 60, GOLD)
    # mellszobor
    sh = c.ellipse(17, 40, 11, 9) & c.rect(0, 0, 34, 40)
    c.ball(sh, 17, 38, 12, 10, marble)
    cat_face(c, 17, 18, 8.5, marble, eye=marble[0], nose=marble[0])
    c.fill(c.rect(13, 25, 21, 32), marble[2]); c.fill(c.rect(19, 25, 21, 32), marble[1])
    # babérkoszorú
    for (x, y) in ((9, 13), (11, 11), (13, 10), (21, 10), (23, 11), (25, 13), (8, 16), (26, 16)):
        c.px(x, y, GREEN[2]); c.px(x, y + 1, GREEN[1])
    c.outline()
    return c


def velvet_rope():
    """Bársonykordon két rézoszloppal."""
    c = Canvas(74, 40)
    rope = c.curve([(7, 9), (20, 19), (37, 23), (54, 19), (67, 9)], 1.8)
    c.fill(rope, RED[1])
    c.fill(c.edge_of(rope, ((0, -1),)), RED[3])
    c.fill(c.edge_of(rope, ((0, 1),)), RED[0])
    for x in (7, 67):
        post = c.rect(x - 2, 8, x + 2, 35)
        c.tube(post, x, 8, x, 35, 2.4, GOLD)
        b = c.ellipse(x, 5, 3.4, 3.4)
        c.ball(b, x, 5, 3.4, 3.4, GOLD)
        base = c.ellipse(x, 36.5, 6, 2.6)
        c.ball(base, x, 36, 6, 3, GOLD)
        c.fill(c.rect(x - 3, 10, x + 3, 12), GOLD[1])
    c.outline()
    return c


# ================================================================ 5. Állatorvosi rendelő

def rendelo_wall():
    """Mentazöld csempe, néhol mancsos és keresztes csempével (64x64)."""
    c = tile_grid('#d9f1e8', '#eefaf5', '#cdeade', '#b4dccd')
    m = rgb('#a5dcc8')
    for (x, y) in ((21, 4), (53, 36)):
        c.pxs([(x, y + 2), (x + 1, y + 2), (x + 2, y + 2), (x, y + 3), (x + 1, y + 3), (x + 2, y + 3), (x + 1, y + 4), (x - 1, y + 1), (x + 1, y), (x + 3, y + 1)], m)
    for (x, y) in ((6, 37), (38, 53)):
        c.fill(c.rect(x, y, x + 2, y + 6), m); c.fill(c.rect(x - 2, y + 2, x + 4, y + 4), m)
    return c


def rendelo_window():
    c, (x0, x1, y0, y1) = env.window_base(rendelo_wall(), '#b9dccd', WHITE, knob='#6f7684')
    # reluxa: lamellák, köztük kilátni
    c.fill(c.rect(x0 - 2, y0 - 7, x1 + 2, y0 - 2), WHITE.line)
    c.fill(c.rect(x0 - 1, y0 - 6, x1 + 1, y0 - 3), WHITE[2])
    for y in range(y0, y0 + 52, 4):
        c.fill(c.rect(x0, y, x1, y + 3), rgb('#f4f8f6'))
        c.fill(c.rect(x0, y + 2, x1, y + 3), rgb('#cfe0d9'))
        c.a[y + 3, x0:x1] = (120, 160, 170, 150)
    # egy elgörbült lamella (valaki kikukucskált)
    c.a[y0 + 32:y0 + 35, x0 + 36:x0 + 48] = (190, 225, 245, 46)
    c.fill(c.rect(x0 + 36, y0 + 35, x0 + 48, y0 + 36), rgb('#cfe0d9'))
    c.fill(c.rect(x0 + 35, y0 + 32, x0 + 36, y0 + 35), rgb('#cfe0d9')); c.fill(c.rect(x0 + 48, y0 + 32, x0 + 49, y0 + 35), rgb('#cfe0d9'))
    c.fill(c.rect(x1 - 4, y0, x1 - 3, y0 + 62), rgb('#b9c9c2')); c.fill(c.rect(x1 - 5, y0 + 62, x1 - 2, y0 + 65), WHITE[1])
    return c


def pic_eye_chart():
    """Látásvizsgáló tábla, betűk helyett egyre kisebb halakkal."""
    c, (x0, y0, x1, y1) = framed(30, 46, BLACK, thick=1)
    c.fill(c.rect(x0, y0, x1, y1), rgb('#fbfaf5'))
    cx = (x0 + x1) // 2
    paper = rgb('#fbfaf5')
    for (n, size, gap, y) in ((1, 13, 0, y0 + 6), (2, 9, 4, y0 + 15), (3, 6, 3, y0 + 22), (4, 4, 2, y0 + 28)):
        total = n * size + (n - 1) * gap
        for k in range(n):
            fish(c, cx - total // 2 + k * (size + gap), y, size, INK, eye=paper)
    for x in range(x0 + 4, x1 - 4, 3):
        c.fill(c.rect(x, y0 + 32, x + 2, y0 + 33), INK)
    c.fill(c.rect(x0 + 3, y0 + 35, x1 - 3, y0 + 36), RED[1])
    for x in range(x0 + 5, x1 - 4, 2):
        c.px(x, y0 + 38, INK)
    c.fill(c.rect(x0 + 3, y1 - 3, x1 - 3, y1 - 2), GREEN[2])
    return c


def pic_cone():
    """Plakát: a szégyentölcsér nem a világ vége."""
    c, (x0, y0, x1, y1) = framed(34, 38, WHITE, thick=2)
    clip = c.rect(x0, y0, x1, y1)
    c.fill(clip, rgb('#bfe3f2'))
    c.fill(c.rect(x0, y1 - 7, x1, y1), rgb('#8cc7e0'))
    cx, cy = (x0 + x1) / 2, y0 + 17
    cone = c.poly([(cx - 14, cy - 13), (cx + 14, cy - 13), (cx + 7, cy + 7), (cx - 7, cy + 7)]) & clip
    c.fill(cone, rgb('#f6f8fb'))
    c.fill(c.edge_of(cone), rgb('#9aa6b8'))
    c.fill(c.poly([(cx - 11, cy - 11), (cx - 8, cy - 11), (cx - 4, cy + 5), (cx - 6, cy + 5)]) & clip, rgb('#ffffff'))
    cat_face(c, cx, cy, 6.5, GREYCAT, clip=clip, eye=rgb('#c8f25a'))
    # morcos szemöldök
    c.pxs([(int(cx) - 4, cy - 2), (int(cx) - 3, cy - 1), (int(cx) + 3, cy - 2), (int(cx) + 2, cy - 1)], GREYCAT.line)
    c.pxs([(int(cx) - 1, cy + 4), (int(cx), cy + 3), (int(cx) + 1, cy + 4)], GREYCAT.line)
    heart(c, x1 - 9, y1 - 8, RED[2], RED[3])
    return c


def pic_nine_lives():
    """9 ÉLET: a szívecskékből kettő már elhasználva."""
    c, (x0, y0, x1, y1) = framed(34, 42, STEEL, thick=2)
    c.fill(c.rect(x0, y0, x1, y1), rgb('#fbfaf5'))
    tw = text_w('9 ÉLET')
    text(c, (x0 + x1 - tw) // 2 + 1, y0 + 5, '9 ÉLET', INK)
    c.fill(c.rect(x0 + 2, y0 + 12, x1 - 2, y0 + 13), MINT[1])
    for k in range(9):
        hx = x0 + 2 + (k % 3) * 9
        hy = y0 + 15 + (k // 3) * 7
        if k < 7:
            heart(c, hx, hy, RED[2], RED[3])
        else:
            heart(c, hx, hy, rgb('#c9cdd6'))
            c.pxs([(hx + 1, hy), (hx + 2, hy + 1), (hx + 3, hy + 2), (hx + 4, hy + 3), (hx + 5, hy + 4),
                   (hx + 5, hy), (hx + 4, hy + 1), (hx + 2, hy + 3), (hx + 1, hy + 4)], INK)
    return c


def first_aid():
    """Fali gyógyszerszekrény zöld kereszttel és mancstapasszal."""
    c = Canvas(34, 32)
    bevel(c, 1, 1, 33, 31, WHITE)
    c.fill(c.rect(16, 2, 18, 30), WHITE[0])
    c.fill(c.rect(17, 2, 18, 30), WHITE[3])
    c.fill(c.rect(6, 8, 12, 22), GREEN[2]); c.fill(c.rect(2 + 0, 12, 16, 18), GREEN[2])
    c.fill(c.rect(6, 8, 12, 9), GREEN[3]); c.fill(c.rect(2, 12, 6, 13), GREEN[3])
    c.px(14, 15, STEEL[0]); c.px(20, 15, STEEL[0])
    # ragtapasz mancsmintával
    c.fill(c.poly([(21, 20), (29, 9), (32, 11), (24, 22)]), rgb('#efcf9e'))
    c.fill(c.poly([(24, 16), (27, 12), (30, 14), (27, 18)]), rgb('#fbe6c2'))
    c.px(27, 15, PINK[2]); c.px(26, 14, PINK[2]); c.px(28, 14, PINK[2])
    c.outline()
    return c


def treat_dispenser():
    """Jutalomfalat-adagoló a bátor pácienseknek."""
    c = Canvas(24, 40)
    bevel(c, 6, 1, 18, 6, BLUE)
    tube = c.rect(5, 6, 19, 28)
    c.fill(tube, rgb('#d8eef5'))
    c.fill(c.rect(5, 6, 7, 28), rgb('#f2fbff')); c.fill(c.rect(17, 6, 19, 28), rgb('#a9cfdc'))
    rnd = random.Random(9)
    for y in range(11, 28, 2):
        for x in range(7, 17, 2):
            col = rgb('#bf7a2c') if rnd.random() < 0.5 else rgb('#e3a443')
            c.px(x + rnd.randint(0, 1), y, col); c.px(x, y + 1, col)
    c.fill(c.poly([(5, 28), (19, 28), (15, 34), (9, 34)]), BLUE[2])
    c.fill(c.rect(9, 34, 15, 37), BLUE[1])
    c.fill(c.rect(10, 37, 14, 38), STEEL[2])
    heart(c, 9, 14, rgb('#ffffff'))
    heart(c, 9, 14, RED[2], RED[3])
    c.outline()
    c.px(12, 39, rgb('#e3a443'))
    return c


def exam_table():
    """Vizsgálóasztal mérleggel; a mérleg mindig túl sokat mutat."""
    c = Canvas(70, 52)
    top = 20
    c.fill(c.rect(2, top, 68, top + 4), STEEL.line)
    c.fill(c.rect(3, top + 1, 67, top + 3), STEEL[3]); c.fill(c.rect(3, top + 2, 67, top + 3), STEEL[1])
    c.fill(c.rect(4, top - 2, 66, top), MINT[2]); c.fill(c.rect(4, top - 2, 66, top - 1), MINT[3])
    for x in (7, 60):
        leg = c.rect(x, top + 4, x + 3, 48)
        c.tube(leg, x + 1.5, top + 4, x + 1.5, 48, 1.8, STEEL)
        c.fill(c.ellipse(x + 1.5, 49.5, 2.4, 2.4), BLACK[1])
    c.fill(c.rect(9, top + 18, 61, top + 21), STEEL[1]); c.fill(c.rect(9, top + 18, 61, top + 19), STEEL[3])
    # doboz az alsó polcon
    bevel(c, 16, top + 9, 30, top + 18, WHITE)
    c.fill(c.rect(21, top + 11, 25, top + 16), GREEN[2]); c.fill(c.rect(19, top + 13, 27, top + 14), GREEN[2])
    # mérleg
    bevel(c, 12, top - 7, 40, top - 2, WHITE)
    c.fill(c.rect(10, top - 9, 42, top - 7), STEEL[2]); c.fill(c.rect(10, top - 9, 42, top - 8), STEEL[3])
    bevel(c, 44, top - 12, 60, top - 2, BLACK)
    text(c, 46, top - 9, '9.9', rgb('#8de36a'))
    # fonendoszkóp az asztal sarkán
    st = c.curve([(63, top - 1), (66, top + 6), (64, top + 13)], 0.8)
    c.fill(st, BLACK[2])
    c.fill(c.ellipse(64, top + 14.5, 2, 2), STEEL[2])
    c.outline()
    return c


def carrier():
    """Macskahordozó: bentről két gyanakvó szem figyel."""
    c = Canvas(46, 38)
    box = c.rect(3, 9, 43, 35)
    c.fill(box, BLUE[2])
    c.fill(c.rect(3, 9, 43, 11), BLUE[3]); c.fill(c.rect(3, 31, 43, 35), BLUE[1])
    c.fill(c.rect(3, 20, 43, 21), BLUE[1])
    for (x, y) in ((3, 9), (42, 9), (3, 34), (42, 34)):
        c.px(x, y, (0, 0, 0, 0))
    # fogantyú
    c.fill(c.rect(15, 3, 31, 6), BLACK[2]); c.fill(c.rect(15, 5, 18, 9), BLACK[2]); c.fill(c.rect(28, 5, 31, 9), BLACK[2])
    c.fill(c.rect(15, 3, 31, 4), BLACK[3])
    # rácsos ajtó
    c.fill(c.rect(8, 13, 30, 31), INK)
    c.fill(c.rect(9, 14, 29, 30), rgb('#14101a'))
    for (ex, ey) in ((14, 21), (21, 21)):
        c.fill(c.rect(ex, ey, ex + 3, ey + 2), rgb('#d7f25a')); c.px(ex + 1, ey, INK); c.px(ex + 1, ey + 1, INK)
    for x in range(12, 29, 4):
        c.fill(c.rect(x, 14, x + 1, 30), STEEL[2])
    c.fill(c.rect(9, 21 + 4, 29, 22 + 4), STEEL[2]); c.fill(c.rect(9, 17, 29, 18), STEEL[2])
    # szellőzők és matrica
    for y in (14, 17):
        c.fill(c.rect(34, y, 40, y + 1), BLUE[0])
    heart(c, 33, 23, RED[2], RED[3])
    c.outline()
    return c


# ================================================================ összeállítás

def nagyi():
    return {'wall': lambda: env.wallpaper_tile(), 'baseboard': lambda: env.baseboard_tile(), 'window': lambda: env.window_block(),
            'pic': [lambda: env.picture(0), lambda: env.picture(1), lambda: env.picture(2)],
            'decor': [lambda: env.shelf(), lambda: cuckoo_clock()], 'furn': [lambda: env.radiator(), lambda: armchair()]}


def konyha():
    return {'wall': lambda: konyha_wall(), 'baseboard': lambda: baseboard(Ramp(['#234a8a', '#3672c4', '#4f86d0', '#7fb0ea'], '#152a52')),
            'window': lambda: konyha_window(),
            'pic': [lambda: pic_tuna_cans(), lambda: pic_still_life(), lambda: pic_menu_board()],
            'decor': [lambda: jar_shelf(), lambda: utensil_rack()], 'furn': [lambda: fridge(), lambda: stove()]}


def disco():
    return {'wall': lambda: disco_wall(), 'baseboard': lambda: baseboard(BLACK, stripe='#ff4fa3'), 'window': lambda: disco_window(),
            'pic': [lambda: pic_dj(), lambda: pic_gold_record(), lambda: neon_miau()],
            'decor': [lambda: disco_ball(), lambda: neon_paw()], 'furn': [lambda: speaker(), lambda: dj_booth()]}


def galeria():
    return {'wall': lambda: galeria_wall(), 'baseboard': lambda: baseboard(WHITE), 'window': lambda: galeria_window(),
            'pic': [lambda: pic_mona_cica(), lambda: pic_sikoly(), lambda: pic_gyongy()],
            'decor': [lambda: security_camera(), lambda: no_scratch_sign()], 'furn': [lambda: bust(), lambda: velvet_rope()]}


def rendelo():
    return {'wall': lambda: rendelo_wall(), 'baseboard': lambda: baseboard(MINT), 'window': lambda: rendelo_window(),
            'pic': [lambda: pic_eye_chart(), lambda: pic_cone(), lambda: pic_nine_lives()],
            'decor': [lambda: first_aid(), lambda: treat_dispenser()], 'furn': [lambda: exam_table(), lambda: carrier()]}


OBJECT_SCALE = 2   # a szobatárgyak felbontásszorzója (lásd px.scaled)

THEMES = {'nagyi': nagyi, 'konyha': konyha, 'disco': disco, 'galeria': galeria, 'rendelo': rendelo}


def build_all():
    """{téma: {fájlnév: Canvas}}"""
    out = {}
    for tid, fn in THEMES.items():
        t = fn()
        files = {'wall.png': t['wall'](), 'baseboard.png': t['baseboard'](), 'window.png': t['window']()}
        # a tárgyak (képek, fali díszek, bútorok) nagyobb felbontásban készülnek,
        # hogy a szobához és a cicához képest életszerű méretűek legyenek;
        # a fal, a lábazat és az ablak marad az eredeti méretben
        with scaled(OBJECT_SCALE):
            for key in ('pic', 'decor', 'furn'):
                for i, make in enumerate(t[key]):
                    files[f'{key}{i}.png'] = make()
        out[tid] = files
    return out
