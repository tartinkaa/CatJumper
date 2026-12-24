"""A felső emeletek szobái (5–10. emelet): cica-konditerem, cicaiskola,
kísérleti patkánynevelde, kísérleti labor, romos játszóház és a paszuly
által szétrombolt lakás.

Ugyanazt adják, mint a themes.py szobái (wall, baseboard, window, 3 kép,
2 fali dísz, 2 bútor), és a themes.THEMES táblába iratkoznak fel, így a
themes.build_all() ezeket is elkészíti az árnyékukkal együtt.

A fal itt 384 képpont magas (egy teljes emelet), ezért lehet alul lábazati
sáv, felül szegély; a középső harmada kerül az ablakok mögé. A 8. emelettől
a paszuly (bean.py) indái mindenhol megjelennek.
"""
import math
import numpy as np
from px import Canvas, Ramp, RampScope, rgb
import env
import bean as B
import themes as T
from themes import bevel, framed, text, text_w, fish, heart, cat_face, glow, baseboard
from themes import GOLD, DARKWOOD, STEEL, WHITE, BLACK, GINGER, CREAMFUR, GREYCAT, RED, BLUE, GREEN, PINK, YELLOW, INK
from env import WOOD

_scope = RampScope()

# ---------------------------------------------------------------- betűk
# a themes.py 5x7-es betűkészletének kiegészítése (csak új jelek kerülnek bele)
T.FONT7.update({
    'F': ['11111', '10000', '10000', '11110', '10000', '10000', '10000'],
    'G': ['01110', '10001', '10000', '10111', '10001', '10001', '01111'],
    'H': ['10001', '10001', '10001', '11111', '10001', '10001', '10001'],
    'K': ['10001', '10010', '10100', '11000', '10100', '10010', '10001'],
    'P': ['11110', '10001', '10001', '11110', '10000', '10000', '10000'],
    'R': ['11110', '10001', '10001', '11110', '10100', '10010', '10001'],
    'S': ['01111', '10000', '10000', '01110', '00001', '00001', '11110'],
    'V': ['10001', '10001', '10001', '10001', '10001', '01010', '00100'],
    'X': ['10001', '10001', '01010', '00100', '01010', '10001', '10001'],
    'Y': ['10001', '10001', '01010', '00100', '00100', '00100', '00100'],
    'Z': ['11111', '00001', '00010', '00100', '01000', '10000', '11111'],
    '0': ['01110', '10001', '10011', '10101', '11001', '10001', '01110'],
    '1': ['00100', '01100', '00100', '00100', '00100', '00100', '01110'],
    '2': ['01110', '10001', '00001', '00010', '00100', '01000', '11111'],
    '3': ['11110', '00001', '00001', '01110', '00001', '00001', '11110'],
    '4': ['00010', '00110', '01010', '10010', '11111', '00010', '00010'],
    '5': ['11111', '10000', '11110', '00001', '00001', '10001', '01110'],
    '6': ['00110', '01000', '10000', '11110', '10001', '10001', '01110'],
    '7': ['11111', '00001', '00010', '00100', '01000', '01000', '01000'],
    '8': ['01110', '10001', '10001', '01110', '10001', '10001', '01110'],
    '+': ['00000', '00100', '00100', '11111', '00100', '00100', '00000'],
    '=': ['00000', '00000', '11111', '00000', '11111', '00000', '00000'],
    '!': ['1', '1', '1', '1', '1', '0', '1'],
    '?': ['01110', '10001', '00001', '00010', '00100', '00000', '00100'],
    '-': ['000', '000', '000', '111', '000', '000', '000'],
})
T.ACCENT.update({'Á': ('A', 'acute'), 'Í': ('I', 'acute'), 'Ó': ('O', 'acute'), 'Ö': ('O', 'uml')})

SLATE = Ramp(['#2c3442', '#3f4a5c', '#56637a', '#7a8aa3'], '#171c25')
ORANGE = Ramp(['#b3561a', '#e07a22', '#f59a3c', '#ffc27a'], '#5e2a0a')
TEAL = Ramp(['#1f6e72', '#2f9a96', '#55c2b4', '#96e6d2'], '#0f3d40')
CHALK = Ramp(['#1f4a38', '#2c6349', '#3b7d5c', '#56997a'], '#12301f')
CHEESE = Ramp(['#c98a1a', '#eab02e', '#f9d24c', '#fff0a0'], '#7a4f0a')
RATFUR = Ramp(['#b9b3b8', '#dcd7db', '#f3f0f2', '#ffffff'], '#6a6068')
RATPINK = Ramp(['#c9788e', '#eb9fb0', '#f9c3cf', '#ffe1e8'], '#7a3f50')
LABWHITE = Ramp(['#aeb9c4', '#d3dbe3', '#eef2f6', '#ffffff'], '#56616e')
TOXIC = Ramp(['#2f8a1f', '#55b82c', '#8ee04a', '#d2ff8a'], '#174d10')
PLASTER = Ramp(['#a39a8a', '#c4bba9', '#ded6c4', '#f1eadb'], '#5d564a')
BRICK = Ramp(['#7a2f22', '#a4432f', '#c65d3f', '#e0835c'], '#3d1711')
GLASSC = (190, 225, 245, 46)


# ---------------------------------------------------------------- segédek

def shade(col, f):
    """Sötétítés (f < 1) vagy világosítás (f > 1)."""
    if f <= 1:
        return tuple(int(col[i] * f) for i in range(3)) + (255,)
    return tuple(int(col[i] + (255 - col[i]) * (f - 1)) for i in range(3)) + (255,)


def tall_wall(w=32):
    """Egy emeletnyi (384 képpont magas) fal vászna."""
    return Canvas(w, 384)


def mid_band(wall):
    """A fal középső harmada (ez kerül az ablakok mögé)."""
    c = Canvas(wall.w, 128)
    c.a[:] = wall.a[128:256]
    return c


def speck(c, mask, colors, density, seed):
    c.speckle(mask, [rgb(x) if isinstance(x, str) else x for x in colors], density, seed=seed)


def poster(w, h, paper, border=None, tape='#e9dfb0', curl=True):
    """Falra ragasztott plakát: papírlap, sarkain ragasztócsík. Visszaadja a
    vásznat és a belső téglalapot (x0, y0, x1, y1)."""
    c = Canvas(w + 2, h + 2)
    ox, oy = 1, 1
    pc = rgb(paper) if isinstance(paper, str) else paper
    c.fill(c.rect(ox, oy, ox + w, oy + h), pc)
    c.hl(ox, ox + w, oy, shade(pc, 1.25)); c.vl(ox, oy, oy + h, shade(pc, 1.15))
    c.hl(ox, ox + w, oy + h - c.u, shade(pc, 0.8)); c.vl(ox + w - c.u, oy, oy + h, shade(pc, 0.85))
    if border is not None:
        b = rgb(border) if isinstance(border, str) else border
        for (x0, y0, x1, y1) in ((ox + 1.5, oy + 1.5, ox + w - 1.5, oy + 2), (ox + 1.5, oy + h - 2, ox + w - 1.5, oy + h - 1.5),
                                 (ox + 1.5, oy + 1.5, ox + 2, oy + h - 1.5), (ox + w - 2, oy + 1.5, ox + w - 1.5, oy + h - 1.5)):
            c.fill(c.rect(x0, y0, x1, y1), b)
    if curl:
        fold = c.poly([(ox + w - 3, oy + h), (ox + w, oy + h - 3), (ox + w, oy + h)])
        c.fill(fold, (0, 0, 0, 0))
        c.fill(c.poly([(ox + w - 3, oy + h), (ox + w, oy + h - 3), (ox + w - 2.5, oy + h - 2.5)]), shade(pc, 0.7))
    if tape is not None:
        tc = rgb(tape)
        for (tx, ty) in ((ox - 1, oy - 1), (ox + w - 3, oy - 1)):
            c.fill(c.rect(tx, ty, tx + 4, ty + 2.5), (tc[0], tc[1], tc[2], 215))
            c.hl(tx, tx + 4, ty, (255, 255, 255, 150))
    return c, (ox + 2.5, oy + 2.5, ox + w - 2.5, oy + h - 2.5)


def ctext(c, cx, y, s, color, scale=1):
    """Középre igazított felirat."""
    text(c, cx - text_w(s, scale) / 2, y, s, color, scale)


def crack(c, pts, dark, light=None, mask=None):
    """Repedés: 1 képpontos sötét törtvonal, mellette halvány világos él."""
    if light is not None:
        c.polyline([(x + c.u, y + c.u) for x, y in pts], light, mask)
    c.polyline(pts, dark, mask)


def jag(x0, y0, x1, y1, n, amp, seed):
    """Cikcakkos vonal pontjai (repedésekhez, törött szélekhez)."""
    rnd = np.random.default_rng(seed)
    pts = [(x0, y0)]
    for i in range(1, n):
        t = i / n
        pts.append((x0 + (x1 - x0) * t + rnd.uniform(-amp, amp), y0 + (y1 - y0) * t + rnd.uniform(-amp, amp)))
    pts.append((x1, y1))
    return pts


def sleeping_cat(c, cx, cy, r, ramp, flip=False):
    """Összegömbölyödve alvó cica (oldalról): test, fej csukott szemmel, farok."""
    sx = -1 if flip else 1
    body = c.ellipse(cx, cy, r * 1.7, r)
    c.ball(body, cx, cy - r * 0.2, r * 1.9, r * 1.3, ramp)
    tail = c.curve([(cx - sx * r * 1.5, cy + r * 0.2), (cx - sx * r * 0.6, cy + r * 0.95), (cx + sx * r * 0.7, cy + r * 0.9)], r * 0.3, r * 0.24)
    c.fill(tail, ramp[1]); c.rim(tail, hi=ramp[3])
    hx, hy = cx + sx * r * 1.1, cy - r * 0.15
    cat_face(c, hx, hy, r * 0.78, ramp, closed=True, whiskers=False)
    return body


def hazard(c, mask, x0, y0, period=6.0, a=None, b=None, slope=1.0):
    """Sárga-fekete ferde csíkozás a maszkon belül."""
    a = a if a is not None else rgb('#f2c230')
    b = b if b is not None else rgb('#24262c')
    t = np.floor(((c.X - x0) + (c.Y - y0) * slope) / (period / 2)).astype(int) % 2
    c.fill(mask & (t == 0), a)
    c.fill(mask & (t == 1), b)


def shear(c, slope):
    """Ferdén lógó tárgy: az oszlopok függőleges eltolásával dönti meg a képet
    (így a képpontok élesek maradnak). slope = eltolás egy logikai pixelre."""
    h, w = c.a.shape[:2]
    extra = int(math.ceil(abs(slope) * c.w)) + 1
    out = Canvas(c.w, c.h + extra)
    for x in range(w):
        d = slope * (x / c.k)
        dy = int(round((d if slope > 0 else d + abs(slope) * c.w) * c.k))
        out.a[dy:dy + h, x] = c.a[:, x]
    return out


def glass(c, mask, tint=(190, 225, 245), alpha=110):
    """Üvegfelület: áttetsző, a már megrajzolt tartalom fölé kerül."""
    a = c.a[mask].astype(float)
    al = alpha / 255.0
    out = a.copy()
    out[:, :3] = a[:, :3] * (1 - al) + np.array(tint) * al
    out[:, 3] = np.maximum(a[:, 3], alpha)
    c.a[mask] = out.astype(np.uint8)


def flask(c, x, y, w, h, liquid, level=0.55, neck=0.3, bubbles=0, seed=1):
    """Erlenmeyer-lombik: (x, y) az alja közepe. Visszaadja a maszkját."""
    nw = w * neck / 2
    body = c.poly([(x - nw, y - h), (x + nw, y - h), (x + nw, y - h * 0.62), (x + w / 2, y - 1), (x + w / 2 - 1, y), (x - w / 2 + 1, y), (x - w / 2, y - 1), (x - nw, y - h * 0.62)])
    ly = y - h * level
    liq = body & (c.Y >= ly)
    c.a[body] = (225, 242, 250, 120)
    if liquid is not None:
        c.fill(liq, liquid[2])
        c.fill(liq & (c.Y < ly + c.u * 2), liquid[3])
        c.fill(liq & (c.X > x + w * 0.22) , liquid[1])
        rnd = np.random.default_rng(seed)
        for _ in range(bubbles):
            bx, by = x + rnd.uniform(-w * 0.25, w * 0.25), rnd.uniform(ly + 1, y - 1.2)
            c.dot(bx, by, liquid[3])
    c.fill(c.edge_of(body, ((-1, 0), (1, 0), (0, 1))), (150, 190, 210, 255))
    c.vl(x - nw + c.u, y - h + c.u, y - h * 0.62, (255, 255, 255, 235))
    c.fill(c.rect(x - nw - c.u, y - h - c.u, x + nw + c.u, y - h + c.u), (200, 228, 240, 255))
    return body


def bolt(c, x, y, ramp=STEEL):
    c.fill(c.ellipse(x, y, 0.9, 0.9), ramp[1]); c.dot(x - 0.5, y - 0.5, ramp[3]); c.dot(x, y, ramp[0])


# ================================================================ 5. emelet: Cica-konditerem

def kondi_wall():
    """Világosszürke fal, felül narancs csík, alul palakék gumiburkolat."""
    c = tall_wall()
    c.fill(c.rect(0, 0, 32, 384), rgb('#e2e6ea'))
    speck(c, c.rect(0, 0, 32, 292), ['#d6dbe0', '#edf0f3'], 0.05, 5)
    c.fill(c.rect(0, 0, 1, 292), rgb('#d3d9df'))                       # panelillesztés
    c.fill(c.rect(1, 0, 2, 292), rgb('#f2f5f7'))
    c.fill(c.rect(0, 22, 32, 27), ORANGE[2]); c.fill(c.rect(0, 22, 32, 23), ORANGE[3]); c.fill(c.rect(0, 26, 32, 27), ORANGE[1])
    c.fill(c.rect(0, 29, 32, 31), SLATE[2])
    # alul: narancs szegély és gumilap ferde bordázattal
    c.fill(c.rect(0, 292, 32, 300), ORANGE[2]); c.fill(c.rect(0, 292, 32, 293), ORANGE[3]); c.fill(c.rect(0, 299, 32, 300), ORANGE[0])
    c.fill(c.rect(0, 300, 32, 384), SLATE[1])
    for y in range(300, 384):
        for x in range(32):
            if (x + y) % 8 == 0:
                c.px(x, y, SLATE[2])
            elif (x + y) % 8 == 1:
                c.px(x, y, SLATE[0])
    c.fill(c.rect(0, 300, 32, 301), SLATE[0])
    return c


def kondi_window():
    c, (x0, x1, y0, y1) = env.window_base(mid_band(kondi_wall()), '#c9cfd6', STEEL, knob='#3f4a5c')
    # félig leengedett szalagfüggöny
    c.fill(c.rect(x0 - 2, y0 - 6, x1 + 2, y0 - 1), STEEL.line)
    c.fill(c.rect(x0 - 1, y0 - 5, x1 + 1, y0 - 2), STEEL[2]); c.fill(c.rect(x0 - 1, y0 - 5, x1 + 1, y0 - 4), STEEL[3])
    for i, y in enumerate(range(y0, y0 + 30, 3)):
        c.fill(c.rect(x0, y, x1, y + 2), rgb('#eef1f4')); c.fill(c.rect(x0, y + 2, x1, y + 3), rgb('#b9c1ca'))
    c.fill(c.rect(x1 - 6, y0 + 30, x1 - 5, y0 + 46), rgb('#8d97a3'))    # zsinór
    c.fill(c.rect(x1 - 7, y0 + 46, x1 - 4, y0 + 49), ORANGE[2])
    return c


def kondi_poster():
    """Edzésre buzdító plakát: izmait mutogató cica."""
    c, (x0, y0, x1, y1) = poster(34, 44, '#1d2b4f', border='#f59a3c')
    cx = (x0 + x1) / 2
    for i in range(9):                                                 # napsugarak
        a = -math.pi + i * math.pi / 8
        ray = c.poly([(cx, y0 + 26), (cx + math.cos(a) * 40, y0 + 26 + math.sin(a) * 40), (cx + math.cos(a + 0.2) * 40, y0 + 26 + math.sin(a + 0.2) * 40)])
        c.fill(ray & c.rect(x0, y0 + 8, x1, y1 - 8), rgb('#2c3f72'))
    ctext(c, cx, y0 + 1.5, 'EDZÉS!', ORANGE[3], 2)
    # felemelt, izmos mancsok
    for sx in (-1, 1):
        arm = c.capsule(cx + sx * 5, y0 + 27, cx + sx * 10.5, y0 + 24, 2.3, 2.9) | c.capsule(cx + sx * 10.5, y0 + 24, cx + sx * 10, y0 + 16.5, 2.6, 2.0)
        c.ball(arm, cx + sx * 9, y0 + 22, 6, 8, GINGER)
        c.fill(c.ellipse(cx + sx * 10, y0 + 15.5, 2.4, 2.2), CREAMFUR[2])
        c.fill(c.ellipse(cx + sx * 11.6, y0 + 22.5, 1.6, 1.3), GINGER[3])
    torso = c.ellipse(cx, y0 + 31, 6.5, 6) & c.rect(x0, y0, x1, y1 - 7.5)
    c.ball(torso, cx, y0 + 29, 8, 8, RED)
    c.fill(c.rect(cx - 2.5, y0 + 26, cx + 2.5, y0 + 31) & torso, WHITE[2])
    cat_face(c, cx, y0 + 20.5, 5.6, GINGER, muzzle=CREAMFUR)
    c.fill(c.rect(cx - 5.2, y0 + 16.2, cx + 5.2, y0 + 17.6), RED[2]); c.hl(cx - 5.2, cx + 5.2, y0 + 16.2, RED[3])   # fejpánt
    c.fill(c.rect(x0, y1 - 7.5, x1, y1), ORANGE[2])
    ctext(c, cx, y1 - 5.8, 'HAJRÁ CINI', rgb('#1d2b4f'))
    return c


def kondi_mirror():
    """Nagy fali tükör acélkeretben, ferde csillanásokkal."""
    c, (x0, y0, x1, y1) = framed(30, 46, STEEL, thick=2)
    glass = c.rect(x0, y0, x1, y1)
    L = 0.45 + 0.4 * (1 - (c.Y - y0) / (y1 - y0)) + 0.1 * (c.X - x0) / (x1 - x0)
    c.tone(glass, L, Ramp(['#9fbccc', '#b9d2de', '#d3e6ee', '#ecf6fa'], '#4b6a7a'), (0.5, 0.68, 0.84))
    for off, wd in ((6, 3.0), (11, 1.0), (22, 1.5)):
        streak = c.poly([(x0 + off, y1), (x0 + off + wd, y1), (x0 + off + wd + 14, y0), (x0 + off + 14, y0)]) & glass
        c.fill(streak, rgb('#f6fbfd'))
    # a tükörben halványan egy súlyzó látszik
    bar = c.rect(x0 + 4, y1 - 9, x1 - 5, y1 - 8.5)
    c.fill(bar & glass, rgb('#8fa9b8'))
    for bx in (x0 + 4, x1 - 7.5):
        c.fill(c.rect(bx, y1 - 11.5, bx + 2.5, y1 - 6) & glass, rgb('#7f98a8'))
    return c


def kondi_champion():
    """A hónap bajnoka: fejpántos cica fényképe éremmel."""
    c, (x0, y0, x1, y1) = framed(30, 36, GOLD, thick=3)
    cx = (x0 + x1) / 2
    clip = c.rect(x0, y0, x1, y1)
    c.fill(clip, rgb('#3f7fb8'))
    c.fill(c.rect(x0, y0, x1, y0 + 6), rgb('#5a9ad0'))
    T.canvas_texture(c, clip, seed=3, amount=0.06)
    bust = c.ellipse(cx, y1 - 6 + 4, 8.5, 7.5) & c.rect(x0, y0, x1, y1 - 7)
    c.ball(bust, cx, y1 - 6, 9, 8, GREYCAT)
    cat_face(c, cx, y0 + 10, 6.0, GREYCAT, clip=clip, muzzle=CREAMFUR, eye=rgb('#2f6b2a'))
    c.fill(c.rect(cx - 5.6, y0 + 5.4, cx + 5.6, y0 + 6.8) & clip, BLUE[2])
    # érem a nyakában
    c.line(cx - 3.5, y0 + 15, cx, y0 + 19.5, RED[2]); c.line(cx + 3.5, y0 + 15, cx, y0 + 19.5, RED[1])
    med = c.ellipse(cx, y0 + 20.5, 2.2, 2.2)
    c.ball(med, cx, y0 + 20.5, 2.2, 2.2, GOLD); c.dot(cx - 0.5, y0 + 20, rgb('#fff6c8'))
    # réztábla
    c.fill(c.rect(x0, y1 - 7, x1, y1), GOLD[1]); c.hl(x0, x1, y1 - 7, GOLD[3])
    ctext(c, cx, y1 - 5.5, 'BAJNOK', rgb('#3f2a08'))
    return c


