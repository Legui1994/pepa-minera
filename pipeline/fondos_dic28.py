"""Fondos: mochila_certificado (ayuda escolar), casa_en_obra (creditos para construir) y camion_proveedor (proveedores mineros)."""
import math, os, random, sys
from multiprocessing import Pool
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import navidad as N, fondos_dic25 as F, fondos_dic26 as G
from fondos_dic25 import B, INK, CR, S, W, H, pol, rr, el, ln, brillo
from fondos_oficios import tx, RO, TE, AM, AZ, GR
MA, MO, LA, LO = (150, 96, 58), (214, 160, 100), (196, 98, 62), (164, 74, 48)
def giro(cx, cy, g):
    t = math.radians(g); c, s = math.cos(t), math.sin(t); return lambda x, y: (cx + x * c - y * s, cy + x * s + y * c)
def rueda(d, x, y, r): el(d, x, y, r, r, (62, 56, 60), 7); el(d, x, y, r * .52, r * .52, GR, 6); el(d, x, y, r * .16, r * .16, INK, 0)
def mochila():
    b = Image.open(B + 'runa_vereda.png').convert('RGB').resize((W, H), Image.LANCZOS).convert('RGBA'); brillo(b, [(310, 1226, 290, 34)], (30, 18, 14, 180), 14); L, d = F.capa()
    VE, OS = (46, 142, 116), (30, 104, 88)
    for i, g in enumerate((-20, -6, 8)):   # billetes que asoman
        f = giro(170 + i * 62, 800, g); pol(d, [f(-44, -150), f(44, -150), f(44, 60), f(-44, 60)], (150, 196, 128)); pol(d, [f(-32, -136), f(32, -136), f(32, 60), f(-32, 60)], (188, 222, 160), 3); x, y = f(0, -88); el(d, x, y, 23, 27, (150, 196, 128), 4); tx(d, x, y, '$', 34, INK)
    d.arc([190 * S, 716 * S, 310 * S, 860 * S], 180, 360, fill=INK, width=24 * S); d.arc([195 * S, 721 * S, 305 * S, 855 * S], 180, 360, fill=OS, width=13 * S)
    rr(d, 74, 790, 420, 1226, 96, RO, 8); rr(d, 50, 1010, 102, 1190, 24, (156, 38, 36), 7); rr(d, 392, 1010, 442, 1190, 24, (156, 38, 36), 7)
    d.arc([104 * S, 820 * S, 390 * S, 1120 * S], 186, 354, fill=INK, width=9 * S); rr(d, 116, 1010, 378, 1196, 34, AZ, 7); ln(d, [(132, 1056), (362, 1056)], INK, 8); rr(d, 232, 1048, 262, 1094, 8, AM, 5)
    el(d, 247, 926, 50, 50, CR, 6); [el(d, 247 + o, 916, 5, 8, INK, 0) for o in (-17, 17)]; d.arc([222 * S, 906 * S, 272 * S, 952 * S], 20, 160, fill=INK, width=6 * S)
    f = giro(470, 1090, 7); pol(d, [f(-122, -160), f(122, -160), f(122, 142), f(-122, 142)], (252, 248, 236), 7); pol(d, [f(-122, -160), f(122, -160), f(122, -104), f(-122, -104)], VE, 6)   # certificado
    t = Image.new('RGBA', (280 * S, 60 * S)); from PIL import ImageDraw; tx(ImageDraw.Draw(t), 140, 30, 'CERTIFICADO', 30, CR); t = t.rotate(-7, resample=Image.BICUBIC, expand=True); x, y = f(0, -132); L.alpha_composite(t, (int(x * S - t.width / 2), int(y * S - t.height / 2)))
    for v, w in ((-68, 88), (-34, 88), (0, 88), (34, 40)): ln(d, [f(-92, v), f(-92 + 2 * w, v)], (150, 140, 130), 8)
    x, y = f(66, 84); el(d, x, y, 40, 40, AM, 6); ln(d, [f(48, 84), f(62, 98), f(86, 66)], INK, 11); ln(d, [f(-94, 96), f(-70, 76), f(-52, 104), f(-34, 78), f(-10, 96)], AZ, 7); ln(d, [f(-96, 116), f(0, 116)], INK, 4)
    F.pegar(b, L); N.grano(b, 'mochila_certificado')
