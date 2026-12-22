"""A felső emeletek ellenségei: a kísérleti patkány (7. emelet) és a laboráns
(8. emelet). Mindkettő jobbra néz; a játék tükrözi, ha balra megy.

  rat.png    6 képkocka, 40x24 (talpvonal: 22. sor) – "csuklyás" laborpatkány:
             fehér test, sötét fej és hátcsík (így a világos szobában is jól
             látszik), piros szem, a fülében sárga sorszámos jelölő
  labor.png  6 képkocka, 44x58 (talpvonal: 56. sor) – fehér köpenyes,
             védőszemüveges laboráns, kezében bugyborékoló zöld lombik
"""
import math
from px import Canvas, Ramp, RampScope, rgb

_scope = RampScope()

FUR = Ramp(['#a9a2a8', '#d0cace', '#efecee', '#ffffff'], '#352c34')
FUR_FAR = Ramp(['#8a848a', '#a9a2a8', '#c6c0c5', '#dcd8db'], '#352c34')
HOOD = Ramp(['#25222b', '#38343f', '#524d5a', '#77717f'], '#131116')      # a "csuklyás" patkány sötét feje és hátcsíkja
PINK = Ramp(['#c9788e', '#eb9fb0', '#f9c3cf', '#ffe1e8'], '#7a3f50')
EYE = rgb('#ff5a6a')
TAG = rgb('#f2c230')

COAT = Ramp(['#aeb9c4', '#d3dbe3', '#eef2f6', '#ffffff'], '#56616e')
COAT_FAR = Ramp(['#8f9aa6', '#aeb9c4', '#c9d2db', '#dde3e9'], '#4a545f')
SKIN = Ramp(['#c98a62', '#e6aa7e', '#f6c9a0', '#ffe2c4'], '#7a4a2e')
HAIR = Ramp(['#6a3414', '#96501e', '#c0702c', '#e09a4c'], '#3a1a08')
PANTS = Ramp(['#243a4a', '#33556a', '#48738a', '#6a97ad'], '#12202a')
PANTS_FAR = Ramp(['#1a2c38', '#243a4a', '#33556a', '#48738a'], '#12202a')
SHOE = Ramp(['#15161a', '#24262c', '#3a3d45', '#585c66'], '#08090b')
GLOVE = Ramp(['#b89a12', '#e0c020', '#f7de4a', '#fff29a'], '#5e4e06')
GOGGLE = Ramp(['#1f6e72', '#2f9a96', '#55c2b4', '#b6f2e6'], '#0f3d40')
GOO = Ramp(['#2f8a1f', '#55b82c', '#8ee04a', '#d2ff8a'], '#174d10')
GLASS = (214, 238, 246, 255)
GLASS_LINE = (70, 110, 130, 255)
INK = rgb('#231518')


# ---------------------------------------------------------------- patkány

