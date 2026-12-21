"""A cica: Cini, világos vörös cirmos (a gazdi fotója alapján).

Csak az orra alatti pofi rész fehér, a mancsai nagyon enyhén fehéresek,
és a farka végén az utolsó pár csík fehér. A hasa és a mellkasa nem fehér,
csak világosabb vörös. Jobbra néz; a játék tükrözi balra.
"""
import math
from px import Canvas, Ramp, rgb, sheet

W, H = 48, 40
GROUND = 38            # a talpak alja ebben a sorban van (0-tól számolva: 37 az utolsó talpsor)

# halványabb, barackos vörös, mint a fotón
ORANGE = Ramp(['#ad5424', '#d77a36', '#f09d58', '#fcc489'], '#58291a')
ORANGE_FAR = Ramp(['#8a4220', '#b0592a', '#c96d38', '#dc8a52'], '#4a2316')
STRIPE = rgb('#b95b24')
STRIPE_FAR = rgb('#9c4d24')
# világos vörös has és mellkas (nem fehér)
CREAM = Ramp(['#d08a5c', '#e9a978', '#f6c79a', '#ffdcb4'], '#5e3220')
WHITE = Ramp(['#b3a096', '#dccdc0', '#f7efe6', '#ffffff'], '#6a5346')
# nagyon enyhén fehéres mancs
PAW = Ramp(['#c7845c', '#e6ad84', '#f8d2b0', '#ffe9d4'], '#5e3220')
PAW_FAR = Ramp(['#9a5d3c', '#b97c58', '#d29c78', '#e2b591'], '#4f2a1b')
PINK = rgb('#f29aa8')
PINK_D = rgb('#c9657c')
EYE = rgb('#2b1b1f')
EYE_G = rgb('#4f8f3a')
WHISKER = rgb('#fff8ee')


def leg(c, hip, paw, far=False, r=2.3):
    ramp = ORANGE_FAR if far else ORANGE
    wr = PAW_FAR if far else PAW
    hx, hy = hip
    px_, py_ = paw
    m = c.capsule(hx, hy, px_, py_ - 1.5, r, r - 0.3)
    c.tube(m, hx, hy, px_, py_ - 1.2, r, ramp)
    # cirmos csík a lábon
    mx, my = hx + (px_ - hx) * 0.55, hy + (py_ - hy) * 0.55
    c.fill(c.ellipse(mx, my, 2.6, 0.7, math.atan2(px_ - hx, py_ - hy) * -1) & m, STRIPE_FAR if far else STRIPE)
    # csak a mancs világos (nincs fehér zokni)
    pawm = c.ellipse(px_ + 0.6, py_ - 1.0, 2.9, 1.6)
    c.ball(pawm, px_ + 0.6, py_ - 1.0, 2.9, 1.6, wr, thr=(0.25, 0.45, 0.9))