def ladrillos(d, x0, y0, x1, y1, r, k=0):
    h, w = 27, 62
    for j in range(int((y1 - y0) / h + .5)):
        y = y0 + j * h; x = x0 - (w / 2 if (j + k) % 2 else 0)
        while x < x1 - 2:
            a, c = max(x0, x), min(x1, x + w)
            if c - a > 6: rr(d, a + 1, y + 1, c - 1, min(y1, y + h) - 1, 3, r.choice((LA, LO, (208, 112, 72), LA)), 2)
            x += w
def casa():
    hy = 700; b = G.cielo(hy); L, d = F.capa(); r = random.Random(5); pol(d, [(-20, hy), (1100, hy), (1100, 1400), (-20, 1400)], (212, 172, 118), 6)
    for _ in range(330): x, y = r.uniform(0, W), r.uniform(hy + 12, H); el(d, x, y, 3.4, 2.4, r.choice(((182, 140, 92), (232, 198, 146))), 0)
    for x in range(-10, 1100, 118): rr(d, x, 690, x + 14, 790, 3, MA, 4)   # alambrado del lote
    for y in (716, 752): ln(d, [(-10, y), (1090, y)], (96, 78, 70), 3)
    brillo(b, [(330, 1170, 330, 40)], (40, 24, 14, 150), 14); F.pegar(b, L); L, d = F.capa()
    rr(d, 10, 1130, 590, 1172, 4, (196, 190, 180), 7)   # platea
    pol(d, [(30, 1130), (30, 790), (570, 790), (570, 1130)], (222, 206, 184), 7)
    ladrillos(d, 34, 806, 566, 1130, r)
    for x in (22, 292, 552): rr(d, x, 756, x + 30, 1132, 2, (190, 186, 178), 6)   # columnas y encadenado
    rr(d, 16, 762, 588, 802, 3, (190, 186, 178), 7)
    for x in (37, 307, 567): [ln(d, [(x + o, 764), (x + o, 716)], (112, 62, 48), 5) for o in (-8, 0, 8)]
    rr(d, 366, 880, 494, 1132, 2, (120, 78, 50), 7); rr(d, 380, 894, 480, 1130, 2, (92, 134, 146), 4); el(d, 466, 1016, 7, 7, AM, 3); rr(d, 352, 858, 508, 882, 2, (190, 186, 178), 6)   # puerta
    rr(d, 92, 890, 240, 1016, 2, (130, 190, 204), 7); ln(d, [(166, 890), (166, 1016)], INK, 13); ln(d, [(166, 892), (166, 1014)], CR, 6); ln(d, [(110, 960), (146, 908)], (222, 240, 238), 7); rr(d, 78, 1014, 254, 1036, 2, (190, 186, 178), 6); rr(d, 78, 868, 254, 892, 2, (190, 186, 178), 6)
    # techo a medio hacer
    pol(d, [(-6, 766), (292, 610), (314, 610), (314, 640), (36, 786)], MO); [ln(d, [(x, 756 - (x - 20) * .52), (x + 18, 772 - (x - 20) * .52)], MA, 5) for x in range(40, 300, 44)]
    ln(d, [(300, 618), (606, 776)], INK, 27); ln(d, [(300, 618), (606, 776)], MO, 15); ln(d, [(304, 628), (304, 762)], INK, 25); ln(d, [(304, 628), (304, 762)], MO, 13); [ln(d, [(x, 764), (x, 626 + (x - 304) * .52)], INK, 19) or ln(d, [(x, 762), (x, 632 + (x - 304) * .52)], MO, 9) for x in (400, 490)]
    for a, c in ((-22, 0), (54, 1), (130, 2), (206, 3)): y = 768 - c * 40; pol(d, [(a, y), (a + 84, y - 44), (a + 98, y - 26), (a + 14, y + 20)], (184, 70, 48), 5)
    for a, c in (((520, 1160), (556, 756)), ((590, 1166), (612, 756))): ln(d, [a, c], INK, 21); ln(d, [a, c], AM, 10)   # escalera
    for i in range(8): u = .1 + i * .115; ln(d, [(520 + 36 * u, 1160 - 404 * u), (590 + 22 * u, 1166 - 410 * u)], INK, 17); ln(d, [(522 + 36 * u, 1160 - 404 * u), (588 + 22 * u, 1166 - 410 * u)], AM, 7)
    for j in range(4):   # pila de ladrillos
        for i in range(5 - j): rr(d, 40 + i * 56 + j * 28, 1232 - j * 34, 94 + i * 56 + j * 28, 1264 - j * 34, 4, (LA, (208, 112, 72), LO)[(i + j) % 3], 5)
    pol(d, [(350, 1190), (500, 1190), (464, 1258), (386, 1258)], TE, 7); ln(d, [(496, 1196), (590, 1168)], INK, 17); ln(d, [(496, 1196), (590, 1168)], MA, 7); pol(d, [(362, 1190), (390, 1164), (430, 1152), (466, 1166), (490, 1190)], (176, 172, 166), 6); ln(d, [(462, 1256), (506, 1284)], INK, 13); rueda(d, 386, 1262, 30)   # carretilla
    F.pegar(b, L); N.grano(b, 'casa_en_obra')
