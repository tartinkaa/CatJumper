"""Kutya (ellenség), egér és jutifali."""
import math
from px import Canvas, Ramp, rgb, sheet

BROWN = Ramp(['#5b3519', '#86542a', '#b07840', '#d29f66'], '#2f1c0d')
BROWN_FAR = Ramp(['#43260f', '#5b3519', '#7c4c25', '#98633a'], '#2a180b')
PATCH = Ramp(['#3d2412', '#5b3519', '#74461f', '#8a5a30'], '#2f1c0d')
CREAM = Ramp(['#a88a68', '#d4b88f', '#f0dcb8', '#fff3da'], '#5e4630')
RED = Ramp(['#8e1f2a', '#c8323c', '#e8545a', '#ff8a86'], '#4d1018')
GOLD = rgb('#ffd34d')
DARK = rgb('#231518')
WHITE = (255, 255, 255, 255)

GREY = Ramp(['#5f6270', '#868a99', '#adb1bf', '#d3d6e0'], '#2f3040')
MPINK = Ramp(['#b85f78', '#e0879b', '#f5aebb', '#ffd3da'], '#6e3145')

BISCUIT = Ramp(['#8c4f1c', '#bf7a2c', '#e3a443', '#f8d277'], '#4f2a0d')


def dog_leg(c, hip, paw, far=False, r=2.5):
    ramp = BROWN_FAR if far else BROWN
    hx, hy = hip
    px_, py_ = paw
    m = c.capsule(hx, hy, px_, py_ - 1.5, r, r - 0.2)
    c.tube(m, hx, hy, px_, py_ - 1.2, r, ramp)
    pawm = c.ellipse(px_ + 0.8, py_ - 1.1, 3.1, 1.7)
    c.ball(pawm, px_ + 0.8, py_ - 1.1, 3.1, 1.7, ramp, thr=(0.25, 0.45, 0.9))


