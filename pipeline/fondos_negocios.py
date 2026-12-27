"""Fondos anchos (2560x1440) de la serie "Ideas de negocios en San Juan": sirven para el video horizontal y para recortar los verticales.
  python3 pipeline/fondos_negocios.py [nombre ...]"""
import math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import navidad as N, carousel as K, fondos_dic25 as F
from fondos_dic25 import B, INK, CR, S, pol, rr, el, ln, brillo
W, H = 2560, 1440
RO, TE, AM, AZ, VI, GR, VE, MA = (206, 60, 48), (44, 140, 132), (244, 190, 70), (56, 112, 168), (128, 84, 156), (176, 180, 186), (74, 142, 82), (150, 98, 62)
def capa(): L = Image.new('RGBA', (W * S, H * S)); return L, ImageDraw.Draw(L)
def pegar(b, L): b.alpha_composite(L.resize((W, H), Image.LANCZOS))
def tx(d, x, y, t, k, c): d.text((x * S, y * S), t, font=ImageFont.truetype(K.FONTDIR + 'Inter-Black.otf', int(k * S)), fill=c, anchor='mm')
def base(n, tono=(1, 1, 1)):
    b = Image.open(B + n + '.png').convert('RGB'); k = max(W / b.width, H / b.height); b = b.resize((round(b.width * k), round(b.height * k)), Image.LANCZOS); y = (b.height - H) // 2; b = b.crop((0, y, W, y + H))
    return Image.fromarray((np.asarray(b).astype(float) * tono).clip(0, 255).astype('uint8')).convert('RGBA')
def noche(n):
    b = base(n); a = np.asarray(b.convert('RGB')).astype(float); g = a.mean(2, keepdims=True); a = (a * .45 + g * .55) * [.36, .40, .66] + [8, 8, 26]; b = Image.fromarray(a.clip(0, 255).astype('uint8')).convert('RGBA'); d = ImageDraw.Draw(b); rn = random.Random(5)
    for _ in range(90): x, y, r = rn.uniform(420, 2150), rn.uniform(0, 330), rn.choice((1.5, 2.2, 3)); d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 246, 214))
    return b
def pancho(d, x, y, k=1., w=6):
    rr(d, x - 90 * k, y - 26 * k, x + 90 * k, y + 34 * k, 28 * k, (232, 170, 92), w); rr(d, x - 104 * k, y - 34 * k, x + 104 * k, y + 8 * k, 21 * k, (196, 74, 48), w)
    ln(d, [(x + (i * 18 - 81) * k, y - 13 * k + (8 if i % 2 else -8) * k) for i in range(10)], AM, 7 * k)
