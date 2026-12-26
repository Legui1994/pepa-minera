"""Fondos: cancha_barrio, playa_dique, rio_puente_viejo, canal_agua, playa_rio y mochila_libreta."""
import math, random, sys, os
import numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import navidad as N
from fondos_dic25 import B, INK, CR, S, W, H, q, capa, pegar, pol, rr, el, ln, brillo
def cielo(hy):   # cielo, sierra y alamos del vinedo, con el horizonte en hy
    v = Image.open(B + 'vinedo_sanjuan.png').convert('RGB'); k = hy / 478; v = v.resize((round(v.width * k), round(v.height * k)), Image.LANCZOS)
    x = round(560 * k); x = max(0, min(x, v.width - W)); im = Image.new('RGB', (W, H), (200, 160, 110)); im.paste(v.crop((x, 0, x + W, min(H, v.height))), (0, 0)); return im.convert('RGBA')
def pelota(d, x, y, r):
    el(d, x, y, r, r, CR, 7); P = lambda k, a0, cx=0, cy=0: [(x + cx + k * math.sin(a0 + i * 2 * math.pi / 5), y + cy - k * math.cos(a0 + i * 2 * math.pi / 5)) for i in range(5)]
    c = P(r * .36, 0); pol(d, c, INK, 2)
    for i, (a, b) in enumerate(c):
        t = i * 2 * math.pi / 5; ln(d, [(a, b), (x + r * .68 * math.sin(t), y - r * .68 * math.cos(t))], INK, 5)
        s = [(x + r * m * math.sin(t + o), y - r * m * math.cos(t + o)) for m, o in ((.68, 0), (.8, .3), (.97, .2), (.97, -.2), (.8, -.3))]; pol(d, s, INK, 2)
        u = t + math.pi / 5; ln(d, [(x + r * .8 * math.sin(t + .3), y - r * .8 * math.cos(t + .3)), (x + r * .72 * math.sin(u), y - r * .72 * math.cos(u)), (x + r * .8 * math.sin(t + 2 * math.pi / 5 - .3), y - r * .8 * math.cos(t + 2 * math.pi / 5 - .3))], INK, 5); ln(d, [(x + r * .72 * math.sin(u), y - r * .72 * math.cos(u)), (x + r * .97 * math.sin(u), y - r * .97 * math.cos(u))], INK, 4)
def cancha():
    hy = 700; b = cielo(hy); L, d = capa(); r = random.Random(4); d.rectangle([0, hy * S, W * S, H * S], fill=(104, 150, 66)); vx = 540
    for i in range(-14, 15, 2): d.polygon(q([(vx + i * 34, hy), (vx + (i + 1) * 34, hy), (vx + (i + 1) * 250, H + 10), (vx + i * 250, H + 10)]), fill=(124, 170, 78))
    ln(d, [(0, hy), (W, hy)], INK, 6)
    for _ in range(520): t = r.random() ** .6; x, y = r.uniform(0, W), hy + 8 + (H - hy) * t; ln(d, [(x, y), (x + r.uniform(-4, 4), y - 5 - 12 * t)], r.choice(((76, 120, 50), (146, 188, 92))), 1 + 2 * t)
    C = (250, 244, 226)
    ln(d, [(-10, 826), (1090, 826)], C, 8); ln(d, [(30, 826), (-90, 1010)], C, 9); ln(d, [(640, 826), (800, 1010), (-90, 1010)], C, 10); d.arc([150 * S, 960 * S, 560 * S, 1070 * S], 8, 172, fill=C, width=10 * S)
    x0, x1, y0, y1 = 90, 560, 610, 826; X0, X1, Y0, Y1 = 130, 520, 646, 780   # arco con red
    for t in np.linspace(0, 1, 15): ln(d, [(x0 + (x1 - x0) * t, y0), (X0 + (X1 - X0) * t, Y0 + 14), (X0 + (X1 - X0) * t, Y1)], (252, 248, 236, 210), 2.4)
    for t in np.linspace(0, 1, 8): y = Y0 + 14 + (Y1 - Y0 - 14) * t; ya = y0 + (y1 - y0) * t; ln(d, [(x0, ya), (X0, y), (X1, y), (x1, ya)], (252, 248, 236, 210), 2.4)
    for P in ([(x0, y1), (x0, y0), (x1, y0), (x1, y1)],): ln(d, P, INK, 25); ln(d, P, CR, 13)
    pegar(b, L); brillo(b, [(250, 1222, 120, 20)], (24, 40, 14, 170), 10); L, d = capa(); pelota(d, 250, 1140, 88)
    pegar(b, L); N.grano(b, 'cancha_barrio')
