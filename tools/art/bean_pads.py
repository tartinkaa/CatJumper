"""A paszuly járható levelei és hajtásai: a háztetőtől fölfelé ezeken ugrál Cini
(scripts/bean_leaf.gd, bean_shoot.gd), kaparófa ott már nincs.

Egy levél félig felülnézetben, fekvő bablevél. A járószint a levél vastag főere:
  - a főér előtti fél (a néző felé lehajló rész) egyetlen részletes kép,
  - a főér mögötti fél BACK_SLICES mélységi szelet; ahogy a kamera a levél
    fölé vagy alá kerül, ezek kinyílnak, és látszik a levél teteje vagy fonákja.

  leaf_front.png   soronként egy levél (szín * szélességek száma + szélesség)
  leaf_back.png    ugyanígy, oszloponként egy-egy szelet elölről hátrafelé
  petiole.png      levélnyél: a szárból ível fel a levél tövéhez
  leaf_extra.png   apró díszek a levelen: katica, babhüvely, virág
  shoot.png        a vékony hajtás fonott szára (függőlegesen ismétlődik)
  shoot_base.png   ahol a hajtás kibújik a tetőcserepek közül

Minden levél jobbra néz (a töve a bal szélén van); a bal oldaliakat a játék tükrözi.
"""
import math
import numpy as np
from PIL import Image
from px import Canvas, Ramp, RampScope, rgb
from bean import LEAF, LEAF_Y, STALK, braid, flower, pod, rubble, vine

_scope = RampScope()

LEAF_B = Ramp(['#1c5a4a', '#2a7d66', '#44a386', '#7cccae'], '#0e3329')      # kékeszöld levél
TILE = Ramp(['#8c3826', '#b9533a', '#d06a48', '#e58a66'], '#4f1d14')        # törött tetőcserép
BUG = Ramp(['#a01c1c', '#d8322a', '#f05a40', '#ffb09a'], '#3a0e0e')

# Ugyanezek a méretek a scripts/bean_leaf.gd állandói.
WIDTHS = [110, 130, 150, 180, 220]
COLORS = [LEAF, LEAF_Y, LEAF_B]
CELL_W = 224
FRONT_H = 30
SURFACE = 4                 # ebben a sorban van a járószint
BACK_H = 8
BACK_SLICES = 6
DROOP = 17                  # a levél elülső fele legfeljebb ennyivel hajlik a járószint alá
VEIN_GAP = 17.0


def profile(u):
    """A levél félszélessége (0..1) a hossza mentén: a tövénél gyorsan
    kiszélesedik, aztán hosszan, hegyesen elkeskenyedik."""
    u = min(1.0, max(0.0, u))
    return math.sin(math.pi * u ** 0.58) ** 0.8


def surface(x, w):
    """A járószint sora: végig egyenes, csak a levél csúcsa kókad le."""
    d = w - 1 - x
    return SURFACE + (0 if d >= 9 else int(round((9 - d) ** 1.5 / 9.0)))


def leaf_front(w, r):
    c = Canvas(CELL_W, FRONT_H)
    for x in range(1, w):
        u = (x - 1) / (w - 2)
        top = surface(x, w)
        depth = 2.5 + DROOP * profile(u)
        # hullámos szél: két oldalér között kissé kidomborodik
        depth += 1.1 * profile(u) * math.sin(2 * math.pi * (x - 5) / VEIN_GAP)
        n = min(FRONT_H - 1 - top, int(round(depth)))
        for k in range(n):
            v = k / max(1.0, DROOP)
            # az oldalerek a csúcs felé hajolva futnak a levél széléig
            s = (x - 9 - 9.5 * v ** 1.25 - 2.5 * v) % VEIN_GAP
            if k == 0:
                i = 3
            elif k == 1:
                i = 3 if u < 0.8 else 2
            elif k == 2 and u < 0.93:
                i = 0                                     # a főér árnyéka
            elif s < 1.0 and 0.03 < u < 0.92:
                i = 3 if v < 0.75 else 2
            elif s < 3.0:
                i = 1                                     # az ér melletti mélyedés
            else:
                i = 2 if (s > 6.5 and v < 0.62) or (s > 9 and v < 0.85) else 1
            if k >= n - 1:
                i = 0
            elif k == n - 2:
                i = min(i, 1)
            c.a[top + k, x] = r[i]
    # harmatcseppek
    for x in range(24, w - 26, 41):
        c.px(x, SURFACE + 5, rgb('#f4fff8')); c.px(x + 1, SURFACE + 5, r[3]); c.px(x, SURFACE + 6, r[3])
    c.outline(r.line, sel=False)
    return c.image()


def back_level(j):
    """A j-edik hátsó szelet távolsága a főértől (0..1); a levél széle felé
    sűrűbben, hogy a hátsó ív ne legyen lépcsős."""
    return 0.98 * (1 - (1 - (j + 1) / (BACK_SLICES + 0.5)) ** 1.9)


def back_span(w, t):
    return [x for x in range(1, w) if profile((x - 1) / (w - 2)) >= t]