def frame(phase=0.0, mode='walk', eyes='open'):
    c = Canvas(W, H)
    g = GROUND
    walk = mode == 'walk'
    bob = -1 if (walk and math.sin(2 * phase + 0.6) > 0.35) else 0
    tilt = 0.0
    hy_off = 0       # fej függőleges eltolása
    if mode == 'rise':
        tilt = -0.30
        bob = -3
        hy_off = -2
    elif mode == 'fall':
        tilt = 0.22
        bob = -3
        hy_off = 1
    by = 27.0 + bob
    bx = 21.0

    def swing(ph, amp=3.6):
        dx = amp * math.cos(ph)
        lift = max(0.0, -math.sin(ph)) * 2.6
        return dx, lift

    # --- farok ---
    sway = math.sin(phase) * 1.6 if walk else 0.0
    if mode == 'rise':
        tail = [(11, by - 1), (7, by + 2), (4, by + 6), (3, by + 10)]
    elif mode == 'fall':
        tail = [(11, by - 2), (8, by - 7), (7, by - 13), (9 , by - 18)]
    else:
        tail = [(11, by - 2), (7.5, by - 4), (5.2 + sway * 0.3, by - 9), (5.0 + sway * 0.8, by - 14), (6.5 + sway * 1.3, by - 18.5)]
    tm = c.curve(tail, 2.3, 1.9)
    for i in range(len(tail) - 1):
        seg = c.capsule(tail[i][0], tail[i][1], tail[i + 1][0], tail[i + 1][1], 2.4)
        c.tube(seg & tm, tail[i][0], tail[i][1], tail[i + 1][0], tail[i + 1][1], 2.3, ORANGE)
    # cirmos gyűrűk a farkon; az utolsó pár csík fehér
    n = len(tail) - 1
    last = n * 2 - 1
    for k in range(1, n * 2):
        t = k / (n * 2.0) * n
        i = min(int(t), n - 1)
        f = t - i
        x = tail[i][0] + (tail[i + 1][0] - tail[i][0]) * f
        y = tail[i][1] + (tail[i + 1][1] - tail[i][1]) * f
        ring = c.ellipse(x, y, 2.6, 0.75) if abs(tail[i + 1][1] - tail[i][1]) > abs(tail[i + 1][0] - tail[i][0]) else c.ellipse(x, y, 0.75, 2.6)
        if k >= last - 1:
            # a farok vége felé: fehér csíkok a vörösön
            c.fill(ring & tm, WHITE[2] if k % 2 == 0 else STRIPE)
        elif k % 2 == 1:
            c.fill(ring & tm, STRIPE)
    # a farok hegye világos vörös, egy fehér csíkkal előtte
    tx, ty = tail[-1]
    tip = c.ellipse(tx, ty, 3.0, 3.0) & tm
    c.ball(tip, tx, ty, 2.6, 2.6, CREAM)
    px0, py0 = tail[-2]
    bx_, by_ = tx + (px0 - tx) * 0.28, ty + (py0 - ty) * 0.28
    vertical = abs(py0 - ty) > abs(px0 - tx)
    band = (c.ellipse(bx_, by_, 2.6, 0.75) if vertical else c.ellipse(bx_, by_, 0.75, 2.6)) & tm
    c.fill(band, WHITE[3])

    # --- túloldali lábak ---
    if walk:
        dx, lf = swing(phase + math.pi)
        leg(c, (bx + 8.5, by + 2.5), (bx + 9.0 + dx, g - lf), far=True)
        dx, lf = swing(phase + 0.25)
        leg(c, (bx - 5.5, by + 2.5), (bx - 5.5 + dx, g - lf), far=True)
    elif mode == 'rise':
        leg(c, (bx + 9, by + 1), (bx + 14.5, by + 4.5), far=True)
        leg(c, (bx - 6, by + 3.5), (bx - 9.5, by + 10.5), far=True)
    else:
        leg(c, (bx + 8.5, by + 2.5), (bx + 12.5, by + 10.5), far=True)
        leg(c, (bx - 5.5, by + 2.5), (bx - 8.0, by + 10.0), far=True)

    # --- test ---
    body = c.ellipse(bx, by, 12.2, 7.4, tilt)
    c.ball(body, bx, by, 12.2, 7.4, ORANGE, ang=tilt)
    # cirmos csíkok a háton
    for sx, ln in ((-7.5, 4.5), (-3.0, 5.5), (1.5, 5.0), (6.0, 4.0)):
        ca, sa = math.cos(tilt), math.sin(tilt)
        x0 = bx + sx * ca + 7.6 * sa
        y0 = by + sx * sa - 7.6 * ca
        stripe = c.capsule(x0, y0, x0 - 1.2, y0 + ln, 0.8, 0.5) & body
        c.fill(stripe, STRIPE)
    # világos vörös has
    belly = c.ellipse(bx + 2 , by + 6.3, 9.0, 3.0, tilt) & body
    c.ball(belly, bx + 2, by + 4.5, 9.0, 4.2, CREAM, thr=(0.22, 0.40, 0.95))
    # comb (hátsó láb felső része)
    hx, hy = bx - 6.5, by + 1.6
    haunch = c.ellipse(hx, hy, 5.2, 5.4) & (body | c.ellipse(hx, hy + 2, 4.5, 4.5))
    c.ball(haunch, hx, hy, 5.2, 5.4, ORANGE, thr=(0.34, 0.56, 0.9))
    c.fill(c.capsule(hx - 1.5, hy - 4.2, hx - 3.0, hy - 1.0, 0.7, 0.5) & haunch, STRIPE)
    c.fill(c.capsule(hx + 1.5, hy - 4.4, hx + 0.5, hy - 1.4, 0.7, 0.5) & haunch, STRIPE)

    # --- innenső lábak ---
    if walk:
        dx, lf = swing(phase + math.pi + 0.25)
        leg(c, (bx - 7.0, by + 4.0), (bx - 7.0 + dx, g - lf))
        dx, lf = swing(phase)
        leg(c, (bx + 6.5, by + 3.5), (bx + 7.0 + dx, g - lf))
    elif mode == 'rise':
        leg(c, (bx - 7.5, by + 4.5), (bx - 12.0, by + 11.5))
        leg(c, (bx + 7, by + 2), (bx + 13.0, by + 6.5))
    else:
        leg(c, (bx - 7.0, by + 4.0), (bx - 10.5, by + 11.5))
        leg(c, (bx + 6.5, by + 3.5), (bx + 10.0, by + 11.5))

    # világos vörös mellkas, halvány csíkokkal
    cx_, cy_ = bx + 9.5, by + 1.5 + (tilt * 8)
    chest = c.ellipse(cx_, cy_, 4.2, 5.2) & (body | c.ellipse(cx_, cy_, 3, 4))
    c.ball(chest, cx_, cy_ - 0.5, 4.6, 5.6, CREAM)
    for dy in (-1.5, 1.5):
        c.fill(c.capsule(cx_ - 2.2, cy_ + dy, cx_ + 1.0, cy_ + dy + 0.8, 0.5) & chest, ORANGE[2])

    # --- fej ---
    hx, hy = 33.5, 16.0 + bob * 0.5 + hy_off + (0 if walk else bob * 0.4)
    hy = round(hy * 2) / 2
    # fülek (a fej mögé)
    for (ax, ay), (bx_, by_), (tx_, ty_), inner in (
        ((25.5, 12.5), (31.5, 8.5), (26.2, 3.6), True),
        ((35.5, 8.0), (42.0, 12.5), (41.0, 3.2), False),
    ):
        dy = hy - 16.0
        ear = c.poly([(ax, ay + dy), (bx_, by_ + dy), (tx_, ty_ + dy)])
        ear |= c.capsule(tx_, ty_ + dy + 0.6, (ax + bx_) / 2, (ay + by_) / 2 + dy, 0.8, 3.2)
        c.ball(ear, (ax + bx_) / 2, (ay + by_) / 2 + dy, 5.5, 7.5, ORANGE, thr=(0.38, 0.60, 0.93))
        ix, iy = (ax + bx_) / 2 + (0.5 if inner else -0.2), (ay + by_) / 2 + dy
        inn = c.capsule(tx_ + (0.6 if inner else -0.5), ty_ + dy + 3.2, ix, iy, 0.6, 2.0)
        c.fill(inn & ear, PINK)
        c.fill(c.edge_of(inn & ear, dirs=((-1, 0),)), PINK_D)
    head = c.ellipse(hx, hy, 9.6, 8.3)
    c.ball(head, hx, hy, 9.6, 8.3, ORANGE, thr=(0.30, 0.50, 0.90))
    # homlokcsíkok
    for sx in (-3.5, 0.0, 3.5):
        st = c.capsule(hx + sx + 1.0, hy - 8.2, hx + sx + 1.0 + sx * 0.1, hy - 5.3, 0.75, 0.5) & head
        c.fill(st, STRIPE)
    # pofacsíkok
    c.fill(c.capsule(hx - 9.6, hy + 0.5, hx - 7.0, hy + 0.8, 0.6) & head, STRIPE)
    c.fill(c.capsule(hx - 9.2, hy + 2.6, hx - 7.2, hy + 2.6, 0.6) & head, STRIPE)
    c.fill(c.capsule(hx + 9.6, hy + 0.5, hx + 8.2, hy + 0.8, 0.6) & head, STRIPE)
    # világosabb bajuszpárna; az orr alatti pofi rész fehér, és mindkét
    # orcán teljesen kiér (a két bajuszpárna + az áll)
    pad = c.ellipse(hx + 1.2, hy + 3.4, 7.8, 4.0) & head
    c.ball(pad, hx + 1.2, hy + 2.5, 8.4, 5.4, CREAM, thr=(0.24, 0.42, 0.80))
    face = (c.ellipse(hx - 2.6, hy + 4.4, 4.6, 2.7) | c.ellipse(hx + 4.8, hy + 4.4, 4.6, 2.7)
            | c.ellipse(hx + 1.0, hy + 5.8, 4.0, 2.4)) & head & (c.Y > hy + 2.9)
    c.ball(face, hx + 1.0, hy + 4.0, 8.4, 4.4, WHITE, thr=(0.18, 0.36, 0.78))

    # szemek
    ex1, ex2, ey = int(hx - 3.5), int(hx + 4.5), int(hy - 1)
    for ex in (ex1, ex2):
        if eyes == 'open':
            for yy in range(-1, 3):
                for xx in range(-1, 3):
                    if xx in (-1, 2) and yy in (-1, 2):
                        continue
                    c.px(ex + xx, ey + yy, EYE)
            c.px(ex, ey, (255, 255, 255, 255))
            c.px(ex + 1, ey + 2, EYE_G); c.px(ex + 2, ey + 1, EYE_G)
        elif eyes == 'wide':
            for yy in range(-2, 3):
                for xx in range(-1, 3):
                    if (xx in (-1, 2)) and yy in (-2, 2):
                        continue
                    c.px(ex + xx, ey + yy, EYE)
            c.px(ex, ey - 1, (255, 255, 255, 255)); c.px(ex - 1 + 1, ey, (255, 255, 255, 255))
            c.px(ex + 1, ey + 2, EYE_G); c.px(ex + 2, ey + 1, EYE_G)
        else:  # csukott / álmos
            c.pxs([(ex - 1, ey), (ex, ey + 1), (ex + 1, ey + 1), (ex + 2, ey)], EYE)
    # orr, száj
    nx, ny = int(hx + 1), int(hy + 3)
    c.pxs([(nx - 1, ny), (nx, ny), (nx + 1, ny)], PINK)
    c.px(nx, ny + 1, PINK_D)
    mouth = rgb('#7a5a50')
    c.pxs([(nx - 2, ny + 2), (nx - 1, ny + 3), (nx, ny + 2), (nx + 1, ny + 3), (nx + 2, ny + 2)], mouth)
    # pirospozsgás pofi
    c.px(ex1 - 2, ey + 3, rgb('#f7c1b6')); c.px(ex1 - 1, ey + 3, rgb('#f7c1b6'))
    c.px(ex2 + 2, ey + 3, rgb('#f7c1b6')); c.px(ex2 + 3, ey + 3, rgb('#f7c1b6'))

    c.outline()
    # bajusz (körvonal után, hogy vékony maradjon)
    wy = int(hy + 3)
    c.pxs([(int(hx + 9), wy), (int(hx + 10), wy), (int(hx + 11), wy - 1), (int(hx + 12), wy - 1)], WHISKER)
    c.pxs([(int(hx + 9), wy + 2), (int(hx + 10), wy + 2), (int(hx + 11), wy + 3), (int(hx + 12), wy + 3)], WHISKER)
    return c


def frames():
    out = []
    for eyes in ('open', 'closed'):
        for i in range(6):
            out.append(frame(i / 6.0 * 2 * math.pi, 'walk', eyes))
        out.append(frame(0, 'rise', eyes))
        out.append(frame(0, 'fall', 'wide' if eyes == 'open' else 'closed'))
    return out


if __name__ == '__main__':
    import sys
    from px import preview
    fr = frames()
    s = sheet(fr, cols=8)
    s.save(sys.argv[1] if len(sys.argv) > 1 else '/tmp/cat.png')
    preview(sheet(fr[:8], cols=4), 8).save('/tmp/cat_preview.png')