def carro(d, x, y, k=1., c=AM, techo=RO, nombre='PANCHOS Y LOMOS', luz=True):   # x: centro, y: piso
    X = lambda v: x + v * k; Y = lambda v: y + v * k; w = max(3, round(7 * k))
    ln(d, [(X(500), Y(-86)), (X(640), Y(-70))], INK, 22 * k); ln(d, [(X(500), Y(-86)), (X(640), Y(-70))], GR, 11 * k); ln(d, [(X(626), Y(-70)), (X(626), Y(0))], INK, 14 * k)
    rr(d, X(-500), Y(-590), X(500), Y(-70), 44 * k, c, w); rr(d, X(-500), Y(-190), X(500), Y(-70), 30 * k, (120, 126, 136), w)
    rr(d, X(-400), Y(-480), X(400), Y(-250), 14 * k, (255, 226, 150) if luz else (92, 76, 70), w)
    if luz:   # quien cocina
        rr(d, X(-240), Y(-352), X(-80), Y(-240), 34 * k, CR, w); el(d, X(-160), Y(-380), 44 * k, 46 * k, (222, 164, 122), w); [el(d, X(-160 + o), Y(-380), 5 * k, 8 * k, INK, 0) for o in (-15, 15)]; d.arc([X(-176) * S, Y(-380) * S, X(-144) * S, Y(-354) * S], 20, 160, fill=INK, width=max(2, round(5 * k)) * S); rr(d, X(-206), Y(-436), X(-114), Y(-404), 10 * k, RO, w); rr(d, X(-176), Y(-326), X(-144), Y(-262), 4 * k, RO, max(2, round(4 * k)))
    rr(d, X(60), Y(-440), X(370), Y(-426), 4 * k, MA, max(2, round(4 * k)))
    for i, q in enumerate((RO, AM, CR, VE, RO, AM)): rr(d, X(76 + i * 48), Y(-506 + 20), X(108 + i * 48), Y(-440), 6 * k, q, max(2, round(4 * k)))
    rr(d, X(-430), Y(-262), X(430), Y(-228), 8 * k, (214, 218, 222), w)
    for i, q in enumerate((RO, AM, CR)): rr(d, X(-390 + i * 46), Y(-326), X(-358 + i * 46), Y(-262), 9 * k, q, max(2, round(5 * k))); pol(d, [(X(-384 + i * 46), Y(-326)), (X(-374 + i * 46), Y(-350)), (X(-364 + i * 46), Y(-326))], q, max(2, round(4 * k)))
    pancho(d, X(20), Y(-288), .62 * k, max(2, round(5 * k))); pancho(d, X(220), Y(-288), .62 * k, max(2, round(5 * k)))
    for i in range(9):   # toldo
        a = -450 + i * 100; pol(d, [(X(a + 20), Y(-560)), (X(a + 120 - 20 if i == 8 else a + 120), Y(-560)), (X(a + 100), Y(-452)), (X(a), Y(-452))], techo if i % 2 == 0 else CR, max(2, round(5 * k))); d.pieslice([X(a) * S, Y(-486) * S, X(a + 100) * S, Y(-418) * S], 0, 180, fill=techo if i % 2 == 0 else CR, outline=INK, width=max(2, round(5 * k)) * S)
    tx(d, X(0), Y(-148), nombre, 58 * k, CR)
    for z in (-300, 300): el(d, X(z), Y(-50), 52 * k, 52 * k, (60, 54, 60), w); el(d, X(z), Y(-50), 22 * k, 22 * k, GR, w)
    rr(d, X(-150), Y(-612), X(150), Y(-584), 8 * k, (120, 126, 136), w); pancho(d, X(0), Y(-664), 1.5 * k, w)
def guirnalda(b, d, P, col=(255, 224, 130)):
    ln(d, P, INK, 5); n = 0; Z = []
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        for u in (.25, .75): x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u; el(d, x, y + 16, 12, 15, (col, (255, 150, 110), (150, 224, 210))[n % 3], 4); Z.append((x, y + 16)); n += 1
    return Z
def sag(x0, x1, y, h, n=9): return [(x0 + (x1 - x0) * i / (n - 1), y + h * 4 * (i / (n - 1)) * (1 - i / (n - 1))) for i in range(n)]
def persona(d, x, y, k, c, p, pelo):   # vecinos de espaldas o de frente, simples y retro
    X = lambda v: x + v * k; Y = lambda v: y + v * k; w = max(3, round(6 * k))
    for s in (-1, 1): ln(d, [(X(s * 22), Y(-110)), (X(s * 24), Y(-6))], INK, 30 * k); rr(d, X(s * 24 - 24), Y(-22), X(s * 24 + 24), Y(4), 11 * k, (80, 52, 40), w)
    rr(d, X(-58), Y(-262), X(58), Y(-96), 34 * k, c, w); el(d, X(0), Y(-312), 46 * k, 50 * k, p, w); d.pieslice([X(-50) * S, Y(-370) * S, X(50) * S, Y(-262) * S], 180, 360, fill=pelo, outline=INK, width=w * S)
    [el(d, X(s * 16), Y(-306), 5 * k, 8 * k, INK, 0) for s in (-1, 1)]; d.arc([X(-16) * S, Y(-306) * S, X(16) * S, Y(-280) * S], 20, 160, fill=INK, width=max(2, round(5 * k)) * S)
    for s in (-1, 1): ln(d, [(X(s * 56), Y(-232)), (X(s * 80), Y(-160))], INK, 26 * k); ln(d, [(X(s * 56), Y(-232)), (X(s * 80), Y(-160))], c, 14 * k); el(d, X(s * 82), Y(-150), 15 * k, 15 * k, p, max(2, round(5 * k)))
