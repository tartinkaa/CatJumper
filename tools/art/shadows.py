"""Valósághű vetett árnyékok a háttértárgyakhoz.

Minden tárgyhoz külön árnyékkép készül (<név>_sh.png): fehér szín, az
átlátszóság adja az árnyék erejét, a játék a szoba árnyékszínével festi
(modulate). Az árnyékkép minden oldalon PAD képponttal nagyobb a tárgynál,
így a tárgy bal felső sarka az árnyékkép (PAD, PAD) pontjára esik (a tetőn álló tárgyak árnyéka jobbra még szélesebb).

A fény balról-felülről-elölről jön (px.LIGHT), ezért az árnyék jobbra-lefelé
(a falon) vagy jobbra-hátra (a tető padlóján) esik. Az árnyék szélét a
távolság lágyítja: ahol a tárgy a falhoz/padlóhoz ér, éles és sötét, ahol
távolabb van, szélesebb és halványabb (félárnyék). A lágy szél pixelgrafikás
lépcsőkből és sakktáblás átmenetből áll, nem elmosott foltból.
"""
import numpy as np
from PIL import Image, ImageFilter

PAD = 16

# fajta: (eltolás felül (dx, dy), eltolás alul, elmosás felül, alul, erősség)
# Az értékek valódi képpontokban értendők (a tárgyak 2x felbontásúak).
KINDS = {
    # bekeretezett kép: felül a szögön lóg, alul elbillen a faltól
    'pic': ((2, 3), (5, 8), 1.0, 2.2, 0.85),
    # falra szerelt dísz (polc, óra, szekrény, kamera...)
    'decor': ((5, 8), (6, 9), 1.8, 2.4, 0.8),
    # mennyezetről lógó tárgy, messze a faltól
    'hang': ((12, 20), (14, 23), 3.5, 4.5, 0.55),
    # padlón álló bútor a fal előtt
    'furn': ((7, 11), (7, 11), 2.6, 1.6, 0.8),
}


def _alpha(img):
    a = np.array(img.convert('RGBA'))[:, :, 3]
    return (a > 0).astype(np.float32)


def _blur(a, r):
    if r <= 0:
        return a
    im = Image.fromarray((a * 255).astype(np.uint8), 'L').filter(ImageFilter.GaussianBlur(r))
    return np.array(im).astype(np.float32) / 255.0


def _pixelize(a, levels=5):
    """Lépcsős átlátszóság sakktáblás átmenettel (pixelgrafikás lágy szél)."""
    H, W = a.shape
    yy, xx = np.mgrid[0:H, 0:W]
    bayer = np.array([[0.0, 0.5], [0.75, 0.25]])[yy % 2, xx % 2] - 0.375
    q = np.floor(a * (levels - 1) + 0.5 + bayer * 0.9) / (levels - 1)
    return np.clip(q, 0, 1)


def _image(a):
    H, W = a.shape
    out = np.zeros((H, W, 4), np.uint8)
    out[:, :, :3] = 255
    out[:, :, 3] = (np.clip(a, 0, 1) * 255).astype(np.uint8)
    return Image.fromarray(out, 'RGBA')


def wall_shadow(img, kind):
    """Falra vetett árnyék. Visszaadja a PAD-dal megnövelt árnyékképet."""
    (tx, ty), (bx, by), r0, r1, strength = KINDS[kind]
    m = _alpha(img)
    H, W = m.shape
    P = PAD
    out_far = np.zeros((H + 2 * P, W + 2 * P), np.float32)
    rows = np.nonzero(m.any(axis=1))[0]
    top, bot = (rows[0], rows[-1]) if len(rows) else (0, H - 1)
    for y in range(H):
        t = 0.0 if bot == top else min(1.0, max(0.0, (y - top) / (bot - top)))
        dx = int(round(tx + (bx - tx) * t))
        dy = int(round(ty + (by - ty) * t))
        yy = y + P + dy
        if 0 <= yy < out_far.shape[0]:
            out_far[yy, P + dx:P + dx + W] = np.maximum(out_far[yy, P + dx:P + dx + W], m[y])
    # félárnyék: felül élesebb, alul lágyabb (két elmosás keveréke)
    soft0, soft1 = _blur(out_far, r0), _blur(out_far, r1)
    w = np.clip((np.arange(out_far.shape[0])[:, None] - (top + P)) / max(1, bot - top), 0, 1)
    a = soft0 * (1 - w) + soft1 * w
    a *= strength
    # érintkezési árnyék: ahol a tárgy a falhoz ér, keskeny, sötét sáv
    contact = np.zeros_like(out_far)
    contact[P + 1:P + 1 + H, P + 1:P + 1 + W] = m
    a = np.maximum(a, _blur(contact, 0.8) * min(1.0, strength + 0.1))
    if kind == 'furn':
        floor = P + bot + 1                       # a padló vonala
        a[floor:, :] = 0
        # a fal és a padló találkozásánál a bútor alatt összegyűlő árnyék
        cols = np.nonzero(m.any(axis=0))[0]
        x0, x1 = cols[0] + P - 2, cols[-1] + P + int(bx) + 4
        band = np.zeros_like(a)
        for k in range(7):
            band[floor - 1 - k, x0:x1] = (1 - k / 7) ** 1.6
        a = np.maximum(a, _blur(band, 1.2) * strength)
        a[floor:, :] = 0
    a[P:P + H, P:P + W][m > 0] = np.maximum(a[P:P + H, P:P + W][m > 0], 0)   # a tárgy úgyis takarja
    return _image(_pixelize(a))


def ground_shadow(img, shear=0.62, squash=0.26, strength=0.75):
    """A tető padlójára vetett árnyék: a tárgy körvonala lapítva és jobbra-hátra
    döntve. A talpnál éles és sötét, a csúcs felé egyre lágyabb és halványabb."""
    m = _alpha(img)
    H, W = m.shape
    P = PAD
    out = np.zeros((H + 2 * P, W + 2 * P + int(H * shear) + 8), np.float32)
    hgt = np.zeros_like(out)
    rows = np.nonzero(m.any(axis=1))[0]
    bot = rows[-1] if len(rows) else H - 1
    for y in range(H):
        h = bot - y                                # magasság a talp fölött
        dx = int(round(h * shear))
        dy = -int(round(h * squash))
        yy = P + bot + dy
        if 0 <= yy < out.shape[0]:
            seg = out[yy, P + dx:P + dx + W]
            np.maximum(seg, m[y], out=seg)
            hs = hgt[yy, P + dx:P + dx + W]
            hs[m[y] > 0] = np.maximum(hs[m[y] > 0], h)
    # a lapítás miatt kimaradt sorok kitöltése
    out = np.maximum(out, np.roll(out, 1, axis=0))
    hgt = np.maximum(hgt, np.roll(hgt, 1, axis=0))
    t = np.clip(hgt / max(1, bot), 0, 1)
    a = _blur(out, 1.0) * (1 - t) + _blur(out, 3.0) * t
    a *= strength * (1 - 0.45 * t)
    # érintkezési árnyék a talp alatt
    cols = np.nonzero(m[bot])[0]
    if len(cols):
        band = np.zeros_like(a)
        band[P + bot - 1:P + bot + 2, P + cols[0] - 1:P + cols[-1] + 3] = 1
        a = np.maximum(a, _blur(band, 1.0) * strength)
    a[P + bot + 2:, :] *= 0.0
    return _image(_pixelize(a))
