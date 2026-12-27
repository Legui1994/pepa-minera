"""Fondos: tren_puna, sondeo_mendoza, voladura_mina y voladura_pozos.
  python3 pipeline/fondos_dic27.py [tren sondeo voladura pozos]"""
import math, os, random, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import navidad as N
from fondos_dic25 import B, INK, CR, S, W, H, capa, pegar, pol, rr, el, ln, brillo
from fondos_dic26 import cielo
RO, AM, GR, CO, TE = (206, 60, 48), (244, 180, 50), (176, 180, 186), (198, 104, 58), (44, 140, 132)
def mina(y0):   # la mina de siempre, a 1080 de ancho, desde la altura y0
    v = Image.open(B + 'mina_sanjuan.png').convert('RGB'); v = v.resize((W, round(v.height * W / v.width)), Image.LANCZOS); return v.crop((0, y0, W, y0 + H)).convert('RGBA')
def despeja(b, cajas):   # borra las maquinas: en una voladura no queda nadie cerca
    import cv2
    a = cv2.cvtColor(np.asarray(b.convert('RGB')), cv2.COLOR_RGB2HSV); m = np.zeros(a.shape[:2], np.uint8)
    for x0, y0, x1, y1 in cajas: m[y0:y1, x0:x1] = 255
    return Image.fromarray(cv2.inpaint(np.asarray(b.convert('RGB')).copy(), m, 7, cv2.INPAINT_TELEA)).convert('RGBA')
def matas(d, r, n, y0, y1, cols):
    for _ in range(n):
        y = r.uniform(y0, y1); x = r.uniform(0, W); k = .4 + (y - y0) / (y1 - y0)
        for o in range(-3, 4): ln(d, [(x + o * 4 * k, y), (x + o * 11 * k, y - (30 - abs(o) * 4) * k)], r.choice(cols), 3 * k + 1)
def rueda(d, x, y, r): el(d, x, y, r, r, (70, 62, 66), 6); el(d, x, y, r * .4, r * .4, GR, 4)
def perforadora(d, x, y, k=1.):   # x: centro, y: piso
    X = lambda v: x + v * k; Y = lambda v: y + v * k; w = max(4, round(7 * k))
    pol(d, [(X(96), Y(-640)), (X(150), Y(-640)), (X(150), Y(-60)), (X(96), Y(-60))], CR, w)   # torre
    for i in range(9): a = -640 + i * 62; ln(d, [(X(100), Y(a)), (X(146), Y(a + 62))], (170, 70, 48), 6 * k); ln(d, [(X(100), Y(a + 62)), (X(146), Y(a + 62))], (170, 70, 48), 5 * k)
    rr(d, X(84), Y(-676), X(162), Y(-634), 8 * k, RO, w); ln(d, [(X(123), Y(-590)), (X(123), Y(10))], INK, 20 * k); ln(d, [(X(123), Y(-590)), (X(123), Y(10))], GR, 9 * k)
    ln(d, [(X(-60), Y(-150)), (X(98), Y(-430))], INK, 24 * k); ln(d, [(X(-60), Y(-150)), (X(98), Y(-430))], AM, 12 * k)
    rr(d, X(-230), Y(-196), X(100), Y(-84), 16 * k, AM, w); rr(d, X(-230), Y(-330), X(-90), Y(-170), 18 * k, AM, w); rr(d, X(-208), Y(-306), X(-112), Y(-224), 8 * k, (150, 206, 214), w)
    for i in range(4): ln(d, [(X(-60 + i * 34), Y(-172)), (X(-60 + i * 34), Y(-116))], (120, 84, 30), 7 * k)
    rr(d, X(-250), Y(-88), X(110), Y(4), 44 * k, (84, 76, 80), w)
    for i in range(5): el(d, X(-204 + i * 67), Y(-42), 25 * k, 25 * k, GR, max(3, round(w * .8)))