def pared(c, zo=None, y=1010, p=(190, 128, 80), p2=(142, 90, 56)):
    b = Image.new('RGBA', (W, H), c + (255,)); L, d = capa()
    if zo: d.rectangle([0, 620 * S, W * S, y * S], fill=zo); ln(d, [(0, 620), (W, 620)], INK, 8)
    d.rectangle([0, y * S, W * S, H * S], fill=p); [ln(d, [(1280 + i * 150, y), (1280 + i * 420, H + 10)], p2, 6) for i in range(-12, 13)]; [ln(d, [(0, y + h), (W, y + h)], p2, 6) for h in (60, 160, 300)]; ln(d, [(0, y), (W, y)], INK, 9); return b, L, d
def carro_dia():
    b = base('runa_avenida'); brillo(b, [(1300, 1176, 620, 44)], (30, 20, 30, 170), 18); L, d = capa(); carro(d, 1280, 1190, 1.12); pegar(b, L); N.grano(b, 'carro_dia')
def carro_noche():
    b = noche('runa_avenida'); L, d = capa(); carro(d, 420, 1090, .62, TE, AM, 'HAMBURGUESAS'); carro(d, 2160, 1090, .62, RO, TE, 'CHORIPANES'); carro(d, 1290, 1190, 1.05)
    Z = guirnalda(b, d, sag(-20, 860, 300, 130)) + guirnalda(b, d, sag(860, 1720, 300, 90)) + guirnalda(b, d, sag(1720, 2580, 300, 130)); brillo(b, [(1290, 860, 700, 330), (420, 900, 360, 200), (2160, 900, 360, 200)], (255, 196, 96, 120), 90); brillo(b, [(1290, 1230, 760, 70)], (255, 206, 120, 120), 40); pegar(b, L); brillo(b, [(x, y, 34, 34) for x, y in Z], (255, 224, 140, 130), 14); N.grano(b, 'carro_noche')
def taller_carro():
    b, L, d = pared((202, 214, 206), (176, 194, 188), 1040, (152, 148, 144), (118, 114, 112)); rr(d, 1700, 150, 2380, 560, 10, (150, 206, 226), 10); ln(d, [(2040, 150), (2040, 560)], INK, 10); ln(d, [(1700, 356), (2380, 356)], INK, 10)
    rr(d, 120, 170, 760, 560, 12, MA, 9); [ln(d, [(150 + i * 0, 170 + 130 * i), (730, 170 + 130 * i)], (112, 70, 42), 6) for i in (1, 2)]
    for x, a in ((210, 0), (300, 20), (390, -10)): ln(d, [(x, 230), (x + a, 400)], INK, 34); ln(d, [(x, 230), (x + a, 400)], GR, 20); el(d, x, 230, 32, 32, GR, 7); el(d, x, 230, 11, 11, MA, 5)
    ln(d, [(520, 240), (520, 450)], INK, 30); ln(d, [(520, 240), (520, 450)], AM, 17); rr(d, 466, 212, 574, 266, 9, (110, 116, 126), 7); pol(d, [(620, 250), (700, 250), (700, 430), (660, 470), (620, 430)], RO, 8)
    carro(d, 1280, 1170, 1.05, (222, 226, 230), (150, 156, 164), 'A ESTRENAR', False); [ln(d, [(1280 + o, 470), (1280 + o, -10)], INK, 8) for o in (-420, 420)]
    rr(d, 2060, 930, 2330, 1180, 14, RO, 9); [ln(d, [(2064, y), (2326, y)], INK, 6) for y in (1010, 1090)]; [rr(d, 2160, y, 2230, y + 16, 5, AM, 5) for y in (962, 1042, 1122)]; el(d, 330, 1130, 100, 100, (60, 54, 60), 10); el(d, 330, 1130, 44, 44, GR, 9); el(d, 210, 1170, 70, 70, (60, 54, 60), 9); el(d, 210, 1170, 30, 30, GR, 8); pegar(b, L); N.grano(b, 'taller_carro')
