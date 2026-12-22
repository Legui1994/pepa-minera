"""Pinta assets/backgrounds/sanjuan_2035.png: una San Juan imaginada (ilustración, no un proyecto real)."""
import math, random, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/assets/backgrounds/'; INK = (48, 30, 24); S = 2; W, H = 1080, 1440
b = Image.open(R + 'vicuna_amanecer.png').convert('RGB').resize((W, H), Image.LANCZOS); a = np.asarray(b).astype(float); a = a * [1.03, 1.0, .97] + [6, 4, 0]; b = Image.fromarray(a.clip(0, 255).astype('uint8')).resize((W * S, H * S)).convert('RGBA')
rnd = random.Random(4); L = Image.new('RGBA', b.size); d = ImageDraw.Draw(L)
s = lambda *p: [(x * S, y * S) for x, y in p]
def pol(p, f, o=INK, w=4):
    d.polygon(s(*p), fill=f)
    if o: q = s(*p); d.line(q + q[:2], fill=o, width=w * S, joint='curve')
# molinos en los cerros
for x, y, k, r in [(120, 590, 1, 10), (225, 560, .8, 50), (905, 570, .9, 80), (1000, 600, 1.05, 25)]:
    pol([(x - 5 * k, y), (x + 5 * k, y), (x + 2.5 * k, y - 170 * k), (x - 2.5 * k, y - 170 * k)], (244, 236, 218), w=3); cx, cy = x, y - 172 * k
    for j in range(3):
        t = math.radians(r + 120 * j); u = (math.cos(t), math.sin(t)); n = (-u[1], u[0]); l = 78 * k; pol([(cx, cy), (cx + u[0] * l * .3 + n[0] * 8 * k, cy + u[1] * l * .3 + n[1] * 8 * k), (cx + u[0] * l, cy + u[1] * l)], (250, 244, 230), w=2)
    d.ellipse([(cx - 7 * k) * S, (cy - 7 * k) * S, (cx + 7 * k) * S, (cy + 7 * k) * S], fill=(210, 120, 60), outline=INK, width=2 * S)
