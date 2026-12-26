"""A háztetőről látszó város: három réteg, külön képen, vízszintesen csempézhető.

  city_far.png    leghátul: hatalmas, halvány tornyok
  city_mid.png    középen: közepes házak ablakráccsal, daruval
  city_near.png   legelöl: a legkisebb, legrészletesebben kidolgozott házak

A képek az assets/roof/ mappába kerülnek (lásd make_art.py), a mozgásukat és a
helyüket a scripts/city_layer.gd intézi. Minden képen a HORIZON sor van a
háztető mellvédjének aljánál; ami ez alatt van, az csak akkor látszik, amikor
Cini magasabbra mászik. A képek legalsó sora egyszínű pára (HAZE), ezt a játék
lefelé folytatja.
"""
import random
import numpy as np
from px import Canvas, rgb

HORIZON = 190                  # a mellvéd aljának sora mindhárom képen
HEIGHT = 440
HAZE = '#b5d3ea'               # a pára színe (city_layer.gd HAZE)
LIT = '#f9e3a0'


def mix(a, b, t):
    a, b = rgb(a) if isinstance(a, str) else a, rgb(b) if isinstance(b, str) else b
    return tuple(int(round(a[i] * (1 - t) + b[i] * t)) for i in range(3)) + (255,)


def dark(c, t):
    return mix(c, '#2b3358', t)


def light(c, t):
    return mix(c, '#fffaf0', t)


class Tile:
    """Vászon, amelynek a jobb széle a bal szélén folytatódik."""

    def __init__(self, w, h, air=0.0):
        self.w, self.h, self.air = w, h, air
        self.a = np.zeros((h, w, 4), np.uint8)

    def col(self, c):
        return mix(c, HAZE, self.air) if self.air else (rgb(c) if isinstance(c, str) else c)

    def rect(self, x0, y0, x1, y1, c):
        y0, y1 = max(0, int(y0)), min(self.h, int(y1))
        if y1 > y0 and x1 > x0:
            self.a[y0:y1, np.arange(int(x0), int(x1)) % self.w] = self.col(c)

    def px(self, x, y, c):
        self.rect(x, y, x + 1, y + 1, c)

    def pattern(self, x, y, rows, colors):
        """Kis rajz karakterekből: a szóköz átlátszó, a többi a colors kulcsa."""
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch != ' ':
                    self.px(x + i, y + j, colors[ch])

    def gable(self, x0, x1, top, bottom, c, line=None):
        """Háromszög (oromfal vagy sisak) a top sortól a bottom sorig."""
        n = bottom - top
        mid = (x0 + x1) / 2
        half = (x1 - x0) / 2
        for j in range(n):
            t = (j + 1) / n
            a, b = round(mid - half * t), round(mid + half * t)
            self.rect(a, top + j, max(a + 1, b), top + j + 1, c)
            if line:
                self.px(a, top + j, line)
                self.px(max(a, b - 1), top + j, line)

    def haze(self, y0, y1, start=0.0):
        """Lefelé sűrűsödő, szórt átmenetű pára; az y1 sortól lefelé egyszínű."""
        hz = np.array(rgb(HAZE)[:3], float)
        for y in range(y0, self.h):
            t = min(1.0, start + (1 - start) * (y - y0) / (y1 - y0))
            for ph in (0, 1):
                xs = np.arange((y + ph) % 2, self.w, 2)
                tt = min(1.0, round((t + (0.03 if ph else -0.03)) * 14) / 14) if t < 1 else 1.0
                m = xs[self.a[y, xs, 3] > 0] if tt < 1 else xs
                src = self.a[y, m, :3].astype(float)
                self.a[y, m, :3] = (src * (1 - max(0, tt)) + hz * max(0, tt)).round()
                self.a[y, m, 3] = 255

    def image(self):
        c = Canvas(self.w, self.h)
        c.a[:] = self.a
        return c.image()


