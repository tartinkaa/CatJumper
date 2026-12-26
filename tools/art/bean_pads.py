"""A paszuly járható levelei és hajtásai: a háztetőtől fölfelé ezeken ugrál Cini
(scripts/bean_leaf.gd, bean_shoot.gd), kaparófa ott már nincs.

Egy levél felülről-oldalról nézve, kereken. A járószint a levél főere:
  - a főér előtti fél (a néző felé lehajló rész) egyetlen részletes kép,
  - a főér mögötti fél BACK_SLICES mélységi szelet, mindegyik TILT képponttal
    följebb, mint az előtte lévő (a levél hátsó fele fölfelé hajlik); a kamera
    magasságától függően még jobban kinyílnak vagy összecsukódnak.

Egy "levél" több levélkéből is állhat (a bab levele hármas): a rövidek egy
kerek vagy szív alakú levél, a hosszabbak két-három egymásba érő levélke.
Minden szélességhez SHAPES forma és len(LOOKS) színváltozat készül.

  leaf_front.png   soronként egy levél: (szín * SHAPES + forma) * szélességek + szélesség
  leaf_back.png    ugyanígy, oszloponként egy-egy szelet elölről hátrafelé
  petiole.png      levélnyél: a szárból ível fel a levél tövéhez
  spring_front.png, spring_back.png   a ritka ugratós levél (pink, arany szegéllyel
                   és fölfelé mutató nyilakkal): soronként egy szélesség, mint fent
  spring_coil.png  az ugratós levél alatti rugó, 3 állás: összenyomva, nyugalomban, kinyúlva
  leaf_extra.png   apró díszek a levelen: katica, babhüvely, virág, csiga, hernyó
  shoot.png        a vékony hajtás fonott szára (függőlegesen ismétlődik)
  shoot_base.png   törött cserepek ott, ahol a hajtás áttöri a háztetőt
  shoot_tank.png   a hajtás töve a laborban: felborult, törött lombik
  shoot_hole.png   törmelék ott, ahol a hajtás áttör egy födémet
  cloud_hole.png, cloud_hole_small.png   felszakadt felhőpamacsok a szár és a hajtás körül

Minden levél jobbra néz (a töve a bal szélén van); a bal oldaliakat a játék tükrözi.
"""
import math
import numpy as np
from PIL import Image
from px import Canvas, Ramp, RampScope, rgb, scaled
from bean import LEAF, LEAF_Y, STALK, STALK_D, GLASS, GOO, STEEL, braid, flower, leaf, pod, rubble, tendril, vine

_scope = RampScope()

LEAF_B = Ramp(['#1c5a4a', '#2a7d66', '#44a386', '#7cccae'], '#0e3329')      # kékeszöld levél
LEAF_D = Ramp(['#255f2a', '#3a8436', '#5aa848', '#93d06c'], '#12331a')      # sötétebb, lila erű levél
VEIN_P = Ramp(['#4f2a58', '#74407e', '#9a5ea6', '#c693cf'], '#2a1430')
TILE = Ramp(['#8c3826', '#b9533a', '#d06a48', '#e58a66'], '#4f1d14')        # törött tetőcserép
BUG = Ramp(['#a01c1c', '#d8322a', '#f05a40', '#ffb09a'], '#3a0e0e')
SHELL = Ramp(['#7a4a22', '#a86a30', '#d09a50', '#f0cc88'], '#3f2410')
SNAIL = Ramp(['#8a7a5a', '#b0a07a', '#d2c49c', '#efe6c8'], '#4a3f2a')
WORM = Ramp(['#8a9a1c', '#b4c62c', '#d8e84c', '#f4fa9c'], '#4a5210')
SPRING = Ramp(['#a01f62', '#d63a86', '#f56aa8', '#ffb0d0'], '#5a0f38')    # ugratós levél
GOLD = Ramp(['#b87a18', '#e8a828', '#ffd24a', '#fff2a0'], '#6a3f0a')
CLOUD = Ramp(['#a9c9e2', '#cfe3f2', '#ecf5fb', '#ffffff'], '#7fa9cc')
PLANK = Ramp(['#6e4626', '#94633a', '#b9814a', '#d9a86c'], '#3a2412')

