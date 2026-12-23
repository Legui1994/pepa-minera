"""Fondo pintado: montaje_estructura (galpón en obra, grúa y soldadura)."""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/assets/backgrounds/'; INK = (46, 30, 26); CR = (250, 238, 210); S = 2; W, H = 1080, 1350
def base(n):
    im = Image.open(B + n + '.png').convert('RGB'); k = max(W / im.width, H / im.height); im = im.resize((round(im.width * k) + 1, round(im.height * k) + 1), Image.LANCZOS); x = (im.width - W) // 2; return im.crop((x, 0, x + W, H)).convert('RGBA')
def capa(): L = Image.new('RGBA', (W * S, H * S)); return L, ImageDraw.Draw(L)
q = lambda P: [(x * S, y * S) for x, y in P]
def pol(d, P, f, w=5): d.polygon(q(P), fill=f); w and d.line(q(list(P) + [P[0], P[1]]), fill=INK, width=w * S, joint='curve')
def rr(d, x0, y0, x1, y1, r, f, w=6): d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], r * S, fill=f, outline=INK if w else None, width=w * S)
def el(d, x, y, a, b, f, w=5): d.ellipse([(x - a) * S, (y - b) * S, (x + a) * S, (y + b) * S], fill=f, outline=INK if w else None, width=w * S)
def pegar(im, L, sombra=None):
    if sombra: Z = Image.new('RGBA', im.size); ImageDraw.Draw(Z).ellipse(sombra, fill=(30, 18, 14, 150)); im.alpha_composite(Z.filter(ImageFilter.GaussianBlur(12)))
    L = L.resize((W, H), Image.LANCZOS); a = np.asarray(L).astype(float); r = np.random.default_rng(1).random((H // 2, W // 2)); r = np.asarray(Image.fromarray((r * 255).astype('uint8')).resize((W, H))).astype(float) / 255 - .5; a[..., :3] = (a[..., :3] + r[..., None] * 22).clip(0, 255); im.alpha_composite(Image.fromarray(a.astype('uint8')))
def bez(p, n=50): return [tuple(sum(c * z[k] for c, z in zip(((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3), p)) for k in (0, 1)) for t in np.linspace(0, 1, n)]
def curva(d, P, f, w): d.line(q(P), fill=INK, width=(w + 9) * S, joint='curve'); d.line(q(P), fill=f, width=w * S, joint='curve')
def salvar(im, n): im.convert('RGB').save(B + n + '.png')
im = base('vicuna_tarde'); L, d = capa(); AZ, AZ2 = (62, 116, 128), (40, 82, 94); AM = (232, 168, 52)
def viga(a, b, g=20, c=AZ):
    (x0, y0), (x1, y1) = a, b; n = math.hypot(x1 - x0, y1 - y0); u, v = -(y1 - y0) / n * g / 2, (x1 - x0) / n * g / 2
    pol(d, [(x0 + u, y0 + v), (x1 + u, y1 + v), (x1 - u, y1 - v), (x0 - u, y0 - v)], c, 4); d.line(q([(x0 + u * .3, y0 + v * .3), (x1 + u * .3, y1 + v * .3)]), fill=INK + (90,), width=2 * S)
# plataforma de hormigon
pol(d, [(-20, 1120), (560, 1120), (660, 1190), (-20, 1190)], (190, 178, 160)); pol(d, [(-20, 1190), (660, 1190), (660, 1215), (-20, 1215)], (150, 138, 122))
# grua detras
viga((600, 1120), (600, 560), 26, AM)
for k in range(11): y = 1110 - k * 50; d.line(q([(588, y), (612, y - 50)]), fill=INK, width=3 * S)
viga((330, 590), (800, 590), 20, AM); rr(d, 580, 560, 624, 612, 6, (250, 238, 210)); rr(d, 740, 592, 800, 634, 4, (150, 138, 122)); d.line(q([(600, 520), (340, 584)]), fill=INK, width=4 * S); d.line(q([(600, 520), (790, 584)]), fill=INK, width=4 * S); viga((600, 562), (600, 516), 14, AM)
d.line(q([(380, 600), (380, 690)]), fill=INK, width=4 * S); d.line(q([(380, 690), (310, 730)]), fill=INK, width=3 * S); d.line(q([(380, 690), (450, 730)]), fill=INK, width=3 * S); viga((290, 736), (470, 736), 22, (204, 112, 60))
# porticos
for dx, dy, c in ((90, -34, AZ2), (0, 0, AZ)):
    for x in (50, 270, 490): viga((x + dx, 1130 + dy), (x + dx, 830 + dy), 24, c)
    viga((36 + dx, 830 + dy), (504 + dx, 830 + dy), 24, c); viga((36 + dx, 975 + dy), (504 + dx, 975 + dy), 18, c)
for x in (50, 270, 490): viga((x, 830), (x + 90, 796), 16, AZ2)
viga((58, 966), (262, 842), 12, (204, 112, 60)); viga((262, 966), (58, 842), 12, (204, 112, 60))
pegar(im, L)
# chispas de soldadura
G = Image.new('RGBA', im.size); ImageDraw.Draw(G).ellipse([390, 875, 590, 1075], fill=(255, 220, 130, 210)); im.alpha_composite(G.filter(ImageFilter.GaussianBlur(34))); L, d = capa(); R = random.Random(4)
for i in range(46):
    a = R.uniform(.1, 3.0); r = R.uniform(40, 150); x, y = 490 + r * math.cos(a), 975 + r * math.sin(a) * .95; d.line(q([(490 + r * .55 * math.cos(a), 975 + r * .5 * math.sin(a)), (x, y)]), fill=R.choice([(255, 214, 90), (255, 160, 50), (255, 244, 200)]), width=R.choice([3, 4, 6]) * S)
st = [(490 + (40 if i % 2 == 0 else 15) * math.cos(i * math.pi / 8), 975 + (40 if i % 2 == 0 else 15) * math.sin(i * math.pi / 8)) for i in range(16)]; d.polygon(q(st), fill=(255, 250, 226)); pegar(im, L); salvar(im, 'montaje_estructura')