def kondi_wallbars():
    """Bordásfal törölközővel és ugrókötéllel (bútor: mindig a padlón áll)."""
    c = Canvas(30, 62)
    for x in (2, 25):
        bevel(c, x, 0, x + 3, 62, WOOD)
        c.grain(c.rect(x + 0.5, 1, x + 2.5, 61), WOOD[1], spacing=1.5, wave=0.3, freq=0.6, seed=x, vertical=True)
    for i, y in enumerate(np.arange(4, 60, 5.5)):
        rung = c.rect(4.5, y, 25.5, y + 2)
        c.tube(rung, 4, y + 1, 26, y + 1, 1.2, WOOD)
        c.hl(4.5, 25.5, y + 2, WOOD.line)
    for x in (3.5, 26.5):
        for y in (3, 59):
            bolt(c, x, y)
    # törölköző a felső fokon
    tw = c.rect(8, 4.5, 17, 20)
    c.fill(tw, TEAL[2]); c.fill(c.rect(8, 4.5, 17, 6), TEAL[3]); c.vl(16.5, 5, 20, TEAL[1]); c.vl(8, 5, 20, TEAL[3])
    c.fill(c.rect(8, 16, 17, 17), WHITE[3]); c.fill(c.rect(8, 18, 17, 18.5), WHITE[3])
    for x in np.arange(8.5, 17, 1):
        c.dot(x, 20, TEAL[1] if int(x * 2) % 2 else TEAL[3])
    c.fill(c.edge_of(tw, ((0, 1), (1, 0), (-1, 0))), TEAL.line)
    # ugrókötél feltekerve
    rope = c.curve([(20, 26.5), (19, 33), (21.5, 39), (22.5, 33), (21, 27)], 0.6)
    c.fill(rope, RED[2]); c.rim(rope, hi=RED[3], lo=RED[0])
    for hx in (19.2, 21.8):
        c.fill(c.rect(hx, 22, hx + 1.4, 27), BLACK[2]); c.vl(hx, 22, 27, BLACK[3])
    return c


def kondi_bag():
    """Mennyezetről lógó bokszzsák mancsnyommal."""
    c = Canvas(20, 60)
    for (x0, x1) in ((10, 5.5), (10, 14.5)):                           # lánc
        for t in np.arange(0, 1, 0.09):
            c.dot(x0 + (x1 - x0) * t, 1 + 13 * t, STEEL[1]); c.dot(x0 + (x1 - x0) * t + 0.5, 1.5 + 13 * t, STEEL[3])
    c.fill(c.ellipse(10, 1.5, 1.5, 1.5), STEEL[1]); c.dot(9.5, 1, STEEL[3])
    bag = c.rect(3.5, 14, 16.5, 56) | c.ellipse(10, 56, 6.5, 3)
    c.tube(bag, 10, 10, 10, 62, 7.2, RED)
    top = c.ellipse(10, 14, 6.5, 2.2)
    c.ball(top, 10, 14, 6.5, 2.2, BLACK)
    for y in (21, 49):                                                 # varrott pántok
        band = c.rect(3.5, y, 16.5, y + 2.5) & bag
        c.tube(band, 10, y - 4, 10, y + 6, 7.2, BLACK)
        for x in np.arange(4.5, 16, 1.5):
            c.dot(x, y + 1, WHITE[1])
    for (px_, py_, r) in ((10, 37, 2.6), (6.8, 33.5, 1.1), (9, 31.8, 1.1), (11.4, 31.8, 1.1), (13.4, 33.5, 1.1)):
        c.fill(c.ellipse(px_, py_, r, r * 0.9), WHITE[2])                # mancsnyom
    c.fill(c.edge_of(bag | top, ((0, 1), (1, 0), (-1, 0), (0, -1))), RED.line)
    return c


def kondi_rack():
    """Súlyzóállvány színes súlyzókkal, tetején kulacs és törölköző."""
    c = Canvas(56, 40)
    for x in (3, 50):                                                  # lábak
        leg = c.poly([(x, 40), (x + 1.5, 12), (x + 4.5, 12), (x + 3, 40)])
        c.tube(leg, x + 1.5, 12, x + 1.5, 40, 2.2, STEEL)
    for y in (15, 28):                                                 # polcok
        bevel(c, 2, y, 54, y + 3, STEEL)
    cols = (BLUE, RED, YELLOW, GREEN, RED, BLUE)
    for row, y in enumerate((15, 28)):
        for i in range(3):
            ramp = cols[row * 3 + i]
            x = 7 + i * 16
            for hx in (x, x + 8.5):                                    # tárcsák
                d = c.rect(hx, y - 7.5, hx + 3.5, y)
                c.tube(d, hx + 1.75, y - 12, hx + 1.75, y + 4, 2.4, ramp)
                c.fill(c.edge_of(d, ((0, -1), (-1, 0), (1, 0))), ramp.line)
            c.fill(c.rect(x + 3.5, y - 4.5, x + 8.5, y - 3), STEEL[2]); c.hl(x + 3.5, x + 8.5, y - 4.5, STEEL[3])
            for gx in np.arange(x + 4, x + 8.5, 1):                    # recézett markolat
                c.dot(gx, y - 3.5, STEEL[0])
    # kulacs
    bot = c.rect(6, 4, 10.5, 12) | c.ellipse(8.25, 4.2, 2.25, 1.2)
    c.tube(bot, 8.25, 0, 8.25, 14, 2.6, TEAL)
    c.fill(c.rect(7.2, 1.2, 9.3, 3.4), WHITE[2]); c.fill(c.rect(6, 7, 10.5, 8), WHITE[3])
    # összehajtott törölköző
    tw = c.rect(36, 7.5, 50, 12)
    c.fill(tw, ORANGE[2]); c.hl(36, 50, 7.5, ORANGE[3]); c.hl(36, 50, 9.5, ORANGE[1]); c.hl(36, 50, 11.5, ORANGE[0])
    c.fill(c.rect(38, 7.5, 39, 12), WHITE[3]); c.fill(c.rect(40, 7.5, 40.5, 12), WHITE[3])
    c.outline()
    return c


def kondi_wheel():
    """Cica-futókerék, amelyben valaki inkább elaludt."""
    c = Canvas(54, 58)
    cx, cy, R = 27, 27, 25
    # állvány
    for sx in (-1, 1):
        leg = c.poly([(cx + sx * 3, cy + 2), (cx + sx * 6, cy + 2), (cx + sx * 21, 58), (cx + sx * 16, 58)])
        c.tube(leg, cx + sx * 4, cy, cx + sx * 18, 58, 3.4, WOOD)
    bevel(c, 6, 54, 48, 58, WOOD)
    ring = c.ellipse(cx, cy, R, R) & ~c.ellipse(cx, cy, R - 4, R - 4)
    L = 0.5 + 0.38 * (-(c.X - cx) * 0.5 - (c.Y - cy) * 0.86) / R
    c.tone(ring, L, TEAL, (0.34, 0.52, 0.8))
    for i in range(28):                                                # a futófelület bordái
        a = i * 2 * math.pi / 28
        c.line(cx + math.cos(a) * (R - 3.5), cy + math.sin(a) * (R - 3.5), cx + math.cos(a) * (R - 0.8), cy + math.sin(a) * (R - 0.8), TEAL[0])
    c.fill(c.edge_of(c.ellipse(cx, cy, R - 4, R - 4), ((0, 1), (1, 0), (0, -1), (-1, 0))), TEAL.line)
    c.fill(c.ellipse(cx, cy, 2.6, 2.6), STEEL[1]); c.fill(c.ellipse(cx - 0.4, cy - 0.4, 1.4, 1.4), STEEL[3])
    sleeping_cat(c, cx - 1, cy + R - 9.2, 5.2, GINGER)
    for (zx, zy, s) in ((cx + 9, cy + 6, 1), (cx + 13, cy + 1, 1), (cx + 16.5, cy - 5, 2)):   # Z Z Z
        text(c, zx, zy, 'Z', SLATE[2], s)
    c.outline()
    return c


def kondi():
    return {'wall': kondi_wall, 'baseboard': lambda: baseboard(BLACK, stripe='#f08c2e'), 'window': kondi_window,
            'pic': [kondi_poster, kondi_mirror, kondi_champion],
            'decor': [kondi_bag], 'furn': [kondi_rack, kondi_wheel, kondi_wallbars]}


# ================================================================ 6. emelet: Cicaiskola

SAGE = Ramp(['#587f58', '#75a070', '#93bb8a', '#b9d6ae'], '#2f4a31')
CREAMW = Ramp(['#d9cfb0', '#e8dfc2', '#f3ead2', '#fbf5e4'], '#7a705a')


def iskola_wall():
    """Krémszínű fal, alul zöld olajlábazat, felül vékony szegély."""
    c = tall_wall()
    c.fill(c.rect(0, 0, 32, 384), CREAMW[2])
    speck(c, c.rect(0, 0, 32, 268), [CREAMW[1], CREAMW[3]], 0.06, 4)
    c.fill(c.rect(0, 18, 32, 20), SAGE[1]); c.fill(c.rect(0, 22, 32, 23), SAGE[2])
    # olajlábazat: fényes zöld festék, felül sötét csík
    c.fill(c.rect(0, 268, 32, 384), SAGE[2])
    c.fill(c.rect(0, 264, 32, 268), SAGE[0]); c.fill(c.rect(0, 264, 32, 265), SAGE[1])
    c.fill(c.rect(0, 268, 32, 270), SAGE[3])
    speck(c, c.rect(0, 272, 32, 384), [SAGE[1], SAGE[3]], 0.05, 9)
    for y in range(300, 384, 28):                                      # ecsetnyomok fénye
        c.fill(c.rect(4, y, 20, y + 1), SAGE[3])
    c.fill(c.rect(0, 268, 1, 384), SAGE[1])
    return c


def iskola_window():
    c, (x0, x1, y0, y1) = env.window_base(mid_band(iskola_wall()), '#d6ccb0', env.FRAME, knob='#8a7a5a')
    # az üvegre ragasztott papírdíszek: hal és cicafej
    fish(c, x0 + 5, y0 + 11, 13, rgb('#f59a3c'), eye=rgb('#ffffff'))
    hd = c.ellipse(x1 - 14, y0 + 50, 6, 5) | c.poly([(x1 - 20, y0 + 49), (x1 - 19, y0 + 42), (x1 - 15, y0 + 46)]) | c.poly([(x1 - 8, y0 + 49), (x1 - 9, y0 + 42), (x1 - 13, y0 + 46)])
    c.fill(hd, rgb('#f7d04a'))
    c.pxs([(x1 - 17, y0 + 49), (x1 - 12, y0 + 49)], INK); c.px(x1 - 14, y0 + 51, rgb('#e0607a'))
    # kaktusz a párkányon
    pot = c.rect(x0 + 4, y1 - 3, x0 + 12, y1 + 4)
    c.fill(pot, rgb('#c65d3f')); c.fill(c.rect(x0 + 3, y1 - 4, x0 + 13, y1 - 2), rgb('#e0835c')); c.fill(c.rect(x0 + 10, y1 - 2, x0 + 12, y1 + 4), rgb('#a4432f'))
    cac = c.capsule(x0 + 8, y1 - 5, x0 + 8, y1 - 15, 3.2) | c.capsule(x0 + 11, y1 - 9, x0 + 13.5, y1 - 13, 1.6)
    c.ball(cac, x0 + 8, y1 - 10, 5, 8, GREEN)
    c.pxs([(x0 + 6, y1 - 12), (x0 + 9, y1 - 9), (x0 + 7, y1 - 7), (x0 + 10, y1 - 14)], rgb('#e9f5c8'))
    c.px(x0 + 8, y1 - 19, rgb('#ff8fb0')); c.px(x0 + 7, y1 - 18, rgb('#ff8fb0')); c.px(x0 + 9, y1 - 18, rgb('#ff8fb0'))
    return c


def iskola_board():
    """Zöld iskolai tábla krétával: számtan halakkal és egy cicarajz."""
    c = Canvas(52, 36)
    bevel(c, 0, 1, 52, 31, WOOD)
    brd = c.rect(2, 3, 50, 29)
    L = 0.5 + 0.25 * np.sin(c.X * 0.35 + c.Y * 0.2) + 0.1 * np.cos(c.Y * 0.9)
    c.tone(brd, L, CHALK, (0.3, 0.52, 0.72))
    c.fill(c.inner(brd, ((0, -1), (-1, 0))), CHALK.line)
    ck = (244, 244, 236, 255)
    ck2 = (244, 244, 236, 150)
    # 1 hal + 1 hal = 2 hal
    fish(c, 5, 9, 6, ck); text(c, 12.5, 7, '+', ck); fish(c, 17, 9, 6, ck); text(c, 24.5, 7, '=', ck); text(c, 28.5, 7, '2', rgb('#ffe27a'))
    fish(c, 33, 9, 6, rgb('#ffe27a'))
    text(c, 5, 15, 'A B C', ck)
    text(c, 5, 21.5, 'M I A U', rgb('#f7a8b8'))
    # krétával rajzolt cica
    hx, hy = 41, 20
    for a in np.arange(0, 2 * math.pi, 0.12):
        c.dot(hx + math.cos(a) * 4.6, hy + math.sin(a) * 4.0, ck)
    c.polyline([(hx - 4.2, hy - 1.5), (hx - 3.8, hy - 6.5), (hx - 1, hy - 3.8)], ck); c.polyline([(hx + 4.2, hy - 1.5), (hx + 3.8, hy - 6.5), (hx + 1, hy - 3.8)], ck)
    c.dot(hx - 1.5, hy - 0.5, ck); c.dot(hx + 1.5, hy - 0.5, ck); c.dot(hx, hy + 1, rgb('#f7a8b8'))
    c.line(hx - 1.2, hy + 2, hx, hy + 2.6, ck); c.line(hx, hy + 2.6, hx + 1.2, hy + 2, ck)
    c.line(hx - 6, hy + 0.5, hx - 3, hy + 1, ck2); c.line(hx + 6, hy + 0.5, hx + 3, hy + 1, ck2)
    for (sx, sy, sw) in ((8, 26, 12), (30, 13, 6)):                    # letörölt krétanyom
        c.fill(c.rect(sx, sy, sx + sw, sy + 1.5), (244, 244, 236, 40))
    # krétatartó
    bevel(c, 3, 31, 49, 34, WOOD)
    c.fill(c.rect(8, 30, 12, 31), WHITE[3]); c.fill(c.rect(14, 30, 17, 31), rgb('#f7a8b8')); c.fill(c.rect(19, 30, 21.5, 31), rgb('#ffe27a'))
    sp = c.rect(38, 28.5, 45, 31)
    c.fill(sp, rgb('#f2c230')); c.hl(38, 45, 28.5, rgb('#fbe27a')); c.fill(c.rect(38, 30, 45, 31), rgb('#3f8038'))
    return c


def iskola_abc():
    """Ábécés tábla: M, mint macska."""
    c, (x0, y0, x1, y1) = poster(28, 38, '#fbf7ea', border='#c8323c', curl=False)
    cx = (x0 + x1) / 2
    text(c, x0 + 1, y0 + 1, 'M', RED[1], 4)
    for i, col in enumerate((BLUE[2], YELLOW[2], GREEN[2])):          # színes pöttyök a sarokban
        c.fill(c.ellipse(x1 - 2 - i * 3.2, y0 + 2.5, 1.1, 1.1), col)
    cat_face(c, cx + 3, y0 + 21, 6.2, GINGER, muzzle=CREAMFUR)
    ctext(c, cx, y1 - 6.5, 'MACSKA', INK)
    c.hl(x0 + 1, x1 - 1, y1 - 2, RED[2])
    return c


def iskola_timetable():
    """Órarend: alvás, evés, játék, megint alvás."""
    c, (x0, y0, x1, y1) = poster(36, 32, '#fdfaf0', border=None, curl=True)
    c.fill(c.rect(x0 - 1.5, y0 - 1.5, x1 + 1.5, y0 + 5), BLUE[1])
    ctext(c, (x0 + x1) / 2, y0 - 0.2, 'ÓRAREND', WHITE[3])
    gx0, gy0 = x0, y0 + 6.5
    cw, rh = (x1 - x0) / 5, (y1 - gy0) / 4
    tints = ('#fde9c8', '#e3f1d8', '#fbdfe6', '#dfeaf8')
    for r in range(4):
        for k in range(5):
            cell = c.rect(gx0 + k * cw + 0.5, gy0 + r * rh + 0.5, gx0 + (k + 1) * cw, gy0 + (r + 1) * rh)
            c.fill(cell, rgb(tints[(r + k) % 4]))
            mx, my = gx0 + (k + 0.5) * cw, gy0 + (r + 0.5) * rh
            kind = (r * 2 + k * 3) % 4
            if kind == 0:
                fish(c, mx - 3, my, 6, BLUE[1])
            elif kind == 1:
                text(c, mx - 1.2, my - 1.6, 'Z', SLATE[2])
            elif kind == 2:
                c.fill(c.ellipse(mx, my, 1.6, 1.6), RED[2]); c.dot(mx - 0.5, my - 0.5, RED[3])
            else:
                c.fill(c.ellipse(mx, my + 0.5, 1.3, 1.1), DARKWOOD[2])
                for dx in (-1.3, 0, 1.3):
                    c.dot(mx + dx - 0.25, my - 1.3, DARKWOOD[2])
    return c


def iskola_clock():
    """Iskolai falióra; a tetején egy egér várja a csengetést."""
    c = Canvas(28, 32)
    cx, cy, R = 14, 18, 12
    rim = c.ellipse(cx, cy, R, R)
    c.ball(rim, cx, cy, R, R, BLACK)
    face = c.ellipse(cx, cy, R - 2, R - 2)
    c.ball(face, cx - 2, cy - 2, R + 2, R + 2, Ramp(['#d9d9d2', '#ecece6', '#f8f8f3', '#ffffff'], '#555550'), thr=(0.2, 0.4, 0.7))
    for i in range(12):
        a = i * math.pi / 6
        r0 = R - 4.6 if i % 3 == 0 else R - 3.6
        c.line(cx + math.sin(a) * r0, cy - math.cos(a) * r0, cx + math.sin(a) * (R - 2.6), cy - math.cos(a) * (R - 2.6), INK)
    c.line(cx, cy, cx - 3.5, cy - 4.5, INK); c.line(cx + 0.5, cy, cx - 3, cy - 4.5, INK)
    c.line(cx, cy, cx + 6.5, cy - 2, INK)
    c.line(cx, cy, cx + 1.5, cy + 7.5, RED[1])
    c.fill(c.ellipse(cx, cy, 1.0, 1.0), RED[1])
    # egér az óra tetején
    m = c.ellipse(cx + 2, 5.2, 3.6, 2.4)
    c.ball(m, cx + 2, 5, 4, 3, GREYCAT)
    c.fill(c.ellipse(cx + 4.2, 2.8, 1.3, 1.3), GREYCAT[2]); c.dot(cx + 4.2, 2.8, rgb('#f2a6b0'))
    c.dot(cx + 4.8, 4.8, INK); c.dot(cx + 6, 5.6, rgb('#f29aa8'))
    c.polyline([(cx - 1.5, 6), (cx - 4, 6.8), (cx - 6, 5.5), (cx - 7.5, 6.2)], rgb('#e0879b'))
    c.outline()
    return c