def tren():
    b = Image.open(B + 'mina_sanjuan.png').convert('RGB'); b = b.resize((W, round(b.height * W / b.width)), Image.LANCZOS).crop((0, 130, W, 130 + H)).convert('RGBA'); L, d = capa(); r = random.Random(11); hy = 640
    pol(d, [(-20, hy + 8), (180, hy - 26), (420, hy + 4), (700, hy - 34), (900, hy - 8), (1100, hy - 40), (1100, 1400), (-20, 1400)], (188, 122, 78), 6)
    pol(d, [(-20, hy + 40), (300, hy + 26), (760, hy + 34), (1100, hy + 18), (1100, hy + 104), (620, hy + 118), (-20, hy + 96)], (248, 240, 222), 5)   # salar
    for i in range(9): x = 40 + i * 122; ln(d, [(x, hy + 40), (x - 26, hy + 72), (x + 20, hy + 98)], (214, 198, 170), 4)
    pol(d, [(-20, hy + 96), (620, hy + 118), (1100, hy + 104), (1100, 1400), (-20, 1400)], (222, 172, 104), 5)
    for _ in range(300): x, y = r.uniform(0, W), r.uniform(hy + 130, H); el(d, x, y, 3, 2, r.choice(((186, 134, 78), (240, 200, 136))), 0)
    yr = 1004   # vias
    pol(d, [(-20, yr + 4), (1100, yr + 4), (1100, yr + 52), (-20, yr + 52)], (170, 140, 112), 5)
    for x in range(-10, 1100, 44): rr(d, x, yr + 4, x + 24, yr + 26, 3, (112, 76, 52), 4)
    ln(d, [(-20, yr), (1100, yr)], INK, 14); ln(d, [(-20, yr)] + [(1100, yr)], GR, 6)
    for i in range(3):   # vagones con mineral
        x = 440 + i * 226; pol(d, [(x + 14, yr - 136)] + [(x + 14 + 176 * u, yr - 136 - 44 * math.sin(math.pi * u) - r.uniform(0, 9)) for u in np.linspace(.08, .92, 9)] + [(x + 190, yr - 136)], (64, 150, 128), 6); [el(d, x + 40 + j * 25, yr - 152 - 12 * (j % 2), 7, 6, (214, 122, 70), 3) for j in range(6)]
        pol(d, [(x, yr - 142), (x + 204, yr - 142), (x + 190, yr - 40), (x + 14, yr - 40)], CO, 7); [ln(d, [(x + 34 + j * 34, yr - 132), (x + 36 + j * 33, yr - 50)], (140, 66, 38), 6) for j in range(5)]
        ln(d, [(x - 24, yr - 52), (x + 6, yr - 52)], INK, 11); [rueda(d, x + o, yr - 24, 23) for o in (44, 160)]
    rr(d, 60, yr - 196, 404, yr - 38, 20, RO, 8); rr(d, 270, yr - 262, 404, yr - 60, 14, RO, 8); rr(d, 292, yr - 240, 382, yr - 172, 8, (150, 206, 214), 6); rr(d, 60, yr - 104, 404, yr - 76, 2, AM, 5)
    [ln(d, [(110 + j * 32, yr - 176), (110 + j * 32, yr - 124)], (140, 34, 30), 8) for j in range(5)]; el(d, 62, yr - 152, 20, 22, (255, 238, 160), 6); pol(d, [(48, yr - 44), (96, yr - 44), (96, yr - 10), (24, yr - 10)], (84, 76, 80), 6); rr(d, 130, yr - 226, 176, yr - 192, 6, (84, 76, 80), 6)
    [rueda(d, x, yr - 26, 25) for x in (138, 206, 300, 366)]
    matas(d, r, 34, 1100, 1340, ((196, 158, 62), (164, 130, 52), (228, 194, 98))); pegar(b, L); N.grano(b, 'tren_puna')
