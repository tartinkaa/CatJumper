"""A felső emeletek (5–10.) kaparófái és a felhők közti paszuly-kaparófa.

Ugyanazt adják, mint a posts.py készletei (lapok 3 színben, oszlop, oszlopfej,
talp, 3 lógó játék), és a posts.THEMES táblába iratkoznak fel:

  kondi     – edzőpad-párna, krómozott súlyzórúd, súlytárcsa talp
  iskola    – vonalzó, ceruza (radírral felfelé, hegyével lefelé)
  patkany   – sajtszelet, hörcsögcső, kék műanyag talp
  labor     – veszélycsíkos acélpolc, bugyborékoló üvegcső
  jatszohaz – megkopott, repedt deszka, egymásra rakott építőkockák
  babos     – indával benőtt parketta, indával körbetekert faoszlop
  felho     – a paszuly maga: óriási bablevelek, fonott szár, gyökerek
"""
import math
import random
from px import Canvas, Ramp, RampScope, rgb
import posts as P
from posts import PAD_H, dark, cyl_index, post_canvas, round_corners, mid_slice, toy_canvas, toys_sheet

_scope = RampScope()

STEEL = Ramp(['#5c6670', '#87929c', '#b5bfc8', '#e4eaef'], '#2a3138')
IRON = Ramp(['#1c1e22', '#2c2f35', '#43474f', '#666b75'], '#0b0c0e')
ORANGE = Ramp(['#b3561a', '#e07a22', '#f59a3c', '#ffc27a'], '#5e2a0a')
GOLD = Ramp(['#8a5f12', '#b88420', '#e0b23e', '#fbe08a'], '#4a3006')
RED = Ramp(['#8f1f24', '#c8323c', '#e8555a', '#ff8f8a'], '#4a0d12')
TOXIC = Ramp(['#2f8a1f', '#55b82c', '#8ee04a', '#d2ff8a'], '#174d10')
STALK = Ramp(['#2c6a2a', '#44933a', '#66b94c', '#9bdc74'], '#163a18')
STALK_D = Ramp(['#1f4f22', '#2f7030', '#479040', '#6bb25a'], '#102a13')
LEAF = Ramp(['#1f6a34', '#2f8f47', '#4db55c', '#86d78a'], '#103a1c')
LEAF_Y = Ramp(['#4c7a22', '#74a530', '#9cc948', '#cfe98a'], '#2a4512')
LEAF_B = Ramp(['#1c5a4a', '#2a7d66', '#44a386', '#7cccae'], '#0e3329')
WOODD = Ramp(['#3a2416', '#553722', '#735030', '#94704a'], '#1f140c')
STRING = rgb('#3a2a20')


def plain_top(w, h, ramp):
    """Egyszerű hengeres gyűrű (oszlopfej)."""
    c = Canvas(w, h)
    m = c.rect(1, 0, w - 1, h)
    c.tube(m, w / 2, -2, w / 2, h + 2, w / 2 - 0.5, ramp)
    c.fill(c.rect(0, 0, 1, h), ramp.line)
    c.fill(c.rect(w - 1, 0, w, h), ramp.line)
    c.fill(c.rect(0, h - 1, w, h), ramp.line)
    return c


# ================================================================ Cica-konditerem
# Edzőpad: színes műbőr párna fehér csíkkal, alatta acélsín gumivégekkel.
# Az oszlop krómozott, recézett súlyzórúd, a talp egy fekvő súlytárcsa.

KONDI_VARIANTS = [
    dict(vinyl=Ramp(['#b3561a', '#e07a22', '#f59a3c', '#ffc27a'], '#5e2a0a')),
    dict(vinyl=Ramp(['#1f4f8c', '#2f69b0', '#4f8ad0', '#86b6ec'], '#112a4d')),
    dict(vinyl=Ramp(['#8f1f24', '#c8323c', '#e8555a', '#ff8f8a'], '#4a0d12')),
]


def kondi_front(w, v):
    vin = v['vinyl']
    c = Canvas(w, PAD_H)
    c.fill(c.rect(0, 0, w, PAD_H), IRON.line)
    c.fill(c.rect(1, 1, w - 1, 7), vin[2])
    c.fill(c.rect(1, 1, w - 1, 2), vin[3])
    c.fill(c.rect(1, 6, w - 1, 7), vin[1])
    c.fill(c.rect(1, 3, w - 1, 4), rgb('#f4f6f9'))       # fehér sportcsík
    c.fill(c.rect(1, 4, w - 1, 5), vin[1])
    for x in range(4, w - 3, 3):                         # varrás
        c.px(x, 5, vin[3])
    c.fill(c.rect(1, 8, w - 1, 9), STEEL[3])             # acélsín
    c.fill(c.rect(1, 9, w - 1, 10), STEEL[2])
    c.fill(c.rect(1, 10, w - 1, 11), STEEL[0])
    for x0 in (1, w - 6):                                # gumivégek
        c.fill(c.rect(x0, 8, x0 + 5, 11), IRON[2])
        c.fill(c.rect(x0, 8, x0 + 5, 9), IRON[3])
    for x in range(14, w - 12, 18):                      # csavarok
        c.px(x, 9, STEEL[0])
    round_corners(c, IRON.line)
    return c


def kondi_mid(w, v, kind, back):
    vin = v['vinyl']
    return mid_slice(w, vin[3] if kind == 0 else vin[2], IRON[1], IRON.line, back)


def kondi_post_body():
    w, h = 16, 16

    def col(x, y, i):
        if y < 10:                                       # recézett markolat
            if (x + y) % 2 == 0:
                i = max(0, i - 1)
            return STEEL[i]
        if y in (10, 15):
            return STEEL[max(0, i - 2)]
        return STEEL[min(3, i + (1 if y == 11 else 0))]
    return post_canvas(w, h, 3, 13, col, STEEL.line)


def kondi_post_top():
    return plain_top(18, 4, ORANGE)


