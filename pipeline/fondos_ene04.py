"""Fondos del carrusel de cursos cortos: reloj_cursos, mesa_curso, cocina_manipulador, autoelevador y entrevista_trabajo."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
import navidad as N, fondos_dic25 as F
from fondos_dic25 import INK, CR, W, H, S, pol, rr, el, ln, brillo
from fondos_oficios import tx, RO, TE, AM, AZ
from fondos_ene02 import GR, GO, MA, MO, arco, piso
NE, VE = (52, 60, 76), (112, 164, 96)
def pared(c, c2, paso=92, hasta=1060): b = Image.new('RGBA', (W, H), c + (255,)); L, d = F.capa(); [ln(d, [(x, 0), (x, hasta)], c2, 26) for x in range(20, W, paso)]; return b, L, d
def diploma(d, x, y, w, h, t='CERTIFICADO'):
    rr(d, x, y, x + w, y + h, 10, MA, 9); rr(d, x + 18, y + 18, x + w - 18, y + h - 18, 4, CR, 6); tx(d, x + w / 2, y + h * .30, t, int(w * .088), INK)
    [ln(d, [(x + w * .22, y + h * k), (x + w * .78, y + h * k)], (200, 178, 136), 6) for k in (.46, .58)]; cx, cy = x + w * .5, y + h * .76
    pol(d, [(cx - 16, cy), (cx - 26, cy + 42), (cx - 4, cy + 30)], RO, 5); pol(d, [(cx + 16, cy), (cx + 26, cy + 42), (cx + 4, cy + 30)], RO, 5); el(d, cx, cy, 24, 24, AM, 6)
def portada():
    b = Image.open(F.B + 'runa_vereda.png').convert('RGBA').resize((W, H), Image.LANCZOS); brillo(b, [(310, 1276, 310, 30)], (30, 20, 20, 170), 14); L, d = F.capa()
    # pila de libros con un reloj despertador que marca las 10
    for i, (t, c, x, w) in enumerate((('COMPUTACIÓN', AZ, 40, 560), ('COCINA', TE, 76, 500), ('AUTOELEVADOR', RO, 52, 540))):
        y = 1200 - i * 84; rr(d, x, y, x + w, y + 84, 14, c, 9); rr(d, x + w - 46, y + 12, x + w + 2, y + 72, 6, CR, 6); [ln(d, [(x + w - 40, y + q), (x + w - 4, y + q)], (206, 186, 146), 4) for q in (28, 42, 56)]; ln(d, [(x + 30, y + 8), (x + 30, y + 76)], AM, 10); tx(d, x + w / 2 - 6, y + 43, t, 42, CR)
    cx, cy = 310, 880; [ln(d, [(cx + s * 70, cy + 110), (cx + s * 104, 1030)], INK, 26) or ln(d, [(cx + s * 70, cy + 110), (cx + s * 102, 1022)], GR, 12) for s in (-1, 1)]
    for s in (-1, 1): d.pieslice([(cx + s * 92 - 56) * S, (cy - 166) * S, (cx + s * 92 + 56) * S, (cy - 54) * S], 180 + s * 32, 360 + s * 32, fill=AM, outline=INK, width=9 * S)
    ln(d, [(cx, cy - 130), (cx, cy - 172)], INK, 18); el(d, cx, cy - 176, 17, 15, RO, 7); el(d, cx, cy, 146, 146, RO, 11); el(d, cx, cy, 112, 112, CR, 9); arco(d, cx, cy, 132, 132, 200, 260, (240, 130, 110), 9)
    for i in range(12): a = math.radians(i * 30); k = 14 if i % 3 else 24; ln(d, [(cx + (102 - k) * math.sin(a), cy - (102 - k) * math.cos(a)), (cx + 100 * math.sin(a), cy - 100 * math.cos(a))], INK, 7)
    a = math.radians(300); ln(d, [(cx, cy), (cx + 54 * math.sin(a), cy - 54 * math.cos(a))], INK, 15); ln(d, [(cx, cy), (cx, cy - 78)], INK, 10); el(d, cx, cy, 12, 12, RO, 5)
    for x, y, g in ((96, 770, 215), (64, 850, 190), (524, 770, 325), (556, 850, 350)): g = math.radians(g); ln(d, [(x, y), (x + 40 * math.cos(g), y + 40 * math.sin(g))], INK, 19); ln(d, [(x, y), (x + 38 * math.cos(g), y + 38 * math.sin(g))], AM, 9)
    F.pegar(b, L); N.grano(b, 'reloj_cursos')
def compu():
    b, L, d = pared((226, 188, 132), (219, 178, 120)); rr(d, 690, 560, 1030, 800, 10, MO, 9); rr(d, 712, 582, 1008, 778, 4, (150, 206, 224), 7); el(d, 940, 634, 28, 28, (255, 226, 120), 6); pol(d, [(716, 776), (800, 690), (860, 740), (930, 670), (1004, 776)], (122, 112, 150), 6); ln(d, [(860, 582), (860, 778)], INK, 20); ln(d, [(860, 584), (860, 776)], MO, 8)
    diploma(d, 50, 520, 330, 240); pol(d, [(-20, 1180), (W + 20, 1180), (W + 20, 1236), (-20, 1236)], (196, 130, 72), 9); pol(d, [(-20, 1236), (W + 20, 1236), (W + 20, H + 20), (-20, H + 20)], MO, 9)
    rr(d, 90, 830, 540, 1130, 18, NE, 10); rr(d, 112, 852, 518, 1106, 8, (238, 246, 240), 7); rr(d, 112, 852, 518, 898, 8, TE, 6); tx(d, 315, 876, 'MI CURSO', 30, CR)
    rr(d, 134, 918, 316, 1034, 8, (60, 76, 110), 6); pol(d, [(204, 946), (204, 1006), (256, 976)], AM, 6); [ln(d, [(340, y), (494, y)], (150, 166, 170), 8) for y in (930, 956, 982)]; ln(d, [(340, 1010), (440, 1010)], (150, 166, 170), 8)
    rr(d, 134, 1054, 494, 1084, 14, CR, 6); rr(d, 138, 1058, 410, 1080, 10, (100, 180, 104), 0); pol(d, [(40, 1194), (86, 1130), (544, 1130), (590, 1194)], GR, 9); [ln(d, [(110 - i * 8, 1146 + i * 15), (520 + i * 8, 1146 + i * 15)], GO, 7) for i in range(3)]
    rr(d, 600, 1120, 678, 1204, 10, RO, 8); arco(d, 690, 1160, 24, 24, 270, 90, INK, 9); [ln(d, [(x, 1104), (x + 8, 1086), (x - 4, 1066)], (250, 240, 220), 6) for x in (624, 652)]
    F.pegar(b, L); N.grano(b, 'mesa_curso')
def cocina():
    b = Image.new('RGBA', (W, H), (232, 226, 204, 255)); L, d = F.capa(); [ln(d, [(0, y), (W, y)], (212, 204, 178), 5) for y in range(0, 1100, 90)]; [ln(d, [(x, 0), (x, 1100)], (212, 204, 178), 5) for x in range(0, W, 90)]
    rr(d, 40, 548, 1040, 572, 8, GR, 8)
    for x, k in ((110, 1), (230, .8)): ln(d, [(x, 572), (x, 640)], INK, 10); el(d, x, 640 + 62 * k, 62 * k, 62 * k, NE, 9); el(d, x, 640 + 62 * k, 42 * k, 42 * k, (84, 94, 112), 0)
    for x in (350, 410, 470): ln(d, [(x, 572), (x, 700)], INK, 17); ln(d, [(x, 574), (x, 700)], GR, 7)
    el(d, 350, 722, 30, 24, GR, 7); rr(d, 388, 696, 432, 756, 8, GR, 7); [ln(d, [(x, 700), (x, 752)], INK, 13) or ln(d, [(x, 700), (x, 750)], GR, 5) for x in (456, 470, 484)]
    rr(d, 690, 604, 1040, 800, 10, TE, 9); tx(d, 865, 652, 'LAVATE LAS', 42, CR); tx(d, 865, 702, 'MANOS', 56, AM); ln(d, [(740, 756), (990, 756)], CR, 7)
    rr(d, -20, 1120, W + 20, 1160, 6, GR, 9); rr(d, -20, 1160, W + 20, H + 20, 4, (150, 160, 168), 9); [rr(d, x, 1190, x + 300, 1400, 12, (186, 194, 200), 8) or ln(d, [(x + 90, 1222), (x + 210, 1222)], INK, 12) for x in (20, 350, 680)]
    rr(d, 60, 1086, 400, 1122, 8, (222, 176, 110), 8)   # tabla con verduras
    for x, y, r in ((120, 1054, 40), (196, 1058, 36)): el(d, x, y, r, r * .9, RO, 8); pol(d, [(x - 16, y - r * .8), (x, y - r * 1.15), (x + 16, y - r * .8), (x, y - r * .6)], VE, 5)
    for i in range(3): pol(d, [(236 + i * 14, 1086 - i * 24), (366, 1064 - i * 20), (372, 1082 - i * 20), (250 + i * 14, 1092 - i * 20)], (236, 136, 52), 6); pol(d, [(364, 1066 - i * 20), (400, 1050 - i * 22), (396, 1080 - i * 18)], VE, 5)
    rr(d, 430, 950, 620, 1122, 18, AZ, 10); rr(d, 416, 934, 634, 968, 10, (96, 140, 182), 9); el(d, 525, 924, 20, 14, AM, 7); [rr(d, x, 1000, x + 34, 1026, 8, NE, 7) for x in (398, 618)]; ln(d, [(456, 990), (456, 1090)], (130, 170, 206), 11)
    for x in (478, 525, 572): arco(d, x - 10, 866, 12, 22, 90, 270, (252, 250, 240), 8); arco(d, x - 10, 826, 12, 20, 270, 90, (252, 250, 240), 8)
    F.pegar(b, L); N.grano(b, 'cocina_manipulador')
def autoelevador():
    b = Image.new('RGBA', (W, H), (150, 176, 178, 255)); L, d = F.capa(); [ln(d, [(x, 0), (x, 1030)], (139, 166, 168), 8) for x in range(0, W, 54)]
    for x in (40, 520, 1000): rr(d, x, 500, x + 26, 1040, 2, AZ, 8)
    for y in (700, 890): rr(d, 30, y, 1040, y + 26, 2, (222, 122, 46), 8)
    for x, y, w, h in ((90, 604, 150, 96), (260, 580, 120, 120), (400, 624, 100, 76), (580, 590, 140, 110), (750, 612, 170, 88), (90, 800, 120, 90), (580, 782, 170, 108), (780, 800, 120, 90)): rr(d, x, y, x + w, y + h, 4, (206, 156, 96), 8); rr(d, x + w * .42, y, x + w * .58, y + h * .42, 0, (238, 214, 160), 4)
    piso(d, 1040, (186, 180, 170), (164, 158, 150), .9); pol(d, [(-20, 1306), (W + 20, 1306), (W + 20, 1336), (-20, 1336)], AM, 7); F.pegar(b, L); brillo(b, [(330, 1284, 300, 26)], (28, 26, 34, 170), 12); L, d = F.capa()
    # autoelevador mirando a la derecha
    ln(d, [(150, 1060), (196, 840), (372, 840), (404, 1060)], INK, 34); ln(d, [(150, 1060), (196, 840), (372, 840), (404, 1060)], NE, 16); rr(d, 176, 816, 396, 848, 8, AM, 8); el(d, 232, 804, 17, 15, RO, 7)
    rr(d, 206, 956, 238, 1096, 12, NE, 8); rr(d, 206, 1066, 318, 1100, 12, NE, 8); ln(d, [(392, 1096), (352, 1000)], INK, 18); ln(d, [(330, 1012), (376, 986)], INK, 20)
    pol(d, [(66, 1232), (60, 1110), (92, 1072), (232, 1072), (262, 1110), (344, 1110), (372, 1076), (430, 1076), (446, 1232)], AM, 10); ln(d, [(88, 1118), (108, 1094), (218, 1094)], (255, 228, 140), 10); [ln(d, [(92, y), (160, y)], INK, 7) for y in (1136, 1154, 1172)]; tx(d, 246, 1164, 'PEPA', 36, INK)
    for x, r in ((136, 56), (378, 66)): el(d, x, 1288 - r, r, r, NE, 10); el(d, x, 1288 - r, r * .5, r * .5, CR, 8); el(d, x, 1288 - r, 10, 10, GO, 5)
    for x in (462, 496): rr(d, x, 760, x + 20, 1268, 3, GO, 8)
    [rr(d, 458, y, 520, y + 18, 3, GR, 6) for y in (776, 900, 1030)]; rr(d, 514, 1010, 534, 1150, 3, NE, 7); pol(d, [(516, 1138), (690, 1146), (690, 1158), (516, 1160)], GR, 8)
    rr(d, 536, 1112, 690, 1138, 2, MA, 7); rr(d, 542, 988, 684, 1112, 4, (214, 164, 100), 9); rr(d, 600, 988, 626, 1040, 0, (240, 216, 164), 5); F.pegar(b, L); N.grano(b, 'autoelevador')
def entrevista():
    b, L, d = pared((158, 192, 180), (149, 184, 172)); piso(d, 1090, (206, 166, 118), (186, 146, 100), .9); diploma(d, 690, 540, 320, 230, 'EQUIPO')
    rr(d, 60, 540, 370, 800, 10, MO, 9); rr(d, 82, 562, 348, 778, 4, (150, 206, 224), 7); pol(d, [(86, 776), (150, 680), (206, 730), (270, 650), (344, 776)], (122, 112, 150), 6); ln(d, [(215, 562), (215, 778)], INK, 20); ln(d, [(215, 564), (215, 776)], MO, 8)
    for x, s in ((20, 1), (610, -1)):   # dos sillas enfrentadas
        g = lambda P: [(x + s * a, y) for a, y in P]; ln(d, g([(16, 880), (24, 1300)]), INK, 26); ln(d, g([(16, 880), (24, 1296)]), MO, 11); ln(d, g([(124, 1110), (132, 1300)]), INK, 26); ln(d, g([(124, 1110), (132, 1296)]), MO, 11); pol(d, g([(2, 880), (34, 880), (40, 1020), (8, 1020)]), RO, 9); pol(d, g([(12, 1084), (140, 1084), (140, 1116), (12, 1116)]), RO, 9)
    rr(d, 150, 1030, 480, 1064, 8, (196, 130, 72), 9); [ln(d, [(x, 1064), (x + k, 1310)], INK, 30) or ln(d, [(x, 1066), (x + k, 1306)], MO, 14) for x, k in ((186, -16), (444, 16))]
    pol(d, [(236, 1028), (262, 886), (392, 886), (372, 1028)], CR, 8); el(d, 294, 926, 20, 22, AM, 6); [ln(d, [(326, y), (370, y)], GO, 6) for y in (914, 932)]; [ln(d, [(272 - i * 3, 964 + i * 17), (366 - i * 3, 964 + i * 17)], GR, 6) for i in range(3)]; rr(d, 404, 980, 448, 1030, 6, AZ, 7)
    F.pegar(b, L); N.grano(b, 'entrevista_trabajo')
if __name__ == '__main__': [f() for k, f in dict(portada=portada, compu=compu, cocina=cocina, autoelevador=autoelevador, entrevista=entrevista).items() if len(sys.argv) < 2 or k in sys.argv[1:]]