def sondeo():
    hy = 700; b = cielo(hy); L, d = capa(); r = random.Random(6); pol(d, [(-20, hy), (1100, hy), (1100, 1400), (-20, 1400)], (206, 160, 106), 6)
    pol(d, [(-20, 860), (260, 836), (620, 850), (1100, 824), (1100, 1400), (-20, 1400)], (190, 138, 88), 5)
    for _ in range(360): x, y = r.uniform(0, W), r.uniform(hy + 14, H); el(d, x, y, 3, 2, r.choice(((160, 112, 70), (232, 190, 132))), 0)
    matas(d, r, 26, 760, 1330, ((112, 134, 66), (90, 114, 56), (150, 164, 84))); pegar(b, L); brillo(b, [(250, 1154, 200, 20)], (40, 24, 14, 170), 12); L, d = capa(); perforadora(d, 270, 1150, .66)
    for j, y in enumerate((900, 966)):   # cajas con testigos de roca
        rr(d, 640, y, 1010, y + 58, 6, (164, 112, 66), 7)
        for f in range(2):
            x = 654
            while x < 990: w = r.uniform(34, 74); w = min(w, 996 - x); rr(d, x, y + 9 + f * 22, x + w - 4, y + 26 + f * 22, 6, r.choice((GR, (150, 140, 132), CO, (90, 156, 136), (196, 186, 170))), 3); x += w
    pegar(b, L); N.grano(b, 'sondeo_mendoza')
def nube(d, r, x, y, k, cols):   # polvo de la voladura, de atras hacia adelante
    P = []
    for i in range(46):
        a = r.uniform(math.pi, 2 * math.pi); q = r.random() ** .5; P.append((x + 190 * k * q * math.cos(a) * (.55 + .6 * abs(math.sin(a))), y + 270 * k * q * math.sin(a), r.uniform(40, 74) * k))
    for X, Y, R in P: el(d, X, Y, R + 5, R + 5, INK, 0)
    for X, Y, R in P: el(d, X, Y, R, R, cols[1], 0)
    for X, Y, R in P: el(d, X - R * .14, Y - R * .18, R * .76, R * .72, cols[0], 0)
    for X, Y, R in P[::3]: d.arc([(X - R * .6) * S, (Y - R * .6) * S, (X + R * .6) * S, (Y + R * .6) * S], 200, 300, fill=cols[2], width=round(5 * S))
def roca(d, x, y, k, r, c):
    pol(d, [(x + k * q * math.cos(a), y + k * q * math.sin(a)) for a, q in ((i * 2 * math.pi / 7, r.uniform(.72, 1.1)) for i in range(7))], c, 5)
def voladura():
    b = despeja(mina(250), [(370, 830, 445, 895), (540, 895, 645, 965), (820, 870, 945, 975), (300, 790, 350, 830), (920, 690, 1000, 730), (930, 780, 1000, 845)]); L, d = capa(); r = random.Random(9); D = ((236, 206, 160), (206, 160, 112), (164, 116, 78)); y0 = 930
    for x, k in ((560, .72), (1010, .8), (690, 1.), (880, 1.12)): nube(d, r, x, y0 + (x - 690) * .1, k, D)
    for i in range(6): x = 570 + i * 78; pol(d, [(x - 16, y0 + 20), (x - 5, y0 - 90 - 30 * (i % 2)), (x + 6, y0 - 40), (x + 18, y0 - 76), (x + 22, y0 + 20)], (252, 226, 176), 5); pol(d, [(x - 6, y0 + 20), (x + 2, y0 - 44), (x + 11, y0 + 20)], (255, 246, 220), 0)
    for i in range(11): x = 520 + i * 52; el(d, x, y0 + 26 + 8 * (i % 2), 44, 30, D[0] if i % 2 else D[1], 5)
    for _ in range(30): a = r.uniform(-2.75, -.4); q = r.uniform(300, 470); roca(d, 770 + q * 1.05 * math.cos(a), y0 + q * math.sin(a), r.uniform(9, 25), r, r.choice(((132, 84, 56), (170, 112, 74), (98, 66, 52))))
    pegar(b, L); N.grano(b, 'voladura_mina')