def kondi_post_base():
    """Fekvő súlytárcsa oldalról: fekete gumi, narancs csíkkal."""
    w, h = 32, 7
    c = Canvas(w, h)
    m = c.rect(1, 1, w - 1, h) | c.rect(2, 0, w - 2, h)
    c.fill(m, IRON[2])
    c.fill(c.rect(2, 0, w - 2, 1), IRON[3])
    c.fill(c.rect(1, 5, w - 1, 7), IRON[1])
    c.fill(c.rect(1, 3, w - 1, 4), ORANGE[2])
    c.fill(c.rect(1, 3, 6, 4), ORANGE[3])
    c.fill(c.rect(11, 0, 21, 1), STEEL[2])               # a rúd persely
    c.outline(IRON.line, sel=False)
    return c


def kondi_toys():
    # kettlebell
    a = toy_canvas(9, STRING)
    handle = a.ellipse(5.5, 12, 3.0, 3.0) & ~a.ellipse(5.5, 12, 1.6, 1.6)
    a.fill(handle, IRON[3])
    body = a.ellipse(5.5, 17, 4.2, 4.0)
    a.ball(body, 5.5, 17, 4.2, 4.0, IRON)
    a.fill(a.rect(3, 16, 8, 18) & body, ORANGE[2])
    a.outline(IRON.line, sel=False)
    # kézisúlyzó
    b = toy_canvas(9, STRING)
    b.fill(b.rect(5, 12, 6, 18), STEEL[2])
    for y0 in (9, 17):
        hd = b.rect(2, y0, 9, y0 + 4)
        b.fill(hd, KONDI_VARIANTS[1]['vinyl'][2])
        b.fill(b.rect(2, y0, 9, y0 + 1), KONDI_VARIANTS[1]['vinyl'][3])
        b.fill(b.rect(7, y0 + 1, 9, y0 + 4), KONDI_VARIANTS[1]['vinyl'][1])
    b.outline(KONDI_VARIANTS[1]['vinyl'].line, sel=False)
    # aranyérem szalagon
    m = Canvas(P.TOY_W, P.TOY_H)
    for y in range(0, 12):
        m.px(4, y, RED[1]); m.px(5, y, rgb('#f4f6f9')); m.px(6, y, rgb('#2f69b0'))
    disc = m.ellipse(5.5, 16, 4.2, 4.2)
    m.ball(disc, 5.5, 16, 4.2, 4.2, GOLD)
    m.pxs([(5, 14), (5, 15), (5, 16), (5, 17), (4, 15), (4, 18), (5, 18), (6, 18)], GOLD[0])
    m.outline(GOLD.line, sel=False)
    return toys_sheet([a, b, m])


# ================================================================ Cicaiskola
# A lap egy nagy vonalzó beosztással; az oszlop sárga ceruza: felül fém
# gyűrű és radír, alul a kihegyezett vége áll a padlón.

ISKOLA_VARIANTS = [
    dict(w=Ramp(['#b98d3a', '#dcb352', '#f2d478', '#fdeeb0'], '#5e4416'), tick=rgb('#4a3410')),
    dict(w=Ramp(['#2f69b0', '#4f8ad0', '#7fb0e6', '#b6d6f7'], '#163459'), tick=rgb('#10294a')),
    dict(w=Ramp(['#b85a78', '#d87e9a', '#f0a6bc', '#ffd2de'], '#5c2a3a'), tick=rgb('#4d1c2c')),
]


def iskola_front(w, v):
    r, tick = v['w'], v['tick']
    c = Canvas(w, PAD_H)
    c.fill(c.rect(0, 0, w, PAD_H), r.line)
    c.fill(c.rect(1, 1, w - 1, 11), r[2])
    c.fill(c.rect(1, 1, w - 1, 2), r[3])
    c.fill(c.rect(1, 10, w - 1, 11), r[1])
    rnd = random.Random(w)
    for x in range(2, w - 2):                            # az anyag finom rajzolata
        if rnd.random() < 0.10:
            c.px(x, rnd.randint(6, 9), r[1])
    for k, x in enumerate(range(4, w - 3, 2)):           # beosztás: kis, közép és nagy vonások
        ln = 5 if k % 10 == 0 else (4 if k % 5 == 0 else 2)
        for y in range(2, 2 + ln):
            c.px(x, y, tick)
        if k % 10 == 0 and x + 6 < w - 2:                 # "szám" a nagy vonás mellett
            c.px(x + 2, 8, tick); c.px(x + 3, 8, tick); c.px(x + 2, 9, tick)
    c.px(w - 4, 8, r.line); c.px(w - 5, 8, r[0])          # akasztólyuk
    round_corners(c, r.line)
    return c


def iskola_mid(w, v, kind, back):
    r = v['w']
    return mid_slice(w, r[3] if kind == 0 else r[2], r[0], r.line, back)


PENCIL = Ramp(['#c98a12', '#eeb21e', '#ffd13a', '#ffec8a'], '#6a4406')


def iskola_post_body():
    w, h = 16, 16

    def col(x, y, i):
        if x in (6, 10):                                  # a hatszögletű ceruza élei
            return PENCIL[max(0, i - 1)]
        if y in (4, 5, 6) and x in (7, 8, 9) and not (y == 5 and x == 8):
            return PENCIL[0]                              # aranyozott felirat helye
        return PENCIL[i]
    return post_canvas(w, h, 3, 13, col, PENCIL.line)


def iskola_post_top():
    """Radír és bordázott fémgyűrű."""
    w, h = 16, 7
    c = Canvas(w, h)
    pink = Ramp(['#c9607a', '#e8869c', '#f7aebd', '#ffd6de'], '#6e2c3c')
    for y in range(h):
        for x in range(2, 14):
            i = cyl_index(x, 8, 6.5)
            if y < 3:
                c.a[y, x] = pink[i]
            else:
                c.a[y, x] = STEEL[max(0, i - (1 if y in (4, 6) else 0))]
        c.a[y, 1] = c.a[y, 14] = (pink if y < 3 else STEEL).line
    return c


