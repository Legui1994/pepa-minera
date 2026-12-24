"""Pirquín, el perrito de Pepita: sprites en assets/anim/pirquin_*.png y sus fondos (cuarto_abierto, cuarto_cerrado, cuarto_cama, noche_cohetes)."""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; INK = (46, 30, 26); CR = (252, 236, 200); CA = (222, 150, 84); CA2 = (186, 112, 58); MA = (120, 70, 44); S = 3
q = lambda P: [(x * S, y * S) for x, y in P]
def bez(p, n=30): return [tuple(sum(c * z[k] for c, z in zip(((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3), p)) for k in (0, 1)) for t in np.linspace(0, 1, n)]
def pol(d, P, f, w=8): d.polygon(q(P), fill=f); w and d.line(q(list(P) + list(P[:2])), fill=INK, width=int(w * S), joint='curve')
def el(d, x, y, a, b, f, w=8): d.ellipse([(x - a) * S, (y - b) * S, (x + a) * S, (y + b) * S], fill=f, outline=INK if w else None, width=int(w * S))
def tr(d, P, w, c=INK):
    d.line(q(P), fill=c, width=int(w * S), joint='curve')
    for x, y in (P[0], P[-1]): el(d, x, y, w / 2, w / 2, c, 0)
def grano(L, sem=3, amp=16):
    a = np.asarray(L).astype(float); r = np.random.default_rng(sem).random((a.shape[0] // 2 + 1, a.shape[1] // 2 + 1)); r = np.asarray(Image.fromarray((r * 255).astype('uint8')).resize((a.shape[1], a.shape[0]))).astype(float) / 255 - .5; a[..., :3] = (a[..., :3] + r[..., None] * amp).clip(0, 255); return Image.fromarray(a.astype('uint8'))
def cabeza(d, x, y, cara):
    """x, y: centro de la cabeza."""
    mie = cara == 'asustado'; dor = cara == 'dormido'
    for s in (-1, 1):   # orejas
        if mie: P = bez([(x + s * 88, y - 92), (x + s * 175, y - 118), (x + s * 232, y - 40), (x + s * 205, y + 8)]) + bez([(x + s * 205, y + 8), (x + s * 170, y + 6), (x + s * 140, y - 20), (x + s * 108, y - 34)])
        else: P = bez([(x + s * 82, y - 104), (x + s * 175, y - 140), (x + s * 214, y + 10), (x + s * 178, y + 92)]) + bez([(x + s * 178, y + 92), (x + s * 142, y + 104), (x + s * 122, y + 30), (x + s * 112, y - 22)])
        pol(d, P, MA)
    pol(d, bez([(x, y - 134), (x + 100, y - 138), (x + 142, y - 50), (x + 138, y + 20)]) + bez([(x + 138, y + 20), (x + 136, y + 104), (x + 62, y + 134), (x, y + 134)]) + bez([(x, y + 134), (x - 62, y + 134), (x - 136, y + 104), (x - 138, y + 20)]) + bez([(x - 138, y + 20), (x - 142, y - 50), (x - 100, y - 138), (x, y - 134)]), CA)
    pol(d, bez([(x + 12, y - 40), (x + 14, y - 118), (x + 112, y - 128), (x + 124, y - 38)]) + bez([(x + 124, y - 38), (x + 128, y + 34), (x + 24, y + 46), (x + 12, y - 40)]), MA, 0)
    el(d, x, y + 72, 86, 60, CR, 0)
    for s in (-1, 1):
        ex, ey = x + s * 52, y - 28
        if dor: tr(d, bez([(ex - 30, ey), (ex - 16, ey + 24), (ex + 16, ey + 24), (ex + 30, ey)]), 8); continue
        el(d, ex, ey, 38 + 4 * mie, 52 + 4 * mie, (255, 248, 226), 6); a, b = (13, 17) if mie else (22, 34); px, py = ex - s * 4, ey + (4 if mie else 8); el(d, px, py, a, b, (30, 20, 18), 0)
        if mie: el(d, px + 5, py - 7, 5, 6, (255, 255, 255), 0)
        else: d.polygon(q([(px, py), (px + 30, py - 34), (px + 34, py - 6)]), fill=(255, 248, 226))
        if mie: tr(d, [(ex - s * 30, ey - 88), (ex + s * 22, ey - 70)], 9)
        else: tr(d, bez([(ex - 22, ey - 66), (ex - 8, ey - 80), (ex + 10, ey - 80), (ex + 24, ey - 66)]), 8)
    if cara == 'feliz':
        pol(d, bez([(x - 50, y + 70), (x - 40, y + 146), (x + 40, y + 146), (x + 50, y + 70)]), (110, 30, 34), 7); pol(d, bez([(x - 24, y + 104), (x - 28, y + 176), (x + 32, y + 176), (x + 26, y + 104)]), (240, 120, 122), 6); tr(d, [(x, y + 112), (x + 2, y + 142)], 4, (196, 70, 80))
    if mie: tr(d, [(x + dx, y + 100 + (7 if i % 2 else -7)) for i, dx in enumerate(range(-40, 41, 16))], 7)
    else:
        for s in (-1, 1): tr(d, bez([(x, y + 58), (x + s * 6, y + 84), (x + s * 44, y + 88), (x + s * 58, y + 64)]), 7)
    pol(d, bez([(x - 32, y + 30), (x - 26, y + 10), (x + 26, y + 10), (x + 32, y + 30)]) + bez([(x + 32, y + 30), (x + 22, y + 60), (x - 22, y + 60), (x - 32, y + 30)]), (36, 24, 22), 4); el(d, x - 10, y + 27, 9, 5, (150, 130, 124), 0)
    for i in range(3): el(d, x - 60 + i * 13, y + 66 + (i % 2) * 14, 3, 3, MA, 0); el(d, x + 60 - i * 13, y + 66 + (i % 2) * 14, 3, 3, MA, 0)
def collar(d, x, y):
    P = bez([(x - 92, y - 14), (x - 50, y + 26), (x + 50, y + 26), (x + 92, y - 14)]); pol(d, P + [(b[0], b[1] + 26) for b in P[::-1]], (206, 50, 46), 7); el(d, x, y + 56, 25, 25, (255, 200, 56), 7); el(d, x - 7, y + 49, 6, 6, (255, 240, 180), 0)
def lienzo(w, h): L = Image.new('RGBA', (w * S, h * S)); return L, ImageDraw.Draw(L)
def fin(L, w, h, n): grano(L.resize((w, h), Image.LANCZOS)).save(f'{R}assets/anim/pirquin_{n}.png')
def sentado(cara, cola, n):
    L, d = lienzo(560, 700); x = 270
    a = {'a': [(370, 600), (470, 600), (520, 520), (486, 440)], 'b': [(370, 600), (470, 610), (540, 570), (536, 480)], 'c': [(370, 610), (420, 660), (450, 660), (430, 640)]}[cola]; P = bez(a); tr(d, P, 44); tr(d, P, 28, CA); tr(d, P[-8:], 28, CR)
    for s in (-1, 1): el(d, x + s * 96, 598, 66, 62, CA); el(d, x + s * 112, 650, 58, 27, CR)   # patas de atras
    pol(d, bez([(x - 78, 330), (x - 130, 460), (x - 128, 640), (x - 50, 650)]) + bez([(x - 50, 650), (x - 20, 654), (x + 20, 654), (x + 50, 650)]) + bez([(x + 50, 650), (x + 128, 640), (x + 130, 460), (x + 78, 330)]), CA)
    pol(d, bez([(x - 40, 360), (x - 72, 450), (x - 66, 560), (x, 566)]) + bez([(x, 566), (x + 66, 560), (x + 72, 450), (x + 40, 360)]), CR, 0)
    for s in (-1, 1): P = [(x + s * 42, 480), (x + s * 42, 646)]; tr(d, P, 58); tr(d, P, 42, CA); el(d, x + s * 46, 656, 44, 25, CR); [tr(d, [(x + s * 46 + o, 656), (x + s * 46 + o, 672)], 4) for o in (-12, 12)]
    collar(d, x, 352); cabeza(d, x, 212, cara)
    if cara == 'asustado':
        for gx, gy, r in ((58, 90, 1), (30, 170, .7), (486, 100, .9)): pol(d, bez([(gx, gy - 34 * r), (gx + 34 * r, gy + 14 * r), (gx + 16 * r, gy + 30 * r), (gx, gy + 30 * r)], 14) + bez([(gx, gy + 30 * r), (gx - 16 * r, gy + 30 * r), (gx - 34 * r, gy + 14 * r), (gx, gy - 34 * r)], 14), (104, 178, 220), 5)
    fin(L, 560, 700, n)
def echado():
    L, d = lienzo(760, 440); P = bez([(640, 340), (740, 330), (730, 240), (670, 250)]); tr(d, P, 42); tr(d, P, 26, CA)
    pol(d, bez([(170, 390), (150, 130), (640, 90), (690, 390)]), CA); el(d, 590, 350, 84, 58, CA); el(d, 520, 394, 70, 26, CR); [el(d, 110 + i * 190, 396, 74, 27, CR) for i in (0, 1)]; cabeza(d, 212, 244, 'dormido'); fin(L, 760, 440, 'dormido')
def escondido():
    L, d = lienzo(560, 360); cabeza(d, 280, 170, 'asustado'); [(el(d, 280 + s * 92, 316, 58, 32, CR), [tr(d, [(280 + s * 92 + o, 318), (280 + s * 92 + o, 338)], 4) for o in (-15, 15)]) for s in (-1, 1)]; fin(L, 560, 360, 'escondido')
# ---------- fondos 1080x1920 ----------
W, H = 1080, 1920
def rr(d, x0, y0, x1, y1, r, f, w=8): d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], r * S, fill=f, outline=INK if w else None, width=int(w * S))
def luz(im, caja, c, b=70): G = Image.new('RGBA', im.size); ImageDraw.Draw(G).ellipse(caja, fill=c); im.alpha_composite(G.filter(ImageFilter.GaussianBlur(b)))
def cuarto(n, persiana=False, cama=False):
    global S; S0, S = S, 2; L, d = lienzo(W, H); rnd = random.Random(2)
    d.rectangle([0, 0, W * S, H * S], fill=(74, 122, 124) if persiana else (62, 92, 116))
    for x in range(-20, W, 90): d.rectangle([x * S, 0, (x + 42) * S, 1190 * S], fill=(82, 132, 132) if persiana else (68, 100, 124))
    d.rectangle([0, 1190 * S, W * S, H * S], fill=(168, 106, 64))
    for k, y in enumerate((1230, 1290, 1370, 1470, 1590, 1730, 1890)): d.line(q([(0, y), (W, y)]), fill=(128, 76, 46), width=5 * S); [d.line(q([(x, y), (x - 6, y + 60 + 20 * k)]), fill=(128, 76, 46), width=4 * S) for x in range(80 + 130 * (k % 2), W, 300)]
    rr(d, -20, 1150, W + 20, 1200, 4, (240, 222, 186), 7)
    x0, y0, x1, y1 = 330, 560, 750, 1010   # ventana
    rr(d, x0 - 26, y0 - 26, x1 + 26, y1 + 26, 14, (240, 222, 186)); rr(d, x0, y0, x1, y1, 6, (34, 40, 92))
    if persiana: [rr(d, x0 + 4, y, x1 - 4, y + 32, 5, (226, 196, 140), 4) for y in range(y0 + 4, y1 - 20, 36)]; d.line(q([(x1 - 30, y0), (x1 - 30, y1 - 80)]), fill=INK, width=4 * S)
    else:
        [el(d, rnd.uniform(x0 + 14, x1 - 14), rnd.uniform(y0 + 14, y1 - 80), 2.5, 2.5, (240, 236, 255), 0) for _ in range(40)]
        for cx, cy, r, c in ((450, 700, 84, (255, 180, 70)), (640, 800, 66, (240, 90, 110)), (610, 640, 44, (120, 220, 200))):
            for i in range(14): a = i * math.pi / 7; tr(d, [(cx + r * .3 * math.cos(a), cy + r * .3 * math.sin(a)), (cx + r * math.cos(a), cy + r * math.sin(a))], 6, c)
        d.line(q([((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)]), fill=(240, 222, 186), width=16 * S); d.line(q([(x0, 790), (x1, 790)]), fill=(240, 222, 186), width=16 * S)
    rr(d, x0 - 44, y1 + 20, x1 + 44, y1 + 56, 8, (240, 222, 186))
    for s, xa in ((-1, x0 - 30), (1, x1 + 30)):   # cortinas
        w = 40 if persiana else 0; P = bez([(xa - s * (70 + w), y0 - 40), (xa - s * (60 + w), 760), (xa + s * 10 - s * w, 900), (xa - s * (20 + w), 1090)]) + [(xa + s * 110, 1090)] + [(xa + s * 90, y0 - 40)]; pol(d, P, (204, 84, 66)); [d.line(q([(xa + s * o, y0 - 30), (xa + s * (o + 8), 1080)]), fill=(160, 56, 48), width=5 * S) for o in (0, 36, 66)]
    rr(d, x0 - 150, y0 - 62, x1 + 150, y0 - 36, 12, MA)
    rr(d, 890, 1010, 1100, 1040, 6, (150, 92, 56)); [rr(d, x, 1040, x + 24, 1260, 4, (120, 70, 44)) for x in (910, 1050)]   # mesita, radio y velador
    rr(d, 900, 910, 1030, 1010, 16, (206, 76, 62)); el(d, 940, 964, 28, 28, CR, 5); el(d, 940, 964, 10, 10, INK, 0); [d.line(q([(984, y), (1016, y)]), fill=INK, width=4 * S) for y in (944, 960, 976)]; d.line(q([(1010, 910), (1040, 850)]), fill=INK, width=5 * S)
    if cama:
        rr(d, 60, 770, 1020, 1240, 40, (150, 92, 56)); rr(d, 50, 1010, 1030, 1200, 50, (236, 226, 206)); pol(d, bez([(50, 1060), (330, 1000), (760, 1100), (1030, 1030)]) + [(1030, 1230)] + bez([(1030, 1230), (760, 1270), (330, 1210), (50, 1240)]), (62, 132, 140)); [el(d, 120 + i * 150, 1150 + 14 * math.sin(i * 2), 24, 24, (246, 200, 90), 5) for i in range(7)]; rr(d, 130, 930, 420, 1040, 50, (252, 246, 230)); rr(d, 660, 930, 950, 1040, 50, (252, 246, 230))
        rr(d, 80, 1236, 1000, 1440, 6, (44, 28, 30)); rr(d, 46, 1214, 1034, 1262, 14, (150, 92, 56)); [rr(d, x, 1240, x + 56, 1470, 10, (150, 92, 56)) for x in (50, 974)]
    else:
        el(d, 540, 1500, 640, 170, (196, 88, 70)); el(d, 540, 1500, 560, 138, (240, 206, 150), 6); el(d, 540, 1500, 480, 108, (196, 88, 70), 6)
        rr(d, 90, 1330, 290, 1400, 26, (92, 158, 186)); el(d, 190, 1334, 92, 20, (178, 222, 236), 6)   # agua
    im = L.convert('RGB').resize((W, H), Image.LANCZOS).convert('RGBA')
    if persiana: luz(im, [560, 420, 1400, 1300], (255, 214, 120, 90), 130)
    else: luz(im, [250, 480, 830, 1090], (150, 150, 255, 46), 90)
    V = Image.new('RGBA', im.size, (20, 12, 40, 0 if persiana else 46)); im.alpha_composite(V); grano(im, 5, 14).convert('RGB').save(f'{R}assets/backgrounds/{n}.png'); S = S0
def noche():
    im = Image.open(R + 'assets/backgrounds/runa_vereda.png').convert('RGB'); a = np.asarray(im).astype(float); g = a.mean(2, keepdims=True); a = (a * .55 + g * .45) * np.array([.42, .46, .86]) + np.array([10, 10, 34]); im = Image.fromarray(a.clip(0, 255).astype('uint8')).convert('RGBA'); d = ImageDraw.Draw(im); r = random.Random(8); w, h = im.size
    for _ in range(90): x, y, z = r.uniform(0, w), r.uniform(0, h * .24), r.uniform(1, 2.4); d.ellipse([x - z, y - z, x + z, y + z], fill=(250, 246, 255, 220))
    im.convert('RGB').save(R + 'assets/backgrounds/noche_cohetes.png')
if __name__ == '__main__':
    for c in 'ab': sentado('feliz', c, 'feliz_' + c)
    sentado('asustado', 'c', 'asustado'); echado(); escondido(); cuarto('cuarto_abierto'); cuarto('cuarto_cerrado', True); cuarto('cuarto_cama', True, True); noche()