def dique():
    a = Image.open(B + 'cuesta_lago.png').convert('RGB').resize((1080, 1433), Image.LANCZOS).crop((0, 0, W, H)); b = a.convert('RGBA'); L, d = capa(); r = random.Random(2)
    s = [(x, 1034 + 26 * math.sin(x / 150) + 9 * math.sin(x / 47)) for x in range(-20, 1110, 10)]
    pol(d, [(x, y - 26) for x, y in s] + [(1100, 1400), (-20, 1400)], (150, 210, 206), 0); pol(d, [(x, y - 12) for x, y in s] + [(1100, 1400), (-20, 1400)], CR, 0); pol(d, s + [(1100, 1400), (-20, 1400)], (232, 196, 138), 6)
    for _ in range(420): x, y = r.uniform(0, W), r.uniform(1050, H); el(d, x, y, 2.4, 2, r.choice(((202, 160, 106), (246, 218, 168))), 0)
    P = [(x, 852 + 12 * math.sin(x / 80)) for x in range(-20, 1110, 8)]; ln(d, P, INK, 9); ln(d, P, CR, 4)   # boyas
    for i, x in enumerate(range(26, 1080, 104)): y = 852 + 12 * math.sin(x / 80); el(d, x, y, 26, 23, (238, 112, 44)); el(d, x - 8, y - 8, 7, 5, (255, 196, 140), 0)
    # silla de guardavidas
    RO, BL = (206, 52, 44), (250, 240, 220)
    for a_, c in (((96, 1240), (140, 820)), ((330, 1240), (286, 820)), ((150, 1200), (168, 820)), ((276, 1200), (258, 820))): ln(d, [a_, c], INK, 25); ln(d, [a_, c], BL, 13)
    for y, e in ((1150, 96), (1060, 86), (970, 76)): ln(d, [(213 - e, y), (213 + e, y)], INK, 22); ln(d, [(213 - e, y), (213 + e, y)], BL, 11)
    rr(d, 116, 800, 310, 840, 10, RO); rr(d, 128, 690, 298, 806, 14, RO); [ln(d, [(x, 700), (x, 796)], (250, 236, 210), 9) for x in (170, 213, 256)]
    el(d, 392, 1190, 62, 62, RO, 7); el(d, 392, 1190, 28, 28, (232, 196, 138), 6)
    for k in range(4): t = k * math.pi / 2 + .6; ln(d, [(392 + 31 * math.cos(t), 1190 + 31 * math.sin(t)), (392 + 58 * math.cos(t), 1190 + 58 * math.sin(t))], BL, 17)
    pegar(b, L); N.grano(b, 'playa_dique')
def agua(d, r, izq, der, y0, y1, n, claros=((150, 206, 204), (226, 242, 232))):
    for _ in range(n):
        t = r.random() ** .75; y = y0 + (y1 - y0) * t; a, c = izq(y), der(y); w = (24 + 120 * t) * r.uniform(.5, 1); x = r.uniform(a + 8, max(a + 9, c - w - 8)); w = min(w, c - x - 8)
        if w > 12: ln(d, [(x + w * u, y + 5 * t * math.sin(u * 7)) for u in np.linspace(0, 1, 12)], r.choice(claros), 2 + 5 * t)
