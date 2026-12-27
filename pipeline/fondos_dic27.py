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
def uno(n): globals()[n]()
if __name__ == '__main__':
    with Pool(4) as p: p.map(uno, sys.argv[1:] or ['tren', 'sondeo', 'voladura', 'pozos'])
