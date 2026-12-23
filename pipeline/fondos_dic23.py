"""Fondos pintados: nafta_surtidor, calor_finca, acueducto_vicuna, barriletes_plaza, mapocho_rio."""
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
# 1) surtidor antiguo
im = base('runa_atardecer'); L, d = capa(); x = 250; RO, RS = (198, 58, 44), (150, 38, 34)
rr(d, x - 135, 1130, x + 135, 1180, 10, (172, 160, 146)); rr(d, x - 105, 700, x + 105, 1135, 22, RO); d.rectangle([(x + 62) * S, 725 * S, (x + 100) * S, 1128 * S], fill=RS)
el(d, x, 620, 88, 88, CR, 7); el(d, x, 620, 66, 66, (240, 178, 50), 4); pol(d, [(x, 568)] + bez([(x, 568), (x + 62, 640), (x + 34, 672), (x, 672)], 14) + bez([(x, 672), (x - 34, 672), (x - 62, 640), (x, 568)], 14), (40, 116, 120), 4)
rr(d, x - 26, 696, x + 26, 716, 4, (190, 180, 166)); rr(d, x - 74, 740, x + 52, 860, 12, CR); [rr(d, x - 60 + i * 34, 768, x - 32 + i * 34, 812, 4, (52, 40, 36), 3) for i in range(3)]; d.line(q([(x - 58, 838), (x + 36, 838)]), fill=(198, 58, 44), width=7 * S)
rr(d, x - 74, 890, x + 52, 1070, 12, RS, 4); [d.line(q([(x - 56, y), (x + 34, y)]), fill=(222, 90, 66), width=6 * S) for y in range(915, 1060, 27)]
curva(d, bez([(x + 104, 830), (x + 250, 800), (x + 205, 1190), (x + 168, 1010)]) + bez([(x + 168, 1010), (x + 150, 930), (x + 150, 900), (x + 146, 880)]), (60, 48, 46), 15); rr(d, x + 104, 850, x + 168, 892, 10, (214, 204, 186)); pol(d, [(x + 128, 850), (x + 150, 790), (x + 172, 784), (x + 176, 800), (x + 160, 852)], (214, 204, 186), 4)
d.line(q([(x - 90, 730), (x - 90, 1100)]), fill=(236, 120, 90), width=8 * S); pegar(im, L, [90, 1140, 480, 1215]); salvar(im, 'nafta_surtidor')
# 2) finca bajo el sol
im = base('vinedo_sanjuan'); a = np.asarray(im.convert('RGB')).astype(float); t = np.linspace(1, .35, H)[:, None, None]; a = a * (1 - .42 * t) + np.array([255, 150, 60]) * .42 * t; im = Image.fromarray(a.clip(0, 255).astype('uint8')).convert('RGBA')
G = Image.new('RGBA', im.size); ImageDraw.Draw(G).ellipse([580, 20, 1180, 620], fill=(255, 226, 120, 190)); L, d = capa(); cx, cy = 880, 300
im.alpha_composite(G.filter(ImageFilter.GaussianBlur(70)))
for i in range(16): u = i * math.pi / 8; r = 180 if i % 2 else 210; pol(d, [(cx + 146 * math.cos(u - .1), cy + 146 * math.sin(u - .1)), (cx + r * math.cos(u), cy + r * math.sin(u)), (cx + 146 * math.cos(u + .1), cy + 146 * math.sin(u + .1))], (246, 150, 44), 4)
el(d, cx, cy, 128, 128, (255, 206, 72), 7); d.arc([(cx - 102) * S, (cy - 102) * S, (cx + 102) * S, (cy + 102) * S], 185, 265, fill=(255, 238, 170), width=12 * S); pegar(im, L); salvar(im, 'calor_finca')
# 3) acueducto en la cordillera
im = base('vicuna_tarde'); L, d = capa(); P = lambda t: (-60 + 1010 * t ** .8, 1190 - 330 * t ** .62, 62 * (1 - t) ** 1.25 + 7); T = np.linspace(0, 1, 240); pts = [P(t) for t in T]
for t in (.05, .16, .3, .46, .64, .82): x, y, r = P(t); pol(d, [(x - r * .8, y + r * .5), (x + r * .8, y + r * .5), (x + r * 1.1, y + r * 2.3), (x - r * 1.1, y + r * 2.3)], (176, 160, 142), max(2, round(r / 12)))
arr = [(x, y - r) for x, y, r in pts]; aba = [(x, y + r) for x, y, r in pts]; pol(d, arr + aba[::-1], (62, 132, 140), 5); d.polygon(q([(x, y + r * .25) for x, y, r in pts] + [(x, y + r * .93) for x, y, r in pts][::-1]), fill=(38, 92, 102)); d.polygon(q([(x, y - r * .7) for x, y, r in pts] + [(x, y - r * .48) for x, y, r in pts][::-1]), fill=(150, 208, 206)); d.line(q(arr), fill=INK, width=5 * S); d.line(q(aba), fill=INK, width=5 * S)
for t in (.1, .23, .38, .55, .73, .9): x, y, r = P(t); rr(d, x - r * .22, y - r * 1.22, x + r * .22, y + r * 1.22, r * .12, (204, 112, 60), max(2, round(r / 11)))
pegar(im, L); salvar(im, 'acueducto_vicuna')
# 4) barriletes sobre el barrio
im = base('runa_vereda'); L, d = capa()
for x, y, r, an, c1, c2, fin in ((250, 760, 92, -.3, (214, 62, 52), (250, 200, 80), (430, 1290)), (120, 600, 56, .25, (52, 132, 140), (250, 232, 196), (330, 1290)), (460, 640, 62, .1, (240, 150, 50), (120, 80, 160), (520, 1290))):
    R = lambda p: (x + p[0] * r * math.cos(an) - p[1] * r * math.sin(an), y + p[0] * r * math.sin(an) + p[1] * r * math.cos(an)); A, D, Z, I = map(R, ((0, -1.2), (.85, -.2), (0, 1.35), (-.85, -.2))); C = R((0, -.2)); d.line(q(bez([C, (C[0] + 60, C[1] + 250), (fin[0] - 80, fin[1] - 200), fin])), fill=INK, width=3 * S)
    co = bez([Z, (Z[0] + r, Z[1] + r * .6), (Z[0] - r, Z[1] + r * 1.2), (Z[0] + r * .3, Z[1] + r * 2)]); d.line(q(co), fill=INK, width=4 * S)
    for k in (14, 27, 40): u = co[k]; m = r * .2; pol(d, [(u[0] - m, u[1] - m * .7), u, (u[0] - m, u[1] + m * .7)], c2, 3); pol(d, [(u[0] + m, u[1] - m * .7), u, (u[0] + m, u[1] + m * .7)], c1, 3)
    for tri, c in (((A, D, C), c1), ((D, Z, C), c2), ((Z, I, C), c1), ((I, A, C), c2)): pol(d, tri, c, 4)
pegar(im, L); salvar(im, 'barriletes_plaza')
