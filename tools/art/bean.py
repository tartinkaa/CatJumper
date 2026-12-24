"""Az égig érő paszuly: a 8. emeleti laborból (egy félresikerült kísérletből)
nő ki, átnövi a fölötte lévő emeleteket és a háztetőt, és a felhők fölé ér.

Itt vannak a növény közös rajzolói (szár, levél, kacs, hüvely, virág), amiket
a felső emeletek szobái és kaparófái is használnak, és a paszuly saját képei
az assets/bean/ mappába:

  trunk.png      a vastag, fonott szár függőlegesen ismétlődő darabja
  leaf0..2.png   nagy levelek rövid szárral (a szár bal széle a tövük)
  pods.png       lógó babhüvelyek
  base.png       a szár töve: a szétrepedt kísérleti tartály
  hole.png       törmelék ott, ahol a szár áttöri a födémet
  runner0..3.png a falon végigfutó indák (vízszintesen ismétlődnek; a 3. gyér, gyökérszerű)
  riser0..1.png  két futóindát összekötő, függőleges inda (egy faltömb magas)
  curtain.png    a mennyezet alatti futóindáról lelógó indafüggöny
  climber.png    a padlóról az első futóindáig felkúszó inda
  clump.png      egy futóindán ülő levélcsomó virágokkal
  stem.png, tip.png  vékony összekötő inda (függőlegesen ismétlődik) és a hajtáscsúcsa
  wrap.png       a kaparófák oszlopára tekeredő inda (függőlegesen ismétlődik)
  drape.png      a kaparófa-lapokról lelógó indák (3 db, 24x22-es cellák)
"""
import math
import numpy as np
from PIL import Image
from px import Canvas, Ramp, RampScope, rgb, scaled

_scope = RampScope()

STALK = Ramp(['#2c6a2a', '#44933a', '#66b94c', '#9bdc74'], '#163a18')
STALK_D = Ramp(['#1f4f22', '#2f7030', '#479040', '#6bb25a'], '#102a13')      # a hátul futó szárak
LEAF = Ramp(['#1f6a34', '#2f8f47', '#4db55c', '#86d78a'], '#103a1c')
LEAF_Y = Ramp(['#4c7a22', '#74a530', '#9cc948', '#cfe98a'], '#2a4512')      # fiatal, sárgászöld levél
POD = Ramp(['#4d8427', '#72ad38', '#9bd052', '#c9ee8c'], '#27470f')
PETAL = Ramp(['#c9b8d8', '#e6daf0', '#f8f2fc', '#ffffff'], '#6f5a86')
GLASS = Ramp(['#7fb3c4', '#a8d3de', '#cfeaf0', '#f2fcff'], '#3c6472')
GOO = Ramp(['#2f8a1f', '#55b82c', '#8ee04a', '#d2ff8a'], '#174d10')
STEEL = Ramp(['#5c6670', '#87929c', '#b5bfc8', '#e4eaef'], '#2a3138')
RUBBLE = Ramp(['#5d564e', '#857c70', '#aca294', '#d0c7b8'], '#2f2a25')
SOIL = Ramp(['#3a2618', '#553a24', '#735234', '#94704a'], '#1f140c')


# ---------------------------------------------------------------- közös rajzolók

def leaf(c, x, y, length, ang, ramp=LEAF, veins=True, width=0.36):
    """Bablevél: a (x, y) tőből ang irányba nő, hegyes csúccsal, erezettel.
    Visszaadja a maszkját."""
    ca, sa = math.cos(ang), math.sin(ang)
    cx, cy = x + ca * length * 0.46, y + sa * length * 0.46
    body = c.ellipse(cx, cy, length * 0.47, length * width, ang)
    nx, ny = -sa, ca
    wt = length * width * 0.72
    tip = c.poly([(x + ca * length * 0.62 + nx * wt, y + sa * length * 0.62 + ny * wt),
                  (x + ca * length * 1.04, y + sa * length * 1.04),
                  (x + ca * length * 0.62 - nx * wt, y + sa * length * 0.62 - ny * wt)])
    m = body | tip
    c.ball(m, cx, cy, length * 0.62, length * width * 1.5, ramp, ang=ang, thr=(0.26, 0.5, 0.82))
    c.line(x + ca * length * 0.08, y + sa * length * 0.08, x + ca * length * 0.95, y + sa * length * 0.95, ramp[0], mask=m)
    if veins and length >= 7:
        n = 2 if length < 12 else 3
        for i in range(n):
            t = 0.28 + 0.2 * i
            bx, by = x + ca * length * t, y + sa * length * t
            for side in (-1, 1):
                a2 = ang + side * 0.9
                ln = length * width * 0.85
                c.line(bx, by, bx + math.cos(a2) * ln, by + math.sin(a2) * ln, ramp[1], mask=m)
    return m


