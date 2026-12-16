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
from themes import bevel, cat_face, fish, heart, GINGER, CREAMFUR, BLACK, STEEL, WHITE, RED, BLUE, GREEN, YELLOW, INK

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
    c.fill(c.rect(30, 22, 34, 72), BRICK[0])                  # árnyékos oldal
    for y in range(24, 72, 4):
        c.px(31, y, BRICK.line)
    c.fill(c.rect(5, 22, 6, 72), BRICK.line); c.fill(c.rect(34, 22, 35, 72), BRICK.line)
    # bádog szegély a tető felé
    bevel(c, 3, 68, 37, 74, TIN)
    # kőfedlap
    bevel(c, 2, 16, 38, 23, STONE)
    # kürtő és kéménykalap
    c.fill(c.rect(11, 9, 29, 16), BLACK[1]); c.fill(c.rect(12, 10, 28, 16), BLACK[0])
    for x in (10, 28):
        c.fill(c.rect(x, 6, x + 2, 16), TIN[1]); c.px(x, 7, TIN[3])
    cap = c.poly([(6, 7), (20, 1), (34, 7), (34, 8), (6, 8)])
    c.fill(cap, TIN[2])
    c.fill(c.poly([(6, 7), (20, 1), (21, 2), (8, 7)]), TIN[3])
    c.fill(c.rect(6, 7, 34, 8), TIN[0])
    # kormos cica szeme a kürtőben
    c.px(17, 12, rgb('#c8f25a')); c.px(22, 12, rgb('#c8f25a'))
    c.px(15, 9, BLACK[2]); c.px(24, 9, BLACK[2])
    # koromcsík és moha
    for (x, y) in ((12, 26), (13, 27), (13, 28), (12, 29), (26, 25), (27, 26)):
        c.px(x, y, BRICK[0])
    for (x, y) in ((7, 66), (8, 66), (8, 65), (20, 67), (21, 67)):
        c.px(x, y, GREEN[1])
    c.outline()
    return c


def antenna():
    """Régi tévéantenna árbócon; a keresztrúdon galamb ül, a tövében kábel tekereg."""
    c = Canvas(56, 96)
    mast = c.rect(26, 8, 29, 92)
    c.tube(mast, 27.5, 8, 27.5, 92, 1.6, STEEL)
    # merevítő huzalok
    for (x0, x1) in ((27, 6), (28, 50)):
        n = 40
        for k in range(n):
            x = x0 + (x1 - x0) * k / n
            y = 50 + (92 - 50) * k / n
            if k % 2 == 0:
                c.px(int(x), int(y), STEEL[0])
    # vízszintes tartórúd és az elemek (yagi)
    c.fill(c.rect(6, 20, 52, 22), STEEL[2]); c.fill(c.rect(6, 20, 52, 21), STEEL[3])
    for i, x in enumerate((8, 15, 22, 34, 41, 48)):
        hh = 12 - abs(i - 2.5) * 1.6
        c.fill(c.rect(x, int(21 - hh), x + 1, int(21 + hh)), STEEL[1])
        c.px(x, int(21 - hh), STEEL[3])
    # felső kis dipól
    c.fill(c.rect(18, 9, 38, 10), STEEL[2])
    c.fill(c.rect(18, 6, 19, 13), STEEL[1]); c.fill(c.rect(37, 6, 38, 13), STEEL[1])
    # talp
    bevel(c, 20, 90, 36, 95, STONE)
    # kábel
    cable = c.curve([(29, 60), (33, 70), (31, 80), (38, 90), (46, 93)], 0.7)
    c.fill(cable, BLACK[1])
    c.outline()
    # ülő galamb a rúdon
    _sitting_pigeon(c, 41, 19)
    return c