def dog_frame(phase):
    W, H, g = 50, 38, 36
    c = Canvas(W, H)
    bob = -1 if math.sin(2 * phase + 0.6) > 0.35 else 0
    bx, by = 21.0, 23.0 + bob

    def swing(ph, amp=3.4):
        return amp * math.cos(ph), max(0.0, -math.sin(ph)) * 2.4

    # farok (csóvál)
    sw = math.sin(phase * 2) * 1.5
    tail = [(9.5, by - 3), (6.5, by - 7), (5.5 + sw, by - 11.5)]
    tm = c.curve(tail, 1.9, 1.2)
    c.tube(tm, tail[0][0], tail[0][1], tail[2][0], tail[2][1], 2.0, BROWN)
    # túloldali lábak
    dx, lf = swing(phase + math.pi)
    dog_leg(c, (bx + 8.5, by + 4), (bx + 8.5 + dx, g - lf), far=True)
    dx, lf = swing(phase + 0.25)
    dog_leg(c, (bx - 7.5, by + 4), (bx - 7.5 + dx, g - lf), far=True)
    # test
    body = c.ellipse(bx, by, 13.0, 7.6) | c.ellipse(bx + 8, by - 1.5, 7, 7)
    c.ball(body, bx + 1, by - 0.5, 14.0, 8.2, BROWN)
    patch = (c.ellipse(bx - 4.5, by - 4.5, 5.5, 4.0) | c.ellipse(bx - 9, by + 1, 3, 3.4)) & body
    c.ball(patch, bx - 5, by - 3, 7, 6, PATCH)
    belly = c.ellipse(bx + 1, by + 6.8, 9.5, 2.8) & body
    c.ball(belly, bx + 1, by + 5.5, 9.5, 4.0, CREAM, thr=(0.2, 0.4, 0.95))
    # innenső lábak
    dx, lf = swing(phase + math.pi + 0.25)
    dog_leg(c, (bx - 8.5, by + 4.5), (bx - 8.5 + dx, g - lf))
    dx, lf = swing(phase)
    dog_leg(c, (bx + 7.0, by + 4.5), (bx + 7.0 + dx, g - lf))
    # nyakörv
    col = c.capsule(bx + 9.5, by - 7.5, bx + 13.0, by + 2.5, 1.5) & (body | c.ellipse(bx + 11, by - 2, 5, 6))
    c.tube(col, bx + 9.5, by - 7.5, bx + 13.0, by + 2.5, 1.6, RED)
    # fej
    hx, hy = 35.5, 13.5 + bob * 0.5
    hy = round(hy * 2) / 2
    head = c.ellipse(hx, hy, 8.2, 7.6)
    c.ball(head, hx, hy, 8.2, 7.6, BROWN)
    # sötét szemfolt
    eye_patch = c.ellipse(hx + 2.5, hy - 2.0, 3.6, 3.6) & head
    c.ball(eye_patch, hx + 2.5, hy - 2.0, 4.2, 4.2, PATCH)
    # pofa
    sn = c.ellipse(hx + 7.0, hy + 2.8, 5.8, 4.2)
    c.ball(sn, hx + 7.0, hy + 2.8, 5.8, 4.2, CREAM)
    # orr
    nose = c.ellipse(hx + 11.6, hy + 0.8, 1.9, 1.6)
    c.fill(nose, DARK)
    c.px(int(hx + 11), int(hy), rgb('#6b5a60'))
    # száj + agyar
    my = int(hy + 5)
    c.pxs([(int(hx + 5), my), (int(hx + 6), my), (int(hx + 7), my), (int(hx + 8), my), (int(hx + 9), my - 1), (int(hx + 4), my - 1)], rgb('#5e4630'))
    c.px(int(hx + 6), my + 1, WHITE); c.px(int(hx + 8), my + 1, WHITE)
    # szem + mérges szemöldök
    ex, ey = int(hx + 2), int(hy - 2)
    c.pxs([(ex, ey), (ex + 1, ey), (ex, ey + 1), (ex + 1, ey + 1)], WHITE)
    c.px(ex + 1, ey + 1, DARK); c.px(ex + 1, ey, DARK)
    c.pxs([(ex - 2, ey - 3), (ex - 1, ey - 2), (ex, ey - 2), (ex + 1, ey - 1), (ex + 2, ey - 1)], DARK)
    # lógó fül
    ear = c.ellipse(hx - 4.2, hy + 0.5, 3.4, 6.4, 0.25)
    c.ball(ear, hx - 4.2, hy + 0.5, 3.4, 6.4, PATCH, ang=0.25)
    # biléta
    c.px(int(bx + 13), int(by + 3), GOLD); c.px(int(bx + 13), int(by + 4), GOLD); c.px(int(bx + 14), int(by + 4), rgb('#c79a1e'))
    c.outline()
    return c


def dog_frames():
    return [dog_frame(i / 6.0 * 2 * math.pi) for i in range(6)]


METAL = Ramp(['#2a2d38', '#454a5a', '#6a7082', '#9aa1b3'], '#15171f')
METAL_TOP = Ramp(['#5b6172', '#8088a0', '#aab2c8', '#d5dbea'], '#15171f')