def rio():
    hy = 660; b = cielo(hy); L, d = capa(); r = random.Random(8); pol(d, [(-20, hy), (1100, hy), (1100, 1400), (-20, 1400)], (206, 164, 112), 6)
    f = lambda y: (y - hy) / (H - hy); iz = lambda y: 400 - 250 * f(y) + 30 * math.sin(y / 70); de = lambda y: 580 + 230 * f(y) + 30 * math.sin(y / 70 + .7); ys = range(hy + 4, 1372, 12)
    pol(d, [(iz(y) - 14, y) for y in ys] + [(de(y) + 14, y) for y in reversed(ys)], (160, 118, 78), 6); pol(d, [(iz(y), y) for y in ys] + [(de(y), y) for y in reversed(ys)], (96, 150, 146), 0); agua(d, r, iz, de, hy + 50, 1350, 90)
    for _ in range(26):
        s = r.choice((-1, 1)); y = r.uniform(840, 1330); x = (iz(y) - r.uniform(30, 130)) if s < 0 else de(y) + r.uniform(30, 130); k = .4 + f(y)
        for o in (-24, 0, 24): el(d, x + o * k, y - (10 if o else 22) * k, 26 * k, 24 * k, r.choice(((112, 138, 72), (92, 118, 62))), 4)
    # puente viejo de hierro
    y0, y1 = 560, 720; HI, OX = (150, 74, 48), (112, 54, 38)
    for x in (120, 480, 840): pol(d, [(x - 36, y1 + 10), (x + 36, y1 + 10), (x + 46, y1 + 130), (x - 46, y1 + 130)], (190, 174, 150)); ln(d, [(x - 40, y1 + 62), (x + 40, y1 + 62)], (130, 112, 94), 5); x == 480 and el(d, x, y1 + 132, 74, 13, (222, 238, 230), 0)
    def viga(P, w): ln(d, P, INK, w + 11); ln(d, P, HI, w)
    xs = list(range(-60, 1200, 120))
    for i, (a, c) in enumerate(zip(xs, xs[1:])): viga([(a, y1), (c, y0)] if i % 2 else [(a, y0), (c, y1)], 11)
    for x in xs: viga([(x, y0), (x, y1)], 12)
    viga([(-20, y0), (1100, y0)], 18); rr(d, -20, y1 - 14, 1100, y1 + 24, 2, OX)
    for x in xs: [el(d, x, y, 9, 9, (206, 126, 84), 4) for y in (y0, y1 + 4)]
    pegar(b, L); N.grano(b, 'rio_puente_viejo')
def canal():
    hy = 655; b = cielo(hy); v = Image.open(B + 'calor_finca.png').convert('RGB').resize((W, H)); a = np.asarray(v).astype(float) * [.86, 1.04, .84]; b.paste(Image.fromarray(a.clip(0, 255).astype('uint8')).crop((0, hy, W, H)), (0, hy)); L, d = capa(); r = random.Random(5)
    pol(d, [(452, hy), (578, hy), (1010, 1370), (20, 1370)], (206, 196, 178)); pol(d, [(476, hy), (554, hy), (860, 1370), (170, 1370)], (74, 150, 156))
    for i in range(1, 9):
        t = (i / 9) ** 1.7; y = hy + 715 * t
        for A, C, A2, C2 in ((452, 20, 476, 170), (578, 1010, 554, 860)): ln(d, [(A + (C - A) * t, y), (A2 + (C2 - A2) * t, y)], (112, 98, 84), 2 + 4 * t)
    e = lambda y: (y - hy) / 715; agua(d, r, lambda y: 476 - 306 * e(y), lambda y: 554 + 306 * e(y), hy + 20, 1350, 150)
    # compuerta
    for x in (330, 700): rr(d, x - 17, 742, x + 17, 960, 4, (190, 174, 150))
    rr(d, 306, 720, 724, 760, 6, (190, 174, 150)); rr(d, 350, 770, 680, 868, 4, (178, 74, 50)); [ln(d, [(x, 776), (x, 862)], (124, 48, 36), 6) for x in (432, 515, 598)]
    ln(d, [(515, 768), (515, 664)], INK, 20); ln(d, [(515, 768), (515, 664)], (200, 200, 206), 8); el(d, 515, 660, 60, 17, (206, 52, 44)); el(d, 515, 660, 30, 7, (206, 196, 178), 5)
    for x in range(356, 690, 26): el(d, x, 872 + r.uniform(-4, 6), 22, 13, (236, 246, 238), 4)
    pegar(b, L); N.grano(b, 'canal_agua')