def _sitting_pigeon(c, x, y, flip=False):
    """Kis ülő galamb; (x, y) a lába helye."""
    s = -1 if flip else 1
    body = c.ellipse(x, y - 4, 5, 3.6)
    c.ball(body, x, y - 4, 5, 3.6, PIGEON)
    head = c.ellipse(x + s * 4, y - 8, 2.6, 2.6)
    c.ball(head, x + s * 4, y - 8, 2.6, 2.6, PIGEON)
    c.px(x + s * 3, y - 6, NECK[1]); c.px(x + s * 4, y - 6, NECK[2])
    c.px(x + s * 5, y - 9, INK)
    c.px(x + s * 7, y - 8, YELLOW[2])
    c.fill(c.rect(min(x - s * 7, x - s * 4), y - 4, max(x - s * 7, x - s * 4) + 1, y - 2), PIGEON_D[1])
    c.px(x - 1, y - 1, rgb('#e0707a')); c.px(x + 1, y - 1, rgb('#e0707a'))


def dish():
    """Parabolaantenna rozsdás konzolon."""
    c = Canvas(46, 50)
    # konzol
    c.fill(c.rect(21, 30, 24, 46), STEEL[1]); c.fill(c.rect(21, 30, 22, 46), STEEL[3])
    bevel(c, 14, 44, 32, 49, STONE)
    # tányér (ferdén néz felfelé)
    d = c.ellipse(22, 19, 18, 13, -0.5)
    c.ball(d, 18, 15, 22, 17, WHITE, thr=(0.35, 0.6, 0.9), ang=-0.5)
    inner = c.ellipse(23, 19, 14.5, 9.5, -0.5)
    c.ball(inner & d, 27, 23, 18, 13, WHITE, thr=(0.25, 0.5, 0.8), ang=-0.5)
    rim = c.edge_of(d)
    c.fill(rim, WHITE[0])
    # fej a karokkal
    for (x0, y0) in ((12, 24), (30, 12)):
        n = 14
        for k in range(n):
            c.px(int(x0 + (36 - x0) * k / n), int(y0 + (30 - y0) * k / n), STEEL[0])
    bevel(c, 34, 27, 41, 33, STEEL)
    c.px(36, 29, RED[2])
    # rozsdafolt és felirat-csík
    for (x, y) in ((14, 22), (15, 23), (15, 24), (16, 25)):
        c.px(x, y, RUST[2])
    c.outline()
    return c


def water_tank():
    """Fa víztartály acéllábakon, pántokkal és létrával."""
    c = Canvas(52, 96)
    # lábak és merevítők
    for x in (8, 41):
        c.fill(c.rect(x, 56, x + 3, 94), STEEL[1]); c.fill(c.rect(x, 56, x + 1, 94), STEEL[2])
    for k in range(34):
        x = 10 + k
        c.px(x, 60 + k, STEEL[0]); c.px(52 - x, 60 + k, STEEL[0])
    c.fill(c.rect(6, 72, 46, 74), STEEL[1])
    c.fill(c.rect(5, 93, 14, 96), STONE[1]); c.fill(c.rect(38, 93, 47, 96), STONE[1])
    # tartály
    body = c.rect(5, 18, 47, 58)
    c.tube(body, 26, 18, 26, 58, 22, WOODR, thr=(0.28, 0.5, 0.82))
    for x in range(8, 47, 5):
        c.fill(c.rect(x, 19, x + 1, 58), WOODR[0])
    for y in (24, 38, 52):
        c.fill(c.rect(5, y, 47, y + 2), TIN[1]); c.fill(c.rect(5, y, 47, y + 1), TIN[3])
        c.px(26, y, TIN[0])
    c.fill(c.rect(4, 57, 48, 59), WOODR.line)
    # kúpos tető gombbal
    roofm = c.poly([(2, 18), (26, 4), (50, 18)])
    c.fill(roofm, TIN[2])
    c.fill(c.poly([(2, 18), (26, 4), (27, 5), (8, 18)]), TIN[3])
    c.fill(c.poly([(40, 13), (50, 18), (36, 18)]), TIN[1])
    c.fill(c.rect(2, 17, 50, 19), TIN[0])
    c.fill(c.ellipse(26, 3.5, 2, 2), TIN[3])
    # létra
    for x in (36, 42):
        c.fill(c.rect(x, 22, x + 1, 94), STEEL[3])
    for y in range(26, 94, 6):
        c.fill(c.rect(36, y, 43, y + 1), STEEL[2])
    # halas tábla
    c.fill(c.rect(12, 30, 28, 37), rgb('#f4ecd8'))
    fish(c, 15, 32, 9, BLUE[1], eye=INK)
    c.outline()
    return c