def vacuum_frame(i):
    """Robotporszívó oldalnézetben: lapos korong, villogó lámpa, forgó kefe."""
    W, H, g = 44, 18, 17
    c = Canvas(W, H)
    # test: lapos, lekerekített korong
    body = c.ellipse(22, g - 5.5, 19.5, 6.0) & c.rect(0, 0, W, g - 1)
    c.ball(body, 22, g - 7, 21, 8, METAL)
    top = c.ellipse(22, g - 8.5, 17.5, 3.6)
    c.ball(top, 22, g - 8.5, 17.5, 3.6, METAL_TOP, thr=(0.25, 0.45, 0.8))
    # felső fedél gyűrűje és gombja
    c.fill(c.ellipse(22, g - 9.0, 7.5, 1.9), METAL_TOP[1])
    c.fill(c.ellipse(22, g - 9.3, 5.5, 1.3), METAL_TOP[3])
    led = rgb('#7dff6a') if i % 2 == 0 else rgb('#2f8a2a')
    c.px(21, g - 10, led); c.px(22, g - 10, led)
    # lökhárító elöl (jobbra néz), piros szenzorcsík
    bump = c.ellipse(34.5, g - 5.0, 7.5, 4.6) & body & (c.X > 33)
    c.fill(bump, METAL[0])
    c.pxs([(38, g - 7), (39, g - 6), (40, g - 5)], rgb('#ff5a5f') if i % 2 == 0 else rgb('#a8323c'))
    # mérges "szemek" a kijelzőn
    c.pxs([(29, g - 7), (30, g - 6), (33, g - 6), (34, g - 7)], rgb('#ffcf4d'))
    # kerekek
    for wx in (11, 30):
        c.fill(c.rect(wx, g - 2, wx + 5, g), rgb('#101116'))
        c.px(wx + 1 + (i % 2) * 2, g - 1, rgb('#5b6172'))
    c.outline()
    # forgó oldalkefe elöl
    bx, by = 40, g - 1
    spokes = [[(1, 0), (2, 0), (3, -1)], [(1, -1), (2, -2), (0, -1)], [(-1, 0), (1, 0), (2, 1)], [(1, 0), (2, -1), (3, 0)]][i % 4]
    for (dx, dy) in spokes:
        c.px(bx + dx, min(H - 1, by + dy), rgb('#ffd34d'))
    # porfelhő hátul
    if i % 2 == 0:
        c.px(1, g - 2, (220, 210, 200, 180)); c.px(3, g - 4, (220, 210, 200, 120))
    else:
        c.px(2, g - 3, (220, 210, 200, 180)); c.px(0, g - 5, (220, 210, 200, 100))
    return c


def vacuum_frames():
    return [vacuum_frame(i) for i in range(4)]


def mouse_frame(i):
    W, H, g = 24, 16, 15
    c = Canvas(W, H)
    up = i % 2
    # farok
    tail = [(8, g - 3), (5, g - 2 - up), (2.5, g - 4 + up), (1.2, g - 6)]
    tm = c.curve(tail, 0.75, 0.6)
    c.fill(tm, MPINK[1])
    # test
    body = c.ellipse(11.5, g - 4.2 - up * 0.5, 6.2, 4.2) | c.ellipse(17.0, g - 3.6 - up * 0.5, 4.2, 3.2)
    c.ball(body, 12.5, g - 4.4, 8.5, 4.8, GREY)
    belly = c.ellipse(12, g - 1.4 - up * 0.5, 5, 1.6) & body
    c.fill(belly, GREY[3])
    # fülek
    e2 = c.ellipse(13.2, g - 8.6 - up * 0.5, 2.4, 2.4)
    c.ball(e2, 13.2, g - 8.6, 2.4, 2.4, GREY)
    e1 = c.ellipse(15.6, g - 8.2 - up * 0.5, 2.7, 2.7)
    c.ball(e1, 15.6, g - 8.2, 2.7, 2.7, GREY)
    c.fill(c.ellipse(15.8, g - 8.0 - up * 0.5, 1.5, 1.5), MPINK[2])
    # szem, orr
    c.px(18, int(g - 5 - up * 0.5), DARK)
    c.px(21, int(g - 4 - up * 0.5), MPINK[1])
    # lábak
    for lx, ph in ((9, 0), (15, 1)):
        dx = 1 if (i + ph) % 2 == 0 else -1
        c.px(lx + dx, g - 1, MPINK[1]); c.px(lx + dx + 1, g - 1, MPINK[1])
    c.outline()
    # bajusz
    c.px(22, int(g - 5 - up * 0.5), (255, 255, 255, 200))
    c.px(23, int(g - 6 - up * 0.5), (255, 255, 255, 200))
    return c


def mouse_frames():
    return [mouse_frame(i) for i in range(2)]