def mesa_entradas(v=False):
    b, L, d = pared((238, 212, 168), (208, 172, 124), 1080); rr(d, *((930, 60, 1630, 150) if v else (760, 90, 1800, 250)), 22, TE, 10); tx(d, 1280, 106 if v else 172, 'MESA DE ENTRADAS', 58 if v else 92, CR)
    for x in (250, 2030): rr(d, x, 130, x + 300, 520, 12, (150, 206, 226), 10); ln(d, [(x + 150, 130), (x + 150, 520)], INK, 9); ln(d, [(x, 325), (x + 300, 325)], INK, 9)
    rr(d, 880, 330, 1680, 760, 12, (120, 84, 60), 9); [rr(d, 900 + i * 194, 350 + j * 200, 1078 + i * 194, 532 + j * 200, 6, (232, 206, 160), 6) for i in range(4) for j in range(2)]
    rn = random.Random(2); [rr(d, 916 + i * 194 + q * 28, 372 + j * 200, 940 + i * 194 + q * 28, 530 + j * 200, 3, rn.choice((RO, TE, AM, AZ, CR)), 5) for i in range(4) for j in range(2) for q in range(5)]
    rr(d, 560, 860, 2000, 1200, 16, (166, 104, 62), 11); [rr(d, 600 + i * 340, 940, 900 + i * 340, 1170, 8, (190, 126, 78), 7) for i in range(4)]; rr(d, 520, 820, 2040, 880, 14, (214, 150, 96), 10)
    for i, a in enumerate((0, 10, 20)): rr(d, 760 + a, 796 - a * 1.5, 1010 + a, 822 - a * 1.5, 4, CR, 6)
    rr(d, 1140, 762, 1240, 822, 10, RO, 7); ln(d, [(1190, 762), (1190, 720)], INK, 26); el(d, 1190, 706, 26, 22, RO, 7); rr(d, 1420, 690, 1700, 820, 12, (70, 74, 84), 8); rr(d, 1440, 706, 1680, 800, 6, (120, 190, 200), 5); rr(d, 1290, 800, 1390, 822, 5, AM, 6); pegar(b, L); N.grano(b, 'mesa_entradas_v' if v else 'mesa_entradas')
def parada_escuela():
    b = base('runa_avenida', (1.02, 1., .98)); brillo(b, [(1300, 1176, 1200, 44)], (30, 20, 30, 140), 18); L, d = capa()
    rr(d, 1560, 520, 2590, 1130, 10, (236, 206, 156), 10); pol(d, [(1510, 530), (2070, 330), (2620, 530)], (196, 92, 60), 10); rr(d, 1850, 560, 2300, 660, 14, AZ, 8); tx(d, 2075, 612, 'ESCUELA', 74, CR); [rr(d, x, 720, x + 150, 900, 8, (150, 206, 226), 8) or ln(d, [(x + 75, 720), (x + 75, 900)], INK, 7) for x in (1620, 2330)]; rr(d, 1980, 740, 2180, 1130, 10, (150, 84, 52), 9); el(d, 2150, 950, 9, 9, AM, 4)
    [ln(d, [(x, 1160), (x, 560)], INK, 26) or ln(d, [(x, 1160), (x, 560)], GR, 13) for x in (170, 620)]; rr(d, 180, 640, 610, 1000, 6, (176, 220, 226, 150), 7); rr(d, 100, 510, 690, 570, 16, TE, 9); tx(d, 395, 541, 'PARADA', 46, CR); rr(d, 210, 1030, 580, 1062, 8, MA, 7)
    carro(d, 1090, 1170, .78)
    for x, c, p, h in ((300, VI, (232, 178, 132), (70, 44, 34)), (480, AM, (206, 146, 106), (40, 30, 30)), (1720, CR, (232, 178, 132), (96, 56, 34)), (1880, CR, (206, 146, 106), (40, 30, 30)), (2290, CR, (240, 196, 156), (150, 90, 44))): persona(d, x, 1180, .86, c, p, h); c == CR and rr(d, x - 34, 990, x + 34, 1060, 12, RO, 6)
    pegar(b, L); N.grano(b, 'parada_escuela')
