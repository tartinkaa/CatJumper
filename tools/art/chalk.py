"""Krétarajzok és krétával írt betűk a Cicaiskola tábláihoz.

A réteg (Chalk) a tábla valódi képpontjaiban dolgozik: a betűk 12 képpont
magasak, 2 képpont vastag vonallal, így a játékban (ahol egy rajzpixel két
képernyőpixel) telefonon is olvashatók. A végén a kréta szemcsés lesz: a vonal
itt-ott halványabb, és egy kevés por marad körülötte.

A táblák szövege a TIPS listában van; új tipphez elég egy új sort felvenni
(és a scripts/zones.gd "boards" számát növelni).
"""
import math
import numpy as np
from PIL import Image
from px import Canvas, Ramp, rgb, scaled
import cat as cat_art
import critters
from themes import bevel, STEEL
from env import WOOD

WHITE = (246, 246, 238)
YELLOW = (255, 226, 122)
PINK = (250, 172, 188)
BLUE = (164, 216, 246)

# A tábla zöldje sötétebb és egyenletesebb, mint a fal olajlábazata, hogy a
# kréta jól elváljon tőle.
SLATE = Ramp(['#1c4433', '#23523d', '#2a5d46', '#346a51'], '#12301f')

# Betűk: vonalláncok egy 7 széles, 12 magas mezőben (y = 1 a teteje, 11 az
# alja). Minden betű: (szélesség, [vonalak]).
GLYPHS = {
    'A': (8, [[(1, 11), (4, 1), (7, 11)], [(2, 8), (6, 8)]]),
    'B': (7, [[(1, 11), (1, 1), (4, 1), (6, 2), (6, 5), (4, 6), (1, 6)], [(4, 6), (6, 7), (6, 10), (4, 11), (1, 11)]]),
    'C': (7, [[(6, 2), (5, 1), (3, 1), (1, 3), (1, 9), (3, 11), (5, 11), (6, 10)]]),
    'D': (7, [[(1, 1), (1, 11), (4, 11), (6, 9), (6, 3), (4, 1), (1, 1)]]),
    'E': (7, [[(6, 1), (1, 1), (1, 11), (6, 11)], [(1, 6), (5, 6)]]),
    'F': (7, [[(6, 1), (1, 1), (1, 11)], [(1, 6), (5, 6)]]),
    'G': (8, [[(6, 2), (5, 1), (3, 1), (1, 3), (1, 9), (3, 11), (5, 11), (7, 9), (7, 6), (4, 6)]]),
    'H': (8, [[(1, 1), (1, 11)], [(7, 1), (7, 11)], [(1, 6), (7, 6)]]),
    'I': (2, [[(1, 1), (1, 11)]]),
    'J': (6, [[(5, 1), (5, 9), (4, 11), (2, 11), (1, 9)]]),
    'K': (7, [[(1, 1), (1, 11)], [(6, 1), (1, 7)], [(3, 5), (6, 11)]]),
    'L': (6, [[(1, 1), (1, 11), (5, 11)]]),
    'M': (9, [[(1, 11), (1, 1), (4.5, 7), (8, 1), (8, 11)]]),
    'N': (8, [[(1, 11), (1, 1), (7, 11), (7, 1)]]),
    'O': (8, [[(3, 1), (5, 1), (7, 3), (7, 9), (5, 11), (3, 11), (1, 9), (1, 3), (3, 1)]]),
    'P': (7, [[(1, 11), (1, 1), (4, 1), (6, 2), (6, 5), (4, 7), (1, 7)]]),
    'R': (7, [[(1, 11), (1, 1), (4, 1), (6, 2), (6, 5), (4, 6), (1, 6)], [(3, 6), (6, 11)]]),
    'S': (7, [[(6, 2), (5, 1), (2, 1), (1, 2), (1, 5), (2, 6), (5, 6), (6, 7), (6, 10), (5, 11), (2, 11), (1, 10)]]),
    'T': (8, [[(1, 1), (7, 1)], [(4, 1), (4, 11)]]),
    'U': (8, [[(1, 1), (1, 9), (3, 11), (5, 11), (7, 9), (7, 1)]]),
    'V': (8, [[(1, 1), (4, 11), (7, 1)]]),
    'Y': (8, [[(1, 1), (4, 6), (7, 1)], [(4, 6), (4, 11)]]),
    'Z': (7, [[(1, 1), (6, 1), (1, 11), (6, 11)]]),
    '1': (5, [[(1, 3), (3, 1), (3, 11)], [(1, 11), (5, 11)]]),
    '2': (7, [[(1, 3), (2, 1), (5, 1), (6, 3), (6, 5), (1, 11), (6, 11)]]),
    '.': (2, [[(1, 11), (1, 11)]]),
    ',': (3, [[(2, 10), (1, 13)]]),
    ':': (2, [[(1, 4), (1, 4)], [(1, 10), (1, 10)]]),
    '!': (2, [[(1, 1), (1, 7)], [(1, 11), (1, 11)]]),
    '?': (7, [[(1, 3), (2, 1), (5, 1), (6, 3), (6, 4), (3.5, 6), (3.5, 8)], [(3.5, 11), (3.5, 11)]]),
    '-': (5, [[(1, 6), (5, 6)]]),
    '=': (7, [[(1, 5), (6, 5)], [(1, 8), (6, 8)]]),
}
ACCENTS = {'Á': ('A', 1), 'É': ('E', 1), 'Í': ('I', 1), 'Ó': ('O', 1), 'Ú': ('U', 1),
           'Ö': ('O', 0), 'Ü': ('U', 0), 'Ő': ('O', 2), 'Ű': ('U', 2)}