def treat_frame(i):
    """Hal alakú jutifali-keksz, csillanással."""
    W, H = 22, 16
    c = Canvas(W, H)
    cx, cy = 12.0, 8.0
    tail = c.poly([(6.5, cy), (1.5, cy - 4.5), (1.5, cy + 4.5)])
    c.ball(tail, 4, cy, 5, 6, BISCUIT, thr=(0.3, 0.5, 0.9))
    body = c.ellipse(cx, cy, 7.2, 4.6)
    c.ball(body, cx, cy, 7.2, 4.6, BISCUIT)
    # kopoltyú-ív, pikkelyek, szem
    c.pxs([(14, 5), (13, 6), (13, 7), (13, 8), (13, 9), (14, 10)], BISCUIT[0])
    c.pxs([(9, 6), (10, 8), (8, 9), (11, 10), (7, 7)], BISCUIT[1])
    c.px(16, 7, rgb('#3a2010'))
    c.px(3, cy - 1, BISCUIT[0]); c.px(3, cy + 1, BISCUIT[0])
    c.outline()
    # csillanás
    sp = [(18, 2), (17, 2), (19, 2), (18, 1), (18, 3)] if i == 0 else [(18, 2)]
    if i == 2:
        sp = [(4, 12), (3, 12), (5, 12), (4, 11), (4, 13)]
    if i == 3:
        sp = [(4, 12)]
    c.pxs(sp, (255, 255, 255, 255))
    return c


def treat_frames():
    return [treat_frame(i) for i in range(4)]


if __name__ == '__main__':
    from px import preview
    from PIL import Image
    d = sheet(dog_frames(), cols=3)
    m = sheet(mouse_frames() + treat_frames(), cols=6)
    out = Image.new('RGBA', (max(d.width, m.width), d.height + m.height + 2), (0, 0, 0, 0))
    out.paste(d, (0, 0)); out.paste(m, (0, d.height + 2))
    preview(out, 8).save('/tmp/critters_preview.png')


# ---------------------------------------------------------------- tolvaj cica
THIEF_FUR = Ramp(['#3c3f4c', '#5a5e6e', '#7d8294', '#a4a9ba'], '#1b1c24')
THIEF_FUR_FAR = Ramp(['#2c2e39', '#3c3f4c', '#555a6a', '#6f7486'], '#16171e')
THIEF_STRIPE = rgb('#2c2e39')
SHIRT_W = Ramp(['#9aa0ac', '#cfd3db', '#eef0f4', '#ffffff'], '#2a2b33')
SHIRT_B = Ramp(['#111218', '#1c1d26', '#2a2c38', '#3b3e4e'], '#0b0b10')
MASK = Ramp(['#0e0e14', '#16161f', '#22222e', '#34344a'], '#07070a')
FRAME_GOLD = Ramp(['#8a5a14', '#c08a24', '#e8b83c', '#ffe27a'], '#4a2e08')
CANVAS_SKY = rgb('#5f8fd0')
CANVAS_HILL = rgb('#4f9a4a')
CANVAS_SUN = rgb('#ffd34d')
CAT_PINK = rgb('#f29aa8')
CAT_EYE = rgb('#ffe066')