def generador():
    b = noche('runa_avenida'); brillo(b, [(760, 900, 620, 300)], (255, 196, 96, 120), 90); L, d = capa(); carro(d, 700, 1180, 1.05)
    ln(d, [(1220, 1090), (1330, 1190), (1440, 1210), (1560, 1130)], INK, 18); rr(d, 1500, 830, 2060, 1170, 26, RO, 11); rr(d, 1540, 870, 1800, 1050, 12, (70, 74, 84), 8); [ln(d, [(1560, y), (1780, y)], GR, 9) for y in range(900, 1040, 30)]; el(d, 1920, 940, 66, 66, CR, 9); ln(d, [(1920, 940), (1956, 900)], RO, 10); [el(d, x, 1090, 18, 18, INK, 0) for x in (1850, 1910, 1970)]
    [ln(d, P, INK, 26) or ln(d, P, GR, 12) for P in ([(1480, 1180), (1480, 790), (2080, 790), (2080, 1180)],)]; rr(d, 1660, 770, 1860, 832, 10, AM, 8); rr(d, 2130, 960, 2350, 1190, 20, VE, 10); rr(d, 2160, 920, 2230, 962, 8, INK, 0); ln(d, [(2280, 970), (2350, 900)], INK, 26); tx(d, 2240, 1082, 'NAFTA', 50, CR)
    for x, y, r in ((2120, 760, 34), (2170, 690, 46), (2240, 600, 60)): el(d, x, y, r, r * .85, (150, 152, 172), 6)
    pegar(b, L); N.grano(b, 'generador_noche')
def feria():
    b = base('runa_avenida', (1.05, .92, .82)); L, d = capa()
    [el(d, x, 1100, 74, 90, (74, 130, 72), 8) or el(d, x - 14, 1080, 40, 46, (104, 156, 84), 0) for x in (860, 1690, 1760)]
    for x, c, t in ((430, TE, 'DULCES'), (1290, RO, 'EMPANADAS'), (2150, VI, 'JUGOS')):
        [ln(d, [(x + o, 1170), (x + o, 640)], INK, 24) or ln(d, [(x + o, 1170), (x + o, 640)], MA, 12) for o in (-330, 330)]; persona(d, x - 60, 1095, 1.05, AM if c != VI else TE, (226, 168, 124), (60, 40, 34)); rr(d, x - 350, 900, x + 350, 1180, 12, c, 10); tx(d, x, 1060, t, 84, CR); rr(d, x - 370, 872, x + 370, 916, 10, (214, 150, 96), 9)
        for i in range(7): a = x - 385 + i * 110; pol(d, [(a + 20, 520), (a + 110, 520), (a + 110, 640), (a, 640)], c if i % 2 == 0 else CR, 7); d.pieslice([a * S, 604 * S, (a + 110) * S, 676 * S], 0, 180, fill=c if i % 2 == 0 else CR, outline=INK, width=7 * S)
        [el(d, x - 280 + i * 100, 846, 40, 26, (226, 160, 84), 6) or ln(d, [(x - 306 + i * 100, 836), (x - 254 + i * 100, 836)], (176, 104, 48), 5) for i in (0, 1, 4, 5)]
    for x0, x1 in ((-20, 860), (860, 1720), (1720, 2580)):
        P = sag(x0, x1, 210, 150, 10); ln(d, P, INK, 6); [pol(d, [(p[0] + 6, p[1]), (r[0] - 6, r[1]), ((p[0] + r[0]) / 2, (p[1] + r[1]) / 2 + 74)], (RO, AM, TE, CR, VI)[i % 5], 5) for i, (p, r) in enumerate(zip(P, P[1:]))]
    pegar(b, L); N.grano(b, 'feria_emprendedores')