# ---------- hátsó réteg: óriási, halvány tornyok ----------
def far_tile():
    t = Tile(520, HEIGHT)
    face, side, win, hi = '#a6cae3', '#97bedb', '#98bfdc', '#b1d2e8'
    rnd = random.Random(7)

    def tower(x, w, vis, kind):
        top = HORIZON - vis
        t.rect(x, top, x + w, HEIGHT, face)
        t.rect(x, top, x + 2, HEIGHT, hi)
        t.rect(x + w - 9, top, x + w, HEIGHT, side)
        t.rect(x, top, x + w, top + 2, side)
        if kind == 'grid':
            for y in range(top + 8, HEIGHT, 9):
                for xx in range(x + 6, x + w - 13, 8):
                    t.rect(xx, y, xx + 4, y + 5, win)
        elif kind == 'bands':
            for y in range(top + 8, HEIGHT, 8):
                t.rect(x + 5, y, x + w - 12, y + 3, win)
        else:
            for xx in range(x + 6, x + w - 11, 7):
                t.rect(xx, top + 8, xx + 3, HEIGHT, win)
            for y in range(top + 30, HEIGHT, 34):
                t.rect(x + 2, y, x + w - 9, y + 3, face)
        return top

    # (x, szélesség, magasság a mellvéd aljától, ablakok, tető)
    for x, w, vis, kind, roof in (
            (4, 78, 128, 'grid', 'step'), (92, 64, 164, 'fins', 'spire'),
            (166, 92, 112, 'bands', 'flat'), (268, 70, 150, 'grid', 'ears'),
            (346, 86, 122, 'fins', 'dish'), (442, 68, 142, 'bands', 'step')):
        top = tower(x, w, vis, kind)
        m = x + w // 2
        if roof == 'step':
            t.rect(x + 12, top - 8, x + w - 14, top, face)
            t.rect(x + w - 20, top - 8, x + w - 14, top, side)
            t.rect(x + 24, top - 14, x + w - 28, top - 8, face)
            t.rect(m, top - 24, m + 1, top - 14, side)
        elif roof == 'spire':
            t.gable(x + 8, x + w - 8, top - 14, top, face, side)
            t.rect(m, top - 25, m + 1, top - 12, side)
        elif roof == 'ears':            # a cicafülű torony
            for ex in (x, x + w - 24):
                t.gable(ex, ex + 24, top - 18, top, face, side)
                t.gable(ex + 7, ex + 17, top - 9, top - 1, side)
        elif roof == 'dish':
            t.rect(x + 14, top - 5, x + 40, top, side)
            t.rect(x + 60, top - 16, x + 61, top, side)
            t.rect(x + 56, top - 13, x + 65, top - 12, side)
            t.rect(x + 58, top - 9, x + 63, top - 8, side)
        else:
            t.rect(x + 10, top - 5, x + 34, top, side)
            t.rect(x + 46, top - 9, x + 62, top, face)
    # néhány világos ablak nagyon halványan
    for _ in range(16):
        x, y = rnd.randrange(t.w), rnd.randrange(HORIZON - 110, HORIZON + 60)
        if tuple(t.a[y, x, :3]) == rgb(win)[:3]:
            t.rect(x, y, x + 2, y + 2, '#d3dcd0')
    t.haze(HORIZON - 40, HEIGHT - 30)
    return t.image()


