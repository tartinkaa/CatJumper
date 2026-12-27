"""A felső emeletek ellenségei: a kísérleti patkány (7. emelet) és a laboráns
(8. emelet). Mindkettő jobbra néz; a játék tükrözi, ha balra megy.

  rat.png    6 képkocka, 40x24 (talpvonal: 22. sor) – "csuklyás" laborpatkány:
             fehér test, sötét fej és hátcsík (így a világos szobában is jól
             látszik), piros szem, a fülében sárga sorszámos jelölő
  labor.png  6 képkocka, 60x72 (talpvonal: 70. sor) – zöld manó laboráns
             (hegyes fül, hosszú orr, vékony végtagok) fehér köpenyben, égnek álló, tüskés kék hajjal és szürke védőszemüveggel, kezében
             bugyborékoló zöld lombik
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
GOB = Ramp(['#2e7a25', '#4da633', '#7acd4b', '#b7ee7f'], '#174414')            # a manó bőre: a főzet (GOO) és a paszulyszár (bean.py STALK) zöldjének közepe
HAIR = Ramp(['#2f6db5', '#4a9ae0', '#7cc3f5', '#c2e8ff'], '#173a63')
PANTS = Ramp(['#243a4a', '#33556a', '#48738a', '#6a97ad'], '#12202a')
PANTS_FAR = Ramp(['#1a2c38', '#243a4a', '#33556a', '#48738a'], '#12202a')
SHOE = Ramp(['#15161a', '#24262c', '#3a3d45', '#585c66'], '#08090b')
GLOVE = Ramp(['#b89a12', '#e0c020', '#f7de4a', '#fff29a'], '#5e4e06')
GOGGLE = Ramp(['#8b929a', '#adb4bb', '#ced4d9', '#eef1f3'], '#4b525a')
GOO = Ramp(['#2f8a1f', '#55b82c', '#8ee04a', '#d2ff8a'], '#174d10')
GLASS = (214, 238, 246, 255)
GLASS_LINE = (70, 110, 130, 255)
INK = rgb('#231518')
for _r in (GOB, GOGGLE):                    # a saját körvonalszínükkel rajzolt részek mellett is ez legyen a körvonal
    Ramp.registry[_r.line] = _r.line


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

def labor_hair(c, hx, hy):
    """Égnek álló, hátrafelé szétálló tüskés haj: legyező alakban sugárzó
    tincsek a homloktól a tarkóig. Visszaadja a haj maszkját."""
    # tüskék: (irány fokban, 0 = előre, 90 = fölfelé, 180 = hátra; hossz a fej közepétől)
    spikes = ((60, 15.5), (91, 18.0), (122, 17.5), (153, 18.5), (184, 17.5), (215, 15.5))
    half, base = 16.5, 10.8                         # a tüskék tövének fél szélessége (fok) és sugara

    def at(deg, rad):
        a = math.radians(deg)
        return hx + rad * math.cos(a), hy - rad * math.sin(a)

    face = c.ellipse(hx + 4.6, hy + 2.4, 9.0, 8.4)   # az arc szabadon marad
    cap = c.ellipse(hx - 0.8, hy - 0.6, 10.2, 9.6) & ~face
    hair = cap.copy()
    c.ball(cap, hx - 2, hy - 3, 12.5, 11.5, HAIR)
    for deg, rad in spikes:
        tip = at(deg, rad)
        lit = c.poly([at(deg + half, base), tip, at(deg, base - 4)]) & ~face
        dark = c.poly([at(deg - half, base), tip, at(deg, base - 4)]) & ~face
        if deg > 125:                               # hátul a tüskék felső éle kapja a fényt
            lit, dark = dark, lit
        c.fill(dark, HAIR[1])
        c.fill(lit, HAIR[2])
        c.fill(c.edge_of(lit | dark, ((0, -1),)) & lit, HAIR[3])
        hair |= lit | dark
    for deg, _ in spikes[:-1]:                      # sötét hajtövek a tincsek között
        x0, y0 = at(deg + half, base - 0.5)
        x1, y1 = at(deg + half, base - 4.0)
        c.line(x0, y0, x1, y1, HAIR[0], cap)
    return hair


def labor_frame(phase):
    """Zöld manó laboráns: nagy fej hosszú, hegyes füllel és orral, vigyorgó
    száj, vékony végtagok, nagy kéz és hegyes orrú cipő. A ruhája a régi:
    fehér köpeny, sárga gumikesztyű; tüskés kék haj, szürke védőszemüveg.
    Siet, és maga előtt egy bugyborékoló zöld lombikot egyensúlyoz."""
    W, H, g = 60, 72, 70
    c = Canvas(W, H)
    bob = -1 if math.sin(2 * phase + 0.6) > 0.3 else 0
    bx, by = 27.0, 45.0 + bob                      # a törzs közepe

    def step(ph):
        return 5.4 * math.cos(ph), max(0.0, -math.sin(ph)) * 3.6

    def leg(hipx, ph, far):                        # vékony láb, behajlított térd, nagy cipő
        dx, lift = step(ph)
        ramp = PANTS_FAR if far else PANTS
        fx, fy = hipx + dx, g - lift
        kx, ky = (hipx + fx) / 2 + 2.2, (by + 9 + fy) / 2 - 0.5
        m = c.capsule(hipx, by + 9, kx, ky, 2.5, 2.1) | c.capsule(kx, ky, fx, fy - 2.6, 2.1, 1.8)
        c.tube(m, hipx, by + 9, fx, fy - 2.4, 2.5, ramp)
        shoe = (c.ellipse(fx + 1.6, fy - 1.7, 4.6, 2.3) | c.rect(fx - 2.4, fy - 3.2, fx + 2.0, fy)
                | c.poly([(fx + 2.0, fy - 3.6), (fx + 9.0, fy - 1.6), (fx + 2.0, fy)]))            # hosszú, hegyes orrú cipő
        c.ball(shoe, fx + 1.6, fy - 2.2, 7.0, 3.2, SHOE, thr=(0.3, 0.55, 0.92))

    # túloldali láb és kar
    leg(bx - 2.2, phase + math.pi, True)
    sw = math.sin(phase) * 3.2
    far_arm = c.capsule(bx - 3, by - 7, bx - 7.5 - sw, by + 3.5, 2.3, 2.0)
    c.tube(far_arm, bx - 3, by - 7, bx - 7.5 - sw, by + 3.5, 2.3, COAT_FAR)
    far_hand = c.ellipse(bx - 8.0 - sw, by + 5.6, 3.1, 2.9)
    c.ball(far_hand, bx - 8.4 - sw, by + 5.0, 3.4, 3.2, GLOVE, thr=(0.45, 0.75, 0.97))

    # innenső láb (a combját takarja a köpeny)
    leg(bx + 2.2, phase, False)

    # köpeny: keskeny váll, kicsit görbe hát, a túl nagy köpeny alja hátrafelé lobog
    fl = math.sin(phase * 2) * 1.0
    coat = (c.poly([(bx - 6.0, by - 10.5), (bx + 6.6, by - 10.5), (bx + 7.6, by + 2), (bx + 8.6 + fl * 0.5, by + 12.5),
                    (bx - 12.5 - fl, by + 12.5), (bx - 8.6, by + 2)])
            | c.ellipse(bx - 0.4, by - 9.2, 7.0, 3.6) | c.ellipse(bx - 4.6, by - 5.0, 5.2, 6.4))
    c.ball(coat, bx - 2.5, by, 12.5, 17.5, COAT)
    c.fill(c.rect(bx + 2.5, by - 9, bx + 3.5, by + 12.5) & coat, COAT[1])        # gomboláspánt
    for k in range(3):
        c.pxs([(int(bx + 4.5), int(by - 4 + k * 5)), (int(bx + 4.5), int(by - 3 + k * 5))], COAT[0])   # gombok
    c.fill(c.rect(bx - 6, by + 3, bx - 1, by + 4) & coat, COAT[0])               # zseb
    c.fill(c.rect(bx - 6, by + 4, bx - 1, by + 9) & coat, COAT[1])
    for px_, col in ((bx - 5, '#c8323c'), (bx - 3, '#2f69b0')):                  # tollak a zsebben
        c.pxs([(int(px_), int(by + 1)), (int(px_), int(by + 2))], rgb(col))
    c.fill(c.rect(bx - 6, by - 6, bx - 2, by - 3) & coat, rgb('#2f69b0'))        # névkitűző
    c.pxs([(int(bx - 5), int(by - 5)), (int(bx - 4), int(by - 5))], (255, 255, 255, 255))
    c.fill(c.rect(bx - 14, by + 11.5, bx + 11, by + 12.5) & coat, COAT[0])       # a köpeny alsó szegélye
    # nyak és gallér
    c.fill(c.rect(bx + 0.5, by - 15, bx + 6.0, by - 10), GOB[0])
    for pts, tone in (([(bx - 4.0, by - 11.5), (bx + 2.6, by - 11.5), (bx + 0.2, by - 5.6)], COAT[3]),
                      ([(bx + 8.4, by - 11.5), (bx + 2.6, by - 11.5), (bx + 4.8, by - 5.6)], COAT[2])):
        lapel = c.poly(pts) & coat
        c.fill(lapel, tone)
        c.fill(c.edge_of(lapel, ((0, 1), (-1, 0), (1, 0))) & (c.Y > by - 11), COAT[0])

    # fej: nagy, előretolt manófej hegyes állal; égnek álló kék haj
    hx, hy = 31.5, 21.0 + bob
    head = c.ellipse(hx, hy, 9.6, 9.2) | c.ellipse(hx + 3.0, hy + 5.6, 6.6, 5.6) | c.poly([(hx - 1.0, hy + 9.0), (hx + 5.0, hy + 13.4), (hx + 9.0, hy + 8.0)])
    c.ball(head, hx + 1.5, hy + 3.5, 15.0, 15.0, GOB, thr=(0.24, 0.42, 0.93))
    hair = labor_hair(c, hx, hy)
    # szemüvegpánt
    c.fill(c.rect(hx - 11, hy - 2, hx + 7, hy) & (head | hair), GOGGLE.line)
    c.fill(c.rect(hx - 11, hy - 2, hx + 7, hy - 1) & (head | hair), GOGGLE[0])
    # nagy, hegyes fül: hátra és fölfelé áll, a haj elé rajzolva
    ear = c.poly([(hx - 5.6, hy + 0.5), (hx - 8.5, hy - 4.5), (hx - 14.5, hy - 8.5), (hx - 10.5, hy + 1.5), (hx - 3.0, hy + 6.5)])
    c.fill(c.edge_of(~ear) & c.filled(), GOB.line)
    c.fill(ear, GOB[2])
    c.fill(c.poly([(hx - 6.0, hy + 2.0), (hx - 8.8, hy - 1.5), (hx - 11.5, hy - 4.0), (hx - 9.0, hy + 1.0), (hx - 5.0, hy + 4.2)]) & ear, GOB[1])     # fülkagyló
    c.fill(c.edge_of(ear, ((0, -1), (1, 0))) & (c.Y < hy), GOB[3])
    # lencsék
    for lx in (hx + 1.5, hx + 7.5):
        c.fill(c.ellipse(lx, hy - 0.5, 3.6, 3.6), GOGGLE.line)
        inner = c.ellipse(lx, hy - 0.5, 2.6, 2.6)
        c.ball(inner, lx - 0.5, hy - 1.2, 3.0, 3.0, GOGGLE, thr=(0.25, 0.5, 0.8))
        c.pxs([(int(lx - 1.5), int(hy - 2)), (int(lx - 0.5), int(hy - 2)), (int(lx - 1.5), int(hy - 1))], (255, 255, 255, 255))
    # hosszú, hegyes, kicsit lefelé görbülő orr
    nose = c.poly([(hx + 7.0, hy + 3.2), (hx + 11.5, hy + 3.6), (hx + 14.6, hy + 7.4), (hx + 7.0, hy + 7.0)])
    c.fill(nose, GOB[2])
    c.fill(c.edge_of(nose, ((0, -1),)), GOB[3])
    c.fill(c.edge_of(nose, ((0, 1),)), GOB[1])                                  # az orr alja árnyékban
    c.px(int(hx + 11), int(hy + 6), GOB[0])                                      # orrlyuk
    # széles vigyor, az alsó állkapocsból két fog áll ki
    my = hy + 9.0
    c.fill(c.rect(hx + 0.0, my, hx + 8.0, my + 1.0) & head, GOB.line)
    c.px(int(hx - 1), int(my - 1), GOB.line)
    c.pxs([(int(hx + 2), int(my - 1)), (int(hx + 6), int(my - 1))], (255, 255, 255, 255))
    c.fill(c.rect(hx + 1.0, my + 1.0, hx + 7.0, my + 2.0) & head, GOB[1])        # alsó ajak

    # innenső kar előrenyújtva: vékony ujj, nagy kesztyűs kéz, benne a lombik
    ax, ay = bx + 15.5, by + 0.5 + bob * 0.5
    arm = c.capsule(bx + 2.5, by - 6.5, bx + 8.5, by + 1.0, 2.6, 2.2) | c.capsule(bx + 8.5, by + 1.0, ax, ay, 2.2, 2.0)
    c.tube(arm, bx + 2.5, by - 6.5, ax, ay + 1.5, 2.6, COAT)
    c.fill(c.edge_of(arm, ((0, 1), (-1, 0))) & coat, COAT[0])                    # a kar elválik a törzstől
    # lombik
    fx, fy = ax + 4.6, ay + 1.7
    slosh = math.sin(phase * 2) * 1.2
    fl_m = c.poly([(fx - 1.5, fy - 12.5), (fx + 1.5, fy - 12.5), (fx + 1.5, fy - 7.5), (fx + 5.6, fy + 0.6),
                   (fx - 5.6, fy + 0.6), (fx - 1.5, fy - 7.5)])
    c.fill(fl_m, GLASS)
    liq = fl_m & (c.Y > fy - 4.8 + (c.X - fx) * 0.18 * slosh)
    c.fill(liq, GOO[2])
    c.fill(liq & (c.Y < fy - 3.6 + (c.X - fx) * 0.18 * slosh), GOO[3])
    c.fill(c.rect(fx - 2.2, fy - 13.6, fx + 2.2, fy - 12.5), GLASS)
    c.px(int(fx - 2), int(fy - 2), (255, 255, 255, 255))
    glove = c.ellipse(ax + 0.6, ay + 0.9, 3.6, 3.3)
    c.ball(glove, ax + 0.2, ay + 0.2, 3.8, 3.5, GLOVE)

    c.outline()
    # a lombik fölött buborékok szállnak
    k = int(phase / (2 * math.pi) * 6 + 0.5) % 6
    for (dx, dy, on) in ((-1, -16 - (k % 3) * 2, True), (1.5, -18 - ((k + 1) % 3) * 2, k % 2 == 0), (0, -22 - (k % 2) * 2, k % 3 == 0)):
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