# Ugyanezek a méretek a scripts/bean_leaf.gd állandói.
WIDTHS = [110, 130, 150, 180, 220]
LOOKS = [dict(r=LEAF, vein=None), dict(r=LEAF_Y, vein=None), dict(r=LEAF_B, vein=None), dict(r=LEAF_D, vein=VEIN_P)]
SHAPES = 3
CELL_W = 224
FRONT_H = 34
SURFACE = 2                 # ebben a sorban van a járószint (a főér teteje)
BACK_H = 10
BACK_SLICES = 7
TILT = 2                    # a hátsó szeletek ennyivel vannak egymás fölött
RIB = 3                     # a főér vastagsága: ott is ennyi látszik, ahol két levélke között rés van
MAX_FRONT = FRONT_H - SURFACE - 2


def prof(kind, u):
    """A levélke félszélessége (0..1) a hossza mentén. round: majdnem kör;
    heart: kerek váll a tövénél, aztán hegyes csúcsba fut."""
    if u <= 0.0 or u >= 1.0:
        return 0.0
    if kind == 'round':
        return (1.0 - (2.0 * u - 1.0) ** 2) ** 0.5
    return math.sin(math.pi * u ** 0.6) ** 0.58


def leaflet(x0, x1, kind, gap=None):
    n = x1 - x0
    depth = min(MAX_FRONT, max(13.0, n * (0.30 if kind == 'round' else 0.27)))
    return dict(x0=x0, x1=x1, kind=kind, depth=depth, gap=gap or float(max(10, min(17, round(n / 6.5)))))


def layout(wi, shape):
    """Egy levél levélkéi és a szélébe harapott lyukak: (levélkék, harapások).
    Egy harapás: (x, sugár), a levél elülső széléből hiányzik."""
    w = WIDTHS[wi]
    one = lambda kind: [leaflet(1, w, kind)]
    duo = [leaflet(1, int(w * 0.55), 'round'), leaflet(int(w * 0.45), w, 'heart')]
    trio = [leaflet(1, int(w * 0.38), 'round'), leaflet(int(w * 0.30), int(w * 0.72), 'round'), leaflet(int(w * 0.63), w, 'heart')]
    table = {
        0: [(one('heart'), []), (one('round'), []), (one('heart'), [(0.55, 7)])],
        1: [(one('heart'), []), (one('round'), [(0.3, 6)]), (duo, [])],
        2: [(one('round'), []), (duo, []), (one('heart'), [(0.38, 8), (0.7, 5)])],
        3: [(duo, []), (trio, []), (one('heart'), [])],
        4: [(trio, []), (duo, [(0.24, 8)]), (trio, [(0.5, 7)])],
    }
    parts, bites = table[wi][shape]
    return parts, [(int(w * f), r) for f, r in bites]


def column(parts, x):
    """Az x oszlopban: (elülső mélység képpontban, hátsó mélység 0..1, a levélke sorszáma)."""
    best, own = 0.0, -1
    for i, p in enumerate(parts):
        f = p['depth'] * prof(p['kind'], (x - p['x0']) / (p['x1'] - p['x0']))
        if f > best:
            best, own = f, i
    return best, best / MAX_FRONT, own


def vein_phase(p, x, k):
    """Az oldalerek a főértől a csúcs felé hajolva futnak a levél széléig; a
    visszaadott érték 0 az éren, és a következő érig nő."""
    return (x - p['x0'] - 5 - 0.5 * k - 0.026 * k * k) % p['gap']


