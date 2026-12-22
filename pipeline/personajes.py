"""Familia de Pepa: crea a Tito (hermano mayor) y Pepita (hermanita) a partir de los dibujos animables de Pepa.
Uso: python3 pipeline/personajes.py  → assets/anim/{tito,pepita}_{pose}_*.png y sus datos en assets/anim/assets.json"""
import json, math, os
import cv2, numpy as np
from PIL import Image, ImageDraw
A = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets/anim/')
INK = (38, 24, 18)
OJOS = {'saludo': (173, 250, 187), 'explicando': (234, 305, 167), 'senalando': (178, 255, 182), 'festejando': (246, 319, 170)}
K = 4   # se dibuja grande y se achica, para que los bordes salgan suaves

def hsv(a): return cv2.cvtColor(a[..., :3], cv2.COLOR_RGB2HSV).astype(np.float32)
def oro(a): h = hsv(a); return (h[..., 0] > 9) & (h[..., 0] < 33) & (h[..., 1] > 105) & (h[..., 2] > 70)

def tinte(a, mask, dh, ks, kv):
    h = hsv(a); h[..., 0] = np.where(mask, (h[..., 0] + dh) % 180, h[..., 0]); h[..., 1] = np.where(mask, np.clip(h[..., 1] * ks, 0, 255), h[..., 1]); h[..., 2] = np.where(mask, np.clip(h[..., 2] * kv, 0, 255), h[..., 2])
    b = a.copy(); b[..., :3] = cv2.cvtColor(h.astype(np.uint8), cv2.COLOR_HSV2RGB); return b

def pintar(a, mask, color):
    """Cambia crema por color, conservando sombras y trama."""
    m = cv2.GaussianBlur(mask.astype(np.float32), (0, 0), .7)[..., None]; k = a[..., :3].astype(np.float32) / np.array([250, 228, 180.])
    b = a.copy(); b[..., :3] = np.clip(a[..., :3] * (1 - m) + np.clip(k, 0, 1.08) * np.array(color) * m, 0, 255).astype(np.uint8); return b

def casco(a, xi, xd, y):
    h = hsv(a); c = ((h[..., 1] < 110) & (h[..., 2] > 150) & (a[..., 3] > 200)).astype(np.uint8); n, L, st, ce = cv2.connectedComponentsWithStats(c)
    r = np.zeros(c.shape, bool); cx = (xi + xd) / 2
    for i in range(1, n):
        if st[i, 4] > 25 and st[i, 1] + st[i, 3] < y - 40 and -155 < ce[i][0] - cx < 78 and ce[i][1] < y - 78: r |= L == i
    return cv2.dilate(r.astype(np.uint8), np.ones((3, 3))) > 0

def capa(sz, f):
    im = Image.new('RGBA', (sz[0] * K, sz[1] * K)); f(ImageDraw.Draw(im), im); return im.resize(sz, Image.LANCZOS)
S = lambda *p: [(x * K, y * K) for x, y in p]
def trazo(d, pts, w, c=INK):
    q = S(*pts); d.line(q, fill=c, width=int(w * K), joint='curve'); r = w * K / 2
    for x, y in (q[0], q[-1]): d.ellipse([x - r, y - r, x + r, y + r], fill=c)