GAP = 2                 # betűköz
SPACE = 5               # szóköz


def width(s):
    n = 0
    for ch in s:
        n += SPACE if ch == ' ' else GLYPHS[ACCENTS.get(ch, (ch,))[0]][0] + GAP
    return n - GAP


class Chalk:
    """Átlátszó krétaréteg: képpontonként szín és erősség (0..1)."""

    def __init__(self, w, h, seed=1):
        self.w, self.h = w, h
        self.col = np.zeros((h, w, 3), np.float32)
        self.al = np.zeros((h, w), np.float32)
        self.rnd = np.random.default_rng(seed)
        yy, xx = np.mgrid[0:h, 0:w]
        self.X, self.Y = xx + 0.5, yy + 0.5

    def put(self, mask, color, alpha=1.0):
        m = mask & (self.al < alpha)
        self.col[m] = color
        self.al[m] = alpha

    def line(self, pts, color=WHITE, r=1.05, alpha=1.0):
        m = np.zeros((self.h, self.w), bool)
        if len(pts) == 1:
            pts = pts * 2
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            dx, dy = x1 - x0, y1 - y0
            l2 = dx * dx + dy * dy
            t = 0 if l2 == 0 else np.clip(((self.X - x0) * dx + (self.Y - y0) * dy) / l2, 0, 1)
            m |= (self.X - x0 - t * dx) ** 2 + (self.Y - y0 - t * dy) ** 2 <= r * r
        self.put(m, color, alpha)

    def dashed(self, pts, color=WHITE, on=4, off=4):
        """Szaggatott vonal sűrű pontsor mentén (pl. ugrás íve)."""
        run = 0.0
        for a, b in zip(pts, pts[1:]):
            if run % (on + off) < on:
                self.line([a, b], color)
            run += math.dist(a, b)

    def arrow(self, pts, color=YELLOW, head=5, dash=False):
        (self.dashed if dash else self.line)(pts, color)
        (x0, y0), (x1, y1) = pts[-2], pts[-1]
        if dash and len(pts) > 4:
            x0, y0 = pts[-4]                         # íves nyílnál a vége felé mutató irány
        a = math.atan2(y1 - y0, x1 - x0)
        for s in (-0.7, 0.7):
            self.line([(x1, y1), (x1 - head * math.cos(a + s), y1 - head * math.sin(a + s))], color)

    def text(self, x, y, s, color=WHITE):
        for ch in s:
            if ch == ' ':
                x += SPACE
                continue
            base, acc = ACCENTS.get(ch, (ch, None))
            w, strokes = GLYPHS[base]
            dy = int(self.rnd.integers(0, 2))        # kézírás: a betűk kicsit táncolnak
            for st in strokes:
                self.line([(x + px, y + py + dy) for px, py in st], color)
            m = x + w / 2
            if acc == 0:
                self.line([(round(m - 2), y - 2 + dy)], color); self.line([(round(m + 2), y - 2 + dy)], color)
            elif acc == 1:
                self.line([(m - 1, y - 2 + dy), (m + 1.5, y - 4 + dy)], color)
            elif acc == 2:
                for k in (-2.5, 1.5):
                    self.line([(m + k, y - 2 + dy), (m + k + 1.5, y - 4 + dy)], color, r=0.9)
            x += w + GAP
        return x

    def sketch(self, img, x, y, color=WHITE, flip=False):
        """Egy játékbeli figura krétarajza: a körvonala és a sötét foltjai
        erős krétavonalak, a belseje halványan satírozott."""
        if not isinstance(img, Image.Image):
            img = img.image()
        a = np.array(img.convert('RGBA')).astype(np.float32)
        if flip:
            a = a[:, ::-1]
        op = a[:, :, 3] > 128
        lum = a[:, :, :3] @ np.array([0.3, 0.59, 0.11], np.float32)
        pad = np.pad(op, 1)
        inside = pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:]
        h, w = op.shape
        yy, xx = np.mgrid[0:h, 0:w]
        al = np.zeros((h, w), np.float32)
        al[op] = 0.16
        al[op & ((xx + yy) % 4 == 0)] = 0.34         # ferde satírozás
        # belső vonalak: szem, csíkok, fül, uszony (ahol a figura színe hirtelen sötétedik)
        lp = np.pad(np.where(op, lum, 0), 1, mode='edge')
        around = np.maximum.reduce([lp[:-2, 1:-1], lp[2:, 1:-1], lp[1:-1, :-2], lp[1:-1, 2:]])
        al[op & (around - lum > 26)] = 0.62
        al[op & (lum < 95)] = 0.95
        al[op & ~inside] = 1.0
        for j in range(h):
            for i in range(w):
                Y, X = y + j, x + i
                if al[j, i] > 0 and 0 <= Y < self.h and 0 <= X < self.w and al[j, i] > self.al[Y, X]:
                    self.al[Y, X] = al[j, i]; self.col[Y, X] = color

    def onto(self, c, ox, oy):
        """A krétaréteg rárakása a vászonra (ox, oy valódi képpontban)."""
        n = self.rnd.random(self.al.shape)
        al = self.al * (0.86 + 0.14 * n)
        al = np.where(n < 0.05, al * 0.6, al)        # a tábla érdessége
        p = np.pad(self.al, 1)
        near = np.maximum.reduce([p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]])
        dust = (self.al == 0) & (near > 0.9) & (self.rnd.random(self.al.shape) < 0.10)
        al[dust] = 0.22
        self.col[dust] = WHITE
        reg = c.a[oy:oy + self.h, ox:ox + self.w]
        reg[:, :, :3] = (self.col * al[:, :, None] + reg[:, :, :3] * (1 - al[:, :, None])).astype(np.uint8)