def leaf_front(wi, shape, look):
    r, vr = look['r'], look['vein'] or look['r']
    w = WIDTHS[wi]
    parts, bites = layout(wi, shape)
    c = Canvas(CELL_W, FRONT_H)
    cols = [column(parts, x) for x in range(w + 1)]
    for x in range(1, w):
        f, _, own = cols[x]
        n = max(RIB, min(MAX_FRONT, int(round(f))))
        p = parts[max(own, 0)]
        for k in range(n):
            if any((x - bx) ** 2 + (k - cols[bx][0] - br * 0.25) ** 2 < br * br for bx, br in bites) and k >= RIB:
                continue
            q = k / n
            s = vein_phase(p, x, k)
            zone = 2 if q < 0.52 else 1                    # a levél a széle felé lehajlik, ott árnyékosabb
            if k == 0:
                col = r[3]
            elif k == 1:
                col = vr[2] if look['vein'] else r[3]
            elif k == 2:
                col = r[1] if n > RIB else r[0]
            elif own != cols[x - 1][2] and cols[x - 1][0] >= k:
                col = r[0]                                 # varrat két levélke között
            elif s < 1.0 and q < 0.9:
                col = vr[3] if zone == 2 else vr[2]
            elif s < 2.0 and zone == 2:
                col = r[1]                                 # az ér árnyéka
            else:
                col = r[zone]
            if k >= RIB:
                if k == n - 1:
                    col = r[0]
                elif k == n - 2 and col == r[2]:
                    col = r[1]
            c.a[SURFACE + k, x] = col
    # harmatcseppek
    for i, p in enumerate(parts):
        x = int(p['x0'] + (p['x1'] - p['x0']) * (0.42 if i % 2 else 0.6))
        k = int(cols[x][0] * 0.55)
        if c.a[SURFACE + k, x, 3] and k > 4:
            c.px(x, SURFACE + k, rgb('#f4fff8')); c.px(x + 1, SURFACE + k, r[3]); c.px(x, SURFACE + k + 1, r[3])
    c.outline(r.line, sel=False)
    # ahol mögötte ott a levél hátsó fele, a főér fölé nem kell körvonal
    for x in range(1, w):
        if cols[x][1] >= back_level(0):
            c.a[SURFACE - 1, x] = (0, 0, 0, 0)
    return c.image()


def back_level(j):
    """A j-edik hátsó szelet távolsága a főértől (0..1)."""
    return (j + 0.6) / BACK_SLICES


def leaf_back(wi, shape, look, j):
    """A főér mögötti fél j-edik szelete (0 = közvetlenül a főér mögött).
    Fent a levél napos színe, alatta a sötétebb fonák."""
    r, vr = look['r'], look['vein'] or look['r']
    w = WIDTHS[wi]
    parts, _ = layout(wi, shape)
    c = Canvas(CELL_W, BACK_H)
    cols = [column(parts, x) for x in range(w + 1)]
    here = [1 <= x < w and cols[x][1] >= back_level(j) for x in range(w + 1)]
    behind = [1 <= x < w and cols[x][1] >= back_level(j + 1) for x in range(w + 1)]
    kb = (j + 1) * TILT + 2
    for x in range(1, w):
        if not here[x]:
            continue
        own = cols[x][2]
        p = parts[own]
        s = vein_phase(p, x, kb)
        end = not here[x - 1] or not here[x + 1] or own != cols[x - 1][2]
        for y in range(BACK_H):
            if end or y == BACK_H - 1:
                col = r.line
            elif y >= BACK_H - 3:
                col = r[1] if s < 1.5 else r[0]
            elif s < 1.0:
                col = vr[3]
            else:
                col = r[2]
            c.a[y, x] = col
        if not behind[x]:                                  # itt a levél széle látszik
            c.a[0, x] = r.line
            if not end:
                c.a[1, x] = r[3]
    return c.image()