def pozos():
    b = mina(330); L, d = capa(); r = random.Random(3); hy = 700
    pol(d, [(-20, hy + 30), (200, hy + 8), (520, hy + 22), (820, hy), (1100, hy + 14), (1100, 1400), (-20, 1400)], (206, 148, 96), 7)
    for _ in range(420): x, y = r.uniform(0, W), r.uniform(hy + 40, H); el(d, x, y, 3, 2, r.choice(((166, 112, 70), (232, 184, 130))), 0)
    for f in range(5):   # la malla de pozos, en perspectiva
        t = f / 4; y = 800 + 480 * t ** 1.25; k = .5 + .75 * t; n = 7
        for c in range(n):
            x = 540 + (c - 3) * 215 * k + (54 * k if f % 2 else 0)
            if x < 560 and y < 1010: continue
            el(d, x, y, 47 * k, 20 * k, (232, 206, 168), 5); el(d, x, y, 22 * k, 9 * k, (44, 28, 26), 4); x2 = x + 40 * k; ln(d, [(x2, y - 2), (x2, y - 58 * k)], INK, 9 * k); pol(d, [(x2, y - 60 * k), (x2 + 36 * k, y - 47 * k), (x2, y - 33 * k)], RO if (c + f) % 2 else AM, 4)
    pegar(b, L); brillo(b, [(250, 962, 240, 24)], (40, 24, 14, 170), 12); L, d = capa(); perforadora(d, 262, 960, .92); el(d, 375, 968, 60, 20, (236, 206, 160), 5); pegar(b, L); N.grano(b, 'voladura_pozos')
def atardecer(hy, nubes=5, sem=2, arriba=(70, 122, 160), abajo=(250, 206, 146)):   # cielo pintado hasta hy
    y = np.linspace(0, 1, H)[:, None, None] * H / hy; y = y.clip(0, 1) ** 1.3; a = np.broadcast_to(np.array(arriba) * (1 - y) + np.array(abajo) * y, (H, W, 3)); b = Image.fromarray(a.astype('uint8').copy()).convert('RGBA'); L, d = capa(); r = random.Random(sem)
    for _ in range(nubes):
        x, y = r.uniform(0, W), r.uniform(hy * .3, hy * .78); k = r.uniform(.6, 1.1); P = [(x + (i - 3) * 52 * k, y - (34 - abs(i - 3) * 11) * k * r.uniform(.6, 1.2), (56 - abs(i - 3) * 9) * k) for i in range(7)]
        for o, c in ((5, INK), (0, (244, 214, 180))): [el(d, X, Y, R + o, R * .7 + o, c, 0) for X, Y, R in P]
        for X, Y, R in P: el(d, X, Y + R * .22, R * .9, R * .4, (232, 182, 146), 0)
    pegar(b, L); return b
