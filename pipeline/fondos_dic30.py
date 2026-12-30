"""Fondo ex_super: local grande y vacio del centro, con persiana a medio subir y mudanza de oficina en la vereda."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
import navidad as N, fondos_dic25 as F, fondos_dic26 as G
from fondos_dic25 import INK, CR, S, W, H, pol, rr, el, ln, brillo
from fondos_oficios import tx, RO, TE, AM, AZ, GR
CA, CO = (206, 156, 100), (172, 122, 74)
def caja(d, x, y, w, h, t=''):
    rr(d, x, y - h, x + w, y, 5, CA, 7); pol(d, [(x, y - h), (x + 16, y - h - 20), (x + w + 16, y - h - 20), (x + w, y - h)], (226, 180, 124), 6)
    rr(d, x + w / 2 - 10, y - h, x + w / 2 + 10, y - h + 26, 1, (238, 214, 168), 4)
    if t: tx(d, x + w / 2, y - h / 2 + 12, t, 22, (104, 66, 40))
def super_():
    b = G.cielo(800); L, d = F.capa(); r = random.Random(30)
    # vereda, cordon y calle
    pol(d, [(-20, 1140), (1100, 1140), (1100, 1262), (-20, 1262)], (222, 206, 176), 7)
    for x in range(-60, 1140, 120): ln(d, [(x, 1144), (x - 34, 1258)], (184, 166, 138), 5)
    ln(d, [(-20, 1200), (1100, 1200)], (184, 166, 138), 5)
    rr(d, -20, 1258, 1100, 1284, 2, (190, 184, 172), 6); pol(d, [(-20, 1284), (1100, 1284), (1100, 1380), (-20, 1380)], (92, 88, 96), 6)
    for x in range(20, 1080, 210): rr(d, x, 1318, x + 110, 1330, 2, (240, 206, 110), 0)
    # edificio
    rr(d, -30, 730, 1010, 1146, 4, (238, 214, 164), 9); rr(d, -30, 700, 1024, 742, 4, (196, 84, 60), 8); rr(d, -30, 1092, 1010, 1146, 2, (156, 92, 66), 7)
    for x in (18, 562, 980): rr(d, x - 17, 742, x + 17, 1146, 2, (222, 186, 132), 6)
    # cartel
    rr(d, 66, 752, 526, 850, 16, TE, 9); rr(d, 80, 766, 512, 836, 10, (32, 108, 104), 4); tx(d, 296, 802, '¿OFICINAS?', 62, CR)
    # entrada: interior iluminado y persiana a medio subir
    rr(d, 78, 878, 516, 1146, 4, (74, 56, 58), 8); rr(d, 92, 1000, 502, 1140, 2, (248, 214, 138), 0)
    for x in (118, 250, 382): rr(d, x, 1086, x + 96, 1098, 3, (150, 96, 60), 5); ln(d, [(x + 12, 1100), (x + 12, 1138)], INK, 7); ln(d, [(x + 84, 1100), (x + 84, 1138)], INK, 7); rr(d, x + 26, 1040, x + 74, 1078, 4, (92, 150, 170), 5); ln(d, [(x + 50, 1078), (x + 50, 1086)], INK, 8)
    rr(d, 78, 878, 516, 1006, 4, (164, 172, 178), 8)
    for y in range(894, 1000, 16): ln(d, [(84, y), (510, y)], (122, 130, 138), 4)
    rr(d, 74, 998, 520, 1018, 5, (116, 124, 132), 6); rr(d, 272, 1012, 322, 1028, 5, INK, 0)
    # vidriera derecha con papeles
    rr(d, 604, 880, 942, 1084, 5, (120, 172, 180), 8); ln(d, [(773, 880), (773, 1084)], INK, 7)
    for x, y in ((626, 906), (800, 930)): rr(d, x, y, x + 122, y + 96, 2, (238, 226, 198), 5)
    F.pegar(b, L); brillo(b, [(296, 1158, 200, 20)], (255, 220, 140, 120), 16); brillo(b, [(176, 1246, 170, 16), (450, 1244, 100, 12)], (60, 40, 30, 150), 10); L, d = F.capa()
    # mudanza: cajas, monitor, planta y planos
    caja(d, 38, 1240, 150, 104, 'PLANOS'); caja(d, 196, 1244, 128, 82); caja(d, 60, 1128, 112, 74)
    rr(d, 206, 1070, 312, 1138, 7, (60, 60, 72), 6); rr(d, 216, 1080, 302, 1126, 3, (126, 196, 206), 0); pol(d, [(250, 1138), (268, 1138), (276, 1160), (242, 1160)], GR, 5)
    for k in range(3): x = 356 + 24 * k; pol(d, [(x, 1240), (x + 20, 1240), (x + 34 - 8 * k, 1128), (x + 14 - 8 * k, 1128)], (246, 238, 216), 6); el(d, x + 24 - 8 * k, 1128, 10, 6, (126, 172, 196), 5)
    pol(d, [(446, 1196), (520, 1196), (510, 1244), (456, 1244)], (196, 92, 58), 7)
    for a in (-62, -34, -8, 20, 48, 70): t = math.radians(a - 90); X, Y = 483 + 84 * math.cos(t), 1194 + 84 * math.sin(t); m = 16; pol(d, [(483, 1196), ((483 + X) / 2 - m * math.sin(t), (1194 + Y) / 2 + m * math.cos(t)), (X, Y), ((483 + X) / 2 + m * math.sin(t), (1194 + Y) / 2 - m * math.cos(t))], (74, 138, 78), 5)
    F.pegar(b, L); N.grano(b, 'ex_super')
if __name__ == '__main__': super_()