def fronts():
    rows = len(LOOKS) * SHAPES * len(WIDTHS)
    out = Image.new('RGBA', (CELL_W, FRONT_H * rows), (0, 0, 0, 0))
    for li, look in enumerate(LOOKS):
        for sh in range(SHAPES):
            for wi in range(len(WIDTHS)):
                out.paste(leaf_front(wi, sh, look), (0, ((li * SHAPES + sh) * len(WIDTHS) + wi) * FRONT_H))
    return out


def backs():
    rows = len(LOOKS) * SHAPES * len(WIDTHS)
    out = Image.new('RGBA', (CELL_W * BACK_SLICES, BACK_H * rows), (0, 0, 0, 0))
    for li, look in enumerate(LOOKS):
        for sh in range(SHAPES):
            for wi in range(len(WIDTHS)):
                for j in range(BACK_SLICES):
                    out.paste(leaf_back(wi, sh, look, j), (j * CELL_W, ((li * SHAPES + sh) * len(WIDTHS) + wi) * BACK_H))
    return out


# Az ugratós levél: SPRING_WIDTHS ugyanaz, mint a scripts/bean_leaf.gd SPRING_WIDTHS.
SPRING_LOOK = dict(r=SPRING, vein=None)
SPRING_WIDTHS = 3           # a három legrövidebb szélességben készül
SPRING_FORMS = [1, 0, 0]    # szélességenként a levél formája (layout)
COIL_W, COIL_H = 30, 60


def spring_front(wi):
    """Az ugratós levél eleje: arany szegély és fölfelé mutató nyilak."""
    w = WIDTHS[wi]
    shape = SPRING_FORMS[wi]
    im = np.array(leaf_front(wi, shape, SPRING_LOOK))
    parts, _ = layout(wi, shape)
    depth = [max(RIB, min(MAX_FRONT, int(round(column(parts, x)[0])))) for x in range(w)]
    for x in range(1, w):
        n = depth[x]
        if n > RIB + 4:                                    # a szegély követi a levél ívét
            for k, col in ((n - 1, GOLD[0]), (n - 2, GOLD[1]), (n - 3, GOLD[2])):
                im[SURFACE + k, x] = col
        im[SURFACE, x] = GOLD[3]
        im[SURFACE + 1, x] = GOLD[2]
    mid = w // 2
    for cx in (mid - 30, mid, mid + 30):                   # dupla nyíl, a középső nagyobb
        size = 8 if cx == mid else 6
        for top in (6, 13):
            for d in range(-size, size + 1):
                for t in range(4):
                    y = top + abs(d) + t
                    if 0 <= cx + d < w and y < depth[cx + d] - 4:
                        im[SURFACE + y, cx + d] = GOLD[3] if t < 2 else (GOLD[2] if t == 2 else SPRING[0])
    return Image.fromarray(im)


def spring_coil(turns_h):
    """Csavarodó kacs-rugó, turns_h képpont hosszan; a teteje a levél mögé bújik."""
    c = Canvas(COIL_W, COIL_H)
    cx, turns = COIL_W / 2, 4
    steps = 240
    for front in (False, True):                            # előbb a hátsó, aztán az elülső ívek
        for i in range(steps):
            a = i / steps * turns * math.tau
            if (math.sin(a) >= 0) != front:
                continue
            rad = 9.5 - 3.0 * i / steps
            x = cx + math.cos(a) * rad
            y = 2 + turns_h * i / steps + math.sin(a) * 1.6
            ramp = GOLD if front else STALK_D
            c.fill(c.ellipse(x, y, 1.7, 1.7), ramp[1])
            if front:
                c.px(int(x), int(y - 1), ramp[3] if math.cos(a) < 0.3 else ramp[2])
    c.outline(GOLD.line, sel=False)
    return c.image()