def oleoducto():
    hz = 790; b = atardecer(hz); L, d = capa(); r = random.Random(5); ST = (208, 164, 100)
    d.rectangle([0, hz * S, W * S, 1000 * S], fill=(44, 132, 150)); ln(d, [(0, hz), (W, hz)], INK, 6)
    for _ in range(46): x, y = r.uniform(0, W), r.uniform(hz + 12, 900); ln(d, [(x, y), (x + 40, y - 3), (x + r.uniform(60, 110), y)], r.choice(((120, 196, 202), (224, 240, 232))), 4)
    # petrolero
    pol(d, [(96, 800), (520, 800), (486, 862), (132, 862)], (176, 58, 46), 7); pol(d, [(88, 772), (530, 772), (520, 802), (96, 802)], (60, 62, 76), 7); rr(d, 116, 690, 206, 774, 6, CR, 7); [rr(d, 128 + i * 26, 706, 146 + i * 26, 726, 3, (120, 180, 196), 3) for i in range(3)]; rr(d, 138, 650, 178, 692, 4, RO, 6)
    for x in (270, 350, 430): ln(d, [(x, 772), (x, 722)], INK, 9); ln(d, [(x - 24, 734), (x + 24, 734)], INK, 7)
    ln(d, [(230, 762), (510, 762)], (244, 180, 50), 8)
    pol(d, [(-20, 906), (240, 884), (560, 900), (860, 876), (1100, 890), (1100, 1400), (-20, 1400)], ST, 7)
    for _ in range(340): x, y = r.uniform(0, W), r.uniform(910, H); el(d, x, y, 3, 2, r.choice(((160, 120, 70), (236, 200, 136))), 0)
    matas(d, r, 40, 930, 1330, ((128, 132, 70), (108, 114, 58), (168, 160, 88)))
    A, Z = np.array((560., 896.)), np.array((-60., 1296.))   # el cano, que llega hasta el mar
    f = lambda t, o: tuple(A + (Z - A) * t + np.array((0, o * (8 + 34 * t)))); T = np.linspace(0, 1, 20)
    for t in (.12, .3, .52, .8): x, y = f(t, 1); k = 8 + 34 * t; pol(d, [(x - k * .7, y - 4), (x + k * .7, y - 4), (x + k, y + k * 1.1), (x - k, y + k * 1.1)], GR, 5)
    pol(d, [f(t, -1) for t in T] + [f(t, 1) for t in T[::-1]], (54, 148, 140), 7); d.polygon([(x * S, y * S) for x, y in [f(t, -.6) for t in T] + [f(t, -.25) for t in T[::-1]]], fill=(150, 214, 200))
    for t in (.2, .41, .66, .9): ln(d, [f(t, -1.25), f(t, 1.25)], INK, 8 + 12 * t); ln(d, [f(t, -1.15), f(t, 1.15)], AM, 3 + 6 * t)
    pegar(b, L); N.grano(b, 'oleoducto_mar')