def vent():
    """Forgó szellőző turbina bádog csövön."""
    c = Canvas(30, 46)
    c.fill(c.rect(10, 22, 20, 42), TIN[1]); c.fill(c.rect(10, 22, 12, 42), TIN[3]); c.fill(c.rect(18, 22, 20, 42), TIN[0])
    bevel(c, 6, 40, 24, 45, TIN)
    ball = c.ellipse(15, 13, 11, 10)
    c.ball(ball, 15, 13, 11, 10, STEEL)
    for k in range(-3, 4):
        x = 15 + k * 3.2
        lam = c.curve([(x - 1.5, 4), (x + 1.0, 13), (x - 1.5, 22)], 0.6) & ball
        c.fill(lam, STEEL[0])
    c.fill(c.rect(8, 21, 22, 24), TIN[2]); c.fill(c.rect(8, 21, 22, 22), TIN[3])
    c.fill(c.ellipse(15, 3, 2, 1.6), STEEL[3])
    c.outline()
    return c


def skylight():
    """Tetőablak: az üveg alól gyanakvó kutya néz fel."""
    c = Canvas(54, 34)
    bevel(c, 2, 8, 52, 32, TIN)
    c.fill(c.rect(6, 12, 48, 28), rgb('#2d4a66'))
    c.fill(c.rect(6, 12, 48, 13), rgb('#1d3248'))
    c.fill(c.rect(26, 12, 28, 28), TIN[1])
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
    c.fill(c.ellipse(16, 24.6, 1.5, 1.1), INK)
    for ex in (13, 19):
        c.fill(c.ellipse(ex, 20.5, 1.6, 1.6) & pane, rgb('#ffffff'))
        c.fill(c.ellipse(ex + 0.3, 20.0, 0.8, 0.8) & pane, INK)
    c.fill(c.rect(11, 17.5, 14.5, 18.2), INK); c.fill(c.rect(17.5, 17.5, 21, 18.2), INK)
    # tükröződés
    for k in range(8):
        c.px(32 + k, 25 - k, rgb('#9cc8e8')); c.px(36 + k, 25 - k, rgb('#6fa3cc'))
    # kitámasztó fogantyú
    c.fill(c.rect(24, 4, 30, 8), TIN[1]); c.fill(c.rect(24, 4, 30, 5), TIN[3])
    c.outline()
    return c