def spring_sheets():
    front = Image.new('RGBA', (CELL_W, FRONT_H * SPRING_WIDTHS), (0, 0, 0, 0))
    back = Image.new('RGBA', (CELL_W * BACK_SLICES, BACK_H * SPRING_WIDTHS), (0, 0, 0, 0))
    for wi in range(SPRING_WIDTHS):
        front.paste(spring_front(wi), (0, wi * FRONT_H))
        for j in range(BACK_SLICES):
            back.paste(leaf_back(wi, SPRING_FORMS[wi], SPRING_LOOK, j), (j * CELL_W, wi * BACK_H))
    coil = Image.new('RGBA', (COIL_W * 3, COIL_H), (0, 0, 0, 0))
    for i, h in enumerate((38, 46, 54)):
        coil.paste(spring_coil(h), (i * COIL_W, 0))
    return {'spring_front.png': front, 'spring_back.png': back, 'spring_coil.png': coil}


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
    cells = []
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
    cells.append(c)
    # lelógó babhüvelyek
    c = Canvas(cell, cell)
    vine(c, [(11, 0), (11, 4)], 0.9)
    pod(c, 8, 3, 13, math.pi / 2 + 0.2)
    pod(c, 14, 3, 16, math.pi / 2 - 0.12)
    c.outline()
    cells.append(c)
    # fehér babvirágok
    c = Canvas(cell, cell)
    vine(c, [(11, 0), (9, 6)], 0.7)
    vine(c, [(11, 1), (15, 10)], 0.7)
    flower(c, 8, 8, 3.4)
    flower(c, 15, 13, 3.0)
    c.outline()
    cells.append(c)
    # csiga
    c = Canvas(cell, cell)
    body = c.capsule(5, 15, 17, 15, 2.2, 1.8) | c.capsule(16, 15, 18, 10, 1.6, 1.3)
    c.ball(body, 11, 14, 9, 3.5, SNAIL)
    c.pxs([(17, 7), (19, 7)], SNAIL.line); c.pxs([(17, 8), (19, 8)], SNAIL[2])
    c.px(18, 11, rgb('#2a2024'))
    sh = c.ellipse(9.5, 10, 5.4, 5.0)
    c.ball(sh, 9.5, 10, 5.6, 5.2, SHELL)
    for i in range(22):                                    # a ház csigavonala
        a = i * 0.55
        rr = 4.2 - i * 0.18
        c.dot(9.5 + math.cos(a) * rr, 10.5 + math.sin(a) * rr, SHELL[0])
    c.outline()
    cells.append(c)
    # hernyó
    c = Canvas(cell, cell)
    for i, (x, y) in enumerate(((4, 14), (7.5, 12.5), (11, 12), (14.5, 12.8), (18, 14))):
        m = c.ellipse(x, y, 2.6, 2.8)
        c.ball(m, x, y, 2.8, 3.0, WORM)
        if i % 2:
            c.px(int(x), int(y) + 1, WORM[0])
    c.px(19, 13, rgb('#2a2024')); c.pxs([(19, 10), (20, 9)], WORM.line)
    c.outline(WORM.line, sel=False)
    cells.append(c)
    out = Image.new('RGBA', (cell * len(cells), cell), (0, 0, 0, 0))
    for i, c in enumerate(cells):
        out.paste(c.image(), (cell * i, 0))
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