def pileta():
    b = base('runa_avenida', (1.04, 1.03, 1.0)); L, d = capa(); [el(d, x, 900, 130, 120, (74, 130, 72), 8) for x in range(-20, 2600, 190)]; [el(d, x, 870, 100, 90, (104, 156, 84), 0) for x in range(-10, 2600, 190)]; d.rectangle([0, 930 * S, W * S, H * S], fill=(232, 206, 160)); ln(d, [(0, 930), (W, 930)], INK, 9); pol(d, [(560, 1000), (2000, 1000), (2260, 1330), (300, 1330)], (84, 190, 212), 12); pol(d, [(520, 975), (2040, 975), (2000, 1000), (560, 1000)], CR, 8)
    for y, x0, x1 in ((1060, 760, 1100), (1130, 1300, 1720), (1210, 620, 1000), (1270, 1400, 1800), (1070, 1560, 1820)): ln(d, [(x0 + (x1 - x0) * i / 12, y + 9 * math.sin(i * 1.6)) for i in range(13)], (224, 248, 250), 9)
    for x, c in ((330, RO), (2230, TE)):
        ln(d, [(x, 1080), (x, 560)], INK, 24); ln(d, [(x, 1080), (x, 560)], CR, 12); d.pieslice([(x - 280) * S, 460 * S, (x + 280) * S, 860 * S], 180, 360, fill=c, outline=INK, width=10 * S); [pol(d, [(x, 462), (x + a, 658), (x + a + 92, 658)], CR, 7) for a in (-186, 94)]; rr(d, x - 200, 1010, x + 170, 1050, 12, AM, 8); [ln(d, [(x + o, 1050), (x + o, 1100)], INK, 16) for o in (-170, 140)]
    el(d, 1240, 1170, 150, 66, RO, 11); el(d, 1240, 1160, 70, 28, (84, 190, 212), 9); [pol(d, [(1240 + math.cos(a) * 74, 1160 + math.sin(a) * 30), (1240 + math.cos(a) * 146, 1168 + math.sin(a) * 62), (1240 + math.cos(a + .5) * 146, 1168 + math.sin(a + .5) * 62), (1240 + math.cos(a + .5) * 74, 1160 + math.sin(a + .5) * 30)], CR, 6) for a in (.3, 1.9, 3.5, 5.0)]
    pegar(b, L); N.grano(b, 'pileta_dia')
def cuentas():
    b, L, d = pared((250, 220, 160), (232, 188, 120), 1080); rr(d, 780, 130, 1780, 720, 16, MA, 11); rr(d, 816, 166, 1744, 684, 8, (44, 92, 78), 8); [ln(d, [(880, y), (1680, y)], (92, 142, 124), 5) for y in (300, 420, 540)]; ln(d, [(900, 620), (1080, 520), (1240, 560), (1420, 400), (1640, 270)], CR, 11); pol(d, [(1660, 250), (1600, 262), (1650, 306)], CR, 0)
    rr(d, 1990, 170, 2370, 560, 12, (150, 206, 226), 10); ln(d, [(2180, 170), (2180, 560)], INK, 9); ln(d, [(1990, 365), (2370, 365)], INK, 9); rr(d, 170, 330, 620, 372, 8, MA, 8); [rr(d, 190 + i * 62, 210 + (i % 3) * 16, 246 + i * 62, 330, 5, (RO, TE, AM, AZ, VI, VE)[i], 6) for i in range(6)]
    rr(d, 640, 890, 1920, 944, 14, (214, 150, 96), 10); [rr(d, x, 944, x + 60, 1230, 8, MA, 9) for x in (690, 1810)]
    rr(d, 1120, 700, 1440, 890, 18, RO, 10); rr(d, 1160, 640, 1400, 716, 10, (70, 74, 84), 8); tx(d, 1280, 678, '$ 0', 52, AM); [rr(d, 1150 + i * 56, 740 + j * 44, 1192 + i * 56, 772 + j * 44, 6, CR, 5) for i in range(5) for j in range(2)]; rr(d, 1140, 838, 1420, 880, 6, GR, 7)
    [el(d, 860 + (j % 2) * 5, 872 - j * 22, 54, 18, AM, 6) for j in range(6)]; [el(d, 990, 872 - j * 22, 54, 18, AM, 6) for j in range(3)]; el(d, 1640, 800, 104, 78, (236, 150, 164), 9); [rr(d, x, 860, x + 34, 890, 5, (236, 150, 164), 7) for x in (1572, 1674)]; el(d, 1742, 806, 24, 28, (214, 116, 136), 7); el(d, 1690, 776, 8, 10, INK, 0); pol(d, [(1650, 740), (1690, 690), (1706, 748)], (214, 116, 136), 7); rr(d, 1600, 718, 1650, 730, 4, INK, 0); pegar(b, L); N.grano(b, 'cuentas_pizarra')
T = dict(cuentas_pizarra=cuentas, carro_dia=carro_dia, carro_noche=carro_noche, taller_carro=taller_carro, mesa_entradas=mesa_entradas, mesa_entradas_v=lambda: mesa_entradas(True), parada_escuela=parada_escuela, generador_noche=generador, feria_emprendedores=feria, pileta_dia=pileta)
if __name__ == '__main__': [T[n]() for n in (sys.argv[1:] or T)]