def clothesline():
    """Ruhaszárító kötél két oszlop között: zokni, halcsontváz, cicás póló."""
    c = Canvas(120, 70)
    for x in (6, 113):
        post = c.rect(x - 1, 8, x + 2, 66)
        c.tube(post, x + 0.5, 8, x + 0.5, 66, 1.8, STEEL)
        c.fill(c.rect(x - 5, 9, x + 6, 11), STEEL[2]); c.fill(c.rect(x - 5, 9, x + 6, 10), STEEL[3])
        bevel(c, x - 5, 64, x + 6, 69, STONE)
    # kötél (belóg)
    def rope_y(x):
        t = (x - 6) / 107.0
        return 11 + 9 * math.sin(math.pi * t)
    for x in range(7, 113):
        c.px(x, int(round(rope_y(x))), rgb('#efe6d2'))
    # zokni (csíkos)
    def sock(x, col, stripe):
        y = int(rope_y(x)) + 1
        c.fill(c.rect(x, y, x + 5, y + 12), col[2])
        c.fill(c.rect(x, y + 9, x + 9, y + 14), col[2])
        c.fill(c.rect(x, y, x + 1, y + 12), col[3])
        c.fill(c.rect(x, y + 2, x + 5, y + 4), stripe); c.fill(c.rect(x, y + 6, x + 5, y + 8), stripe)
        c.fill(c.rect(x + 6, y + 12, x + 9, y + 14), col[1])
        c.px(x + 2, y - 1, WOODR[2]); c.px(x + 2, y, WOODR[1])
    sock(16, RED, rgb('#fff3da'))
    sock(28, BLUE, rgb('#fff3da'))
    # cicás póló
    tx, ty = 46, int(rope_y(58)) + 1
    shirt = c.poly([(tx, ty), (tx + 7, ty), (tx + 10, ty + 2), (tx + 15, ty + 2), (tx + 18, ty), (tx + 25, ty),
                    (tx + 30, ty + 7), (tx + 25, ty + 10), (tx + 22, ty + 7), (tx + 22, ty + 26), (tx + 3, ty + 26),
                    (tx + 3, ty + 7), (tx, ty + 10), (tx - 5, ty + 7)])
    c.fill(shirt, YELLOW[2])
    c.fill(c.edge_of(shirt, ((-1, 0), (0, -1))), YELLOW[3])
    c.fill(c.edge_of(shirt, ((1, 0), (0, 1))), YELLOW[1])
    cat_face(c, tx + 12.5, ty + 15, 5.2, GINGER, muzzle=CREAMFUR)
    c.px(tx + 4, ty - 1, WOODR[2]); c.px(tx + 21, ty - 1, WOODR[2])
    # halcsontváz
    hx, hy = 86, int(rope_y(92)) + 3
    bone = rgb('#f4f1e6')
    c.fill(c.rect(hx, hy + 5, hx + 16, hy + 6), bone)
    for k in range(2, 13, 3):
        c.fill(c.rect(hx + k, hy + 2, hx + k + 1, hy + 9), bone)
    c.fill(c.poly([(hx + 16, hy + 5), (hx + 21, hy + 1), (hx + 21, hy + 10)]), bone)
    head = c.ellipse(hx - 2, hy + 5.5, 4, 4)
    c.fill(head, bone); c.px(hx - 3, hy + 4, INK)
    c.px(hx + 8, hy - 1, WOODR[2]); c.px(hx + 8, hy, WOODR[1]); c.px(hx + 8, hy + 1, WOODR[1])
    c.outline()
    return c


def stair_house():
    """Lépcsőházi feljáró: kis téglaház bádogtetővel, macskaajtós vasajtóval."""
    c = Canvas(72, 92)
    bricks(c, 5, 16, 67, 90, seed=9)
    c.fill(c.rect(61, 16, 67, 90), BRICK[0])
    c.fill(c.rect(4, 16, 5, 90), BRICK.line); c.fill(c.rect(67, 16, 68, 90), BRICK.line)
    # ferde bádogtető
    roofm = c.poly([(1, 17), (8, 6), (71, 10), (71, 17)])
    c.fill(roofm, TIN[2])
    c.fill(c.poly([(1, 17), (8, 6), (71, 10), (71, 11), (9, 8), (3, 17)]), TIN[3])
    c.fill(c.rect(1, 15, 71, 17), TIN[0])
    for x in range(14, 70, 9):
        c.fill(c.rect(x, 9, x + 1, 15), TIN[1])
    # vasajtó
    bevel(c, 20, 34, 52, 90, TIN, base=1)
    c.fill(c.rect(23, 38, 49, 58), TIN[2]); c.fill(c.rect(23, 38, 49, 39), TIN[0])
    c.fill(c.rect(23, 62, 49, 87), TIN[2]); c.fill(c.rect(23, 62, 49, 63), TIN[0])
    c.fill(c.ellipse(46, 61, 1.8, 1.8), YELLOW[2])
    # macskaajtó
    c.fill(c.rect(30, 74, 42, 88), BLACK[1]); c.fill(c.rect(31, 75, 41, 88), BLACK[0])
    c.px(34, 80, rgb('#c8f25a')); c.px(38, 80, rgb('#c8f25a'))
    # mancsos tábla és lámpa
    c.fill(c.rect(27, 22, 45, 31), rgb('#2f6e4f')); c.fill(c.rect(27, 22, 45, 23), rgb('#4f9a72'))
    c.fill(c.ellipse(36, 28, 2.6, 2.0), rgb('#f4f1e6'))
    for (x, y) in ((32.5, 26), (35, 24.5), (37.5, 24.5), (40, 26)):
        c.fill(c.ellipse(x, y, 1.0, 1.1), rgb('#f4f1e6'))
    c.fill(c.rect(56, 24, 61, 30), YELLOW[3]); c.fill(c.rect(55, 22, 62, 24), BLACK[1])
    c.fill(c.rect(56, 30, 61, 31), YELLOW[1])
    c.outline()
    return c


