"""Carteles animados para los videos: lista (se suman ítems), cuenta (renglones que se restan), barras, texto y tarjeta."""
from PIL import Image, ImageDraw
import short2d as Z
cl = Z.clamp
COL = dict(teal=Z.TEAL, rojo=Z.RED, cobre=Z.COPPER)
def f_(s, p='Black'): return Z.F(s, p) if p != 'Black' else Z.F(s)
def sube(t, a, d=.24): return cl((t - a) / d)
def panel(w, h): im = Image.new('RGBA', (w, h + 40)); im.alpha_composite(Z.box(w, h), (0, 40)); return im, ImageDraw.Draw(im)
def etiqueta(d, k, col, s=44): kw = Z.tw(k, f_(s)) + 56; d.rounded_rectangle([44, 4, 44 + kw, 78], 24, fill=col, outline=Z.INK, width=7); d.text((44 + kw / 2, 41), k, font=f_(s), fill=Z.CREAM, anchor='mm')
def lista(c, u):
    I = c['items']; w = c.get('ancho', 900); im, d = panel(w, 92 + 92 * len(I)); etiqueta(d, c['arriba'], COL[c.get('color', 'teal')])
    for i, x in enumerate(I):
        if u < c['en'][i]: continue
        y = 142 + 92 * i; d.ellipse([44, y - 32, 108, y + 32], fill=COL[c.get('color', 'teal')], outline=Z.INK, width=6); d.text((76, y), str(i + 1), font=f_(40), fill=Z.CREAM, anchor='mm'); s = 54
        while Z.tw(x, f_(s)) > w - 170: s -= 2
        d.text((134, y), x, font=f_(s), fill=Z.INK, anchor='lm')
    return Z.shadowed(im)
def cuenta(c, u):
    I = c['filas']; w = 960; im, d = panel(w, 92 + 88 * len(I)); etiqueta(d, c['arriba'], COL[c.get('color', 'cobre')])
    for i, (a, b, k) in enumerate(I):
        if u < c['en'][i]: continue
        y = 140 + 88 * i; col = dict(n=Z.INK, r=(190, 48, 40), v=(26, 118, 104))[k]
        if k == 'v': d.line([(40, y - 44), (w - 40, y - 44)], fill=Z.INK, width=6)
        d.text((48, y), a, font=f_(44, 'Bold'), fill=(96, 58, 36), anchor='lm'); d.text((w - 48, y), b, font=f_(60 if k == 'v' else 54), fill=col, anchor='rm')
    return Z.shadowed(im)
def barras(c, u):
    I = c['barras']; w = 1000; im, d = panel(w, 470); etiqueta(d, c['arriba'], COL[c.get('color', 'rojo')]); m = max(x[1] for x in I)
    for i, (n, v, q, k) in enumerate(I):
        z = Z.back(cl((u - c['en'][i]) / .12)) if u > c['en'][i] else 0; x = 270 + i * (w - 540) // max(1, len(I) - 1) if len(I) > 1 else w // 2; h = int(250 * v / m * z); d.rounded_rectangle([x - 110, 440 - h, x + 110, 440], 14, fill=COL[k], outline=Z.INK, width=8) if h > 20 else 0
        d.text((x, 474), n, font=f_(38, 'Bold'), fill=(96, 58, 36), anchor='mm'); h > 60 and d.text((x, 440 - h - 34), q, font=f_(56), fill=Z.INK, anchor='mm')
    return Z.shadowed(im)
def cartel(c, t):
    q = c['tipo']; u = (t - c['de']) / (c['a'] - c['de'])
    if q == 'texto': return Z.outlined(tuple(c['lineas']), c.get('cuerpo', 126), tuple(c.get('oro', [1])))
    if q == 'tarjeta': return Z.tarjeta(c['arriba'], c['valor'], c['abajo'], COL[c.get('color', 'teal')])
    return dict(lista=lista, cuenta=cuenta, barras=barras)[q](c, u)
