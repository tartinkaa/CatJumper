"""Kijelző-elemek: szívek, energiacsík, gombok, panelek, ikonok."""
from PIL import Image
from px import Canvas, Ramp, rgb

INK = rgb('#2b1b1f')
RED = Ramp(['#8e1f2a', '#c8323c', '#ee4f5a', '#ff9a94'], '#4d1018')
GREYR = Ramp(['#6b5f58', '#8f8279', '#b3a69b', '#d3c8bd'], '#3f3530')

HEART = [
    "..XXX...XXX..",
    ".X###X.X###X.",
    "X#####X#####X",
    "X###########X",
    "X###########X",
    "X###########X",
    ".X#########X.",
    "..X#######X..",
    "...X#####X...",
    "....X###X....",
    ".....X#X.....",
    "......X......",
]


def heart(full):
    r = RED if full else GREYR
    c = Canvas(13, 12)
    for y, row in enumerate(HEART):
        for x, ch in enumerate(row):
            if ch == 'X':
                c.px(x, y, r.line)
            elif ch == '#':
                col = r[2]
                if y >= 6 or x >= 10 or (x in (5,) and y < 3):
                    col = r[1]
                if y >= 8 and x >= 6:
                    col = r[0] if full else r[1]
                c.px(x, y, col)
    if full:
        c.pxs([(2, 2), (3, 2), (2, 3)], (255, 255, 255, 255))
        c.pxs([(4, 2), (2, 4)], r[3])
        c.pxs([(8, 2), (9, 2)], r[3])
    else:
        c.pxs([(2, 2), (3, 2)], r[3])
    return c


def hearts_sheet():
    out = Image.new('RGBA', (26, 12), (0, 0, 0, 0))
    out.paste(heart(True).image(), (0, 0))
    out.paste(heart(False).image(), (13, 0))
    return out


def nine(base, hi, lo, line, size=24, radius=3, inner=None):
    """Egyszerű 9-részes panel pixeles lekerekítéssel és fazettával."""
    c = Canvas(size, size)
    c.fill(c.rect(0, 0, size, size), line)
    c.fill(c.rect(2, 2, size - 2, size - 2), base)
    c.fill(c.rect(2, 2, size - 2, 4), hi)
    c.fill(c.rect(2, 2, 4, size - 2), hi)
    c.fill(c.rect(2, size - 5, size - 2, size - 2), lo)
    c.fill(c.rect(size - 4, 4, size - 2, size - 2), lo)
    if inner is not None:
        c.fill(c.rect(4, 4, size - 4, size - 5), inner)
    # sarkok
    cut = [(0, 0), (1, 0), (0, 1)]
    for (x, y) in cut:
        for (fx, fy) in ((x, y), (size - 1 - x, y), (x, size - 1 - y), (size - 1 - x, size - 1 - y)):
            c.a[fy, fx] = (0, 0, 0, 0)
    for (fx, fy) in ((1, 1), (size - 2, 1), (1, size - 2), (size - 2, size - 2)):
        c.a[fy, fx] = line
    for (fx, fy) in ((2, 2), (size - 3, 2), (2, size - 3), (size - 3, size - 3)):
        c.a[fy, fx] = line
    return c


def panels():
    """Négy panel egymás mellett: krém ablak, sárga gomb, kék gomb, szürke gomb, sötét sáv."""
    specs = [
        (rgb('#fff3dc'), rgb('#ffffff'), rgb('#e6cfa6'), INK),
        (rgb('#ffcf4d'), rgb('#ffe89a'), rgb('#d9962a'), INK),
        (rgb('#6fc3ea'), rgb('#b5e4fa'), rgb('#3d8fc4'), INK),
        (rgb('#b9b1aa'), rgb('#d9d3cd'), rgb('#8a817a'), INK),
        (rgb('#3a2a30'), rgb('#57424a'), rgb('#2b1b1f'), INK),
    ]
    out = Image.new('RGBA', (24 * len(specs), 24), (0, 0, 0, 0))
    for i, (b, h, l, ln) in enumerate(specs):
        out.paste(nine(b, h, l, ln).image(), (i * 24, 0))
    return out


def bar_fill():
    """Energiacsík töltete: 3 szín (zöld, sárga, piros), 8x8-as csempék."""
    cols = [Ramp(['#2f7a2f', '#49a83f', '#6fd35a', '#b5f29a'], '#1c4a1c'),
            Ramp(['#9a6a12', '#d49a1e', '#f6c93f', '#fff09a'], '#5a3a08'),
            Ramp(['#8e1f2a', '#c8323c', '#ee5a5f', '#ff9a94'], '#4d1018')]
    out = Image.new('RGBA', (24, 8), (0, 0, 0, 0))
    for i, r in enumerate(cols):
        c = Canvas(8, 8)
        c.fill(c.rect(0, 0, 8, 8), r[2])
        c.fill(c.rect(0, 0, 8, 2), r[3])
        c.fill(c.rect(0, 6, 8, 8), r[1])
        c.pxs([(1, 3), (5, 4)], r[3])
        out.paste(c.image(), (i * 8, 0))
    return out


ARROW_UP = [
    "......XX......",
    ".....X##X.....",
    "....X####X....",
    "...X######X...",
    "..X########X..",
    ".X##########X.",
    "XXXXX####XXXXX",
    "....X####X....",
    "....X####X....",
    "....X####X....",
    "....X####X....",
    "....XXXXXX....",
]
ARROW_TURN = [
    "...XX..........XX...",
    "..X#X..........X#X..",
    ".X##XXXXXXXXXXXX##X.",
    "X##################X",
    "X##################X",
    ".X##XXXXXXXXXXXX##X.",
    "..X#X..........X#X..",
    "...XX..........XX...",
]
ZZZ = [
    "XXXXX.......",
    "...X........",
    "..X...XXXX..",
    ".X......X...",
    "XXXXX..X....",
    "......XXXX..",
]


def glyph(rows, fill=(255, 255, 255, 255), line=INK):
    c = Canvas(len(rows[0]), len(rows))
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == 'X':
                c.px(x, y, line)
            elif ch == '#':
                c.px(x, y, fill)
    return c


def icons():
    """Ikonok egy lapon: fel-nyíl (14x12), fordulás (20x8), zzz (12x6)."""
    out = Image.new('RGBA', (48, 12), (0, 0, 0, 0))
    out.paste(glyph(ARROW_UP).image(), (0, 0))
    out.paste(glyph(ARROW_TURN).image(), (14, 2))
    out.paste(glyph(ZZZ, line=(255, 255, 255, 255)).image(), (35, 3))
    return out