def iskola_post_base():
    """A ceruza kihegyezett vége: fa kúp, grafit hegy."""
    w, h = 16, 9
    c = Canvas(w, h)
    wood = Ramp(['#b88a55', '#d9ae78', '#efcf9e', '#fbe8c8'], '#6a4a28')
    for y in range(h):
        half = 5.0 * (1 - y / (h - 0.5)) + 0.6
        x0, x1 = int(round(8 - half)), int(round(8 + half))
        for x in range(x0, x1):
            i = cyl_index(x, 8, max(1.0, half))
            c.a[y, x] = (IRON[min(3, i + 1)] if y >= h - 3 else wood[i])
        if y == 0:                                        # a festék cakkos széle
            for x in range(x0, x1):
                c.a[y, x] = PENCIL[cyl_index(x, 8, 5.5)] if x % 3 else wood[2]
    c.outline(wood.line, sel=False)
    return c


def iskola_toys():
    # alma
    a = toy_canvas(11, STRING)
    m = a.ellipse(5.5, 16, 4.0, 3.8)
    a.ball(m, 5.5, 16, 4.0, 3.8, RED)
    a.px(5, 12, rgb('#5a3a20')); a.pxs([(6, 11), (7, 11), (7, 10)], LEAF[2])
    a.outline()
    # papírrepülő
    b = toy_canvas(10, STRING)
    wing = b.poly([(1, 13), (10, 11), (6, 20)])
    b.fill(wing, rgb('#f4f6f9'))
    b.fill(b.poly([(1, 13), (6, 15.5), (6, 20)]), rgb('#cfd6e0'))
    for (x, y) in ((3, 13), (5, 13), (7, 12)):
        b.px(x, y, rgb('#9ab6e0'))
    b.outline((90, 100, 120, 255), sel=False)
    # iskolacsengő
    k = toy_canvas(10, STRING)
    bell = k.poly([(3.5, 11), (7.5, 11), (9.5, 18), (1.5, 18)])
    k.ball(bell, 5, 14, 5, 5, GOLD)
    k.fill(k.rect(1, 18, 10, 19), GOLD[1])
    k.fill(k.ellipse(5.5, 20, 1.2, 1.2), GOLD[0])
    k.outline(GOLD.line, sel=False)
    return toys_sheet([a, b, k])


# ================================================================ Kísérleti patkánynevelde
# A lap vastag sajtszelet lyukakkal; az oszlop áttetsző hörcsögcső
# gyűrűkkel, a talp kék műanyag ketrecalj.

PATKANY_VARIANTS = [
    dict(ch=Ramp(['#c98a1a', '#eab02e', '#f9d24c', '#fff0a0'], '#7a4f0a')),
    dict(ch=Ramp(['#c9b06a', '#e6d28e', '#f7ebb8', '#fffbe0'], '#7a683a')),
    dict(ch=Ramp(['#b8601a', '#e08628', '#f7a846', '#ffd08a'], '#6e3608')),
]


def patkany_front(w, v):
    ch = v['ch']
    c = Canvas(w, PAD_H)
    c.fill(c.rect(0, 0, w, PAD_H), ch.line)
    c.fill(c.rect(1, 1, w - 1, 11), ch[2])
    c.fill(c.rect(1, 1, w - 1, 3), ch[3])
    c.fill(c.rect(1, 9, w - 1, 11), ch[1])
    rnd = random.Random(w * 7)
    x = 5
    while x < w - 6:                                      # sajtlyukak
        r = rnd.choice([1, 1, 2])
        y = rnd.randint(4, 8)
        if r == 1:
            c.px(x, y, ch[0]); c.px(x + 1, y, ch[0]); c.px(x, y + 1, ch[1]); c.px(x + 1, y + 1, ch[1])
        else:
            hole = c.ellipse(x + 1.5, y + 0.5, 2.0, 1.8) & c.rect(1, 3, w - 1, 10)
            c.fill(hole, ch[1])
            c.fill(hole & (c.Y < y), ch[0])
        x += rnd.randint(7, 13)
    # elöl egy kiharapott falat
    bx = min(w - 14, max(10, int(w * 0.72)))
    bite = c.ellipse(bx, 11.5, 4.2, 3.2)
    c.a[bite] = (0, 0, 0, 0)
    c.fill(c.edge_of(c.filled(), ((0, 1),)) & c.rect(bx - 6, 6, bx + 6, 12), ch.line)
    round_corners(c, ch.line)
    return c


def patkany_mid(w, v, kind, back):
    ch = v['ch']
    return mid_slice(w, ch[3] if kind == 0 else ch[2], ch[0], ch.line, back, speck=(ch[1], 0.06), seed=kind)


TUBE = Ramp(['#5a9ec8', '#86c2e4', '#b6dff5', '#e6f6ff'], '#2f6a8f')
PINKP = Ramp(['#c9607a', '#e8869c', '#f7aebd', '#ffd6de'], '#6e2c3c')


def patkany_post_body():
    w, h = 16, 20

    def col(x, y, i):
        if y in (0, 1, 2):                                # rózsaszín összekötő gyűrű
            return PINKP[max(0, i - (1 if y == 2 else 0))]
        c = TUBE[i]
        if x == 5 and y % 5:                              # csillanás az üvegszerű csövön
            c = TUBE[3]
        if (x, y) in ((9, 8), (10, 13), (8, 16)):         # szellőzőlyukak
            c = TUBE[0]
        return c
    return post_canvas(w, h, 2, 14, col, TUBE.line)


def patkany_post_top():
    return plain_top(18, 3, PINKP)


def patkany_post_base():
    """Kék műanyag ketrecalj."""
    w, h = 28, 6
    c = Canvas(w, h)
    blue = Ramp(['#2f6fa8', '#4a8cc4', '#6aa8dc', '#9ccaf0'], '#1a3f66')
    m = c.poly([(3, 0), (25, 0), (27, 5), (1, 5)])
    c.fill(m, blue[2])
    c.fill(c.rect(3, 0, 25, 1), blue[3])
    c.fill(c.rect(1, 4, 27, 5), blue[1])
    c.pxs([(6, 2), (7, 2), (20, 2), (21, 2)], blue[3])
    c.outline(blue.line, sel=False)
    return c


