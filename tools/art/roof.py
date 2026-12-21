"""Háztető (a 10. emelet fölött) és a fölötte lévő felhőszintek grafikája.

A képek az assets/roof/ mappába kerülnek (lásd make_art.py):
  parapet.png     a tető hátsó mellvédje, vízszintesen csempézhető
  rooftops.png    a szomszéd házak teteje a háttérben, csempézhető
  cloud_floor.png a felhőszintek "padlója", csempézhető
  smoke.png       a kémény füstje (3 képkocka)
  pigeon.png      galamb, a tető saját ellensége (4 képkocka)
  obj0..N.png     a tetőn álló tárgyak (kémény, antenna, víztartály...)
A játék a scripts/roof_layer.gd OBJECTS listája alapján tölti be őket.
"""
import math
import random
import numpy as np
from px import Canvas, Ramp, rgb, scaled
from themes import bevel, cat_face, fish, heart, rgb_mix, GINGER, CREAMFUR, BLACK, STEEL, WHITE, RED, BLUE, GREEN, YELLOW, INK

BRICK = Ramp(['#7a2f22', '#a4432f', '#c65d3f', '#e0835c'], '#3d1711')
MORTAR = rgb('#d9c3a5')
STONE = Ramp(['#7d7f8a', '#a3a5ae', '#c7c9d0', '#e8e9ee'], '#3e404a')
RUST = Ramp(['#5a2d1a', '#84462a', '#ad6238', '#d08a55'], '#2e160c')
TIN = Ramp(['#4f6672', '#718b97', '#9ab2bc', '#c9dbe2'], '#27353c')
WOODR = Ramp(['#5a3a20', '#80552f', '#a87644', '#c99a63'], '#33200f')
PIGEON = Ramp(['#56596a', '#7b7f92', '#a3a7b8', '#cfd2de'], '#2b2d3a')
PIGEON_D = Ramp(['#34364a', '#4a4d63', '#62667f', '#80849c'], '#1d1e2b')
NECK = Ramp(['#2f6b5a', '#3f9478', '#6a5fb0', '#9a8fe0'], '#1c3a33')
SMOKE = [(236, 238, 242, 235), (214, 218, 226, 215), (190, 196, 208, 190)]