def camion():
    b = Image.open(B + 'mina_sanjuan.png').convert('RGB').resize((W, H), Image.LANCZOS).convert('RGBA'); L, d = F.capa(); r = random.Random(3)
    s = [(x, 1108 + 9 * math.sin(x / 130)) for x in range(-20, 1110, 10)]; pol(d, s + [(1100, 1400), (-20, 1400)], (198, 146, 98), 7)
    for _ in range(300): x, y = r.uniform(0, W), r.uniform(1126, H); el(d, x, y, 3.4, 2.4, r.choice(((166, 116, 76), (224, 178, 128))), 0)
    F.pegar(b, L); brillo(b, [(320, 1206, 310, 30)], (40, 22, 14, 180), 12); L, d = F.capa()
    rr(d, 16, 1090, 610, 1146, 8, (84, 80, 88), 7)
    rr(d, 14, 790, 410, 1106, 16, TE, 8); rr(d, 14, 790, 410, 838, 16, (30, 104, 98), 7); rr(d, 40, 872, 384, 1022, 14, CR, 7); tx(d, 212, 920, 'TU', 54, RO); tx(d, 212, 980, 'NEGOCIO', 62, INK); ln(d, [(18, 1062), (406, 1062)], AM, 15)
    pol(d, [(418, 1106), (418, 868), (520, 868), (576, 970), (618, 992), (618, 1106)], RO, 8); pol(d, [(446, 896), (508, 896), (550, 974), (446, 974)], (150, 206, 214), 7); ln(d, [(464, 958), (494, 910)], (228, 242, 240), 7)
    ln(d, [(446, 1000), (446, 1094)], INK, 5); rr(d, 460, 1012, 494, 1024, 4, CR, 4); el(d, 604, 1034, 15, 19, (255, 232, 140), 6); rr(d, 570, 1092, 634, 1126, 8, GR, 7)
    # carga: casco, caja de herramientas, verdura
    rr(d, 40, 712, 170, 792, 6, MO, 6); ln(d, [(44, 750), (166, 750)], MA, 6)
    for x, y, c in ((66, 700, (206, 60, 48)), (104, 690, (92, 150, 72)), (142, 700, (240, 150, 50))): el(d, x, y, 23, 21, c, 5)
    rr(d, 40, 716, 170, 792, 6, MO, 6); ln(d, [(44, 752), (166, 752)], MA, 6)
    ln(d, [(216, 724), (216, 694), (276, 694), (276, 724)], INK, 17); ln(d, [(216, 724), (216, 694), (276, 694), (276, 724)], GR, 7); rr(d, 186, 722, 306, 792, 8, RO, 6); ln(d, [(190, 748), (302, 748)], INK, 5); rr(d, 234, 740, 258, 762, 4, AM, 4)
    d.pieslice([320 * S, 712 * S, 404 * S, 846 * S], 180, 360, fill=AM, outline=INK, width=6 * S); rr(d, 352, 704, 372, 782, 8, (252, 214, 110), 5); rr(d, 310, 774, 416, 792, 8, AM, 6)
    for x in (112, 224, 520): rueda(d, x, 1158, 50)
    F.pegar(b, L); N.grano(b, 'camion_proveedor')
def uno(n): globals()[n]()
if __name__ == '__main__':
    with Pool(3) as p: p.map(uno, sys.argv[1:] or ['mochila', 'casa', 'camion'])