def curva(a, b, c, n=16): return [((1 - t) ** 2 * a[0] + 2 * t * (1 - t) * b[0] + t * t * c[0], (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * b[1] + t * t * c[1]) for t in [i / n for i in range(n + 1)]]

def sin_pestanas(a, xi, xd, y, cejas=True):
    H, W = a.shape[:2]; yy, xx = np.mgrid[:H, :W]; osc = a[..., :3].max(2) < 125; m = np.zeros((H, W), bool)
    for x, s in ((xi, -1), (xd, 1)):
        fuera = ((xx - x) / 32) ** 2 + ((yy - y) / 53) ** 2 > 1
        m |= osc & fuera & ((xx - x) * s > 14) & ((xx - x) * s < 60) & (yy > y - 52) & (yy < y + 4)
        if cejas: m |= osc & fuera & (abs(xx - x) < 34) & (yy > y - 82) & (yy < y - 58)
    m &= ~casco_zona; m = cv2.dilate(m.astype(np.uint8), np.ones((5, 5)))
    b = a.copy(); b[..., :3] = cv2.inpaint(a[..., :3].copy(), m, 4, cv2.INPAINT_TELEA); return b

def piernas(a, dy):
    """Alarga las piernas: baja las botas y completa el tramo."""
    H, W = a.shape[:2]; h = hsv(a); t = (h[..., 0] > 78) & (h[..., 0] < 98) & (h[..., 1] > 90) & (a[..., 3] > 200); ys, xs = np.where(t); top = int(np.percentile(ys, .5)) - 34
    med = (xs.min() + xs.max()) / 2; cut = top
    osc = (a[..., :3].max(2) < 90) & (a[..., 3] > 200); fila = np.where(osc[cut])[0]; fila = fila[(fila > xs.min()) & (fila < xs.max())]
    for c in range(top, top - 26, -1):   # fila donde las dos piernas se ven limpias
        f = np.where(osc[c])[0]; f = f[(f > xs.min()) & (f < xs.max())]; g = np.split(f, np.where(np.diff(f) > 3)[0] + 1)
        if len([p for p in g if 16 < len(p) < 29]) == 2: cut, fila = c, f; break
    pies = np.zeros((H, W), bool); pies[cut:, max(0, xs.min() - 12):xs.max() + 13] = True
    if True:   # la mano que cuelga no es parte de la bota
        n, L, st, _ = cv2.connectedComponentsWithStats(((a[..., 3] > 60) & pies).astype(np.uint8)); keep = np.zeros((H, W), bool)
        for i in range(1, n):
            if (t & (L == i)).any(): keep |= L == i
        pies = keep
    o = np.zeros((H + dy, W, 4), np.uint8); r = a.copy(); r[pies] = 0; q = np.zeros((H, W), bool); q[cut:, max(0, xs.min() - 12):xs.max() + 13] = True; r[q & (cv2.dilate(pies.astype(np.uint8), np.ones((9, 9))) > 0) & (a[..., 3] < 200)] = 0; 
    q[:] = False; q[cut - 3:, max(0, xs.min() - 12):xs.max() + 13] = True; n, L, st, _ = cv2.connectedComponentsWithStats(((r[..., 3] > 0) & q).astype(np.uint8))
    for i in range(1, n):   # restos sueltos del borde de las botas
        if st[i, 4] < 160 or st[i, 3] < 4: r[(L == i) & ((r[..., 3] < 200) | (st[i, 4] < 60))] = 0
    o[:H] = r
    piezas = np.split(fila, np.where(np.diff(fila) > 3)[0] + 1); piezas = [p for p in piezas if 12 < len(p) < 40]
    im = Image.fromarray(o); im.alpha_composite(capa((W, H + dy), lambda d, _: [d.line(S((p.mean(), cut - 6), (p.mean(), cut + dy + 6)), fill=(56, 36, 28), width=int(22 * K)) for p in piezas]))
    b = np.zeros_like(o); b[dy:] = a * pies[..., None]; im.alpha_composite(Image.fromarray(b)); return np.array(im)

def parpado(im, xi, xd, y, color, cejas=None):
    def f(d, _):
        for x in (xi, xd): d.ellipse([(x - 32) * K, (y - 53) * K, (x + 32) * K, (y + 53) * K], fill=color, outline=INK, width=4 * K); trazo(d, curva((x - 26, y + 12), (x, y + 38), (x + 26, y + 12)), 6)
    r = im.copy(); r.alpha_composite(capa(im.size, f)); return r

def tito(a, xi, xd, y):
    global casco_zona
    casco_zona = casco(a, xi, xd, y); cuerpo = oro(a); a = sin_pestanas(a, xi, xd, y, False); a = pintar(a, casco_zona, (62, 122, 178))
    h = hsv(a); bota = (h[..., 0] > 76) & (h[..., 0] < 100) & (h[..., 1] > 70) & (np.mgrid[:a.shape[0], :a.shape[1]][0] > y + 170)
    h2 = hsv(a); a = tinte(a, oro(a), -8, .82, .90); h2[..., 0] = 12; h2[..., 1] = np.clip(h2[..., 1] * .95, 120, 190); h2[..., 2] *= .95; marr = cv2.cvtColor(h2.astype(np.uint8), cv2.COLOR_HSV2RGB); a[..., :3] = np.where(bota[..., None], marr, a[..., :3]); cx = (xi + xd) / 2
    cz = np.where(casco_zona); lx, ly = cz[1].mean() + 4, cz[0].min() + (np.ptp(cz[0])) * .50
    im = Image.fromarray(a)
    # pañuelo rojo, recortado al cuerpo
    by = y + 141; p1 = curva((cx - 125, by - 26), (cx - 4, by + 26), (cx + 120, by - 40)); p2 = curva((cx + 120, by - 12), (cx - 4, by + 56), (cx - 125, by + 2))
    pa = capa(im.size, lambda d, _: (d.polygon(S(*p1, *p2), fill=(196, 48, 40)), trazo(d, p1, 5), trazo(d, p2, 5), [d.ellipse([(x - 3.5) * K, (yy - 3.5) * K, (x + 3.5) * K, (yy + 3.5) * K], fill=(250, 232, 196)) for i, (x, yy) in enumerate([((u[0] + v[0]) / 2, (u[1] + v[1]) / 2) for u, v in zip(p1, p2[::-1])]) if i % 2]))
    m = cv2.morphologyEx(cuerpo.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((17, 17))); n, L, st, _ = cv2.connectedComponentsWithStats(m); m = (L == 1 + st[1:, 4].argmax()).astype(np.uint8)
    pa.putalpha(Image.fromarray((np.array(pa)[..., 3] * cv2.GaussianBlur(m.astype(np.float32), (0, 0), .8)).astype(np.uint8))); im.alpha_composite(pa)
    def f(d, _):
        kx, ky = cx - 6, by + 14
        for s in (-1, 1): d.polygon(S((kx, ky), (kx + s * 15 - 5, ky + 34), (kx + s * 27, ky + 26)), fill=(176, 40, 34)); trazo(d, [(kx, ky), (kx + s * 15 - 5, ky + 34), (kx + s * 27, ky + 26), (kx, ky)], 4)
        d.ellipse([(kx - 11) * K, (ky - 10) * K, (kx + 11) * K, (ky + 11) * K], fill=(210, 58, 46), outline=INK, width=4 * K)
        for x in (xi, xd): d.ellipse([(x - 33) * K, (y - 54) * K, (x + 33) * K, (y + 54) * K], outline=INK, width=int(4.5 * K))
        # cejas gruesas
        trazo(d, curva((xi - 30, y - 60), (xi - 6, y - 80), (xi + 20, y - 65)), 12); trazo(d, curva((xd - 20, y - 65), (xd + 6, y - 80), (xd + 30, y - 60)), 12)
        # linterna del casco
        d.ellipse([(lx - 23) * K, (ly - 21) * K, (lx + 23) * K, (ly + 25) * K], fill=(70, 62, 58), outline=INK, width=4 * K); d.ellipse([(lx - 15) * K, (ly - 13) * K, (lx + 15) * K, (ly + 17) * K], fill=(255, 224, 120), outline=INK, width=3 * K); d.ellipse([(lx - 9) * K, (ly - 7) * K, (lx - 1) * K, (ly + 1) * K], fill=(255, 250, 225))
    im.alpha_composite(capa(im.size, f)); return im, (222, 132, 66)

def pepita(a, xi, xd, y):
    global casco_zona
    casco_zona = casco(a, xi, xd, y); a = pintar(a, casco_zona, (246, 138, 158)); h = hsv(a)
    bota = (h[..., 0] > 76) & (h[..., 0] < 100) & (h[..., 1] > 70) & (np.mgrid[:a.shape[0], :a.shape[1]][0] > y + 150); a = tinte(a, oro(a), 1, .80, 1.06); a = tinte(a, bota, 50, .62, 1.12)
    im = Image.fromarray(a); cz = np.where(casco_zona); bx, by = cz[1].max() - 24, cz[0].min() + np.ptp(cz[0]) * .34
    mej = capa(im.size, lambda d, _: [d.ellipse([(x - 17) * K, (y + 38) * K, (x + 17) * K, (y + 60) * K], fill=(244, 120, 96, 165)) for x in (xi - 42, xd + 40)]); im.alpha_composite(mej)
    def f(d, _):
        for s in (-1, 1):
            q = curva((bx, by), (bx + s * 26, by - 44), (bx + s * 50, by - 24)) + curva((bx + s * 50, by - 24), (bx + s * 58, by + 2), (bx + s * 48, by + 24)) + curva((bx + s * 48, by + 24), (bx + s * 24, by + 30), (bx, by))
            d.polygon(S(*q), fill=(214, 44, 88)); trazo(d, q, 5)
            for ox, oy in ((25, -13), (40, 4), (24, 12)): d.ellipse([(bx + s * ox - 4) * K, (by + oy - 4) * K, (bx + s * ox + 4) * K, (by + oy + 4) * K], fill=(255, 236, 214))
        d.ellipse([(bx - 13) * K, (by - 14) * K, (bx + 13) * K, (by + 14) * K], fill=(236, 74, 112), outline=INK, width=5 * K)
        for x in (xi - 42, xd + 40):
            for ox, oy in ((-7, 47), (3, 44), (0, 53)): d.ellipse([(x + ox - 1.8) * K, (y + oy - 1.8) * K, (x + ox + 1.8) * K, (y + oy + 1.8) * K], fill=(160, 82, 40))
    im.alpha_composite(capa(im.size, f)); return im, (255, 206, 92)

ALTO = {'tito': 46, 'pepita': 0}; ESC = {'tito': (1.0, 1.07), 'pepita': (1.0, .94)}
if __name__ == '__main__':
    meta = json.load(open(A + 'assets.json'))
    for pose, (xi, xd, y) in OJOS.items():
        base = np.array(Image.open(f'{A}{pose}_open.png').convert('RGBA'))
        pad = 30; base = np.pad(base, ((pad, 0), (0, 0), (0, 0)))   # lugar para el moño
        for n, fn in (('tito', tito), ('pepita', pepita)):
            b = piernas(base, ALTO[n]) if ALTO[n] else base; im, col = fn(b.copy(), xi, xd, y + pad); bl = parpado(im, xi, xd, y + pad, col); sx, sy = ESC[n]
            z = lambda i: i.resize((round(i.width * sx), round(i.height * sy)), Image.LANCZOS); im, bl = z(im), z(bl); k = f'{n}_{pose}'
            im.save(f'{A}{k}_open.png'); bl.save(f'{A}{k}_blink.png'); v = {}
            for q, (mx, my) in meta[pose]['visemes'].items():
                m = np.array(Image.open(f'{A}{pose}_m{q}.png').convert('RGBA')); m = tinte(m, oro(m), -8 if n == 'tito' else 1, .82, .92); z(Image.fromarray(m)).save(f'{A}{k}_m{q}.png'); v[q] = [round(mx * sx), round((my + pad) * sy)]
            meta[k] = {'body_size': list(im.size), 'visemes': v}
    json.dump(meta, open(A + 'assets.json', 'w'), indent=1)
