"""Pinta sobre_nubes.png (mina por encima de las nubes), campamento_noche.png y mina_noche.png en assets/backgrounds."""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/assets/backgrounds/'; INK = (46, 30, 26); S = 2; W, H = 1080, 1440
s = lambda p: [(x * S, y * S) for x, y in p]
def grano(im, n, seed=2):
    r = np.random.default_rng(seed); g = np.asarray(Image.fromarray((r.random((H // 3, W // 3)) * 255).astype('uint8')).resize((W, H), 3)).astype(float) / 255 - .5
    im = im.convert('RGB').resize((W, H), Image.LANCZOS); Image.fromarray((np.asarray(im).astype(float) + ((g * 1.4 + (r.random((H, W)) - .5) * .7) * 12)[..., None]).clip(0, 255).astype('uint8')).save(R + n)
def cielo(c0, c1, c2):
    t = np.linspace(0, 1, H * S)[:, None]; a = np.where(t < .45, np.array(c0) + (np.array(c1) - c0) * t / .45, np.array(c1) + (np.array(c2) - c1) * (t - .45) / .55); return Image.fromarray(np.repeat(a[:, None], W * S, 1).clip(0, 255).astype('uint8')).convert('RGBA')
def pol(d, p, f, w=4): d.polygon(s(p), fill=f); d.line(s(list(p) + [p[0]]), fill=INK, width=w * S, joint='curve') if w else None
def nube(d, y, amp, r0, col, sombra, seed):
    rn = random.Random(seed); x = -60; C = []
    while x < W + 80: r = rn.uniform(.7, 1.3) * r0; C.append((x, y + rn.uniform(-amp, amp), r)); x += r * 1.05
    for q, c in ((5, INK), (0, col)):
        for cx, cy, r in C: d.ellipse([(cx - r - q) * S, (cy - r - q) * S, (cx + r + q) * S, (cy + r + q) * S], fill=c)
    d.rectangle([0, y * S, W * S, H * S], fill=col)
    for cx, cy, r in C: d.arc([(cx - r * .72) * S, (cy - r * .7) * S, (cx + r * .72) * S, (cy + r * .74) * S], 200, 290, fill=sombra, width=4 * S)
def pico(d, x, y, w, h, base, luz, nieve, seed):
    rn = random.Random(seed); izq = [(x - w * (1 - k), y - h * k + rn.uniform(-12, 12)) for k in (0, .2, .42, .6, .8)]; der = [(x + w * (1 - k), y - h * k + rn.uniform(-12, 12)) for k in (.8, .62, .4, .2, 0)]; c = (x, y - h)
    pol(d, izq + [c] + der, base, 5); m = [(x + rn.uniform(-14, 14) + 20 * k, y - h * (1 - k)) for k in (.25, .5, .75, 1)]; d.polygon(s([c] + der + m[::-1]), fill=luz)
    z = [(x - w * .36, y - h * .64), (x - w * .22, y - h * .55), (x - w * .13, y - h * .66), (x - w * .03, y - h * .5), (x + w * .09, y - h * .64), (x + w * .2, y - h * .54), (x + w * .34, y - h * .66)]; pol(d, [c] + z[::-1], nieve, 3)
    for j in range(16): k = rn.uniform(.1, .5); sg = rn.choice((-1, 1)); a = x + sg * w * (1 - k) * rn.uniform(.1, .8); d.line(s([(a, y - h * k), (a + sg * 26, y - h * k + 46)]), fill=INK, width=2 * S)
# 1) sobre las nubes
o = Image.open(R + 'vicuna_amanecer.png').convert('RGB').resize((W * S, H * S), Image.LANCZOS); b = Image.new('RGB', (W * S, H * S)); b.paste(o, (0, 90 * S)); b.paste(o.crop((0, 0, W * S, 90 * S)).transpose(Image.FLIP_TOP_BOTTOM), (0, 0)); b = b.convert('RGBA'); rn = random.Random(8)
for y, amp, r0, c, so, sd in ((610, 14, 46, (238, 204, 178), (206, 160, 142), 4), (690, 18, 62, (246, 220, 194), (214, 172, 150), 5), (790, 20, 82, (252, 234, 212), (222, 184, 160), 6)):
    L = Image.new('RGBA', b.size); nube(ImageDraw.Draw(L), y, amp, r0, c, so, sd); b.alpha_composite(L)
q = Image.open(R + 'mina_sanjuan.png').convert('RGB').resize((W * S, H * S), Image.LANCZOS).crop((0, 1085 * S, W * S, H * S)); piso = Image.new('RGB', (W * S, H * S)); piso.paste(q.resize((W * S, 485 * S), Image.LANCZOS), (0, 955 * S)); m = Image.new('L', (W * S, H * S), 0); borde = [(-20, 1010), (120, 985), (300, 1004), (470, 972), (660, 996), (840, 966), (1100, 990)]
ImageDraw.Draw(m).polygon(s(borde + [(1100, 1460), (-20, 1460)]), fill=255); b.paste(piso, (0, 0), m); ImageDraw.Draw(b).line(s(borde), fill=INK, width=6 * S, joint='curve')
grano(b, 'sobre_nubes.png')
# 2) campamento de noche
b = cielo((18, 26, 62), (44, 54, 104), (104, 92, 128)); d = ImageDraw.Draw(b)
for _ in range(190): x, y = rn.uniform(0, W), rn.uniform(0, 620); r = rn.choice((1, 1.5, 2, 3)); d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=(255, 246, 214))
d.ellipse([140 * S, 130 * S, 260 * S, 250 * S], fill=(250, 238, 200)); d.ellipse([175 * S, 118 * S, 285 * S, 228 * S], fill=(22, 30, 68))
pico(d, 230, 800, 400, 430, (52, 48, 84), (66, 60, 98), (190, 200, 232), 11); pico(d, 860, 800, 420, 500, (54, 50, 86), (70, 64, 102), (196, 206, 236), 12); pico(d, 560, 810, 300, 340, (58, 54, 90), (76, 68, 106), (190, 200, 232), 13)
pol(d, [(-20, 800), (1100, 790), (1100, 1460), (-20, 1460)], (86, 74, 96), 6)
def modulo(x, y, w, h, c, n):
    pol(d, [(x, y), (x, y - h), (x + w, y - h), (x + w, y)], c, 5); pol(d, [(x - 12, y - h), (x + 14, y - h - 34), (x + w - 14, y - h - 34), (x + w + 12, y - h)], (214, 220, 238), 4); g = w / n
    for i in range(n):
        q = x + i * g + g * .24
        for j in range(max(1, int(h // 95))): t = y - h + 24 + j * 88; d.rectangle([q * S, t * S, (q + g * .52) * S, (t + 44) * S], fill=(255, 214, 110) if rn.random() < .8 else (70, 80, 120), outline=INK, width=3 * S)
modulo(30, 850, 330, 110, (150, 84, 74), 5); modulo(420, 840, 280, 200, (74, 116, 136), 4); modulo(760, 850, 330, 110, (190, 142, 84), 5); modulo(-60, 985, 300, 110, (74, 116, 136), 4); modulo(850, 985, 300, 110, (150, 84, 74), 4)
pol(d, [(470, 842), (640, 842), (900, 1460), (180, 1460)], (124, 108, 122), 4)
L = Image.new('RGBA', b.size); e = ImageDraw.Draw(L)
for x, y in ((390, 900), (725, 900), (290, 1090), (815, 1090)): e.ellipse([(x - 120) * S, (y - 30) * S, (x + 120) * S, (y + 40) * S], fill=(255, 214, 120, 120)); e.ellipse([(x - 60) * S, (y - 260) * S, (x + 60) * S, (y - 140) * S], fill=(255, 226, 150, 150))
b.alpha_composite(L.filter(ImageFilter.GaussianBlur(40))); d = ImageDraw.Draw(b)
for x, y in ((390, 900), (725, 900), (290, 1090), (815, 1090)): d.line(s([(x, y), (x, y - 200)]), fill=INK, width=9 * S); d.ellipse([(x - 16) * S, (y - 218) * S, (x + 16) * S, (y - 186) * S], fill=(255, 240, 180), outline=INK, width=4 * S)
grano(b, 'campamento_noche.png')
# 3) la mina de noche: misma ilustración, con luz de luna, estrellas y faroles
a = np.asarray(Image.open(R + 'mina_sanjuan.png').convert('RGB').resize((W, H))).astype(float); g = a.mean(2, keepdims=True); a = (a * .45 + g * .55) * [.36, .44, .78] + [10, 14, 34]; b = Image.fromarray(a.clip(0, 255).astype('uint8')).convert('RGBA'); d = ImageDraw.Draw(b)
for _ in range(110): x, y = rn.uniform(0, W), rn.uniform(0, 300); r = rn.choice((1, 1.5, 2)); d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 246, 214))
L = Image.new('RGBA', b.size); e = ImageDraw.Draw(L); P = [(rn.uniform(430, 1060), rn.uniform(520, 930)) for _ in range(26)]
for x, y in P: e.ellipse([x - 26, y - 20, x + 26, y + 20], fill=(255, 206, 100, 170))
b.alpha_composite(L.filter(ImageFilter.GaussianBlur(12))); d = ImageDraw.Draw(b)
for x, y in P: d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(255, 246, 200))
grano(b, 'mina_noche.png')