def thief_frame(phase):
    """Maszkos tolvaj cica: két lábon lopakodik, csíkos pólóban, hóna alatt egy bekeretezett festmény."""
    W, H, g = 46, 50, 48
    c = Canvas(W, H)
    bob = -1 if math.sin(2 * phase + 0.6) > 0.3 else 0
    bx, by = 21.0, 31.0 + bob          # a törzs közepe

    # farok: hátul, lopakodó ívben felfelé
    sw = math.sin(phase) * 1.2
    tail = [(13.0, by + 6), (8.0, by + 4), (5.0 + sw * 0.4, by - 1), (5.0 + sw, by - 7), (7.5 + sw * 1.4, by - 11)]
    tm = c.curve(tail, 2.2, 1.7)
    c.tube(tm, tail[0][0], tail[0][1], tail[-1][0], tail[-1][1], 2.1, THIEF_FUR)
    for k in (1, 3):
        x, y = tail[k]
        c.fill(c.ellipse(x, y, 2.4, 0.8) & tm, THIEF_STRIPE)

    # lábak: hosszú lopakodó lépések, a túloldali sötétebb
    def step(ph):
        return 5.2 * math.cos(ph), max(0.0, -math.sin(ph)) * 3.4

    def hind(hip, paw, far):
        ramp = THIEF_FUR_FAR if far else THIEF_FUR
        hx, hy = hip
        px_, py_ = paw
        kx, ky = (hx + px_) / 2 + 2.0, (hy + py_) / 2
        m = c.capsule(hx, hy, kx, ky, 2.9, 2.4) | c.capsule(kx, ky, px_, py_ - 1.5, 2.4, 2.0)
        c.tube(m, hx, hy, px_, py_ - 1.2, 2.6, ramp)
        pm = c.ellipse(px_ + 1.2, py_ - 1.1, 3.4, 1.7)
        c.ball(pm, px_ + 1.2, py_ - 1.1, 3.4, 1.7, ramp, thr=(0.25, 0.45, 0.9))

    dx, lf = step(phase + math.pi)
    hind((bx - 2.5, by + 8), (bx - 2.5 + dx, g - lf), True)

    # túloldali kar: a festmény hátsó szélét fogja
    c.tube(c.capsule(bx + 2, by - 4, bx + 9, by + 2, 2.0, 1.8), bx + 2, by - 4, bx + 9, by + 2, 2.0, THIEF_FUR_FAR)

    # törzs: csíkos póló
    torso = c.ellipse(bx, by, 7.6, 9.8, -0.18)
    c.ball(torso, bx, by, 7.6, 9.8, SHIRT_W, ang=-0.18)
    for sy in (-6.0, -2.0, 2.0, 6.0):
        band = c.ellipse(bx, by + sy, 9.0, 1.1, -0.05) & torso
        c.ball(band, bx, by, 7.6, 9.8, SHIRT_B, ang=-0.18)
    hip = c.ellipse(bx - 0.5, by + 7.5, 6.5, 3.6) & ~torso
    c.ball(hip, bx - 0.5, by + 7.5, 6.5, 3.6, THIEF_FUR)

    dx, lf = step(phase)
    hind((bx + 1.5, by + 8), (bx + 2.0 + dx, g - lf), False)

    # fej
    hx, hy = 25.5, 14.5 + bob * 0.5
    hy = round(hy * 2) / 2
    dy = hy - 14.5
    for (ax, ay), (bx_, by_), (tx_, ty_) in (((18.0, 12.0), (23.5, 7.5), (18.5, 2.5)), ((27.0, 7.0), (33.0, 11.0), (32.5, 2.0))):
        ear = c.poly([(ax, ay + dy), (bx_, by_ + dy), (tx_, ty_ + dy)])
        c.ball(ear, (ax + bx_) / 2, (ay + by_) / 2 + dy, 5.0, 7.0, THIEF_FUR, thr=(0.38, 0.6, 0.93))
        inn = c.poly([(ax + 1.8, ay + dy - 0.6), (bx_ - 1.8, by_ + dy - 0.6), (tx_ + (0.7 if tx_ < 25 else -0.7), ty_ + dy + 2.5)])
        c.fill(inn & ear, CAT_PINK)
    head = c.ellipse(hx, hy, 8.6, 7.6)
    c.ball(head, hx, hy, 8.6, 7.6, THIEF_FUR)
    for sx in (-2.5, 0.5, 3.5):
        c.fill(c.capsule(hx + sx, hy - 7.4, hx + sx + 0.3, hy - 5.0, 0.7, 0.45) & head, THIEF_STRIPE)
    # világos pofa
    muzzle = c.ellipse(hx + 3.5, hy + 4.0, 5.2, 3.2) & head
    c.ball(muzzle, hx + 3.5, hy + 3.0, 6.0, 4.5, SHIRT_W, thr=(0.22, 0.42, 0.85))
    # fekete betörőmaszk a szemek körül, hátul lobogó szalaggal
    mask = c.capsule(hx - 6.5, hy - 1.5, hx + 7.5, hy - 1.5, 2.6) & head
    c.ball(mask, hx + 1, hy - 1.5, 9.0, 3.2, MASK, thr=(0.35, 0.6, 0.95))
    flap = math.sin(phase * 2) * 1.0
    knot = c.capsule(hx - 8.5, hy - 1.5, hx - 12.5, hy - 3.0 + flap, 1.1, 0.8) | c.capsule(hx - 8.5, hy - 1.0, hx - 12.0, hy + 1.5 + flap, 1.0, 0.7)
    c.fill(knot & ~head, MASK[1])
    # ravasz, félig lehunyt szemek a maszk lyukaiban
    for ex in (int(hx - 3), int(hx + 3)):
        ey = int(hy - 2)
        c.pxs([(ex, ey), (ex + 1, ey), (ex + 2, ey), (ex, ey + 1), (ex + 1, ey + 1), (ex + 2, ey + 1)], CAT_EYE)
        c.px(ex + 2, ey, rgb('#16161f')); c.px(ex + 2, ey + 1, rgb('#16161f'))
        c.pxs([(ex, ey - 1), (ex + 1, ey - 1), (ex + 2, ey - 1)], MASK[0])
    # orr és vigyor
    nx, ny = int(hx + 6), int(hy + 2)
    c.pxs([(nx, ny), (nx + 1, ny)], CAT_PINK)
    c.pxs([(nx - 3, ny + 2), (nx - 2, ny + 3), (nx - 1, ny + 3), (nx, ny + 3), (nx + 1, ny + 2)], rgb('#4a3a40'))

    # a festmény a hóna alatt, kissé megdöntve
    fx, fy = bx + 13.0, by + 1.0 + bob * 0.5
    ang = 0.12
    ca, sa = math.cos(ang), math.sin(ang)

    def rot(x, y):
        return fx + x * ca - y * sa, fy + x * sa + y * ca
    wpx, hpx = 8.5, 7.0
    outer = c.poly([rot(-wpx, -hpx), rot(wpx, -hpx), rot(wpx, hpx), rot(-wpx, hpx)])
    inner = c.poly([rot(-wpx + 2, -hpx + 2), rot(wpx - 2, -hpx + 2), rot(wpx - 2, hpx - 2), rot(-wpx + 2, hpx - 2)])
    c.ball(outer & ~inner, fx, fy, wpx + 3, hpx + 3, FRAME_GOLD, thr=(0.3, 0.5, 0.8))
    c.fill(inner, CANVAS_SKY)
    c.fill(inner & c.ellipse(fx - 2.0, fy + 6.0, 9.0, 4.5), CANVAS_HILL)
    c.fill(inner & c.ellipse(fx + 3.0, fy - 1.5, 1.7, 1.7), CANVAS_SUN)
    # innenső kar: átkarolja a keretet
    arm = c.capsule(bx + 1.5, by - 3.5, bx + 9.0, by + 5.0, 2.2, 1.9)
    c.tube(arm, bx + 1.5, by - 3.5, bx + 9.0, by + 5.0, 2.1, THIEF_FUR)
    pm = c.ellipse(bx + 10.0, by + 5.0, 2.4, 2.1)
    c.ball(pm, bx + 10.0, by + 5.0, 2.4, 2.1, THIEF_FUR, thr=(0.25, 0.45, 0.9))
    c.outline()
    # bajusz
    wy = int(hy + 3)
    c.pxs([(int(hx + 9), wy), (int(hx + 10), wy - 1), (int(hx + 11), wy - 1)], rgb('#e8e8f0'))
    c.pxs([(int(hx + 9), wy + 2), (int(hx + 10), wy + 3), (int(hx + 11), wy + 3)], rgb('#e8e8f0'))
    return c


def thief_frames():
    return [thief_frame(i / 6.0 * 2 * math.pi) for i in range(6)]