def playa():
    b = cielo(690); a = np.asarray(b.convert('RGB').crop((0, 0, W, 300)).resize((W, 760), Image.LANCZOS).filter(ImageFilter.GaussianBlur(5))).astype(float); y = np.linspace(0, 1, 760)[:, None, None]; a = a * .35 + (np.array([96, 176, 204]) * (1 - y) + np.array([252, 214, 160]) * y) * .65; b.paste(Image.fromarray(a.clip(0, 255).astype('uint8')), (0, 0)); L, d = capa(); r = random.Random(3); hz = 740
    def morro(P, c, l): pol(d, P, c, 7); [ln(d, z, l, 9) for z in []]
    c1, c2, c3 = (112, 124, 96), (86, 112, 84), (132, 116, 92)
    pol(d, [(-20, hz), (-20, 660), (60, 630), (150, 668), (230, 640), (330, 700), (420, hz)], (128, 146, 128))
    o = 270; g = [(420 + o + 330 * u, hz - 330 * math.sin(math.pi * min(1, u * 1.02)) ** .62 * (1 - .16 * u)) for u in np.linspace(0, 1, 40)]; pol(d, g, c3, 7)
    for u, h in ((.3, 210), (.42, 260), (.55, 250), (.68, 170)): x = 420 + o + 330 * u; ln(d, [(x, hz - h), (x + 12, hz - h * .55), (x + 6, hz - h * .24)], (96, 82, 68), 7)
    pol(d, [(300, hz), (360, hz - 60), (470, hz - 104), (590, hz - 82), (690, hz - 40), (790, hz - 66), (880, hz - 40), (960, hz - 70), (1040, hz - 96), (1100, hz - 90), (1100, hz)], c2)
    ln(d, [(800, hz - 312), (470, hz - 104)], INK, 4); rr(d, 590, hz - 184, 638, hz - 150, 10, (206, 52, 44), 5)
    d.rectangle([0, hz * S, W * S, H * S], fill=(44, 142, 156)); ln(d, [(0, hz), (W, hz)], INK, 6); agua(d, r, lambda y: 0, lambda y: W, hz + 14, 960, 70, ((112, 196, 200), (220, 240, 232)))
    s = [(x, 962 + 20 * math.sin(x / 120)) for x in range(-20, 1110, 10)]; pol(d, [(x, y - 16) for x, y in s] + [(1100, 1400), (-20, 1400)], CR, 5); pol(d, s + [(1100, 1400), (-20, 1400)], (240, 206, 146), 5)
    for _ in range(200): x, y = r.uniform(0, W), r.uniform(1000, 1180); el(d, x, y, 2.4, 2, (206, 166, 110), 0)
    d.rectangle([0, 1196 * S, W * S, H * S], fill=(248, 240, 222)); w = lambda x, o: 1196 + o + 17 * math.sin(x / 46)   # vereda de olas
    for o in (30, 98): d.polygon(q([(x, w(x, o)) for x in range(-10, 1100, 5)] + [(x, w(x, o + 34)) for x in range(1095, -15, -5)]), fill=(52, 44, 46))
    ln(d, [(0, 1196), (W, 1196)], INK, 7)
    # sombrilla y palmera
    ln(d, [(330, 1130), (356, 900)], INK, 17); ln(d, [(330, 1130), (356, 900)], CR, 8); cx, cy = 360, 940
    for i in range(6): a0, a1 = math.pi * i / 6, math.pi * (i + 1) / 6; pol(d, [(cx + 10, cy - 110)] + [(cx - 150 * math.cos(t), cy - 24 * math.sin(t) + 12 * math.cos(t)) for t in np.linspace(a0, a1, 8)], ((236, 172, 50), (40, 150, 110))[i % 2], 5)
    T = [(60 + 46 * math.sin(u * 1.5), 1190 - 560 * u) for u in np.linspace(0, 1, 30)]; ln(d, T, INK, 44); ln(d, T, (164, 112, 70), 31); [ln(d, [(x - 15, y), (x + 15, y - 5)], (112, 72, 46), 5) for x, y in T[1::2]]; x, y = T[-1]
    for t, k in ((-.15, 210), (.35, 190), (-.65, 190), (2.75, 200), (3.3, 180), (3.85, 170), (4.5, 150)):
        P = [(x + k * u * math.cos(t), y + k * u * math.sin(t) + 110 * u * u) for u in np.linspace(0, 1, 14)]; up = [(a, c - 26 * math.sin(math.pi * u ** .8)) for (a, c), u in zip(P, np.linspace(0, 1, 14))]; dn = [(a, c + 20 * math.sin(math.pi * u ** .8)) for (a, c), u in zip(P, np.linspace(0, 1, 14))]; pol(d, up + dn[::-1], (66, 132, 70), 6); ln(d, P, (36, 88, 50), 4)
    [el(d, x + o, y + 16, 16, 17, (140, 86, 50), 5) for o in (-15, 15)]
    pegar(b, L); N.grano(b, 'playa_rio')