def patkany_toys():
    ch = PATKANY_VARIANTS[0]['ch']
    # sajtkocka
    a = toy_canvas(11, STRING)
    m = a.poly([(1.5, 20), (9.5, 20), (9.5, 12), (1.5, 15)])
    a.fill(m, ch[2])
    a.fill(a.poly([(1.5, 15), (9.5, 12), (9.5, 13.5), (1.5, 16.5)]), ch[3])
    a.pxs([(4, 17), (7, 15), (6, 18)], ch[0])
    a.outline(ch.line, sel=False)
    # cumi
    b = toy_canvas(10, STRING)
    ring = b.ellipse(5.5, 12.5, 2.6, 2.6) & ~b.ellipse(5.5, 12.5, 1.3, 1.3)
    b.fill(ring, TUBE[1])
    b.fill(b.rect(2, 15, 9, 17), PINKP[2]); b.fill(b.rect(2, 15, 9, 16), PINKP[3])
    teat = b.ellipse(5.5, 19, 2.0, 2.2)
    b.ball(teat, 5.5, 19, 2.0, 2.2, Ramp(['#c9a25a', '#e6c382', '#f7dfae', '#fff4d6'], '#7a5c28'))
    b.outline(PINKP.line, sel=False)
    # csörgő
    k = toy_canvas(8, STRING)
    k.fill(k.rect(5, 8, 6, 13), rgb('#f2c230'))
    ball = k.ellipse(5.5, 16.5, 4.0, 4.0)
    k.ball(ball, 5.5, 16.5, 4.0, 4.0, Ramp(['#1f6e72', '#2f9a96', '#55c2b4', '#96e6d2'], '#0f3d40'))
    k.fill(k.rect(2, 16, 9, 17) & ball, rgb('#f4f6f9'))
    k.outline()
    return toys_sheet([a, b, k])


# ================================================================ Kísérleti labor
# Acél laborpolc veszélycsíkkal és jelzőfényekkel; az oszlop üvegcső,
# benne bugyborékoló zöld folyadék, acél bilincsekkel.

LABOR_VARIANTS = [
    dict(a=rgb('#f2c230'), b=rgb('#24262c'), led=rgb('#8ee04a')),
    dict(a=rgb('#8ee04a'), b=rgb('#1c3a14'), led=rgb('#f2c230')),
    dict(a=rgb('#f07a3a'), b=rgb('#2c1a14'), led=rgb('#6ad0f0')),
]