def vine(c, pts, r0, r1=None, ramp=STALK):
    """Inda vagy szár a pontok mentén, hengeres árnyalással. Visszaadja a maszkját."""
    if r1 is None:
        r1 = r0
    n = len(pts) - 1
    total = np.zeros(c.a.shape[:2], bool)
    for i in range(n):
        ra = r0 + (r1 - r0) * i / n
        rb = r0 + (r1 - r0) * (i + 1) / n
        (xa, ya), (xb, yb) = pts[i], pts[i + 1]
        m = c.capsule(xa, ya, xb, yb, ra, rb)
        if max(ra, rb) >= 1.2:
            c.tube(m, xa, ya, xb, yb, max(ra, rb), ramp)
        else:
            c.fill(m, ramp[2])
        total |= m
    if max(r0, r1) < 1.2:
        c.rim(total, hi=ramp[3], lo=ramp[1])
    return total


def tendril(c, x, y, direction=1, size=3.0, color=None):
    """Kacs: egy valódi képpont vastag, bepöndörödő spirál."""
    color = color or STALK[1]
    pts = []
    for i in range(15):
        t = i / 14.0
        a = t * 3.6 * math.pi
        r = size * (1 - t * 0.82)
        pts.append((x + direction * (t * size * 1.1 + math.sin(a) * r * 0.55), y - t * size * 0.4 - (1 - math.cos(a)) * r * 0.5))
    c.polyline(pts, color)