d.rectangle([0, 760 * S, W * S, H * S], fill=(196, 178, 142))
PAL = [((240, 222, 186), (208, 182, 142)), ((206, 122, 78), (168, 92, 60)), ((112, 160, 162), (78, 124, 130)), ((232, 190, 112), (196, 150, 78)), ((226, 206, 178), (190, 164, 136)), ((150, 176, 168), (112, 142, 138))]
def edif(x, w, h, y, c, solar=False, verde=False, side=22):
    f, o = PAL[c]; pol([(x + w, y - h), (x + w + side, y - h - 14), (x + w + side, y - 10), (x + w, y)], o); pol([(x, y), (x, y - h), (x + w, y - h), (x + w, y)], f); pol([(x, y - h), (x + side, y - h - 14), (x + w + side, y - h - 14), (x + w, y - h)], tuple(min(255, v + 14) for v in f))
    n = max(2, int(w // 30)); m = max(2, int(h // 40)); gx, gy = w / n, (h - 22) / m
    for i in range(n):
        for j in range(m):
            q = (x + i * gx + gx * .22, y - h + 14 + j * gy + gy * .12); col = (255, 224, 140) if rnd.random() < .33 else (92, 132, 146); d.rectangle([q[0] * S, q[1] * S, (q[0] + gx * .56) * S, (q[1] + gy * .58) * S], fill=col, outline=INK, width=int(1.6 * S))
    if solar:
        for i in range(int(w // 38)): px = x + 8 + i * 38; pol([(px, y - h - 6), (px + 12, y - h - 30), (px + 42, y - h - 30), (px + 30, y - h - 6)], (44, 74, 128), w=2); d.line(s((px + 6, y - h - 18), (px + 36, y - h - 18)), fill=(150, 180, 220), width=S)
    if verde:
        for i in range(int(w // 14)): r = rnd.uniform(9, 15); px = x + 8 + i * 14; d.ellipse([(px - r) * S, (y - h - 8 - r) * S, (px + r) * S, (y - h - 8 + r) * S], fill=(96, 138, 66), outline=INK, width=2 * S)
def arbol(x, y, k):
    pol([(x - 5 * k, y), (x + 5 * k, y), (x + 3 * k, y - 60 * k), (x - 3 * k, y - 60 * k)], (112, 74, 46), w=3); P = [(-26, -72, 26), (24, -74, 27), (0, -102, 32), (-12, -80, 26), (14, -86, 28)]
    for ox, oy, r in P: d.ellipse([(x + (ox - r - 3) * k) * S, (y + (oy - r - 3) * k) * S, (x + (ox + r + 3) * k) * S, (y + (oy + r + 3) * k) * S], fill=INK)
    for ox, oy, r in P: d.ellipse([(x + (ox - r) * k) * S, (y + (oy - r) * k) * S, (x + (ox + r) * k) * S, (y + (oy + r) * k) * S], fill=(82, 124, 58))
    for ox, oy, r in P: d.ellipse([(x + (ox - r * .8) * k) * S, (y + (oy - r * .85) * k) * S, (x + (ox + r * .3) * k) * S, (y + (oy + r * .2) * k) * S], fill=(120, 160, 74))
# ciudad: fila de atrás y de adelante
for x, w, h, c, so, ve in [(-30, 105, 190, 4, 0, 1), (90, 80, 260, 2, 0, 0), (190, 100, 170, 1, 1, 0), (310, 74, 230, 0, 0, 1), (640, 78, 240, 5, 0, 1), (735, 105, 180, 3, 1, 0), (860, 84, 280, 2, 0, 0), (965, 120, 200, 4, 0, 1)]: edif(x, w, h, 815, c, so, ve)
for x, w, h, c, so, ve in [(-20, 150, 120, 1, 1, 0), (150, 130, 100, 3, 0, 1), (300, 110, 130, 5, 1, 0), (640, 120, 118, 0, 1, 0), (785, 125, 100, 1, 0, 1), (930, 170, 130, 2, 1, 0)]: edif(x, w, h, 885, c, so, ve)
# avenida en perspectiva, veredas, ciclovía
v = (530, 800); pol([(-10, 885), (410, 885), (v[0] - 24, 822), (v[0] + 24, 822), (650, 885), (1090, 885), (1090, 1450), (-10, 1450)], (216, 198, 160)); pol([(v[0] - 16, 822), (v[0] + 16, 822), (930, 1450), (130, 1450)], (104, 98, 104))
pol([(v[0] - 18, 822), (v[0] - 22, 822), (-40, 1450), (70, 1450)], (70, 146, 140), w=3)
for i in range(9): t0, t1 = (i / 9) ** 2, ((i + .5) / 9) ** 2; y0, y1 = 822 + 628 * t0, 822 + 628 * t1; pol([(v[0] - 1 - 6 * t0, y0), (v[0] + 1 + 6 * t0, y0), (v[0] + 1 + 6 * t1, y1), (v[0] - 1 - 6 * t1, y1)], (250, 226, 150), None)
for t in (.02, .07, .15, .27, .43): y = 830 + 600 * t; k = .35 + t * 2.3; arbol(v[0] - 60 - 640 * t - 20, y, k); arbol(v[0] + 60 + 640 * t + 20, y, k)
# tranvía eléctrico
x0, x1, y0, y1 = 590, 712, 868, 1010; pol([(x0, y0 + 14), (x0 - 26, y0 - 6), (x0 - 26, y1 - 40), (x0, y1)], (30, 104, 108)); d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], 24 * S, fill=(38, 142, 142), outline=INK, width=4 * S); d.rounded_rectangle([(x0 + 12) * S, (y0 + 34) * S, (x1 - 12) * S, (y0 + 88) * S], 12 * S, fill=(170, 212, 214), outline=INK, width=3 * S); d.rectangle([(x0 + 3) * S, (y1 - 46) * S, (x1 - 3) * S, (y1 - 36) * S], fill=(255, 196, 64))
for x in (x0 + 24, x1 - 24): d.ellipse([(x - 9) * S, (y1 - 30) * S, (x + 9) * S, (y1 - 12) * S], fill=(255, 240, 180), outline=INK, width=2 * S)
sh = Image.new('RGBA', b.size); ImageDraw.Draw(sh).ellipse([(x0 - 40) * S, (y1 - 14) * S, (x1 + 14) * S, (y1 + 22) * S], fill=(30, 22, 30, 130)); b.alpha_composite(Image.new('RGBA', b.size)); b.alpha_composite(L)
o = b.convert('RGB').resize((W, H), Image.LANCZOS); r = np.random.default_rng(3); x = np.asarray(o).astype(float); n = np.asarray(Image.fromarray((r.random((H // 3, W // 3)) * 255).astype('uint8')).resize((W, H), 3)).astype(float) / 255 - .5; g = np.linspace(8, -10, H)[:, None, None]
Image.fromarray((x + ((n * 1.4 + (r.random((H, W)) - .5) * .7) * 13)[..., None] + g).clip(0, 255).astype('uint8')).save(R + 'sanjuan_2035.png')
