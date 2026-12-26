"""Tito y Pepita con el mismo esqueleto que Pepa (pepa_original.py): mismos dibujos de siempre, en todos los ángulos.
  python3 pipeline/familia.py ficha salida.jpg     hoja de giros y gestos de los tres
En código: familia.usar('tito'); O.cuadro(t)  -> cuadro del personaje elegido"""
import math, os, sys
from functools import lru_cache
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv2, numpy as np
import pepa_original as O, pepa_giro as Gi, personajes as Pj
K, V = O.K, O.V; H, W = 800, 760; INK = Pj.INK; QUIEN = ['pepa']; _pz, _cara, _cu = O.piezas, O.cara, Gi.cuerpo; XI, XD, Y = 174, 250, 187; CX = 212
hsv = lambda c: cv2.cvtColor(c.clip(0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32); rgb = lambda h: cv2.cvtColor(h.clip(0, 255).astype(np.uint8), cv2.COLOR_HSV2RGB).astype(np.float32)
def tinte(c, m, dh, ks, kv, h0=None):
    h = hsv(c); h[..., 0] = (h[..., 0] + dh) % 180 if h0 is None else h0; h[..., 1] *= ks; h[..., 2] *= kv; k = cv2.GaussianBlur(m.astype(np.float32), (0, 0), .8)[..., None]; return c * (1 - k) + rgb(h) * k
def oro(c): h = hsv(c); return (h[..., 0] > 9) & (h[..., 0] < 33) & (h[..., 1] > 105) & (h[..., 2] > 60)
@lru_cache(None)
def piezas(q):
    P = dict(_pz())
    if q == 'pepa': return P
    for l in 'id':   # botas
        s = P['bota_' + l]; a = s[0].copy(); al = np.maximum(a[..., 3:], 1); c = a[..., :3] * 255 / al; h = hsv(c); m = (h[..., 0] > 70) & (h[..., 0] < 104) & (h[..., 1] > 60)
        c = tinte(c, m, 0, .78, .80, 12) if q == 'tito' else tinte(c, m, 50, .62, 1.12); a[..., :3] = c.clip(0, 255) * al / 255; P['bota_' + l] = (a,) + s[1:]
    if q == 'tito':   # sin pestañas y con cejas gruesas
        yy, xx = np.mgrid[:P['base'].shape[0], :P['base'].shape[1]] / K
        for n in ('base', 'sin'):
            a = P[n].copy(); osc = a[..., :3].max(2) < 150; m = np.zeros(osc.shape, bool)
            for x, s in ((175, -1), (249, 1)): m |= osc & (((xx - x) / 34.5) ** 2 + ((yy - 189) / 54.5) ** 2 > 1) & ((xx - x) * s > 14) & ((xx - x) * s < 62) & (yy > 134) & (yy < 194)
            m = cv2.dilate(m.astype(np.uint8), np.ones((9, 9))); fu = np.ones(osc.shape, bool)
            for x in (175, 249): fu &= ((xx - x) / 34.5) ** 2 + ((yy - 189) / 54.5) ** 2 > 1
            O.piel(a, (m * fu.astype(np.uint8) * 255))
            if n == 'base':
                for x in (175, 249): b_ = a.copy(); cv2.ellipse(b_, (x * K, 189 * K), (int(32.5 * K), int(52.5 * K)), 0, 0, 360, (*O.INK, 255), int(6 * K), cv2.LINE_AA); a[:] = b_
            P[n] = a
        for i, (x, s) in enumerate(((175, -1), (249, 1))):
            m = np.zeros(osc.shape, np.uint8); q_ = np.array(Pj.curva((x + s * 30, 129), (x + s * 6, 109), (x - s * 20, 124))); cv2.polylines(m, [np.int32(q_ * K * 16)], False, 255, 11 * K, cv2.LINE_AA, 4); P['ceja%d' % i] = m.astype(np.float32)
    return P
def capa(f): return np.array(Pj.capa((W // K, H // K), f).resize((W, H), 1)).astype(np.float32)
def pega(a, s, m=None):   # s sin premultiplicar
    k = s[..., 3:] / 255. * (1 if m is None else m[..., None]); a[..., :3] = a[..., :3] * (1 - k) + s[..., :3] * k; a[..., 3:] = np.maximum(a[..., 3:], k * 255)
S = Pj.S; Kp = Pj.K
@lru_cache(64)
def moño(bx, by, e):
    def f(d, _):
        for s in (-1, 1):
            z = lambda *p: tuple((bx + s * x * e, by + y) for x, y in p); q = Pj.curva(*z((0, 0), (26, -44), (50, -24))) + Pj.curva(*z((50, -24), (58, 2), (48, 24))) + Pj.curva(*z((48, 24), (24, 30), (0, 0))); d.polygon(S(*q), fill=(214, 44, 88)); Pj.trazo(d, q, 5)
            for ox, oy in ((25, -13), (40, 4), (24, 12)): d.ellipse([(bx + s * ox * e - 4 * e) * Kp, (by + oy - 4) * Kp, (bx + s * ox * e + 4 * e) * Kp, (by + oy + 4) * Kp], fill=(255, 236, 214))
        d.ellipse([(bx - 13 * e) * Kp, (by - 14) * Kp, (bx + 13 * e) * Kp, (by + 14) * Kp], fill=(236, 74, 112), outline=INK, width=5 * Kp)
    return capa(f)
@lru_cache(64)
def cachetes(C):
    def f(d, im):
        for x, y, e in C:
            d.ellipse([(x - 17 * e) * Kp, (y - 11) * Kp, (x + 17 * e) * Kp, (y + 11) * Kp], fill=(244, 120, 96, 165))
            for ox, oy in ((-7, -2), (3, -5), (0, 4)): d.ellipse([(x + ox * e - 1.8) * Kp, (y + oy - 1.8) * Kp, (x + ox * e + 1.8) * Kp, (y + oy + 1.8) * Kp], fill=(160, 82, 40))
    return capa(f)
@lru_cache(64)
def linterna(x, y, e):
    def f(d, _):
        o = lambda a, b, c, g, **k: d.ellipse([(x + a * e) * Kp, (y + b) * Kp, (x + c * e) * Kp, (y + g) * Kp], **k); o(-23, -21, 23, 25, fill=(70, 62, 58), outline=INK, width=4 * Kp); o(-15, -13, 15, 17, fill=(255, 224, 120), outline=INK, width=3 * Kp); o(-9, -7, -1, 1, fill=(255, 250, 225))
    return capa(f)
@lru_cache(64)
def pañuelo(x0, x1, by, kx, e):
    cx = (x0 + x1) / 2; p1 = Pj.curva((x0, by - 26), (cx, by + 26), (x1, by - 40)); p2 = Pj.curva((x1, by - 12), (cx, by + 56), (x0, by + 2)); i = min(range(len(p1)), key=lambda j: abs(p1[j][0] - kx)); ky = p1[i][1] + 14
    def f(d, _):
        d.polygon(S(*p1, *p2), fill=(196, 48, 40)); Pj.trazo(d, p1, 5); Pj.trazo(d, p2, 5)
        for j, (u, v) in enumerate(zip(p1, p2[::-1])):
            if j % 2: x, y = (u[0] + v[0]) / 2, (u[1] + v[1]) / 2; d.ellipse([(x - 3.5) * Kp, (y - 3.5) * Kp, (x + 3.5) * Kp, (y + 3.5) * Kp], fill=(250, 232, 196))
    def g(d, _):
        for s in (-1, 1): q = [(kx, ky), (kx + (s * 15 - 5) * e, ky + 34), (kx + s * 27 * e, ky + 26), (kx, ky)]; d.polygon(S(*q[:3]), fill=(176, 40, 34)); Pj.trazo(d, q, 4)
        d.ellipse([(kx - 11 * e) * Kp, (ky - 10) * Kp, (kx + 11 * e) * Kp, (ky + 11) * Kp], fill=(210, 58, 46), outline=INK, width=4 * Kp)
    return capa(f), capa(g)
def viste(a, u):
    """Colores y accesorios del personaje sobre la roca ya girada (u=0 perfil, .5 tres cuartos, 1 frente)."""
    q = QUIEN[0]
    if q == 'pepa': return a
    al = np.maximum(a[..., 3:], 1); c = (a[..., :3] * 255 / al).clip(0, 255); lado = min(1., 2 - 2 * u); en = lambda *T: float(np.interp(u, [0, .5, 1], T)); yy = np.mgrid[:a.shape[0], :a.shape[1]][0] / K
    h = hsv(c); cas = ((h[..., 1] < 118) & (h[..., 2] > 120) & (yy < 126 + 17 * lado) & (a[..., 3] > 60)).astype(np.uint8)
    n, L, st, _ = cv2.connectedComponentsWithStats(cas); r = np.zeros_like(cas)
    for i in range(1, n):
        if st[i, 4] > 60 and st[i, 0] < 280 * K and st[i, 1] < (100 + 10 * lado) * K and st[i, 0] + st[i, 2] < 330 * K and st[i, 1] + st[i, 3] < (124.5 + 17 * lado) * K: r |= (L == i).astype(np.uint8)
    r = cv2.dilate(r, np.ones((5, 5), np.uint8)); o = oro(c) & (r == 0); m = cv2.GaussianBlur(r.astype(np.float32), (0, 0), 1.)[..., None]; col = V(62, 122, 178) if q == 'tito' else V(246, 138, 158)
    c = c * (1 - m) + (np.clip(c / V(250, 228, 180), 0, 1.08) * col) * m; c = tinte(c, o, -8, .82, .90) if q == 'tito' else tinte(c, o, 1, .80, 1.06); b = np.dstack([c, a[..., 3]]).astype(np.float32); R = lambda v: round(v * 2) / 2; dy = 16 * lado
    if q == 'tito':
        den = cv2.erode((a[..., 3] > 128).astype(np.uint8), np.ones((9, 9), np.uint8)).astype(np.float32); den = cv2.GaussianBlur(den, (0, 0), 1.); p, g = pañuelo(R(en(88, 90, 86)), R(en(312, 318, 332)), R(en(332, 332, 329) + dy), R(en(276, 262, 206)), R(en(.6, .85, 1) * 2) / 2); pega(b, p, den); pega(b, g); pega(b, linterna(R(en(262, 246, 199)), R(en(54, 54, 58) + dy), round(en(.45, .75, 1), 2)))
    else:
        C = tuple((R(x), R(y), round(e, 2)) for x, y, e in ((en(236, 226, 132), en(250, 250, 236) + dy, en(.8, .85, 1)), (en(330, 322, 290), en(250, 250, 236) + dy, en(0, .3, 1))) if e > .45); den = (a[..., 3] > 200).astype(np.float32); pega(b, cachetes(C), den); pega(b, moño(R(en(196, 236, 262)), R(en(34, 32, 42) + dy), round(en(.86, .92, 1), 2)))
    b[..., :3] *= b[..., 3:] / 255; return b
def _cara2(e, vis, cruda=False): return _cara(e, vis) if cruda else viste(_cara(e, vis), 1.)
def usar(q):
    QUIEN[0] = q; O.piezas = lambda: piezas(q); O.PIERNA = .46 if q == 'tito' else 0.; Gi.CEJ_G = (10, 11) if q == 'tito' else (2.6, 5.6)
def _cuerpo2(cara, u, abre=0., ceja=0.): return viste(_cu(cara, u, abre, ceja), u)
O.cara = _cara2; Gi.cuerpo = _cuerpo2
def lado_(t, e):
    A = O.A; u = .5 * A.sm(1.28, 1.68, t) + .5 * A.sm(A.LLEGA - .16, A.LLEGA + .22, t); ab = A.sm(1.46, 1.72, t) * (1 - A.sm(A.LLEGA - .14, A.LLEGA + .1, t)); return Gi.cuerpo(_cara({**e, 'cej': 0}, 'X'), u, ab, e['cej'])
O.lado_ = lado_
def foto(a):
    q, t = a; usar(q); return O.cuadro(t)
if __name__ == '__main__':
    from PIL import Image; from multiprocessing import Pool
    cv2.setNumThreads(1); T = [.75, 1.15, 1.75, 2.35, 3.2, 5.6, 8.3, 13.8]
    with Pool(4) as p: F = p.map(foto, [(q, t) for q in ('pepa', 'tito', 'pepita') for t in T], 1)
    w = 330; o = Image.new('RGB', (w * len(T), 3 * w), (222, 184, 128))
    for i, f in enumerate(F): f = Image.fromarray(f).resize((w, w * O.CH // O.CW), 1); o.paste(f, (i % len(T) * w, i // len(T) * w), f)
    o.save(sys.argv[2], quality=93)
