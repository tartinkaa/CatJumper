"""Szobatémák: minden emelet más szoba, saját fallal, ablakkal, képekkel,
fali díszekkel és bútorokkal.

Egy téma képei az assets/themes/<id>/ mappába kerülnek:
  wall.png (32x32, csempézhető), baseboard.png (32x12), window.png (96x128),
  pic0..2.png, decor0..1.png (fali vagy mennyezeti dísz), furn0..1.png (padlón álló bútor),
  board0..n.png (nagy falitábla, csak ahol a zones.gd-ben van "boards").
A játék a scripts/zones.gd THEMES listája alapján tölti be őket.
"""
import math
import random
import numpy as np
from PIL import Image
from px import Canvas, Ramp, rgb, scaled
import px as pxmod
import env
from env import WOOD, FRAME, rgb_mix

GOLD = Ramp(['#7a5212', '#b07c1e', '#dba83a', '#f6d778'], '#3f2a08')
DARKWOOD = Ramp(['#2e1c12', '#4a2f1c', '#6b4528', '#8c6038'], '#1a0f08')
STEEL = Ramp(['#6f7684', '#99a1b0', '#c3cad6', '#eef2f7'], '#353a45')
WHITE = Ramp(['#b9bfc9', '#dfe3ea', '#f4f6f9', '#ffffff'], '#5b6270')
BLACK = Ramp(['#17131c', '#2a2530', '#3d3745', '#58506a'], '#0c0a10')
GINGER = Ramp(['#a8480f', '#d06a1c', '#f08c2e', '#ffb65c'], '#55250f')
CREAMFUR = Ramp(['#b3a096', '#dccdc0', '#f7efe6', '#ffffff'], '#6a5346')
GREYCAT = Ramp(['#5f6270', '#868a99', '#adb1bf', '#d3d6e0'], '#2f3040')
RED = Ramp(['#8e1f2a', '#c8323c', '#ee5a5f', '#ff9a94'], '#4d1018')
BLUE = Ramp(['#234a8a', '#3672c4', '#62a3ea', '#a9d4ff'], '#152a52')
GREEN = Ramp(['#2c5a2a', '#3f8038', '#62a84c', '#9bd46e'], '#1a3519')
PINK = Ramp(['#9a3a5e', '#c9577f', '#ea86a4', '#ffc0d0'], '#5a1c36')
MAGENTA = Ramp(['#7a1466', '#b0238f', '#e044b8', '#ff8fdc'], '#3d0a33')
PURPLE = Ramp(['#2b1c4d', '#432c78', '#6442a8', '#8f6ad8'], '#160c2e')
MINT = Ramp(['#5f9c88', '#8cc7b2', '#bfe8d8', '#e6fbf3'], '#356354')
YELLOW = Ramp(['#9a6a12', '#d49a1e', '#f6c93f', '#fff09a'], '#5a3a08')
INK = rgb('#2b1b1f')
PAPER = rgb('#f4ecd8')


# ---------------------------------------------------------------- segédek

def bevel(c, x0, y0, x1, y1, ramp, base=2):
    """Körvonalas, domború téglalap (bal-felső él világos, jobb-alsó sötét).
    A körvonal, a csillanás és az árnyék 1 valódi képpont vastag."""
    u = c.u
    hi, lo = ramp[min(3, base + 1)], ramp[max(0, base - 1)]
    c.fill(c.rect(x0, y0, x1, y1), ramp.line)
    c.fill(c.rect(x0 + u, y0 + u, x1 - u, y1 - u), ramp[base])
    c.fill(c.rect(x0 + u, y0 + u, x1 - u, y0 + 2 * u), hi)
    c.fill(c.rect(x0 + u, y0 + u, x0 + 2 * u, y1 - u), hi)
    c.fill(c.rect(x0 + u, y1 - 2 * u, x1 - u, y1 - u), lo)
    c.fill(c.rect(x1 - 2 * u, y0 + u, x1 - u, y1 - u), lo)
    if c.k > 1:
        c.dot(x0 + u, y0 + u, ramp[3])           # csillanás a sarokban
        c.dot(x0 + 2 * u, y0 + u, ramp[3])