def leaf_back(w, r, j):
    """A főér mögötti fél j-edik szelete (0 = közvetlenül a főér mögött).
    Fent a levél napos színe, alatta a sötétebb fonák."""
    c = Canvas(CELL_W, BACK_H)
    t = back_level(j)
    xs = back_span(w, t)
    x0, x1 = xs[0], xs[-1]
    behind = set(back_span(w, back_level(j + 1))) if j < BACK_SLICES - 1 else set()
    for x in range(x0, x1 + 1):
        s = (x - 9 - 12 * t ** 1.2) % VEIN_GAP
        vein = s < 1.5
        for y in range(1, BACK_H):
            if y <= 4:
                i = 3 if vein else (1 if s < 3.5 else 2)
            else:
                i = 1 if vein else 0
            c.a[y, x] = r[i]
        if x not in behind:                                # itt a levél széle látszik
            c.a[1, x] = r[3]
            c.a[0, x] = r.line
            c.a[BACK_H - 1, x] = r.line
    for y in range(1, BACK_H):
        c.a[y, x0] = r.line
        c.a[y, x1] = r.line
    return c.image()


def fronts():
    out = Image.new('RGBA', (CELL_W, FRONT_H * len(WIDTHS) * len(COLORS)), (0, 0, 0, 0))
    for ci, r in enumerate(COLORS):
        for wi, w in enumerate(WIDTHS):
            out.paste(leaf_front(w, r), (0, (ci * len(WIDTHS) + wi) * FRONT_H))
    return out


def backs():
    out = Image.new('RGBA', (CELL_W * BACK_SLICES, BACK_H * len(WIDTHS) * len(COLORS)), (0, 0, 0, 0))
    for ci, r in enumerate(COLORS):
        for wi, w in enumerate(WIDTHS):
            for j in range(BACK_SLICES):
                out.paste(leaf_back(w, r, j), (j * CELL_W, (ci * len(WIDTHS) + wi) * BACK_H))
    return out


def petiole():
    """Levélnyél: a bal alsó sarokból (a szár közepe) ível fel jobbra a főérhez."""
    c = Canvas(30, 26)
    vine(c, [(4, 24), (5, 17), (9, 10), (16, 5), (27, 3)], 2.9, 1.7, STALK)
    m = c.ellipse(4.5, 23, 4.0, 2.6)                       # duzzanat, ahol a szárból kinő
    c.ball(m, 4.5, 22.5, 4.4, 3.2, STALK)
    c.outline()
    return c.image()


def extras():
    cell = 22
    out = Image.new('RGBA', (cell * 3, cell), (0, 0, 0, 0))
    # katicabogár a levél oldalán
    c = Canvas(cell, cell)
    c.fill(c.ellipse(16.5, 11, 3.0, 3.4), rgb('#2a2024'))   # fej
    c.pxs([(18, 6), (19, 5), (20, 13)], rgb('#2a2024'))
    c.pxs([(17, 9), (18, 9)], rgb('#ffffff'))
    m = c.ellipse(10.5, 11, 6.2, 5.4)
    c.ball(m, 10.5, 11, 6.4, 5.8, BUG)
    c.line(5, 11, 16, 11, BUG.line, mask=m)
    for x, y in ((7, 8), (12, 8), (7, 13), (12, 13)):
        c.fill(c.rect(x, y, x + 2, y + 2) & m, rgb('#2a2024'))
    c.outline(BUG.line, sel=False)
    out.paste(c.image(), (0, 0))
    # lelógó babhüvelyek
    c = Canvas(cell, cell)
    vine(c, [(11, 0), (11, 4)], 0.9)
    pod(c, 8, 3, 13, math.pi / 2 + 0.2)
    pod(c, 14, 3, 16, math.pi / 2 - 0.12)
    c.outline()
    out.paste(c.image(), (cell, 0))
    # fehér babvirágok
    c = Canvas(cell, cell)
    vine(c, [(11, 0), (9, 6)], 0.7)
    vine(c, [(11, 1), (15, 10)], 0.7)
    flower(c, 8, 8, 3.4)
    flower(c, 15, 13, 3.0)
    c.outline()
    out.paste(c.image(), (cell * 2, 0))
    return out


def shoot():
    """A vékony hajtás: két egymásba fonódó ág (26x48, függőlegesen ismétlődik)."""
    return braid(26, 48, 2, 6.2, 5.2)


def shoot_base():
    """Törött cserepek és gyökérszerű indák ott, ahol a hajtás áttöri a tetőt."""
    w, h = 58, 16
    c = Canvas(w, h)
    rubble(c, 4, w - 4, h, seed=4, ramp=TILE, size=5.0)
    for pts in ([(26, 2), (18, 7), (9, 10), (2, 15)], [(32, 2), (40, 7), (49, 10), (56, 15)], [(29, 3), (24, 9), (21, 15)], [(30, 3), (36, 9), (38, 15)]):
        vine(c, pts, 2.4, 1.0, STALK)
    c.outline()
    return c.image()


def build_all():
    """{fájlnév: kép} az assets/bean/ mappába."""
    with _scope:
        return {
            'leaf_front.png': fronts(),
            'leaf_back.png': backs(),
            'petiole.png': petiole(),
            'leaf_extra.png': extras(),
            'shoot.png': shoot(),
            'shoot_base.png': shoot_base(),
        }


_scope.close()