def shoot_tank():
    """A hajtás töve a laborban: szétrepedt kis üvegtartály. A hajtás (13 logikai
    képpont széles) a kép felső szélének közepén lép ki; kétszeres felbontású."""
    w, h = 44, 36
    c = Canvas(w, h)
    cx = w / 2
    ped = c.poly([(8, h - 5), (w - 8, h - 5), (w - 5, h), (5, h)])
    c.tube(ped, cx, h - 7, cx, h + 2, 19, STEEL, thr=(0.3, 0.5, 0.8))
    c.fill(c.rect(8, h - 6, w - 8, h - 5), STEEL[3])
    for x in range(10, w - 8, 6):                          # sárga veszélycsík
        c.fill(c.poly([(x, h - 4), (x + 3, h - 4), (x + 1.5, h - 1), (x - 1.5, h - 1)]) & ped, rgb('#f2c230'))
    goo = c.ellipse(9, h - 5.5, 6, 1.8) | c.ellipse(w - 10, h - 5, 5, 1.6) | c.capsule(5, h - 5, 4, h - 1, 1.4, 1.0)
    c.ball(goo, cx, h - 7, 20, 6, GOO, thr=(0.25, 0.45, 0.7))
    jar = c.poly([(10, h - 5), (10, 19), (13, 14), (16, 18), (19, 11), (cx, 16), (26, 12), (29, 18), (32, 13), (34, 20), (34, h - 5)])
    c.a[jar] = (190, 232, 240, 120)
    liquid = jar & c.rect(0, h - 13, w, h)
    c.ball(liquid, cx, h - 9, 16, 9, GOO, thr=(0.3, 0.52, 0.8))
    for (bx, by, br) in ((15, h - 9, 1.1), (29, h - 8, 1.2), (22, h - 11, 0.8)):
        c.fill(c.ellipse(bx, by, br, br), GOO[3]); c.dot(bx - 0.3, by - 0.3, rgb('#ffffff'))
    c.fill(c.edge_of(jar, ((0, -1), (-1, 0), (1, 0))), GLASS[2])
    c.vl(11.5, 21, h - 7, GLASS[3])
    for (pa, pb) in (((16, 18), (14, 25)), ((29, 18), (31, 26)), ((14, 25), (17, 29))):
        c.line(pa[0], pa[1], pb[0], pb[1], GLASS[3])
    for pts, r in (([(cx - 2, 24), (cx - 7, 28), (cx - 12, h - 6), (cx - 18, h - 2)], 1.8),
                   ([(cx + 2, 24), (cx + 6, 28), (cx + 11, h - 7), (cx + 18, h - 2)], 1.8),
                   ([(cx, 25), (cx - 1, 30), (cx + 2, h - 2)], 1.5)):
        vine(c, pts, r, 0.7, STALK_D)
    tr = np.array(shoot())                                 # a fonott hajtás folytatódik le a tartályba
    k = c.k
    rows = min(int(25 * k), tr.shape[0])
    x_off = int(cx * k) - tr.shape[1] // 2
    seg = tr[:rows]
    dst = c.a[:rows, x_off:x_off + tr.shape[1]]
    dst[seg[:, :, 3] > 0] = seg[seg[:, :, 3] > 0]
    for pts, r in (([(cx - 3.5, 23), (cx - 4.5, 27)], 2.0), ([(cx + 3.5, 23), (cx + 4.5, 27)], 2.0), ([(cx, 24), (cx, 28)], 2.2)):
        vine(c, pts, r, 1.5, STALK)
    leaf(c, cx - 5, 17, 10, math.pi + 0.35, LEAF)
    leaf(c, cx + 5, 15, 9, -0.4, LEAF_Y)
    tendril(c, cx + 6, 21, 1, 3.0)
    c.outline()
    for (sx, sy) in ((3, h - 1), (6, h - 2.5), (w - 4, h - 1), (w - 7, h - 2.5)):
        c.dot(sx, sy, GLASS[3]); c.dot(sx + 0.5, sy, GLASS[1])
    return c.image()