def electrico():
    b = Image.open(B + 'runa_vereda.png').convert('RGB').resize((W, H), Image.LANCZOS).convert('RGBA'); brillo(b, [(470, 1176, 290, 22)], (24, 16, 20, 190), 13); L, d = capa(); C, X0, Y0 = (226, 232, 236), 40, 1170
    q = lambda P: [(X0 + x, Y0 + y) for x, y in P]
    c = q([(0, -78), (4, -122), (60, -152), (150, -168), (214, -232), (262, -250), (360, -248), (430, -222), (494, -170), (548, -156), (566, -120), (562, -66), (540, -48), (20, -48)]); pol(d, c, C, 8)
    pol(d, q([(176, -168), (228, -220), (272, -234), (314, -235), (314, -166)]), (74, 104, 126), 6); pol(d, q([(330, -166), (330, -235), (360, -233), (416, -210), (462, -168)]), (74, 104, 126), 6)
    ln(d, q([(322, -160), (318, -58)]), (120, 130, 138), 5); ln(d, q([(158, -160), (166, -60)]), (120, 130, 138), 5); ln(d, q([(14, -84), (556, -88)]), (176, 186, 192), 6); [rr(d, X0 + x, Y0 - 142, X0 + x + 34, Y0 - 132, 4, (120, 130, 138), 3) for x in (270, 400)]
    pol(d, q([(8, -122), (56, -146), (66, -128), (12, -108)]), (255, 240, 180), 5); pol(d, q([(560, -128), (522, -146), (520, -128), (562, -108)]), RO, 5)
    for x in (118, 446): el(d, X0 + x, Y0 - 44, 54, 54, (50, 46, 54), 8); el(d, X0 + x, Y0 - 44, 33, 33, GR, 6); [ln(d, [(X0 + x, Y0 - 44), (X0 + x + 29 * math.cos(a), Y0 - 44 + 29 * math.sin(a))], (96, 100, 110), 6) for a in np.arange(.3, 6.2, 1.257)]
    # cargador
    x, y = 720, 1130; P = [(x - 58, y - 150), (x - 120, y - 60), (x - 118, y + 6), (572, y - 86)]; T = np.linspace(0, 1, 24); cu = [tuple(sum(k * np.array(p) for k, p in zip(((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3), P))) for t in T]; ln(d, cu, INK, 17); ln(d, cu, (74, 142, 82), 8)
    rr(d, x - 78, y - 8, x + 78, y + 26, 8, GR); rr(d, x - 60, y - 290, x + 60, y, 26, (74, 142, 82), 8); rr(d, x - 40, y - 264, x + 40, y - 190, 10, (30, 44, 56), 6); [rr(d, x - 30 + i * 21, y - 246, x - 16 + i * 21, y - 208, 3, (130, 224, 150), 0) for i in range(3)]
    pol(d, [(x + 12, y - 172), (x - 26, y - 104), (x - 2, y - 104), (x - 12, y - 52), (x + 28, y - 122), (x + 4, y - 122)], AM, 6)
    k = .92; L = L.transpose(Image.FLIP_LEFT_RIGHT); w, h = L.size; L2 = Image.new('RGBA', L.size); g = L.resize((round(w * k), round(h * k)), Image.LANCZOS)   # cargador a la izquierda: Pepa va a la derecha
    L2.paste(g, (round(-(W - 838) * k * S), round(1192 * (1 - k) * S))); pegar(b, L2); N.grano(b, 'auto_electrico')
def obelisco():
    hy = 930; b = atardecer(hy, 6, 8, (58, 96, 140), (252, 190, 128)); L, d = capa(); r = random.Random(12)
    for col, y0, w0 in (((150, 128, 150), 640, 96), ((120, 96, 122), 760, 120)):
        x = -30
        while x < 1100:
            w = r.uniform(.7, 1.3) * w0; y = y0 + r.uniform(-60, 90); rr(d, x, y, x + w, 1000, 2, col, 6)
            for i in range(int(w // 30)): [d.rectangle([(x + 14 + i * 28) * S, (y + 22 + j * 36) * S, (x + 26 + i * 28) * S, (y + 40 + j * 36) * S], fill=(255, 220, 140) if r.random() < .4 else tuple(v - 24 for v in col)) for j in range(9)]
            x += w
    pol(d, [(-20, 960), (1100, 960), (1100, 1400), (-20, 1400)], (96, 92, 104), 7); pol(d, [(-20, 948), (1100, 948), (1100, 986), (-20, 986)], (74, 132, 78), 6)
    for i in range(1, 7):
        for t in (.12, .36, .62, .88): X = lambda u: 860 + (i * 310 - 1500) * (.16 + u); y = 990 + 400 * t; ln(d, [(X(t), y), (X(t + .1), y + 40)], CR, 5 + 7 * t)
    x = 862; pol(d, [(x - 40, 420), (x, 350), (x + 40, 420), (x + 58, 944), (x - 58, 944)], (246, 238, 220), 8); pol(d, [(x + 6, 362), (x + 40, 420), (x + 58, 944), (x + 14, 944)], (214, 198, 182), 0); ln(d, [(x - 40, 420), (x + 40, 420)], INK, 6); [rr(d, x - 8, y, x + 8, y + 24, 3, INK, 0) for y in (440, 900)]; ln(d, [(x - 40, 420), (x, 350), (x + 40, 420), (x + 58, 944), (x - 58, 944), (x - 40, 420)], INK, 8); rr(d, x - 90, 940, x + 90, 972, 4, (222, 210, 194), 7)
    for cx, cy, k, c in ((160, 1030, .62, AM), (470, 1012, .5, RO), (690, 1120, .85, (40, 116, 104))):   # colectivos y autos
        rr(d, cx - 120 * k, cy - 120 * k, cx + 120 * k, cy, 18 * k, c, 6); [rr(d, cx - 104 * k + i * 54 * k, cy - 100 * k, cx - 62 * k + i * 54 * k, cy - 58 * k, 5, (160, 212, 220), 4) for i in range(4)]; ln(d, [(cx - 114 * k, cy - 34 * k), (cx + 114 * k, cy - 34 * k)], CR, 8 * k); [rueda(d, cx + o * k, cy, 21 * k) for o in (-70, 70)]
    pegar(b, L); N.grano(b, 'obelisco_2027')
def uno(n): globals()[n]()
if __name__ == '__main__':
    with Pool(4) as p: p.map(uno, sys.argv[1:] or ['tren', 'sondeo', 'voladura', 'pozos', 'oleoducto', 'electrico', 'obelisco'])
