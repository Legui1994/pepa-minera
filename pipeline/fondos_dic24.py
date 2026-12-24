"""Fondos: nafta_noche, nafta_cerrado (cartel), navidad_zonda (viento con tierra) y canal_seco (canal de riego sin agua)."""
import math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import navidad as N
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/assets/backgrounds/'; INK = N.INK; CR = N.CR; S = 2; W, H = 1080, 1350
q = lambda P: [(x * S, y * S) for x, y in P]
def capa(): L = Image.new('RGBA', (W * S, H * S)); return L, ImageDraw.Draw(L)
def pegar(im, L): im.alpha_composite(L.resize((W, H), Image.LANCZOS))
def pol(d, P, f, w=6): d.polygon(q(P), fill=f); w and d.line(q(list(P) + list(P[:2])), fill=INK, width=w * S, joint='curve')
# 1) estacion de noche, con y sin cartel
b = N.noche('nafta_surtidor'); N.estrellas(b, 430)
o = Image.open(B + 'nafta_surtidor.png').convert('RGBA'); m = Image.new('L', (W, H)); e = ImageDraw.Draw(m); e.ellipse([140, 510, 360, 730], fill=235); e.rectangle([140, 690, 360, 1180], fill=165); b.paste(o, (0, 0), m.filter(ImageFilter.GaussianBlur(9)))
N.luces(b, N.guirnalda(b, -20, 420, 560, 440, 70, 11, 12) + N.guirnalda(b, 560, 440, 1100, 400, 70, 11, 12)); N.grano(b, 'nafta_noche')
L, d = capa(); d.line(q([(150, 905), (250, 800), (350, 905)]), fill=INK, width=9 * S); d.rounded_rectangle([60 * S, 895 * S, 440 * S, 1040 * S], 18 * S, fill=(206, 48, 42), outline=INK, width=9 * S); d.rounded_rectangle([76 * S, 911 * S, 424 * S, 1024 * S], 10 * S, outline=CR, width=5 * S)
import glob
f = ImageFont.truetype([p for p in glob.glob(os.path.dirname(B[:-1]) + '/../assets/**/*.ttf', recursive=True) + glob.glob(os.path.dirname(os.path.dirname(B[:-1])) + '/**/Inter*.ttf', recursive=True) + glob.glob('/usr/share/fonts/**/*Bold*.ttf', recursive=True)][0], 62 * S)
try: f.set_variation_by_axes([32, 900])
except Exception:
    try: f.set_variation_by_axes([900])
    except Exception: pass
d.text((250 * S, 968 * S), 'CERRADO', font=f, fill=CR, anchor='mm'); pegar(b, L); N.grano(b, 'nafta_cerrado')
# 2) calle con Zonda: todo tenido de tierra, guirnalda volando, hojas y remolinos
im = Image.open(B + 'runa_vereda.png').convert('RGB').resize((W, H), Image.LANCZOS); a = np.asarray(im).astype(float); g = a.mean(2, keepdims=True); a = (a * .45 + g * .55) * [1.02, .8, .56] * .78 + [34, 20, 8]; b = Image.fromarray(a.clip(0, 255).astype('uint8')).convert('RGBA'); r = random.Random(9)
Z = Image.new('RGBA', b.size); e = ImageDraw.Draw(Z)
for _ in range(46): x, y, w = r.uniform(-300, 1000), r.uniform(330, 1300), r.uniform(260, 620); e.ellipse([x, y, x + w, y + r.uniform(16, 60)], fill=(226, 172, 106, 88))
b.alpha_composite(Z.filter(ImageFilter.GaussianBlur(20))); L, d = capa()
def rafaga(x, y, w, k, esp):
    P = [(x + t * w, y + 16 * math.sin(t * 6)) for t in np.linspace(0, 1, 50)]; cx, cy = P[-1][0], P[-1][1] - k; P += [(cx + k * (1 - t * .62) * math.sin(t * 5.2), cy + k * (1 - t * .62) * math.cos(t * 5.2)) for t in np.linspace(0, 1, 44)]
    d.line(q(P), fill=INK, width=(esp + 9) * S, joint='curve'); d.line(q(P), fill=(250, 226, 178), width=esp * S, joint='curve')
for z in ((40, 640, 420, 52, 13), (520, 780, 360, 44, 12), (-40, 930, 380, 40, 11), (620, 1010, 300, 34, 10)): rafaga(*z)
for _ in range(26):
    x, y, t, k = r.uniform(20, 1060), r.uniform(400, 1300), r.uniform(-.7, .4), r.uniform(15, 27); c, s = math.cos(t), math.sin(t); P = [(k * math.cos(u), k * .46 * math.sin(u) * (1 - .4 * math.cos(u))) for u in np.linspace(0, 6.28, 20)]; pol(d, [(x + X * c - Y * s, y + X * s + Y * c) for X, Y in P], r.choice(((184, 104, 44), (150, 120, 52), (206, 142, 58))), 4)
pegar(b, L); N.luces(b, N.guirnalda(b, -20, 430, 560, 500, -46, 11, 12) + N.guirnalda(b, 560, 500, 1100, 380, -40, 11, 12)); N.grano(b, 'navidad_zonda')
# 3) canal de riego seco entre las vinas
b = Image.open(B + 'calor_finca.png').convert('RGBA').resize((W, H)); L, d = capa(); hy = 655
pol(d, [(452, hy), (578, hy), (1010, 1370), (20, 1370)], (196, 184, 166)); pol(d, [(476, hy), (554, hy), (860, 1370), (170, 1370)], (150, 136, 120)); pol(d, [(494, hy), (536, hy), (730, 1370), (300, 1370)], (196, 150, 104))
r = random.Random(3)
for i in range(1, 9):
    t = (i / 9) ** 1.7; y = hy + 715 * t
    for A, C in ((452, 20), (578, 1010)): x = A + (C - A) * t; x2 = (476 if A < 500 else 554) + ((170 if A < 500 else 860) - (476 if A < 500 else 554)) * t; x3 = (494 if A < 500 else 536) + ((300 if A < 500 else 730) - (494 if A < 500 else 536)) * t; d.line(q([(x, y), (x2, y + 10 * t), (x3, y + 14 * t)]), fill=(104, 88, 76), width=int((2 + 4 * t) * S))
for _ in range(46):
    t = r.uniform(.12, 1); y = hy + 715 * t; x = 515 + r.uniform(-.8, .8) * (21 + 194 * t); P = [(x, y)]
    for _ in range(4): P.append((P[-1][0] + r.uniform(-34, 34) * t, P[-1][1] + r.uniform(4, 24) * t))
    d.line(q(P), fill=(112, 74, 48), width=int((1 + 4 * t) * S), joint='curve')
pegar(b, L); N.grano(b, 'canal_seco')