def mochila():
    b = Image.open(B + 'runa_vereda.png').convert('RGB').resize((W, H), Image.LANCZOS).convert('RGBA'); brillo(b, [(290, 1226, 270, 34)], (30, 18, 14, 180), 14); L, d = capa()
    AZ, OS, RO, AM, TE = (56, 112, 168), (38, 80, 128), (206, 60, 48), (244, 190, 70), (44, 140, 132)
    for x, c in ((178, AM), (222, RO)):   # lapices que asoman
        rr(d, x, 700, x + 30, 860, 3, c); pol(d, [(x, 702), (x + 30, 702), (x + 15, 654)], (240, 214, 170), 5); pol(d, [(x + 10, 672), (x + 20, 672), (x + 15, 654)], INK, 1)
    pol(d, [(262, 726), (346, 690), (376, 800), (290, 840)], TE); ln(d, [(284, 742), (340, 718)], CR, 8)
    d.arc([200 * S, 716 * S, 300 * S, 850 * S], 180, 360, fill=INK, width=24 * S); d.arc([205 * S, 721 * S, 295 * S, 845 * S], 180, 360, fill=OS, width=13 * S)
    rr(d, 84, 790, 420, 1226, 92, AZ, 8); rr(d, 62, 1010, 112, 1190, 24, OS, 7); rr(d, 392, 1010, 442, 1190, 24, OS, 7)
    d.arc([112 * S, 820 * S, 392 * S, 1120 * S], 186, 354, fill=INK, width=9 * S); rr(d, 124, 1010, 380, 1196, 34, RO, 7); ln(d, [(140, 1056), (364, 1056)], INK, 8); rr(d, 238, 1048, 266, 1094, 8, AM, 5)
    P = [(252 + (46 if i % 2 == 0 else 19) * math.sin(i * math.pi / 5), 926 - (46 if i % 2 == 0 else 19) * math.cos(i * math.pi / 5)) for i in range(10)]; pol(d, P, AM, 6)
    t = math.radians(-9); c, s = math.cos(t), math.sin(t); f = lambda x, y: (452 + x * c - y * s, 1130 + x * s + y * c)   # libreta sanitaria
    pol(d, [f(-92, -118), f(100, -118), f(100, 126), f(-92, 126)], CR, 7); pol(d, [f(-104, -126), f(88, -126), f(88, 118), f(-104, 118)], TE, 7); pol(d, [f(-104, -126), f(-78, -126), f(-78, 118), f(-104, 118)], (30, 104, 98), 5)
    x, y = f(6, -42); el(d, x, y, 50, 50, CR, 6)
    for a, e in ((30, 10), (10, 30)): d.polygon(q([f(6 - a, -42 - e), f(6 + a, -42 - e), f(6 + a, -42 + e), f(6 - a, -42 + e)]), fill=RO)
    for v, w in ((40, 62), (66, 62), (92, 36)): ln(d, [f(6 - w, v), f(6 + w, v)], CR, 9)
    pegar(b, L); N.grano(b, 'mochila_libreta')
def uno(n): globals()[n]()
if __name__ == '__main__':
    with Pool(4) as p: p.map(uno, sys.argv[1:] or ['cancha', 'dique', 'rio', 'canal', 'playa'])