def iskola_hooks():
    """Fogas három kis hátizsákkal."""
    c = Canvas(50, 34)
    bevel(c, 0, 2, 50, 7, WOOD)
    c.grain(c.rect(1, 3, 49, 6), WOOD[1], spacing=1.5, wave=0.3, freq=0.4, seed=4)
    bags = ((9, RED, YELLOW), (25, BLUE, WHITE), (41, GREEN, ORANGE))
    for bx, ramp, trim in bags:
        c.fill(c.ellipse(bx, 5, 1.2, 1.2), STEEL[1]); c.dot(bx - 0.5, 4.5, STEEL[3])
        strap = c.curve([(bx - 3, 12), (bx, 5.5), (bx + 3, 12)], 0.7)
        c.fill(strap, ramp[0])
        body = c.rect(bx - 6.5, 12, bx + 6.5, 28) | c.ellipse(bx, 12.5, 6.5, 3.5) | c.ellipse(bx, 27.5, 6.5, 2.5)
        c.ball(body, bx - 1, 18, 9, 13, ramp)
        pocket = c.rect(bx - 4.5, 19.5, bx + 4.5, 27) | c.ellipse(bx, 27, 4.5, 1.5)
        c.ball(pocket, bx - 1, 21, 6, 8, trim)
        c.hl(bx - 4.5, bx + 4.5, 19.5, trim.line if hasattr(trim, 'line') else INK)
        c.hl(bx - 5, bx + 5, 15, ramp[0])
        c.dot(bx + 3.5, 15, STEEL[3])
        c.fill(c.edge_of(body, ((0, 1), (1, 0), (-1, 0), (0, -1))), ramp.line)
    fish(c, 21.5, 23.5, 6, BLUE[1])
    c.dot(9, 23, RED[1]); c.dot(8.5, 23.5, RED[1]); c.dot(9.5, 23.5, RED[1]); c.dot(9, 24, RED[1])
    for dx in (-1.5, 0, 1.5):
        c.dot(41 + dx, 22.5, GREEN[0])
    c.fill(c.ellipse(41, 24.2, 1.4, 1.1), GREEN[0])
    return c


def iskola_desk():
    """Iskolapad székkel; rajta nyitott könyv, alma és ceruzatartó."""
    c = Canvas(54, 42)
    # szék a pad mögött
    bevel(c, 36, 12, 50, 21, WOOD, base=1)
    for x in (37, 47.5):
        c.fill(c.rect(x, 21, x + 1.5, 42), STEEL[1]); c.vl(x, 21, 42, STEEL[3])
    bevel(c, 34, 27, 52, 30, WOOD, base=1)
    # pad
    for x in (4, 40):
        leg = c.rect(x, 22, x + 2.5, 42)
        c.tube(leg, x + 1.25, 20, x + 1.25, 44, 1.6, STEEL)
    c.fill(c.rect(6.5, 34, 40, 35.5), STEEL[1]); c.hl(6.5, 40, 34, STEEL[3])
    bevel(c, 1, 18, 46, 22.5, WOOD)
    c.grain(c.rect(2, 19, 45, 22), WOOD[1], spacing=1.6, wave=0.4, freq=0.3, seed=6)
    c.fill(c.rect(5, 22.5, 42, 28), WOOD[1]); c.fill(c.rect(5, 22.5, 42, 23.5), WOOD[0])   # fiók
    c.fill(c.rect(21, 25, 26, 26), GOLD[2])
    # nyitott könyv
    for sx, shade_i in ((-1, 3), (1, 2)):
        pg = c.poly([(18, 17.6), (18 + sx * 9, 16), (18 + sx * 9, 13), (18, 14.6)])
        c.fill(pg, WHITE[shade_i])
        for k in range(3):
            c.line(18 + sx * 1.5, 15.2 + k * 0.9 - 0.2, 18 + sx * 7.5, 14.2 + k * 0.9 - 0.2, rgb('#9aa0ac'))
    c.fill(c.poly([(9, 16), (27, 16), (27, 17), (18, 18.6), (9, 17)]), BLUE[1])
    # alma
    ap = c.ellipse(33, 14.5, 3.2, 3.0)
    c.ball(ap, 33, 14.5, 3.2, 3.0, RED)
    c.line(33, 11.8, 33.8, 10.2, DARKWOOD[1]); B.leaf(c, 33.8, 10.8, 3.5, -0.3, GREEN, veins=False)
    # ceruzatartó
    cup = c.rect(39, 11, 44, 18)
    c.tube(cup, 41.5, 8, 41.5, 20, 2.8, TEAL)
    for (px_, col, tip) in ((40, YELLOW[2], 5.5), (41.6, RED[2], 4.5), (43, BLUE[2], 6.5)):
        c.fill(c.rect(px_, tip, px_ + 1, 11), col); c.dot(px_ + 0.25, tip - 0.5, rgb('#f2d8a8')); c.dot(px_ + 0.25, tip - 1, INK)
    c.outline()
    return c


def iskola_shelf():
    """Alacsony könyvespolc, tetején földgömb és cserepes növény."""
    c = Canvas(46, 58)
    bevel(c, 1, 24, 45, 58, WOOD)
    for y in (26, 42):
        c.fill(c.rect(3, y, 43, y + 14), DARKWOOD[0])
        c.fill(c.rect(3, y, 43, y + 1.5), DARKWOOD.line)
    books = (BLUE, RED, YELLOW, GREEN, PINK, T.PURPLE, ORANGE, TEAL)
    rnd = np.random.default_rng(12)
    for y in (26, 42):
        x = 4.0
        i = int(y)
        while x < 40:
            w = float(rnd.choice([2.5, 3, 3.5, 4]))
            h = float(rnd.choice([9, 10.5, 11.5, 12.5]))
            ramp = books[i % len(books)]; i += 3
            if x + w > 42.5:
                break
            b = c.rect(x, y + 14 - h, x + w, y + 14)
            c.fill(b, ramp[2]); c.vl(x, y + 14 - h, y + 14, ramp[3]); c.vl(x + w - c.u, y + 14 - h, y + 14, ramp[0])
            c.hl(x + 0.5, x + w - 0.5, y + 14 - h + 2, ramp[3]); c.hl(x + 0.5, x + w - 0.5, y + 14 - 2.5, ramp[0])
            x += w + 0.5
    # földgömb
    gx, gy = 13, 13
    c.fill(c.rect(gx - 4, 22, gx + 4, 24), DARKWOOD[2]); c.fill(c.rect(gx - 0.75, 19, gx + 0.75, 22), DARKWOOD[1])
    arc = c.ellipse(gx, gy, 9, 9) & ~c.ellipse(gx - 0.8, gy, 8.2, 8.4) & c.rect(gx, 0, 46, 58)
    c.fill(arc, GOLD[1])
    glb = c.ellipse(gx, gy, 7, 7)
    c.ball(glb, gx, gy, 7, 7, BLUE)
    for (lx, ly, rx, ry, a) in ((gx - 2.5, gy - 2, 2.8, 2.0, 0.4), (gx + 2.5, gy + 1.5, 2.2, 3.0, -0.3), (gx - 1, gy + 4, 1.8, 1.2, 0.0)):
        land = c.ellipse(lx, ly, rx, ry, a) & glb
        c.ball(land, gx, gy, 7, 7, GREEN)
    fish(c, gx + 0.5, gy - 4, 4, WHITE[3])
    # cserepes növény
    px_, py_ = 34, 24
    pot = c.poly([(px_ - 4.5, py_ - 8), (px_ + 4.5, py_ - 8), (px_ + 3.5, py_), (px_ - 3.5, py_)])
    c.ball(pot, px_, py_ - 4, 6, 6, Ramp(['#8a3f22', '#b85c30', '#dc8046', '#f4aa72'], '#4a1f0f'))
    for (ang, ln) in ((-1.9, 9), (-1.2, 10), (-1.57, 12), (-0.7, 8), (-2.5, 8)):
        B.leaf(c, px_, py_ - 8, ln, ang, GREEN, veins=False, width=0.26)
    c.outline()
    return c


def iskola():
    return {'wall': iskola_wall, 'baseboard': lambda: baseboard(WOOD), 'window': iskola_window,
            'pic': [iskola_board, iskola_abc, iskola_timetable],
            'decor': [iskola_clock, iskola_hooks], 'furn': [iskola_desk, iskola_shelf]}


# ================================================================ 7. emelet: Kísérleti patkánynevelde

BUTTER = Ramp(['#e0cf8a', '#efe2a6', '#f8efc0', '#fdf8dc'], '#8a7a3a')


def rat(c, x, y, s=1.0, ramp=RATFUR, flip=False, eye=rgb('#d23a4a'), tail=True):
    """Kis laborpatkány oldalról; (x, y) a talpa közepe, s a méret."""
    d = -1 if flip else 1
    if tail:
        tl = c.curve([(x - d * 4.5 * s, y - 2 * s), (x - d * 8 * s, y - 1 * s), (x - d * 10 * s, y - 3 * s), (x - d * 12 * s, y - 2.5 * s)], 0.55 * s, 0.3 * s)
        c.fill(tl, RATPINK[1]); c.rim(tl, hi=RATPINK[3])
    body = c.ellipse(x - d * 0.5 * s, y - 3 * s, 5.2 * s, 3.1 * s)
    head = c.ellipse(x + d * 4.6 * s, y - 2.8 * s, 2.9 * s, 2.3 * s) | c.poly([(x + d * 5 * s, y - 4.3 * s), (x + d * 8.6 * s, y - 2.2 * s), (x + d * 5 * s, y - 0.9 * s)])
    c.ball(body | head, x, y - 3.4 * s, 8 * s, 4.6 * s, ramp)
    ear = c.ellipse(x + d * 3.4 * s, y - 5.4 * s, 1.5 * s, 1.5 * s)
    c.fill(ear, RATPINK[2]); c.fill(c.edge_of(ear, ((0, -1), (-1, 0), (1, 0))), RATPINK[0])
    c.dot(x + d * 5.6 * s, y - 3.2 * s, eye)
    c.dot(x + d * 8.4 * s, y - 2.4 * s, RATPINK[1])
    for fx in (-2.5, 2.5):
        c.fill(c.rect(x + d * fx * s - 0.6 * s, y - 0.9 * s, x + d * fx * s + 0.8 * s, y), RATPINK[2])
    return body | head


def cheese(c, x, y, w, h, ramp=CHEESE):
    """Sajtszelet oldalról (ék): (x, y) a bal alsó sarka."""
    m = c.poly([(x, y), (x + w, y), (x + w, y - h), (x, y - h * 0.35)])
    c.fill(m, ramp[2])
    c.fill(c.poly([(x, y - h * 0.35), (x + w, y - h), (x + w, y - h + 1.2), (x, y - h * 0.35 + 1.2)]) & m, ramp[3])
    c.fill(c.rect(x, y - 1, x + w, y) & m, ramp[1])
    rnd = np.random.default_rng(int(x * 7 + y * 3 + w))
    for _ in range(max(2, int(w * h / 22))):
        hx, hy, hr = x + rnd.uniform(1.5, w - 1.5), y - rnd.uniform(1.2, h * 0.75), rnd.uniform(0.6, 1.4)
        hole = c.ellipse(hx, hy, hr, hr * 0.85) & m
        c.fill(hole, ramp[1]); c.fill(c.edge_of(hole, ((0, -1),)), ramp[0])
    return m


def patkany_wall():
    """Vajsárga fal sajtlyuk-mintával, felül patkányos-sajtos szegély, alul fehér csempe."""
    c = tall_wall()
    c.fill(c.rect(0, 0, 32, 384), BUTTER[2])
    for (x, y, r) in ((6, 70, 2.2), (22, 96, 1.6), (12, 130, 1.4), (26, 160, 2.0), (7, 196, 1.7), (20, 228, 2.3), (11, 252, 1.3), (27, 58, 1.2)):
        c.fill(c.ellipse(x, y, r, r * 0.85), BUTTER[1])
        c.fill(c.ellipse(x, y - 0.5, r, r * 0.6) & ~c.ellipse(x, y + 0.6, r, r * 0.7), BUTTER[0])
    # szegély: fehér sáv, benne patkány és sajt felváltva
    c.fill(c.rect(0, 28, 32, 46), WHITE[3]); c.fill(c.rect(0, 28, 32, 29), RATPINK[1]); c.fill(c.rect(0, 45, 32, 46), RATPINK[1])
    rat(c, 9, 41, 0.75, Ramp(['#d9a0b0', '#eeb6c4', '#f6c9d4', '#fbdde4'], '#b87088'), eye=rgb('#b87088'))
    cheese(c, 21, 41, 8, 7)
    # alul fehér csempe
    c.fill(c.rect(0, 272, 32, 276), RATPINK[1]); c.fill(c.rect(0, 272, 32, 273), RATPINK[3])
    for ty in range(276, 384, 16):
        for tx in (0, 16):
            c.fill(c.rect(tx, ty, tx + 16, ty + 16), rgb('#f4f6f8'))
            c.fill(c.rect(tx, ty, tx + 15, ty + 1), rgb('#ffffff')); c.fill(c.rect(tx, ty, tx + 1, ty + 15), rgb('#ffffff'))
            c.fill(c.rect(tx, ty + 14, tx + 15, ty + 15), rgb('#dfe5ea')); c.fill(c.rect(tx + 14, ty, tx + 15, ty + 15), rgb('#dfe5ea'))
            c.fill(c.rect(tx, ty + 15, tx + 16, ty + 16), rgb('#c3ccd6')); c.fill(c.rect(tx + 15, ty, tx + 16, ty + 16), rgb('#c3ccd6'))
    return c