def moulding(c, x0, y0, x1, y1, fr, thick):
    """Kerettest valódi képpontos profillal és gérbe vágott sarkokkal:
    kívül sötét él, világos perem, mélyedés, belső perem, belül árnyék.
    A bal és a felső léc kap több fényt, a jobb és az alsó kevesebbet."""
    k = c.k
    n = int(round(thick * k))
    X0, Y0, X1, Y1 = int(round(x0 * k)), int(round(y0 * k)), int(round(x1 * k)), int(round(y1 * k))
    yy, xx = np.mgrid[Y0:Y1, X0:X1]
    d_l, d_t, d_r, d_b = xx - X0, yy - Y0, X1 - 1 - xx, Y1 - 1 - yy
    d = np.minimum(np.minimum(d_l, d_t), np.minimum(d_r, d_b))
    lit = np.minimum(d_l, d_t) <= np.minimum(d_r, d_b)
    # profil kívülről befelé (tónusindexek, -1 = körvonal)
    if n <= 2:
        prof = [-1, 2][:n]
    else:
        mid = max(0, n - 5)
        prof = [-1, 3] + [2] * ((mid + 1) // 2) + [1] * (mid // 2) + [2, 1, 0][:max(0, n - 2 - mid)]
        prof = (prof + [0] * n)[:n]
    region = d < n
    for i, t in enumerate(prof):
        m = region & (d == i)
        if t < 0:
            c.a[Y0:Y1, X0:X1][m] = fr.line
            continue
        c.a[Y0:Y1, X0:X1][m & lit] = fr[min(3, t + (1 if t < 3 else 0))]
        c.a[Y0:Y1, X0:X1][m & ~lit] = fr[max(0, t - 1)]
    # gérvágás: a sarkok átlója egy árnyalattal sötétebb
    diag = region & ((d_l == d_t) | (d_r == d_b) | (d_l == d_b) | (d_r == d_t)) & (d > 0)
    c.a[Y0:Y1, X0:X1][diag] = fr[0]
    # belső árnyék a festmény felső és bal szélén
    c.fill(c.rect(x0 + thick, y0 + thick, x1 - thick, y1 - thick), fr.line)


def framed(w, h, fr, thick=3, hanger=True):
    """Képkeret. Visszaadja a vásznat és a belső festmény téglalapját (x0, y0, x1, y1)."""
    c = Canvas(w + 2, h + 4)
    ox, oy = 1, 3
    if c.k > 1:
        moulding(c, ox, oy, ox + w, oy + h, fr, thick)
    else:
        bevel(c, ox, oy, ox + w, oy + h, fr)
        c.fill(c.rect(ox + thick, oy + thick, ox + w - thick, oy + h - thick), fr.line)
    if hanger:
        mx = (w + 2) / 2
        if c.k > 1:
            wire = rgb('#6b5e4e')
            c.line(mx, 1.25, ox + w * 0.3, oy + 0.4, wire)
            c.line(mx, 1.25, ox + w * 0.7, oy + 0.4, wire)
            c.fill(c.ellipse(mx, 1.1, 0.95, 0.95), rgb('#4a3f33'))
            c.dot(mx - 0.5, 0.5, rgb('#b9ab96'))
        else:
            mx = int(mx)
            c.px(mx, 1, rgb('#5a4a3a')); c.px(mx - 1, 2, rgb('#5a4a3a')); c.px(mx + 1, 2, rgb('#5a4a3a'))
    inset = 1 if c.k == 1 else c.u
    return c, (ox + thick + inset, oy + thick + inset, ox + w - thick - inset, oy + h - thick - inset)


def canvas_texture(c, clip, seed=1, amount=0.10):
    """Olajfestmény-hatás: a festett felület apró, valódi képpontos fény-
    és árnyékpöttyei (a vászon szövete és az ecsetvonások)."""
    if c.k == 1:
        return
    rnd = np.random.default_rng(seed)
    r = rnd.random(clip.shape)
    a = c.a.astype(np.int16)
    up = clip & (r < amount * 0.5)
    dn = clip & (r > 1 - amount * 0.5)
    a[up, :3] += 14
    a[dn, :3] -= 16
    c.a[:] = np.clip(a, 0, 255).astype(np.uint8)


def ornate(c, w, h, fr):
    """Díszes aranykeret: sarokrozetták és gyöngysor a keret közepén."""
    ox, oy = 1, 3
    if c.k > 1:
        for (x, y) in ((ox + 2, oy + 2), (ox + w - 2, oy + 2), (ox + 2, oy + h - 2), (ox + w - 2, oy + h - 2)):
            c.fill(c.ellipse(x, y, 1.6, 1.6), fr[1])
            c.fill(c.ellipse(x - 0.25, y - 0.25, 1.1, 1.1), fr[3])
            c.dot(x - 0.5, y - 0.5, rgb('#fff6c8'))
            c.dot(x, y, fr[0])
        for x in np.arange(ox + 6, ox + w - 5, 2):
            c.dot(x, oy + 1.5, fr[0]); c.dot(x - 0.5, oy + 1.5, fr[3])
            c.dot(x, oy + h - 2, fr[0]); c.dot(x - 0.5, oy + h - 2, fr[2])
        for y in np.arange(oy + 6, oy + h - 5, 2):
            c.dot(ox + 1.5, y, fr[0]); c.dot(ox + 1.5, y - 0.5, fr[3])
            c.dot(ox + w - 2, y, fr[0]); c.dot(ox + w - 2, y - 0.5, fr[2])
        return
    for (x, y) in ((ox + 1, oy + 1), (ox + w - 3, oy + 1), (ox + 1, oy + h - 3), (ox + w - 3, oy + h - 3)):
        c.fill(c.rect(x, y, x + 2, y + 2), fr[3])
    for x in range(ox + 6, ox + w - 6, 4):
        c.px(x, oy + 2, fr[0]); c.px(x, oy + h - 3, fr[0])
    for y in range(oy + 6, oy + h - 6, 4):
        c.px(ox + 2, y, fr[0]); c.px(ox + w - 3, y, fr[0])


def draw_eye(c, x, y, r, color, glint=True, closed=False, line=INK):
    """Szem valódi képpontokban: ovális pupilla fénypöttyel, vagy alvó ív."""
    if closed:
        c.line(x - r * 1.2, y, x - r * 0.4, y + r * 0.5, line)
        c.line(x - r * 0.4, y + r * 0.5, x + r * 0.4, y + r * 0.5, line)
        c.line(x + r * 0.4, y + r * 0.5, x + r * 1.2, y, line)
        return
    c.fill(c.ellipse(x, y, r * 0.8, r), color)
    if glint:
        c.dot(x - r * 0.3, y - r * 0.45, rgb('#ffffff'))


def cat_face(c, cx, cy, r, ramp, clip=None, eye_col=INK, nose=rgb('#f29aa8'), muzzle=None, closed=False, whiskers=True, eye=None):
    """Szemből nézett cicafej fülekkel; a clip maszkon kívülre nem fest."""
    if eye is not None:
        eye_col = eye
    hd = c.ellipse(cx, cy, r, r * 0.86)
    ears = (c.poly([(cx - r * 1.0, cy - r * 0.2), (cx - r * 0.85, cy - r * 1.55), (cx - r * 0.1, cy - r * 0.7)])
            | c.poly([(cx + r * 1.0, cy - r * 0.2), (cx + r * 0.85, cy - r * 1.55), (cx + r * 0.1, cy - r * 0.7)]))
    m = hd | ears
    if clip is not None:
        m &= clip
    c.ball(m, cx, cy - r * 0.2, r * 1.3, r * 1.4, ramp)
    if c.k == 1:
        if muzzle is not None:
            mm = (c.ellipse(cx, cy + r * 0.38, r * 0.62, r * 0.5) | c.poly([(cx - r * 0.3, cy + r * 0.2), (cx, cy - r * 0.55), (cx + r * 0.3, cy + r * 0.2)])) & m
            c.fill(mm, muzzle[2])
        ex = max(1, int(round(r * 0.45)))
        c.px(int(cx) - ex, int(cy), eye_col); c.px(int(cx) + ex - (0 if cx % 1 else 1), int(cy), eye_col)
        if nose is not None:
            c.px(int(cx) - (0 if cx % 1 else 1) // 2, int(cy + r * 0.35), nose)
        return m
    # natív felbontás: fülbelső, pofa, szemek fénypöttyel, orr, száj, bajusz
    pink_in = rgb('#f2a6b0')
    for sx in (-1, 1):
        inner = c.poly([(cx + sx * r * 0.82, cy - r * 0.45), (cx + sx * r * 0.78, cy - r * 1.3), (cx + sx * r * 0.32, cy - r * 0.72)]) & m
        c.fill(inner, rgb_mix(pink_in, ramp[1], 0.35))
    if muzzle is not None:
        mm = (c.ellipse(cx, cy + r * 0.38, r * 0.62, r * 0.5) | c.poly([(cx - r * 0.3, cy + r * 0.2), (cx, cy - r * 0.55), (cx + r * 0.3, cy + r * 0.2)])) & m
        c.ball(mm, cx - r * 0.2, cy + r * 0.1, r * 0.9, r * 0.8, muzzle, thr=(0.2, 0.45, 0.75))
    er = max(0.75, r * 0.14)
    ex = r * 0.42
    for sx in (-1, 1):
        draw_eye(c, cx + sx * ex, cy - r * 0.02, er, eye_col, glint=r >= 3.5, closed=closed, line=ramp.line)
    ny = cy + r * 0.3
    if nose is not None:
        c.fill(c.poly([(cx - r * 0.13, ny - r * 0.04), (cx + r * 0.13, ny - r * 0.04), (cx, ny + r * 0.12)]) & m, nose)
        c.dot(cx - c.u, ny - r * 0.04, nose)
    if r >= 4.5:
        mouth = ramp.line
        c.line(cx, ny + r * 0.12, cx, ny + r * 0.22, mouth)
        c.line(cx, ny + r * 0.22, cx - r * 0.18, ny + r * 0.3, mouth)
        c.line(cx, ny + r * 0.22, cx + r * 0.18, ny + r * 0.3, mouth)
    if whiskers and r >= 5:
        wcol = (255, 255, 255, 170)
        for sx in (-1, 1):
            for dy in (-0.04, 0.1):
                x0, y0 = cx + sx * r * 0.35, ny + r * dy
                x1, y1 = cx + sx * r * 1.15, ny + r * (dy * 2.2 - 0.05)
                c.line(x0, y0, x1, y1, wcol, mask=clip)
    return m


FONT = {
    'A': ['010', '101', '111', '101', '101'], 'B': ['110', '101', '110', '101', '110'],
    'C': ['111', '100', '100', '100', '111'], 'D': ['110', '101', '101', '101', '110'],
    'E': ['111', '100', '110', '100', '111'], 'I': ['1', '1', '1', '1', '1'],
    'J': ['001', '001', '001', '101', '111'], 'L': ['100', '100', '100', '100', '111'],
    'M': ['10001', '11011', '10101', '10001', '10001'], 'N': ['1001', '1101', '1011', '1001', '1001'],
    'O': ['111', '101', '101', '101', '111'], 'T': ['111', '010', '010', '010', '010'],
    'U': ['101', '101', '101', '101', '111'], '9': ['111', '101', '111', '001', '111'],
    '.': ['0', '0', '0', '0', '1'],
}
ACCENT = {'Ú': ('U', 'acute'), 'É': ('E', 'acute'), 'Ü': ('U', 'uml')}


# Natív felbontású (K > 1) betűk: 5x7 képpont, 1 képpont vastag vonalakkal
FONT7 = {
    'A': ['01110', '10001', '10001', '11111', '10001', '10001', '10001'],
    'B': ['11110', '10001', '10001', '11110', '10001', '10001', '11110'],
    'C': ['01110', '10001', '10000', '10000', '10000', '10001', '01110'],
    'D': ['11110', '10001', '10001', '10001', '10001', '10001', '11110'],
    'E': ['11111', '10000', '10000', '11110', '10000', '10000', '11111'],
    'I': ['111', '010', '010', '010', '010', '010', '111'],
    'J': ['00111', '00010', '00010', '00010', '00010', '10010', '01100'],
    'L': ['10000', '10000', '10000', '10000', '10000', '10000', '11111'],
    'M': ['10001', '11011', '10101', '10101', '10001', '10001', '10001'],
    'N': ['10001', '11001', '10101', '10011', '10001', '10001', '10001'],
    'O': ['01110', '10001', '10001', '10001', '10001', '10001', '01110'],
    'T': ['11111', '00100', '00100', '00100', '00100', '00100', '00100'],
    'U': ['10001', '10001', '10001', '10001', '10001', '10001', '01110'],
    '9': ['01110', '10001', '10001', '01111', '00001', '00010', '01100'],
    '.': ['0', '0', '0', '0', '0', '0', '1'],
}


def _fine():
    return pxmod.K > 1


def text_w(s, scale=1):
    """A felirat szélessége logikai pixelben."""
    if _fine():
        n = 0
        for ch in s:
            n += 3 if ch == ' ' else len(FONT7[ACCENT.get(ch, (ch,))[0]][0]) + 1
        return (n - 1) * scale / pxmod.K
    n = 0
    for ch in s:
        n += 2 if ch == ' ' else len(FONT[ACCENT.get(ch, (ch,))[0]][0]) + 1
    return (n - 1) * scale


def text_h(scale=1):
    """A betűk magassága logikai pixelben (ékezet nélkül)."""
    return 7 * scale / pxmod.K if _fine() else 5 * scale


def text(c, x, y, s, color, scale=1):
    """Apró betűk (az ékezet a betű fölé kerül). Natív felbontásban 5x7-es,
    1 képpont vastag betűk, különben 3x5-ös pixelbetűk."""
    if c.k > 1:
        u = c.u * scale
        for ch in s:
            if ch == ' ':
                x += 3 * u
                continue
            base, acc = ACCENT.get(ch, (ch, None))
            g = FONT7[base]
            w = len(g[0])
            for j, row in enumerate(g):
                for i, v in enumerate(row):
                    if v == '1':
                        c.fill(c.rect(x + i * u, y + j * u, x + (i + 1) * u, y + (j + 1) * u), color)
            if acc == 'acute':
                c.fill(c.rect(x + (w // 2 + 1) * u, y - 3 * u, x + (w // 2 + 2) * u, y - 2 * u), color)
                c.fill(c.rect(x + (w // 2) * u, y - 2 * u, x + (w // 2 + 1) * u, y - 1 * u), color)
            elif acc == 'uml':
                c.fill(c.rect(x + 1 * u, y - 2 * u, x + 2 * u, y - 1 * u), color)
                c.fill(c.rect(x + (w - 2) * u, y - 2 * u, x + (w - 1) * u, y - 1 * u), color)
            x += (w + 1) * u
        return x
    for ch in s:
        if ch == ' ':
            x += 2 * scale
            continue
        base, acc = ACCENT.get(ch, (ch, None))
        g = FONT[base]
        w = len(g[0])
        for j, row in enumerate(g):
            for i, v in enumerate(row):
                if v == '1':
                    c.fill(c.rect(x + i * scale, y + j * scale, x + (i + 1) * scale, y + (j + 1) * scale), color)
        if acc == 'acute':
            c.fill(c.rect(x + (w // 2) * scale, y - 2 * scale, x + (w // 2 + 1) * scale, y - scale), color)
            c.fill(c.rect(x + (w // 2 + 1) * scale, y - 3 * scale, x + (w // 2 + 2) * scale, y - 2 * scale), color)
        elif acc == 'uml':
            c.fill(c.rect(x, y - 2 * scale, x + scale, y - scale), color)
            c.fill(c.rect(x + (w - 1) * scale, y - 2 * scale, x + w * scale, y - scale), color)
        x += (w + 1) * scale
    return x


FISH = {
    13: (['1000000111000', '1100001111100', '1110011111110', '0111111111111', '1110011111110', '1100001111100', '1000000111000'], (10, 2)),
    9: (['100001110', '110011111', '011111111', '110011111', '100001110'], (6, 1)),
    6: (['101110', '011111', '101110'], None),
    4: (['1010', '0111', '1010'], None),
}


def fish(c, x, y, n, color, eye=None, fins=None):
    """Kis hal oldalnézetből (jobbra néz); x a bal széle, y a középső sora.
    Négy méret van: 13, 9, 6 és 4 pixel hosszú; n-hez a legnagyobb beleférő jár.
    Natív felbontásban formákból készül: test, villás farok, uszony, kopoltyú, szem."""
    size = max(k for k in FISH if k <= max(4, n))
    rows, eye_at = FISH[size]
    if c.k > 1:
        L = float(size)
        hh = len(rows) / 2.0                     # félmagasság
        yc = int(y) + 0.5
        bx0 = x + L * 0.28
        body = c.ellipse(bx0 + (L * 0.72) / 2, yc, L * 0.36, hh * 0.92)
        tail = c.poly([(x, yc - hh), (bx0 + L * 0.06, yc), (x, yc + hh), (x + L * 0.1, yc)])
        m = body | tail
        c.fill(m, color)
        dark = rgb_mix(color, (0, 0, 0, 255), 0.3)
        light = rgb_mix(color, (255, 255, 255, 255), 0.35)
        if L >= 6:
            c.fill(c.edge_of(body, ((0, -1),)), light)
            c.fill(c.edge_of(m, ((0, 1),)), dark)
            gx = bx0 + L * 0.5
            c.line(gx, yc - hh * 0.45, gx - L * 0.04, yc + hh * 0.35, dark, mask=body)
            c.fill(c.poly([(bx0 + L * 0.25, yc - hh * 0.7), (bx0 + L * 0.42, yc - hh * 1.05), (bx0 + L * 0.42, yc - hh * 0.6)]), color)
        if eye is not None and L >= 6:
            ex, ey = x + L * 0.80, yc - hh * 0.25
            c.dot(ex, ey, eye)
            if L >= 9:
                c.dot(ex + c.u, ey, eye); c.dot(ex, ey + c.u, eye); c.dot(ex + c.u, ey + c.u, eye)
        return
    top = int(y) - len(rows) // 2
    for j, row in enumerate(rows):
        for i, v in enumerate(row):
            if v == '1':
                c.px(int(x) + i, top + j, color)
    if eye is not None and eye_at is not None:
        c.px(int(x) + eye_at[0], top + eye_at[1], eye)


def heart(c, x, y, color, hi=None):
    """7x6-os szívecske, bal felső sarka (x, y)."""
    if c.k > 1:
        col = color if len(color) == 4 else rgb(color)
        m = (c.ellipse(x + 1.85, y + 1.9, 1.85, 1.9) | c.ellipse(x + 5.15, y + 1.9, 1.85, 1.9)
             | c.poly([(x + 0.12, y + 2.3), (x + 6.88, y + 2.3), (x + 3.5, y + 6.0)]))
        c.fill(m, col)
        c.fill(c.edge_of(m, ((0, 1), (1, 0))), rgb_mix(col, (0, 0, 0, 255), 0.25))
        if hi is not None:
            c.dot(x + 1.0, y + 1.0, hi); c.dot(x + 1.5, y + 1.0, hi); c.dot(x + 1.0, y + 1.5, hi)
            c.dot(x + 1.5, y + 1.5, rgb_mix(hi, (255, 255, 255, 255), 0.5))
        return
    rows = ['0110110', '1111111', '1111111', '0111110', '0011100', '0001000']
    for j, row in enumerate(rows):
        for i, v in enumerate(row):
            if v == '1':
                c.px(x + i, y + j, color)
    if hi is not None:
        c.px(x + 1, y + 1, hi)


def baseboard(ramp, stripe=None):
    c = Canvas(32, 12)
    c.fill(c.rect(0, 0, 32, 12), ramp.line)
    c.fill(c.rect(0, 1, 32, 12), ramp[2])
    c.fill(c.rect(0, 1, 32, 2), ramp[3])
    c.fill(c.rect(0, 3, 32, 4), ramp[1])
    c.fill(c.rect(0, 9, 32, 12), ramp[1])
    c.fill(c.rect(0, 11, 32, 12), ramp[0])
    if stripe is not None:
        c.fill(c.rect(0, 5, 32, 7), rgb(stripe))
    return c


def glow(c, mask, color, alpha=90):
    """Halvány fényudvar egy maszk körül (csak üres pixelekre)."""
    g = np.zeros_like(mask)
    for dx, dy in ((0, 1), (1, 0), (0, -1), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1), (0, 2), (2, 0), (0, -2), (-2, 0)):
        sh = np.roll(np.roll(mask, dy, axis=0), dx, axis=1)
        g |= sh
    g &= ~mask & (c.a[:, :, 3] == 0)
    col = rgb(color) if isinstance(color, str) else color
    c.a[g] = (col[0], col[1], col[2], alpha)


# ================================================================ 1. Nagyi nappalija
#
# A szobatárgyak kétszeres felbontású vásznon készülnek (lásd build_all és
# px.scaled): a logikai koordináták maradnak, de a részletek (c.u = fél
# logikai pixel) valódi képpontokban vannak rajzolva.

def pic_fishbone():
    """Halcsontváz türkiz alapon, aranykeretben."""
    c, (x0, y0, x1, y1) = framed(30, 24, GOLD, thick=3)
    clip = c.rect(x0, y0, x1, y1)
    for y in np.arange(y0, y1, c.u):
        t = (y - y0) / (y1 - y0)
        c.fill(c.rect(x0, y, x1, y + c.u), rgb_mix(rgb('#3a949b'), rgb('#215c62'), t))
    canvas_texture(c, clip, seed=21)
    bone, shade = rgb('#f4ecd8'), rgb('#cbbf9f')
    cx, cy = (x0 + x1) / 2 - 1, (y0 + y1) / 2
    # gerinc
    c.fill(c.rect(cx - 7, cy - 0.5, cx + 5, cy + 0.5), bone)
    c.hl(cx - 7, cx + 5, cy, shade)
    # bordák (ívesek, hátrafelé hajlanak)
    for k in range(5):
        bx = cx - 5 + k * 2.2
        ln = 3.4 - abs(k - 2) * 0.35
        c.polyline([(bx, cy - 0.5), (bx - 0.5, cy - ln * 0.6), (bx - 1.2, cy - ln)], bone)
        c.polyline([(bx, cy + 0.5), (bx - 0.5, cy + ln * 0.6), (bx - 1.2, cy + ln)], bone)
    # fej: koponya szemgödörrel és nyitott szájjal
    hd = c.ellipse(cx + 7.5, cy, 3.3, 3.0) & clip
    c.fill(hd, bone)
    c.fill(c.edge_of(hd, ((0, 1), (1, 0))), shade)
    c.fill(c.poly([(cx + 9, cy + 0.4), (cx + 11.2, cy - 0.4), (cx + 11.2, cy + 1.6)]) & hd, rgb('#2a7076'))
    c.fill(c.ellipse(cx + 8.2, cy - 1, 0.9, 0.9), rgb('#2a7076'))
    c.line(cx + 5.8, cy - 2, cx + 5.8, cy + 2, shade)
    # farokúszó sugarai
    for dy in (-3, -2, -1, 1, 2, 3):
        c.line(cx - 7, cy, cx - 10, cy + dy * 1.1, bone)
    # buborékok
    for (bx, by, r) in ((x1 - 4, y0 + 3, 0.9), (x1 - 3, y0 + 6, 0.6), (x0 + 3, y1 - 4, 0.7)):
        ring = c.ellipse(bx, by, r + 0.5, r + 0.5) & ~c.ellipse(bx, by, r, r)
        c.fill(ring, rgb('#8fd0d6'))
    return c


def pic_cat_portrait():
    """Fekete cica portréja csokornyakkendőben (régi, okkersárga háttér)."""
    c, (x0, y0, x1, y1) = framed(24, 30, GOLD, thick=3)
    ornate(c, 24, 30, GOLD)
    clip = c.rect(x0, y0, x1, y1)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 - 1.5
    bg = c.ellipse(cx, cy - 1, 10, 13)
    c.fill(clip, rgb('#a8762a'))
    c.ball(bg & clip, cx - 2, cy - 4, 12, 15, Ramp(['#a8762a', '#c48d33', '#d9a441', '#e9bd5f'], '#5a3a10'), thr=(0.35, 0.55, 0.8))
    canvas_texture(c, clip, seed=22)
    dark = Ramp(['#1e1a24', '#2a2530', '#3d3745', '#5a5368'], '#0c0a10')
    bust = c.ellipse(cx, y1 + 3, 8, 9.5) & clip
    c.ball(bust, cx - 2, y1 - 2, 9, 10, dark)
    m = cat_face(c, cx, cy, 6.2, dark, clip=clip, eye=rgb('#f6e27a'), nose=rgb('#e88a9a'))
    for sx in (-1, 1):
        c.vl(cx + sx * 6.2 * 0.42, cy - 0.7, cy + 0.7, INK)           # függőleges pupilla
    # csokornyakkendő
    by = cy + 6.6
    bow = (c.poly([(cx, by), (cx - 3.6, by - 1.6), (cx - 3.6, by + 1.6)]) | c.poly([(cx, by), (cx + 3.6, by - 1.6), (cx + 3.6, by + 1.6)]))
    c.ball(bow & clip, cx - 1, by - 1, 4.5, 2.5, RED)
    c.fill(c.ellipse(cx, by, 0.9, 0.9), RED[0])
    c.dot(cx - 0.5, by - 0.5, RED[2])
    return c


def pic_yarn():
    """Rózsaszín gombolyag kiszabadult fonallal, fakeretben."""
    c, (x0, y0, x1, y1) = framed(30, 24, WOOD, thick=3)
    clip = c.rect(x0, y0, x1, y1)
    c.fill(clip, rgb('#f3d9c9'))
    c.fill(c.rect(x0, y1 - 4, x1, y1) & clip, rgb('#e8c3ae'))
    canvas_texture(c, clip, seed=23, amount=0.06)
    cx, cy = (x0 + x1) / 2 - 2, (y0 + y1) / 2 - 0.5
    b = c.ellipse(cx, cy, 5.6, 5.6)
    c.fill(c.ellipse(cx + 1, cy + 5.2, 5.5, 1.1) & clip, rgb('#d9ac98'))     # árnyék az asztalon
    c.ball(b, cx, cy, 5.6, 5.6, PINK)
    # fonalszálak: ívek a gombolyagon
    for k in range(-4, 5, 2):
        pts = [(cx - 5 + t, cy + k * 0.9 + 1.8 * math.sin((t + k) * 0.45)) for t in np.arange(0, 10.5, 0.5)]
        c.polyline(pts, PINK[0], mask=c.ellipse(cx, cy, 5.1, 5.1))
    for k in (-2, 1):
        pts = [(cx + k + 1.5 * math.sin(t * 0.5), cy - 5 + t) for t in np.arange(0, 10.5, 0.5)]
        c.polyline(pts, PINK[3], mask=c.ellipse(cx, cy, 5.1, 5.1))
    # elszabadult fonal
    pts = [(cx + 4.5 + t, cy + 3.5 + 1.2 * math.sin(t * 0.9) + t * 0.15) for t in np.arange(0, 9, 0.25)]
    c.polyline(pts, PINK[1], mask=clip)
    return c


def wall_shelf():
    """Fali polc cserepes macskamentával, könyvekkel és halkonzervvel."""
    w, h = 56, 34
    c = Canvas(w, h)
    green = GREEN
    pot = Ramp(['#8a3f22', '#b85c30', '#dc8046', '#f4aa72'], '#4a1f0f')
    by = 24
    # növény: erezett levelek
    leaves = ((12, 9, 4.6, 0.3), (17, 7, 4.2, -0.4), (9, 13, 3.6, 0.8), (20, 12, 3.6, -0.9), (14.5, 5, 3.4, 0.0))
    c.fill(c.rect(14, 10, 15, 17), green[0])
    for (lx, ly, r, a) in leaves:
        leaf = c.ellipse(lx, ly, r, r * 0.62, a)
        c.ball(leaf, lx, ly, r, r * 0.62, green, ang=a)
        ca, sa = math.cos(a), math.sin(a)
        c.line(lx - ca * r * 0.8, ly - sa * r * 0.8, lx + ca * r * 0.7, ly + sa * r * 0.7, green[1], mask=leaf)
    p = c.poly([(9, 16), (20.5, 16), (18.5, by), (11, by)])
    c.ball(p, 14.5, 20, 7, 6, pot)
    bevel(c, 8, 15, 21, 17.5, pot)
    c.dot(12, 20, pot[3]); c.dot(12, 20.5, pot[3])
    # könyvek gerinccímkével és aranycsíkkal
    bx = 27
    for (bw, bh, colr) in ((4, 14, BLUE), (3, 12, RED), (5, 15, Ramp(['#6b5a1e', '#a88e2e', '#d8bd4c', '#efdc8a'], '#3a300e')), (3, 11, GREEN)):
        bk = c.rect(bx, by - bh, bx + bw, by)
        c.tube(bk, bx + bw / 2, by - bh, bx + bw / 2, by, bw / 2 + 0.4, colr)
        c.hl(bx, bx + bw, by - bh + 1.5, GOLD[3]); c.hl(bx, bx + bw, by - 2, GOLD[2])
        c.fill(c.rect(bx + 0.5, by - bh + 3, bx + bw - 0.5, by - bh + 5), rgb('#f4ecd8'))
        c.hl(bx + 1, bx + bw - 1, by - bh + 4, colr[0])
        bx += bw
    # halkonzerv
    cm = c.rect(45, by - 7, 53, by)
    c.tube(cm, 49, by - 7, 49, by, 4.2, STEEL)
    c.fill(c.rect(45, by - 5, 53, by - 2), BLUE[1])
    c.hl(45, 53, by - 5, BLUE[2])
    fish(c, 46.5, by - 4, 6, rgb('#f4ecd8'))
    c.hl(45, 53, by - 7, STEEL[3]); c.hl(45, 53, by - 0.5, STEEL[0])
    c.outline()
    # polclap + konzolok, fa erezettel
    board = c.rect(1, by, w - 1, by + 5)
    bevel(c, 1, by, w - 1, by + 5, WOOD)
    c.grain(c.rect(2, by + 1.5, w - 2, by + 4), WOOD[1], spacing=1.5, wave=0.3, freq=0.2, seed=5)
    for bxk in (8, w - 11):
        tri = c.poly([(bxk, by + 5), (bxk + 3, by + 5), (bxk + 3, by + 10), (bxk, by + 7)])
        c.fill(tri, WOOD[1])
        c.fill(c.edge_of(tri, ((0, 1), (-1, 0), (1, 0))), WOOD.line)
        c.fill(c.edge_of(tri, ((0, -1),)) & ~c.edge_of(tri, ((0, 1), (-1, 0), (1, 0))), WOOD[2])
    return c


def cuckoo_clock():
    """Kakukkos óra, amelyből kakukk helyett egér néz ki."""
    c = Canvas(30, 50)
    body = c.rect(6, 13, 24, 33)
    bevel(c, 6, 13, 24, 33, WOOD)
    c.grain(c.rect(7, 14, 23, 32), WOOD[1], spacing=2.0, wave=0.5, freq=0.5, seed=7, vertical=True)
    # faragott levélminta az óra alján
    for x in np.arange(8, 23, 2.5):
        c.fill(c.ellipse(x, 31, 1.0, 0.7), WOOD[3]); c.dot(x, 31.5, WOOD[0])
    roof = c.poly([(15, 1), (28, 14), (2, 14)])
    c.fill(roof, DARKWOOD[2])
    for y in np.arange(4, 14, 2):                                  # zsindelysorok
        c.fill(c.rect(0, y, 30, y + c.u) & roof, DARKWOOD[1])
    c.fill(c.edge_of(roof, ((0, -1), (-1, 0))), DARKWOOD[3])
    c.fill(c.edge_of(roof, ((1, 0),)), DARKWOOD[0])
    c.fill(c.rect(3, 13, 27, 14), DARKWOOD[1]); c.hl(3, 27, 13, DARKWOOD[3])
    # ajtócska az egérrel
    c.fill(c.rect(12, 8, 18, 13), BLACK[0])
    c.fill(c.rect(11.5, 7.5, 18.5, 8), DARKWOOD[3])
    mouse = c.ellipse(15, 11.4, 2.4, 1.9)
    c.ball(mouse, 14, 10.5, 3, 2.5, GREYCAT)
    for ex in (13.2, 16.8):
        c.fill(c.ellipse(ex, 9.4, 0.9, 0.9), GREYCAT[2]); c.dot(ex, 9.4, rgb('#f2a6b0'))
    c.dot(14, 11, INK); c.dot(16, 11, INK); c.dot(15, 12, rgb('#f29aa8'))
    # számlap római jelekkel és mutatókkal
    c.fill(c.ellipse(15, 23, 6.6, 6.6), DARKWOOD[1])
    face = c.ellipse(15, 23, 5.7, 5.7)
    c.ball(face, 14, 22, 7, 7, Ramp(['#d9cdb0', '#eee3c8', '#f7efdc', '#fffaf0'], '#6b5a3a'), thr=(0.2, 0.45, 0.8))
    c.fill(c.edge_of(c.ellipse(15, 23, 6.6, 6.6), ((0, -1), (-1, 0))), DARKWOOD[3])
    for i in range(12):
        a = i * math.pi / 6
        r0, r1 = (4.0, 5.1) if i % 3 == 0 else (4.6, 5.1)
        c.line(15 + math.sin(a) * r0, 23 - math.cos(a) * r0, 15 + math.sin(a) * r1, 23 - math.cos(a) * r1, DARKWOOD[1])
    c.line(15, 23, 15, 19.2, INK); c.line(15, 23, 17.6, 24.4, INK)
    c.dot(15, 23, GOLD[2])
    c.outline()
    # láncok, fenyőtoboz-súlyok, inga
    for (x, yb) in ((10, 41), (19, 44)):
        for y in np.arange(34, yb, 1):
            c.dot(x, y, GOLD[1]); c.dot(x + 0.5, y + 0.5, GOLD[3])
        cone = c.ellipse(x + 0.25, yb + 2.6, 1.3, 2.8)
        c.ball(cone, x, yb + 2, 1.5, 3, DARKWOOD)
        for yy in np.arange(yb + 0.6, yb + 5, 1.0):
            c.fill(c.rect(x - 1.2, yy, x + 1.7, yy + c.u) & cone, DARKWOOD[0])
    c.vl(15, 33, 37.5, GOLD[1]); c.vl(15.5, 33, 37.5, GOLD[0])
    pend = c.ellipse(15.5, 39.5, 2.4, 2.4)
    c.ball(pend, 15.5, 39.5, 2.4, 2.4, GOLD)
    c.fill(c.edge_of(pend, ((0, 1), (1, 0), (0, -1), (-1, 0))), GOLD.line)
    c.dot(14.5, 38.5, rgb('#fff6c8'))
    return c


def radiator():
    """Régi öntöttvas radiátor tagokkal, szeleppel."""
    w, h = 50, 30
    c = Canvas(w, h)
    met = Ramp(['#9a9c9e', '#c9cbcc', '#eceeee', '#ffffff'], '#55585c')
    c.fill(c.rect(1, 6, w - 1, 8), met[1]); c.fill(c.rect(1, h - 9, w - 1, h - 7), met[1])
    for i in range(8):
        x = 2 + i * 6
        m = c.rect(x, 3, x + 5, h - 4) | c.ellipse(x + 2.5, 3.2, 2.5, 1.2) | c.ellipse(x + 2.5, h - 4.2, 2.5, 1.2)
        c.tube(m, x + 2.5, 3, x + 2.5, h, 2.6, met)
        c.vl(x + 2.5, 5, h - 6, met[1])                  # öntési varrat
        c.fill(c.ellipse(x + 2.5, 3.2, 2.0, 0.6), met[3])
    # pattogó festék, poros alj
    c.speckle(c.rect(2, 4, w - 2, h - 5) & (c.a[:, :, 3] > 0), [rgb('#b5b3ad'), rgb('#d9d7d0')], 0.025, seed=3)
    c.outline()
    c.fill(c.rect(5, h - 4, 7, h), met.line); c.fill(c.rect(w - 7, h - 4, w - 5, h), met.line)
    c.vl(5.5, h - 4, h, met[0]); c.vl(w - 6.5, h - 4, h, met[0])
    # szelep piros kerékkel
    c.fill(c.rect(0, 10, 2, 11.5), STEEL[1])
    c.fill(c.ellipse(0.9, 9.5, 1.3, 1.0), RED[1])
    c.dot(0.5, 9, RED[3])
    return c


def armchair():
    """Virágos fotel horgolt terítővel és gombolyaggal."""
    c = Canvas(50, 46)
    fab = Ramp(['#7d4a5a', '#a86a78', '#cf929a', '#efc0c0'], '#4a2732')
    back = c.ellipse(25, 13, 15, 10) | c.rect(10, 13, 40, 32)
    c.ball(back, 25, 16, 22, 24, fab)
    # gombos tűzés a háttámlán
    for (x, y) in ((17, 12), (25, 10), (33, 12), (21, 19), (29, 19)):
        for (dx, dy) in ((-2, -1.5), (2, -1.5), (-2, 1.5), (2, 1.5)):
            c.line(x, y, x + dx, y + dy, fab[1], mask=back)
        c.fill(c.ellipse(x, y, 0.8, 0.8), fab[0]); c.dot(x - 0.5, y - 0.5, fab[3])
    # apró rózsák
    rnd = random.Random(7)
    for _ in range(14):
        x, y = rnd.uniform(13, 37), rnd.uniform(8, 26)
        if c.at(back, x, y):
            c.fill(c.ellipse(x, y, 0.9, 0.9), RED[1]); c.dot(x - 0.5, y - 0.5, RED[3])
            c.dot(x + 1, y + 0.5, GREEN[2]); c.dot(x + 1.5, y + 0.5, GREEN[1])
    # horgolt terítő lyukmintával és csipkés széllel
    lace = c.poly([(16, 3), (34, 3), (25, 15)]) & back
    c.fill(lace, rgb('#fbf7ee'))
    for y in np.arange(4.5, 13, 1.5):
        for x in np.arange(17, 34, 1.5):
            if c.at(lace, x, y) and c.at(lace, x, y + 1.2) and (int(x * 2) + int(y * 2)) % 3 == 0:
                c.dot(x, y, rgb('#e0d6c2'))
    for t in np.arange(0, 1, 0.07):
        for (ax, ay) in (((16 + 9 * t), (3 + 12 * t)), ((34 - 9 * t), (3 + 12 * t))):
            c.fill(c.ellipse(ax, ay + 0.6, 0.7, 0.7) & back, rgb('#fbf7ee'))
    # ülés és karfák
    seat = c.rect(11, 27, 39, 34)
    c.ball(seat, 25, 24, 22, 10, fab, thr=(0.2, 0.45, 0.78))
    c.hl(11, 39, 31, fab[1])
    for (x0, x1) in ((3, 13), (37, 47)):
        arm = c.ellipse((x0 + x1) / 2, 23, 5, 4) | c.rect(x0, 23, x1, 40)
        c.tube(arm, (x0 + x1) / 2, 18, (x0 + x1) / 2, 42, 5.2, fab)
        # karfa elülső csigája
        cx_ = (x0 + x1) / 2
        c.fill(c.ellipse(cx_, 24, 2.2, 2.0) & ~c.ellipse(cx_, 24, 1.2, 1.0), fab[1])
    c.fill(c.rect(13, 34, 37, 40), fab[1])
    c.fill(c.rect(13, 39, 37, 40), fab[0])
    c.hl(13, 37, 34, fab[2])
    # rojt
    for x in np.arange(14, 37, 1.5):
        c.vl(x, 40, 41.5, rgb('#fbf7ee')); c.dot(x, 41.5, rgb('#e6dcc8'))
    # gombolyag kötőtűkkel
    b = c.ellipse(27, 24.5, 4, 4)
    c.ball(b, 27, 24.5, 4, 4, BLUE)
    for k in (-2, 0, 2):
        pts = [(23.5 + t, 24.5 + k + 1.2 * math.sin(t * 0.8 + k)) for t in np.arange(0, 7.5, 0.5)]
        c.polyline(pts, BLUE[0], mask=c.ellipse(27, 24.5, 3.6, 3.6))
    c.line(22, 18, 26, 22.5, STEEL[3]); c.line(22.5, 18, 26.5, 22.5, STEEL[1])
    c.line(32, 18, 28.5, 22.5, STEEL[3]); c.line(32.5, 18, 29, 22.5, STEEL[1])
    c.fill(c.ellipse(22, 17.8, 0.7, 0.7), RED[2]); c.fill(c.ellipse(32.3, 17.8, 0.7, 0.7), RED[2])
    # esztergált lábak
    for lx in (6, 40):
        leg = c.rect(lx, 40, lx + 4, 45) | c.ellipse(lx + 2, 41, 2.3, 1)
        c.tube(leg, lx + 2, 40, lx + 2, 46, 2.2, WOOD)
    c.outline()
    return c


# ================================================================ 2. Halas konyha

def tile_grid(base, hi, shade, grout, n=4, t=16):
    """n x n darab t pixeles csempe domború élekkel."""
    c = Canvas(n * t, n * t)
    for ty in range(0, n * t, t):
        for tx in range(0, n * t, t):
            c.fill(c.rect(tx, ty, tx + t, ty + t), rgb(base))
            c.fill(c.rect(tx, ty, tx + t - 1, ty + 1), rgb(hi)); c.fill(c.rect(tx, ty, tx + 1, ty + t - 1), rgb(hi))
            c.fill(c.rect(tx, ty + t - 2, tx + t - 1, ty + t - 1), rgb(shade)); c.fill(c.rect(tx + t - 2, ty, tx + t - 1, ty + t - 1), rgb(shade))
            c.fill(c.rect(tx, ty + t - 1, tx + t, ty + t), rgb(grout)); c.fill(c.rect(tx + t - 1, ty, tx + t, ty + t), rgb(grout))
    return c


def konyha_wall():
    """Fehér csempe, néhol kék halas, hullámos és sima kék csempével (64x64)."""
    c = tile_grid('#eaf1f4', '#ffffff', '#d9e5ea', '#b9cbd6')
    fish(c, 3, 7, 9, rgb('#5b93c7'), eye=rgb('#ffffff'))
    fish(c, 35, 39, 9, rgb('#5b93c7'), eye=rgb('#ffffff'))
    for (ox, oy) in ((32, 0), (16, 48)):
        for k, (x, y) in enumerate(((3, 7), (4, 6), (5, 7), (6, 8), (7, 7), (8, 6), (9, 7), (10, 8), (11, 7))):
            c.px(ox + x, oy + y, rgb('#8fb9dc'))
    for (tx, ty) in ((48, 16), (0, 32)):
        c.fill(c.rect(tx + 1, ty + 1, tx + 14, ty + 14), rgb('#a9cdea'))
        c.fill(c.rect(tx + 1, ty + 1, tx + 14, ty + 2), rgb('#cfe5f6'))
    return c


def konyha_window():
    c, (x0, x1, y0, y1) = env.window_base(konyha_wall(), '#c9d8e0', WHITE, knob='#6f7684')
    env.curtain_rod(c, (x0, x1, y0, y1), STEEL)
    red, white, mid = rgb('#d8454d'), rgb('#fbf7f2'), rgb('#eb9a9c')

    def gingham(xa, xb, ya, yb, wavy=True):
        for x in range(xa, xb):
            end = yb + (1 if wavy and (x // 2) % 2 else 0)
            for y in range(ya, end):
                a, b = (x // 3) % 2, (y // 3) % 2
                col = red if a and b else (white if not a and not b else mid)
                # redők: minden hetedik oszlop sötétebb
                if (x - xa) % 7 == 6:
                    col = rgb_mix(col, (120, 40, 50, 255), 0.25)
                c.px(x, y, col)
            c.px(x, end, rgb('#8a2f3a'))
    gingham(x0 - 10, x1 + 10, y0 - 7, y0 + 7)                    # felső fodor
    c.fill(c.rect(x0 - 2, y0 + 38, x1 + 2, y0 + 40), STEEL[1])   # vitrázsrúd
    gingham(x0 - 2, x1 + 2, y0 + 40, y1 + 1, wavy=False)         # alsó kisfüggöny
    return c


def pic_tuna_cans():
    """Pop-art: négy tonhalkonzerv négy színben."""
    c, (x0, y0, x1, y1) = framed(34, 34, WHITE)
    bgs = ['#ff7fb0', '#ffd23f', '#52d6e8', '#8de36a']
    labels = [BLUE, RED, MAGENTA, PURPLE]
    hw, hh = (x1 - x0) / 2, (y1 - y0) / 2
    for k in range(4):
        px0, py0 = x0 + (k % 2) * hw, y0 + (k // 2) * hh
        cell = c.rect(px0, py0, px0 + hw, py0 + hh)
        c.fill(cell, rgb(bgs[k]))
        # pop-art raszterpöttyök
        for yy in np.arange(py0 + 0.5, py0 + hh, 1.5):
            for xx in np.arange(px0 + 0.5 + (0.75 if int(yy * 2) % 3 else 0), px0 + hw, 1.5):
                c.dot(xx, yy, rgb_mix(rgb(bgs[k]), (255, 255, 255, 255), 0.35))
        cx0, cy0 = px0 + 3, py0 + 3
        can = c.rect(cx0, cy0, cx0 + 7, cy0 + 8)
        c.tube(can, cx0 + 3.5, cy0, cx0 + 3.5, cy0 + 8, 3.8, STEEL)
        lab = c.rect(cx0, cy0 + 2, cx0 + 7, cy0 + 6)
        c.tube(lab, cx0 + 3.5, cy0, cx0 + 3.5, cy0 + 8, 3.8, labels[k])
        fish(c, cx0 + 1.5, cy0 + 3.5, 4, PAPER)
        c.fill(c.ellipse(cx0 + 3.5, cy0 + 0.5, 3.5, 0.75), STEEL[3])
        c.hl(cx0 + 1, cx0 + 6, cy0 + 0.5, STEEL[1])
        c.dot(cx0 + 5, cy0 + 0.5, STEEL[0])                       # nyitófül
        c.fill(c.rect(cx0, cy0 + 8, cx0 + 7, cy0 + 8.5), INK)
        c.vl(px0 + hw - c.u, py0, py0 + hh, rgb('#ffffff'))
    return c


def pic_still_life():
    """Csendélet: hal a tányéron citrommal, gyertyafénynél."""
    c, (x0, y0, x1, y1) = framed(38, 28, GOLD)
    clip = c.rect(x0, y0, x1, y1)
    for y in np.arange(y0, y1 - 6, c.u):
        t = (y - y0) / (y1 - 6 - y0)
        c.fill(c.rect(x0, y, x1, y + c.u), rgb_mix(rgb('#2a1e18'), rgb('#4a362b'), t))
    # meleg fény a gyertya körül
    c.fill(c.ellipse(x0 + 4, y1 - 15, 8, 7) & clip & c.rect(x0, y0, x1, y1 - 6), rgb('#58402f'))
    c.fill(c.ellipse(x0 + 4, y1 - 15, 4.5, 4) & clip & c.rect(x0, y0, x1, y1 - 6), rgb('#6a4c34'))
    table = c.rect(x0, y1 - 6, x1, y1)
    c.fill(table, rgb('#7a4f2a'))
    c.grain(table, rgb('#6a4222'), spacing=1.5, wave=0.2, freq=0.3, seed=9)
    c.hl(x0, x1, y1 - 6, rgb('#a87644'))
    canvas_texture(c, clip, seed=31)
    cx, cy = (x0 + x1) / 2, y1 - 7
    c.fill(c.ellipse(cx + 1, cy + 1.5, 12.5, 2.8) & clip, rgb('#55361d'))
    c.fill(c.ellipse(cx, cy + 1, 12, 3.2) & clip, rgb('#c9cdd6'))
    c.fill(c.ellipse(cx, cy, 12, 3) & clip, rgb('#f4f6f9'))
    c.fill(c.ellipse(cx, cy, 8, 1.6) & clip, rgb('#dfe3ea'))
    c.fill(c.ellipse(cx, cy, 11.2, 2.4) & ~c.ellipse(cx, cy, 10.7, 2.0) & clip, rgb('#7fa8d6'))   # kék szegély
    fishr = Ramp(['#3f6f8f', '#5d93b3', '#8fbdd6', '#d0e8f4'], '#1f3a4d')
    body = c.ellipse(cx + 1, cy - 2.5, 7, 2.6) & clip
    c.ball(body, cx + 1, cy - 2.5, 7, 2.6, fishr)
    for xx in np.arange(cx - 4, cx + 5, 1.5):                   # pikkelyek
        c.line(xx, cy - 4, xx + 0.5, cy - 3, fishr[1], mask=body)
    c.fill(c.poly([(cx - 9, cy - 5.5), (cx - 5, cy - 2.5), (cx - 9, cy + 0.5)]) & clip, fishr[1])
    for dy in (-1.5, 0):
        c.line(cx - 8.5, cy - 2.5 + dy * 1.6, cx - 5.5, cy - 2.5, fishr[0])
    c.line(cx + 5, cy - 4.5, cx + 4.5, cy - 0.8, fishr[0])
    c.fill(c.ellipse(cx + 6, cy - 3, 0.7, 0.7), INK); c.dot(cx + 5.5, cy - 3.5, rgb('#ffffff'))
    c.fill(c.poly([(cx + 1, cy - 5), (cx + 4, cy - 7), (cx + 4, cy - 4.8)]) & clip, fishr[1])
    lem = c.ellipse(cx + 9, cy - 1, 2.6, 2.6) & clip
    c.ball(lem, cx + 9, cy - 1, 2.6, 2.6, YELLOW)
    c.fill(c.ellipse(cx + 9, cy - 1, 1.7, 1.7) & ~c.ellipse(cx + 9, cy - 1, 1.2, 1.2), YELLOW[3])
    for a in range(0, 360, 60):
        c.line(cx + 9, cy - 1, cx + 9 + 1.6 * math.cos(math.radians(a)), cy - 1 + 1.6 * math.sin(math.radians(a)), YELLOW[1])
    # gyertya lánggal, viaszcsepp
    cd = c.rect(x0 + 3, y1 - 14, x0 + 5, y1 - 6)
    c.tube(cd, x0 + 4, y1 - 14, x0 + 4, y1 - 6, 1.1, Ramp(['#cdbf9e', '#e8dcc0', '#f4ecd8', '#fffaf0'], '#6a5a3a'))
    c.dot(x0 + 4.5, y1 - 13, PAPER); c.dot(x0 + 4.5, y1 - 12.5, PAPER)
    flame = c.ellipse(x0 + 4, y1 - 15.8, 0.8, 1.5)
    c.fill(flame, rgb('#ff8a3c')); c.fill(c.ellipse(x0 + 4, y1 - 15.4, 0.4, 0.9), YELLOW[3])
    c.vl(x0 + 4, y1 - 14.5, y1 - 14, INK)
    return c


def pic_menu_board():
    """Krétás tábla: a mai menü hal, egér és jutifali."""
    c, (x0, y0, x1, y1) = framed(30, 40, WOOD, thick=2)
    clip = c.rect(x0, y0, x1, y1)
    c.fill(clip, rgb('#22382f'))
    c.speckle(clip, [rgb('#2c473c'), rgb('#1c2f27')], 0.12, seed=4)       # letörölt krétapor
    for k in range(3):
        c.line(x0 + 2 + k * 7, y0 + 24, x0 + 8 + k * 7, y0 + 20, rgb('#2f4c40'), mask=clip)
    chalk = rgb('#f2f0e6')
    tw = text_w('MENÜ')
    text(c, (x0 + x1 - tw) / 2, y0 + 3.5, 'MENÜ', chalk)
    c.polyline([(x0 + 3, y0 + 9.5), (x0 + 10, y0 + 9), (x1 - 3, y0 + 9.6)], rgb('#9ab5a6'))
    yy = y0 + 13
    fish(c, x0 + 1.5, yy, 9, rgb('#8fd0f0'), eye=INK)
    # egér
    ms = c.ellipse(x0 + 6, yy + 7.5, 3.5, 2)
    c.fill(ms, rgb('#c9cbd6')); c.fill(c.edge_of(ms, ((0, 1),)), rgb('#9fa2b3'))
    c.fill(c.ellipse(x0 + 7.5, yy + 5.8, 1.1, 1.1), rgb('#c9cbd6')); c.dot(x0 + 7.5, yy + 5.8, rgb('#f5aebb'))
    c.dot(x0 + 8.5, yy + 7, INK); c.dot(x0 + 9.5, yy + 7.5, rgb('#f5aebb'))
    c.polyline([(x0 + 2.5, yy + 8), (x0 + 1.5, yy + 7), (x0 + 0.5, yy + 7.5)], rgb('#f5aebb'))
    # jutifali (csont alakú keksz)
    tr = c.rect(x0 + 3, yy + 13, x0 + 9, yy + 15.5) | c.ellipse(x0 + 3, yy + 13.2, 1.1, 1.1) | c.ellipse(x0 + 3, yy + 15.2, 1.1, 1.1) \
        | c.ellipse(x0 + 9, yy + 13.2, 1.1, 1.1) | c.ellipse(x0 + 9, yy + 15.2, 1.1, 1.1)
    c.fill(tr, rgb('#e3a443')); c.fill(c.edge_of(tr, ((0, 1),)), rgb('#a8742a')); c.hl(x0 + 4, x0 + 8, yy + 13, rgb('#f6cd7a'))
    for k in range(3):
        y = yy + k * 7 + 0.5
        for x in np.arange(x0 + 12, x1 - 6, 1.5):
            c.dot(x, y, rgb('#6f8a7c'))
        text(c, x1 - 5.5, y - 1.5, '9', chalk)
    return c


def jar_shelf():
    """Polc befőttesüvegekkel: halacska, jutifali, egérfarok."""
    w, h = 56, 32
    c = Canvas(w, h)
    by = 22
    glass = rgb('#cfe9f2')
    for i, (lid, kind) in enumerate(((RED, 'fish'), (GREEN, 'treat'), (YELLOW, 'tail'))):
        x = 6 + i * 16
        jar = c.rect(x, by - 15, x + 12, by) | c.ellipse(x + 6, by - 0.6, 6, 0.8)
        c.fill(jar, glass)
        inside = c.rect(x + 1, by - 11, x + 11, by - 0.5)
        if kind == 'fish':
            c.fill(inside, rgb('#b6e0c9'))
            fish(c, x + 2.5, by - 7, 6, rgb('#f08c2e'), eye=INK)
            fish(c, x + 5.5, by - 3, 4, rgb('#e8545a'))
            for (bx, byy) in ((x + 9, by - 9), (x + 8.5, by - 6)):
                c.dot(bx, byy, rgb('#eefaff'))
        elif kind == 'treat':
            rnd = random.Random(3)
            for yy in np.arange(by - 10, by - 0.5, 1.5):
                for xx in np.arange(x + 1.5, x + 10.5, 1.8):
                    xx2 = xx + rnd.uniform(0, 0.6)
                    col = rgb('#bf7a2c') if rnd.random() < 0.5 else rgb('#e3a443')
                    c.fill(c.ellipse(xx2, yy, 0.9, 0.7), col)
                    c.dot(xx2 - 0.4, yy - 0.4, rgb('#f6cd7a'))
        else:
            c.fill(inside & c.rect(x, by - 9, x + 12, by), rgb('#f2d9df'))
            for k in range(3):
                pts = [(x + 2.5 + k * 3 + 0.8 * math.sin(t), by - 1 - t) for t in np.arange(0, 7.5, 0.5)]
                c.polyline(pts, rgb('#e0879b'))
        # üvegcsillanás és -árnyék
        c.vl(x + 1, by - 14, by - 1, rgb('#ffffff')); c.vl(x + 1.5, by - 14, by - 4, rgb('#eefaff'))
        c.vl(x + 10.5, by - 14, by, rgb('#a9cfdc'))
        c.hl(x + 1, x + 11, by - 14.5, rgb('#e6f6fb'))
        # tető
        lidm = c.rect(x - 1, by - 18, x + 13, by - 15)
        c.tube(lidm, x + 6, by - 18, x + 6, by - 15, 1.6, lid)
        c.ball(lidm, x + 3, by - 18, 9, 4, lid)
        for xx in np.arange(x, x + 13, 1):
            c.vl(xx, by - 17, by - 15.5, lid[1])
        # címke kézírással
        lab = c.rect(x + 3, by - 13, x + 9, by - 10.5)
        c.fill(lab, PAPER); c.fill(c.edge_of(lab, ((0, 1),)), rgb('#d9cdb0'))
        c.polyline([(x + 3.5, by - 11.5), (x + 5, by - 12.2), (x + 6.5, by - 11.6), (x + 8.2, by - 12.1)], INK)
    c.outline()
    bevel(c, 1, by, w - 1, by + 5, WOOD)
    c.grain(c.rect(2, by + 1.5, w - 2, by + 4), WOOD[1], spacing=1.5, wave=0.3, freq=0.2, seed=6)
    for bx in (8, w - 11):
        tri = c.poly([(bx, by + 5), (bx + 3, by + 5), (bx + 3, by + 10), (bx, by + 7)])
        c.fill(tri, WOOD[1])
        c.fill(c.edge_of(tri, ((0, 1), (-1, 0), (1, 0))), WOOD.line)
    return c


def utensil_rack():
    """Akasztós sín: fakanál, merőkanál, hal alakú lapát és serpenyő."""
    c = Canvas(54, 38)
    # fakanál (a néni fegyvere)
    hd = c.rect(8, 6, 10, 24)
    c.tube(hd, 9, 6, 9, 24, 1.1, WOOD)
    sp = c.ellipse(9, 28, 3.6, 5)
    c.ball(sp, 9, 28, 3.6, 5, WOOD)
    c.fill(c.ellipse(9.2, 28.5, 2.4, 3.6), WOOD[1])
    c.grain(sp, WOOD[0], spacing=1.5, wave=0.2, freq=0.4, seed=3, vertical=True)
    c.dot(8, 26, WOOD[3]); c.dot(8, 26.5, WOOD[3])
    # merőkanál
    hd = c.rect(19, 6, 21, 24)
    c.tube(hd, 20, 6, 20, 24, 1.1, STEEL)
    lad = c.ellipse(20, 27, 4.5, 4.2) & c.rect(14, 26, 26, 34)
    c.ball(lad, 20, 25, 5, 6, STEEL)
    c.fill(c.ellipse(20, 26.4, 4.4, 0.9), STEEL[0])
    c.dot(17.5, 28.5, rgb('#ffffff')); c.dot(18, 29, rgb('#ffffff'))
    # hal alakú lapát
    c.fill(c.rect(30, 6, 32, 18), BLACK[2]); c.vl(30, 6, 18, BLACK[3])
    spat = c.ellipse(31, 25, 4, 6.5) | c.poly([(27, 33), (31, 29), (35, 33)])
    c.ball(spat, 30, 23, 5, 8, STEEL)
    for y in np.arange(21.5, 30, 1.5):
        c.fill(c.rect(29.5, y, 32.5, y + c.u), STEEL[0])
    c.fill(c.ellipse(31, 20, 0.6, 0.6), INK)
    # öntöttvas serpenyő
    c.fill(c.rect(43, 6, 45, 18), BLACK[2]); c.vl(43, 6, 18, BLACK[3])
    c.fill(c.ellipse(44, 7, 0.7, 0.7), BLACK[0])
    pan = c.ellipse(44, 25, 7, 7)
    c.ball(pan, 44, 25, 7, 7, BLACK)
    inner = c.ellipse(44, 25, 5.5, 5.5)
    c.ball(inner, 46, 27, 6, 6, Ramp(['#0c0a10', '#17131c', '#2a2530', '#3d3745'], '#000000'))
    c.line(40.5, 22, 42, 20.5, BLACK[3]); c.line(40, 23, 40.2, 22.6, BLACK[3])
    c.outline()
    # sín és kampók
    c.fill(c.rect(1, 2, 53, 6), STEEL.line)
    rail = c.rect(1.5, 2.5, 52.5, 5.5)
    c.tube(rail, 2, 4, 52, 4, 1.5, STEEL)
    for x in (8, 19, 30, 43):
        hook = c.curve([(x + 1, 4.5), (x + 1, 6.5), (x + 2, 7.5)], 0.45)
        c.fill(hook, STEEL[0])
    for bx in (3, 50):
        c.fill(c.ellipse(bx, 4, 1.2, 1.2), STEEL[1]); c.dot(bx - 0.5, 3.5, STEEL[3]); c.hl(bx - 0.5, bx + 0.5, 4, STEEL[0])
    return c


def fridge():
    """Hűtő mágnesekkel, a tetején fekete cica őrködik."""
    c = Canvas(44, 98)
    top = 16
    body = c.rect(3, top, 41, 94)
    c.fill(body, WHITE.line)
    inner = c.rect(3.5, top + 0.5, 40.5, 93.5)
    c.tube(inner, 22, top, 22, 94, 21, Ramp(['#c9ced6', '#e4e8ee', '#f4f6f9', '#ffffff'], '#5b6270'), thr=(0.15, 0.4, 0.85))
    c.fill(c.rect(3.5, top + 0.5, 40.5, top + 2), rgb('#ffffff'))
    # ajtórés és tömítés
    c.fill(c.rect(3.5, top + 26, 40.5, top + 27.5), WHITE.line)
    c.hl(3.5, 40.5, top + 27.5, rgb('#ffffff'))
    c.hl(3.5, 40.5, top + 25.5, rgb('#c9ced6'))
    c.vl(40, top + 1, 93.5, rgb('#b9bfc9'))
    # fogantyúk
    for (ya, yb) in ((top + 8, top + 22), (top + 34, top + 56)):
        hm = c.rect(7, ya, 10, yb)
        c.fill(hm, STEEL.line)
        c.tube(c.rect(7.5, ya + 0.5, 9.5, yb - 0.5), 8.5, ya, 8.5, yb, 1.0, STEEL)
    # mágnesek és cetlik
    fish(c, 16, top + 9, 9, rgb('#f08c2e'), eye=INK)
    heart(c, 29, top + 6, RED[2], RED[3])
    note = c.rect(27, top + 15, 37, top + 24.5)
    c.fill(note, rgb('#fff09a')); c.fill(c.edge_of(note, ((0, 1), (1, 0))), rgb('#d9c96a'))
    c.fill(c.ellipse(32, top + 15.3, 1, 1), RED[2]); c.dot(31.5, top + 15, RED[3])
    for y in (top + 18, top + 20, top + 22):
        c.polyline([(29, y), (31, y - 0.5), (33, y), (35, y - 0.5)], rgb('#7a6a3a'))
    # gyerekrajz: cica (zsírkréta), sarkában celluxszal
    paper = c.rect(15, top + 36, 31, top + 54)
    c.fill(paper, PAPER); c.fill(c.edge_of(paper, ((0, 1), (1, 0))), rgb('#d9cdb0'))
    cat_face(c, 23, top + 46, 4.5, GINGER, muzzle=CREAMFUR)
    c.polyline([(16, top + 52.5), (19, top + 52), (23, top + 52.5), (27, top + 52), (30, top + 52.5)], GREEN[2])
    for (sx, sy) in ((18, top + 39), (28, top + 39)):
        for a in range(0, 360, 90):
            c.line(sx, sy, sx + 1.2 * math.cos(math.radians(a)), sy + 1.2 * math.sin(math.radians(a)), YELLOW[2])
    for (tx, ty) in ((15, top + 36), (30, top + 36)):
        c.fill(c.rect(tx - 0.5, ty - 0.5, tx + 1.5, ty + 1), (230, 240, 245, 200))
    # lábak
    c.fill(c.rect(5, 94, 9, 97), BLACK[1]); c.fill(c.rect(35, 94, 39, 97), BLACK[1])
    c.hl(5, 9, 94, BLACK[3]); c.hl(35, 39, 94, BLACK[3])
    # cica a tetején (kenyér-póz), lelógó farokkal
    loaf = c.ellipse(23, 11, 11, 5.5) & c.rect(0, 0, 44, top)
    c.ball(loaf, 23, 11, 11, 6, BLACK)
    for x in np.arange(18, 32, 2.5):
        c.line(x, 7.5, x + 1, 9.5, BLACK[3], mask=loaf)
    cat_face(c, 13, 8, 4.6, BLACK, eye=rgb('#c8f25a'), nose=rgb('#f29aa8'))
    for sx in (-1, 1):
        c.vl(13 + sx * 4.6 * 0.42, 7.5, 8.5, INK)
    tail = c.curve([(33, 12), (37, 14), (38, 20), (36, 25)], 1.4)
    c.fill(tail, BLACK[1])
    c.fill(c.edge_of(tail, ((-1, 0), (0, -1))), BLACK[3])
    c.outline()
    return c


def stove():
    """Tűzhely, a fazékból halfarok lóg ki."""
    c = Canvas(46, 60)
    top = 22
    bevel(c, 2, top, 44, 58, WHITE)
    c.fill(c.rect(2, top, 44, top + 3), BLACK[1])
    c.hl(3, 43, top + 1, BLACK[3]); c.hl(3, 43, top + 2.5, BLACK[0])
    for x in (8, 16, 24, 32):
        kn = c.ellipse(x + 1, top + 8, 2, 2)
        c.ball(kn, x + 1, top + 8, 2, 2, BLACK)
        c.line(x + 1, top + 8, x + 1, top + 6.5, WHITE[3])
    disp = c.rect(37, top + 6, 41, top + 10)
    c.fill(disp, rgb('#163a22')); c.fill(c.rect(37.5, top + 7, 40.5, top + 9), rgb('#2d6b3a'))
    c.dot(38, top + 7.5, rgb('#8de36a')); c.dot(39, top + 7.5, rgb('#8de36a')); c.dot(40, top + 7.5, rgb('#8de36a'))
    bevel(c, 7, top + 13, 39, top + 32, BLACK)
    glass = c.rect(9, top + 15, 37, top + 30)
    c.fill(glass, rgb('#2a1a14'))
    for y in np.arange(top + 15, top + 30, c.u):
        t = (y - top - 15) / 15
        c.fill(c.rect(9, y, 37, y + c.u), rgb_mix(rgb('#1a0f0a'), rgb('#6a2a14'), t ** 2))
    c.fill(c.rect(11, top + 24, 35, top + 26), rgb('#ff8a3c')); c.fill(c.rect(13, top + 24.5, 33, top + 25.5), YELLOW[3])
    for x in np.arange(12, 35, 3):                                 # sütőrács
        c.vl(x, top + 20, top + 23, rgb('#5a3a2a'))
    c.hl(11, 35, top + 20, rgb('#5a3a2a'))
    c.line(11, top + 16, 16, top + 21, (255, 255, 255, 70)); c.line(13, top + 16, 18, top + 21, (255, 255, 255, 40))
    hd = c.rect(9, top + 11, 37, top + 13)
    c.tube(hd, 9, top + 12, 37, top + 12, 1.0, STEEL)
    # fazék
    pot = c.rect(12, top - 13, 32, top)
    c.tube(pot, 22, top - 13, 22, top, 10.5, STEEL)
    c.fill(c.ellipse(22, top - 13, 11, 1.2), STEEL[3]); c.fill(c.ellipse(22, top - 13, 9.5, 0.7), STEEL[0])
    for hx in (8, 32):
        h_ = c.rect(hx, top - 10, hx + 4, top - 8)
        c.tube(h_, hx, top - 9, hx + 4, top - 9, 1.0, BLACK)
    c.hl(12, 32, top - 1, STEEL[0])
    # halfarok és halfej
    tail = c.poly([(24, top - 14), (27, top - 21), (31, top - 19), (28, top - 14)]) | c.poly([(27, top - 21), (31, top - 23.5), (31, top - 19)])
    fishr = Ramp(['#3f6f8f', '#5d93b3', '#8fbdd6', '#d0e8f4'], '#1f3a4d')
    c.ball(tail, 26, top - 20, 6, 6, fishr)
    for k in range(3):
        c.line(28 + k * 0.6, top - 15, 30.5 + k * 0.3, top - 21.5 + k * 0.6, fishr[1], mask=tail)
    head = c.ellipse(16.5, top - 15, 3, 2.6)
    c.ball(head, 16, top - 16, 3.5, 3, fishr)
    c.fill(c.ellipse(16, top - 16, 0.7, 0.7), INK); c.dot(15.5, top - 16.5, rgb('#ffffff'))
    c.line(14, top - 14, 15.5, top - 14.3, fishr[0])
    c.outline()
    # gőz: áttetsző, kanyargó csíkok
    for (sx, sy, n) in ((20, 7, 6), (14, 4, 4), (34, 5, 4)):
        pts = [(sx + 0.8 * math.sin(t * 1.3), sy - t) for t in np.arange(0, n, 0.5)]
        for i, (px_, py_) in enumerate(pts):
            c.dot(px_, py_, (255, 255, 255, 170 - i * 12))
            c.dot(px_ + 0.5, py_, (255, 255, 255, 110 - i * 8))
    return c


# ================================================================ 3. Macskadiszkó

def disco_wall():
    """Sötétlila, átlós csíkos fal apró csillagokkal (64x64)."""
    c = Canvas(64, 64)
    c.fill(c.rect(0, 0, 64, 64), rgb('#2b1c4d'))
    for y in range(64):
        for x in range(64):
            if (x + y) % 16 < 5:
                c.px(x, y, rgb('#31205a'))
    for (x, y, col) in ((4, 5, '#ff8fdc'), (52, 12, '#7fe7ff'), (12, 40, '#fff09a'), (27, 27, '#8f6ad8'), (40, 55, '#ff8fdc'),
                        (9, 20, '#8f6ad8'), (58, 36, '#8f6ad8'), (30, 8, '#8f6ad8'), (22, 58, '#7fe7ff'), (45, 30, '#fff09a')):
        c.px(x, y, rgb(col))
    for (sx, sy, col) in ((18, 22, '#7fe7ff'), (48, 47, '#ff8fdc')):
        for (dx, dy) in ((0, 1), (-1, 0), (1, 0), (0, -1)):
            c.px(sx + dx, sy + dy, rgb(col))
        c.px(sx, sy, rgb('#ffffff'))
    return c


def disco_window():
    c, geom = env.window_base(disco_wall(), '#1e1338', GOLD, knob='#fff09a')
    env.drapes(c, geom, MAGENTA, GOLD, ring='#fff09a', ring_d='#b07c1e')
    return c


def pic_dj():
    """Plakát: DJ Cini fejhallgatóban és napszemüvegben."""
    c, (x0, y0, x1, y1) = framed(32, 42, BLACK, thick=2)
    clip = c.rect(x0, y0, x1, y1)
    cx = (x0 + x1) / 2
    for y in np.arange(y0, y1, c.u):
        t = (y - y0) / (y1 - y0)
        c.fill(c.rect(x0, y, x1, y + c.u), rgb_mix(rgb('#ff4fa3'), rgb('#3a1c7a'), t))
    for k in range(-5, 6):
        ray = c.poly([(cx, y0 + 16), (cx + k * 8 - 2, y0 - 2), (cx + k * 8 + 2, y0 - 2)]) & clip
        if k % 2 == 0:
            c.fill(ray, rgb('#ffd23f'))
            c.fill(c.edge_of(ray, ((1, 0),)) & clip, rgb('#ffa53a'))
    # csillagok
    for (sx, sy) in ((x0 + 3, y1 - 13), (x1 - 3, y1 - 15), (x0 + 4, y0 + 22)):
        c.line(sx - 1, sy, sx + 1, sy, rgb('#ffffff')); c.line(sx, sy - 1, sx, sy + 1, rgb('#ffffff'))
    cy = y0 + 17
    cat_face(c, cx, cy, 8.5, GINGER, clip=clip, muzzle=CREAMFUR)
    for sx in (-1, 1):                                          # cirmos csíkok a homlokon
        c.line(cx + sx * 1.0, cy - 6.5, cx + sx * 0.8, cy - 4.5, GINGER[0])
    c.line(cx, cy - 7, cx, cy - 5, GINGER[0])
    # napszemüveg: két lencse, csillanással
    for sx in (-1, 1):
        lens = c.ellipse(cx + sx * 3.6, cy - 0.2, 3.1, 2.1)
        c.fill(lens, INK)
        c.line(cx + sx * 3.6 - 1.8, cy - 1, cx + sx * 3.6 - 0.4, cy - 1.8, rgb('#7fe7ff'))
        c.dot(cx + sx * 3.6 + 1.2, cy + 0.8, rgb('#35a0c8'))
    c.fill(c.rect(cx - 1, cy - 1.2, cx + 1, cy - 0.5), INK)
    # fejhallgató
    band = (c.ellipse(cx, cy - 2, 11, 12) & ~c.ellipse(cx, cy - 1, 9.5, 10.5)) & c.rect(x0, y0, x1, cy - 2) & clip
    c.ball(band, cx - 3, cy - 12, 14, 12, BLUE)
    for sx in (-1, 1):
        cup = c.ellipse(cx + sx * 10, cy + 1, 2.6, 4.2) & clip
        c.ball(cup, cx + sx * 10, cy + 1, 2.6, 4.2, BLUE)
        c.fill(c.ellipse(cx + sx * 10, cy + 1, 1.0, 2.2) & clip, rgb('#35d0ff'))
    tw = text_w('DJ CINI')
    tx, ty = cx - tw / 2, y1 - 6.5
    text(c, tx + c.u, ty + c.u, 'DJ CINI', rgb('#7a1e66'))
    text(c, tx, ty, 'DJ CINI', rgb('#fff09a'))
    return c


def pic_gold_record():
    """Aranylemez a falon, kis emléktáblával."""
    c, (x0, y0, x1, y1) = framed(34, 40, BLACK, thick=2)
    clip = c.rect(x0, y0, x1, y1)
    c.fill(clip, rgb('#1b1430'))
    c.speckle(clip, [rgb('#221a3a')], 0.2, seed=8)                 # bársony háttér
    cx, cy = (x0 + x1) / 2, y0 + 14
    disc = c.ellipse(cx, cy, 12, 12)
    c.ball(disc, cx, cy, 13, 13, GOLD, thr=(0.25, 0.5, 0.9))
    for r in np.arange(11, 5, -0.75):                               # barázdák
        ring = c.ellipse(cx, cy, r, r) & ~c.ellipse(cx, cy, r - c.u, r - c.u)
        c.fill(ring & ~c.poly([(cx - 12, cy - 9), (cx - 9, cy - 12), (cx + 2, cy - 1), (cx - 1, cy + 2)]), GOLD[1])
    for k in range(14):                                             # fénycsík
        c.dot(cx - 8.5 + k * 0.6, cy - 8.5 + k * 0.6, rgb('#fff6c8'))
    lab = c.ellipse(cx, cy, 4, 4)
    c.ball(lab, cx, cy, 4, 4, PINK)
    c.fill(c.ellipse(cx, cy, 4, 4) & ~c.ellipse(cx, cy, 3.5, 3.5), PINK[0])
    c.hl(cx - 2, cx + 2, cy - 1.8, rgb('#ffffff'))
    c.fill(c.ellipse(cx, cy, 0.8, 0.8), rgb('#1b1430'))
    bevel(c, cx - 8, y1 - 7, cx + 8, y1 - 1, GOLD)
    for x in np.arange(cx - 6, cx + 6, 1):
        c.dot(x, y1 - 4.5 + (0.5 if int(x * 3) % 2 else 0), GOLD[0])
    for sx in (-7, 7):
        c.dot(cx + sx, y1 - 4, GOLD[0])
    return c


def neon_miau():
    """Neonfelirat: MIAÚ."""
    c = Canvas(48, 26)
    bevel(c, 0, 0, 48, 26, PURPLE, base=1)
    back = c.rect(1.5, 1.5, 46.5, 24.5)
    c.fill(back, rgb('#1b1233'))
    c.speckle(back, [rgb('#221840')], 0.25, seed=12)
    tmp = Canvas(48, 26)
    tw = text_w('MIAÚ', 2)
    text(tmp, (48 - tw) / 2, 9.5, 'MIAÚ', rgb('#ff5fc0'), scale=2)
    m = tmp.filled()
    halo = np.zeros_like(m)
    for dx, dy in ((0, 1), (1, 0), (0, -1), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)):
        halo |= np.roll(np.roll(m, dy, axis=0), dx, axis=1)
    halo2 = halo.copy()
    for dx, dy in ((0, 2), (2, 0), (0, -2), (-2, 0)):
        halo2 |= np.roll(np.roll(m, dy, axis=0), dx, axis=1)
    c.fill(halo2 & ~halo, rgb('#4a1450'))
    c.fill(halo & ~m, rgb('#9a2a80'))
    c.fill(m, rgb('#ff5fc0'))
    core = c.edge_of(m, ((0, 1), (1, 0)))
    c.fill(m & ~core, rgb('#ffd0f0'))
    # rögzítőcsavarok és kábel
    for (x, y) in ((3, 3), (45, 3), (3, 23), (45, 23)):
        c.fill(c.ellipse(x, y, 0.9, 0.9), STEEL[1]); c.dot(x - 0.5, y - 0.5, STEEL[3])
    return c


def disco_ball():
    """Tükörgömb láncon (a mennyezetről lóg)."""
    c = Canvas(30, 46)
    cx, cy, r = 15, 31, 12
    ball = c.ellipse(cx, cy, r, r)
    c.ball(ball, cx, cy, r, r, STEEL, thr=(0.3, 0.5, 0.82))
    # tükörlapok: a gömb görbületét követő rács
    rnd = random.Random(11)
    cols = [rgb('#ffffff'), rgb('#7fe7ff'), rgb('#ff8fdc'), rgb('#fff09a'), rgb('#b7a4e6')]
    dy = (c.Y - cy) / r
    dx = (c.X - cx) / r
    lat = np.arcsin(np.clip(dy, -1, 1))
    lon = np.arcsin(np.clip(dx / np.maximum(0.05, np.cos(lat)), -1, 1))
    grid = ((np.abs(np.sin(lat * 12)) < 0.2) | (np.abs(np.sin(lon * 12)) < 0.2)) & ball
    c.fill(grid, STEEL[0])
    tiles = ball & ~grid
    H, W = tiles.shape
    for _ in range(46):
        yy, xx = rnd.randrange(H), rnd.randrange(W)
        if tiles[yy, xx]:
            col = rnd.choice(cols)
            for (ax, ay) in ((0, 0), (1, 0), (0, 1), (1, 1)):
                if yy + ay < H and xx + ax < W and tiles[yy + ay, xx + ax]:
                    c.a[yy + ay, xx + ax] = col
    c.fill(c.rect(13, 17, 17, 20), STEEL[1]); c.hl(13, 17, 17, STEEL[3])
    c.outline()
    for y in np.arange(0, 17, 1):
        c.fill(c.ellipse(15, y + 0.5, 0.6, 0.6), STEEL[2] if int(y) % 2 else STEEL[0])
    # csillanás
    for k in range(-3, 4):
        a = (255, 255, 255, 255 - abs(k) * 45)
        c.dot(8 + k * 0.5, 23, a); c.dot(8, 23 + k * 0.5, a)
    c.dot(8, 23, rgb('#ffffff'))
    return c


def neon_paw():
    """Cián neon mancs fényudvarral."""
    c = Canvas(28, 28)
    pad = c.ellipse(14, 18, 6, 5) & ~c.ellipse(14, 18, 4.4, 3.4)
    m = pad.copy()
    for (x, y) in ((6, 11), (11, 6), (17, 6), (22, 11)):
        m |= c.ellipse(x, y, 2.6, 3) & ~c.ellipse(x, y, 1.2, 1.6)
    glow(c, m, '#35d0ff', 70)
    g2 = np.zeros_like(m)
    for dx, dy in ((0, 1), (1, 0), (0, -1), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)):
        g2 |= np.roll(np.roll(m, dy, axis=0), dx, axis=1)
    c.a[g2 & ~m] = (53, 208, 255, 150)
    c.fill(m, rgb('#7fe7ff'))
    core = m & ~c.edge_of(m)
    c.fill(core, rgb('#e6fbff'))
    return c


def speaker():
    """Hangfaltorony, a tetején szundikáló cicával."""
    c = Canvas(38, 84)
    top = 12
    bevel(c, 3, top, 35, 82, BLACK)
    c.speckle(c.rect(4, top + 1, 34, 81), [rgb('#322c3a')], 0.10, seed=13)   # bevonat
    cone_r = Ramp(['#2a2530', '#3d3745', '#58506a', '#7a7090'], '#0c0a10')
    for (cy, r) in ((top + 48, 12), (top + 20, 9)):
        c.fill(c.ellipse(19, cy, r, r), BLACK[0])
        c.fill(c.ellipse(19, cy, r, r) & ~c.ellipse(19, cy, r - c.u, r - c.u), BLACK[3])   # króm gyűrű
        surround = c.ellipse(19, cy, r - 1, r - 1)
        c.ball(surround, 19 - 1, cy - 1, r, r, cone_r)
        cone = c.ellipse(19, cy, r - 2.2, r - 2.2)
        c.ball(cone, 19 + 2, cy + 2, r, r, cone_r)
        dome = c.ellipse(19, cy, r * 0.32, r * 0.32)
        c.ball(dome, 19, cy, r * 0.32, r * 0.32, cone_r)
        c.dot(19 - r * 0.15, cy - r * 0.15, rgb('#a89cc0'))
        for a in (45, 135, 225, 315):                               # csavarok
            sx, sy = 19 + (r - 0.5) * math.cos(math.radians(a)) * 1.08, cy + (r - 0.5) * math.sin(math.radians(a)) * 1.08
            c.dot(sx, sy, STEEL[2])
    tw_ = c.ellipse(19, top + 5.5, 2.5, 2.5)
    c.ball(tw_, 19, top + 5.5, 2.5, 2.5, cone_r)
    c.dot(18.5, top + 5, STEEL[3])
    # LED-csík
    for i, col in enumerate(('#3df28b', '#3df28b', '#ffd23f', '#ffd23f', '#ff4fa3')):
        led = c.rect(27, top + 9 - i * 2, 31, top + 10 - i * 2)
        c.fill(led, rgb(col)); c.hl(27, 31, top + 9 - i * 2, rgb_mix(rgb(col), (255, 255, 255, 255), 0.5))
    c.fill(c.rect(5, 82, 9, 84), BLACK[0]); c.fill(c.rect(29, 82, 33, 84), BLACK[0])
    # alvó szürke cica a tetején
    loaf = c.ellipse(20, 8.5, 10, 4.5) & c.rect(0, 0, 38, top)
    c.ball(loaf, 20, 8, 10, 5, GREYCAT)
    for x in np.arange(17, 29, 2.5):
        c.line(x, 5, x + 0.8, 7, GREYCAT[0], mask=loaf)
    cat_face(c, 11, 7, 3.8, GREYCAT, nose=rgb('#f29aa8'), closed=True)
    c.outline()
    for (zx, zy, s_) in ((25, 2, 1.2), (28, 0, 1.6)):               # zZ
        c.line(zx, zy + 1, zx + s_, zy + 1, rgb('#ffffff'))
        c.line(zx + s_, zy + 1, zx, zy + 1 + s_, rgb('#ffffff'))
        c.line(zx, zy + 1 + s_, zx + s_, zy + 1 + s_, rgb('#ffffff'))
    return c


def dj_booth():
    """DJ-pult két lemezjátszóval és mancsos előlappal."""
    c = Canvas(70, 46)
    top = 12
    bevel(c, 2, top, 68, 44, PURPLE)
    front = c.rect(3, top + 1, 67, 43)
    c.speckle(front, [rgb('#4a3388')], 0.07, seed=14)
    c.fill(c.rect(4, top + 6, 66, top + 8), rgb('#ff4fa3')); c.hl(4, 66, top + 6, rgb('#ffb0d8'))
    c.fill(c.rect(4, top + 26, 66, top + 28), rgb('#35d0ff')); c.hl(4, 66, top + 26, rgb('#b8f0ff'))
    # mancs embléma
    pm = c.ellipse(35, top + 19, 4.5, 3.6)
    for (x, y) in ((29, top + 14), (33, top + 11), (37, top + 11), (41, top + 14)):
        pm |= c.ellipse(x, y + 0.5, 1.6, 1.8)
    c.ball(pm, 33, top + 13, 9, 9, YELLOW)
    # kiegyenlítő: LED-kockákból álló oszlopok
    for i, hgt in enumerate((4, 9, 6, 11, 5)):
        for side, hh in ((8, hgt), (50, 12 - hgt)):
            x = side + i * 3
            for k in range(int(hh)):
                yb = top + 24 - k
                col = rgb('#3df28b') if k < 6 else (rgb('#ffd23f') if k < 9 else rgb('#ff4fa3'))
                c.fill(c.rect(x, yb - 1 + c.u, x + 2, yb), col)
    # asztallap
    c.fill(c.rect(0, top - 2, 70, top + 2), BLACK.line)
    c.fill(c.rect(0.5, top - 1.5, 69.5, top + 1.5), BLACK[2]); c.hl(0.5, 69.5, top - 1.5, BLACK[3]); c.hl(0.5, 69.5, top + 1, BLACK[0])
    # lemezjátszók
    for cx in (15, 55):
        c.fill(c.ellipse(cx, top - 4, 10, 2.6), BLACK[0])
        vinyl = c.ellipse(cx, top - 4.5, 9, 2)
        c.fill(vinyl, BLACK[1])
        for r in (7.5, 6, 4.5):
            c.fill(c.ellipse(cx, top - 4.5, r, r * 0.22) & ~c.ellipse(cx, top - 4.5, r - c.u, r * 0.22 - c.u), BLACK[2])
        c.fill(c.ellipse(cx, top - 4.5, 3, 0.9), rgb('#ff4fa3'))
        c.line(cx - 7, top - 5, cx - 4, top - 5.5, BLACK[3])
        c.line(cx + 8, top - 7, cx + 3, top - 4.6, STEEL[2])              # hangszedő kar
        c.fill(c.ellipse(cx + 8, top - 7, 0.8, 0.8), STEEL[3])
    bevel(c, 27, top - 9, 43, top - 2, STEEL, base=1)
    for x in (30, 34, 38):
        c.vl(x + 0.5, top - 8, top - 3, BLACK[0])
        c.fill(c.rect(x, top - 7 + (x % 3), x + 1.5, top - 6 + (x % 3)), rgb('#ff4fa3'))
    c.outline()
    return c


# ================================================================ 4. Cicagaléria

def galeria_wall():
    c = Canvas(32, 32)
    c.fill(c.rect(0, 0, 32, 32), rgb('#ece9e2'))
    rnd = random.Random(5)
    for _ in range(26):
        c.px(rnd.randint(0, 31), rnd.randint(0, 31), rgb('#e4e0d8') if rnd.random() < 0.7 else rgb('#f3f1ec'))
    return c


def galeria_window():
    dark = Ramp(['#2f333b', '#454a55', '#5f6572', '#858c9a'], '#191b20')
    c, (x0, x1, y0, y1) = env.window_base(galeria_wall(), '#d6d2c8', dark, knob='#c3cad6')
    # félig leengedett fehér roló
    c.fill(c.rect(x0 - 2, y0 - 8, x1 + 2, y0 - 3), WHITE.line)
    c.fill(c.rect(x0 - 1, y0 - 7, x1 + 1, y0 - 4), WHITE[2])
    c.fill(c.rect(x0, y0, x1, y0 + 20), rgb('#f6f4ee'))
    for y in range(y0 + 3, y0 + 20, 4):
        c.fill(c.rect(x0, y, x1, y + 1), rgb('#e2ded4'))
    c.fill(c.rect(x0, y0 + 20, x1, y0 + 22), rgb('#cfcabd'))
    mx = (x0 + x1) // 2
    c.fill(c.rect(mx, y0 + 22, mx + 1, y0 + 27), rgb('#cfcabd')); c.fill(c.rect(mx - 1, y0 + 27, mx + 2, y0 + 29), WHITE[1])
    return c


def pic_mona_cica():
    """Mona Cica: sejtelmes mosoly, összetett mancsok."""
    w, h = 36, 46
    c, (x0, y0, x1, y1) = framed(w, h, GOLD, thick=4)
    ornate(c, w, h, GOLD)
    clip = c.rect(x0, y0, x1, y1)
    cx = (x0 + x1) / 2
    # táj: zöldes, ködös ég, hegyek, kanyargó út
    for y in np.arange(y0, y1, c.u):
        t = (y - y0) / (y1 - y0)
        c.fill(c.rect(x0, y, x1, y + c.u), rgb_mix(rgb('#a9bd9f'), rgb('#5a6b4a'), min(1.0, t * 1.3)))
    c.fill(c.poly([(x0, y0 + 16), (x0 + 7, y0 + 9), (x0 + 12, y0 + 16)]) & clip, rgb('#7d9688'))
    c.fill(c.poly([(x0, y0 + 17), (x0 + 4, y0 + 13), (x0 + 9, y0 + 17)]) & clip, rgb('#6f8a7c'))
    c.fill(c.poly([(x1 - 12, y0 + 17), (x1 - 5, y0 + 8), (x1, y0 + 15), (x1, y0 + 17)]) & clip, rgb('#6f8a7c'))
    c.fill(c.curve([(x1 - 2, y0 + 30), (x1 - 6, y0 + 25), (x1 - 3, y0 + 20)], 0.8) & clip, rgb('#c9b98a'))
    canvas_texture(c, clip, seed=41, amount=0.16)
    # ruha és haj
    dress = c.ellipse(cx, y1 + 2, 13, 17) & clip
    c.ball(dress, cx, y1 - 2, 14, 18, Ramp(['#1f2a22', '#2f3d30', '#44573f', '#5f7552'], '#121a14'))
    for k in range(4):                                              # ráncok
        c.line(cx - 6 + k * 4, y1 - 12, cx - 7 + k * 4.5, y1, rgb('#1f2a22'), mask=dress)
    c.fill(c.ellipse(cx, y1 - 13, 4, 2) & dress, rgb('#d9ac78'))   # nyakkivágás
    hair = (c.ellipse(cx, y0 + 15, 9.5, 11) | c.rect(cx - 9.5, y0 + 15, cx + 9.5, y0 + 26)) & clip
    c.ball(hair, cx, y0 + 12, 12, 14, Ramp(['#20140d', '#3a2418', '#553522', '#6e4a30'], '#120a06'))
    for k in range(-3, 4, 2):
        c.line(cx + k * 2.6, y0 + 8, cx + k * 3.2, y0 + 26, rgb('#2a1a10'), mask=hair)
    cy = y0 + 15
    fur = Ramp(['#b98a5a', '#d9ac78', '#efcf9e', '#fbe6c2'], '#5e4630')
    cat_face(c, cx, cy, 6.4, fur, clip=clip, nose=rgb('#c9657c'), eye=rgb('#3a3a2a'))
    # sejtelmes mosoly
    c.polyline([(cx - 2, cy + 3.2), (cx - 1, cy + 3.7), (cx + 1, cy + 3.7), (cx + 2.2, cy + 3)], rgb('#7a4a3a'))
    # összetett mancsok
    for sx in (-1, 1):
        paw = c.ellipse(cx + sx * 2.5, y1 - 5 - (0.5 if sx < 0 else 0), 5, 2.2) & clip
        c.ball(paw, cx + sx * 2.5, y1 - 5, 5, 2.4, fur)
    for k in range(3):
        c.line(cx + 4.5 + k * 0.9, y1 - 5.8, cx + 4.6 + k * 0.9, y1 - 4.4, fur[0])
    # repedezett lakk
    for (ax, ay, bx, by) in ((x0 + 2, y0 + 6, x0 + 5, y0 + 9), (x1 - 4, y1 - 9, x1 - 1, y1 - 7)):
        c.polyline([(ax, ay), ((ax + bx) / 2 + 0.5, (ay + by) / 2), (bx, by)], (40, 30, 10, 90))
    return c


def pic_sikoly():
    """A sikoly, cicával: a tálka megint üres."""
    w, h = 32, 42
    c, (x0, y0, x1, y1) = framed(w, h, DARKWOOD, thick=3)
    clip = c.rect(x0, y0, x1, y1)
    sky = ['#ff7a2e', '#ffb03a', '#e8453c', '#ffd66b', '#d9572e']
    sea = ['#27407a', '#3a5fa8', '#1c2c56']
    # örvénylő ecsetvonások valódi képpontokban
    L = (c.Y - y0 + 2.2 * np.sin((c.X - x0) * 0.55 + (c.Y - y0) * 0.3)) / 2.4
    for i, col in enumerate(sky):
        c.fill(clip & (c.Y < y0 + 14) & ((np.floor(L).astype(int) % len(sky)) == i), rgb(col))
    L2 = (c.Y + 2.0 * np.sin((c.X - x0) * 0.4 + c.Y * 0.5)) / 3
    for i, col in enumerate(sea):
        c.fill(clip & (c.Y >= y0 + 14) & ((np.floor(L2).astype(int) % 3) == i), rgb(col))
    # ecsetvonás-irányú csíkok
    stroke = (np.abs(np.sin((c.Y - y0) * 2.2 + 2.2 * np.sin((c.X - x0) * 0.55))) < 0.12) & clip
    a = c.a.astype(np.int16); a[stroke, :3] -= 22; c.a[:] = np.clip(a, 0, 255).astype(np.uint8)
    # híd
    bridge = c.poly([(x0, y0 + 20), (x1, y1 - 3), (x1, y1), (x0, y1)]) & clip
    c.fill(bridge, rgb('#7a4f2a'))
    for k in np.arange(0, 40, 2.5):
        c.fill(c.poly([(x0, y0 + 24 + k), (x1, y1 + k), (x1, y1 + k + 0.6), (x0, y0 + 24.6 + k)]) & bridge, rgb('#5a3a20'))
    rail = c.poly([(x0, y0 + 16), (x1, y1 - 8), (x1, y1 - 6), (x0, y0 + 18)]) & clip
    c.fill(rail, rgb('#a87644')); c.fill(c.edge_of(rail, ((0, -1),)), rgb('#d9a46a'))
    # a sikoltó cica
    cx, cy = (x0 + x1) / 2 + 1, y0 + 20
    robe = c.curve([(cx, cy + 4), (cx - 1, cy + 10), (cx + 1, y1 + 2)], 4.5, 5.5) & clip
    c.fill(robe, rgb('#1a1a24'))
    c.fill(c.edge_of(robe, ((-1, 0),)), rgb('#2c2c3c'))
    pale = Ramp(['#8f9a78', '#b9c49a', '#dfe6bf', '#f4f7dc'], '#4a5238')
    cat_face(c, cx, cy, 5.2, pale, clip=clip, nose=None, eye=rgb('#2b2b20'))
    mouth = c.ellipse(cx, cy + 2.8, 1.3, 2.0) & clip
    c.fill(mouth, rgb('#2b1b1f')); c.fill(c.ellipse(cx, cy + 4, 0.8, 0.6) & mouth, rgb('#c96a7a'))
    for sx in (-1, 1):
        paw = c.ellipse(cx + sx * 5, cy + 2, 1.6, 2.8) & clip
        c.ball(paw, cx + sx * 5, cy + 2, 1.6, 2.8, pale)
    # két apró alak a hídon és az üres tál
    bowl = c.ellipse(x0 + 4, y1 - 2.5, 2.2, 1.0) & clip
    c.fill(bowl, rgb('#c8323c')); c.hl(x0 + 2.5, x0 + 5.5, y1 - 3.2, rgb('#ff9a94'))
    return c


def pic_gyongy():
    """Cica gyöngy fülbevalóval."""
    w, h = 32, 40
    c, (x0, y0, x1, y1) = framed(w, h, GOLD, thick=4)
    ornate(c, w, h, GOLD)
    clip = c.rect(x0, y0, x1, y1)
    c.fill(clip, rgb('#15171c'))
    c.fill(c.ellipse(x0 + 4, y0 + 6, 10, 12) & clip, rgb('#1c1f26'))     # halvány fény balról
    canvas_texture(c, clip, seed=43, amount=0.08)
    cx, cy = (x0 + x1) / 2 - 1, y0 + 14
    # váll (barna kabát) fehér gallérral
    sh = c.ellipse(cx + 1, y1 + 3, 11, 11) & clip
    c.ball(sh, cx + 1, y1, 12, 12, Ramp(['#5a3a14', '#86601f', '#b3872c', '#d9b24a'], '#2f1c0d'))
    col = c.ellipse(cx + 1, y1 - 8, 3.5, 1.5) & clip
    c.ball(col, cx, y1 - 9, 4, 2, WHITE)
    cat_face(c, cx, cy, 7, GINGER, clip=clip, muzzle=CREAMFUR, eye=rgb('#2a2a2a'))
    # kék turbán redőkkel és lelógó sárga kendő
    turban = (c.ellipse(cx, cy - 4.5, 8.2, 5.2) & c.rect(x0, y0, x1, cy - 2)) & clip
    c.ball(turban, cx, cy - 5, 9, 6, BLUE)
    for k in range(3):
        c.polyline([(cx - 7 + k, cy - 3 - k * 1.5), (cx - 1, cy - 6 - k * 1.2), (cx + 6, cy - 4.5 - k * 1.5)], BLUE[1], mask=turban)
    scarf = c.poly([(cx + 6, cy - 6), (cx + 10, cy - 4), (cx + 9, cy + 9), (cx + 6, cy + 7)]) & clip
    c.ball(scarf, cx + 6, cy - 4, 6, 12, YELLOW)
    c.line(cx + 8, cy - 4, cx + 8, cy + 8, YELLOW[1], mask=scarf)
    # a gyöngy: csillanás, tükröződő gallér alul
    pearl = c.ellipse(cx - 6, cy + 5.5, 1.1, 1.3)
    c.ball(pearl, cx - 6.4, cy + 5, 1.6, 1.6, Ramp(['#8d95a4', '#c3cad6', '#e8ecf2', '#ffffff'], '#3a3f4a'))
    c.dot(cx - 6.5, cy + 5, rgb('#ffffff'))
    c.dot(cx - 6, cy + 6.5, rgb('#f6f4ee'))
    return c


def security_camera():
    """Biztonsági kamera: a műkincseket karmolás ellen őrzi."""
    c = Canvas(30, 22)
    plate = c.rect(2, 1, 8, 5)
    c.ball(plate, 4, 2, 6, 4, STEEL)
    c.dot(3, 2, STEEL[0]); c.dot(7, 2, STEEL[0]); c.dot(3, 4, STEEL[0]); c.dot(7, 4, STEEL[0])
    arm = c.curve([(5, 4), (8, 9), (13, 11)], 1.4)
    c.ball(arm, 6, 6, 6, 6, STEEL)
    body = c.poly([(8, 9), (25, 12), (24, 19), (7, 16)])
    c.fill(body, WHITE[2])
    c.fill(c.poly([(8, 9), (25, 12), (25, 13.5), (8, 10.5)]), WHITE[3])
    c.fill(c.poly([(7, 15), (24, 18), (24, 19), (7, 16)]), WHITE[0])
    for k in range(3):                                              # hűtőbordák
        c.line(10 + k * 2, 12.5 + k * 0.3, 10.5 + k * 2, 15 + k * 0.3, WHITE[1])
    hood = c.poly([(22, 11), (28, 12), (27, 20), (21, 19)])
    c.ball(hood, 22, 12, 8, 8, BLACK)
    lens = c.ellipse(25, 15.5, 2, 2.6)
    c.ball(lens, 24.5, 15, 2.2, 2.8, BLUE)
    c.fill(c.ellipse(25.2, 15.8, 0.9, 1.2), INK)
    c.dot(24.5, 14.5, rgb('#ffffff'))
    c.fill(c.ellipse(11.5, 12.5, 0.8, 0.8), rgb('#ff3b3b')); c.dot(11, 12, rgb('#ffd0d0'))
    c.outline()
    c.a[(c.a[:, :, 3] == 0) & c.ellipse(11.5, 12.5, 2.0, 2.0)] = (255, 60, 60, 60)
    return c


def no_scratch_sign():
    """Tiltótábla: karmolni tilos!"""
    c = Canvas(24, 24)
    disc = c.ellipse(12, 12, 10.5, 10.5)
    c.ball(disc, 10, 10, 13, 13, Ramp(['#d9d6cc', '#ece9e0', '#f6f4ee', '#ffffff'], '#7a776c'), thr=(0.2, 0.4, 0.8))
    ring = disc & ~c.ellipse(12, 12, 8.2, 8.2)
    c.ball(ring, 9, 9, 14, 14, RED)
    # mancs, karmokkal
    paw = c.ellipse(12, 14, 3.4, 2.8)
    for (x, y) in ((7.5, 10.5), (10.5, 8), (13.5, 8), (16.5, 10.5)):
        paw |= c.ellipse(x, y, 1.4, 1.6)
        c.line(x, y - 1.6, x + (0.5 if x > 12 else -0.5), y - 2.6, INK)
    c.fill(paw, INK)
    c.fill(c.edge_of(paw, ((0, -1),)), BLACK[3])
    slash = c.poly([(5, 17), (17, 5), (19, 7), (7, 19)]) & disc
    c.fill(slash, RED[1]); c.fill(c.edge_of(slash, ((0, -1), (-1, 0))), RED[2])
    c.outline()
    c.dot(6, 7, rgb('#ffffff')); c.dot(6.5, 6.5, rgb('#ffffff'))
    return c


def bust():
    """Márvány cicamellszobor talapzaton, babérkoszorúval."""
    c = Canvas(34, 84)
    marble = Ramp(['#a9afba', '#cfd4dc', '#eceff3', '#ffffff'], '#5b6270')
    vein = rgb('#b8bec8')
    # talapzat
    bevel(c, 5, 44, 29, 80, marble)
    col = c.rect(5.5, 44.5, 28.5, 79.5)
    c.tube(col, 17, 44, 17, 80, 12, marble, thr=(0.2, 0.42, 0.85))
    bevel(c, 2, 78, 32, 83, marble)
    bevel(c, 3, 40, 31, 46, marble)
    for pts in (((9, 50), (11, 55), (10, 60), (13, 66)), ((21, 58), (23, 62), (22, 70)), ((12, 69), (15, 73), (14, 77))):
        c.polyline(pts, vein)
    plq = c.rect(10, 54, 24, 60)
    bevel(c, 10, 54, 24, 60, GOLD)
    for x in np.arange(12, 22, 1):
        c.dot(x, 56.5 + (0.5 if int(x) % 2 else 0), GOLD[0])
    c.hl(12, 20, 58, GOLD[0])
    # mellszobor
    sh = c.ellipse(17, 40, 11, 9) & c.rect(0, 0, 34, 40)
    c.ball(sh, 17, 38, 12, 10, marble)
    neck = c.rect(13, 25, 21, 33)
    c.tube(neck, 17, 25, 17, 33, 4, marble)
    cat_face(c, 17, 18, 8.5, marble, eye=marble[1], nose=marble[1], whiskers=False)
    for sx in (-1, 1):                                              # vak szobor-szemek
        c.fill(c.ellipse(17 + sx * 8.5 * 0.42, 17.8, 1.0, 1.3), marble[1])
        c.dot(17 + sx * 8.5 * 0.42 - 0.5, 17.3, marble[3])
    # babérkoszorú: levélpárok
    for (x, y, a) in ((9, 13, 2.2), (11, 11, 2.6), (13.5, 10, 2.9), (20.5, 10, 0.25), (23, 11, 0.55), (25, 13, 0.9), (8, 16, 1.9), (26, 16, 1.2)):
        leaf = c.ellipse(x, y, 1.6, 0.8, a)
        c.ball(leaf, x, y, 1.6, 0.8, GREEN, ang=a)
    c.outline()
    return c


def velvet_rope():
    """Bársonykordon két rézoszloppal."""
    c = Canvas(74, 40)
    pts = [(7, 9), (20, 19), (37, 23), (54, 19), (67, 9)]
    rope = c.curve(pts, 1.8)
    c.ball(rope, 37, 10, 40, 16, RED)
    # bársony fénye: csavart sodrás
    for t in np.arange(0, 1, 0.025):
        i = min(3, int(t * 4)); f = t * 4 - i
        x = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f
        y = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f
        c.line(x - 0.6, y - 1.2, x + 0.6, y + 1.2, RED[0], mask=rope)
    c.fill(c.edge_of(rope, ((0, -1),)), RED[3])
    c.fill(c.edge_of(rope, ((0, 1),)), RED[0])
    for x in (7, 67):
        post = c.rect(x - 2, 8, x + 2, 35)
        c.tube(post, x, 8, x, 35, 2.4, GOLD)
        b = c.ellipse(x, 5, 3.4, 3.4)
        c.ball(b, x, 5, 3.4, 3.4, GOLD)
        c.dot(x - 1.5, 3.5, rgb('#fff6c8'))
        base = c.ellipse(x, 36.5, 6, 2.6)
        c.ball(base, x, 36, 6, 3, GOLD)
        ring = c.rect(x - 3, 10, x + 3, 12)
        c.tube(ring, x, 10, x, 12, 3, GOLD)
        c.hl(x - 3, x + 3, 11, GOLD[0])
        c.vl(x - 1, 13, 34, GOLD[3])
    c.outline()
    return c


# ================================================================ 5. Állatorvosi rendelő

def rendelo_wall():
    """Mentazöld csempe, néhol mancsos és keresztes csempével (64x64)."""
    c = tile_grid('#d9f1e8', '#eefaf5', '#cdeade', '#b4dccd')
    m = rgb('#a5dcc8')
    for (x, y) in ((21, 4), (53, 36)):
        c.pxs([(x, y + 2), (x + 1, y + 2), (x + 2, y + 2), (x, y + 3), (x + 1, y + 3), (x + 2, y + 3), (x + 1, y + 4), (x - 1, y + 1), (x + 1, y), (x + 3, y + 1)], m)
    for (x, y) in ((6, 37), (38, 53)):
        c.fill(c.rect(x, y, x + 2, y + 6), m); c.fill(c.rect(x - 2, y + 2, x + 4, y + 4), m)
    return c


def rendelo_window():
    c, (x0, x1, y0, y1) = env.window_base(rendelo_wall(), '#b9dccd', WHITE, knob='#6f7684')
    # reluxa: lamellák, köztük kilátni
    c.fill(c.rect(x0 - 2, y0 - 7, x1 + 2, y0 - 2), WHITE.line)
    c.fill(c.rect(x0 - 1, y0 - 6, x1 + 1, y0 - 3), WHITE[2])
    for y in range(y0, y0 + 52, 4):
        c.fill(c.rect(x0, y, x1, y + 3), rgb('#f4f8f6'))
        c.fill(c.rect(x0, y + 2, x1, y + 3), rgb('#cfe0d9'))
        c.a[y + 3, x0:x1] = (120, 160, 170, 150)
    # egy elgörbült lamella (valaki kikukucskált)
    c.a[y0 + 32:y0 + 35, x0 + 36:x0 + 48] = (190, 225, 245, 46)
    c.fill(c.rect(x0 + 36, y0 + 35, x0 + 48, y0 + 36), rgb('#cfe0d9'))
    c.fill(c.rect(x0 + 35, y0 + 32, x0 + 36, y0 + 35), rgb('#cfe0d9')); c.fill(c.rect(x0 + 48, y0 + 32, x0 + 49, y0 + 35), rgb('#cfe0d9'))
    c.fill(c.rect(x1 - 4, y0, x1 - 3, y0 + 62), rgb('#b9c9c2')); c.fill(c.rect(x1 - 5, y0 + 62, x1 - 2, y0 + 65), WHITE[1])
    return c


def pic_eye_chart():
    """Látásvizsgáló tábla, betűk helyett egyre kisebb halakkal."""
    c, (x0, y0, x1, y1) = framed(30, 46, BLACK, thick=1)
    paper = rgb('#fbfaf5')
    c.fill(c.rect(x0, y0, x1, y1), paper)
    cx = (x0 + x1) / 2
    for (n, size, gap, y) in ((1, 13, 0, y0 + 6), (2, 9, 4, y0 + 15), (3, 6, 3, y0 + 22), (4, 4, 2, y0 + 28)):
        total = n * size + (n - 1) * gap
        for k in range(n):
            fish(c, cx - total / 2 + k * (size + gap), y, size, INK, eye=paper)
    for x in np.arange(x0 + 4, x1 - 4, 2):                        # egyre apróbb sorok
        c.fill(c.rect(x, y0 + 32, x + 1.5, y0 + 33), INK)
    c.fill(c.rect(x0 + 3, y0 + 35, x1 - 3, y0 + 35.5), RED[1])
    for x in np.arange(x0 + 5, x1 - 4, 1.5):
        c.dot(x, y0 + 37.5, INK); c.dot(x + 0.5, y0 + 37.5, INK)
    for x in np.arange(x0 + 6, x1 - 5, 1):
        c.dot(x, y0 + 39.5, INK)
    c.fill(c.rect(x0 + 3, y1 - 3, x1 - 3, y1 - 2.5), GREEN[2])
    c.fill(c.rect(x0, y1 - 1, x1, y1), rgb('#e6e3d8'))
    return c


def pic_cone():
    """Plakát: a szégyentölcsér nem a világ vége."""
    c, (x0, y0, x1, y1) = framed(34, 38, WHITE, thick=2)
    clip = c.rect(x0, y0, x1, y1)
    c.fill(clip, rgb('#bfe3f2'))
    for (bx, by) in ((x0 + 4, y0 + 4), (x1 - 6, y0 + 3), (x0 + 3, y1 - 12)):
        c.fill(c.ellipse(bx, by, 2.5, 1.2) | c.ellipse(bx + 1.5, by - 0.6, 1.6, 1.2), rgb('#e6f4fa'))
    c.fill(c.rect(x0, y1 - 7, x1, y1), rgb('#8cc7e0'))
    c.hl(x0, x1, y1 - 7, rgb('#a9d6ea'))
    cx, cy = (x0 + x1) / 2, y0 + 17
    cone = c.poly([(cx - 14, cy - 13), (cx + 14, cy - 13), (cx + 7, cy + 7), (cx - 7, cy + 7)]) & clip
    c.fill(cone, rgb('#f6f8fb'))
    for k in range(-3, 4):                                          # műanyag redők
        c.line(cx + k * 3.8, cy - 13, cx + k * 1.8, cy + 7, rgb('#dfe5ee'), mask=cone)
    c.fill(c.edge_of(cone), rgb('#9aa6b8'))
    c.fill(c.poly([(cx - 11, cy - 11), (cx - 8, cy - 11), (cx - 4, cy + 5), (cx - 6, cy + 5)]) & clip, rgb('#ffffff'))
    cat_face(c, cx, cy, 6.5, GREYCAT, clip=clip, eye=rgb('#c8f25a'))
    for sx in (-1, 1):
        c.vl(cx + sx * 6.5 * 0.42, cy - 0.6, cy + 0.6, INK)
        c.line(cx + sx * 4.2, cy - 2.6, cx + sx * 1.6, cy - 1.6, GREYCAT.line)   # morcos szemöldök
    heart(c, x1 - 9, y1 - 8, RED[2], RED[3])
    return c


def pic_nine_lives():
    """9 ÉLET: a szívecskékből kettő már elhasználva."""
    c, (x0, y0, x1, y1) = framed(34, 42, STEEL, thick=2)
    c.fill(c.rect(x0, y0, x1, y1), rgb('#fbfaf5'))
    tw = text_w('9 ÉLET')
    text(c, (x0 + x1 - tw) / 2, y0 + 4, '9 ÉLET', INK)
    c.fill(c.rect(x0 + 2, y0 + 9.5, x1 - 2, y0 + 10), MINT[1])
    for k in range(9):
        hx = x0 + 2 + (k % 3) * 9
        hy = y0 + 13 + (k // 3) * 7.5
        if k < 7:
            heart(c, hx, hy, RED[2], RED[3])
        else:
            heart(c, hx, hy, rgb('#c9cdd6'))
            c.line(hx + 1, hy + 0.5, hx + 6, hy + 5, INK); c.line(hx + 1.5, hy + 0.5, hx + 6.5, hy + 5, INK)
            c.line(hx + 6, hy + 0.5, hx + 1, hy + 5, INK); c.line(hx + 6.5, hy + 0.5, hx + 1.5, hy + 5, INK)
    return c


def first_aid():
    """Fali gyógyszerszekrény zöld kereszttel és mancstapasszal."""
    c = Canvas(34, 32)
    bevel(c, 1, 1, 33, 31, WHITE)
    door = c.rect(1.5, 1.5, 32.5, 30.5)
    c.tube(door, 17, 1, 17, 31, 16, Ramp(['#d0d5de', '#e6e9ef', '#f4f6f9', '#ffffff'], '#5b6270'), thr=(0.2, 0.45, 0.85))
    c.fill(c.rect(16.5, 1.5, 17.5, 30.5), WHITE[0]); c.vl(17.5, 1.5, 30.5, WHITE[3])
    cross = c.rect(6, 8, 12, 22) | c.rect(2, 12, 16, 18)
    c.fill(cross, GREEN[2])
    c.fill(c.edge_of(cross, ((0, -1), (-1, 0))), GREEN[3])
    c.fill(c.edge_of(cross, ((0, 1), (1, 0))), GREEN[1])
    for hx in (14.5, 19.5):                                         # fogantyúk
        c.fill(c.rect(hx, 13.5, hx + 0.5, 17.5), STEEL[0]); c.vl(hx - 0.5, 13.5, 17.5, STEEL[3])
    # ragtapasz mancsmintával
    band = c.poly([(21, 20), (29, 9), (32, 11), (24, 22)])
    c.fill(band, rgb('#efcf9e'))
    for t in np.arange(0.1, 1, 0.15):
        c.dot(21.5 + 8 * t, 20 - 10 * t + 0.6, rgb('#d9b07a'))
    pad = c.poly([(24, 16), (27, 12), (30, 14), (27, 18)])
    c.fill(pad, rgb('#fbe6c2'))
    c.fill(c.ellipse(27, 15.3, 1.0, 0.8), PINK[2])
    for (x, y) in ((25.8, 14), (27, 13.4), (28.2, 14)):
        c.dot(x, y, PINK[2])
    c.outline()
    return c


def treat_dispenser():
    """Jutalomfalat-adagoló a bátor pácienseknek."""
    c = Canvas(24, 40)
    bevel(c, 6, 1, 18, 6, BLUE)
    tube = c.rect(5, 6, 19, 28)
    c.fill(tube, rgb('#d8eef5'))
    rnd = random.Random(9)
    for y in np.arange(11, 28, 1.5):
        for x in np.arange(6.5, 17.5, 1.8):
            xx = x + rnd.uniform(0, 0.5)
            col = rgb('#bf7a2c') if rnd.random() < 0.5 else rgb('#e3a443')
            c.fill(c.ellipse(xx, y, 0.9, 0.7), col)
            c.dot(xx - 0.4, y - 0.4, rgb('#f6cd7a'))
    c.fill(c.rect(5, 6, 6, 28), (242, 251, 255, 200)); c.vl(6.5, 7, 27, (255, 255, 255, 160))
    c.fill(c.rect(18, 6, 19, 28), (169, 207, 220, 220))
    neck = c.poly([(5, 28), (19, 28), (15, 34), (9, 34)])
    c.ball(neck, 9, 28, 12, 8, BLUE)
    c.fill(c.rect(9, 34, 15, 37), BLUE[1]); c.hl(9, 15, 34, BLUE[3])
    c.fill(c.rect(10, 37, 14, 38), STEEL[2])
    hr = c.ellipse(12, 17.5, 4.5, 4.2)
    c.fill(hr, rgb('#ffffff'))
    heart(c, 8.5, 14.5, RED[2], RED[3])
    c.outline()
    c.fill(c.ellipse(12, 39.2, 0.9, 0.6), rgb('#e3a443'))
    return c


def exam_table():
    """Vizsgálóasztal mérleggel; a mérleg mindig túl sokat mutat."""
    c = Canvas(70, 52)
    top = 20
    c.fill(c.rect(2, top, 68, top + 4), STEEL.line)
    slab = c.rect(2.5, top + 0.5, 67.5, top + 3.5)
    c.tube(slab, 2, top + 2, 68, top + 2, 1.5, STEEL)
    pad = c.rect(4, top - 2, 66, top)
    c.fill(pad, MINT[2]); c.hl(4, 66, top - 2, MINT[3]); c.hl(4, 66, top - 0.5, MINT[1])
    for x in np.arange(8, 66, 6):
        c.vl(x, top - 1.5, top - 0.5, MINT[1])
    # papírtekercs a pad végén
    roll = c.rect(4, top - 2.5, 14, top - 1.5)
    c.fill(roll, rgb('#ffffff')); c.hl(4, 14, top - 1.5, rgb('#dfe3ea'))
    for x in (7, 60):
        leg = c.rect(x, top + 4, x + 3, 48)
        c.tube(leg, x + 1.5, top + 4, x + 1.5, 48, 1.8, STEEL)
        wheel = c.ellipse(x + 1.5, 49.5, 2.4, 2.4)
        c.ball(wheel, x + 1.5, 49.5, 2.4, 2.4, BLACK)
        c.fill(c.ellipse(x + 1.5, 49.5, 0.7, 0.7), STEEL[2])
    shelf = c.rect(9, top + 18, 61, top + 21)
    c.tube(shelf, 9, top + 19.5, 61, top + 19.5, 1.5, STEEL)
    # doboz az alsó polcon
    bevel(c, 16, top + 9, 30, top + 18, WHITE)
    cr = c.rect(21, top + 11, 25, top + 16) | c.rect(19, top + 12.5, 27, top + 14.5)
    c.fill(cr, GREEN[2]); c.fill(c.edge_of(cr, ((0, -1), (-1, 0))), GREEN[3])
    # mérleg
    bevel(c, 12, top - 7, 40, top - 2, WHITE)
    c.fill(c.rect(10, top - 9, 42, top - 7), STEEL[2]); c.hl(10, 42, top - 9, STEEL[3]); c.hl(10, 42, top - 7.5, STEEL[0])
    for x in np.arange(13, 40, 1.5):                                # csúszásgátló bordák
        c.dot(x, top - 8, STEEL[1])
    bevel(c, 44, top - 12, 60, top - 2, BLACK)
    scr = c.rect(45.5, top - 10.5, 58.5, top - 3.5)
    c.fill(scr, rgb('#0f2a14'))
    text(c, 46.5, top - 9.5, '9.9', rgb('#8de36a'))
    # fonendoszkóp az asztal sarkán
    st = c.curve([(63, top - 1), (66, top + 6), (64, top + 13)], 0.8)
    c.fill(st, BLACK[2]); c.fill(c.edge_of(st, ((-1, 0),)), BLACK[3])
    bell = c.ellipse(64, top + 14.5, 2, 2)
    c.ball(bell, 64, top + 14.5, 2, 2, STEEL)
    c.outline()
    return c


def carrier():
    """Macskahordozó: bentről két gyanakvó szem figyel."""
    c = Canvas(46, 38)
    box = c.rect(3, 9, 43, 35) & ~c.rect(3, 9, 3.5, 9.5) & ~c.rect(42.5, 9, 43, 9.5)
    c.ball(box, 18, 6, 40, 40, BLUE, thr=(0.3, 0.5, 0.85))
    c.fill(c.rect(3, 20, 43, 21), BLUE[1]); c.hl(3, 43, 21, BLUE[3])      # két fél illesztése
    for x in (6, 40):
        c.fill(c.ellipse(x, 20.5, 0.8, 0.8), STEEL[1]); c.dot(x - 0.5, 20, STEEL[3])
    c.fill(c.rect(3, 31, 43, 35), BLUE[1]); c.hl(3, 43, 31, BLUE[0])
    # fogantyú
    hm = c.rect(15, 3, 31, 6) | c.rect(15, 5, 18, 9) | c.rect(28, 5, 31, 9)
    c.ball(hm, 20, 2, 18, 8, BLACK)
    c.hl(18, 28, 5.5, BLACK[0])
    # rácsos ajtó
    c.fill(c.rect(8, 13, 30, 31), INK)
    c.fill(c.rect(9, 14, 29, 30), rgb('#14101a'))
    # gyanakvó szemek, résnyire húzva
    for ex in (15.5, 22.5):
        e = c.ellipse(ex, 22, 1.8, 1.1)
        c.fill(e, rgb('#d7f25a'))
        c.vl(ex, 21, 23, INK)
        c.hl(ex - 2, ex + 2, 20.6, rgb('#14101a'))
        c.dot(ex - 0.8, 21.5, rgb('#f6ffc8'))
    for x in range(12, 29, 4):
        bar = c.rect(x, 14, x + 1, 30)
        c.fill(bar, STEEL[2]); c.vl(x, 14, 30, STEEL[3])
    for y in (17, 25):
        c.fill(c.rect(9, y, 29, y + 1), STEEL[2]); c.hl(9, 29, y, STEEL[3])
    # szellőzők és matrica
    for y in (14, 16.5):
        c.fill(c.rect(34, y, 40, y + 1), BLUE[0]); c.hl(34, 40, y + 1, BLUE[3])
    heart(c, 33, 23, RED[2], RED[3])
    c.outline()
    return c


# ================================================================ összeállítás

def nagyi():
    return {'wall': lambda: env.wallpaper_tile(), 'baseboard': lambda: env.baseboard_tile(), 'window': lambda: env.window_block(),
            'pic': [lambda: pic_fishbone(), lambda: pic_cat_portrait(), lambda: pic_yarn()],
            'decor': [lambda: wall_shelf(), lambda: cuckoo_clock()], 'furn': [lambda: radiator(), lambda: armchair()]}


def konyha():
    return {'wall': lambda: konyha_wall(), 'baseboard': lambda: baseboard(Ramp(['#234a8a', '#3672c4', '#4f86d0', '#7fb0ea'], '#152a52')),
            'window': lambda: konyha_window(),
            'pic': [lambda: pic_tuna_cans(), lambda: pic_still_life(), lambda: pic_menu_board()],
            'decor': [lambda: jar_shelf(), lambda: utensil_rack()], 'furn': [lambda: fridge(), lambda: stove()]}


def disco():
    return {'wall': lambda: disco_wall(), 'baseboard': lambda: baseboard(BLACK, stripe='#ff4fa3'), 'window': lambda: disco_window(),
            'pic': [lambda: pic_dj(), lambda: pic_gold_record(), lambda: neon_miau()],
            'decor': [lambda: disco_ball(), lambda: neon_paw()], 'furn': [lambda: speaker(), lambda: dj_booth()]}


def galeria():
    return {'wall': lambda: galeria_wall(), 'baseboard': lambda: baseboard(WHITE), 'window': lambda: galeria_window(),
            'pic': [lambda: pic_mona_cica(), lambda: pic_sikoly(), lambda: pic_gyongy()],
            'decor': [lambda: security_camera(), lambda: no_scratch_sign()], 'furn': [lambda: bust(), lambda: velvet_rope()]}


def rendelo():
    return {'wall': lambda: rendelo_wall(), 'baseboard': lambda: baseboard(MINT), 'window': lambda: rendelo_window(),
            'pic': [lambda: pic_eye_chart(), lambda: pic_cone(), lambda: pic_nine_lives()],
            'decor': [lambda: first_aid(), lambda: treat_dispenser()], 'furn': [lambda: exam_table(), lambda: carrier()]}


OBJECT_SCALE = 2   # a szobatárgyak felbontásszorzója (lásd px.scaled)

THEMES = {'nagyi': nagyi, 'konyha': konyha, 'disco': disco, 'galeria': galeria, 'rendelo': rendelo}

# A mennyezetről, a faltól messzebb lógó díszek (ezek árnyéka nagyobb és lágyabb).
# A játékban a zones.gd "hang" listája mondja meg, melyik dísz lóg; a kamera
# is ott van, de az a fal és a mennyezet sarkába van szerelve, ezért közeli árnyékot kap.
FAR_HANGING = {('disco', 0)}
# (téma, fajta, sorszám): a falba süllyedő dolgok (pl. lehullott vakolat), amelyek nem vetnek árnyékot
FLAT = set()


def build_all():
    """{téma: {fájlnév: Canvas vagy PIL kép}}"""
    import shadows
    out = {}
    for tid, fn in THEMES.items():
        t = fn()
        files = {'wall.png': t['wall'](), 'baseboard.png': t['baseboard'](), 'window.png': t['window']()}
        # A tárgyak (képek, fali díszek, bútorok) kétszeres felbontásban
        # készülnek, hogy a szobához és a cicához képest életszerű méretűek
        # legyenek, és a részleteik a nagyobb mérethez illő, valódi
        # képpontokból álljanak. A fal, a lábazat és az ablak marad 1x.
        # Mindegyik tárgy mellé valósághű árnyékkép is készül (<név>_sh.png).
        with scaled(OBJECT_SCALE):
            for key in ('pic', 'decor', 'furn', 'board'):
                for i, make in enumerate(t.get(key, [])):
                    cv = make()
                    files[f'{key}{i}.png'] = cv
                    kind = {'pic': 'pic', 'decor': 'decor', 'furn': 'furn', 'board': 'pic'}[key]
                    if (tid, i) in FAR_HANGING and key == 'decor':
                        kind = 'hang'
                    sh = shadows.wall_shadow(cv.image(), kind)
                    if (tid, key, i) in FLAT:
                        sh = Image.new('RGBA', sh.size, (255, 255, 255, 0))
                    files[f'{key}{i}_sh.png'] = sh
        out[tid] = files
    return out