def rat_frame(phase):
    """Futó csuklyás laborpatkány: nyújtott test, a lábak párban lendülnek, a farok hullámzik."""
    W, H, g = 40, 24, 22
    c = Canvas(W, H)
    s = math.sin(phase)
    bob = 1 if s > 0.4 else 0                       # fent van a levegőben
    by = g - 7.5 - bob

    # farok: hosszú, csupasz, hullámzó
    wv = math.sin(phase + 0.8) * 1.6
    tail = [(11, by + 1.5), (7, by + 2.5 - wv * 0.4), (4, by + 0.5 + wv), (1.5, by - 2.5 + wv * 0.6)]
    tm = c.curve(tail, 1.3, 0.7)
    c.fill(tm, PINK[1])
    c.fill(c.edge_of(tm, ((0, -1),)), PINK[3])

    # túloldali lábak (sötétebbek)
    def leg(x, ph, far, front):
        sw = math.cos(ph) * (4.0 if front else 3.4)
        lift = max(0.0, math.sin(ph)) * 2.4
        ramp = FUR_FAR if far else FUR
        hipx, hipy = x, by + 3.0
        px_, py_ = x + sw, g - 0.8 - lift
        m = c.capsule(hipx, hipy, px_, py_ - 1.0, 2.0, 1.2)
        c.tube(m, hipx, hipy, px_, py_, 2.0, ramp)
        paw = c.ellipse(px_ + 1.0, py_ - 0.2, 1.9, 1.0)
        c.fill(paw, PINK[1] if far else PINK[2])

    leg(15.5, phase + math.pi, True, False)
    leg(26.0, phase, True, True)

    # test: hátul púpos, elöl elkeskenyedik
    body = c.ellipse(17.0, by, 8.6, 5.6) | c.ellipse(24.5, by + 0.6, 6.2, 4.6)
    c.ball(body, 18.5, by - 1.0, 13.0, 7.0, FUR)
    belly = c.ellipse(19.5, by + 4.4, 8.5, 1.8) & body
    c.fill(belly, FUR[1])

    # fej: hegyes orr, kerek fülek
    hx, hy = 31.0, by + 0.2
    ear_far = c.ellipse(hx - 3.6, hy - 5.2, 2.5, 2.7)
    c.fill(ear_far, PINK[1])
    head = c.ellipse(hx, hy, 4.6, 4.0) | c.poly([(hx + 1, hy - 3.2), (hx + 8.2, hy + 1.2), (hx + 1, hy + 3.6)])
    c.ball(head, hx - 0.5, hy - 0.8, 8.0, 5.2, HOOD)
    snout = head & (c.X > hx + 5.2)
    c.fill(snout, PINK[2])
    # a csuklya a vállra is ráér, és csíkban végigfut a háton
    hood = (body & (c.X > hx - 7.5)) | (body & (c.Y < by - 3.6) & (c.X > 12))
    c.ball(hood & ~head, 18.5, by - 1.0, 13.0, 7.0, HOOD)
    ear = c.ellipse(hx - 1.4, hy - 4.6, 2.9, 3.1)
    c.ball(ear, hx - 1.4, hy - 4.6, 2.9, 3.1, PINK, thr=(0.2, 0.45, 0.8))
    c.fill(c.ellipse(hx - 1.2, hy - 4.2, 1.4, 1.7), PINK[1])
    c.px(int(hx - 3), int(hy - 6), TAG); c.px(int(hx - 3), int(hy - 5), rgb('#b89a12'))      # füljelölő
    # piros szem csillanással, rózsaszín orr, kilógó fogak
    ex, ey = int(hx + 2), int(hy - 1)
    c.pxs([(ex, ey), (ex + 1, ey), (ex, ey + 1), (ex + 1, ey + 1)], EYE)
    c.px(ex, ey, rgb('#ffd0d6'))
    c.px(int(hx + 8), int(hy + 1), PINK[0])
    c.px(int(hx + 6), int(hy + 3), (255, 255, 255, 255))

    # innenső lábak
    leg(13.5, phase, False, False)
    leg(27.5, phase + math.pi, False, True)

    c.outline()
    # bajusz
    wy = int(hy + 1)
    c.pxs([(int(hx + 9), wy - 2), (int(hx + 10), wy - 3)], (255, 255, 255, 210))
    c.pxs([(int(hx + 9), wy + 2), (int(hx + 10), wy + 3)], (255, 255, 255, 210))
    return c


def rat_frames():
    return [rat_frame(i / 6.0 * 2 * math.pi) for i in range(6)]


# ---------------------------------------------------------------- laboráns