def shoot_hole():
    """Feltört födém a hajtás körül: törmelék és felszakadt padlódeszkák (kétszeres felbontású)."""
    w, h = 32, 11
    c = Canvas(w, h)
    rubble(c, 1, w - 1, h, seed=6, size=2.6)
    for (x, ang, ln, wd) in ((5, -0.75, 8, 1.8), (w - 5, 0.7, 8, 1.8)):
        ca, sa = math.sin(ang), -math.cos(ang)
        nx, ny = -sa, ca
        x1, y1 = x + ca * ln, h - 1 + sa * ln
        m = c.poly([(x - nx * wd, h - 1 - ny * wd), (x + nx * wd, h - 1 + ny * wd),
                    (x1 + nx * wd, y1 + ny * wd), (x1 + ca * 2.0, y1 + sa * 2.0), (x1 - nx * wd, y1 - ny * wd)])
        c.tube(m, x, h - 1, x1, y1, wd * 1.6, PLANK, thr=(0.25, 0.5, 0.8))
        c.line(x, h - 1, x1, y1, PLANK[1], mask=m)
    rubble(c, 4, w - 4, h, seed=9, size=2.2)
    c.outline()
    return c.image()


def cloud_hole(w, gap):
    """Felszakadt felhő a szár körül: kétoldalt feltolt, a szár felé árnyékos
    pamacsok, fölöttük leszakadt foszlányok, elöl alacsony pamacsok a szár
    tövén; középen (gap szélesen) a szár látszik."""
    h = 34
    c = Canvas(w, h)
    cx = w / 2
    base = h - 8
    m = np.zeros(c.a.shape[:2], bool)
    tear = np.zeros_like(m)                                # a szakadás belső, árnyékos oldala
    edge = np.zeros_like(m)                                # ... és annak a széle
    arcs = np.zeros_like(m)                                # a gomolyok alsó árnyéka
    bits = np.zeros_like(m)                                # leszakadt foszlányok
    for side in (-1, 1):
        g = np.zeros_like(m)
        x = cx + side * (gap * 0.5 + 5)
        for (dx, dy, rx, ry) in ((0, -6, 8, 9), (10, -3, 8, 7), (19, 0, 7, 5), (26, 2, 6, 4)):
            ex, ey = x + side * dx, base + dy
            g |= c.ellipse(ex, ey, rx, ry)
            arcs |= c.ellipse(ex + side, ey + ry * 0.5, rx * 0.8, ry * 0.5) & ~c.ellipse(ex, ey + ry * 0.2, rx * 0.85, ry * 0.55)
        x0, x1 = sorted((cx + side * gap * 0.5, x + side * 30))
        g |= c.rect(x0, base, x1, h)
        tear |= g & ~np.roll(g, side * 3 * c.k, axis=1)
        edge |= g & ~np.roll(g, side * c.k, axis=1)
        m |= g
        bits |= c.ellipse(x + side * 3, base - 20, 3.5, 2.2) | c.ellipse(x + side * 13, base - 15, 2.5, 1.6)
    front = np.zeros_like(m)
    for i in range(int(gap // 6) + 1):                     # elöl alacsony pamacsok a szár tövén
        front |= c.ellipse(cx - gap * 0.5 + 3 + i * 6, h - 5 + (i % 2), 4.5, 3.5)
    c.fill(m | front | bits, CLOUD[3])
    c.fill(arcs & m, CLOUD[2])
    c.fill(tear, CLOUD[1])
    c.fill(edge, CLOUD[0])
    low = np.zeros_like(bits)
    low[:-c.k, :] = bits[c.k:, :]
    c.fill(bits & ~low, CLOUD[2])
    c.fill(front & ~m & c.rect(0, h - 3, w, h), CLOUD[2])
    return c.image()


def build_all():
    """{fájlnév: kép} az assets/bean/ mappába."""
    with _scope:
        with scaled(2):
            small = {'shoot_tank.png': shoot_tank(), 'shoot_hole.png': shoot_hole()}
        return {
            'leaf_front.png': fronts(),
            'leaf_back.png': backs(),
            **spring_sheets(),
            'petiole.png': petiole(),
            'leaf_extra.png': extras(),
            'shoot.png': shoot(),
            'shoot_base.png': shoot_base(),
            'cloud_hole.png': cloud_hole(116, 40),
            'cloud_hole_small.png': cloud_hole(96, 18),
            **small,
        }


_scope.close()
