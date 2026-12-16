"""Kis pixelgrafika-eszköztár: formák, árnyalás tónusskálával, körvonal.

A játék minden sprite-ja ebből készül (lásd make_art.py), így a grafika
újragenerálható és finomítható kódból.
"""
import math
import numpy as np
from PIL import Image, ImageDraw


def rgb(h):
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


class Ramp:
    """Tónusskála sötéttől világosig + körvonalszín."""
    registry = {}

    def __init__(self, tones, line):
        self.t = [rgb(c) for c in tones]
        self.line = rgb(line)
        for c in self.t:
            Ramp.registry[c] = self.line

    def __getitem__(self, i):
        return self.t[max(0, min(len(self.t) - 1, i))]

    def __len__(self):
        return len(self.t)


LIGHT = (-0.42, -0.72, 0.55)   # fény balról-fentről

# Felbontásszorzó: K = 2 esetén a vászon ugyanazokkal a koordinátákkal
# rajzol, de kétszer akkora képet ad, finomabb formákkal és 1 pixeles
# körvonallal (így a nagyobb tárgyak is részletes pixelgrafikák maradnak,
# nem csak felnagyított, kockásabb képek). Lásd: scaled().
K = 1


class scaled:
    """with scaled(2): ...  -- az itt létrehozott vásznak K-szoros felbontásúak."""
    def __init__(self, k):
        self.k = k

    def __enter__(self):
        global K
        self.old, K = K, self.k

    def __exit__(self, *exc):
        global K
        K = self.old


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h          # logikai méret (ebben rajzolunk)
        self.k = k = K
        self.a = np.zeros((h * k, w * k, 4), np.uint8)
        yy, xx = np.mgrid[0:h * k, 0:w * k]
        self.X = (xx + 0.5) / k
        self.Y = (yy + 0.5) / k

    def at(self, mask, x, y):
        """Egy maszk értéke a logikai (x, y) pixelben."""
        return mask[int(y) * self.k + self.k // 2, int(x) * self.k + self.k // 2]

    # ---- maszkok ----
    def ellipse(self, cx, cy, rx, ry, ang=0.0):
        dx, dy = self.X - cx, self.Y - cy
        if ang:
            c, s = math.cos(-ang), math.sin(-ang)
            dx, dy = dx * c - dy * s, dx * s + dy * c
        return (dx / rx) ** 2 + (dy / ry) ** 2 <= 1.0

    def rect(self, x0, y0, x1, y1):
        return (self.X >= x0) & (self.X < x1) & (self.Y >= y0) & (self.Y < y1)

    def poly(self, pts):
        k = self.k
        im = Image.new('1', (self.w * k, self.h * k), 0)
        ImageDraw.Draw(im).polygon([(x * k, y * k) for x, y in pts], fill=1)
        return np.array(im, dtype=bool)

    def capsule(self, x0, y0, x1, y1, r0, r1=None):
        if r1 is None:
            r1 = r0
        dx, dy = x1 - x0, y1 - y0
        l2 = dx * dx + dy * dy
        if l2 == 0:
            t = np.zeros_like(self.X)
        else:
            t = np.clip(((self.X - x0) * dx + (self.Y - y0) * dy) / l2, 0, 1)
        px, py = x0 + t * dx, y0 + t * dy
        r = r0 + (r1 - r0) * t
        return (self.X - px) ** 2 + (self.Y - py) ** 2 <= r * r

    def curve(self, pts, r0, r1=None):
        """Vastag görbe pontok mentén (lineáris szakaszok), változó vastagsággal."""
        if r1 is None:
            r1 = r0
        m = np.zeros(self.a.shape[:2], bool)
        n = len(pts) - 1
        for i in range(n):
            ra = r0 + (r1 - r0) * i / n
            rb = r0 + (r1 - r0) * (i + 1) / n
            m |= self.capsule(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], ra, rb)
        return m

    # ---- festés ----
    def fill(self, mask, color):
        self.a[mask] = color if len(color) == 4 else rgb(color)

    def px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            k = self.k
            self.a[int(y) * k:(int(y) + 1) * k, int(x) * k:(int(x) + 1) * k] = color

    def pxs(self, pts, color):
        for x, y in pts:
            self.px(x, y, color)

    def tone(self, mask, L, ramp, thr):
        """L (0..1 fényesség) alapján tónus a skáláról."""
        idx = np.digitize(L, thr)
        out = np.zeros(self.a.shape, np.uint8)
        for i in range(len(thr) + 1):
            out[idx == i] = ramp[i]
        self.a[mask] = out[mask]

    def ball(self, mask, cx, cy, rx, ry, ramp, thr=(0.30, 0.52, 0.88), ang=0.0, light=LIGHT):
        """Gömbszerű árnyalás: ellipszoid normálja és a fény szorzata."""
        dx, dy = (self.X - cx), (self.Y - cy)
        if ang:
            c, s = math.cos(-ang), math.sin(-ang)
            dx, dy = dx * c - dy * s, dx * s + dy * c
        nx, ny = dx / rx, dy / ry
        if ang:
            c, s = math.cos(ang), math.sin(ang)
            nx, ny = nx * c - ny * s, nx * s + ny * c
        nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1))
        ln = math.sqrt(sum(v * v for v in light))
        L = (nx * light[0] + ny * light[1] + nz * light[2]) / ln
        L = (L + 1) / 2
        self.tone(mask, L, ramp, thr)

    def tube(self, mask, x0, y0, x1, y1, r, ramp, thr=(0.30, 0.52, 0.88), light=LIGHT):
        """Hengerszerű árnyalás egy szakasz mentén."""
        dx, dy = x1 - x0, y1 - y0
        l = math.hypot(dx, dy) or 1.0
        ux, uy = dx / l, dy / l
        # merőleges távolság előjellel
        d = ((self.X - x0) * (-uy) + (self.Y - y0) * ux) / r
        d = np.clip(d, -1, 1)
        nx, ny = -uy * d, ux * d
        nz = np.sqrt(np.clip(1 - d * d, 0, 1))
        ln = math.sqrt(sum(v * v for v in light))
        L = (nx * light[0] + ny * light[1] + nz * light[2]) / ln
        L = (L + 1) / 2
        self.tone(mask, L, ramp, thr)

    def filled(self):
        return self.a[:, :, 3] > 0

    def edge_of(self, mask, dirs=((0, 1), (1, 0), (0, -1), (-1, 0))):
        """A maszk azon pixelei, amelyeknek az adott irányban a szomszédja a maszkon kívül van."""
        out = np.zeros_like(mask)
        H, W = mask.shape
        for dx, dy in dirs:
            sh = np.zeros_like(mask)
            ys = slice(max(0, -dy), H - max(0, dy))
            yd = slice(max(0, dy), H - max(0, -dy))
            xs = slice(max(0, -dx), W - max(0, dx))
            xd = slice(max(0, dx), W - max(0, -dx))
            sh[ys, xs] = mask[yd, xd]
            out |= mask & ~sh
        return out

    def outline(self, default=(40, 24, 22, 255), sel=True):
        """Külső, 1 pixeles körvonal; színe a szomszéd anyag körvonalszíne."""
        f = self.filled()
        src = self.a.copy()
        H, W = f.shape
        for y in range(H):
            for x in range(W):
                if f[y, x]:
                    continue
                col = None
                for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
                    nx_, ny_ = x + dx, y + dy
                    if 0 <= nx_ < W and 0 <= ny_ < H and f[ny_, nx_]:
                        c = tuple(int(v) for v in src[ny_, nx_])
                        col = Ramp.registry.get(c, default) if sel else default
                        break
                if col is not None:
                    self.a[y, x] = col

    # ---- kimenet ----
    def image(self):
        return Image.fromarray(self.a, 'RGBA')

    def blit(self, other, ox, oy):
        src = other.a if isinstance(other, Canvas) else np.array(other.convert('RGBA'))
        h, w = src.shape[:2]
        ox, oy = ox * self.k, oy * self.k
        H, W = self.a.shape[:2]
        for y in range(h):
            for x in range(w):
                if src[y, x, 3] > 0 and 0 <= ox + x < W and 0 <= oy + y < H:
                    if src[y, x, 3] == 255:
                        self.a[oy + y, ox + x] = src[y, x]
                    else:
                        d = self.a[oy + y, ox + x].astype(float)
                        s = src[y, x].astype(float)
                        al = s[3] / 255.0
                        if d[3] == 0:
                            self.a[oy + y, ox + x] = src[y, x]
                        else:
                            o = d.copy()
                            o[:3] = s[:3] * al + d[:3] * (1 - al)
                            o[3] = max(d[3], s[3])
                            self.a[oy + y, ox + x] = o.astype(np.uint8)


def sheet(frames, cols=None, pad=0):
    """Képkockák egy sorba/rácsba rendezve."""
    cols = cols or len(frames)
    rows = (len(frames) + cols - 1) // cols
    w, h = frames[0].w, frames[0].h
    out = Image.new('RGBA', (cols * (w + pad), rows * (h + pad)), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        out.paste(f.image(), ((i % cols) * (w + pad), (i // cols) * (h + pad)))
    return out


def preview(img, scale=8, bg=(120, 130, 150, 255)):
    big = img.resize((img.width * scale, img.height * scale), Image.NEAREST)
    out = Image.new('RGBA', big.size, bg)
    out.alpha_composite(big)
    return out
