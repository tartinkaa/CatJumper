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