def pigeon_coop():
    """Galambdúc lábakon, a nyílásokban galambok."""
    c = Canvas(60, 84)
    for x in (10, 47):
        c.fill(c.rect(x, 50, x + 3, 82), WOODR[1]); c.fill(c.rect(x, 50, x + 1, 82), WOODR[3])
    c.fill(c.rect(8, 66, 52, 68), WOODR[1])
    c.fill(c.rect(6, 81, 17, 84), STONE[1]); c.fill(c.rect(43, 81, 54, 84), STONE[1])
    bevel(c, 4, 20, 56, 52, WOODR)
    for x in range(10, 56, 6):
        c.fill(c.rect(x, 21, x + 1, 51), WOODR[1])
    roofm = c.poly([(0, 21), (30, 5), (60, 21)])
    c.fill(roofm, RED[1])
    c.fill(c.poly([(0, 21), (30, 5), (31, 6), (6, 21)]), RED[3])
    for y in range(9, 21, 4):
        for x in range(4, 58, 6):
            if c.at(roofm, min(x, 59), min(y, 83)):
                c.px(x, y, RED[0])
    c.fill(c.rect(0, 20, 60, 22), RED[0])
    # nyílások
    for i, x in enumerate((10, 26, 42)):
        hole = c.ellipse(x + 4, 34, 5, 6) | c.rect(x - 1, 34, x + 9, 41)
        c.fill(hole, BLACK[0])
        c.fill(c.rect(x - 2, 41, x + 10, 43), WOODR[3])
        if i != 1:
            head = c.ellipse(x + 4, 35, 3, 3)
            c.ball(head, x + 4, 35, 3, 3, PIGEON)
            c.px(x + 5, 34, INK); c.px(x + 7, 36, YELLOW[2])
            c.fill(c.rect(x + 2, 38, x + 7, 41), NECK[1])
    heart(c, 28, 24, RED[3])
    c.outline()
    return c


def flower_box():
    """Tetőkert: láda macskamentával és napraforgóval, mellette locsolókanna."""
    c = Canvas(64, 52)
    bevel(c, 3, 34, 45, 50, WOODR)
    for x in range(10, 45, 7):
        c.fill(c.rect(x, 35, x + 1, 49), WOODR[1])
    c.fill(c.rect(4, 33, 44, 35), rgb('#4a2f1c'))
    rnd = random.Random(8)
    for x in range(6, 43, 3):
        hgt = rnd.randint(6, 14)
        for k in range(hgt):
            c.px(x + (1 if k % 5 == 3 else 0), 33 - k, GREEN[1 + (k % 2)])
        c.px(x - 1, 33 - hgt + 2, GREEN[3]); c.px(x + 1, 33 - hgt + 4, GREEN[2])
    # napraforgó
    c.fill(c.rect(24, 8, 25, 33), GREEN[1])
    petals = c.ellipse(24.5, 8, 6.5, 6.5)
    c.fill(petals, YELLOW[2])
    c.fill(c.edge_of(petals), YELLOW[3])
    c.fill(c.ellipse(24.5, 8, 3.2, 3.2), WOODR[0])
    c.px(24, 7, WOODR[2])
    c.fill(c.ellipse(28, 22, 3, 1.6), GREEN[2])
    # locsolókanna
    can = c.rect(49, 36, 60, 50)
    c.tube(can, 54.5, 36, 54.5, 50, 6, TIN)
    c.fill(c.curve([(49, 44), (45, 40), (43, 35)], 1.0), TIN[1])
    c.fill(c.rect(41, 33, 45, 35), TIN[2])
    handle = c.ellipse(60, 42, 4, 5) & ~c.ellipse(60, 42, 2.4, 3.4) & c.rect(60, 30, 64, 52)
    c.fill(handle, TIN[1])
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
    # a tárgyak kétszeres felbontásban készülnek (nagyok, de részletesek)
    with scaled(OBJECT_SCALE):
        for i, fn in enumerate(OBJECTS):
            files[f'obj{i}.png'] = fn()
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