def bricks(c, x0, y0, x1, y1, ramp=BRICK, bw=8, bh=4, seed=3):
    """Téglafal: soronként eltolt téglák, habarcs-hézagokkal, néhány eltérő árnyalattal."""
    rnd = random.Random(seed)
    c.fill(c.rect(x0, y0, x1, y1), MORTAR)
    row = 0
    y = y0
    while y < y1:
        off = (bw // 2) if row % 2 else 0
        x = x0 - off
        while x < x1:
            a, b = max(x0, x), min(x1, x + bw - 1)
            if b > a:
                t = rnd.choice([1, 1, 2, 2, 2, 3, 0])
                if c.k > 1:
                    # natív felbontás: fél pixel széles fuga, 1 képpontos élfény és -árnyék, kopott felület
                    b2 = min(x1, x + bw - c.u)
                    br = c.rect(a, y, b2, min(y1, y + bh - c.u))
                    c.fill(br, ramp[t])
                    c.fill(c.edge_of(br, ((0, -1),)), ramp[min(3, t + 1)])
                    c.fill(c.edge_of(br, ((0, 1), (1, 0))), ramp[max(0, t - 1)])
                    c.speckle(br, [ramp[max(0, t - 1)], ramp[min(3, t + 1)]], 0.06, seed=rnd.randrange(10000))
                    x += bw
                    continue
                c.fill(c.rect(a, y, b, min(y1, y + bh - 1)), ramp[t])
                if b - a > 2 and y + 1 < y1:
                    c.fill(c.rect(a, y, b, y + 1), ramp[min(3, t + 1)])
            x += bw
        y += bh
        row += 1


def parapet():
    """A tető hátsó mellvédje: alacsony téglafal kőfedlappal. 64 px széles, csempézhető."""
    w, h = 64, 26
    c = Canvas(w, h)
    bricks(c, 0, 6, w, h, seed=11)
    # kőfedlap, kicsit kiáll
    c.fill(c.rect(0, 0, w, 6), STONE[2])
    c.fill(c.rect(0, 0, w, 1), STONE[3])
    c.fill(c.rect(0, 4, w, 5), STONE[1])
    c.fill(c.rect(0, 5, w, 6), STONE.line)
    c.fill(c.rect(0, 6, w, 7), BRICK.line)
    for x in (0, 32):
        c.fill(c.rect(x, 1, x + 1, 5), STONE[1])
    # moha és repedés
    for (x, y) in ((9, 5), (10, 5), (11, 4), (40, 5), (41, 5), (52, 4)):
        c.px(x, y, GREEN[1])
    c.fill(c.rect(0, h - 2, w, h), BRICK[0])
    return c


def smoke_frames():
    """Füstpamacsok: 3 képkocka, egyre feljebb szálló és szétoszló füst."""
    frames = []
    for i in range(3):
        c = Canvas(22, 30)
        puffs = [
            [(10, 25, 4.0), (13, 18, 4.6), (9, 10, 5.0)],
            [(11, 24, 3.6), (8, 17, 4.6), (12, 9, 5.2), (15, 3, 3.0)],
            [(9, 25, 3.2), (12, 19, 4.2), (8, 12, 4.8), (11, 4, 4.0)],
        ][i]
        for k, (x, y, r) in enumerate(puffs):
            m = c.ellipse(x, y, r, r * 0.85)
            c.fill(m, SMOKE[min(2, k)])
            hi = c.ellipse(x - 1, y - 1, r * 0.55, r * 0.45)
            c.fill(hi & m, (250, 251, 253, SMOKE[min(2, k)][3]))
        frames.append(c)
    return frames


def chimney():
    """Tégla kémény kőfedlappal és kéménykalappal; a tetején kormos cica les ki."""
    c = Canvas(40, 74)
    bricks(c, 6, 22, 34, 72, seed=5)
    shade = c.rect(30, 22, 34, 72)
    a = c.a.astype(np.int16); a[shade, :3] = (a[shade, :3] * 0.72).astype(np.int16); c.a[:] = a.astype(np.uint8)   # árnyékos oldal
    c.vl(30, 22, 72, BRICK.line)
    c.fill(c.rect(5, 22, 6, 72), BRICK.line); c.fill(c.rect(34, 22, 35, 72), BRICK.line)
    # bádog szegély a tető felé
    bevel(c, 3, 68, 37, 74, TIN)
    for x in np.arange(6, 36, 4):
        c.vl(x, 69, 73, TIN[1])
    # kőfedlap
    bevel(c, 2, 16, 38, 23, STONE)
    c.speckle(c.rect(3, 17, 37, 22), [STONE[1], STONE[3]], 0.08, seed=4)
    c.hl(2.5, 37.5, 22, STONE[0])
    # kürtő és kéménykalap
    c.fill(c.rect(11, 9, 29, 16), BLACK[1]); c.fill(c.rect(12, 10, 28, 16), BLACK[0])
    for x in (10, 28):
        leg = c.rect(x, 6, x + 2, 16)
        c.tube(leg, x + 1, 6, x + 1, 16, 1, TIN)
    cap = c.poly([(6, 7), (20, 1), (34, 7), (34, 8), (6, 8)])
    c.ball(cap, 14, 0, 26, 12, TIN)
    for x in np.arange(10, 32, 3):                                  # bádog hornyok
        c.line(x, 7.5, 20 + (x - 20) * 0.3, 2, TIN[1], mask=cap)
    c.hl(6, 34, 7.5, TIN[0])
    # kormos cica a kürtőben: fülek, világító szemek
    for ex in (15.5, 23.5):
        c.fill(c.poly([(ex - 1.5, 11), (ex - 0.5, 9.2), (ex + 0.7, 11)]), BLACK[2])
    for ex in (17.5, 21.5):
        c.fill(c.ellipse(ex, 12.5, 0.9, 0.7), rgb('#c8f25a'))
        c.vl(ex, 12, 13, INK); c.dot(ex - 0.5, 12, rgb('#ffffff'))
    # korom és moha
    for k in range(6):
        c.line(12 + k * 0.3, 23 + k, 12.5 + k * 0.4, 25 + k * 1.2, (40, 20, 15, 120))
    rnd = random.Random(6)
    for _ in range(18):
        x, y = rnd.uniform(6, 22), rnd.uniform(64.5, 67.5)
        c.dot(x, y, GREEN[rnd.randint(1, 3)])
    c.outline()
    return c


def antenna():
    """Régi tévéantenna árbócon; a keresztrúdon galamb ül, a tövében kábel tekereg."""
    c = Canvas(56, 96)
    mast = c.rect(26, 8, 29, 92)
    c.tube(mast, 27.5, 8, 27.5, 92, 1.6, STEEL)
    for y in np.arange(14, 90, 9):                                  # bilincsek
        c.fill(c.rect(25.5, y, 29.5, y + 1), STEEL[0]); c.hl(25.5, 29.5, y, STEEL[3])
    # merevítő huzalok (feszes acélsodrony)
    c.line(27, 50, 6, 92, STEEL[0]); c.line(28, 50, 50, 92, STEEL[0])
    c.line(27.5, 50.5, 6.5, 92, (120, 126, 140, 120)); c.line(28.5, 50.5, 50.5, 92, (120, 126, 140, 120))
    # vízszintes tartórúd és az elemek (yagi)
    boom = c.rect(6, 20, 52, 22)
    c.tube(boom, 6, 21, 52, 21, 1, STEEL)
    for i, x in enumerate((8, 15, 22, 34, 41, 48)):
        hh = 12 - abs(i - 2.5) * 1.6
        el = c.rect(x, 21 - hh, x + 1, 21 + hh)
        c.fill(el, STEEL[1]); c.vl(x, 21 - hh, 21 + hh, STEEL[3])
        c.fill(c.ellipse(x + 0.5, 21 - hh, 0.6, 0.6), STEEL[0]); c.fill(c.ellipse(x + 0.5, 21 + hh, 0.6, 0.6), STEEL[0])
    # felső kis dipól
    c.fill(c.rect(18, 9, 38, 10), STEEL[2]); c.hl(18, 38, 9, STEEL[3])
    c.fill(c.rect(18, 6, 19, 13), STEEL[1]); c.fill(c.rect(37, 6, 38, 13), STEEL[1])
    box = c.rect(25, 23, 30, 28)
    c.ball(box, 26, 23, 6, 6, Ramp(['#8a8f99', '#b5bac3', '#d6dae0', '#f0f2f5'], '#3e424a'))
    # talp
    bevel(c, 20, 90, 36, 95, STONE)
    c.speckle(c.rect(21, 91, 35, 94), [STONE[1]], 0.15, seed=7)
    # kábel
    cable = c.curve([(29, 60), (33, 70), (31, 80), (38, 90), (46, 93)], 0.7)
    c.fill(cable, BLACK[1]); c.fill(c.edge_of(cable, ((-1, 0), (0, -1))), BLACK[3])
    c.outline()
    _sitting_pigeon(c, 41, 19)
    return c


def _sitting_pigeon(c, x, y, flip=False):
    """Kis ülő galamb; (x, y) a lába helye."""
    s = -1 if flip else 1
    body = c.ellipse(x, y - 4, 5, 3.6)
    c.ball(body, x, y - 4, 5, 3.6, PIGEON)
    wing = c.ellipse(x - s * 1, y - 3.6, 3.6, 2.2)
    c.ball(wing & body, x - s * 1, y - 4.5, 4, 2.6, PIGEON_D)
    for k in range(3):
        c.line(x - s * (1 + k * 1.1), y - 4.5, x - s * (2 + k * 1.1), y - 2.2, PIGEON_D[0], mask=wing & body)
    c.fill(c.poly([(x - s * 4, y - 4.5), (x - s * 7.5, y - 3.5), (x - s * 7.5, y - 2.2), (x - s * 4, y - 2.6)]), PIGEON_D[1])
    head = c.ellipse(x + s * 4, y - 8, 2.6, 2.6)
    c.ball(head, x + s * 4, y - 8, 2.6, 2.6, PIGEON)
    neck = c.ellipse(x + s * 3.5, y - 5.8, 2.2, 1.4) & ~head
    c.ball(neck, x + s * 3.5, y - 6, 2.2, 1.6, NECK)
    c.fill(c.ellipse(x + s * 5, y - 8.6, 0.6, 0.6), rgb('#ff8a3c')); c.dot(x + s * 5, y - 8.6, INK)
    c.fill(c.poly([(x + s * 6.2, y - 8.4), (x + s * 7.8, y - 7.8), (x + s * 6.2, y - 7.4)]), YELLOW[2])
    c.dot(x + s * 6.3, y - 8.6, rgb('#f4f1e6'))
    for fx in (x - 1, x + 1):
        c.line(fx, y - 1, fx, y, rgb('#e0707a')); c.line(fx - 0.5, y, fx + 0.5, y, rgb('#e0707a'))


def dish():
    """Parabolaantenna rozsdás konzolon."""
    c = Canvas(46, 50)
    pole = c.rect(21, 30, 24, 46)
    c.tube(pole, 22.5, 30, 22.5, 46, 1.6, STEEL)
    bevel(c, 14, 44, 32, 49, STONE)
    for (bx, by) in ((16, 46.5), (30, 46.5)):
        c.fill(c.ellipse(bx, by, 0.8, 0.8), STEEL[1]); c.dot(bx - 0.5, by - 0.5, STEEL[3])
    # tányér (ferdén néz felfelé)
    d = c.ellipse(22, 19, 18, 13, -0.5)
    c.ball(d, 18, 15, 22, 17, WHITE, thr=(0.35, 0.6, 0.9), ang=-0.5)
    inner = c.ellipse(23, 19, 14.5, 9.5, -0.5)
    c.ball(inner & d, 27, 23, 18, 13, WHITE, thr=(0.25, 0.5, 0.8), ang=-0.5)
    rim = c.edge_of(d)
    c.fill(rim, WHITE[0])
    c.fill(c.edge_of(d, ((0, -1), (-1, 0))), WHITE[3])
    # rozsdafolyás a tányéron
    for (x, y, n) in ((14, 22, 4), (18, 27, 3)):
        for k in range(n * 2):
            c.dot(x + k * 0.15, y + k * 0.5, RUST[2] if k % 3 else RUST[1])
    # tartókarok és fej (LNB)
    for (x0, y0) in ((12, 24), (30, 12)):
        c.line(x0, y0, 36, 30, STEEL[0]); c.line(x0 + 0.5, y0, 36.5, 30, STEEL[2])
    head = c.rect(34, 27, 41, 33)
    bevel(c, 34, 27, 41, 33, STEEL)
    c.fill(c.ellipse(37.5, 30, 1.2, 1.2), BLACK[1])
    c.fill(c.ellipse(35.5, 28.5, 0.6, 0.6), RED[2])
    c.outline()
    return c


def water_tank():
    """Fa víztartály acéllábakon, pántokkal és létrával."""
    c = Canvas(52, 96)
    # lábak és merevítők
    for x in (8, 41):
        leg = c.rect(x, 56, x + 3, 94)
        c.tube(leg, x + 1.5, 56, x + 1.5, 94, 1.6, STEEL)
    c.line(10, 60, 43, 93, STEEL[0]); c.line(42, 60, 9, 93, STEEL[0])
    c.line(10.5, 60, 43.5, 93, STEEL[2]); c.line(42.5, 60, 9.5, 93, STEEL[2])
    br = c.rect(6, 72, 46, 74)
    c.tube(br, 6, 73, 46, 73, 1, STEEL)
    for x in (5, 38):
        bevel(c, x, 93, x + 9, 96, STONE)
    # tartály: függőleges dongák erezettel
    body = c.rect(5, 18, 47, 58)
    c.tube(body, 26, 18, 26, 58, 22, WOODR, thr=(0.28, 0.5, 0.82))
    c.grain(body, WOODR[1], spacing=2.5, wave=0.4, freq=0.3, seed=11, vertical=True, gap=0.35)
    for x in range(8, 47, 5):
        c.vl(x, 19, 58, WOODR[0]); c.vl(x + 0.5, 19, 58, WOODR[3] if 12 < x < 30 else WOODR[2])
    for y in (24, 38, 52):
        hoop = c.rect(5, y, 47, y + 2)
        c.tube(hoop, 26, y, 26, y + 2, 22, TIN, thr=(0.28, 0.5, 0.82))
        c.hl(5, 47, y, TIN[3]); c.hl(5, 47, y + 1.5, TIN[0])
        for x in (10, 26, 42):
            c.dot(x, y + 1, TIN[0])
    # szivárgó víz egy csíkban
    for k in range(10):
        c.dot(20, 40 + k, (120, 180, 220, 140))
    c.fill(c.rect(4, 57, 48, 59), WOODR.line)
    # kúpos tető gombbal
    roofm = c.poly([(2, 18), (26, 4), (50, 18)])
    c.ball(roofm, 18, 4, 30, 18, TIN)
    for x in np.arange(6, 48, 4):
        c.line(x, 18, 26 + (x - 26) * 0.15, 5, TIN[1], mask=roofm)
    c.fill(c.rect(2, 17, 50, 19), TIN[0]); c.hl(2, 50, 17, TIN[2])
    knob = c.ellipse(26, 3.5, 2, 2)
    c.ball(knob, 26, 3.5, 2, 2, TIN)
    # létra
    for x in (36, 42):
        c.fill(c.rect(x, 22, x + 1, 94), STEEL[2]); c.vl(x, 22, 94, STEEL[3])
    for y in range(26, 94, 6):
        c.fill(c.rect(36, y, 43, y + 1), STEEL[1]); c.hl(36, 43, y, STEEL[3])
    # halas tábla
    sign = c.rect(12, 30, 28, 37)
    c.fill(sign, rgb('#f4ecd8')); c.fill(c.edge_of(sign, ((0, 1), (1, 0))), rgb('#c9bb98'))
    fish(c, 15, 33, 9, BLUE[1], eye=rgb('#f4ecd8'))
    for (x, y) in ((12.5, 30.5), (27, 30.5)):
        c.dot(x, y, STEEL[0])
    c.outline()
    return c


def vent():
    """Forgó szellőző turbina bádog csövön."""
    c = Canvas(30, 46)
    pipe = c.rect(10, 22, 20, 42)
    c.tube(pipe, 15, 22, 15, 42, 5, TIN)
    for y in (28, 35):
        c.hl(10, 20, y, TIN[0]); c.hl(10, 20, y + 0.5, TIN[3])
    bevel(c, 6, 40, 24, 45, TIN)
    ball = c.ellipse(15, 13, 11, 10)
    c.ball(ball, 15, 13, 11, 10, STEEL)
    for k in range(-4, 5):
        x = 15 + k * 2.5
        pts = [(x - 1.5 + 2.5 * math.sin(t * math.pi) * (1 - abs(k) / 5), 3 + t * 20) for t in np.arange(0, 1.01, 0.05)]
        c.polyline(pts, STEEL[0], mask=ball)
        c.polyline([(px_ + 0.5, py_) for px_, py_ in pts], STEEL[3] if k < 0 else STEEL[2], mask=ball)
    ring = c.rect(8, 21, 22, 24)
    c.tube(ring, 15, 21, 15, 24, 7, TIN)
    c.hl(8, 22, 21, TIN[3])
    top = c.ellipse(15, 3, 2, 1.6)
    c.ball(top, 15, 3, 2, 1.6, STEEL)
    c.outline()
    return c


def skylight():
    """Tetőablak: az üveg alól gyanakvó kutya néz fel."""
    c = Canvas(54, 34)
    bevel(c, 2, 8, 52, 32, TIN)
    c.fill(c.rect(6, 12, 48, 28), rgb('#2d4a66'))
    for y in np.arange(12, 28, c.u):
        t = (y - 12) / 16
        c.fill(c.rect(6, y, 48, y + c.u), rgb_mix(rgb('#1d3248'), rgb('#3a5f80'), t))
    c.fill(c.rect(26, 12, 28, 28), TIN[1]); c.vl(26, 12, 28, TIN[3]); c.vl(27.5, 12, 28, TIN[0])
    # kutyafej az üveg mögött: lógó fülek, világos pofa, felfelé leső szemek
    brown = Ramp(['#5b3519', '#86542a', '#b07840', '#d29f66'], '#2f1c0d')
    cream = Ramp(['#a88a68', '#d4b88f', '#f0dcb8', '#fff3da'], '#5e4630')
    pane = c.rect(6, 13, 26, 28)
    h = c.ellipse(16, 23, 7.5, 6.5) & pane
    c.ball(h, 16, 23, 7.5, 6.5, brown)
    for ex in (9.5, 22.5):
        ear = c.ellipse(ex, 23, 2.4, 5.0) & pane
        c.ball(ear, ex, 23, 2.4, 5.0, Ramp(['#3d2412', '#5b3519', '#74461f', '#8a5a30'], '#2f1c0d'))
    sn = c.ellipse(16, 26, 4.2, 3.0) & pane
    c.ball(sn, 16, 26, 4.2, 3.0, cream)
    nose = c.ellipse(16, 24.6, 1.5, 1.1)
    c.fill(nose, INK); c.dot(15.5, 24.2, rgb('#8a8a9a'))
    c.line(16, 25.6, 16, 26.6, cream.line)
    for ex in (13, 19):
        c.fill(c.ellipse(ex, 20.5, 1.6, 1.6) & pane, rgb('#ffffff'))
        c.fill(c.ellipse(ex + 0.3, 20.0, 0.8, 0.8) & pane, INK)
        c.dot(ex, 19.5, rgb('#ffffff'))
    c.line(11, 18, 14.5, 17.4, INK); c.line(17.5, 17.4, 21, 18, INK)
    # üveg: halvány kékes réteg, ferde tükröződések
    pane_all = c.rect(6, 12, 48, 28)
    a = c.a.astype(np.int16); a[pane_all, 2] += 18; a[pane_all, 1] += 6; c.a[:] = np.clip(a, 0, 255).astype(np.uint8)
    for (x0_, w_) in ((31, 3), (37, 1.5), (8, 1.5)):
        for k in np.arange(0, 16, c.u):
            for dx in np.arange(0, w_, c.u):
                c.dot(x0_ + dx + k * 0.5, 27.5 - k, (190, 225, 245, 110))
    # kitámasztó fogantyú
    hdl = c.rect(24, 4, 30, 8)
    c.tube(hdl, 24, 6, 30, 6, 2, TIN)
    c.outline()
    return c


def clothesline():
    """Ruhaszárító kötél két oszlop között: zokni, halcsontváz, cicás póló."""
    c = Canvas(120, 70)
    for x in (6, 113):
        post = c.rect(x - 1, 8, x + 2, 66)
        c.tube(post, x + 0.5, 8, x + 0.5, 66, 1.8, STEEL)
        arm = c.rect(x - 5, 9, x + 6, 11)
        c.tube(arm, x - 5, 10, x + 6, 10, 1, STEEL)
        bevel(c, x - 5, 64, x + 6, 69, STONE)

    def rope_y(x):
        t = (x - 6) / 107.0
        return 11 + 9 * math.sin(math.pi * t)
    rope = [(x, rope_y(x)) for x in np.arange(6.5, 113, 0.5)]
    c.polyline(rope, rgb('#efe6d2'))
    c.polyline([(x, y + 0.5) for x, y in rope], rgb('#b9ae96'))

    def peg(x, y):
        pg = c.rect(x - 0.5, y - 1.5, x + 1, y + 1.5)
        c.fill(pg, WOODR[2]); c.vl(x - 0.5, y - 1.5, y + 1.5, WOODR[3]); c.hl(x - 0.5, x + 1, y + 0.5, STEEL[1])

    # zokni (csíkos, kötött)
    def sock(x, col, stripe):
        y = rope_y(x) + 0.5
        sm = c.rect(x, y, x + 5, y + 12) | c.rect(x, y + 9, x + 9, y + 14) | c.ellipse(x + 8, y + 11.5, 1.5, 2.5)
        c.ball(sm, x + 1, y + 2, 9, 14, col)
        for yy in (y + 2, y + 6):
            c.fill(c.rect(x, yy, x + 5, yy + 2) & sm, stripe)
        for yy in np.arange(y + 0.5, y + 14, 1):                     # kötésminta
            for xx in np.arange(x + 0.5, x + 9, 1.5):
                c.dot(xx + (0.5 if int(yy * 2) % 2 else 0), yy, col[1])
        heel = c.ellipse(x + 8, y + 12, 1.8, 2.2) & sm
        c.fill(heel, col[0])
        peg(x + 2, y)
    sock(16, RED, rgb('#fff3da'))
    sock(28, BLUE, rgb('#fff3da'))
    # cicás póló
    tx, ty = 46, rope_y(58) + 0.5
    shirt = c.poly([(tx, ty), (tx + 7, ty), (tx + 10, ty + 2), (tx + 15, ty + 2), (tx + 18, ty), (tx + 25, ty),
                    (tx + 30, ty + 7), (tx + 25, ty + 10), (tx + 22, ty + 7), (tx + 22, ty + 26), (tx + 3, ty + 26),
                    (tx + 3, ty + 7), (tx, ty + 10), (tx - 5, ty + 7)])
    c.ball(shirt, tx + 6, ty, 26, 30, YELLOW)
    c.line(tx + 3, ty + 7, tx + 3, ty + 25, YELLOW[1]); c.line(tx + 22, ty + 7, tx + 22, ty + 25, YELLOW[1])
    c.polyline([(tx + 10, ty + 2), (tx + 12.5, ty + 4), (tx + 15, ty + 2)], YELLOW[1])
    for k in range(3):
        c.line(tx + 6 + k * 6, ty + 21, tx + 8 + k * 6, ty + 25.5, YELLOW[1], mask=shirt)
    cat_face(c, tx + 12.5, ty + 15, 5.2, GINGER, muzzle=CREAMFUR)
    peg(tx + 4, ty - 0.5); peg(tx + 21, ty - 0.5)
    # halcsontváz
    hx, hy = 86, rope_y(92) + 3
    bone = rgb('#f4f1e6'); bsh = rgb('#cfc9b4')
    c.fill(c.rect(hx, hy + 5, hx + 16, hy + 6), bone); c.hl(hx, hx + 16, hy + 5.5, bsh)
    for k in np.arange(2, 13, 2.2):
        c.polyline([(hx + k, hy + 5), (hx + k - 0.6, hy + 3.5), (hx + k - 1.2, hy + 2)], bone)
        c.polyline([(hx + k, hy + 6), (hx + k - 0.6, hy + 7.5), (hx + k - 1.2, hy + 9)], bone)
    tail = c.poly([(hx + 16, hy + 5.5), (hx + 21, hy + 1), (hx + 21, hy + 10)])
    c.fill(tail, bone)
    for dy in (-3, -1.5, 1.5, 3):
        c.line(hx + 16.5, hy + 5.5, hx + 21, hy + 5.5 + dy, bsh)
    head = c.ellipse(hx - 2, hy + 5.5, 4, 4)
    c.fill(head, bone); c.fill(c.edge_of(head, ((0, 1), (1, 0))), bsh)
    c.fill(c.ellipse(hx - 3, hy + 4.5, 0.9, 0.9), INK)
    c.fill(c.poly([(hx - 6, hy + 6.5), (hx - 3.5, hy + 6), (hx - 6, hy + 7.5)]), INK)
    peg(hx + 8, hy - 1)
    c.outline()
    return c


def stair_house():
    """Lépcsőházi feljáró: kis téglaház bádogtetővel, macskaajtós vasajtóval."""
    c = Canvas(72, 92)
    bricks(c, 5, 16, 67, 90, seed=9)
    shade = c.rect(61, 16, 67, 90)
    a = c.a.astype(np.int16); a[shade, :3] = (a[shade, :3] * 0.72).astype(np.int16); c.a[:] = a.astype(np.uint8)
    c.vl(61, 16, 90, BRICK.line)
    c.fill(c.rect(4, 16, 5, 90), BRICK.line); c.fill(c.rect(67, 16, 68, 90), BRICK.line)
    # tető alatti árnyék
    c.fill(c.rect(5, 17, 67, 19), (40, 15, 10, 90))
    # ferde bádogtető, korcolt lemezekkel
    roofm = c.poly([(1, 17), (8, 6), (71, 10), (71, 17)])
    c.ball(roofm, 10, 2, 70, 30, TIN)
    c.fill(c.edge_of(roofm, ((0, -1),)), TIN[3])
    for x in range(14, 70, 9):
        c.vl(x, 9.3 + (x - 8) * 0.06, 15, TIN[0]); c.vl(x + 0.5, 9.3 + (x - 8) * 0.06, 15, TIN[3])
    c.fill(c.rect(1, 15, 71, 17), TIN[0]); c.hl(1, 71, 15, TIN[2])
    # vasajtó szegecsekkel
    bevel(c, 20, 34, 52, 90, TIN, base=1)
    for (ya, yb) in ((38, 58), (62, 87)):
        pnl = c.rect(23, ya, 49, yb)
        c.fill(pnl, TIN[2])
        c.fill(c.edge_of(pnl, ((0, -1), (-1, 0))), TIN[0])
        c.fill(c.edge_of(pnl, ((0, 1), (1, 0))), TIN[3])
    for y in np.arange(36, 89, 4):
        c.dot(21.5, y, TIN[0]); c.dot(50, y, TIN[0])
    kn = c.ellipse(46, 61, 1.8, 1.8)
    c.ball(kn, 46, 61, 1.8, 1.8, YELLOW)
    # rozsdacsurgás
    for k in range(10):
        c.dot(30 + k * 0.1, 58 + k * 0.5, RUST[2] if k % 2 else RUST[1])
    # macskaajtó billenőlappal
    c.fill(c.rect(30, 74, 42, 88), BLACK[1]); c.fill(c.rect(31, 75, 41, 88), BLACK[0])
    flap = c.rect(31, 75, 41, 85)
    c.fill(flap, (40, 50, 60, 200))
    for ex in (34, 38):
        c.fill(c.ellipse(ex, 80.5, 0.9, 0.7), rgb('#c8f25a')); c.vl(ex, 80, 81, INK)
    c.hl(31, 41, 75, BLACK[3])
    # mancsos tábla és lámpa
    sign = c.rect(27, 22, 45, 31)
    bevel(c, 27, 22, 45, 31, Ramp(['#1f4f37', '#2f6e4f', '#4f9a72', '#7fc79c'], '#10281c'), base=1)
    c.fill(c.ellipse(36, 28, 2.6, 2.0), rgb('#f4f1e6'))
    for (x, y) in ((32.5, 26), (35, 24.5), (37.5, 24.5), (40, 26)):
        c.fill(c.ellipse(x, y, 1.0, 1.1), rgb('#f4f1e6'))
    lamp = c.rect(56, 24, 61, 30)
    c.ball(lamp, 57, 25, 5, 6, YELLOW)
    c.fill(c.rect(55, 22, 62, 24), BLACK[1]); c.hl(55, 62, 22, BLACK[3])
    c.fill(c.rect(56, 30, 61, 31), BLACK[1])
    for x in (57.5, 59.5):
        c.vl(x, 24, 30, YELLOW[1])
    c.outline()
    # lámpafény a falon
    glow_m = c.ellipse(58.5, 27, 7, 6) & (c.a[:, :, 3] > 0) & ~lamp & c.rect(5, 16, 67, 90)
    a = c.a.astype(np.int16); a[glow_m, 0] += 30; a[glow_m, 1] += 20; c.a[:] = np.clip(a, 0, 255).astype(np.uint8)
    return c


def pigeon_coop():
    """Galambdúc lábakon, a nyílásokban galambok."""
    c = Canvas(60, 84)
    for x in (10, 47):
        leg = c.rect(x, 50, x + 3, 82)
        c.tube(leg, x + 1.5, 50, x + 1.5, 82, 1.6, WOODR)
    c.line(12, 66, 48, 66, WOODR[1]); c.fill(c.rect(8, 66, 52, 68), WOODR[1]); c.hl(8, 52, 66, WOODR[3])
    for x in (6, 43):
        bevel(c, x, 81, x + 11, 84, STONE)
    bevel(c, 4, 20, 56, 52, WOODR)
    planks = c.rect(5, 21, 55, 51)
    c.grain(planks, WOODR[1], spacing=1.6, wave=0.3, freq=0.25, seed=21, vertical=True)
    for x in range(10, 56, 6):
        c.vl(x, 21, 51, WOODR[0]); c.vl(x + 0.5, 21, 51, WOODR[3])
    # cseréptető
    roofm = c.poly([(0, 21), (30, 5), (60, 21)])
    c.ball(roofm, 20, 4, 40, 20, RED)
    for y in np.arange(8, 21, 3):
        c.fill(c.rect(0, y, 60, y + c.u) & roofm, RED[0])
        off = 1.5 if int(y) % 2 else 0
        for x in np.arange(2 + off, 60, 3):
            if c.at(roofm, min(x, 59.5), min(y + 1, 83)):
                c.vl(x, y, y + 3, RED[0]); c.dot(x + 0.5, y + 0.5, RED[3])
    c.fill(c.rect(0, 20, 60, 22), RED[0]); c.hl(0, 60, 20, RED[2])
    # nyílások
    for i, x in enumerate((10, 26, 42)):
        hole = c.ellipse(x + 4, 34, 5, 6) | c.rect(x - 1, 34, x + 9, 41)
        c.fill(hole, BLACK[0])
        c.fill(c.edge_of(hole, ((0, -1), (-1, 0))), WOODR.line)
        perch = c.rect(x - 2, 41, x + 10, 43)
        c.tube(perch, x - 2, 42, x + 10, 42, 1, WOODR)
        if i != 1:
            head = c.ellipse(x + 4, 35, 3, 3)
            c.ball(head, x + 4, 35, 3, 3, PIGEON)
            c.fill(c.ellipse(x + 5, 34.2, 0.6, 0.6), rgb('#ff8a3c')); c.dot(x + 5, 34.2, INK)
            c.fill(c.poly([(x + 6.6, 35), (x + 8, 35.6), (x + 6.6, 36.2)]), YELLOW[2])
            neck = c.rect(x + 2, 38, x + 7, 41) | c.ellipse(x + 4.5, 38, 2.5, 1)
            c.ball(neck, x + 4, 38, 3, 3, NECK)
    hm = c.ellipse(29.75, 26, 3.6, 3.2)
    heart(c, 26.5, 23.5, RED[2], RED[3])
    c.outline()
    return c


def flower_box():
    """Tetőkert: láda macskamentával és napraforgóval, mellette locsolókanna."""
    c = Canvas(64, 52)
    bevel(c, 3, 34, 45, 50, WOODR)
    c.grain(c.rect(4, 35, 44, 49), WOODR[1], spacing=1.6, wave=0.3, freq=0.2, seed=17)
    for x in range(10, 45, 7):
        c.vl(x, 35, 49, WOODR[0]); c.vl(x + 0.5, 35, 49, WOODR[3])
    c.fill(c.rect(4, 33, 44, 35), rgb('#4a2f1c'))
    c.speckle(c.rect(4, 33, 44, 35), [rgb('#6a4a30'), rgb('#2f1c10')], 0.3, seed=5)
    # macskamenta: lándzsás levelek szárakon
    rnd = random.Random(8)
    for x in np.arange(6, 43, 2.2):
        hgt = rnd.uniform(6, 14)
        sway = rnd.uniform(-1, 1)
        stem = [(x + sway * (k / hgt) ** 2, 33 - k) for k in np.arange(0, hgt, 0.5)]
        c.polyline(stem, GREEN[1])
        for k in np.arange(2, hgt, 2.5):
            px_, py_ = x + sway * (k / hgt) ** 2, 33 - k
            for sd in (-1, 1):
                leaf = c.ellipse(px_ + sd * 1.1, py_ + 0.3, 1.2, 0.55, sd * 0.5)
                c.fill(leaf, GREEN[2 if sd < 0 else 1])
        tip = c.ellipse(stem[-1][0], stem[-1][1] - 0.5, 0.7, 1.2)
        c.fill(tip, rgb('#b7a4e6'))
    # napraforgó
    stem = c.rect(24, 8, 25, 33)
    c.fill(stem, GREEN[1]); c.vl(24, 8, 33, GREEN[2])
    leaf = c.ellipse(28, 22, 3, 1.6, -0.3)
    c.ball(leaf, 28, 22, 3, 1.6, GREEN, ang=-0.3)
    c.line(25, 22.5, 30.5, 21.2, GREEN[1], mask=leaf)
    for a in range(0, 360, 30):                                     # szirmok
        ra = math.radians(a)
        pet = c.ellipse(24.5 + math.cos(ra) * 4.2, 8 + math.sin(ra) * 4.2, 2.2, 1.0, ra)
        c.ball(pet, 24.5 + math.cos(ra) * 3.6, 8 + math.sin(ra) * 3.6 - 0.5, 2.6, 1.6, YELLOW, ang=ra)
    disc = c.ellipse(24.5, 8, 3.2, 3.2)
    c.fill(disc, WOODR[0])
    for yy in np.arange(5.5, 11, 1):
        for xx in np.arange(22 + (0.5 if int(yy) % 2 else 0), 27.5, 1):
            if c.at(disc, xx, yy):
                c.dot(xx, yy, WOODR[1])
    c.dot(23.5, 6.5, WOODR[3]); c.dot(24, 6.5, WOODR[2])
    # locsolókanna
    can = c.rect(49, 36, 60, 50)
    c.tube(can, 54.5, 36, 54.5, 50, 6, TIN)
    c.hl(49, 60, 39, TIN[0]); c.hl(49, 60, 47, TIN[0])
    spout = c.curve([(49, 44), (45, 40), (43, 35)], 1.0)
    c.ball(spout, 45, 38, 4, 5, TIN)
    rose = c.rect(41, 33, 45, 35)
    c.fill(rose, TIN[2])
    for x in np.arange(41.5, 45, 1):
        c.dot(x, 33.5, TIN[0])
    handle = c.ellipse(60, 42, 4, 5) & ~c.ellipse(60, 42, 2.4, 3.4) & c.rect(60, 30, 64, 52)
    c.ball(handle, 61, 40, 4, 5, TIN)
    c.outline()
    return c


def rooftops_tile():
    """A szomszéd házak teteje párás kékben (középső háttér); vízszintesen csempézhető."""
    w, h = 256, 150
    c = Canvas(w, h)
    rnd = random.Random(2026)
    far = ['#a3c6de', '#90b6d2']
    mid = ['#7ba0c0', '#688db0', '#587ca0', '#496c8f']
    lit = '#f6e7a8'
    # hátsó sor: magasabb, halványabb házak
    x = 0
    while x < w:
        bw = rnd.choice([26, 32, 38])
        bh = rnd.randint(70, 118)
        x1 = min(w, x + bw)
        c.fill(c.rect(x, h - bh, x1, h), rgb(far[0]))
        c.fill(c.rect(x1 - 3, h - bh, x1, h), rgb(far[1]))
        for yy in range(h - bh + 5, h - 4, 7):
            for xx in range(x + 3, x1 - 5, 6):
                c.fill(c.rect(xx, yy, xx + 3, yy + 4), rgb(far[1]))
        if rnd.random() < 0.5 and x + 12 < w:
            c.fill(c.rect(x + 8, h - bh - 9, x + 9, h - bh), rgb(far[1]))
            c.fill(c.rect(x + 5, h - bh - 8, x + 12, h - bh - 7), rgb(far[1]))
        x += bw + rnd.choice([0, 3, 8])
    # első sor: közelebbi tetők kéménnyel, antennával, víztartállyal
    x = -10
    while x < w:
        bw = rnd.choice([44, 52, 60, 70])
        bh = rnd.randint(34, 78)
        x0c, x1 = max(0, x), min(w, x + bw)
        top = h - bh
        c.fill(c.rect(x0c, top, x1, h), rgb(mid[0]))
        c.fill(c.rect(x0c, top, x1, top + 3), rgb(mid[1]))            # mellvéd
        c.fill(c.rect(x0c, top + 3, x1, top + 4), rgb(mid[2]))
        c.fill(c.rect(max(0, x1 - 5), top, x1, h), rgb(mid[1]))
        for yy in range(top + 8, h - 3, 9):
            c.fill(c.rect(x0c, yy + 7, x1, yy + 8), rgb(mid[1]))
            for xx in range(x + 4, x + bw - 8, 8):
                if xx < 0 or xx + 5 > w:
                    continue
                colr = lit if rnd.random() < 0.12 else mid[2]
                c.fill(c.rect(xx, yy, xx + 5, yy + 5), rgb(colr))
                c.px(xx, yy, rgb(mid[1]) if colr != lit else rgb('#fff6cf'))
        kind = rnd.choice(['chimney', 'antenna', 'tank', 'none', 'antenna', 'chimney'])
        px0 = x + rnd.randint(6, max(7, bw - 22))
        if 0 <= px0 and px0 + 14 < w:
            if kind == 'chimney':
                c.fill(c.rect(px0, top - 10, px0 + 7, top), rgb(mid[2]))
                c.fill(c.rect(px0 - 1, top - 12, px0 + 8, top - 10), rgb(mid[3]))
            elif kind == 'antenna':
                c.fill(c.rect(px0 + 4, top - 18, px0 + 5, top), rgb(mid[3]))
                c.fill(c.rect(px0, top - 16, px0 + 9, top - 15), rgb(mid[3]))
                c.fill(c.rect(px0 + 1, top - 12, px0 + 8, top - 11), rgb(mid[3]))
            elif kind == 'tank':
                c.fill(c.rect(px0 + 1, top - 6, px0 + 2, top), rgb(mid[3])); c.fill(c.rect(px0 + 11, top - 6, px0 + 12, top), rgb(mid[3]))
                c.fill(c.rect(px0, top - 17, px0 + 13, top - 6), rgb(mid[2]))
                c.fill(c.poly([(px0 - 1, top - 17), (px0 + 6.5, top - 22), (px0 + 14, top - 17)]), rgb(mid[3]))
        x += bw + rnd.choice([2, 6, 12])
    return c


def cloud_floor():
    """Felhőpad: gomolygó felhősáv, amelyen járni lehet. 96 px széles, csempézhető."""
    w, h = 96, 30
    c = Canvas(w, h)
    cl = Ramp(['#a9c9e2', '#cfe3f2', '#ecf5fb', '#ffffff'], '#a9c9e2')
    bumps = [(8, 9, 10, 6), (24, 7, 11, 7), (41, 9, 10, 6), (56, 6, 12, 7), (73, 8, 11, 6), (88, 9, 10, 6)]
    low = [(12, 21, 11, 6), (30, 23, 12, 6), (48, 21, 11, 7), (66, 23, 12, 6), (84, 21, 11, 6)]
    m = c.rect(0, 9, w, 21)
    for (x, y, rx, ry) in bumps + low:
        for dx in (-w, 0, w):
            m |= c.ellipse(x + dx, y, rx, ry)
    c.fill(m, cl[3])

    def below_free(k):
        sh = np.zeros_like(m)
        sh[:-k, :] = m[k:, :]
        return m & ~sh
    c.fill(below_free(6), cl[2])
    c.fill(below_free(3), cl[1])
    c.fill(below_free(1), cl[0])
    # belső árnyék-ívek a gomolyok között
    for (x, y, rx, ry) in bumps:
        arc = c.ellipse(x + 5, y + 7, rx * 0.7, ry * 0.6) & ~c.ellipse(x + 4, y + 5.6, rx * 0.75, ry * 0.65) & m
        c.fill(arc, cl[2])
    return c


def pigeon_frame(i):
    """Repülő galamb oldalnézetben (jobbra néz), 4 szárnyállás."""
    W, H = 34, 28
    c = Canvas(W, H)
    cx, cy = 16.0, 16.0 + (0, -1, 0, 1)[i]
    # farok
    tail = c.poly([(cx - 7, cy - 1), (cx - 14, cy - 3), (cx - 14, cy + 3), (cx - 7, cy + 2)])
    c.fill(tail, PIGEON_D[2])
    c.fill(c.rect(cx - 14, cy + 1, cx - 12, cy + 3), PIGEON_D[0])
    # túloldali szárny
    wing_far = [
        [(cx - 1, cy - 2), (cx - 4, cy - 12), (cx + 4, cy - 4)],
        [(cx - 1, cy - 2), (cx - 7, cy - 8), (cx + 4, cy - 3)],
        [(cx - 1, cy), (cx - 8, cy + 3), (cx + 3, cy + 1)],
        [(cx - 1, cy), (cx - 5, cy + 8), (cx + 4, cy + 1)],
    ][i]
    c.fill(c.poly(wing_far), PIGEON_D[1])
    # test
    body = c.ellipse(cx, cy, 8.2, 4.8)
    c.ball(body, cx, cy, 8.2, 4.8, PIGEON)
    belly = c.ellipse(cx + 1, cy + 3, 6, 2) & body
    c.fill(belly, PIGEON[3])
    # nyak (zöld-lila csillogás) és fej
    neck = c.ellipse(cx + 7, cy - 2.5, 3.4, 3.6)
    c.ball(neck, cx + 7, cy - 2.5, 3.4, 3.6, NECK, thr=(0.3, 0.5, 0.8))
    head = c.ellipse(cx + 9.5, cy - 5.5, 3.2, 3.0)
    c.ball(head, cx + 9.5, cy - 5.5, 3.2, 3.0, PIGEON)
    # csőr, szem (mérges), lábak
    c.fill(c.poly([(cx + 12, cy - 6), (cx + 16, cy - 4.5), (cx + 12, cy - 4)]), YELLOW[2])
    c.px(int(cx + 12), int(cy - 6), rgb('#f4f1e6'))
    c.px(int(cx + 10), int(cy - 6), rgb('#ff6a3c')); c.px(int(cx + 10), int(cy - 7), INK); c.px(int(cx + 9), int(cy - 8), INK)
    c.px(int(cx - 2), int(cy + 5), rgb('#e0707a')); c.px(int(cx + 1), int(cy + 5), rgb('#e0707a'))
    # innenső szárny
    wing = [
        [(cx - 4, cy - 2), (cx - 2, cy - 15), (cx + 3, cy - 13), (cx + 5, cy - 2)],
        [(cx - 4, cy - 2), (cx - 9, cy - 10), (cx - 4, cy - 10), (cx + 5, cy - 2)],
        [(cx - 4, cy - 1), (cx - 10, cy + 4), (cx - 5, cy + 5), (cx + 5, cy)],
        [(cx - 4, cy - 1), (cx - 4, cy + 11), (cx + 1, cy + 9), (cx + 5, cy)],
    ][i]
    wm = c.poly(wing)
    c.fill(wm, PIGEON[1])
    c.fill(c.edge_of(wm, ((0, -1), (-1, 0))), PIGEON[2])
    # szárnycsíkok
    tipx, tipy = wing[1]
    for k in (0.35, 0.6):
        x = cx + (tipx - cx) * k
        y = cy - 1 + (tipy - cy) * k
        c.px(int(x), int(y), PIGEON_D[0]); c.px(int(x + 1), int(y), PIGEON_D[0]); c.px(int(x + 2), int(y), PIGEON_D[0])
    c.outline()
    return c


def pigeon_frames():
    return [pigeon_frame(i) for i in range(4)]


OBJECT_SCALE = 2
OBJECTS = [chimney, antenna, water_tank, dish, clothesline, stair_house, vent, pigeon_coop, skylight, flower_box]


def build_all():
    """{fájlnév: Canvas} az assets/roof/ mappába."""
    from px import sheet
    files = {
        'parapet.png': parapet(),
        'rooftops.png': rooftops_tile(),
        'cloud_floor.png': cloud_floor(),
        'smoke.png': sheet(smoke_frames()),
        'pigeon.png': sheet(pigeon_frames()),
    }
    # a tárgyak kétszeres felbontásban készülnek: nagyok, és a részleteik a
    # méretükhöz illő, valódi képpontokból állnak
    import shadows
    with scaled(OBJECT_SCALE):
        for i, fn in enumerate(OBJECTS):
            cv = fn()
            files[f'obj{i}.png'] = cv
            # a tető padlójára vetett, jobbra-hátra dőlő árnyék (lásd shadows.py)
            files[f'obj{i}_sh.png'] = shadows.ground_shadow(cv.image())
    return files


if __name__ == '__main__':
    from PIL import Image
    from px import preview
    files = build_all()
    imgs = [(n, f if isinstance(f, Image.Image) else f.image()) for n, f in files.items()]
    W = sum(im.width + 4 for _, im in imgs)
    H = max(im.height for _, im in imgs)
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    x = 0
    for _, im in imgs:
        out.paste(im, (x, H - im.height)); x += im.width + 4
    preview(out, 4, bg=(120, 180, 230, 255)).save('/tmp/roof_preview.png')