# ---------------------------------------------------------------- figurák

def _native(fn, *args):
    """A játékbeli figura a saját (1x) felbontásában."""
    with scaled(1):
        return fn(*args)


def _cat(mode='walk', eyes='open', phase=0.6):
    return _native(cat_art.frame, phase, mode, eyes)


def _pad(k, x0, x1, y):
    """Kaparófa lapja oldalról: vonalzószerű krétacsík."""
    k.line([(x0, y), (x1, y), (x1, y + 5), (x0, y + 5), (x0, y)], BLUE)


def _arc(x0, y0, x1, y1, h, n=24):
    return [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n - h * 4 * (i / n) * (1 - i / n)) for i in range(n + 1)]


def _heart(k, x, y, color=PINK):
    k.line([(x, y + 3), (x + 2, y + 1), (x + 4, y + 1), (x + 6, y + 3), (x + 8, y + 1), (x + 10, y + 1), (x + 12, y + 3),
            (x + 12, y + 6), (x + 6, y + 12), (x, y + 6), (x, y + 3)], color)


def _mouse(k, x, y):
    """Krétaegér oldalról (30 képpont széles): test, nagy fül, szem, farok."""
    k.line([(x + 9, y + 15), (x + 7, y + 12), (x + 8, y + 7), (x + 12, y + 4), (x + 17, y + 4), (x + 23, y + 7),
            (x + 30, y + 13), (x + 28, y + 15), (x + 9, y + 15)])
    for px in range(11, 20, 3):                      # satírozás a hátán
        k.line([(x + px, y + 12), (x + px + 3, y + 8)], WHITE, r=0.7, alpha=0.4)
    k.line([(x + 18, y + 5), (x + 16, y + 2), (x + 18, y), (x + 21, y + 1), (x + 21, y + 5)], PINK)
    k.line([(x + 24, y + 10)], WHITE)
    k.line([(x + 7, y + 13), (x + 3, y + 14), (x, y + 11), (x + 2, y + 7), (x, y + 4)], PINK, r=0.8)
    k.line([(x + 30, y + 13)], PINK)


