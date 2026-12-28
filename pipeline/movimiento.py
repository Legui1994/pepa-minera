"""Reglas de movimiento de los videos de Pepa (tiempos de .claude/skills/animation-principles y recursos de dibujito de los años 30).
Entrar: rápido y frena, con un rebote. Salir: arranca lento y se va. Nada aparece todo junto: caja, dato y etiqueta llegan con 2 cuadros de diferencia.
Cambio de fondo: iris (un círculo que se abre) detrás de los personajes. Cierre: el iris se cierra. No toca el dibujo de Pepa, Tito ni Pepita."""
import math
from functools import lru_cache
import cv2, numpy as np
from PIL import Image, ImageDraw
import short2d as Z
cl = Z.clamp; PASO = 1 / 12; IRIS = .46; FIN = .5; SALE = 1 / 6
def bezier(x1, y1, x2, y2):   # curva cubic-bezier, igual que en CSS
    s = np.linspace(0, 1, 201); X = 3 * (1 - s) ** 2 * s * x1 + 3 * (1 - s) * s * s * x2 + s ** 3; Y = 3 * (1 - s) ** 2 * s * y1 + 3 * (1 - s) * s * s * y2 + s ** 3; return lambda u: float(np.interp(cl(u), X, Y))
ENTRA, SALIDA, MUEVE, REBOTE = bezier(.16, 1, .3, 1), bezier(.7, 0, .84, 0), bezier(.65, 0, .35, 1), bezier(.34, 1.56, .64, 1)
def capa(im): b = im.getbbox(); return im.crop(b), (b[0] + b[2]) / 2 - im.width / 2, (b[1] + b[3]) / 2 - im.height / 2
@lru_cache(None)
def capas(k, v, sub, col):   # la misma tarjeta de siempre, en tres capas
    s = 118
    while Z.tw(v, Z.F(s)) > 840: s -= 4
    B = Z.F(48, 'Bold'); L = Z.wrap(sub, B, 820) if sub else []; w = int(max(620, Z.tw(v, Z.F(s)) + 110, *[Z.tw(l, B) + 110 for l in L])); h = 90 + s + 30 + 62 * len(L) + 40; n = lambda: Image.new('RGBA', (w, h + 40))
    a = n(); a.alpha_composite(Z.box(w, h), (0, 40)); d = ImageDraw.Draw(a); [d.text((w / 2, 102 + s + 34 + 62 * i), l, font=B, fill=(96, 58, 36), anchor='ma') for i, l in enumerate(L)]
    b = n(); ImageDraw.Draw(b).text((w / 2, 102), v, font=Z.F(s), fill=Z.INK, anchor='ma'); c = n(); d = ImageDraw.Draw(c); kw = Z.tw(k, Z.F(44)) + 56; d.rounded_rectangle([44, 4, 44 + kw, 78], 24, fill=col, outline=Z.INK, width=7); d.text((44 + kw / 2, 41), k, font=Z.F(44), fill=Z.CREAM, anchor='mm')
    return [capa(Z.shadowed(a)), capa(Z.shadowed(b, 0, .1, 0)), capa(Z.shadowed(c, 0, .1, 0))]
def pone(fr, c, t, x, y, esc=1., wv=0.):
    """Dibuja el cartel c centrado en (x, y) con su entrada y su salida."""
    u = t - c['de']; q = SALIDA((t - c['a'] + SALE) / SALE) if not c.get('queda') else 0.; esc *= 1 - .35 * q; y = y - 150 * q; al = 1 - q ** 2; sig = c.get('sigue')
    def ent(k, d=.33): return 1. if sig else REBOTE((u - k * PASO) / d) if u > k * PASO else 0.
    if c['tipo'] == 'texto':
        n = len(c['lineas']); lh = int(c.get('cuerpo', 126) * 1.08)
        for i, l in enumerate(c['lineas']): e = ent(i); Z.put(fr, Z.outlined((l,), c.get('cuerpo', 126), (0,) if i in c.get('oro', [1]) else ()), x + (1 - e) * (-90 if i % 2 else 90) * esc, y + (i - (n - 1) / 2) * lh * esc, esc * e, wv, al)
        return
    if c['tipo'] == 'tarjeta':
        L = capas(c['arriba'], c['valor'], c['abajo'], dict(teal=Z.TEAL, rojo=Z.RED, cobre=Z.COPPER)[c.get('color', 'teal')]); e = ent(0); y -= (1 - e) * 110; r = wv * .5; w = math.radians(r)
        for k, (im, dx, dy) in enumerate(L):
            z = e if k == 0 else min(ent(1.4), .5 + .5 * ent(1.4)) * min(e, 1) if k == 1 else (1 if sig else 0 if u < 2.4 * PASO else 1.55 - .55 * ENTRA((u - 2.4 * PASO) / .2)) * e; g = r - (4 * (1 - cl((u - 2.4 * PASO) / .3)) if k == 2 and not sig else 0); Z.put(fr, im, x + (dx * math.cos(w) + dy * math.sin(w)) * esc * e, y + (dy * math.cos(w) - dx * math.sin(w)) * esc * e, esc * z, g, al)
        return
    import carteles as K; g = K.cartel(c, t); e = ent(0); Z.put(fr, g, x, y - (1 - e) * 110, esc * e, wv * .3, al)
def iris(viejo, nuevo, u, cx, cy):   # abre 'nuevo' en un círculo con borde de tinta y filo crema
    h, w = nuevo.shape[:2]; r = math.hypot(max(cx, w - cx), max(cy, h - cy)) * MUEVE(u) * 1.04; m = np.zeros((h, w), np.float32); cv2.circle(m, (int(cx), int(cy)), int(r + 26), .5, -1, cv2.LINE_AA); k = m[..., None] * 2; f = viejo * (1 - k) + np.array(Z.INK, np.float32) * k
    for q, src in ((12, np.array(Z.CREAM, np.float32)), (0, nuevo)): m = np.zeros((h, w), np.float32); r > 2 and cv2.circle(m, (int(cx), int(cy)), int(r + q), 1., -1, cv2.LINE_AA); m = m[..., None]; f = f * (1 - m) + src * m
    return f
def cierre(a, t, dur, cx, cy):   # iris final: se cierra sobre los personajes
    u = (t - dur + FIN) / FIN
    if u <= 0: return a
    h, w = a.shape[:2]; r = math.hypot(max(cx, w - cx), max(cy, h - cy)) * (1 - MUEVE(u * 1.03)); m = np.zeros((h, w), np.float32); r > 3 and cv2.circle(m, (int(cx), int(cy)), int(r), 1., -1, cv2.LINE_AA); m = m[..., None]; return (a * m + np.array(Z.INK, np.float32) * (1 - m)).astype(np.uint8)
def golpe(a, t, caidas):   # el piso acusa el peso: 3 o 4 cuadros de sacudón al caer
    d = sum(11 * math.exp(-13 * q) * math.cos(38 * q) for c in caidas if 0 <= (q := t - c) < .35)
    return a if abs(d) < .6 else cv2.warpAffine(a, np.float32([[1, 0, 0], [0, 1, d]]), (a.shape[1], a.shape[0]), borderMode=cv2.BORDER_REFLECT)
def compas(t, f=0.): return math.cos(2 * math.pi * t + f)   # respiración: un vaivén cada dos pulsos de la música (120 por minuto)