def pod(c, x, y, length, ang=math.pi / 2, ramp=POD):
    """Babhüvely a (x, y) kocsánytól ang irányba lógva, kidudorodó szemekkel."""
    ca, sa = math.cos(ang), math.sin(ang)
    x1, y1 = x + ca * length, y + sa * length
    m = c.capsule(x + ca * 1.0, y + sa * 1.0, x1, y1, length * 0.13 + 0.6, length * 0.07 + 0.3)
    c.tube(m, x, y, x1, y1, length * 0.17 + 0.6, ramp)
    for i in range(max(2, int(length // 3))):
        t = 0.24 + i * (0.6 / max(1, int(length // 3) - 1 or 1))
        bx, by = x + ca * length * t, y + sa * length * t
        b = c.ellipse(bx, by, length * 0.1 + 0.45, length * 0.1 + 0.45) & m
        c.fill(c.edge_of(b, ((0, 1), (1, 0))), ramp[1])
        c.dot(bx - 0.4, by - 0.4, ramp[3])
    return m


def flower(c, x, y, r=2.2):
    """Fehér babvirág sárga közepével."""
    m = np.zeros(c.a.shape[:2], bool)
    for i in range(5):
        a = -math.pi / 2 + i * 2 * math.pi / 5
        m |= c.ellipse(x + math.cos(a) * r * 0.62, y + math.sin(a) * r * 0.62, r * 0.6, r * 0.6)
    c.ball(m, x, y, r * 1.5, r * 1.5, PETAL, thr=(0.2, 0.42, 0.7))
    c.fill(c.ellipse(x, y, r * 0.36, r * 0.36), rgb('#f6c93f'))
    return m


def rubble(c, x0, x1, y, seed=1, ramp=RUBBLE, size=3.0):
    """Törmelékkupac az y talpvonalon x0 és x1 között."""
    rnd = np.random.default_rng(seed)
    n = int((x1 - x0) / (size * 0.9))
    for i in range(n):
        cx = x0 + (i + 0.5) * (x1 - x0) / n + rnd.uniform(-1, 1)
        hump = 1.0 - abs((cx - (x0 + x1) / 2) / ((x1 - x0) / 2 + 0.01)) ** 1.6
        for layer in range(1 + int(hump * 2.2)):
            w = rnd.uniform(0.7, 1.3) * size
            h = rnd.uniform(0.5, 0.9) * size
            cy = y - h / 2 - layer * size * 0.62
            ang = rnd.uniform(-0.5, 0.5)
            m = c.ellipse(cx + rnd.uniform(-1, 1), cy, w / 2 + 0.3, h / 2 + 0.2, ang) & c.rect(0, 0, c.w, y)
            c.ball(m, cx, cy, w * 0.7, h * 0.8, ramp, thr=(0.3, 0.5, 0.8))


# ---------------------------------------------------------------- a szár

def braid(w, h, strands, radius, amp, ramp=STALK, back=STALK_D, twist=1.0, nicks=True):
    """Fonott szár függőlegesen ismétlődő darabja, valódi képpontokban.
    strands db szál csavarodik egymás köré; ami éppen hátul fut, sötétebb."""
    a = np.zeros((h, w, 4), np.uint8)
    thr = (0.30, 0.52, 0.86)
    ln = math.sqrt(0.42 ** 2 + 0.72 ** 2 + 0.55 ** 2)
    for y in range(h):
        info = []
        for i in range(strands):
            th = 2 * math.pi * twist * (y + 0.5) / h + i * 2 * math.pi / strands
            info.append((math.cos(th), w / 2 + amp * math.sin(th), i))
        for x in range(w):
            best = None
            for z, cx, i in info:
                d = (x + 0.5 - cx) / radius
                if abs(d) <= 1.0 and (best is None or z > best[0]):
                    best = (z, d, i)
            if best is None:
                continue
            z, d, i = best
            if abs(d) > 0.84:
                a[y, x] = ramp.line
                continue
            L = ((d * -0.42 + math.sqrt(max(0.0, 1 - d * d)) * 0.55) / ln + 1) / 2
            idx = int(np.digitize(L, thr))
            r = back if z < -0.25 else ramp
            if nicks and (y * 3 + i * 11 + int(d * 4)) % 23 == 0 and abs(d) < 0.6:
                idx -= 1                                   # apró rücskök a száron
            a[y, x] = r[idx]
    return Image.fromarray(a, 'RGBA')


def trunk():
    """A vastag szár: három egymásba fonódó ág (52x96, függőlegesen ismétlődik)."""
    return braid(52, 96, 3, 9.5, 12.5)


def leaf_sprite(kind):
    """Nagy levél rövid szárral; a szár töve a kép bal szélének közepén van."""
    if kind == 0:
        c = Canvas(34, 22)
        vine(c, [(0, 11), (5, 10.5), (9, 9.5)], 1.3, 1.0)
        leaf(c, 8, 9.5, 24, -0.12, LEAF)
        leaf(c, 6, 11.5, 11, 0.95, LEAF_Y)
    elif kind == 1:
        c = Canvas(30, 26)
        vine(c, [(0, 13), (4, 13), (8, 15)], 1.3, 1.0)
        leaf(c, 7, 15, 21, 0.32, LEAF)
        leaf(c, 5, 12, 13, -0.85, LEAF)
        tendril(c, 4, 11, 1, 3.5)
    else:
        c = Canvas(26, 20)
        vine(c, [(0, 10), (4, 9.5), (7, 8.5)], 1.2, 0.9)
        leaf(c, 6, 8.5, 18, -0.28, LEAF_Y)
        tendril(c, 3, 12, 1, 3.0)
    c.outline()
    return c


def pods():
    """Három lelógó babhüvely egy kocsányon."""
    c = Canvas(24, 28)
    vine(c, [(12, 0), (12, 4)], 0.9)
    vine(c, [(12, 3), (5, 7)], 0.7)
    vine(c, [(12, 3), (19, 6)], 0.7)
    pod(c, 4.5, 7, 14, math.pi / 2 + 0.12)
    pod(c, 19.5, 6, 11, math.pi / 2 - 0.15)
    pod(c, 12, 4, 21, math.pi / 2)
    leaf(c, 12, 2, 7, -0.5, LEAF_Y, veins=False)
    c.outline()
    return c


def base():
    """A paszuly töve: a szétrepedt kísérleti tartály a labor padlóján.
    A szár (26 logikai px széles) a kép felső szélének közepén lép ki."""
    w, h = 70, 62
    c = Canvas(w, h)
    cx = w / 2
    # acél talapzat
    ped = c.poly([(12, h - 9), (w - 12, h - 9), (w - 8, h), (8, h)])
    c.tube(ped, cx, h - 12, cx, h + 3, 30, STEEL, thr=(0.3, 0.5, 0.8))
    c.fill(c.rect(11, h - 10, w - 11, h - 8), STEEL[3])
    for x in range(14, w - 12, 8):                         # sárga-fekete veszélycsík
        st = c.poly([(x, h - 6), (x + 4, h - 6), (x + 2, h - 1.5), (x - 2, h - 1.5)]) & ped
        c.fill(st, rgb('#f2c230'))
    # kiömlött zöld lötty a talapzaton és a padlón
    goo = c.ellipse(15, h - 8.5, 9, 2.4) | c.ellipse(w - 16, h - 7.5, 7, 2.0) | c.capsule(9, h - 8, 7, h - 1, 2.0, 1.4)
    c.ball(goo, cx, h - 10, 34, 8, GOO, thr=(0.25, 0.45, 0.7))
    # üvegtartály: alul ép, felül szilánkosra törve
    jar = c.poly([(15, h - 9), (15, 30), (19, 22), (24, 27), (28, 17), (33, 25), (cx, 20), (39, 26), (43, 16), (47, 26), (52, 21), (55, 30), (55, h - 9)])
    c.a[jar] = (190, 232, 240, 120)
    liquid = jar & c.rect(0, h - 22, w, h)
    c.ball(liquid, cx, h - 14, 26, 14, GOO, thr=(0.3, 0.52, 0.8))
    for (bx, by, br) in ((22, h - 14, 1.4), (30, h - 18, 1.0), (45, h - 13, 1.6), (50, h - 19, 0.9), (26, h - 19, 0.7)):
        c.fill(c.ellipse(bx, by, br, br), GOO[3]); c.dot(bx - 0.3, by - 0.3, rgb('#ffffff'))
    edge = c.edge_of(jar, ((0, -1), (-1, 0), (1, 0)))
    c.fill(edge, GLASS[2])
    c.vl(17, 34, h - 11, GLASS[3]); c.vl(18.5, 38, h - 16, (255, 255, 255, 140))
    for (pa, pb) in (((24, 27), (22, 40)), ((33, 25), (36, 37)), ((47, 26), (49, 39)), ((22, 40), (27, 46)), ((49, 39), (44, 47))):
        c.line(pa[0], pa[1], pb[0], pb[1], GLASS[3])       # repedések az üvegen
    # gyökerek: szétfeszítik a tartályt és a talapzatra kúsznak
    for pts, r in (([(cx - 3, 40), (cx - 10, 46), (cx - 17, h - 10), (cx - 26, h - 5), (cx - 31, h - 1)], 2.6),
                   ([(cx + 3, 40), (cx + 9, 45), (cx + 15, h - 12), (cx + 25, h - 6), (cx + 31, h - 2)], 2.6),
                   ([(cx, 42), (cx - 2, 50), (cx + 3, h - 6), (cx + 1, h - 1)], 2.2)):
        vine(c, pts, r, 0.9, STALK_D)
    # a kibújó szár: a fonott szár (trunk.png) folytatódik lefelé a tartályba,
    # így a fölé illesztett szárdarabbal pontosan összeér
    tr = np.array(trunk())
    k = c.k
    rows = min(int(43 * k), tr.shape[0])
    x_off = int(cx * k) - tr.shape[1] // 2
    seg = tr[:rows]
    dst = c.a[:rows, x_off:x_off + tr.shape[1]]
    dst[seg[:, :, 3] > 0] = seg[seg[:, :, 3] > 0]
    for pts, r in (([(cx - 7, 40), (cx - 9, 45)], 3.4), ([(cx + 7, 40), (cx + 9, 45)], 3.4), ([(cx, 41), (cx, 47)], 3.6)):
        vine(c, pts, r, 2.4, STALK)
    leaf(c, cx - 9, 27, 15, math.pi + 0.35, LEAF)
    leaf(c, cx + 9, 24, 13, -0.4, LEAF_Y)
    tendril(c, cx + 11, 34, 1, 4.0)
    tendril(c, cx - 11, 37, -1, 3.5)
    c.outline()
    # üvegszilánkok a padlón
    for (sx, sy) in ((5, h - 1), (9, h - 2.5), (w - 6, h - 1), (w - 10, h - 3), (61, h - 1)):
        c.dot(sx, sy, GLASS[3]); c.dot(sx + 0.5, sy, GLASS[1])
    return c


def hole():
    """Feltört födém: törmelék és padlódarabok a szár körül (a szár előtt-mögött)."""
    w, h = 50, 14
    c = Canvas(w, h)
    rubble(c, 1, w - 1, h, seed=5, size=3.2)
    plank = Ramp(['#6e4626', '#94633a', '#b9814a', '#d9a86c'], '#3a2412')
    for (x, ang, ln, wd) in ((6, -0.75, 11, 2.2), (w - 7, 0.7, 11, 2.2), (15, -0.35, 8, 1.8), (w - 16, 0.4, 8, 1.8)):
        ca, sa = math.sin(ang), -math.cos(ang)             # a deszka iránya (felfelé, kifelé dőlve)
        nx, ny = -sa, ca
        x1, y1 = x + ca * ln, h - 1 + sa * ln
        m = c.poly([(x - nx * wd, h - 1 - ny * wd), (x + nx * wd, h - 1 + ny * wd),
                    (x1 + nx * wd, y1 + ny * wd), (x1 + ca * 2.5, y1 + sa * 2.5), (x1 - nx * wd, y1 - ny * wd)])
        c.tube(m, x, h - 1, x1, y1, wd * 1.6, plank, thr=(0.25, 0.5, 0.8))
        c.line(x, h - 1, x1, y1, plank[1], mask=m)
    rubble(c, 4, w - 4, h, seed=8, size=2.6)
    c.outline()
    return c


# ---------------------------------------------------------------- a falat benövő indák

def creeper(kind):
    """A futóindákhoz kapcsolódó részek: 'curtain', 'climber' vagy 'clump'."""
    if kind == 'curtain':
        # a mennyezetről lelógó indafüggöny
        c = Canvas(68, 62)
        rnd = np.random.default_rng(3)
        for i, (x, ln) in enumerate(((14, 40), (23, 58), (32, 30), (39, 50), (48, 36), (55, 22))):
            pts = [(x, -5)]
            for k in range(1, 6):
                pts.append((x + math.sin(k * 1.3 + i) * 2.2, ln * k / 5))
            vine(c, pts, 1.0, 0.6, STALK if i % 2 else STALK_D)
            for k in range(1, 5):
                px_, py_ = pts[k]
                side = 1 if (k + i) % 2 else -1
                leaf(c, px_, py_, 6 + rnd.integers(0, 4), (0.5 if side > 0 else math.pi - 0.5) + rnd.uniform(-0.3, 0.3),
                     LEAF if (k + i) % 3 else LEAF_Y, veins=False)
            if i in (1, 3):
                pod(c, pts[-1][0], pts[-1][1] - 1, 8)
        flower(c, 32, 31, 2.2)
    elif kind == 'climber':
        # a padlóról felkúszó inda
        c = Canvas(52, 70)
        main = [(26, 70), (23, 58), (28, 46), (21, 34), (27, 22), (23, 10), (26, 2)]
        vine(c, main, 2.2, 0.9)
        vine(c, [(28, 46), (35, 40), (39, 30), (36, 22)], 1.2, 0.6)
        vine(c, [(21, 34), (14, 28), (12, 18)], 1.1, 0.6)
        for (x, y, ln, ang, r) in ((23, 58, 11, math.pi + 0.4, LEAF), (28, 46, 10, 0.5, LEAF_Y), (39, 30, 10, -0.3, LEAF),
                                   (12, 18, 10, -math.pi / 2 - 0.5, LEAF), (27, 22, 9, 0.2, LEAF), (23, 10, 9, math.pi - 0.2, LEAF_Y),
                                   (26, 3, 8, -math.pi / 2, LEAF), (14, 28, 8, math.pi - 0.3, LEAF_Y), (36, 22, 7, -1.1, LEAF_Y)):
            leaf(c, x, y, ln, ang, r, veins=ln >= 10)
        tendril(c, 35, 40, 1, 3.5)
        tendril(c, 21, 46, -1, 3.0)
    else:
        # sűrű levélcsomó virágokkal
        c = Canvas(46, 40)
        vine(c, [(23, 40), (21, 30), (24, 20)], 1.8, 1.0)
        rnd = np.random.default_rng(9)
        for i in range(13):
            a = -math.pi / 2 + (i - 6) * 0.42 + rnd.uniform(-0.15, 0.15)
            ln = 11 + rnd.integers(0, 6)
            ox, oy = 23 + math.cos(a) * 3, 21 + math.sin(a) * 3
            leaf(c, ox, oy, ln, a, LEAF if i % 3 else LEAF_Y, veins=ln >= 12)
        flower(c, 18, 15, 2.4)
        flower(c, 29, 11, 2.0)
        flower(c, 26, 23, 1.8)
        tendril(c, 34, 24, 1, 4.0)
        tendril(c, 12, 26, -1, 3.5)
    c.outline()
    return c


# A falon minden inda egyetlen hálóhoz tartozik: emeletenként négy futóinda megy
# végig vízszintesen (a padló mentén, az ablakok alatt és fölött, a mennyezet
# alatt), ezeket függőleges indák kötik össze, és ezekből nő ki minden más. A
# futóindák a vastag szárak mögött haladnak el, így a szár ágainak látszanak.
# Ugyanezek a számok a scripts/wall_layer.gd állandói (ott rajzpixelben, azaz duplán).
RUN_W, RUN_H = 48, 30               # egy faltömb széles
RUN_Y = 13                          # a futóinda középvonala
RUN_AMP = 2.0                       # ennyit hullámzik
RUN_WAVE = 24.0                     # hullámhossz: a 12 többszöröseinél épp a középvonalon van
RISE_W, RISE_H = 28, 64             # egy faltömb magas


def run_y(x):
    """A futóinda magassága a faltömbön belüli x helyen (a középvonaltól mérve)."""
    return RUN_AMP * math.sin(2 * math.pi * x / RUN_WAVE)


def _crop(c, x0, y0, w, h):
    k = c.k
    return c.image().crop((x0 * k, y0 * k, (x0 + w) * k, (y0 + h) * k))


def runner(kind):
    """Vízszintesen ismétlődő futóinda. A szára a kép két szélén a középvonalon
    megy át, a levelei pedig nem lógnak ki a képből, így bármelyik fajta
    bármelyik mellé kerülhet."""
    c = Canvas(RUN_W * 3, RUN_H)
    ramp = STALK_D if kind == 3 else STALK
    vine(c, [(x, RUN_Y + run_y(x)) for x in range(-2, RUN_W * 3 + 3, 2)], 1.5 if kind == 3 else 1.8, None, ramp)
    leaves = {
        0: [(9, 1, 9, 0.4, LEAF), (16, -1, 8, -0.5, LEAF_Y), (24, 1, 10, 0.3, LEAF), (32, -1, 9, -0.3, LEAF), (39, 1, 8, 0.3, LEAF_Y)],
        1: [(9, 1, 9, 0.3, LEAF), (20, 1, 8, 0.5, LEAF_Y), (31, 1, 10, 0.2, LEAF), (39, -1, 7, -0.4, LEAF)],
        2: [(9, -1, 8, -0.4, LEAF), (17, 1, 9, 0.4, LEAF), (29, -1, 9, -0.3, LEAF_Y), (40, 1, 9, 0.3, LEAF)],
        3: [(12, 1, 7, 0.5, LEAF), (34, -1, 6, -0.5, LEAF_Y)],
    }[kind]
    for ox in (RUN_W,):
        for (x, up, ln, lean, lr) in leaves:
            leaf(c, ox + x, RUN_Y + run_y(x) - up * 1.2, ln, -up * math.pi / 2 + lean, lr, veins=ln >= 10)
        if kind == 1:
            pod(c, ox + 14, RUN_Y + run_y(14) + 1, 11); pod(c, ox + 38, RUN_Y + run_y(38) + 1, 9, math.pi / 2 + 0.15)
        elif kind == 2:
            flower(c, ox + 23, RUN_Y + run_y(23) - 3.5, 2.3)
            tendril(c, ox + 35, RUN_Y + run_y(35) + 2, 1, 3.0)
        elif kind == 3:
            for x in (5, 22, 41):                          # apró léggyökerek
                vine(c, [(ox + x, RUN_Y + run_y(x)), (ox + x - 1, RUN_Y + run_y(x) + 3), (ox + x + 0.5, RUN_Y + run_y(x) + 5.5)], 0.8, 0.5, STALK_D)
    c.outline()
    return _crop(c, RUN_W, 0, RUN_W, RUN_H)


def riser(kind):
    """Két futóindát összekötő, függőleges inda: alul és felül épp a kép közepén
    ér véget (ott, ahol a futóinda is a középvonalán van)."""
    c = Canvas(RISE_W, RISE_H * 3)
    cx = RISE_W / 2
    path = lambda y: cx + 1.8 * math.sin(2 * math.pi * y / 32.0)
    vine(c, [(path(y), y) for y in range(-2, RISE_H * 3 + 3, 2)], 1.6, None, STALK)
    spots = [(6, 1, 9), (17, -1, 8), (28, 1, 9), (40, -1, 9), (51, 1, 8), (58, -1, 8)] if kind == 0 else [(9, -1, 9), (30, 1, 8), (38, -1, 8), (56, 1, 9)]
    for oy in (RISE_H,):
        for i, (y, side, ln) in enumerate(spots):
            leaf(c, path(y) + side * 1.2, oy + y, ln, (-0.35 if side > 0 else math.pi + 0.35), LEAF if i % 3 else LEAF_Y, veins=False)
        if kind == 1:
            flower(c, path(21) + 3, oy + 21, 2.3)
            pod(c, path(47) + 1.5, oy + 47, 10, math.pi / 2 - 0.2)
            tendril(c, path(14) + 1.5, oy + 14, 1, 3.0)
    c.outline()
    return _crop(c, 0, RISE_H, RISE_W, RISE_H)


def stem():
    """Vékony összekötő inda apró levelekkel (függőlegesen ismétlődik): a
    bútorokból, képekből kinőtt hajtásokat köti a legközelebbi futóindához."""
    w, h = 8, 24
    c = Canvas(w, h * 3)
    path = lambda y: w / 2 + 0.7 * math.sin(2 * math.pi * y / h)
    vine(c, [(path(y), y) for y in range(-2, h * 3 + 3, 2)], 1.1, None, STALK)
    for oy in (0, h, h * 2):
        leaf(c, path(5) + 0.8, oy + 5, 3.6, -0.4, LEAF, veins=False)
        leaf(c, path(17) - 0.8, oy + 17, 3.6, math.pi + 0.4, LEAF_Y, veins=False)
    c.outline()
    return _crop(c, 0, h, w, h)


def tip():
    """Hajtáscsúcs: itt ér véget egy összekötő inda (a kép alja közepén csatlakozik)."""
    c = Canvas(12, 10)
    vine(c, [(6, 11), (6, 6), (5.5, 3)], 1.1, 0.6)
    leaf(c, 6, 6, 5, -0.5, LEAF, veins=False)
    leaf(c, 6, 5, 5, math.pi + 0.5, LEAF_Y, veins=False)
    leaf(c, 5.5, 3.5, 4, -math.pi / 2 + 0.1, LEAF, veins=False)
    c.outline()
    return c.image()


# ---------------------------------------------------------------- inda a kaparófákon (1x)

def wrap():
    """Az oszlopra tekeredő inda: 26x24, függőlegesen ismétlődik. Az oszlop
    közepe a kép közepe; az inda elöl ferdén keresztezi, hátul nem látszik."""
    w, h = 26, 24
    c = Canvas(w, h)
    for off in (-h, 0, h):                                 # elöl futó ferde szakasz (alulról balról fel jobbra)
        vine(c, [(5, 17 + off), (9, 14 + off), (17, 9 + off), (21, 6 + off)], 1.4, 1.4)
    c.fill(c.rect(0, 0, 5, h) | c.rect(21, 0, w, h), (0, 0, 0, 0))
    # ahol megkerüli az oszlopot, kis levelek állnak ki oldalra
    leaf(c, 21, 6, 6, -0.35, LEAF, veins=False)
    leaf(c, 5, 17, 6, math.pi + 0.3, LEAF_Y, veins=False)
    leaf(c, 20, 8, 4, 0.9, LEAF_Y, veins=False)
    c.outline()
    return c


def drape():
    """A lapok aljáról lelógó indák: három változat, 24x22-es cellákban."""
    cw, ch = 24, 22
    out = Image.new('RGBA', (cw * 3, ch), (0, 0, 0, 0))
    for k in range(3):
        c = Canvas(cw, ch)
        if k == 0:
            vine(c, [(4, 0), (5, 6), (3, 12), (5, 18)], 0.9, 0.6)
            vine(c, [(14, 0), (13, 5), (15, 10)], 0.9, 0.6)
            for (x, y, ln, a) in ((5, 6, 6, 0.4), (3, 12, 6, math.pi - 0.4), (5, 18, 5, 1.2), (13, 5, 5, math.pi + 0.2), (15, 10, 6, 0.9)):
                leaf(c, x, y, ln, a, LEAF if (x + y) % 2 else LEAF_Y, veins=False)
        elif k == 1:
            vine(c, [(2, 1), (8, 4), (15, 2), (22, 5)], 1.0, 0.8)
            vine(c, [(11, 3), (11, 9)], 0.7)
            pod(c, 11, 8, 11)
            leaf(c, 5, 3, 6, 1.3, LEAF, veins=False)
            leaf(c, 18, 3, 6, 1.0, LEAF_Y, veins=False)
        else:
            vine(c, [(12, 0), (10, 7), (13, 13)], 1.0, 0.6)
            leaf(c, 10, 7, 7, math.pi - 0.5, LEAF, veins=False)
            leaf(c, 13, 13, 7, 0.8, LEAF, veins=False)
            leaf(c, 12, 2, 5, 0.2, LEAF_Y, veins=False)
            flower(c, 12, 17, 2.0)
        c.outline()
        out.paste(c.image(), (k * cw, 0))
    return out


OBJECT_SCALE = 2


def build_all():
    """{fájlnév: kép} az assets/bean/ mappába. A háttérben lévő részek kétszeres
    felbontásúak (mint a szobák tárgyai), a kaparófákra kerülők nem."""
    with _scope:
        files = {'trunk.png': trunk()}
        with scaled(OBJECT_SCALE):
            for i in range(3):
                files[f'leaf{i}.png'] = leaf_sprite(i).image()
            files['pods.png'] = pods().image()
            files['base.png'] = base().image()
            files['hole.png'] = hole().image()
            for kind in ('curtain', 'climber', 'clump'):
                files[f'{kind}.png'] = creeper(kind).image()
            for i in range(4):
                files[f'runner{i}.png'] = runner(i)
            for i in range(2):
                files[f'riser{i}.png'] = riser(i)
            files['stem.png'] = stem()
            files['tip.png'] = tip()
        files['wrap.png'] = wrap().image()
        files['drape.png'] = drape()
        return files


_scope.close()