def labor_front(w, v):
    c = Canvas(w, PAD_H)
    c.fill(c.rect(0, 0, w, PAD_H), STEEL.line)
    c.fill(c.rect(1, 1, w - 1, 3), IRON[2])               # fekete munkalap
    c.fill(c.rect(1, 1, w - 1, 2), IRON[3])
    c.fill(c.rect(1, 3, w - 1, 11), STEEL[2])
    c.fill(c.rect(1, 3, w - 1, 4), STEEL[3])
    c.fill(c.rect(1, 10, w - 1, 11), STEEL[0])
    for y in range(5, 9):                                 # ferde veszélycsík
        for x in range(8, w - 8):
            c.a[y, x] = v['a'] if ((x + y) // 3) % 2 == 0 else v['b']
    c.fill(c.rect(7, 5, 8, 9), STEEL.line); c.fill(c.rect(w - 8, 5, w - 7, 9), STEEL.line)
    for x in (3, w - 4):                                  # szegecsek és jelzőfény
        c.px(x, 5, STEEL[0]); c.px(x, 8, STEEL[0])
    c.px(4, 6, v['led']); c.px(4, 7, dark(v['led'], 0.7))
    round_corners(c, STEEL.line)
    return c


def labor_mid(w, v, kind, back):
    return mid_slice(w, IRON[3] if kind == 0 else IRON[2], STEEL[0], STEEL.line, back)


def labor_post_body():
    w, h = 16, 24
    goo = Ramp(['#2f8a1f', '#55b82c', '#8ee04a', '#d2ff8a'], '#2a4a3a')
    bubbles = {(6, 7): 3, (10, 11): 3, (7, 16): 3, (9, 21): 3, (11, 5): 2, (5, 13): 2, (8, 19): 2}

    def col(x, y, i):
        if y in (0, 1, 2):                                # acél bilincs
            return STEEL[max(0, i - (1 if y == 2 else 0))]
        if (x, y) in bubbles:
            return goo[bubbles[(x, y)]]
        if x == 4 and y % 6 not in (0, 1):                # üveg csillanása
            return rgb('#f2fff0')
        if x in (2, 13):                                  # az üvegcső fala
            return rgb('#a8d8c0')
        return goo[i]
    c = post_canvas(w, h, 2, 14, col, goo.line)
    c.px(8, 1, STEEL[0])                                  # csavar a bilincsen
    return c


def labor_post_top():
    return plain_top(18, 3, STEEL)


def labor_post_base():
    """Csavarozott acélperem."""
    w, h = 26, 6
    c = Canvas(w, h)
    c.fill(c.rect(4, 0, 22, 3), STEEL[2]); c.fill(c.rect(4, 0, 22, 1), STEEL[3])
    c.fill(c.rect(1, 3, 25, 6), STEEL[1]); c.fill(c.rect(1, 3, 25, 4), STEEL[3]); c.fill(c.rect(1, 5, 25, 6), STEEL[0])
    for x in (3, 22):
        c.px(x, 4, IRON[1])
    for x in range(8, 18, 3):
        c.px(x, 2, rgb('#f2c230'))
    c.outline(STEEL.line, sel=False)
    return c


def labor_toys():
    glass = (214, 238, 246, 255)
    # lombik
    a = toy_canvas(9, STRING)
    fl = a.poly([(4.5, 9), (6.5, 9), (6.5, 13), (9.5, 20), (1.5, 20), (4.5, 13)])
    a.fill(fl, glass)
    a.fill(fl & (a.Y > 15), TOXIC[2]); a.fill(fl & (a.Y > 15) & (a.Y < 16), TOXIC[3])
    a.px(4, 18, TOXIC[3]); a.px(6, 17, TOXIC[3])
    a.outline((70, 110, 130, 255), sel=False)
    # kémcső
    b = toy_canvas(9, STRING)
    tb = b.rect(4, 9, 7, 19) | b.ellipse(5.5, 19, 1.5, 1.5)
    b.fill(tb, glass)
    purple = Ramp(['#5a2f8a', '#7d47b8', '#a56be0', '#d0a6f7'], '#2f154d')
    b.fill(tb & (b.Y > 13), purple[2]); b.fill(tb & (b.Y > 13) & (b.Y < 14), purple[3])
    b.fill(b.rect(3, 9, 8, 10), (236, 248, 252, 255))
    b.outline((70, 110, 130, 255), sel=False)
    # a mutáns bab
    k = toy_canvas(11, STRING)
    bean = k.ellipse(5.5, 16, 3.2, 4.4, 0.25)
    k.ball(bean, 5.5, 16, 3.2, 4.4, TOXIC)
    k.px(7, 16, TOXIC[0]); k.px(7, 15, TOXIC[0])
    k.outline(TOXIC.line, sel=False)
    for (x, y) in ((1, 13), (9, 12), (2, 19), (9, 20)):   # sugárzik
        k.px(x, y, TOXIC[3])
    return toys_sheet([a, b, k])


# ================================================================ Romos játszóház
# Megkopott, repedezett, mohás deszka; az oszlop egymásra rakott,
# megfakult építőkocka, a talp egy nagyobb, törött kocka.

JATSZO_VARIANTS = [
    dict(p=Ramp(['#8f5a5a', '#b07474', '#c99090', '#e0b0b0'], '#4a2c2c')),
    dict(p=Ramp(['#5a7a96', '#7697b3', '#93b2cc', '#b6cee2'], '#2c4257')),
    dict(p=Ramp(['#96865a', '#b3a474', '#ccbf90', '#e2d8b0'], '#57492c')),
]
BARE = Ramp(['#8a6a48', '#a88560', '#c2a17c', '#d9bc9a'], '#4a3622')
MOSS = Ramp(['#3f5a2a', '#587a36', '#779a48', '#9dba68'], '#263a18')


def jatszo_front(w, v):
    p = v['p']
    c = Canvas(w, PAD_H)
    c.fill(c.rect(0, 0, w, PAD_H), p.line)
    c.fill(c.rect(1, 1, w - 1, 11), p[2])
    c.fill(c.rect(1, 1, w - 1, 2), p[3])
    c.fill(c.rect(1, 10, w - 1, 11), p[1])
    rnd = random.Random(w * 3)
    x = 6
    while x < w - 10:                                     # lepattogzott festék: alatta a csupasz fa
        ln, y = rnd.randint(3, 8), rnd.randint(3, 8)
        for k in range(ln):
            hgt = 1 + (1 if 0 < k < ln - 1 and rnd.random() < 0.7 else 0)
            for j in range(hgt):
                if y + j < 10:
                    c.px(x + k, y + j, BARE[2] if j == 0 else BARE[1])
        x += ln + rnd.randint(9, 20)
    for cx in (int(w * 0.3), int(w * 0.66)):              # repedések
        y = 1
        x = cx
        while y < 11:
            c.px(x, y, p.line)
            x += rnd.choice([-1, 0, 0, 1])
            y += 1
    for x in range(2, w - 2):                             # moha a tetején és az alján
        if rnd.random() < 0.22:
            c.px(x, 1, MOSS[rnd.randint(1, 3)])
        if rnd.random() < 0.12:
            c.px(x, 10, MOSS[rnd.randint(0, 2)])
    for x in (4, w - 5):                                  # rozsdás szögek
        c.px(x, 5, rgb('#6e3a1c'))
    round_corners(c, p.line)
    return c


def jatszo_mid(w, v, kind, back):
    p = v['p']
    return mid_slice(w, p[3] if kind == 0 else p[2], p[0], p.line, back, speck=(MOSS[2], 0.07), seed=kind)


def jatszo_post_body():
    """Két egymásra rakott építőkocka (a minta 24 képpontonként ismétlődik)."""
    w, h = 16, 24
    blocks = (JATSZO_VARIANTS[0]['p'], JATSZO_VARIANTS[1]['p'])
    glyph = {0: ((6, 3), (7, 3), (8, 3), (9, 3), (6, 4), (9, 4), (6, 5), (7, 5), (8, 5), (9, 5), (6, 6), (9, 6), (6, 7), (9, 7)),      # A
             1: ((6, 3), (7, 3), (8, 3), (6, 4), (9, 4), (6, 5), (7, 5), (8, 5), (6, 6), (9, 6), (6, 7), (7, 7), (8, 7))}              # B
    c = Canvas(w, h)
    for b in range(2):
        ramp = blocks[b]
        y0 = b * 12
        x0, x1 = (2, 14) if b == 0 else (3, 15)            # kicsit elcsúszva állnak
        c.fill(c.rect(x0 - 1, y0, x1 + 1, y0 + 12), ramp.line)
        c.fill(c.rect(x0, y0 + 1, x1, y0 + 11), ramp[2])
        c.fill(c.rect(x0, y0 + 1, x1, y0 + 2), ramp[3]); c.fill(c.rect(x0, y0 + 1, x0 + 1, y0 + 11), ramp[3])
        c.fill(c.rect(x1 - 1, y0 + 2, x1, y0 + 11), ramp[1]); c.fill(c.rect(x0, y0 + 10, x1, y0 + 11), ramp[1])
        for (gx, gy) in glyph[b]:
            c.px(gx + (x0 - 2), y0 + gy, rgb('#f1ead6'))
    c.pxs([(11, 6), (12, 7), (12, 8), (4, 19), (5, 20)], BARE[1])   # kopás
    c.pxs([(3, 11), (4, 11), (10, 23), (11, 23)], MOSS[2])
    return c


def jatszo_post_base():
    """Nagyobb, megrepedt kocka mohával."""
    w, h = 24, 8
    c = Canvas(w, h)
    p = JATSZO_VARIANTS[2]['p']
    c.fill(c.rect(1, 0, 23, 8), p[2])
    c.fill(c.rect(1, 0, 23, 1), p[3]); c.fill(c.rect(1, 7, 23, 8), p[1]); c.fill(c.rect(21, 1, 23, 8), p[1])
    c.pxs([(9, 0), (10, 1), (10, 2), (11, 3), (11, 4), (12, 5), (12, 6), (12, 7)], p.line)
    c.pxs([(2, 7), (3, 7), (4, 6), (5, 7), (17, 7), (18, 7), (19, 6)], MOSS[2])
    c.pxs([(15, 3), (16, 3), (15, 4)], BARE[2])
    c.outline(p.line, sel=False)
    return c


def jatszo_toys():
    # plüssmaci feje
    a = toy_canvas(10, STRING)
    bear = Ramp(['#7a5a3a', '#9c7850', '#b9966c', '#d6b890'], '#3d2c1a')
    ears = a.ellipse(2.8, 12.5, 1.8, 1.8) | a.ellipse(8.2, 12.5, 1.8, 1.8)
    a.fill(ears, bear[1])
    hd = a.ellipse(5.5, 16, 4.0, 3.8)
    a.ball(hd, 5.5, 16, 4.0, 3.8, bear)
    a.px(4, 15, (30, 20, 20, 255)); a.pxs([(7, 14), (8, 15), (7, 15), (8, 14)], (30, 20, 20, 255))   # az egyik szeme X
    a.fill(a.ellipse(5.5, 17.6, 1.4, 1.0), bear[3]); a.px(5, 17, (30, 20, 20, 255))
    a.outline(bear.line, sel=False)
    # leeresztett labda
    b = toy_canvas(11, STRING)
    bl = b.ellipse(5.5, 16.5, 4.4, 3.2) & ~b.ellipse(7.5, 12.6, 3.2, 1.8)
    b.ball(bl, 5.5, 16.5, 4.4, 3.2, JATSZO_VARIANTS[0]['p'])
    b.fill(bl & (b.X < 4.5), rgb('#e9e2cf'))
    b.outline(JATSZO_VARIANTS[0]['p'].line, sel=False)
    # megtépázott zászló
    k = toy_canvas(9, STRING)
    fl = k.poly([(2, 9), (9, 9), (9, 13), (7, 12), (6, 20), (4, 15), (2, 16)])
    k.fill(fl, JATSZO_VARIANTS[1]['p'][2]); k.fill(fl & (k.X > 6), JATSZO_VARIANTS[1]['p'][1])
    k.outline(JATSZO_VARIANTS[1]['p'].line, sel=False)
    return toys_sheet([a, b, k])


# ================================================================ Babbal benőtt lakás
# Régi parkettadeszka, amire ráfutott a bab; az oszlop faoszlop, amit
# szorosan körbetekert az inda, a talp a felszakadt padló gyökerekkel.

BABOS_VARIANTS = [
    dict(wd=Ramp(['#3a2416', '#553722', '#735030', '#94704a'], '#1f140c'), lf=LEAF),
    dict(wd=Ramp(['#6a4a28', '#8a6538', '#ab854e', '#c9a66c'], '#3a2612'), lf=LEAF_Y),
    dict(wd=Ramp(['#5a3f3a', '#7a5a52', '#9a786e', '#b89a8e'], '#33211e'), lf=LEAF_B),
]


def leafy_edge(c, w, lf, seed, rows=(1, 2, 3)):
    """Levelek a deszka felső élén: rövid, hegyes levélkék sora, itt-ott lelógva."""
    rnd = random.Random(seed)
    x = 2
    while x < w - 4:
        ln = rnd.randint(3, 5)
        drop = rnd.choice([0, 0, 1, 2])
        for k in range(ln):
            if x + k >= w - 1:
                break
            c.px(x + k, rows[0], lf[3] if k < ln - 1 else lf[2])
            if 0 < k < ln - 1:
                c.px(x + k, rows[1], lf[2])
            if drop and k == ln // 2:
                for j in range(drop):
                    c.px(x + k, rows[2] + j, lf[1])
        x += ln + rnd.randint(1, 4)


def babos_front(w, v):
    wd, lf = v['wd'], v['lf']
    c = Canvas(w, PAD_H)
    c.fill(c.rect(0, 0, w, PAD_H), wd.line)
    c.fill(c.rect(1, 1, w - 1, 11), wd[2])
    c.fill(c.rect(1, 9, w - 1, 11), wd[1])
    rnd = random.Random(w * 5)
    for x in range(2, w - 2):                             # erezet
        if rnd.random() < 0.3:
            c.px(x, rnd.randint(4, 9), wd[1])
        if rnd.random() < 0.08:
            c.px(x, rnd.randint(4, 8), wd[3])
    for x in range(16, w - 8, 22):                        # parkettaillesztések
        c.fill(c.rect(x, 3, x + 1, 11), wd[0])
    c.fill(c.rect(1, 1, w - 1, 3), lf[1])                 # ráfutott levélszőnyeg
    leafy_edge(c, w, lf, w)
    # egy inda keresztben, kis levelekkel
    y = 7
    for x in range(3, w - 3):
        if x % 9 == 0:
            y += random.Random(x + w).choice([-1, 1])
            y = max(6, min(8, y))
        c.px(x, y, STALK[2]); c.px(x, y + 1, STALK[0])
        if x % 13 == 5:
            c.pxs([(x, y - 1), (x + 1, y - 2), (x + 1, y - 1)], lf[3])
        if x % 13 == 11:
            c.pxs([(x, y + 2), (x + 1, y + 2), (x + 1, y + 3)], lf[2])
    round_corners(c, wd.line)
    return c


def babos_mid(w, v, kind, back):
    wd, lf = v['wd'], v['lf']
    return mid_slice(w, lf[2] if kind == 0 else lf[1], wd[0], wd.line, back, speck=(lf[3], 0.15), seed=kind)


def babos_post_body():
    """Faoszlop, amit az inda ferdén körbetekert (16 képpontonként ismétlődik)."""
    w, h = 16, 16

    def col(x, y, i):
        t = (y + (x - 2)) % 16                            # az inda ferde sávja
        if t in (0, 1, 2, 3):
            ramp = STALK
            j = i if t in (1, 2) else max(0, i - 1)
            return ramp[min(3, j + (1 if t == 1 else 0))]
        if t == 4:
            return WOODD[0]                               # az inda árnyéka a fán
        c = WOODD[i]
        if (x * 3 + y) % 7 == 0:
            c = WOODD[max(0, i - 1)]
        return c
    c = post_canvas(w, h, 2, 14, col, WOODD.line)
    for (x, y) in ((0, 5), (1, 4), (1, 5)):               # kilógó levelek
        c.px(x, y, LEAF[2])
    for (x, y) in ((15, 12), (14, 11), (15, 11)):
        c.px(x, y, LEAF_Y[2])
    return c


def babos_post_base():
    """Felszakadt parketta és gyökerek."""
    w, h = 30, 8
    c = Canvas(w, h)
    wd = BABOS_VARIANTS[0]['wd']
    for (pts, tone) in (([(2, 8), (10, 2), (12, 4), (7, 8)], 2), ([(28, 8), (20, 3), (18, 5), (23, 8)], 1), ([(11, 8), (13, 5), (17, 5), (19, 8)], 2)):
        m = c.poly(pts)
        c.fill(m, wd[tone]); c.fill(c.edge_of(m, ((0, -1),)), wd[3])
    for (pts) in ([(9, 8), (11, 5), (14, 4)], [(21, 8), (19, 5), (16, 4)], [(14, 8), (15, 6)]):
        m = c.curve(pts, 1.0, 0.7)
        c.fill(m, STALK[1]); c.fill(c.edge_of(m, ((0, -1),)), STALK[3])
    c.pxs([(5, 4), (6, 3), (6, 4), (24, 4), (25, 4), (24, 3)], LEAF[2])
    c.outline(wd.line, sel=False)
    return c


def bean_toys(string=rgb('#2f7030')):
    """Babhüvely, babvirág és egy aranytojás (mint a mesében)."""
    a = toy_canvas(8, string)
    pod = a.capsule(5.5, 10, 5.0, 19, 2.2, 1.2)
    a.ball(pod, 5, 14, 3, 6, Ramp(['#4d8427', '#72ad38', '#9bd052', '#c9ee8c'], '#27470f'))
    for y in (11, 14, 17):
        a.px(5, y, rgb('#c9ee8c'))
    a.outline(rgb('#27470f'), sel=False)
    b = toy_canvas(11, string)
    for (dx, dy) in ((0, -3), (3, 0), (0, 3), (-3, 0)):
        pt = b.ellipse(5.5 + dx * 0.8, 16 + dy * 0.8, 2.2, 2.2)
        b.fill(pt, rgb('#f8f2fc'))
    b.fill(b.ellipse(5.5, 16, 1.4, 1.4), rgb('#f2c230'))
    b.px(4, 13, rgb('#ffffff')); b.px(8, 18, rgb('#e6daf0'))
    b.outline(rgb('#6f5a86'), sel=False)
    k = toy_canvas(10, string)
    egg = k.ellipse(5.5, 16, 3.6, 4.6)
    k.ball(egg, 5.5, 16, 3.6, 4.6, Ramp(['#c08a18', '#e6b030', '#ffd95a', '#fff6c0'], '#6a4a08'))
    k.outline(rgb('#6a4a08'), sel=False)
    k.px(1, 12, rgb('#fff6c0')); k.px(9, 20, rgb('#fff6c0'))
    return toys_sheet([a, b, k])


def babos_toys():
    # babhüvely, babvirág és egy fél pár zokni
    sheet = bean_toys()
    s = toy_canvas(9, STRING)
    sock = s.rect(3.5, 9, 7.5, 17) | s.capsule(5.5, 18, 8.5, 19, 2.0)
    s.fill(sock, RED[2]); s.fill(sock & (s.X < 5), RED[3])
    s.fill(s.rect(3.5, 9, 7.5, 11), rgb('#f4f6f9'))
    s.fill(s.rect(3.5, 13, 7.5, 14) & sock, rgb('#f4f6f9'))
    s.outline(RED.line, sel=False)
    sheet.paste(s.image(), (P.TOY_W * 2, 0))
    return sheet


# ================================================================ Felhők között: az égig érő paszuly
# A lap egy óriási bablevél: hegyes végek, világos főér, erezet. Az oszlop
# két összefonódó szár, fent levélgallér, lent gyökerek.

BEAN_VARIANTS = [dict(lf=LEAF), dict(lf=LEAF_Y), dict(lf=LEAF_B)]


def leaf_shape(w, seed=0):
    """Felül és alul átlátszó sorok oszloponként. A levél teteje végig lapos
    (azon áll a cica), az alja a két vége felé hosszan, ívesen felfut, így a
    lap oldalról nézett, hegyes csúcsú levélnek látszik."""
    tops, bots = [], []
    taper = 16
    for x in range(w):
        d = min(x, w - 1 - x)
        t = 1 if d < 2 else 0
        b = int(round(9.0 * (1 - d / taper) ** 1.25)) if d < taper else 0
        if b == 0 and (x + seed) % 12 == 0:               # finoman csipkés alsó szél
            b = 1
        tops.append(t)
        bots.append(b)
    return lambda x: (tops[x], bots[x])


def bean_front(w, v):
    lf = v['lf']
    c = Canvas(w, PAD_H)
    shape = leaf_shape(w)
    for x in range(w):
        t, b = shape(x)
        n = PAD_H - b - t
        for y in range(t, PAD_H - b):
            k = y - t
            if k == 0:
                i = 3                                     # a levél felső, megvilágított színe
            elif k <= max(1, n // 3):
                i = 2
            elif k < n - 1:
                i = 1
            else:
                i = 0
            c.a[y, x] = lf[i]
    # a levél vastag főere a felső él alatt, belőle lefelé hajló oldalerek
    for x in range(5, w - 5):
        t, b = shape(x)
        if PAD_H - b - t >= 4:
            c.px(x, t + 2, lf[3])
    for x in range(12, w - 12, 9):
        t, b = shape(x)
        for k in range(1, 7):
            y = t + 2 + k
            if y < PAD_H - b - 1:
                c.px(x + k // 2, y, lf[3] if k < 3 else lf[2])
    for x in range(18, w - 12, 27):                       # harmatcsepp
        c.px(x, 1, rgb('#e8fff0')); c.px(x + 1, 1, lf[3])
    c.outline(lf.line, sel=False)
    return c


def bean_mid(w, v, kind, back):
    lf = v['lf']
    shape = leaf_shape(w, seed=5 + kind * 6)
    return mid_slice(w, lf[3] if kind == 0 else lf[2], lf[0], lf.line, back, shape=shape)


def bean_post_body():
    """Két összefonódó szár (a minta 16 képpontonként ismétlődik)."""
    w, h = 16, 16
    c = Canvas(w, h)
    for y in range(h):
        ph = y / h * 2 * math.pi
        strands = []
        for k, ramp in ((0, STALK), (1, STALK_D)):
            a = ph + k * math.pi
            strands.append((math.cos(a), 8 + math.sin(a) * 2.6, ramp))
        for z, cx, ramp in sorted(strands, key=lambda s: s[0]):     # a hátsó előbb
            r = 3.6 + 0.5 * z
            for x in range(int(math.floor(cx - r)), int(math.ceil(cx + r))):
                if 0 <= x < w and abs(x + 0.5 - cx) <= r:
                    c.a[y, x] = ramp[cyl_index(x, cx, r + 0.5)]
            for x in (int(math.floor(cx - r)) - 1, int(math.ceil(cx + r))):
                if 0 <= x < w and c.a[y, x, 3] == 0:
                    c.a[y, x] = ramp.line
    # sötét vonal ott, ahol az elülső szár a hátsót takarja
    front, backs = set(STALK.t), set(STALK_D.t)
    for y in range(h):
        for x in range(1, w - 1):
            if tuple(int(v) for v in c.a[y, x]) in front and tuple(int(v) for v in c.a[y, x + 1]) in backs:
                c.a[y, x + 1] = STALK_D.line
            if tuple(int(v) for v in c.a[y, x]) in front and tuple(int(v) for v in c.a[y, x - 1]) in backs:
                c.a[y, x - 1] = STALK_D.line
    return c


def bean_post_top():
    """Levélgallér a lap alatt."""
    w, h = 26, 7
    c = Canvas(w, h)
    for (pts, ramp) in (([(13, 0), (2, 1), (0, 4), (8, 4)], LEAF), ([(13, 0), (24, 1), (26, 4), (18, 4)], LEAF_Y), ([(9, 1), (17, 1), (13, 7)], LEAF)):
        m = c.poly(pts)
        c.fill(m, ramp[2]); c.fill(c.edge_of(m, ((0, -1),)), ramp[3]); c.fill(c.edge_of(m, ((0, 1),)), ramp[1])
    c.outline(LEAF.line, sel=False)
    return c


def bean_post_base():
    """Szétterülő gyökerek és két levél."""
    w, h = 34, 9
    c = Canvas(w, h)
    for pts in ([(17, 0), (12, 4), (5, 6), (1, 8.5)], [(17, 0), (22, 4), (29, 6), (33, 8.5)], [(15, 1), (14, 5), (10, 8.5)], [(19, 1), (20, 5), (24, 8.5)], [(17, 2), (17, 8.5)]):
        m = c.curve(pts, 2.0, 0.9)
        c.fill(m, STALK[1]); c.fill(c.edge_of(m, ((0, -1), (-1, 0))), STALK[3]); c.fill(c.edge_of(m, ((0, 1),)), STALK[0])
    core = c.rect(12, 0, 22, 3)
    c.fill(core, STALK[2]); c.fill(c.rect(12, 0, 15, 3), STALK[3]); c.fill(c.rect(19, 0, 22, 3), STALK[1])
    c.pxs([(6, 3), (7, 2), (7, 3), (8, 3)], LEAF_Y[2]); c.pxs([(26, 3), (27, 2), (27, 3), (28, 3)], LEAF[2])
    c.outline(STALK.line, sel=False)
    return c


# ---------------------------------------------------------------- összesítés

THEMES = {
    'kondi': dict(pads=(kondi_front, kondi_mid, KONDI_VARIANTS), body=kondi_post_body, top=kondi_post_top, base=kondi_post_base, toys=kondi_toys),
    'iskola': dict(pads=(iskola_front, iskola_mid, ISKOLA_VARIANTS), body=iskola_post_body, top=iskola_post_top, base=iskola_post_base, toys=iskola_toys),
    'patkany': dict(pads=(patkany_front, patkany_mid, PATKANY_VARIANTS), body=patkany_post_body, top=patkany_post_top, base=patkany_post_base, toys=patkany_toys),
    'labor': dict(pads=(labor_front, labor_mid, LABOR_VARIANTS), body=labor_post_body, top=labor_post_top, base=labor_post_base, toys=labor_toys),
    'jatszohaz': dict(pads=(jatszo_front, jatszo_mid, JATSZO_VARIANTS), body=jatszo_post_body, base=jatszo_post_base, toys=jatszo_toys),
    'babos': dict(pads=(babos_front, babos_mid, BABOS_VARIANTS), body=babos_post_body, base=babos_post_base, toys=babos_toys),
    'felho': dict(pads=(bean_front, bean_mid, BEAN_VARIANTS), body=bean_post_body, top=bean_post_top, base=bean_post_base, toys=bean_toys),
}


def build_all():
    """{téma-id: {fájlnév: kép}}"""
    with _scope:
        return {tid: P.build_theme(t) for tid, t in THEMES.items()}


_scope.close()