def labor_frame(phase):
    """Fehér köpenyes laboráns: nagy fej, védőszemüveg, sárga gumikesztyű; siet,
    és maga előtt egy bugyborékoló zöld lombikot egyensúlyoz."""
    W, H, g = 44, 58, 56
    c = Canvas(W, H)
    bob = -1 if math.sin(2 * phase + 0.6) > 0.3 else 0
    bx, by = 20.0, 34.0 + bob                      # a törzs közepe

    def step(ph):
        return 5.0 * math.cos(ph), max(0.0, -math.sin(ph)) * 3.2

    def leg(hipx, ph, far):
        dx, lift = step(ph)
        ramp = PANTS_FAR if far else PANTS
        fx, fy = hipx + dx, g - lift
        kx, ky = (hipx + fx) / 2 + 1.2, (by + 9 + fy) / 2
        m = c.capsule(hipx, by + 9, kx, ky, 2.6, 2.2) | c.capsule(kx, ky, fx, fy - 2.2, 2.2, 1.9)
        c.tube(m, hipx, by + 9, fx, fy - 2, 2.5, ramp)
        shoe = c.ellipse(fx + 1.4, fy - 1.3, 3.6, 1.9) | c.rect(fx - 1.8, fy - 2.4, fx + 2.0, fy)
        c.ball(shoe, fx + 1.0, fy - 1.6, 4.0, 2.2, SHOE, thr=(0.3, 0.55, 0.92))

    # túloldali láb és kar
    leg(bx - 1.5, phase + math.pi, True)
    sw = math.sin(phase) * 3.0
    far_arm = c.capsule(bx - 1, by - 5, bx - 4 - sw, by + 5, 2.3, 2.0)
    c.tube(far_arm, bx - 1, by - 5, bx - 4 - sw, by + 5, 2.3, COAT_FAR)
    c.fill(c.ellipse(bx - 4.4 - sw, by + 6.4, 2.1, 2.0), GLOVE[1])

    # innenső láb (a combját takarja a köpeny)
    leg(bx + 1.5, phase, False)

    # köpeny: a térdig ér, alul kicsit lobog
    fl = math.sin(phase * 2) * 0.8
    coat = c.poly([(bx - 6.5, by - 9), (bx + 6.0, by - 9), (bx + 7.5, by + 4), (bx + 8.2 + fl, by + 13.5),
                   (bx - 8.6 - fl, by + 13.5), (bx - 7.5, by + 4)]) | c.ellipse(bx, by - 8, 6.5, 3.2)
    c.ball(coat, bx - 1.5, by, 10.0, 16.0, COAT)
    c.fill(c.rect(bx + 1.5, by - 8, bx + 2.5, by + 13.5) & coat, COAT[1])        # gomboláspánt
    for k in range(3):
        c.px(int(bx + 3), int(by - 4 + k * 5), COAT[0])                          # gombok
    c.fill(c.rect(bx - 5, by + 3, bx - 1, by + 4) & coat, COAT[0])               # zseb
    c.fill(c.rect(bx - 5, by + 4, bx - 1, by + 8) & coat, COAT[1])
    c.px(int(bx - 4), int(by + 2), rgb('#c8323c')); c.px(int(bx - 2), int(by + 2), rgb('#2f69b0'))   # tollak a zsebben
    c.fill(c.rect(bx - 5, by - 5, bx - 2, by - 2) & coat, rgb('#2f69b0'))        # névkitűző
    c.px(int(bx - 4), int(by - 4), (255, 255, 255, 255))
    # gallér és nyak
    c.fill(c.rect(bx - 1.5, by - 12, bx + 2.5, by - 8.5), SKIN[1])
    c.fill(c.poly([(bx - 4.5, by - 9.5), (bx + 0.5, by - 9.5), (bx - 1.5, by - 5.5)]) & coat, COAT[3])
    c.fill(c.poly([(bx + 5.5, by - 9.5), (bx + 0.5, by - 9.5), (bx + 2.5, by - 5.5)]) & coat, COAT[1])

    c.fill(c.rect(bx - 9, by + 12.5, bx + 9, by + 13.5) & coat, COAT[0])         # a köpeny alsó szegélye

    # fej: nagy, kerek; kócos haj, védőszemüveg
    hx, hy = 22.5, 13.0 + bob * 0.5
    hy = round(hy * 2) / 2
    head = c.ellipse(hx, hy, 8.4, 8.0)
    c.ball(head, hx - 1, hy - 1, 9.5, 9.0, SKIN)
    hair = (c.ellipse(hx - 1.5, hy - 3.2, 8.8, 6.6) & ~c.ellipse(hx + 3.5, hy + 2.6, 8.2, 6.6)) | c.ellipse(hx - 6.6, hy + 1.0, 2.8, 4.6)
    c.ball(hair, hx - 2, hy - 4, 10.0, 8.0, HAIR)
    for (tx, ty, ex_, ey_) in ((hx - 6, hy - 8.5, hx - 8.5, hy - 11.5), (hx - 1, hy - 9.5, hx - 1.5, hy - 13), (hx + 4, hy - 8.5, hx + 6.5, hy - 11.5), (hx - 9, hy - 4, hx - 12, hy - 5.5)):
        tuft = c.capsule(tx, ty, ex_, ey_, 1.8, 0.7)                             # égnek álló tincsek
        c.fill(tuft, HAIR[2]); c.fill(c.edge_of(tuft, ((0, -1), (-1, 0))), HAIR[3])
    c.fill(c.ellipse(hx - 3.2, hy + 1.5, 1.7, 2.2), SKIN[1])                     # fül
    # szemüvegpánt és lencsék
    c.fill(c.rect(hx - 8, hy - 1.5, hx + 6, hy - 0.5) & (head | hair), GOGGLE.line)
    for lx in (hx + 1.2, hx + 6.2):
        lens = c.ellipse(lx, hy - 0.6, 2.9, 2.9)
        c.fill(lens, GOGGLE.line)
        inner = c.ellipse(lx, hy - 0.6, 2.0, 2.0)
        c.ball(inner, lx - 0.5, hy - 1.2, 2.4, 2.4, GOGGLE, thr=(0.25, 0.5, 0.8))
        c.px(int(lx - 1), int(hy - 2), (255, 255, 255, 255))
    # orr, tátott száj (kapkodja a levegőt)
    c.px(int(hx + 8), int(hy + 2), SKIN[1]); c.px(int(hx + 8), int(hy + 3), SKIN[0])
    c.pxs([(int(hx + 4), int(hy + 5)), (int(hx + 5), int(hy + 5)), (int(hx + 4), int(hy + 6))], rgb('#7a2f2f'))

    # innenső kar előrenyújtva, benne a lombik
    ax, ay = bx + 10.5, by - 0.5 + bob * 0.5
    arm = c.capsule(bx + 1.5, by - 5.5, bx + 6, by + 0.5, 2.5, 2.2) | c.capsule(bx + 6, by + 0.5, ax, ay, 2.2, 2.0)
    c.tube(arm, bx + 1.5, by - 5.5, ax, ay, 2.4, COAT)
    # lombik
    fx, fy = ax + 4.0, ay + 1.5
    slosh = math.sin(phase * 2) * 1.2
    fl_m = c.poly([(fx - 1.2, fy - 11), (fx + 1.2, fy - 11), (fx + 1.2, fy - 6.5), (fx + 4.8, fy + 0.5), (fx - 4.8, fy + 0.5), (fx - 1.2, fy - 6.5)])
    c.fill(fl_m, GLASS)
    liq = fl_m & (c.Y > fy - 4.2 + (c.X - fx) * 0.18 * slosh)
    c.fill(liq, GOO[2])
    c.fill(liq & (c.Y < fy - 3.0 + (c.X - fx) * 0.18 * slosh), GOO[3])
    c.fill(c.rect(fx - 1.8, fy - 12, fx + 1.8, fy - 11), GLASS)
    c.px(int(fx - 2), int(fy - 2), (255, 255, 255, 255))
    glove = c.ellipse(ax + 0.8, ay + 0.8, 2.6, 2.4)
    c.ball(glove, ax + 0.4, ay + 0.2, 2.8, 2.6, GLOVE)

    c.outline()
    # a lombik fölött buborékok szállnak
    k = int(phase / (2 * math.pi) * 6 + 0.5) % 6
    for (dx, dy, on) in ((-1, -14 - (k % 3) * 2, True), (1.5, -16 - ((k + 1) % 3) * 2, k % 2 == 0), (0, -20 - (k % 2) * 2, k % 3 == 0)):
        if on and fy + dy > 1:
            c.px(int(fx + dx), int(fy + dy), GOO[3])
            c.px(int(fx + dx) + 1, int(fy + dy), GOO[2])
    return c


def labor_frames():
    return [labor_frame(i / 6.0 * 2 * math.pi) for i in range(6)]


def build_all():
    """{fájlnév: képkockák listája} – a make_art.py egy sorba rakja őket."""
    with _scope:
        return {'rat.png': rat_frames(), 'labor.png': labor_frames()}


_scope.close()