def patkany_window():
    c, (x0, x1, y0, y1) = env.window_base(mid_band(patkany_wall()), '#e3d59a', WHITE, knob='#6f7684')
    env.curtain_rod(c, (x0, x1, y0, y1), STEEL)
    # sajtmintás fodor
    for x in range(x0 - 10, x1 + 10):
        end = y0 + 9 + (2 if (x // 4) % 2 else 0) + (1 if x % 4 in (1, 2) else 0)
        for y in range(y0 - 7, end):
            col = CHEESE[2] if (x - x0) % 9 != 8 else CHEESE[1]
            c.px(x, y, col)
        c.px(x, end, CHEESE.line)
    for (hx, hy) in ((x0 - 4, y0 - 1), (x0 + 9, y0 + 3), (x0 + 22, y0 - 2), (x0 + 35, y0 + 4), (x0 + 47, y0 - 1), (x1 + 3, y0 + 3)):
        c.fill(c.ellipse(hx, hy, 2.2, 1.8), CHEESE[1]); c.fill(c.ellipse(hx, hy - 0.6, 2.2, 1.1) & ~c.ellipse(hx, hy + 0.4, 2.2, 1.4), CHEESE[0])
    c.fill(c.rect(x0 - 10, y0 - 7, x1 + 10, y0 - 6), CHEESE[3])
    return c


def patkany_maze():
    """Útvesztő-terv: az elején a patkány, a végén a sajt."""
    c, (x0, y0, x1, y1) = poster(36, 36, '#f7fafc', border=None)
    ink = rgb('#2c4a7a')
    n = 6
    cw = (x1 - x0) / n
    rnd = np.random.default_rng(21)
    c.fill(c.rect(x0, y0, x1, y0 + 0.5), ink); c.fill(c.rect(x0, y1 - 0.5, x1, y1), ink)
    c.fill(c.rect(x0, y0, x0 + 0.5, y1), ink); c.fill(c.rect(x1 - 0.5, y0, x1, y1), ink)
    for i in range(n):
        for j in range(n):
            if (i, j) in ((0, 0), (n - 1, n - 1)):
                continue
            if rnd.random() < 0.55 and j < n - 1:
                c.fill(c.rect(x0 + i * cw, y0 + (j + 1) * cw, x0 + (i + 1) * cw + 0.5, y0 + (j + 1) * cw + 0.5), ink)
            if rnd.random() < 0.5 and i < n - 1:
                c.fill(c.rect(x0 + (i + 1) * cw, y0 + j * cw, x0 + (i + 1) * cw + 0.5, y0 + (j + 1) * cw + 0.5), ink)
    path = [(0.5, 0.5), (0.5, 1.5), (1.5, 1.5), (1.5, 2.5), (2.5, 2.5), (2.5, 3.5), (3.5, 3.5), (3.5, 4.5), (4.5, 4.5), (4.5, 5.5), (5.5, 5.5)]
    for (ax, ay), (bx, by) in zip(path, path[1:]):
        c.fill(c.rect(x0 + min(ax, bx) * cw - 1.2, y0 + min(ay, by) * cw - 1.2, x0 + max(ax, bx) * cw + 1.2, y0 + max(ay, by) * cw + 1.2), rgb('#f7fafc'))
        for t in np.arange(0, 1.01, 0.34):
            c.dot(x0 + (ax + (bx - ax) * t) * cw, y0 + (ay + (by - ay) * t) * cw, RED[1])
    rat(c, x0 + 0.5 * cw, y0 + 0.5 * cw + 2, 0.42, tail=False)
    cheese(c, x1 - cw + 0.8, y1 - 1.2, cw - 1.8, cw - 2)
    return c


def patkany_growth():
    """Növekedési tábla: a kis patkányból nagy patkány lesz."""
    c, (x0, y0, x1, y1) = poster(28, 44, '#fff4f7', border='#eb9fb0', curl=False)
    cx = (x0 + x1) / 2
    ctext(c, cx, y0 + 0.5, 'NÖVÜNK', RATPINK[0])
    c.vl(x0 + 1, y0 + 7, y1 - 1, SLATE[2])
    for i, y in enumerate(np.arange(y1 - 1.5, y0 + 7, -2.5)):
        c.hl(x0 + 1, x0 + (3.5 if i % 4 == 0 else 2.5), y, SLATE[2])
    for (ry, s) in ((y0 + 15, 0.55), (y0 + 26, 0.85), (y1 - 1.5, 1.2)):
        rat(c, cx + 2.5, ry, s)
        c.line(x0 + 4, ry + 0.4, x1 - 1, ry + 0.4, RATPINK[1])
    heart(c, x1 - 8, y0 + 7.5, RED[2], hi=RED[3])
    return c


def patkany_baby():
    """Bekeretezett fénykép: alvó patkánybébi takaró alatt."""
    c, (x0, y0, x1, y1) = framed(30, 26, Ramp(['#c9788e', '#eb9fb0', '#f9c3cf', '#ffe1e8'], '#7a3f50'), thick=3)
    clip = c.rect(x0, y0, x1, y1)
    c.fill(clip, rgb('#dff0f8'))
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    c.fill(c.ellipse(cx, y1 + 2, 14, 7) & clip, rgb('#fbf5e4'))            # párna
    body = c.ellipse(cx - 1, cy + 1.5, 6.5, 4) & clip
    c.ball(body, cx - 1, cy, 8, 6, RATPINK)
    c.fill(c.ellipse(cx - 6, cy - 2.2, 1.6, 1.6) & clip, RATPINK[1]); c.dot(cx - 6, cy - 2.2, RATPINK[3])
    T.draw_eye(c, cx - 3.8, cy + 0.5, 1.0, INK, closed=True, line=RATPINK.line)
    c.dot(cx - 7.5, cy + 2, RATPINK[0])
    blanket = c.poly([(cx - 1, cy - 1), (x1, cy - 3), (x1, y1), (cx - 3, y1)]) & clip
    c.fill(blanket, BLUE[2])
    for k in range(4):
        c.line(cx - 1 + k * 3, cy - 1 - k * 0.5, cx - 3 + k * 3, y1, BLUE[3], mask=blanket)
    c.hl(cx - 1, x1, cy - 1, WHITE[3])
    text(c, x1 - 6, y0 + 0.5, 'Z', SLATE[2]); text(c, x1 - 9.5, y0 + 3, 'Z', SLATE[3])
    return c


def patkany_cage():
    """Fali ketrec: benne futókerék, és valaki szorgalmasan fut benne."""
    c = Canvas(50, 38)
    bevel(c, 0, 33, 50, 38, Ramp(['#2f6fa8', '#4a8cc4', '#6aa8dc', '#9ccaf0'], '#1a3f66'))
    c.fill(c.rect(2, 30, 48, 33), rgb('#e8d9a8')); speck(c, c.rect(2, 30, 48, 33), ['#d2bf86', '#f6ebc4'], 0.3, 3)   # forgács
    # futókerék
    wx, wy, R = 17, 19, 11
    ring = c.ellipse(wx, wy, R, R) & ~c.ellipse(wx, wy, R - 2, R - 2)
    c.fill(ring, ORANGE[2]); c.fill(c.edge_of(c.ellipse(wx, wy, R, R), ((0, -1), (-1, 0))), ORANGE[3])
    for i in range(16):
        a = i * math.pi / 8
        c.line(wx + math.cos(a) * (R - 2), wy + math.sin(a) * (R - 2), wx + math.cos(a) * R, wy + math.sin(a) * R, ORANGE[0])
    c.fill(c.rect(wx - 0.5, wy, wx + 0.5, 31), STEEL[1])
    rat(c, wx - 0.5, wy + R - 2.2, 0.8)
    c.fill(c.ellipse(wx, wy, 1.2, 1.2), STEEL[2])
    # itató és etetőtál
    bot = c.rect(38, 6, 43, 20)
    c.a[bot] = (190, 225, 245, 170)
    c.fill(c.rect(38, 11, 43, 20), (120, 190, 235, 220)); c.vl(39, 7, 19, (255, 255, 255, 200))
    c.fill(c.rect(38, 4.5, 43, 6), BLUE[1]); c.fill(c.rect(40, 20, 41, 24), STEEL[2]); c.dot(39.5, 24, STEEL[3])
    bowl = c.poly([(32, 27), (44, 27), (42.5, 31), (33.5, 31)])
    c.fill(bowl, RED[2]); c.hl(32, 44, 27, RED[3])
    cheese(c, 34.5, 27.5, 6, 4)
    # rács
    for x in np.arange(1, 50, 4):
        c.vl(x, 1, 33, STEEL[2]); c.vl(x + 0.5, 1, 33, STEEL[0])
    for y in (1, 16.5):
        c.hl(1, 49.5, y, STEEL[3]); c.hl(1, 49.5, y + 0.5, STEEL[1])
    bevel(c, 0, 0, 50, 2.5, STEEL)
    return c


def patkany_shelf():
    """Polc cumisüvegekkel, sajttal és csörgővel."""
    c = Canvas(46, 26)
    bevel(c, 0, 20, 46, 23.5, WHITE)
    for x in (6, 38):
        br = c.poly([(x, 23.5), (x + 2, 23.5), (x + 2, 26), (x, 25)])
        c.fill(br, WHITE[1])
    for i, (bx, col) in enumerate(((5, RATPINK), (13, BLUE))):         # cumisüvegek
        b = c.rect(bx, 8, bx + 5.5, 20)
        c.a[b] = (235, 245, 250, 235)
        c.fill(c.rect(bx, 12 + i * 2, bx + 5.5, 20), rgb('#fffdf2'))
        c.vl(bx + 1, 9, 19, (255, 255, 255, 255))
        for y in (11, 14, 17):
            c.hl(bx + 3.5, bx + 5.5, y, col[1])
        c.fill(c.rect(bx - 0.5, 6, bx + 6, 8), col[2]); c.hl(bx - 0.5, bx + 6, 6, col[3])
        teat = c.ellipse(bx + 2.75, 4.5, 1.6, 2.0)
        c.fill(teat, rgb('#f2d2a0')); c.dot(bx + 2.25, 3.5, rgb('#fff0d0'))
        c.fill(c.edge_of(b, ((0, 1), (1, 0), (-1, 0))), col.line)
    cheese(c, 21, 20, 11, 8.5)
    # csörgő
    rb = c.ellipse(39, 11, 4, 4)
    c.ball(rb, 39, 11, 4, 4, TEAL)
    c.fill(c.rect(34.5, 10.5, 43.5, 11.5) & rb, WHITE[3])
    c.fill(c.rect(38.4, 15, 39.6, 20), YELLOW[2]); c.fill(c.ellipse(39, 19.5, 1.6, 1.2), YELLOW[1])
    c.outline()
    return c


def patkany_incubator():
    """Melegítőlámpás bölcső: három patkánybébi alszik benne."""
    c = Canvas(52, 50)
    # kocsi
    for x in (6, 44):
        c.fill(c.rect(x, 34, x + 2, 46), STEEL[1]); c.vl(x, 34, 46, STEEL[3])
        wh = c.ellipse(x + 1, 47.5, 2.4, 2.4)
        c.ball(wh, x + 1, 47.5, 2.4, 2.4, BLACK); c.dot(x + 1, 47.5, STEEL[2])
    bevel(c, 3, 40, 49, 43, STEEL)
    bevel(c, 2, 30, 50, 35, WHITE)
    for (bx, col) in ((8, TOXIC[2]), (12, RED[2]), (16, YELLOW[2])):
        c.fill(c.ellipse(bx, 32.5, 1.0, 1.0), col)
    c.fill(c.rect(34, 31.5, 46, 33.5), BLACK[1])
    for k, x in enumerate(np.arange(35, 45.5, 1)):                     # szívhang-görbe
        c.dot(x, 32.5 - (1.0 if k in (3, 8) else 0) + (0.5 if k in (4, 9) else 0), TOXIC[3])
    # üvegbúra
    dome = (c.rect(4, 14, 48, 30) | c.ellipse(26, 14, 22, 9)) & c.rect(0, 0, 52, 30)
    c.a[dome] = (200, 232, 245, 95)
    c.fill(c.rect(6, 25, 46, 30), rgb('#fbf5e4')); c.hl(6, 46, 25, rgb('#ffffff'))            # matrac
    for i, bx in enumerate((14, 26, 38)):
        body = c.ellipse(bx, 23.2, 4.2, 2.6)
        c.ball(body, bx, 22.5, 5, 3.5, RATPINK)
        c.fill(c.ellipse(bx - 3.2, 20.8, 1.1, 1.1), RATPINK[1])
        T.draw_eye(c, bx - 2.2, 23, 0.8, INK, closed=True, line=RATPINK.line)
        c.dot(bx - 4.4, 23.8, RATPINK[0])
        if i != 1:
            blk = c.rect(bx - 0.5, 22.5, bx + 4.6, 25.5)
            c.fill(blk, (BLUE if i == 0 else YELLOW)[2]); c.hl(bx - 0.5, bx + 4.6, 22.5, WHITE[3])
    edge = c.edge_of(dome, ((0, -1), (-1, 0), (1, 0)))
    c.fill(edge, (240, 250, 255, 255))
    arc = c.ellipse(26, 14, 18, 6) & ~c.ellipse(26, 14.8, 18, 6) & c.rect(10, 0, 30, 14)
    c.fill(arc, (255, 255, 255, 200))
    # melegítőlámpa
    c.fill(c.rect(25.4, 0, 26.6, 4), STEEL[1])
    lamp = c.poly([(22, 4), (30, 4), (33, 9), (19, 9)])
    c.ball(lamp, 26, 5, 9, 6, RED)
    c.fill(c.rect(21, 9, 31, 10.2), rgb('#ffe27a'))
    for k in range(-2, 3):
        c.line(26 + k * 2.2, 11, 26 + k * 3.6, 16, (255, 226, 122, 110))
    heart(c, 40, 15, RED[2], hi=RED[3])
    c.outline()
    return c


def patkany_cheese():
    """Óriási sajt raklapon; valaki alagutat rágott bele."""
    c = Canvas(50, 38)
    for x in (4, 22, 40):
        bevel(c, x, 33, x + 6, 38, WOOD, base=1)
    bevel(c, 1, 30, 49, 33.5, WOOD)
    m = c.poly([(4, 30), (46, 30), (46, 5), (30, 2), (4, 13)])
    c.fill(m, CHEESE[2])
    top = c.poly([(4, 13), (30, 2), (46, 5), (22, 16)])
    c.fill(top & m, CHEESE[3])
    c.line(4, 13, 22, 16, CHEESE[1]); c.line(22, 16, 46, 5, CHEESE[1]); c.line(22, 16, 22, 30, CHEESE[1])
    side = c.poly([(22, 16), (46, 5), (46, 30), (22, 30)])
    L = 0.55 - 0.18 * (c.X - 22) / 24
    c.tone(side, L, CHEESE, (0.2, 0.42, 0.9))
    for (hx, hy, hr) in ((10, 22, 2.6), (16, 26.5, 1.4), (8, 17.5, 1.3), (30, 22, 2.2), (39, 14, 2.6), (41, 25, 1.6), (33, 11.5, 1.2), (27, 27, 1.2), (17, 18.5, 1.0)):
        hole = c.ellipse(hx, hy, hr, hr * 0.9)
        c.fill(hole, CHEESE[1]); c.fill(c.ellipse(hx, hy - hr * 0.35, hr, hr * 0.6) & hole, CHEESE[0])
    # alagút, amiből egy farok lóg ki
    tun = c.ellipse(36, 20.5, 3.4, 3.2)
    c.fill(tun, rgb('#6a4408')); c.fill(c.ellipse(36, 21.3, 2.8, 2.4), rgb('#4a2e04'))
    tl = c.curve([(36, 22), (39, 25), (42, 24), (44.5, 26.5)], 0.6, 0.35)
    c.fill(tl, RATPINK[1]); c.rim(tl, hi=RATPINK[3])
    c.outline()
    rat(c, 13, 13.2, 0.8, flip=True)                                   # egy másik a tetején őrködik
    return c


def patkany():
    return {'wall': patkany_wall, 'baseboard': lambda: baseboard(WHITE, stripe='#eb9fb0'), 'window': patkany_window,
            'pic': [patkany_maze, patkany_growth, patkany_baby],
            'decor': [patkany_cage, patkany_shelf], 'furn': [patkany_incubator, patkany_cheese]}


# ================================================================ 8. emelet: Kísérleti labor

LABTEAL = Ramp(['#3d6f78', '#56909a', '#78b2ba', '#a6d6da'], '#1d3d44')
PURPLE = Ramp(['#5a2f8a', '#7d47b8', '#a56be0', '#d0a6f7'], '#2f154d')


def labor_wall():
    """Fehér falpanelek szegecsekkel, felül veszélycsík, alul fémburkolat szellőzővel és csővel."""
    c = tall_wall()
    c.fill(c.rect(0, 0, 32, 384), LABWHITE[2])
    speck(c, c.rect(0, 0, 32, 280), [LABWHITE[1], LABWHITE[3]], 0.04, 7)
    c.fill(c.rect(0, 0, 1, 280), LABWHITE[0]); c.fill(c.rect(1, 0, 2, 280), LABWHITE[3])           # panelillesztés
    for y in (96, 192):
        c.fill(c.rect(0, y, 32, y + 1), LABWHITE[0]); c.fill(c.rect(0, y + 1, 32, y + 2), LABWHITE[3])
    for y in (40, 90, 102, 186, 198, 254):
        for x in (4, 29):
            c.px(x, y, LABWHITE[0]); c.px(x, y - 1, LABWHITE[3])
    # felül veszélycsík
    hazard(c, c.rect(0, 14, 32, 24), 0, 14, period=16.0)
    c.fill(c.rect(0, 13, 32, 14), rgb('#24262c')); c.fill(c.rect(0, 24, 32, 25), rgb('#24262c'))
    c.fill(c.rect(0, 25, 32, 26), LABWHITE[0])
    # cső a burkolat fölött: zöld folyadék megy benne
    pipe = c.rect(0, 262, 32, 270)
    c.tube(pipe, 0, 266, 32, 266, 4.2, LABTEAL)
    c.fill(c.rect(0, 261, 32, 262), LABTEAL.line); c.fill(c.rect(0, 270, 32, 271), LABTEAL.line)
    c.fill(c.rect(14, 260, 19, 272), STEEL.line); c.fill(c.rect(15, 260, 18, 272), STEEL[2]); c.fill(c.rect(15, 260, 16, 272), STEEL[3])
    c.fill(c.rect(5, 264, 11, 268), rgb('#1d3d44')); c.fill(c.rect(6, 265, 10, 267), TOXIC[2]); c.px(7, 265, TOXIC[3])   # kémlelőablak
    # alul fémburkolat
    c.fill(c.rect(0, 280, 32, 384), LABTEAL[1])
    c.fill(c.rect(0, 280, 32, 281), LABTEAL.line); c.fill(c.rect(0, 281, 32, 282), LABTEAL[3])
    speck(c, c.rect(0, 282, 32, 384), [LABTEAL[0], LABTEAL[2]], 0.05, 3)
    c.fill(c.rect(0, 280, 1, 384), LABTEAL[0]); c.fill(c.rect(1, 282, 2, 384), LABTEAL[2])
    for y in range(300, 332, 5):                                       # szellőzőrács
        c.fill(c.rect(7, y, 27, y + 2), LABTEAL.line); c.fill(c.rect(7, y + 2, 27, y + 3), LABTEAL[3])
    for (x, y) in ((4, 286), (29, 286), (4, 378), (29, 378)):
        c.px(x, y, LABTEAL[3]); c.px(x, y + 1, LABTEAL.line)
    # zöld trutyi szivárog a szellőzőből
    for (x, ln) in ((11, 16), (12, 22), (19, 12), (24, 18)):
        c.fill(c.rect(x, 330, x + 1, 330 + ln), TOXIC[2]); c.px(x, 330 + ln, TOXIC[3]); c.px(x, 331 + ln, TOXIC[1])
    c.fill(c.rect(9, 329, 26, 331), TOXIC[1]); c.fill(c.rect(10, 329, 24, 330), TOXIC[3])
    return c


def labor_window():
    c, (x0, x1, y0, y1) = env.window_base(mid_band(labor_wall()), '#b9c5cf', STEEL, knob='#2a3138')
    # karantén: két ferde veszélyszalag az üvegen
    for (ax, ay, bx, by) in ((x0, y0 + 14, x1, y0 + 46), (x0, y1 - 14, x1, y1 - 44)):
        band = c.poly([(ax, ay - 4), (bx, by - 4), (bx, by + 4), (ax, ay + 4)]) & c.rect(x0, y0, x1, y1)
        hazard(c, band, ax, ay, period=10.0, slope=-0.4)
        c.fill(c.edge_of(band, ((0, -1), (0, 1))), rgb('#24262c'))
    # a sarokban már bekúszott egy inda
    B.vine(c, [(x1 + 3, y0 - 4), (x1 - 6, y0 + 6), (x1 - 12, y0 + 20), (x1 - 7, y0 + 34)], 1.6, 0.8)
    for (lx, ly, ln, ang, r) in ((x1 - 6, y0 + 6, 9, math.pi - 0.3, B.LEAF), (x1 - 12, y0 + 20, 10, math.pi + 0.5, B.LEAF_Y), (x1 - 9, y0 + 27, 8, 0.4, B.LEAF), (x1 - 7, y0 + 34, 7, 1.4, B.LEAF_Y)):
        B.leaf(c, lx, ly, ln, ang, r, veins=False)
    B.tendril(c, x1 - 13, y0 + 12, -1, 3.0)
    return c


def labor_periodic():
    """A cica-elemek periódusos rendszere."""
    c, (x0, y0, x1, y1) = poster(46, 34, '#f4f8fb', border=None, curl=False)
    c.fill(c.rect(x0 - 1.5, y0 - 1.5, x1 + 1.5, y0 + 5.5), SLATE[1])
    ctext(c, (x0 + x1) / 2, y0 - 0.2, 'ELEMEK', WHITE[3])
    cols = ('#f7a8b8', '#ffd27a', '#a6e0a0', '#9ccaf0', '#d0a6f7', '#ffb58a')
    cw, ch = 6.6, 6.2
    cells = {(0, 0): 'CI', (5, 0): 'AU', (0, 1): 'MI', (1, 1): 'HA', (4, 1): 'DO', (5, 1): 'NY',
             (0, 2): 'TE', (1, 2): 'EJ', (2, 2): 'SA', (3, 2): 'JT', (4, 2): 'AL', (5, 2): 'UT'}
    k = 0
    for (i, j), sym in cells.items():
        cx0, cy0 = x0 + 0.5 + i * (cw + 0.3), y0 + 7 + j * (ch + 0.4)
        cell = c.rect(cx0, cy0, cx0 + cw, cy0 + ch)
        col = rgb(cols[(i + j * 2) % len(cols)])
        c.fill(cell, col); c.hl(cx0, cx0 + cw, cy0, shade(col, 1.4)); c.hl(cx0, cx0 + cw, cy0 + ch - c.u, shade(col, 0.75))
        text(c, cx0 + (cw - text_w(sym)) / 2, cy0 + 1.4, sym, shade(col, 0.42))
        k += 1
    # a középső, még felfedezetlen elem: a bab
    bx, by = x0 + 0.5 + 2.5 * (cw + 0.3), y0 + 7 + 0.5 * (ch + 0.4)
    c.fill(c.rect(bx - 6.4, by - 2.6, bx + 6.4, by + 3.2), rgb('#e6f6d8'))
    for xx in np.arange(bx - 6.4, bx + 6.4, 1.5):
        c.dot(xx, by - 2.6, TOXIC[1]); c.dot(xx, by + 2.9, TOXIC[1])
    bean = c.ellipse(bx - 2.6, by + 0.3, 2.3, 1.5, 0.3)
    c.ball(bean, bx - 2.6, by + 0.3, 2.3, 1.5, TOXIC)
    text(c, bx + 1.2, by - 1.4, '?', RED[1])
    return c


def labor_board():
    """Fehér tábla a kísérlet tervével: bab + szer = óriásbab?!"""
    c = Canvas(54, 36)
    bevel(c, 0, 0, 54, 31, STEEL)
    brd = c.rect(1.5, 1.5, 52.5, 29.5)
    c.fill(brd, rgb('#fbfdfe')); c.fill(c.inner(brd, ((0, -1), (-1, 0))), rgb('#dfe7ec'))
    ink, red, grn = rgb('#2c4a7a'), rgb('#d23a3a'), rgb('#2f8a1f')
    # 1. kis bab
    b1 = c.ellipse(7, 12, 2.2, 1.5, 0.4); c.fill(b1, TOXIC[2]); c.fill(c.edge_of(b1), grn)
    text(c, 11.5, 9.5, '+', ink)
    # 2. lombik
    fl = c.poly([(19, 6), (21, 6), (21, 10), (24, 15), (16, 15), (19, 10)])
    c.fill(fl & (c.Y > 11.5), PURPLE[2]); c.fill(c.edge_of(fl), ink)
    text(c, 26.5, 9.5, '=', ink)
    # 3. óriásbab
    B.vine(c, [(40, 27), (38.5, 20), (41.5, 13), (39.5, 6)], 1.1, 0.7)
    for (lx, ly, ln, ang) in ((38.5, 20, 6, math.pi + 0.3), (41.5, 13, 6, -0.3), (39.5, 7, 5, math.pi + 0.6), (40, 24, 5, 0.3)):
        B.leaf(c, lx, ly, ln, ang, B.LEAF, veins=False)
    text(c, 46, 4, '?', red); text(c, 49.8, 4, '!', red)
    # jegyzetek: görbe felfelé, aláhúzás, áthúzott "NE"
    c.polyline([(4, 26), (9, 25.5), (14, 24), (18, 21), (21, 17.5)], red)
    c.polyline([(19.5, 17.5), (21, 17.5), (21, 19)], red)
    c.hl(4, 22, 27, ink); c.vl(4, 17, 27, ink)
    text(c, 24.5, 20.5, 'BAB', grn)
    c.line(24, 27.5, 36, 27, red); c.line(24, 28.5, 35, 28.2, red)
    c.fill(c.ellipse(46.5, 22, 4.2, 4.2) & ~c.ellipse(46.5, 22, 3.6, 3.6), red)      # bekarikázott felkiáltás
    text(c, 46, 19.6, '!', red)
    # tálca filcekkel és szivaccsal
    bevel(c, 6, 31, 48, 34, STEEL)
    for (mx, col) in ((11, red), (17, ink), (23, grn)):
        c.fill(c.rect(mx, 30, mx + 4.5, 31), col); c.fill(c.rect(mx + 4.5, 30, mx + 5.5, 31), WHITE[2])
    c.fill(c.rect(36, 29, 43, 31), SLATE[2]); c.hl(36, 43, 29, SLATE[3])
    return c


def labor_warning():
    """Figyelmeztető tábla: vigyázat, növő bab!"""
    c = Canvas(30, 38)
    bevel(c, 0, 0, 30, 38, Ramp(['#c9a016', '#f2c230', '#fbdc5a', '#fff2a8'], '#3a2e08'))
    for (x, y) in ((2.5, 2.5), (27.5, 2.5), (2.5, 35.5), (27.5, 35.5)):
        bolt(c, x, y)
    tri = c.poly([(15, 4), (27, 25), (3, 25)])
    c.fill(tri, rgb('#24262c'))
    c.fill(c.poly([(15, 7.2), (24.3, 23.4), (5.7, 23.4)]), rgb('#fbdc5a'))
    blk = rgb('#24262c')
    c.fill(c.curve([(15, 23.4), (14.6, 19), (15.4, 15), (15, 12)], 0.75, 0.6), blk)
    for (lx, ly, ln, ang) in ((14.7, 19.5, 5.5, math.pi + 0.55), (15.3, 16.5, 5.5, -0.55), (15, 12.5, 4.5, -math.pi / 2 - 0.5), (15, 12.5, 4.5, -math.pi / 2 + 0.5)):
        c.fill(c.ellipse(lx + math.cos(ang) * ln / 2, ly + math.sin(ang) * ln / 2, ln / 2, ln * 0.27, ang), blk)
    c.fill(c.rect(3, 27.5, 27, 35), rgb('#24262c'))
    ctext(c, 15, 29.2, 'VESZÉLY', rgb('#fbdc5a'))
    return c


def labor_flasks():
    """Polc lombikokkal és kémcsövekkel; az egyikben már kicsírázott a bab."""
    c = Canvas(52, 34)
    bevel(c, 0, 27, 52, 30.5, STEEL)
    for x in (5, 45):
        c.fill(c.poly([(x, 30.5), (x + 2, 30.5), (x + 2, 34), (x, 32.5)]), STEEL[1])
    flask(c, 8, 27, 11, 15, TOXIC, 0.5, bubbles=5, seed=2)
    for (bx, by) in ((7, 9), (9.5, 6.5), (8, 3.5)):                    # felszálló buborékok
        c.fill(c.ellipse(bx, by, 1.1, 1.1) & ~c.ellipse(bx, by, 0.55, 0.55), TOXIC[2])
    # gömblombik állványon
    rb = c.ellipse(21, 19, 5.5, 5.5) | c.rect(19.6, 9, 22.4, 15)
    c.a[rb] = (225, 242, 250, 120)
    liq = rb & (c.Y > 19.5)
    c.fill(liq, PURPLE[2]); c.fill(liq & (c.Y < 20.5), PURPLE[3]); c.fill(liq & (c.X > 23.5), PURPLE[1])
    c.fill(c.edge_of(rb, ((-1, 0), (1, 0), (0, 1))), (150, 190, 210, 255))
    c.dot(18.5, 16.5, (255, 255, 255, 255)); c.dot(18, 17.5, (255, 255, 255, 255))
    c.fill(c.rect(19, 8.3, 23, 9.3), (200, 228, 240, 255))
    c.fill(c.rect(16, 24.5, 26, 25.5), STEEL[1]); c.fill(c.rect(17, 25.5, 18, 27), STEEL[0]); c.fill(c.rect(24, 25.5, 25, 27), STEEL[0])
    # kémcsőállvány
    for i, liq_r in enumerate((RED, BLUE, YELLOW, TOXIC)):
        tx = 30.5 + i * 3.6
        tube_m = c.rect(tx, 11, tx + 2.4, 24.5) | c.ellipse(tx + 1.2, 24.5, 1.2, 1.2)
        c.a[tube_m] = (225, 242, 250, 120)
        lv = (17, 19.5, 15.5, 13.5)[i]
        c.fill(tube_m & (c.Y > lv), liq_r[2]); c.fill(tube_m & (c.Y > lv) & (c.Y < lv + 1), liq_r[3])
        c.fill(c.edge_of(tube_m, ((-1, 0), (1, 0), (0, 1))), (150, 190, 210, 255))
        c.fill(c.rect(tx - c.u, 10.5, tx + 2.4 + c.u, 11.5), (200, 228, 240, 255))
    bevel(c, 29, 18.5, 45.5, 20.5, WOOD)
    c.fill(c.rect(29.5, 20.5, 31, 27), WOOD[1]); c.fill(c.rect(43.5, 20.5, 45, 27), WOOD[1]); bevel(c, 29, 25.5, 45.5, 27.2, WOOD)
    # a zöld kémcsőből kinőtt egy csíra
    B.vine(c, [(42.5, 13.5), (42.2, 8), (44, 4.5), (47, 3)], 0.8, 0.5)
    B.leaf(c, 42.2, 8, 6, math.pi + 0.4, B.LEAF_Y, veins=False); B.leaf(c, 44, 4.5, 6, -1.0, B.LEAF, veins=False); B.leaf(c, 47, 3, 5, 0.3, B.LEAF_Y, veins=False)
    c.outline()
    return c


def labor_monitor():
    """Fali műszer: a növekedési görbe kiszaladt a képernyőről, villog a vészlámpa."""
    c = Canvas(44, 40)
    # vészlámpa
    lamp = c.ellipse(22, 5.5, 4.5, 4.5) & c.rect(0, 0, 44, 6.5)
    c.ball(lamp, 21, 4, 5, 5, RED)
    c.fill(c.rect(16.5, 6.5, 27.5, 8.5), STEEL[1]); c.hl(16.5, 27.5, 6.5, STEEL[3])
    for (ax, ay, bx, by) in ((14, 4.5, 11, 3.5), (30, 4.5, 33, 3.5), (15.5, 1.5, 13.5, -0.5 + 1), (28.5, 1.5, 30.5, 0.5)):
        c.line(ax, ay, bx, by, RED[2])
    bevel(c, 1, 8, 43, 40, LABWHITE)
    scr = c.rect(4, 11, 40, 30)
    c.fill(scr, rgb('#0f2a1c'))
    for x in np.arange(4, 40, 4):
        c.vl(x, 11, 30, rgb('#17402a'))
    for y in np.arange(11, 30, 4):
        c.hl(4, 40, y, rgb('#17402a'))
    pts = [(4.5, 28), (12, 27.5), (18, 26.5), (23, 24.5), (27, 21), (30, 16.5), (32, 11.2)]
    c.polyline(pts, TOXIC[2], scr); c.polyline([(x, y + c.u) for x, y in pts], TOXIC[0], scr)
    c.fill(c.poly([(32, 11), (30.2, 14), (33.8, 14)]) & scr, TOXIC[3])
    text(c, 6, 12.5, 'BAB', TOXIC[3])
    c.fill(c.rect(34, 23.5, 39, 29), RED[1]); text(c, 36.2, 24.5, '!', WHITE[3])
    c.fill(c.inner(scr, ((0, -1), (-1, 0))), rgb('#081710'))
    # gombok és kijelző
    for i, col in enumerate((RED[2], YELLOW[2], TOXIC[2])):
        c.fill(c.ellipse(7 + i * 4.5, 34.5, 1.5, 1.5), col); c.dot(6.5 + i * 4.5, 34, WHITE[3])
    c.fill(c.rect(20, 32, 34.5, 37.5), BLACK[1])
    text(c, 21.2, 33, '9999', RED[2])
    kn = c.ellipse(38, 35, 2, 2); c.ball(kn, 38, 35, 2, 2, STEEL); c.line(38, 35, 39.2, 33.8, BLACK[0])
    # egy inda már átfonta a sarkát
    B.vine(c, [(44, 26), (40, 30), (42, 35), (37.5, 39.5)], 1.2, 0.7)
    B.leaf(c, 40, 30, 7, math.pi + 0.2, B.LEAF, veins=False); B.leaf(c, 42, 35, 6, 0.5, B.LEAF_Y, veins=False)
    c.outline()
    return c


def labor_bench():
    """Laborasztal mikroszkóppal és Bunsen-égővel; a Petri-csészében csírázik a bab."""
    c = Canvas(60, 46)
    # asztal
    for x in (3, 54):
        c.fill(c.rect(x, 24, x + 3, 46), STEEL[1]); c.vl(x, 24, 46, STEEL[3]); c.vl(x + 2.5, 24, 46, STEEL[0])
    bevel(c, 6, 26, 54, 42, LABWHITE)
    for x in (7.5, 30.5):
        bevel(c, x, 27.5, x + 22, 40.5, LABWHITE, base=1)
        c.fill(c.rect(x + 8, 30, x + 14, 31.5), STEEL[1]); c.hl(x + 8, x + 14, 30, STEEL[3])
    bevel(c, 0, 20, 60, 24.5, Ramp(['#20242b', '#30353e', '#454b57', '#6a7280'], '#101216'))
    # mikroszkóp
    c.fill(c.rect(4, 18, 16, 20), BLACK[1]); c.hl(4, 16, 18, BLACK[3])
    arm = c.curve([(13.5, 18), (15, 11), (11, 5.5)], 1.3, 1.3)
    c.fill(arm, LABWHITE[1]); c.rim(arm, hi=LABWHITE[3], lo=LABWHITE[0])
    tb = c.capsule(11.5, 3, 8, 11, 1.6)
    c.tube(tb, 11.5, 3, 8, 11, 1.8, BLACK)
    c.fill(c.capsule(12.2, 1.6, 11.6, 3, 1.1), STEEL[2])
    c.fill(c.rect(5.5, 13, 12, 14.3), BLACK[2]); c.fill(c.rect(7, 11.5, 9, 13), STEEL[2])
    kn = c.ellipse(15.3, 13, 1.5, 1.5); c.ball(kn, 15.3, 13, 1.5, 1.5, STEEL)
    # Petri-csésze csírával
    dish = c.rect(20, 18, 30, 20)
    c.a[dish] = (225, 242, 250, 140); c.hl(20, 30, 18, (255, 255, 255, 220)); c.fill(c.rect(21, 19, 29, 20), TOXIC[1])
    bean = c.ellipse(25, 18.3, 2, 1.3); c.ball(bean, 25, 18.3, 2, 1.3, TOXIC)
    B.vine(c, [(25, 17.5), (24.4, 13), (26, 9.5)], 0.7, 0.5)
    B.leaf(c, 24.4, 13, 5, math.pi + 0.3, B.LEAF_Y, veins=False); B.leaf(c, 26, 9.5, 5, -0.6, B.LEAF, veins=False); B.leaf(c, 26, 9.5, 4, -2.2, B.LEAF_Y, veins=False)
    # Bunsen-égő, fölötte lombik állványon
    c.fill(c.rect(35.5, 18.5, 42.5, 20), STEEL[1]); c.hl(35.5, 42.5, 18.5, STEEL[3])
    c.fill(c.rect(38.2, 13.5, 39.8, 18.5), STEEL[2]); c.vl(38.2, 13.5, 18.5, STEEL[3])
    fl = c.poly([(39, 8.5), (40.6, 11.5), (39.8, 13.5), (38.2, 13.5), (37.4, 11.5)])
    c.fill(fl, rgb('#3a8cff')); c.fill(c.poly([(39, 10.5), (39.8, 12.2), (39, 13.5), (38.2, 12.2)]), rgb('#bfe0ff'))
    c.fill(c.rect(33, 8, 45, 8.8), STEEL[1])
    for x in (33, 44.2):
        c.fill(c.rect(x, 8, x + 0.8, 20), STEEL[0])
    flask(c, 39, 8, 9, 9, TOXIC, 0.6, bubbles=4, seed=5)
    # jegyzetfüzet és toll
    c.fill(c.rect(47, 18.6, 57, 20), WHITE[3]); c.fill(c.rect(47, 19.5, 57, 20), WHITE[1])
    c.hl(48, 55, 19, rgb('#9aa0ac'))
    c.line(49, 18, 56, 16.5, BLUE[1]); c.dot(56.2, 16.4, BLUE[3])
    # kiömlött trutyi csorog le az asztal széléről
    sp = c.ellipse(31.5, 20.3, 3.5, 0.9); c.fill(sp, TOXIC[2])
    for (x, ln) in ((30, 6), (31.5, 10), (33, 4)):
        c.fill(c.rect(x, 24.5, x + 1, 24.5 + ln), TOXIC[2]); c.dot(x + 0.25, 24.5 + ln, TOXIC[3]); c.vl(x, 24.5, 24.5 + ln, TOXIC[3])
    c.fill(c.rect(29.5, 20.5, 34, 24.5), TOXIC[2]); c.vl(29.5, 20.5, 24.5, TOXIC[3])
    c.outline()
    return c


def labor_growrack():
    """Növesztőállvány lila lámpákkal: a csemeték balról jobbra egyre nagyobbak,
    az utolsó már kinőtt belőle."""
    c = Canvas(52, 66)
    x0, x1, top = 2, 50, 12
    for x in (x0, x1 - 2.5):
        c.fill(c.rect(x, top, x + 2.5, 66), STEEL[1]); c.vl(x, top, 66, STEEL[3]); c.vl(x + 2, top, 66, STEEL[0])
    shelves = (36, 60)
    for sy in shelves:
        bevel(c, x0 - 1, sy, x1 + 1, sy + 3, STEEL)
    bevel(c, x0 - 1, top - 2, x1 + 1, top + 2, STEEL)
    for ly in (top + 2, 39):                                           # lila növesztőlámpák
        c.fill(c.rect(x0 + 4, ly, x1 - 4, ly + 1.5), PURPLE[3])
        c.fill(c.rect(x0 + 4, ly + 1.5, x1 - 4, ly + 2), PURPLE[2])
        for x in np.arange(x0 + 6, x1 - 5, 5):
            beam = c.poly([(x, ly + 2), (x + 2, ly + 2), (x + 4.5, ly + 14), (x - 2.5, ly + 14)])
            c.a[beam & (c.a[:, :, 3] == 0)] = (208, 166, 247, 42)
    pot_r = Ramp(['#8a3f22', '#b85c30', '#dc8046', '#f4aa72'], '#4a1f0f')

    def pot(px_, sy, size):
        m = c.poly([(px_ - 3.2, sy - 5), (px_ + 3.2, sy - 5), (px_ + 2.4, sy), (px_ - 2.4, sy)])
        c.ball(m, px_ - 0.5, sy - 3, 4.5, 4, pot_r)
        c.fill(c.rect(px_ - 3.6, sy - 6, px_ + 3.6, sy - 4.8), pot_r[3]); c.fill(c.rect(px_ + 1.8, sy - 6, px_ + 3.6, sy - 4.8), pot_r[1])
        return m

    # alsó polc: magok és kis csírák
    for i, px_ in enumerate((11, 21, 31, 41)):
        pot(px_, 60, 1)
        h = 3 + i * 2.6
        B.vine(c, [(px_, 54.5), (px_ + (0.6 if i % 2 else -0.6), 54.5 - h * 0.6), (px_, 54.5 - h)], 0.7, 0.5)
        B.leaf(c, px_, 54.5 - h, 3.5 + i * 0.6, math.pi + 0.5, B.LEAF_Y, veins=False)
        B.leaf(c, px_, 54.5 - h, 3.5 + i * 0.6, -0.5, B.LEAF, veins=False)
    # felső polc: egyre nagyobbak; a jobb szélső áttörte a tetőt
    for i, px_ in enumerate((11, 23)):
        pot(px_, 36, 1)
        h = 9 + i * 5
        B.vine(c, [(px_, 30.5), (px_ - 1, 30.5 - h * 0.5), (px_ + 0.8, 30.5 - h)], 0.9, 0.6)
        for k in range(2 + i):
            yy = 30.5 - h * (k + 1) / (2 + i)
            B.leaf(c, px_, yy, 6, math.pi + 0.4 if k % 2 else -0.4, B.LEAF if k % 2 else B.LEAF_Y, veins=False)
    pot(38, 36, 1)
    B.vine(c, [(38, 30.5), (36, 24), (39.5, 16), (37, 9), (40, 1)], 2.0, 1.2)
    for (lx, ly, ln, ang, r) in ((36, 24, 9, math.pi + 0.3, B.LEAF), (39.5, 16, 10, -0.3, B.LEAF_Y), (37, 9.5, 9, math.pi + 0.5, B.LEAF), (40, 2.5, 8, -0.7, B.LEAF), (39, 21, 7, 0.4, B.LEAF)):
        B.leaf(c, lx, ly, ln, ang, r, veins=ln >= 9)
    B.tendril(c, 41, 12, 1, 3.0)
    # a törött tetőlemez darabjai
    for (ax, ay, bx, by) in ((34, 10.5, 30.5, 7), (43, 10.5, 46.5, 6.5)):
        pl = c.poly([(ax, ay), (bx, by), (bx + 0.8, by + 1.6), (ax + 0.6, ay + 1.6)])
        c.fill(pl, STEEL[2]); c.rim(pl, hi=STEEL[3])
    hazard(c, c.rect(x0 + 2.5, 62.5, x1 - 2.5, 64), 0, 0, period=4.0)
    c.outline()
    return c


def labor():
    return {'wall': labor_wall, 'baseboard': lambda: baseboard(STEEL, stripe='#f2c230'), 'window': labor_window,
            'pic': [labor_periodic, labor_board, labor_warning],
            'decor': [labor_flasks, labor_monitor], 'furn': [labor_bench, labor_growrack]}


# ================================================================ 9. emelet: Romos játszóház

FADEBLUE = Ramp(['#7f9aa6', '#97b2bd', '#aec6cf', '#c7dbe2'], '#4a606a')
FADEYEL = Ramp(['#a88f54', '#c4aa6a', '#d9c285', '#ead9a8'], '#5e4f2c')
MOSS = Ramp(['#3f5a2a', '#587a36', '#779a48', '#9dba68'], '#263a18')
GRIME = (70, 62, 50)


def grime(c, mask, y0, y1, strength=0.45, col=GRIME):
    """Felfelé halványuló kosz a maszkon belül (y0: ahol kezdődik, y1: ahol a legerősebb)."""
    t = np.clip((c.Y - y0) / (y1 - y0), 0, 1) ** 1.6 * strength
    rnd = np.random.default_rng(11).random(c.X.shape)
    t = np.where(rnd < 0.5, t * 0.75, t)
    a = c.a[..., :3].astype(float)
    out = a * (1 - t[..., None]) + np.array(col) * t[..., None]
    sel = mask & (c.a[..., 3] > 0)
    c.a[..., :3][sel] = out[sel].astype(np.uint8)


def bricks(c, mask, x0, y0, bw=7.0, bh=3.5, ramp=BRICK, seed=1):
    """Téglafal a maszkon belül."""
    c.fill(mask, ramp.line)
    rnd = np.random.default_rng(seed)
    rows = int((c.h - y0) / bh) + 2
    for r in range(-1, rows):
        off = (bw / 2 if r % 2 else 0)
        for k in range(-1, int(c.w / bw) + 2):
            bx, by = x0 + k * bw + off, y0 + r * bh
            br = c.rect(bx + c.u, by + c.u, bx + bw, by + bh) & mask
            if not br.any():
                continue
            tone_i = int(rnd.choice([1, 1, 2, 2, 2, 0]))
            c.fill(br, ramp[tone_i])
            c.fill(c.rect(bx + c.u, by + c.u, bx + bw, by + 2 * c.u) & mask, ramp[min(3, tone_i + 1)])


def blob(c, cx, cy, rx, ry, seed, n=9, rough=0.28):
    """Szabálytalan, tört szélű folt maszkja."""
    rnd = np.random.default_rng(seed)
    pts = []
    for i in range(n * 2):
        a = i * math.pi / n
        r = 1 + rnd.uniform(-rough, rough)
        pts.append((cx + math.cos(a) * rx * r, cy + math.sin(a) * ry * r))
    return c.poly(pts)


def plaster_hole(c, cx, cy, rx, ry, seed, wallcol):
    """Lehullott vakolat: szabálytalan folt, benne tégla, a szélén vakolatperem."""
    outer = blob(c, cx, cy, rx, ry, seed)
    inner = blob(c, cx + 0.5, cy + 0.6, rx - 2.2, ry - 2.0, seed)
    c.fill(outer, PLASTER[2])
    speck(c, outer, [PLASTER[1], PLASTER[3]], 0.2, seed)
    c.fill(c.edge_of(outer, ((0, -1), (-1, 0))), PLASTER[0])
    c.fill(c.edge_of(outer, ((0, 1), (1, 0))), PLASTER[3])
    bricks(c, inner, cx - rx, cy - ry, seed=seed)
    c.fill(c.edge_of(inner, ((0, -1), (-1, 0))), BRICK.line)
    return outer, inner


def jatszohaz_wall():
    """Egykor vidám, mára megfakult fal: szivárványcsík, pöttyös égkék, alul sárga
    lambéria; repedések, lepergő festék, alul kosz és moha. A csempe 96 képpont
    széles (egy faldarab), hogy a sérülések ne ismétlődjenek sűrűn."""
    W = 96
    c = tall_wall(W)
    c.fill(c.rect(0, 0, W, 384), FADEBLUE[2])
    speck(c, c.rect(0, 0, W, 270), [FADEBLUE[1], FADEBLUE[3]], 0.07, 5)
    for k in range(3):                                                  # megfakult pöttyök
        for (x, y, col) in ((8, 60, '#e4d9a8'), (24, 92, '#d9b3b3'), (14, 130, '#e4d9a8'), (4, 168, '#c9d9b0'), (26, 200, '#e4d9a8'), (12, 238, '#d9b3b3'), (20, 44, '#c9d9b0')):
            if (k, y) in ((1, 130), (2, 60), (0, 200)):
                continue                                                # néhány már lekopott
            c.fill(c.ellipse(k * 32 + x + 0.5, y + 0.5, 1.6, 1.6), rgb(col))
    for i, col in enumerate(('#c98a8a', '#d1a57e', '#d6c98c', '#9dba8c', '#8fa9c4')):
        c.fill(c.rect(0, 12 + i * 3, W, 15 + i * 3), rgb(col))
    c.fill(c.rect(0, 27, W, 28), FADEBLUE[0])
    # lepergett festékfoltok (alattuk a vakolat)
    for (cx, cy, rx, ry, sd) in ((14, 21, 7, 5, 1), (71, 17, 4, 3, 4), (44, 118, 6, 8, 2), (84, 196, 5, 6, 3), (22, 232, 4, 5, 5)):
        m = blob(c, cx, cy, rx, ry, sd, n=7)
        c.fill(m, PLASTER[2]); speck(c, m, [PLASTER[1], PLASTER[3]], 0.15, sd)
        c.fill(c.edge_of(m, ((0, -1), (-1, 0))), PLASTER[0]); c.fill(c.edge_of(m, ((0, 1),)), PLASTER[3])
    # repedések
    crack(c, [(58, 30), (55, 44), (60, 56), (56, 72), (61, 86), (58, 100)], FADEBLUE.line, FADEBLUE[3])
    crack(c, [(60, 56), (68, 62), (71, 72)], FADEBLUE.line)
    crack(c, [(56, 72), (49, 77), (47, 86)], FADEBLUE.line)
    crack(c, [(18, 150), (14, 164), (19, 176), (16, 192), (20, 204)], FADEBLUE.line, FADEBLUE[3])
    crack(c, [(14, 164), (7, 168), (5, 177)], FADEBLUE.line)
    crack(c, [(78, 232), (75, 246), (79, 258), (77, 268)], FADEBLUE.line)
    for (x, ln) in ((5, 26), (27, 44), (41, 14), (66, 30), (88, 52)):      # lecsorgó vízfoltok
        for y in range(28, 28 + ln):
            if (y + x) % 3:
                c.px(x, y, FADEBLUE[1])
    # lambéria
    c.fill(c.rect(0, 270, W, 384), FADEYEL[2])
    c.fill(c.rect(0, 266, W, 270), FADEYEL[1]); c.fill(c.rect(0, 266, W, 267), FADEYEL[3]); c.fill(c.rect(0, 270, W, 271), FADEYEL[0])
    panels = np.zeros_like(c.rect(0, 0, 1, 1))
    for x in range(0, W, 16):
        c.fill(c.rect(x, 271, x + 1, 384), FADEYEL[0]); c.fill(c.rect(x + 1, 271, x + 2, 384), FADEYEL[3])
        panels |= c.rect(x + 2, 272, x + 16, 384)
    c.grain(panels, FADEYEL[1], spacing=4, wave=0.5, freq=0.1, seed=3, vertical=True)
    gap = c.rect(48, 330, 64, 384)                                      # egy deszka kitört: mögötte sötét
    c.fill(gap, rgb('#3a3226')); c.fill(c.poly([(48, 330), (64, 330), (64, 336), (58, 341), (53, 334), (48, 339)]), FADEYEL[2])
    c.fill(c.rect(48, 330, 49, 384), FADEYEL.line)
    crack(c, [(24, 296), (22, 310), (25, 322), (23, 340)], FADEYEL.line)
    crack(c, [(86, 300), (88, 316), (85, 330)], FADEYEL.line)
    grime(c, c.rect(0, 270, W, 384), 300, 384, 0.55)
    rnd = np.random.default_rng(8)
    for _ in range(150):                                               # moha a padló közelében
        x, y = int(rnd.integers(0, W)), int(384 - abs(rnd.normal(0, 9)) - 1)
        c.px(x, max(340, y), MOSS[int(rnd.integers(0, 4))])
    return c


def broken_glass(c, x0, x1, y0, y1, hole_pts, cracks):
    """Betört ablaküveg: a lyuk átlátszó, a széle fehér törésvonal, belőle repedések futnak."""
    hole = c.poly(hole_pts) & c.rect(x0, y0, x1, y1)
    c.a[hole] = (0, 0, 0, 0)
    glass_m = c.rect(x0, y0, x1, y1) & ~hole
    edge = np.zeros_like(hole)
    for dx, dy in ((0, 1), (1, 0), (0, -1), (-1, 0)):
        edge |= np.roll(np.roll(hole, dy, axis=0), dx, axis=1)
    c.a[edge & glass_m] = (255, 255, 255, 200)
    for pts in cracks:
        c.polyline(pts, (255, 255, 255, 170), glass_m)
    return hole


def plank(c, ax, ay, bx, by, half=3.2, ramp=WOOD, seed=1):
    """Ferde deszka két szöggel."""
    dx, dy = bx - ax, by - ay
    ln = math.hypot(dx, dy)
    nx_, ny_ = -dy / ln * half, dx / ln * half
    m = c.poly([(ax + nx_, ay + ny_), (bx + nx_, by + ny_), (bx - nx_, by - ny_), (ax - nx_, ay - ny_)])
    c.fill(m, ramp[2])
    rnd = np.random.default_rng(seed)
    for k in range(3):
        o = rnd.uniform(-0.6, 0.6)
        c.line(ax + nx_ * o + dx * 0.08, ay + ny_ * o + dy * 0.08, bx + nx_ * o - dx * 0.08, by + ny_ * o - dy * 0.08, ramp[1], m)
    c.fill(c.edge_of(m, ((0, -1),)), ramp[3]); c.fill(c.edge_of(m, ((0, 1),)), ramp[0])
    c.fill(c.edge_of(m, ((-1, 0), (1, 0))) , ramp.line)
    for t in (0.1, 0.9):
        c.px(int(ax + dx * t), int(ay + dy * t), STEEL[0]) if c.k == 1 else c.dot(ax + dx * t, ay + dy * t, STEEL[0])
    return m


def jatszohaz_window():
    c, (x0, x1, y0, y1) = env.window_base(mid_band(jatszohaz_wall()), '#8fa6b0', FADEYEL, knob='#5e4f2c')
    broken_glass(c, x0, x1, y0, y1,
                 [(x0 + 6, y0 + 40), (x0 + 13, y0 + 28), (x0 + 11, y0 + 18), (x0 + 22, y0 + 9), (x0 + 30, y0 + 14), (x0 + 40, y0 + 7), (x0 + 46, y0 + 20),
                  (x0 + 42, y0 + 33), (x0 + 50, y0 + 42), (x0 + 41, y0 + 55), (x0 + 30, y0 + 50), (x0 + 22, y0 + 60), (x0 + 15, y0 + 49)],
                 [[(x0 + 6, y0 + 40), (x0, y0 + 46)], [(x0 + 22, y0 + 60), (x0 + 18, y0 + 74), (x0 + 22, y1)], [(x0 + 50, y0 + 42), (x1, y0 + 47)],
                  [(x0 + 40, y0 + 7), (x0 + 44, y0)], [(x0 + 41, y0 + 55), (x0 + 49, y0 + 68), (x1, y0 + 72)], [(x0 + 11, y0 + 18), (x0 + 3, y0 + 12), (x0, y0 + 4)]])
    # az osztók a lyukon át is megmaradnak, csak megrepedtek; két deszka van rászögelve
    plank(c, x0 - 8, y0 + 20, x1 + 8, y0 + 34, seed=2)
    plank(c, x0 - 7, y0 + 66, x1 + 7, y0 + 50, seed=5)
    # kívülről benőtt az inda
    B.vine(c, [(x0 + 30, y0 + 46), (x0 + 26, y0 + 60), (x0 + 31, y0 + 74), (x0 + 27, y1 + 4), (x0 + 30, y1 + 14)], 1.5, 0.8)
    for (lx, ly, ln, ang, r) in ((x0 + 26, y0 + 60, 9, math.pi + 0.3, B.LEAF), (x0 + 31, y0 + 74, 9, 0.3, B.LEAF_Y), (x0 + 27, y1 + 3, 8, math.pi - 0.3, B.LEAF), (x0 + 30, y1 + 13, 7, 0.9, B.LEAF_Y)):
        B.leaf(c, lx, ly, ln, ang, r, veins=False)
    return c


def jatszohaz_hole():
    """Lehullott vakolat a falon, a téglák közül kibújt egy inda."""
    c = Canvas(48, 40)
    plaster_hole(c, 23, 19, 20, 15, 6, None)
    crack(c, [(41, 12), (45, 8), (47.5, 9)], FADEBLUE.line)
    crack(c, [(5, 27), (2, 31), (0.5, 30)], FADEBLUE.line)
    B.vine(c, [(27, 24), (24, 17), (28, 11), (25, 5)], 1.1, 0.6)
    for (lx, ly, ln, ang, r) in ((24, 17, 7, math.pi + 0.4, B.LEAF), (28, 11, 7, -0.4, B.LEAF_Y), (25, 5.5, 6, -math.pi / 2 - 0.3, B.LEAF)):
        B.leaf(c, lx, ly, ln, ang, r, veins=False)
    for (x, y) in ((9, 37), (14, 38.5), (30, 38), (36, 36.5)):          # lehullott morzsák
        c.fill(c.rect(x, y, x + 1.5, y + 1), PLASTER[1]); c.hl(x, x + 1.5, y, PLASTER[3])
    return c


def jatszohaz_drawing():
    """Gyerekrajz a falon: zsírkrétás cica és napocska; már csak egy ragasztó tartja."""
    c, (x0, y0, x1, y1) = poster(34, 28, '#f1ead6', border=None, tape='#e9dfb0', curl=True)
    c.a[0:int(3.5 * c.k), int(31 * c.k):] = 0                           # a jobb felső ragasztó levált
    # nap
    sx, sy = x1 - 5, y0 + 4
    c.fill(c.ellipse(sx, sy, 3, 3), rgb('#f2c230'))
    for i in range(8):
        a = i * math.pi / 4
        c.line(sx + math.cos(a) * 4, sy + math.sin(a) * 4, sx + math.cos(a) * 6, sy + math.sin(a) * 6, rgb('#e89a1c'))
    # fű
    for x in np.arange(x0, x1, 1.0):
        c.line(x, y1, x + 0.5, y1 - 2 - (x * 7 % 3) * 0.5, rgb('#5aa83c'))
    # cica: narancs zsírkréta
    og, dk = rgb('#ef8a2c'), rgb('#7a3c10')
    bx, by = x0 + 11, y1 - 6
    body = c.ellipse(bx, by, 6, 4)
    for yy in np.arange(by - 4, by + 4, 1.0):                           # satírozás
        c.line(bx - 6, yy + 1, bx + 6, yy - 1, og, body)
    c.fill(c.edge_of(body), dk)
    hd = c.ellipse(bx + 6, by - 6, 4, 3.5)
    for yy in np.arange(by - 10, by - 2, 1.0):
        c.line(bx + 2, yy + 1, bx + 10, yy - 1, og, hd)
    c.fill(c.edge_of(hd), dk)
    c.polyline([(bx + 3, by - 8), (bx + 3, by - 12), (bx + 5.5, by - 9.5)], dk); c.polyline([(bx + 9, by - 8), (bx + 9.5, by - 12), (bx + 7, by - 9.5)], dk)
    c.dot(bx + 4.5, by - 6.5, dk); c.dot(bx + 7.5, by - 6.5, dk)
    c.polyline([(bx + 5, by - 4.8), (bx + 6, by - 4.2), (bx + 7, by - 4.8)], dk)
    c.polyline([(bx - 6, by - 1), (bx - 9, by - 4), (bx - 8.5, by - 8)], dk)
    for fx in (-3, 3):
        c.line(bx + fx, by + 4, bx + fx, by + 6, dk)
    text(c, x0 + 1, y0 + 0.5, 'CICA', rgb('#c8323c'))
    # sáros tappancsnyom és szakadás
    for (px_, py_) in ((x1 - 9, y1 - 9),):
        c.fill(c.ellipse(px_, py_, 1.8, 1.5), (110, 92, 70, 200))
        for dx in (-1.8, 0, 1.8):
            c.fill(c.ellipse(px_ + dx, py_ - 2.4, 0.7, 0.7), (110, 92, 70, 200))
    tear = c.poly([(x0 + 14, y0 - 3), (x0 + 16, y0 + 3), (x0 + 15, y0 + 6), (x0 + 18, y0 - 3)])
    c.a[tear] = 0
    return shear(c, 0.16)


def jatszohaz_photo():
    """Csoportkép a játszóház régi lakóiról; az üvege megrepedt, a kép félrecsúszott."""
    c, (x0, y0, x1, y1) = framed(36, 28, Ramp(['#8a6a3a', '#b08a4c', '#d0ac68', '#ecd094'], '#4a3618'), thick=3)
    clip = c.rect(x0, y0, x1, y1)
    c.fill(clip, rgb('#bcd0d8'))
    c.fill(c.rect(x0, y1 - 6, x1, y1) & clip, rgb('#a9b88c'))
    for i, (ramp, mz) in enumerate(((GREYCAT, None), (GINGER, CREAMFUR), (BLACK, None))):
        cx = x0 + 5.5 + i * 9.5
        cat_face(c, cx, y0 + 12 + (1.5 if i == 1 else 0), 4.4, ramp, clip=clip, muzzle=mz, whiskers=False)
    for i in range(7):                                                  # kifakulás
        c.fill(c.rect(x0, y0 + i * 3.4, x1, y0 + i * 3.4 + 0.5) & clip, (255, 255, 255, 50))
    glass(c, clip, (235, 240, 240), 60)
    for pts in ([(x0 + 12, y0), (x0 + 15, y0 + 8), (x0 + 12, y0 + 14), (x0 + 16, y1)], [(x0 + 15, y0 + 8), (x0 + 24, y0 + 11), (x1, y0 + 9)], [(x0 + 12, y0 + 14), (x0 + 4, y0 + 18), (x0, y0 + 17)]):
        c.polyline(pts, (255, 255, 255, 235), clip)
    c.fill(c.ellipse(x0 + 14, y0 + 9, 1.6, 1.6) & clip, (255, 255, 255, 120))
    return shear(c, -0.2)


def jatszohaz_bunting():
    """Megtépázott zászlófüzér: néhány zászló hiányzik, a vége leszakadt."""
    c = Canvas(84, 34)
    pts = [(0, 1), (14, 6.5), (28, 9), (42, 8.5), (56, 6), (66, 3.5)]
    c.polyline(pts, rgb('#6b5e4e'))
    tail = [(66, 3.5), (68, 10), (66.5, 18), (69, 26), (67.5, 33)]
    c.polyline(tail, rgb('#6b5e4e'))
    cols = (('#c98a8a', '#a86a6a'), ('#d6c98c', '#b3a56a'), ('#9dba8c', '#7a996a'), ('#8fa9c4', '#6c86a3'), ('#c9a0c4', '#a67ea3'))
    spots = ((4, 2.8, True), (11.5, 5.6, True), (19.5, 7.6, False), (27, 8.9, True), (35, 9.0, True), (43, 8.4, False), (51, 7.0, True), (59, 5.2, True))
    for i, (fx, fy, whole) in enumerate(spots):
        hi, lo = rgb(cols[i % 5][0]), rgb(cols[i % 5][1])
        if whole:
            fl = c.poly([(fx - 3.2, fy), (fx + 3.2, fy), (fx, fy + 9)])
            c.fill(fl, hi); c.fill(fl & (c.X > fx + 0.8), lo)
            if i in (1, 4):                                             # szakadt, lyukas
                c.a[c.ellipse(fx - 0.5, fy + 4, 1.2, 1.4) & fl] = 0
            c.fill(c.edge_of(fl, ((0, 1), (1, 0), (-1, 0))), shade(lo, 0.6))
        else:
            fl = c.poly([(fx - 3.2, fy), (fx + 3.2, fy), (fx + 2, fy + 2.5), (fx + 0.5, fy + 1.5), (fx - 1, fy + 3.5), (fx - 2.2, fy + 2)])
            c.fill(fl, lo); c.fill(c.edge_of(fl, ((0, 1),)), shade(lo, 0.6))
    for (fx, fy, k) in ((66.8, 14, 0), (68.6, 24, 3)):                 # a lelógó végen
        hi, lo = rgb(cols[k][0]), rgb(cols[k][1])
        fl = c.poly([(fx, fy - 3), (fx, fy + 3), (fx + 8, fy + 1.5)])
        c.fill(fl, hi); c.fill(fl & (c.Y > fy + 0.6), lo); c.fill(c.edge_of(fl, ((0, 1), (1, 0), (0, -1))), shade(lo, 0.6))
    # pókháló a sarokban
    web = (235, 240, 245, 150)
    for a in (0.15, 0.55, 0.95, 1.35):
        c.line(0, 0, math.cos(a) * 15, math.sin(a) * 15 + 1, web)
    for r in (5, 9, 13):
        prev = None
        for a in (0.15, 0.55, 0.95, 1.35):
            p = (math.cos(a) * r, math.sin(a) * r + 1 + (0.4 if prev else 0))
            if prev:
                c.line(prev[0], prev[1], p[0], p[1], web)
            prev = p
    return c


def jatszohaz_shelf():
    """Féloldalasan lógó játékpolc: a plüssegér még kapaszkodik, a kockák lecsúsztak."""
    c = Canvas(54, 30)
    board = Canvas(54, 20)
    bevel(board, 1, 14, 53, 18, WOOD)
    board.grain(board.rect(2, 15, 52, 17), WOOD[1], spacing=1.4, wave=0.3, freq=0.3, seed=7)
    # plüssegér
    mx, my = 12, 9.5
    bd = board.ellipse(mx, my, 3.8, 4.4)
    board.ball(bd, mx - 1, my - 1, 5, 5.5, GREYCAT)
    for ex in (-3.2, 3.2):
        e = board.ellipse(mx + ex, my - 5.6, 2.1, 2.1)
        board.ball(e, mx + ex, my - 5.6, 2.1, 2.1, GREYCAT); board.fill(board.ellipse(mx + ex, my - 5.4, 1.1, 1.1), RATPINK[2])
    hd = board.ellipse(mx, my - 3.6, 3.3, 2.9)
    board.ball(hd, mx - 1, my - 4.4, 4, 3.6, GREYCAT)
    board.dot(mx - 1.4, my - 4, INK); board.line(mx + 0.8, my - 4.4, mx + 1.8, my - 3.6, INK); board.line(mx + 1.8, my - 4.4, mx + 0.8, my - 3.6, INK)   # az egyik szeme gomb, a másik X
    board.dot(mx, my - 2.6, RATPINK[1])
    board.fill(board.rect(mx - 1, my + 1, mx + 1, my + 2), WHITE[3])       # kilógó tömés
    # építőkockák
    for (bx, by, ramp, ch) in ((22, 8, RED, 'A'), (28.5, 8, BLUE, 'B'), (25.2, 2, YELLOW, 'C')):
        bevel(board, bx, by, bx + 6, by + 6, ramp)
        text(board, bx + 1.6, by + 1.2, ch, WHITE[3])
    ball_m = board.ellipse(42, 10, 4, 4)
    board.ball(ball_m, 42, 10, 4, 4, RED); board.fill(ball_m & (board.X > 42.5) & (board.Y < 10), WHITE[3]); board.fill(ball_m & (board.X < 41.5) & (board.Y > 10.5), WHITE[2])
    board.outline()
    sh = shear(board, 0.17)
    c.blit(sh, 0, 0)
    # a bal konzol tart, a jobb kiszakadt a falból
    c.fill(c.poly([(4, 18.5), (7, 19), (7, 24), (4, 21.5)]), STEEL[1]); c.vl(4, 18.5, 21.5, STEEL[3])
    c.fill(c.ellipse(46.5, 14.5, 1.8, 1.4), PLASTER[0]); c.dot(46.2, 14.3, BRICK[1])
    c.fill(c.poly([(46, 27.5), (48.5, 28), (48.5, 30), (46.5, 30)]), STEEL[1])
    web = (235, 240, 245, 150)
    for (ax, ay, bx, by) in ((34, 20.2, 34, 29), (34, 20.2, 28, 28), (34, 20.2, 40, 28.5), (30, 25, 38, 25.8), (31.5, 22.6, 36.5, 23.2)):
        c.line(ax, ay, bx, by, web)
    return c


def jatszohaz_slide():
    """Kettétört csúszda, benőtte a bab és a moha."""
    c = Canvas(64, 52)
    # létra
    for x in (6, 15):
        c.fill(c.rect(x, 8, x + 2.2, 52), BLUE[1]); c.vl(x, 8, 52, BLUE[3]); c.vl(x + 1.7, 8, 52, BLUE[0])
    for i, y in enumerate((14, 22, 30, 38, 46)):
        if i == 2:
            c.fill(c.poly([(8, y), (12.5, y + 0.6), (11.5, y + 3), (8, y + 2)]), YELLOW[1])   # törött fok
            continue
        c.fill(c.rect(8, y, 15, y + 2), YELLOW[2]); c.hl(8, 15, y, YELLOW[3]); c.hl(8, 15, y + 1.5, YELLOW[0])
    bevel(c, 4, 6, 19.5, 9.5, BLUE)
    c.fill(c.capsule(6.5, 6, 6.5, 1.5, 0.9) | c.capsule(17, 6, 17, 1.5, 0.9) | c.capsule(6.5, 1.5, 17, 1.5, 0.9), YELLOW[2])
    c.hl(6.5, 17, 0.8, YELLOW[3])
    # csúszdalap két darabban
    up = c.poly([(19, 7), (36, 21.5), (33.5, 25.5), (36.5, 26.5), (33, 29.5), (19, 12.5)])
    c.fill(up, RED[2]); c.fill(c.poly([(19, 7), (36, 21.5), (35.2, 22.8), (19, 8.8)]), RED[3]); c.fill(c.poly([(19, 11), (33.5, 27.8), (33, 29.5), (19, 12.5)]), RED[0])
    lo = c.poly([(38, 33), (41, 31.5), (39.5, 28.5), (43, 28), (62, 47), (62, 51), (54, 51)])
    c.fill(lo, RED[2]); c.fill(c.poly([(43, 28), (62, 47), (62, 48.5), (42.5, 29.5)]), RED[3]); c.fill(c.poly([(38, 33), (54, 51), (51, 51), (38.5, 35.5)]), RED[0])
    crack(c, [(26, 15), (27, 19), (25.5, 22)], RED.line); crack(c, [(48, 36), (50, 40), (48.5, 44)], RED.line)
    c.fill(c.rect(34, 24, 36.2, 52), BLUE[1]); c.vl(34, 24, 52, BLUE[3])   # támaszoszlop
    grime(c, c.filled(), 30, 52, 0.4)
    # moha és inda
    rnd = np.random.default_rng(4)
    f = c.filled()
    for _ in range(70):
        x, y = rnd.uniform(4, 62), rnd.uniform(34, 52)
        if c.at(f, min(63, x), min(51, y)):
            c.dot(x, y, MOSS[int(rnd.integers(1, 4))])
    c.outline()
    B.vine(c, [(40, 52), (38, 42), (41, 32), (36, 24), (30, 17), (24, 14)], 1.5, 0.7)
    for (lx, ly, ln, ang, r) in ((38, 42, 9, 0.2, B.LEAF), (41, 32, 9, -0.5, B.LEAF_Y), (36, 24, 8, math.pi + 0.6, B.LEAF), (30, 17, 8, -1.2, B.LEAF), (24, 14, 7, math.pi + 0.2, B.LEAF_Y), (39, 47, 8, math.pi - 0.2, B.LEAF)):
        B.leaf(c, lx, ly, ln, ang, r, veins=ln >= 9)
    B.flower(c, 43, 31, 2.0)
    B.tendril(c, 30, 20, -1, 3.0)
    c.outline()
    return c


def jatszohaz_horse():
    """Felborult fa hintaló, körülötte szétszóródott kockák; már ezt is benőtte a bab."""
    c = Canvas(64, 38)
    BODY = Ramp(['#4a6f9a', '#6690bd', '#8ab0d8', '#b7d3ee'], '#263c57')
    MANE = Ramp(['#b3861c', '#d9aa2e', '#f2cc55', '#fbe69a'], '#5e440a')
    # hintatalp: az oldalára dőlt, az íve felfelé áll
    rk = c.curve([(5, 35), (12, 17), (31, 11), (50, 17), (57, 35)], 1.6, 1.6)
    c.fill(rk, WOOD[2]); c.rim(rk, hi=WOOD[3], lo=WOOD[0])
    for (ax, ay, bx, by) in ((19, 15.5, 21, 24), (43, 15.5, 41, 24)):   # a lábak a talphoz érnek
        leg = c.capsule(ax, ay, bx, by, 1.7, 1.9)
        c.tube(leg, ax, ay, bx, by, 2.0, BODY)
    # törzs
    body = c.ellipse(30, 28, 13.5, 6)
    c.ball(body, 28, 26, 15, 7.5, BODY)
    saddle = c.ellipse(30, 24.2, 6, 3.2) & body
    c.ball(saddle, 29, 23.6, 7, 4, RED)
    for (dx, dy) in ((-7, 3), (-3, 5), (5, 5), (9, 2.5)):               # festett pöttyök
        c.fill(c.ellipse(30 + dx, 27 + dy, 1.1, 1.1) & body, WHITE[3])
    # nyak és fej (hosszú lóorr, lefelé lóg)
    neck = c.capsule(41, 26.5, 49.5, 22, 3.6, 3.0)
    c.tube(neck, 41, 26.5, 49.5, 22, 3.8, BODY)
    head = c.capsule(50, 22.5, 55.5, 29.5, 3.3, 2.5)
    c.tube(head, 50, 22.5, 55.5, 29.5, 3.5, BODY)
    c.fill(c.poly([(49, 19.6), (50.4, 15.6), (52.4, 19.8)]), BODY[1])   # fül
    c.fill(c.ellipse(51.4, 23.6, 0.9, 0.9), INK); c.dot(51.1, 23.3, WHITE[3])
    c.dot(56.2, 29.6, BODY.line); c.line(53.2, 30.4, 55.6, 31.6, BODY.line)
    mane = c.curve([(48.5, 18.6), (44.5, 20.5), (40.5, 23.5), (38.5, 26)], 1.7, 1.2)
    c.fill(mane, MANE[2]); c.rim(mane, hi=MANE[3], lo=MANE[0])
    for t in ((46.5, 19.2), (43, 21.2), (40.2, 23.8)):
        c.line(t[0], t[1], t[0] - 1.2, t[1] + 2.2, MANE[0], mane)
    c.fill(c.rect(46.2, 16, 47.4, 20), WOOD[1]); c.fill(c.capsule(44.2, 15.6, 49.4, 15.6, 0.9), WOOD[2])   # fogantyú
    tail = c.curve([(16.5, 27), (11, 25.5), (8.5, 30), (10, 34)], 1.5, 0.7)
    c.fill(tail, MANE[2]); c.rim(tail, hi=MANE[3], lo=MANE[0])
    crack(c, [(27, 22.5), (29.5, 26), (28, 30), (30, 33.5)], BODY.line)
    grime(c, c.filled(), 24, 38, 0.3)
    # kockák
    for (bx, by, ramp, ch) in ((0.5, 31.5, RED, 'M'), (57.5, 31.5, YELLOW, 'I')):
        bevel(c, bx, by, bx + 6, by + 6, ramp); text(c, bx + 1.6, by + 1.2, ch, WHITE[3] if ramp is RED else RED[1])
    tri = c.poly([(7.5, 38), (11, 31.5), (14.5, 38)])
    c.ball(tri, 10, 35, 5, 5, GREEN)
    c.outline()
    B.vine(c, [(33, 38), (31, 31), (35, 25), (32, 18), (35, 11)], 1.2, 0.6)
    for (lx, ly, ln, ang, r) in ((31, 31, 7, math.pi + 0.2, B.LEAF), (35, 25, 8, -0.2, B.LEAF_Y), (32, 18, 7, math.pi + 0.5, B.LEAF), (35, 11.5, 6, -1.0, B.LEAF)):
        B.leaf(c, lx, ly, ln, ang, r, veins=False)
    c.outline()
    return c


def jatszohaz():
    return {'wall': jatszohaz_wall, 'baseboard': lambda: baseboard(FADEYEL), 'window': jatszohaz_window,
            'pic': [jatszohaz_hole, jatszohaz_drawing, jatszohaz_photo],
            'decor': [jatszohaz_bunting, jatszohaz_shelf], 'furn': [jatszohaz_slide, jatszohaz_horse]}


# ================================================================ 10. emelet: Babbal benőtt lakás

PAPERW = Ramp(['#c9b79a', '#dccdb0', '#eadfc6', '#f6eedb'], '#7a6c54')
ROSE = Ramp(['#a8776f', '#c4948a', '#d9b0a4', '#ecccc0'], '#5e3d38')
SOFA = Ramp(['#2f5a60', '#427a80', '#5c9ba0', '#86bfc0'], '#17343a')


def babos_wall():
    """Régi csíkos-virágos tapéta: felül leszakadt csíkok, beázásfoltok, a
    mennyezet alatt végigfut egy inda, alulról gyökerek kúsznak fel. A csempe 96
    képpont széles, hogy a sérülések ne ismétlődjenek sűrűn."""
    W = 96
    c = tall_wall(W)
    c.fill(c.rect(0, 0, W, 384), PAPERW[2])
    for x in range(0, W, 16):                                           # csíkok
        c.fill(c.rect(x + 9, 0, x + 15, 384), ROSE[3])
        c.fill(c.rect(x + 9, 0, x + 10, 384), ROSE[2]); c.fill(c.rect(x + 14, 0, x + 15, 384), ROSE[2])
        for y in range(10 + (x // 16 % 2) * 12, 384, 24):                # apró virágok a világos csíkban
            c.px(x + 4, y, ROSE[1]); c.px(x + 3, y + 1, ROSE[2]); c.px(x + 5, y + 1, ROSE[2]); c.px(x + 4, y + 2, ROSE[1]); c.px(x + 4, y + 1, rgb('#e9c46a'))
            c.px(x + 4, y + 4, rgb('#9fb58a')); c.px(x + 5, y + 5, rgb('#9fb58a'))
    speck(c, c.rect(0, 0, W, 384), [PAPERW[1], PAPERW[3]], 0.04, 6)
    # beázásfoltok
    for (cx, cy, rx, ry, sd) in ((30, 70, 12, 16, 1), (78, 150, 9, 13, 2), (12, 250, 8, 12, 3)):
        m = blob(c, cx, cy, rx, ry, sd, n=8, rough=0.18)
        a = c.a[m].astype(float); a[:, :3] = a[:, :3] * 0.88 + np.array([120, 104, 70]) * 0.12
        c.a[m] = a.astype(np.uint8)
        ed = c.edge_of(m)
        a = c.a[ed].astype(float); a[:, :3] = a[:, :3] * 0.82 + np.array([110, 90, 60]) * 0.18
        c.a[ed] = a.astype(np.uint8)
    # leszakadt tapétacsíkok: alattuk vakolat, a lelógó csík fonákja világos
    for (x0, x1, ln, sd) in ((40, 50, 46, 1), (84, 92, 28, 2), (6, 14, 18, 3)):
        hole = c.poly([(x0, 0), (x1, 0), (x1 - 1, ln * 0.7), ((x0 + x1) / 2 + 1, ln), (x0 + 1, ln * 0.8)])
        c.fill(hole, PLASTER[2]); speck(c, hole, [PLASTER[1], PLASTER[3]], 0.2, sd)
        c.fill(c.edge_of(hole, ((-1, 0), (0, -1))), PLASTER[0])
        flap = c.poly([((x0 + x1) / 2 + 1, ln), (x0 + 1, ln * 0.8), (x0 - 1, ln + 9), ((x0 + x1) / 2 - 1, ln + 13)])
        c.fill(flap, PAPERW[3]); c.fill(c.edge_of(flap, ((1, 0), (0, 1))), PAPERW[0]); c.fill(c.edge_of(flap, ((-1, 0),)), PAPERW[1])
    crack(c, [(45, 46), (43, 60), (47, 72), (44, 88)], PAPERW.line)
    crack(c, [(66, 196), (63, 210), (67, 224), (65, 240), (68, 252)], PAPERW.line, PAPERW[3])
    crack(c, [(63, 210), (56, 214), (54, 222)], PAPERW.line)
    # a mennyezet alatt futó inda (a csempe két szélén ugyanott lép ki és be)
    pts = [(-2, 36)]
    for k in range(1, 8):
        pts.append((k * 12, 36 + (4 if k % 2 else -3)))
    pts.append((98, 36))
    B.vine(c, pts, 1.6, 1.6)
    for k, (x, y) in enumerate(pts[1:-1]):
        B.leaf(c, x, y, 8 + (k % 3), (1.2 if k % 2 else -1.1) + (0.3 if k % 3 == 0 else -0.2), B.LEAF if k % 3 else B.LEAF_Y, veins=False)
    B.pod(c, 30, 39, 9); B.pod(c, 71, 39, 7)
    # alulról felkúszó gyökerek és moha
    for (x, top, sd) in ((20, 318, 1), (58, 340, 2), (83, 304, 3)):
        rnd = np.random.default_rng(sd)
        p = [(x, 386)]
        y = 386.0
        while y > top:
            y -= rnd.uniform(9, 14)
            p.append((x + rnd.uniform(-3.5, 3.5), y))
        B.vine(c, p, 1.6, 0.6, B.STALK_D)
        for k, (px_, py_) in enumerate(p[1:]):
            B.leaf(c, px_, py_, 6 + (k % 2) * 2, (0.3 if k % 2 else math.pi - 0.3), B.LEAF if k % 2 else B.LEAF_Y, veins=False)
    grime(c, c.rect(0, 0, W, 384), 330, 384, 0.4)
    rnd = np.random.default_rng(5)
    for _ in range(120):
        x, y = int(rnd.integers(0, W)), int(384 - abs(rnd.normal(0, 7)) - 1)
        c.px(x, max(350, y), MOSS[int(rnd.integers(0, 4))])
    return c


def babos_window():
    c, (x0, x1, y0, y1) = env.window_base(mid_band(babos_wall()), '#b3a182', PAPERW, knob='#7a6c54')
    broken_glass(c, x0, x1, y0, y1,
                 [(x0 + 2, y1 - 4), (x0 + 6, y0 + 52), (x0 + 16, y0 + 44), (x0 + 20, y0 + 30), (x0 + 32, y0 + 26), (x0 + 38, y0 + 10), (x0 + 50, y0 + 4), (x1 - 1, y0 + 8),
                  (x1 - 2, y0 + 36), (x0 + 44, y0 + 44), (x0 + 40, y0 + 58), (x0 + 28, y0 + 64), (x0 + 22, y1 - 6)],
                 [[(x0 + 20, y0 + 30), (x0 + 10, y0 + 22), (x0 + 8, y0 + 8), (x0, y0 + 3)], [(x0 + 40, y0 + 58), (x0 + 48, y0 + 68), (x1, y0 + 70)], [(x0 + 28, y0 + 64), (x0 + 34, y1)],
                  [(x0 + 10, y0 + 22), (x0, y0 + 28)], [(x0 + 48, y0 + 68), (x0 + 46, y1)]])
    # a vastag szár kívülről jön be, és átlósan átnő az ablakon
    B.vine(c, [(x0 - 12, y1 + 22), (x0 + 6, y1 - 6), (x0 + 22, y0 + 50), (x0 + 36, y0 + 34), (x0 + 48, y0 + 16), (x1 + 10, y0 - 10)], 5.0, 4.0)
    B.vine(c, [(x0 + 22, y0 + 50), (x0 + 14, y0 + 38), (x0 + 12, y0 + 24)], 1.6, 0.8)
    B.vine(c, [(x0 + 36, y0 + 34), (x0 + 46, y0 + 40), (x0 + 50, y0 + 52)], 1.6, 0.8)
    for (lx, ly, ln, ang, r) in ((x0 + 12, y0 + 24, 12, -math.pi / 2 - 0.4, B.LEAF), (x0 + 14, y0 + 38, 10, math.pi + 0.2, B.LEAF_Y), (x0 + 50, y0 + 52, 12, 1.2, B.LEAF),
                                 (x0 + 46, y0 + 40, 10, -0.2, B.LEAF_Y), (x0 + 48, y0 + 16, 11, math.pi + 0.5, B.LEAF), (x0 + 6, y1 - 6, 11, math.pi - 0.5, B.LEAF), (x0 + 28, y0 + 44, 10, 0.9, B.LEAF_Y)):
        B.leaf(c, lx, ly, ln, ang, r, veins=ln >= 11)
    B.pod(c, x0 + 40, y0 + 30, 12)
    B.flower(c, x0 + 20, y0 + 53, 2.4)
    # karnis, rajta egy megtépázott függönydarab
    env.curtain_rod(c, (x0, x1, y0, y1), DARKWOOD)
    cur = c.poly([(x0 - 9, y0 - 7), (x0 + 4, y0 - 7), (x0 + 3, y0 + 14), (x0 - 1, y0 + 30), (x0 - 3, y0 + 22), (x0 - 6, y0 + 40), (x0 - 9, y0 + 34)])
    c.fill(cur, ROSE[2])
    for x in range(x0 - 8, x0 + 4, 3):
        c.fill(c.rect(x, y0 - 6, x + 1, y0 + 40) & cur, ROSE[1])
    c.fill(c.edge_of(cur, ((0, 1), (1, 0), (-1, 0))), ROSE.line)
    return c


def babos_photo():
    """Megrepedt üvegű, félrecsúszott portré a lakás egykori úrnőjéről."""
    c, (x0, y0, x1, y1) = framed(28, 34, DARKWOOD, thick=3)
    clip = c.rect(x0, y0, x1, y1)
    c.fill(clip, rgb('#d9c8a4'))
    L = 0.5 + 0.4 * ((c.X - x0) / (x1 - x0) - 0.5) - 0.3 * ((c.Y - y0) / (y1 - y0) - 0.5)
    c.tone(clip, L, Ramp(['#b8a37a', '#cdb98f', '#dccaa4', '#eadcbc'], '#5e4f2c'), (0.3, 0.5, 0.7))
    cx = (x0 + x1) / 2
    sh_ = c.ellipse(cx, y1 + 2, 9, 9) & clip
    c.ball(sh_, cx - 2, y1 - 4, 10, 9, T.PURPLE)
    cat_face(c, cx, y0 + 12.5, 6.4, WHITE, clip=clip, eye_col=rgb('#3d6fa8'))
    for dx in (-2.2, 2.2):                                              # masni
        c.fill(c.poly([(cx, y0 + 20.4), (cx + dx * 1.8, y0 + 18.6), (cx + dx * 1.8, y0 + 22.2)]) & clip, RED[2])
    c.fill(c.ellipse(cx, y0 + 20.4, 1, 1) & clip, RED[1])
    glass(c, clip, (235, 240, 240), 50)
    for pts in ([(x1, y0 + 6), (x0 + 13, y0 + 11), (x0 + 9, y0 + 20), (x0, y0 + 24)], [(x0 + 13, y0 + 11), (x0 + 10, y0), ], [(x0 + 9, y0 + 20), (x0 + 13, y1)]):
        c.polyline(pts, (255, 255, 255, 235), clip)
    out = shear(c, 0.22)
    B.vine(out, [(30, 44), (26, 37), (28, 30)], 1.0, 0.6)
    B.leaf(out, 26, 37, 7, math.pi + 0.3, B.LEAF, veins=False); B.leaf(out, 28, 30, 7, -1.0, B.LEAF_Y, veins=False)
    return out


def babos_burst():
    """Áttört fal: a tégla közül vastag szár tör elő, és felfelé kanyarodik."""
    c = Canvas(50, 50)
    plaster_hole(c, 24, 31, 19, 15, 9, None)
    crack(c, [(41, 22), (45, 17), (48.5, 18)], PAPERW.line)
    crack(c, [(6, 38), (2.5, 42), (0.5, 41)], PAPERW.line)
    dark = blob(c, 24, 32, 8.5, 7, 4, n=7, rough=0.2)
    c.fill(dark, rgb('#2a1a14'))
    B.vine(c, [(24, 34), (20, 27), (24, 19), (31, 12), (30, 3), (33, -3)], 4.2, 3.0)
    B.vine(c, [(24, 19), (15, 15), (10, 8)], 1.5, 0.8)
    B.vine(c, [(31, 12), (39, 9), (44, 13)], 1.5, 0.8)
    for (lx, ly, ln, ang, r) in ((10, 8, 11, -math.pi / 2 - 0.5, B.LEAF), (15, 15, 9, math.pi - 0.2, B.LEAF_Y), (44, 13, 10, 0.7, B.LEAF), (39, 9, 9, -0.9, B.LEAF_Y),
                                 (20, 27, 10, math.pi + 0.3, B.LEAF), (30, 4, 9, 0.1, B.LEAF), (27, 24, 9, 0.4, B.LEAF_Y)):
        B.leaf(c, lx, ly, ln, ang, r, veins=ln >= 10)
    B.tendril(c, 36, 20, 1, 3.5)
    B.flower(c, 17, 21, 2.2)
    for (x, y) in ((9, 47), (15, 48.5), (31, 48), (37, 46.5), (22, 47.5)):
        c.fill(c.rect(x, y, x + 1.5, y + 1), PLASTER[1]); c.hl(x, x + 1.5, y, PLASTER[3])
    return c


def babos_tv():
    """Fali tévé: nincs jel, a képernyője megrepedt, a sarkán átnőtt egy inda."""
    c = Canvas(52, 34)
    bevel(c, 1, 1, 51, 31, BLACK)
    scr = c.rect(3, 3, 49, 27.5)
    rnd = np.random.default_rng(13)
    noise = rnd.random(c.X.shape)
    c.fill(scr, rgb('#3a4048'))
    c.fill(scr & (noise > 0.55), rgb('#59616c')); c.fill(scr & (noise > 0.82), rgb('#8a939f')); c.fill(scr & (noise < 0.14), rgb('#23272d'))
    for y in np.arange(3, 27.5, 1.5):                                   # sorok
        c.fill(c.rect(3, y, 49, y + 0.5) & scr, (20, 24, 28, 90))
    box = c.rect(11, 10.5, 41, 17.5)
    c.fill(box, rgb('#1b2a4a'))
    ctext(c, 26, 12.2, 'NINCS JEL', WHITE[3])
    # repedés a jobb felső saroktól, pókhálószerűen
    ox, oy = 40, 8
    for a in (2.3, 2.9, 3.6, 4.3, 0.9, 1.6, 5.3):
        c.polyline(jag(ox, oy, ox + math.cos(a) * 22, oy + math.sin(a) * 22, 4, 1.2, int(a * 10)), (235, 245, 250, 235), scr & ~box)
    c.fill(c.ellipse(ox, oy, 2.2, 2.0) & scr, rgb('#0c0e11'))
    c.fill(c.rect(22, 31, 30, 32.5), BLACK[1]); c.fill(c.ellipse(46.5, 29.3, 0.7, 0.7), RED[2])
    c.outline()
    out = shear(c, -0.09)
    oy2 = 8 + (-0.09 * 40 + 0.09 * 52)
    B.vine(out, [(40, oy2), (43, oy2 - 5), (40.5, oy2 - 9)], 1.4, 0.8)
    B.vine(out, [(40, oy2), (45, oy2 + 6), (50, oy2 + 9)], 1.2, 0.7)
    B.leaf(out, 43, oy2 - 5, 7, -0.2, B.LEAF, veins=False); B.leaf(out, 40.5, oy2 - 9, 7, math.pi + 0.6, B.LEAF_Y, veins=False); B.leaf(out, 45, oy2 + 6, 7, 1.2, B.LEAF, veins=False)
    out.outline()
    return out


def babos_lamp():
    """Mennyezeti lámpa: a zsinórjára inda tekeredett, az ernyője félrebillent."""
    c = Canvas(40, 52)
    c.fill(c.rect(15, 0, 25, 2), PAPERW[1]); c.fill(c.rect(15, 2, 25, 2.5), PAPERW.line)
    c.line(20, 2, 18.5, 24, rgb('#3a3226')); c.line(20.5, 2, 19, 24, rgb('#3a3226'))
    # inda a zsinóron
    p = [(22, 0)]
    for k in range(1, 7):
        p.append((19.6 + (2.6 if k % 2 else -2.6), k * 3.8))
    B.vine(c, p, 1.0, 0.7)
    for k, (x, y) in enumerate(p[1:]):
        if k % 2 == 0:
            B.leaf(c, x, y, 6, 0.3, B.LEAF if k % 4 else B.LEAF_Y, veins=False)
        else:
            B.leaf(c, x, y, 6, math.pi - 0.3, B.LEAF, veins=False)
    # ernyő (ferdén), alatta pislákoló körte
    bulb = c.ellipse(18.3, 39.5, 3.2, 3.6)
    c.ball(bulb, 17.5, 38.5, 3.5, 4, Ramp(['#d9b84a', '#f2d86a', '#fbeea0', '#fffbe0'], '#7a6420'))
    glow(c, bulb, '#fbeea0', 70)
    shd = c.poly([(12, 24), (25, 22), (34, 38.5), (5, 42.5)])
    c.fill(shd, ROSE[2])
    L = 0.25 + 0.6 * (1 - np.abs((c.X - 19) / 15))
    c.tone(shd, L, ROSE, (0.3, 0.52, 0.8))
    for k in range(5):
        c.line(13.5 + k * 2.7, 24, 7 + k * 6.2, 42, ROSE[1], shd)
    c.fill(c.edge_of(shd, ((0, 1),)), ROSE[0])
    tear = c.poly([(24, 32), (29.5, 31), (31.5, 37.5), (27, 38.8)])
    c.a[tear & shd] = 0
    c.fill(c.edge_of(shd & ~tear, ((1, 0),)) & c.rect(22, 30, 30, 40), ROSE.line)
    fr = c.poly([(5, 42.5), (34, 38.5), (34, 40), (5, 44)])            # rojtos szegély
    c.fill(fr, GOLD[2])
    for x in np.arange(5.5, 34, 1.5):
        yy = 44 - (x - 5) * (4 / 29)
        c.vl(x, yy, yy + 2.2, GOLD[1])
    B.flower(c, 26, 19, 2.2); B.pod(c, 13.5, 17, 9)
    c.outline()
    return c


def babos_shelf():
    """Középen kettétört könyvespolc: a könyvek összecsúsztak, a törésen át kinőtt a bab."""
    c = Canvas(56, 36)
    left = Canvas(28, 22)
    bevel(left, 0, 15, 28, 18.5, DARKWOOD)
    cols = (RED, BLUE, GREEN, YELLOW, T.PURPLE, ORANGE)
    x = 3.0
    for i, (w, h) in enumerate(((3, 11), (2.5, 9.5), (3.5, 12), (3, 10))):
        r = cols[i]
        b = left.rect(x, 15 - h, x + w, 15)
        left.fill(b, r[2]); left.vl(x, 15 - h, 15, r[3]); left.vl(x + w - left.u, 15 - h, 15, r[0]); left.hl(x + 0.5, x + w - 0.5, 15 - h + 2, r[3])
        x += w + 0.5
    lean = left.poly([(17.5, 15), (20.5, 15), (25.5, 5.5), (22.5, 4.5)])
    left.fill(lean, cols[4][2]); left.fill(left.edge_of(lean, ((-1, 0), (0, -1))), cols[4][3])
    left.outline()
    right = Canvas(28, 22)
    bevel(right, 0, 15, 28, 18.5, DARKWOOD)
    flat_y = 15.0
    for i, (w, r) in enumerate(((12, ORANGE), (10, BLUE), (11, RED))):       # egymásra dőlt kupac
        b = right.rect(3 + i, flat_y - 2.6, 3 + i + w, flat_y)
        right.fill(b, r[2]); right.hl(3 + i, 3 + i + w, flat_y - 2.6, r[3]); right.fill(right.rect(3 + i + w - 1, flat_y - 2.1, 3 + i + w, flat_y - 0.5), WHITE[2])
        flat_y -= 2.6
    pot = right.poly([(19, 15), (25, 15), (26, 9.5), (18, 9.5)])
    right.ball(pot, 21, 12, 5, 4, Ramp(['#8a3f22', '#b85c30', '#dc8046', '#f4aa72'], '#4a1f0f'))
    right.outline()
    c.blit(shear(left, 0.3), 0, 4)
    c.blit(shear(right, -0.3), 28, 4)
    # konzolok és a törés szálkái
    for bx in (3, 50):
        c.fill(c.poly([(bx, 23), (bx + 2.5, 23), (bx + 2.5, 28), (bx, 26)]), STEEL[1])
    for (ax, ay, bx, by) in ((26.5, 27.5, 29, 24.5), (29.5, 28, 27.5, 31), (28, 26.5, 31, 29.5)):
        c.line(ax, ay, bx, by, DARKWOOD[3])
    # a cserépből és a törésből kinőtt a bab
    B.vine(c, [(28, 36), (27, 29), (30, 22), (27, 14), (31, 6), (29, 0)], 1.8, 1.0)
    B.vine(c, [(49.5, 9.5), (47, 4), (50, 0.5)], 0.9, 0.6)
    for (lx, ly, ln, ang, r) in ((27, 29, 8, math.pi + 0.2, B.LEAF), (30, 22, 9, -0.2, B.LEAF_Y), (27, 14, 9, math.pi + 0.5, B.LEAF), (31, 6, 8, -0.6, B.LEAF),
                                 (47, 4, 6, math.pi + 0.3, B.LEAF_Y), (50, 1, 6, -0.5, B.LEAF), (29, 33, 7, 0.4, B.LEAF)):
        B.leaf(c, lx, ly, ln, ang, r, veins=ln >= 9)
    B.pod(c, 30, 23, 9)
    c.outline()
    return c


def babos_sofa():
    """Kanapé, amit középen átszúrt a vastag szár: a párna lerepült, kilóg a rugó és a tömés."""
    c = Canvas(72, 60)
    by = 60
    # lábak
    for x in (6, 62):
        c.fill(c.rect(x, by - 4, x + 3, by), DARKWOOD[1]); c.vl(x, by - 4, by, DARKWOOD[3])
    # háttámla
    back = c.rect(6, by - 34, 66, by - 12) | c.ellipse(20, by - 33, 14, 5) | c.ellipse(52, by - 33, 14, 5)
    c.ball(back, 30, by - 30, 44, 26, SOFA)
    for bx in (20, 36, 52):
        c.fill(c.ellipse(bx, by - 26, 1.1, 1.1), SOFA[0]); c.dot(bx - 0.5, by - 26.5, SOFA[3])
    # ülés és karfák
    seat = c.rect(6, by - 16, 66, by - 4)
    c.fill(seat, SOFA[1]); c.fill(c.rect(6, by - 16, 66, by - 14.5), SOFA[3]); c.fill(c.rect(6, by - 6, 66, by - 4), SOFA[0])
    cush = c.rect(8, by - 21, 33, by - 15) | c.ellipse(20.5, by - 20.5, 12.5, 2.5)
    c.ball(cush, 18, by - 21, 16, 7, SOFA)
    for ax in (1, 61):
        arm = c.rect(ax, by - 24, ax + 10, by - 4) | c.ellipse(ax + 5, by - 24, 5, 3.5)
        c.ball(arm, ax + 3.5, by - 20, 8, 16, SOFA)
    # a jobb ülőpárna helyén lyuk: rugó, tömés
    hole = blob(c, 48, by - 15, 9, 4.5, 7, n=7, rough=0.22)
    c.fill(hole, rgb('#1c2c30'))
    for (px_, py_, r) in ((39.5, by - 17.5, 2.2), (57, by - 16.5, 2.4), (43, by - 11.5, 1.8), (54, by - 11, 2.0)):
        puff = c.ellipse(px_, py_, r, r * 0.8)
        c.ball(puff, px_ - 0.5, py_ - 0.5, r, r, WHITE)
    for k in range(5):                                                  # rugó
        yy = by - 18 - k * 2.2
        c.line(55 - 2, yy, 55 + 2, yy - 1.1, STEEL[2]); c.line(55 + 2, yy - 1.1, 55 - 2, yy - 2.2, STEEL[0])
    grime(c, c.filled(), by - 20, by, 0.25)
    c.outline()
    # a szár az ülésen át a mennyezet felé tör
    B.vine(c, [(47, by - 13), (45, by - 24), (50, by - 36), (46, by - 48), (49, by - 62)], 4.6, 3.6)
    B.vine(c, [(45, by - 24), (36, by - 28), (31, by - 37)], 1.5, 0.8)
    B.vine(c, [(50, by - 36), (59, by - 40), (64, by - 49)], 1.5, 0.8)
    for (lx, ly, ln, ang, r) in ((31, by - 37, 12, -math.pi / 2 - 0.4, B.LEAF), (36, by - 28, 10, math.pi - 0.1, B.LEAF_Y), (64, by - 49, 12, -0.9, B.LEAF),
                                 (59, by - 40, 10, 0.5, B.LEAF_Y), (46, by - 48, 11, math.pi + 0.4, B.LEAF), (50, by - 54, 10, -0.3, B.LEAF_Y), (44, by - 17, 9, math.pi + 0.1, B.LEAF)):
        B.leaf(c, lx, ly, ln, ang, r, veins=ln >= 10)
    B.pod(c, 52, by - 33, 11); B.flower(c, 40, by - 31, 2.4)
    B.tendril(c, 56, by - 44, 1, 3.5)
    c.outline()
    # a lerepült párna a földön
    pil = c.ellipse(64.5, by - 3, 6.5, 3)
    c.ball(pil, 63, by - 4, 7, 3.6, ROSE)
    c.line(60, by - 3.5, 69, by - 2.5, ROSE[0], pil)
    c.outline()
    return c


def babos_wardrobe():
    """Megdőlt ruhásszekrény: az ajtaja kinyílt, belül már csak bab terem."""
    c = Canvas(46, 76)
    w = Canvas(42, 68)
    bevel(w, 0, 3, 42, 66, DARKWOOD)
    w.fill(w.rect(0, 0, 42, 4), DARKWOOD.line); w.fill(w.rect(0.5, 0.5, 41.5, 3.5), DARKWOOD[3]); w.fill(w.rect(0.5, 2.5, 41.5, 3.5), DARKWOOD[1])
    for x in (2, 36.5):
        w.fill(w.rect(x, 66, x + 3.5, 68), DARKWOOD[0])
    # bal ajtó csukva
    bevel(w, 2, 6, 20.5, 56, DARKWOOD, base=1)
    bevel(w, 4.5, 9, 18, 30, DARKWOOD, base=2); bevel(w, 4.5, 33, 18, 53, DARKWOOD, base=2)
    w.fill(w.ellipse(18.5, 32, 0.9, 1.6), GOLD[2])
    # jobb oldal nyitva: sötét belső
    inside = w.rect(21.5, 6, 40, 56)
    w.fill(inside, rgb('#2a1c14'))
    w.fill(w.rect(21.5, 10, 40, 11), STEEL[1])
    for (hx, col) in ((25, None), (31, BLUE), (36, None)):               # vállfák, egy ing még lóg
        w.line(hx, 11, hx - 2.5, 14, STEEL[2]); w.line(hx, 11, hx + 2.5, 14, STEEL[2]); w.line(hx - 2.5, 14, hx + 2.5, 14, STEEL[2])
        if col is not None:
            sh_ = w.poly([(hx - 3.5, 14), (hx + 3.5, 14), (hx + 4.5, 19), (hx + 3, 19), (hx + 3, 30), (hx - 3, 30), (hx - 3, 19), (hx - 4.5, 19)]) & inside
            w.ball(sh_, hx - 1, 20, 6, 12, col)
    # fiókok
    bevel(w, 2, 57.5, 40, 64.5, DARKWOOD, base=1)
    w.fill(w.rect(17, 60, 25, 61.5), GOLD[2])
    w.outline()
    c.blit(shear(w, 0.08), 0, 2)
    # a kinyílt ajtó (élből látszik, lóg a zsanéron)
    door = c.poly([(41, 10), (45.5, 13), (45.5, 62), (41, 60)])
    c.fill(door, DARKWOOD[1]); c.fill(c.edge_of(door, ((-1, 0),)), DARKWOOD[3]); c.fill(c.edge_of(door, ((1, 0), (0, 1), (0, -1))), DARKWOOD.line)
    # belül és körülötte a bab
    B.vine(c, [(30, 62), (33, 50), (29, 38), (34, 26), (30, 14), (33, 4), (31, -2)], 2.2, 1.4)
    B.vine(c, [(29, 38), (22, 33), (18, 24)], 1.2, 0.7)
    for (lx, ly, ln, ang, r) in ((33, 50, 9, 0.2, B.LEAF), (29, 38, 9, math.pi + 0.1, B.LEAF_Y), (34, 26, 10, -0.2, B.LEAF), (30, 14, 9, math.pi + 0.5, B.LEAF),
                                 (33, 4.5, 9, -0.5, B.LEAF_Y), (18, 24, 9, -math.pi / 2 - 0.3, B.LEAF), (22, 33, 7, math.pi - 0.2, B.LEAF_Y)):
        B.leaf(c, lx, ly, ln, ang, r, veins=ln >= 9)
    B.pod(c, 36, 30, 11); B.pod(c, 27.5, 42, 10); B.pod(c, 34.5, 53, 8)
    B.flower(c, 26, 18, 2.2)
    # kiesett zokni a földön
    sock = c.capsule(5, 73.5, 10, 73.5, 1.6) | c.capsule(10, 73.5, 11, 70.5, 1.5)
    c.fill(sock, RED[2])
    for x in (6, 8):
        c.vl(x, 72, 75, WHITE[3])
    c.outline()
    return c


def babos():
    return {'wall': babos_wall, 'baseboard': lambda: baseboard(DARKWOOD), 'window': babos_window,
            'pic': [babos_photo, babos_burst, babos_tv],
            'decor': [babos_lamp, babos_shelf], 'furn': [babos_sofa, babos_wardrobe]}


# ================================================================ összeállítás

def scoped(fn):
    """A rajzoló futása alatt ennek a modulnak és a paszulynak a skálái érvényesek."""
    def run():
        with B._scope, _scope:
            return fn()
    return run


def _wrap(theme_fn):
    def make():
        t = theme_fn()
        return {k: ([scoped(f) for f in v] if isinstance(v, list) else scoped(v)) for k, v in t.items()}
    return make


THEMES = {'kondi': kondi, 'iskola': iskola, 'patkany': patkany, 'labor': labor, 'jatszohaz': jatszohaz, 'babos': babos}
# mennyezetről, a faltól messzebb lógó díszek (lágyabb árnyék, lásd themes.FAR_HANGING)
FAR_HANGING = {('kondi', 0), ('jatszohaz', 0), ('babos', 0)}


# a lehullott vakolat a falban van, nem vet árnyékot
FLAT = {('jatszohaz', 'pic', 0)}


def register():
    """Feliratkozás a themes.py tábláiba (a make_art.py hívja)."""
    for tid, fn in THEMES.items():
        T.THEMES[tid] = _wrap(fn)
    T.FAR_HANGING.update(FAR_HANGING)
    T.FLAT.update(FLAT)


_scope.close()