# ---------------------------------------------------------------- a tippek rajzai
# Mindegyik a tábla bal oldali, kb. 62 képpont széles sávjába rajzol.

def draw_taps(k):
    k.sketch(_cat(), 7, 32)
    k.arrow([(31, 29), (31, 10)], YELLOW, 7)
    k.arrow([(32, 85), (13, 85)], YELLOW, 6)
    k.arrow([(32, 85), (51, 85)], YELLOW, 6)


def draw_through(k):
    _pad(k, 6, 60, 50)
    k.sketch(_cat('rise'), 9, 7)
    k.arrow([(33, 90), (33, 61)], YELLOW, 7)


def draw_air(k):
    k.line([(5, 90), (61, 90)], BLUE)
    k.dashed(_arc(8, 86, 30, 62, 14), YELLOW)
    k.arrow(_arc(30, 62, 56, 44, 14), YELLOW, 5, dash=True)
    k.sketch(_cat('rise'), 5, 8)


def draw_calm(k):
    # energiacsík, amiből alig maradt; fölötte egy szapora koppintás nyoma
    k.sketch(_cat(eyes='closed'), 8, 14)
    k.line([(6, 66), (60, 66), (60, 80), (6, 80), (6, 66)])
    for x in range(10, 23, 2):
        k.line([(x, 70), (x, 76)], PINK)
    k.arrow([(54, 73), (30, 73)], YELLOW, 5)


def draw_tired(k):
    k.sketch(_cat(eyes='closed'), 6, 30)
    for (x, y, s) in ((44, 20, 6), (53, 8, 8)):
        k.line([(x, y), (x + s, y), (x, y + s), (x + s, y + s)], BLUE)
    k.sketch(_native(critters.treat_frame, 0), 24, 77, YELLOW)


def draw_dog(k):
    k.sketch(_native(critters.dog_frame, 0.6), 7, 26)
    k.text(14, 75, '-2', WHITE)
    _heart(k, 34, 74)


def draw_fall(k):
    _pad(k, 4, 26, 12)
    k.arrow(_arc(24, 8, 48, 42, 4), YELLOW, 5, dash=True)
    k.sketch(_cat('fall'), 10, 47)
    k.line([(5, 91), (61, 91)], BLUE)


def draw_edge(k):
    _pad(k, 4, 48, 56)
    k.sketch(_cat(), 1, 18)
    k.dashed([(54, y) for y in range(56, 88, 2)], PINK, 3, 3)
    k.line([(50, 84), (54, 89), (58, 84)], PINK)
    k.arrow([(38, 74), (14, 74)], YELLOW, 6)


# (rajz, [(szöveg, szín), ...]) – legfeljebb 4 sor, soronként kb. 150 képpont
TIPS = [
    (draw_taps, [('1. KOPPINTÁS:', WHITE), ('UGRÁS', YELLOW), ('2. KOPPINTÁS:', WHITE), ('FORDULÁS', YELLOW)]),
    (draw_through, [('UGORJ ALULRÓL!', YELLOW), ('A POLCOKON', WHITE), ('ÁT TUDSZ', WHITE), ('UGRANI', WHITE)]),
    (draw_edge, [('FORDULJ MEG', YELLOW), ('A POLC SZÉLÉN,', WHITE), ('KÜLÖNBEN', WHITE), ('LEESEL!', PINK)]),
    (draw_air, [('A LEVEGŐBEN IS', YELLOW), ('UGORHATSZ, DE', WHITE), ('TÖBB ENERGIA', WHITE), ('KELL HOZZÁ', WHITE)]),
    (draw_dog, [('KERÜLD A KUTYÁT!', YELLOW), ('EGY HARAPÁS', WHITE), ('KÉT SZÍV', PINK)]),
    (draw_calm, [('NE KAPKODJ!', YELLOW), ('MINDEN UGRÁS', WHITE), ('ENERGIÁBA', WHITE), ('KERÜL', WHITE)]),
    (draw_fall, [('LEESTÉL?', YELLOW), ('NEM BAJ, EZÉRT', WHITE), ('NEM VESZÍTESZ', WHITE), ('SZÍVET', PINK)]),
    (draw_tired, [('ELFÁRADTÁL?', YELLOW), ('SÉTÁLJ TOVÁBB,', WHITE), ('ÉS KERESS', WHITE), ('JUTIFALIT!', WHITE)]),
]