# ---------- középső réteg: közepes házak ----------
def mid_tile():
    t = Tile(596, HEIGHT)
    rnd = random.Random(21)
    tones = ['#83abca', '#7ba2c4', '#8cb0c8', '#86a5cb']

    def house(x, w, vis, tone, kind):
        top = HORIZON - vis
        sd, wn, hi = dark(tone, .13), dark(tone, .24), light(tone, .14)
        t.rect(x, top, x + w, HEIGHT, tone)
        t.rect(x, top, x + 1, HEIGHT, hi)
        t.rect(x + w - 5, top, x + w, HEIGHT, sd)
        t.rect(x - 1, top - 1, x + w + 1, top + 2, sd)       # párkány
        t.rect(x - 1, top - 1, x + w + 1, top, hi)
        for y in range(top + 7, HEIGHT, 10):
            if kind == 'strip':
                t.rect(x + 4, y, x + w - 8, y + 4, wn)
                for xx in range(x + 9, x + w - 8, 7):
                    t.rect(xx, y, xx + 1, y + 4, tone)
                if rnd.random() < .5:
                    xx = x + 10 + 7 * rnd.randrange(max(1, (w - 22) // 7))
                    t.rect(xx, y, xx + 6, y + 4, mix(LIT, tone, .25))
            else:
                for xx in range(x + 4, x + w - 9, 8):
                    lit = rnd.random() < .12
                    t.rect(xx, y, xx + 4, y + 5, mix(LIT, tone, .2) if lit else wn)
                    t.rect(xx, y + 5, xx + 4, y + 6, hi)
                    if not lit:
                        t.px(xx, y, sd)
                if kind == 'panel':
                    t.rect(x + 1, y + 7, x + w - 5, y + 8, sd)
        return top, sd, wn, hi

    specs = [
        (2, 54, 74, 'panel', 'hut'), (62, 44, 98, 'strip', 'mast'), (112, 62, 60, 'win', 'tank'),
        (180, 48, 88, 'panel', 'hut'), (234, 56, 66, 'strip', 'crane'), (296, 46, 104, 'win', 'pitch'),
        (348, 60, 70, 'panel', 'mast'), (414, 50, 92, 'strip', 'hut'), (470, 58, 62, 'win', 'dome'),
        (534, 56, 84, 'panel', 'tank')]
    for i, (x, w, vis, kind, roof) in enumerate(specs):
        top, sd, wn, hi = house(x, w, vis, tones[i % 4], kind)
        tone = tones[i % 4]
        if roof == 'hut':
            t.rect(x + 8, top - 8, x + 24, top - 1, tone)
            t.rect(x + 21, top - 8, x + 24, top - 1, sd)
            t.rect(x + 7, top - 9, x + 25, top - 8, sd)
            t.rect(x + 12, top - 6, x + 15, top - 1, wn)
            t.rect(x + 34, top - 11, x + 35, top - 1, wn)
            t.rect(x + 31, top - 9, x + 38, top - 8, wn)
        elif roof == 'mast':
            t.rect(x + w // 2, top - 22, x + w // 2 + 1, top - 1, wn)
            for k in (18, 14, 10):
                t.rect(x + w // 2 - 3, top - k, x + w // 2 + 4, top - k + 1, wn)
            t.rect(x + 6, top - 5, x + 15, top - 1, sd)
        elif roof == 'tank':
            for lx in (x + 30, x + 41):
                t.rect(lx, top - 7, lx + 1, top - 1, wn)
            t.rect(x + 29, top - 17, x + 43, top - 6, sd)
            t.rect(x + 29, top - 17, x + 32, top - 6, tone)
            t.rect(x + 29, top - 12, x + 43, top - 11, wn)
            t.gable(x + 28, x + 44, top - 22, top - 17, wn)
        elif roof == 'pitch':
            t.gable(x - 1, x + w + 1, top - 15, top, sd, wn)
            t.rect(x + w - 14, top - 15, x + w - 9, top - 4, wn)
        elif roof == 'dome':
            for j in range(12):
                hw = int((144 - (12 - j - 1) ** 2) ** .5)
                t.rect(x + 28 - hw, top - 13 + j, x + 28 + hw, top - 12 + j, sd)
                t.rect(x + 28 - hw, top - 13 + j, x + 28 - hw // 2, top - 12 + j, tone)
            t.rect(x + 27, top - 20, x + 28, top - 12, wn)
        elif roof == 'crane':           # toronydaru
            cx = x + 20
            for y in range(top - 48, top - 1):
                t.px(cx, y, wn); t.px(cx + 4, y, wn)
                t.px(cx + (y % 4 if y % 8 < 4 else 4 - y % 4), y, wn)
            for xx in range(cx - 14, cx + 46):
                t.px(xx, top - 48, wn); t.px(xx, top - 45, wn)
                t.px(xx, top - 48 + (xx % 3), wn)
            t.rect(cx - 14, top - 45, cx - 8, top - 40, wn)
            t.gable(cx, cx + 5, top - 56, top - 48, wn)
            t.rect(cx + 36, top - 45, cx + 37, top - 26, wn)
            t.rect(cx + 34, top - 26, cx + 40, top - 23, wn)
    t.haze(HORIZON - 6, HEIGHT - 50)
    return t.image()


# ---------- első réteg: kis, részletes házak ----------
CAT = ['k  k', 'kkkk', 'kyky', 'kkkk', ' kkk', ' kkk']


def _window(t, rnd, x, y, w, h, wall, frame, extra=True, arch=False):
    """Keretes ablak: üveg csillanással, függönnyel, virágládával vagy cicával."""
    glass = '#4d6f92'
    t.rect(x - 1, y - 1, x + w + 1, y + h + 1, dark(wall, .28))
    t.rect(x, y, x + w, y + h, frame)
    lit = rnd.random() < .16
    g = LIT if lit else glass
    t.rect(x + 1, y + 1, x + w - 1, y + h - 1, g)
    if arch:
        t.px(x - 1, y - 1, wall); t.px(x + w, y - 1, wall)
    if not lit:
        t.rect(x + 1, y + 1, x + 2, y + h // 2, '#86aecb')
        t.px(x + 2, y + 1, '#86aecb')
    if w >= 7:
        t.rect(x + w // 2, y + 1, x + w // 2 + 1, y + h - 1, frame)
    t.rect(x - 1, y + h, x + w + 1, y + h + 1, light(wall, .45))          # párkány
    t.rect(x - 1, y + h + 1, x + w + 1, y + h + 2, dark(wall, .22))
    if not extra:
        return
    r = rnd.random()
    if r < .22:                                     # függöny
        cur = rnd.choice(['#e58a7b', '#f3ead6', '#8fc3a4', '#e9b765'])
        t.rect(x + 1, y + 1, x + 2, y + h - 1, cur)
        t.rect(x + w - 2, y + 1, x + w - 1, y + h - 1, cur)
        t.rect(x + 1, y + 1, x + w - 1, y + 2, cur)
    elif r < .42:                                   # muskátli a párkányon
        t.rect(x - 1, y + h - 1, x + w + 1, y + h, '#5f9a55')
        for xx in range(x - 1, x + w + 1, 2):
            t.px(xx, y + h - 2, rnd.choice(['#e2504e', '#f17fa3', '#5f9a55']))
        t.rect(x - 1, y + h, x + w + 1, y + h + 1, '#a5583a')
    elif r < .52 and w >= 6 and h >= 7:              # cica ül az ablakban
        k = rnd.choice(['#e8924a', '#33303f', '#f1ece2'])
        t.pattern(x + 1, y + h - 6, CAT[:5], {'k': k, 'y': '#c9e07a' if k != '#f1ece2' else '#3b3a4a'})


def _wall(t, x, w, top, base, wall):
    t.rect(x, top, x + w, base, wall)
    t.rect(x, top, x + 1, base, light(wall, .3))
    t.rect(x + w - 3, top, x + w, base, dark(wall, .16))
    t.rect(x + w - 1, top, x + w, base, dark(wall, .34))


def _plaster(t, rnd, x, w, top, base, wall, n):
    for _ in range(n):
        xx, y = rnd.randrange(x + 2, x + w - 5), rnd.randrange(top + 4, base)
        t.rect(xx, y, xx + rnd.randint(1, 3), y + 1, rnd.choice([dark(wall, .08), light(wall, .14)]))


def _tiles(t, x0, x1, top, bottom, c, inset=0):
    """Cserepes tetősík; inset: ennyivel keskenyebb fent mindkét oldalon."""
    n = bottom - top
    for j in range(n):
        k = round(inset * (1 - j / max(1, n - 1)))
        a, b = x0 + k, x1 - k
        t.rect(a, top + j, b, top + j + 1, c if j % 3 else dark(c, .2))
        if j % 3 == 1:
            for xx in range(a + (j // 3 % 2) * 2, b, 4):
                t.px(xx, top + j, light(c, .2))
        if j % 3 == 2:
            for xx in range(a + (j // 3 % 2) * 2, b, 4):
                t.px(xx, top + j, dark(c, .12))
        t.px(a, top + j, dark(c, .38)); t.px(b - 1, top + j, dark(c, .38))
    t.rect(x0 + inset, top, x1 - inset, top + 1, light(c, .32))
    t.rect(x0 - 1, bottom, x1 + 1, bottom + 1, dark(c, .42))          # eresz


def _chimney(t, x, bottom, h, c='#b5654a'):
    t.rect(x, bottom - h, x + 6, bottom, c)
    t.rect(x + 4, bottom - h, x + 6, bottom, dark(c, .2))
    for j in range(2, h, 3):
        t.rect(x, bottom - h + j, x + 6, bottom - h + j + 1, dark(c, .14))
    t.rect(x - 1, bottom - h - 2, x + 7, bottom - h, '#d8d2c4')
    t.rect(x - 1, bottom - h, x + 7, bottom - h + 1, dark(c, .4))
    t.rect(x + 1, bottom - h - 5, x + 3, bottom - h - 2, '#a34f38')
    t.rect(x + 4, bottom - h - 4, x + 6, bottom - h - 2, '#a34f38')


def _antenna(t, x, bottom, h):
    m = '#4c5a72'
    t.rect(x, bottom - h, x + 1, bottom, m)
    for k, r in ((0, 4), (3, 3), (6, 2)):
        t.rect(x - r, bottom - h + k, x + r + 1, bottom - h + k + 1, m)


def _dish(t, x, y):
    t.pattern(x, y, [' ww  ', 'wwww ', 'wwwwd', ' wwd ', '  d  ', '  d  '], {'w': '#eef1f2', 'd': '#8c98a6'})


def _roof_cat(t, x, bottom, c, eye='#33303f'):
    """Háttérben üldögélő cica egy tetőn, felkunkorodó farokkal."""
    t.pattern(x, bottom - 8, ['k  k     ', 'kkkk    k', 'keke    k', 'kkkk    k', ' kkkkk  k', ' kkkkkkk ', ' kkkkkk  ', ' k k kk  '],
              {'k': c, 'e': eye})


def _cornice(t, x, w, y, c):
    t.rect(x - 1, y, x + w + 1, y + 1, light(c, .55))
    t.rect(x - 1, y + 1, x + w + 1, y + 2, light(c, .25))
    t.rect(x, y + 2, x + w, y + 3, dark(c, .3))
    for xx in range(x + 1, x + w - 1, 4):
        t.rect(xx, y + 3, xx + 2, y + 4, light(c, .3))


def near_tile():
    t = Tile(676, HEIGHT, air=.22)
    rnd = random.Random(90)
    base = HORIZON + 176

    def windows(x, w, y0, wall, ww, wh, dx, dy, frame='#f4efe2', arch=False, m=5):
        n = max(1, (w - 2 * m + dx - ww) // dx)
        off = x + (w - ((n - 1) * dx + ww)) // 2
        for y in range(y0, base - wh - 3, dy):
            for i in range(n):
                _window(t, rnd, off + i * dx, y, ww, wh, wall, frame, arch=arch)

    def tenement(x, w, vis, wall, roof):
        """Régi bérház cseréptetővel, padlásablakokkal és kéményekkel."""
        top = HORIZON - vis
        _chimney(t, x + 8, top - 6, 13)
        _wall(t, x, w, top, base, wall)
        _plaster(t, rnd, x, w, top, base, wall, 30)
        _tiles(t, x - 1, x + w + 1, top - 17, top, roof, 7)
        for dx in (w // 3 - 5, 2 * w // 3 - 3):          # padlásablak
            a = x + dx
            t.gable(a - 1, a + 10, top - 16, top - 11, dark(roof, .22), dark(roof, .45))
            t.rect(a, top - 11, a + 9, top - 2, wall)
            t.rect(a + 2, top - 9, a + 7, top - 3, '#f4efe2')
            t.rect(a + 3, top - 8, a + 6, top - 4, LIT if dx % 2 else '#4d6f92')
        _cornice(t, x, w, top, wall)
        windows(x, w, top + 9, wall, 7, 10, 12, 18, arch=True)
        for y in range(top + 23, base, 18):              # osztópárkány
            t.rect(x + 1, y, x + w - 3, y + 1, light(wall, .28))
        t.rect(x + w - 6, top + 3, x + w - 5, base, dark(wall, .4))      # esőcsatorna

    def panel(x, w, vis, wall, accent):
        """Panelház: erkélyek száradó ruhával, színes mellvédekkel, lapos tető."""
        top = HORIZON - vis
        _antenna(t, x + 9, top, 17)
        t.rect(x + w - 24, top - 9, x + w - 8, top, dark(wall, .1))      # liftház
        t.rect(x + w - 25, top - 10, x + w - 7, top - 8, '#6f7f92')
        t.rect(x + w - 20, top - 6, x + w - 16, top, accent)
        _dish(t, x + 18, top - 6)
        _wall(t, x, w, top, base, wall)
        t.rect(x - 1, top - 1, x + w + 1, top + 2, '#8794a4')
        t.rect(x - 1, top - 1, x + w + 1, top, '#c6cfd8')
        bx = x + w // 2 - 1
        bw = w // 2 - 4
        for y in range(top + 6, base - 12, 15):
            t.rect(x + 1, y + 12, x + w - 1, y + 13, dark(wall, .15))    # panelhézag
            t.rect(x + 1, y + 13, x + w - 1, y + 14, light(wall, .3))
            for xx in range(x + 4, bx - 8, 10):
                _window(t, rnd, xx, y, 7, 8, wall, '#f7f4ec')
            # erkély: beugró, üvegajtó, színes mellvéd
            t.rect(bx, y - 1, bx + bw, y + 11, dark(wall, .42))
            t.rect(bx + 2, y + 1, bx + 7, y + 7, LIT if rnd.random() < .25 else '#6d93b3')
            t.rect(bx + 4, y + 1, bx + 5, y + 7, '#f7f4ec')
            r = rnd.random()
            if r < .5:                                   # száradó ruhák
                t.rect(bx + 8, y + 1, bx + bw, y + 2, '#e9e4d6')
                for xx in range(bx + 9, bx + bw - 2, 4):
                    t.rect(xx, y + 2, xx + 3, y + rnd.randint(4, 6), rnd.choice(['#e8635a', '#f5f1e6', '#5fa8d8', '#f0c04e', '#7cc08a']))
            elif r < .75:                                # növények
                for xx in range(bx + 8, bx + bw - 1):
                    t.rect(xx, y + rnd.randint(3, 6), xx + 1, y + 7, rnd.choice(['#5f9a55', '#79b565', '#4a7f4c']))
            elif bw > 14:
                _roof_cat(t, bx + 8, y + 8, rnd.choice(['#e8924a', '#f1ece2', '#33303f']), '#7a8a4a')
            t.rect(bx - 1, y + 7, bx + bw + 1, y + 12, accent)
            t.rect(bx - 1, y + 7, bx + bw + 1, y + 8, light(accent, .4))
            t.rect(bx - 1, y + 11, bx + bw + 1, y + 12, dark(accent, .35))
            for xx in range(bx + 2, bx + bw, 4):
                t.rect(xx, y + 9, xx + 1, y + 11, dark(accent, .18))

    def loft(x, w, vis):
        """Téglaépület nagy osztott ablakokkal, tűzlétrával és víztartállyal."""
        top = HORIZON - vis
        wall = '#b2614b'
        cx = x + w // 2 + 4
        for lx in (cx - 7, cx, cx + 6):                  # víztartály
            t.rect(lx, top - 9, lx + 1, top, '#4a4048')
        t.rect(cx - 7, top - 5, cx + 7, top - 4, '#4a4048')
        t.rect(cx - 8, top - 22, cx + 8, top - 9, '#a87850')
        for xx in range(cx - 8, cx + 8, 3):
            t.rect(xx, top - 22, xx + 1, top - 9, '#86593a')
        t.rect(cx - 8, top - 22, cx - 6, top - 9, '#c79a6c')
        t.rect(cx + 5, top - 22, cx + 8, top - 9, '#8c6040')
        for y in (top - 19, top - 12):
            t.rect(cx - 8, y, cx + 8, y + 1, '#5d4a44')
        t.gable(cx - 10, cx + 10, top - 30, top - 22, '#7d8894', '#5a6470')
        _wall(t, x, w, top, base, wall)
        for y in range(top + 3, base, 3):                # téglasorok
            t.rect(x + 1, y, x + w - 2, y + 1, dark(wall, .1))
            for xx in range(x + 2 + (y // 3 % 2) * 3, x + w - 3, 6):
                t.px(xx, y + 1, dark(wall, .13))
                if rnd.random() < .12:
                    t.rect(xx + 1, y + 1, xx + 5, y + 3, rnd.choice([light(wall, .16), dark(wall, .12)]))
        _cornice(t, x, w, top, '#c98a6a')
        for y in range(top + 9, base - 14, 20):
            for xx in range(x + 5, x + w - 14, 16):
                t.rect(xx - 1, y - 2, xx + 12, y, '#dcc7a6')
                t.rect(xx, y, xx + 11, y + 12, '#39424f')
                lit = rnd.random() < .22
                for j in range(3):
                    for i in range(3):
                        g = LIT if lit else rnd.choice(['#5b7f9f', '#6b92b0', '#5b7f9f'])
                        t.rect(xx + 1 + i * 3 + (i > 0), y + 1 + j * 4, xx + 3 + i * 3 + (i > 0), y + 4 + j * 4, g)
                t.rect(xx - 1, y + 12, xx + 12, y + 13, '#dcc7a6')
        fx = x + w - 21                                  # tűzlétra
        for n, y in enumerate(range(top + 22, base - 10, 20)):
            t.rect(fx - 1, y, fx + 17, y + 1, '#2f3440')
            t.rect(fx - 1, y - 5, fx + 17, y - 4, '#2f3440')
            for xx in range(fx - 1, fx + 17, 3):
                t.rect(xx, y - 5, xx + 1, y, '#2f3440')
            for k in range(20):
                xx = fx + 2 + (k * 12 // 20 if n % 2 else 12 - k * 12 // 20)
                t.rect(xx, y + k, xx + 2, y + k + 1, '#2f3440')

    def mansard(x, w, vis, wall):
        """Sarokház palatetővel, kerek toronnyal és zászlóval."""
        top = HORIZON - vis
        slate = '#5f7690'
        _chimney(t, x + w - 12, top - 14, 9, '#a8705a')
        _wall(t, x, w, top, base, wall)
        _plaster(t, rnd, x, w, top, base, wall, 24)
        _tiles(t, x + 12, x + w + 1, top - 17, top, slate, 3)
        for a in range(x + 23, x + w - 9, 13):
            t.rect(a - 1, top - 13, a + 8, top - 2, '#efe7d4')
            t.rect(a, top - 14, a + 7, top - 13, '#efe7d4')
            t.rect(a + 1, top - 11, a + 6, top - 3, LIT if a % 3 == 0 else '#4d6f92')
            t.rect(a + 3, top - 11, a + 4, top - 3, '#efe7d4')
        _cornice(t, x, w, top, wall)
        windows(x + 16, w - 16, top + 9, wall, 7, 10, 12, 18)
        # saroktorony
        tw = 17
        t.rect(x - 2, top - 14, x + tw, base, light(wall, .1))
        t.rect(x - 2, top - 14, x, base, light(wall, .4))
        t.rect(x + tw - 4, top - 14, x + tw, base, dark(wall, .15))
        t.rect(x + tw - 1, top - 14, x + tw, base, dark(wall, .35))
        for y in range(top - 9, base - 12, 18):
            _window(t, rnd, x + 3, y, 8, 11, wall, '#f4efe2', arch=True)
        prof = [1, 1, 1, 2, 3, 4, 6, 8, 9, 10, 11, 11, 11, 10]
        for j, hw in enumerate(prof):
            m = x + tw // 2 - 1
            t.rect(m - hw, top - 29 + j, m + hw + 1, top - 28 + j, slate)
            t.rect(m - hw, top - 29 + j, m - hw + max(1, hw // 3), top - 28 + j, light(slate, .3))
            t.rect(m + hw - hw // 3, top - 29 + j, m + hw + 1, top - 28 + j, dark(slate, .25))
        t.rect(x - 3, top - 15, x + tw + 1, top - 13, light(wall, .5))
        t.rect(m, top - 41, m + 1, top - 28, '#e0b252')
        t.pattern(m + 1, top - 41, ['rrrrrr ', 'rrwrrrr', 'rrrrrr '], {'r': '#e2504e', 'w': '#fff6e0'})

    def shop(x, w, vis, wall, sign):
        """Lapostetős ház tetőkerttel, napernyővel és halas hirdetőtáblával."""
        top = HORIZON - vis
        _wall(t, x, w, top, base, wall)
        _plaster(t, rnd, x, w, top, base, wall, 24)
        if sign:                                         # halas tábla
            for xx in (x + 10, x + 38):
                t.rect(xx, top - 8, xx + 1, top, '#4a5162')
            t.rect(x + 5, top - 25, x + 44, top - 7, '#3a4258')
            t.rect(x + 6, top - 24, x + 43, top - 8, '#ffd45e')
            t.rect(x + 6, top - 24, x + 43, top - 23, '#fff0b0')
            t.pattern(x + 11, top - 21, [
                '      oooooooo       oo', '    oollllllloo     ooo', '  oolllllllllloo   oooo', ' olkllllollllllloooooo ',
                'olllllllollllllllooo   ', ' ollllllollllllloooooo ', '  oolllllllllloo   oooo', '    oolllllllo      ooo', '      oooooo         oo'],
                {'o': '#d9622f', 'l': '#f39a4c', 'k': '#33303f'})
        else:                                            # tetőkert
            for xx in range(x + 3, x + w - 4):
                t.rect(xx, top - rnd.randint(2, 6), xx + 1, top, rnd.choice(['#5f9a55', '#79b565', '#4a7f4c']))
            for xx in range(x + 5, x + w - 5, 5):
                t.px(xx, top - rnd.randint(4, 6), rnd.choice(['#e2504e', '#f0c04e', '#f17fa3']))
            m = x + w // 2 + 6
            t.rect(m, top - 17, m + 1, top - 2, '#efe7d4')
            for j, hw in enumerate((2, 5, 8, 10)):
                for xx in range(m - hw, m + hw + 1):
                    t.px(xx, top - 20 + j, '#e2504e' if (xx - m + 30) // 4 % 2 else '#fff6e0')
            _roof_cat(t, x + 7, top - 1, '#f1ece2')
        t.rect(x - 1, top - 2, x + w + 1, top + 1, light(wall, .45))
        t.rect(x - 1, top + 1, x + w + 1, top + 2, dark(wall, .35))
        windows(x, w, top + 8, wall, 8, 10, 13, 17)
        for y in range(top + 6, base - 14, 34):           # csíkos napellenzők
            for xx in range(x + 3, x + w - 4):
                t.rect(xx, y, xx + 1, y + 3 + (xx % 6 < 3), sign and ('#e2504e' if xx % 6 < 3 else '#fff6e0') or ('#4a9a8c' if xx % 6 < 3 else '#fff6e0'))
            t.rect(x + 3, y + 4, x + w - 4, y + 5, dark(wall, .25))

    # a házsor: egyik kép sem ismétlődik (x, szélesség, magasság a mellvéd aljától)
    tenement(4, 54, 58, '#e8cf9c', '#c65a42')
    panel(62, 58, 70, '#dcd8cc', '#4f9fb8')
    loft(126, 56, 50)
    mansard(190, 58, 54, '#e3a98f')
    shop(252, 52, 62, '#a9c9a4', True)
    tenement(310, 58, 48, '#b9c3dd', '#a9524a')
    panel(374, 60, 64, '#e6d9c4', '#d9774c')
    shop(440, 50, 46, '#eadfc6', False)
    mansard(498, 60, 62, '#d8c07c')
    loft(564, 54, 44)
    tenement(624, 48, 66, '#e9b8a4', '#8a5a4e')
    _roof_cat(t, 318, HORIZON - 48 - 16, '#33303f', '#d6e07a')
    _roof_cat(t, 90, HORIZON - 70 - 1, '#e8924a')

    # fák és bokrok a házak tövében, lefelé párába veszve
    for x in range(-4, t.w, 9):
        r = rnd.randint(8, 14)
        cy = base - rnd.randint(2, 10)
        g = rnd.choice(['#6ea564', '#5d9560', '#82b56c'])
        for j in range(-r, r + 1):
            hw = int((r * r - j * j) ** .5)
            t.rect(x - hw, cy + j, x + hw, cy + j + 1, g)
            t.rect(x - hw, cy + j, x - hw + max(1, hw // 2), cy + j + 1, light(g, .16) if j < 0 else g)
            if j % 3 == 0 and hw > 3:
                t.rect(x - hw // 2, cy + j, x - hw // 2 + 2, cy + j + 1, dark(g, .16))
    t.rect(0, base, t.w, HEIGHT, '#6ea564')
    t.haze(HORIZON + 40, base + 40)
    return t.image()


def build_all():
    """{fájlnév: kép} az assets/roof/ mappába."""
    return {'city_far.png': far_tile(), 'city_mid.png': mid_tile(), 'city_near.png': near_tile()}


if __name__ == '__main__':
    from PIL import Image
    f = build_all()
    out = Image.new('RGBA', (720, HEIGHT), (143, 187, 232, 255))
    for name in f:
        for x in range(0, 720, f[name].width):
            out.alpha_composite(f[name], (x, 0))
    out.resize((1440, HEIGHT * 2), Image.NEAREST).save('/tmp/city_preview.png')