W, H = 116, 56                       # a nagy tábla logikai mérete (2x felbontásban 232x112)


def _slate(c, x0, y0, x1, y1):
    """A tábla lapja: sötétzöld, letörölt kréta halvány foltjaival."""
    brd = c.rect(x0, y0, x1, y1)
    L = 0.5 + 0.22 * np.sin(c.X * 0.16 + c.Y * 0.12) + 0.12 * np.cos(c.Y * 0.5 - c.X * 0.05)
    c.tone(brd, L, SLATE, (0.2, 0.55, 0.8))
    c.fill(c.inner(brd, ((0, -1), (-1, 0))), SLATE.line)


def tray(c, x0, x1, y):
    """Krétatartó színes krétákkal és szivaccsal."""
    bevel(c, x0, y, x1, y + 3, WOOD)
    x = x0 + 6
    for col, w in ((WHITE, 4), (PINK, 3), (YELLOW, 2.5), (BLUE, 3.5)):
        c.fill(c.rect(x, y - 1.5, x + w, y), col + (255,)); c.hl(x, x + w, y - c.u, tuple(int(v * 0.75) for v in col) + (255,))
        x += w + 2
    sx = x1 - 14
    c.fill(c.rect(sx, y - 2.5, sx + 7, y), rgb('#f2c230')); c.hl(sx, sx + 7, y - 2.5, rgb('#fbe27a'))
    c.fill(c.rect(sx, y - 1, sx + 7, y), rgb('#3f8038'))


def tip_board(i):
    """A nagy iskolai tábla az i. tippel."""
    draw, lines = TIPS[i]
    c = Canvas(W, H)
    bevel(c, 0, 0, W, H - 3, WOOD)
    c.grain(c.rect(0.5, 0.5, W - 0.5, 2.5) | c.rect(0.5, H - 5.5, W - 0.5, H - 3.5), WOOD[1], spacing=1.4, wave=0.3, freq=0.25, seed=i + 3)
    _slate(c, 3, 3, W - 3, H - 6)
    for sx in (1.5, W - 1.5):                        # csavarok a keret sarkaiban
        for sy in (1.5, H - 4.5):
            c.fill(c.ellipse(sx, sy, 0.8, 0.8), STEEL[1]); c.dot(sx - 0.5, sy - 0.5, STEEL[3])
    k = Chalk((W - 6) * c.k, (H - 9) * c.k, seed=100 + i)
    draw(k)
    pitch = 21
    y = round((k.h - (len(lines) - 1) * pitch - 12) / 2) + 1
    for s, col in lines:
        assert 66 + width(s) <= k.w - 2, f'túl hosszú sor a táblán: {s} ({width(s)})'
        k.text(66, y, s, col)
        y += pitch
    k.onto(c, 3 * c.k, 3 * c.k)
    tray(c, 3, W - 3, H - 3)
    return c


def small_board():
    """A kis tábla képes tippje: egy egér annyit ér, mint két jutifali."""
    c = Canvas(52, 36)
    bevel(c, 0, 1, 52, 31, WOOD)
    _slate(c, 2, 3, 50, 29)
    k = Chalk(96, 52, seed=7)
    k.text((k.w - width('ENERGIA:')) // 2, 6, 'ENERGIA:', YELLOW)
    treat = _native(critters.treat_frame, 0)
    _mouse(k, 5, 29)
    k.text(38, 28, '=')
    k.sketch(treat, 49, 28, YELLOW); k.sketch(treat, 72, 28, YELLOW)
    k.onto(c, 4, 6)
    tray(c, 3, 49, 31)
    return c


def boards():
    return [lambda i=i: tip_board(i) for i in range(len(TIPS))]
