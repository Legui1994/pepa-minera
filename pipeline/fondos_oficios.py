"""Fondos: libros_2027 (1080x1350, pila de libros con lo que conviene aprender) y casa_plomero / casa_electricista (1080x1920, video de oficios)."""
import math, os, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import navidad as N, carousel as K, fondos_dic25 as F, fondos_anses as V
from fondos_dic25 import B, INK, CR, S, pol, rr, el, ln, brillo
RO, TE, AM, AZ, VI, GR = (206, 60, 48), (44, 140, 132), (244, 190, 70), (56, 112, 168), (128, 84, 156), (176, 180, 186)
def tx(d, x, y, t, k, c): d.text((x * S, y * S), t, font=ImageFont.truetype(K.FONTDIR + 'Inter-Black.otf', k * S), fill=c, anchor='mm')
def libros():
    b = Image.open(B + 'runa_vereda.png').convert('RGB').resize((1080, 1350), Image.LANCZOS).convert('RGBA'); brillo(b, [(310, 1236, 290, 34)], (30, 18, 14, 180), 14); L, d = F.capa()
    for i, (t, c, x, w) in enumerate((('OFICIO', RO, 70, 480), ('INGLÉS', TE, 100, 440), ('MI PLATA', AM, 66, 460), ('EXCEL', (62, 140, 84), 108, 410))):
        y = 1146 - i * 88; rr(d, x, y, x + w, y + 86, 16, c, 7); pol(d, [(x + w - 62, y + 13), (x + w - 4, y + 13), (x + w - 4, y + 73), (x + w - 62, y + 73)], CR, 5); [ln(d, [(x + w - 58, y + k), (x + w - 8, y + k)], (190, 170, 140), 3) for k in (28, 43, 58)]; [ln(d, [(x + k, y + 5), (x + k, y + 81)], INK, 5) for k in (30, 46)]; tx(d, x + w / 2 - 6, y + 44, t, 46, CR if c != AM else INK)
    rr(d, 156, 690, 452, 868, 14, (70, 74, 84), 7); rr(d, 174, 708, 434, 850, 6, (30, 74, 98), 4); tx(d, 304, 780, 'IA', 92, AM); pol(d, [(140, 868), (468, 868), (492, 884), (116, 884)], GR, 6)
    for x, y, r in ((206, 740, 13), (404, 818, 11)): pol(d, [(x + (r if i % 2 == 0 else r * .35) * math.sin(i * math.pi / 4), y - (r if i % 2 == 0 else r * .35) * math.cos(i * math.pi / 4)) for i in range(8)], CR, 0)
    F.pegar(b, L); N.grano(b, 'libros_2027')
def pared(c, c2, zo): 
    b = Image.new('RGBA', (1080, 1920), c + (255,)); L, d = V.capa(); [d.rectangle([x * S, 0, (x + 60) * S, 1330 * S], fill=c2) for x in range(0, 1080, 120)] if zo == 'raya' else None
    if zo == 'azulejo': d.rectangle([0, 760 * S, 1080 * S, 1330 * S], fill=(228, 240, 234)); [ln(d, [(x, 760), (x, 1330)], (164, 196, 188), 4) for x in range(0, 1081, 90)]; [ln(d, [(0, y), (1080, y)], (164, 196, 188), 4) for y in range(850, 1330, 90)]; rr(d, -10, 736, 1090, 768, 0, TE, 6)
    V.piso(d, 1330, (190, 128, 80), (142, 90, 56)); return b, L, d
def caja(d, x, y):
    ln(d, [(x + 46, y), (x + 46, y - 38), (x + 154, y - 38), (x + 154, y)], INK, 20); ln(d, [(x + 46, y), (x + 46, y - 38), (x + 154, y - 38), (x + 154, y)], GR, 9); rr(d, x, y, x + 200, y + 112, 12, RO, 7); ln(d, [(x + 4, y + 38), (x + 196, y + 38)], INK, 6); rr(d, x + 82, y + 26, x + 118, y + 56, 5, AM, 5)
def plomero():
    b, L, d = pared((246, 214, 150), None, 'azulejo'); cano = lambda P, w=30: (ln(d, P, INK, w + 13), ln(d, P, (196, 120, 66), w), ln(d, [(x - 6, y - 5) for x, y in P], (232, 170, 112), 6))
    cano([(1010, -20), (1010, 1322)]); cano([(70, -20), (70, 900), (180, 900), (180, 960)]); [rr(d, x - 32, y - 13, x + 32, y + 13, 6, AM, 6) for x, y in ((1010, 640), (1010, 1010), (70, 690))]
    el(d, 1010, 830, 52, 52, RO, 8); [ln(d, [(1010 - 44 * math.cos(a), 830 - 44 * math.sin(a)), (1010 + 44 * math.cos(a), 830 + 44 * math.sin(a))], INK, 7) for a in (.5, 1.55, 2.6)]; el(d, 1010, 830, 15, 15, AM, 6)
    ln(d, [(180, 960), (180, 905), (250, 880), (290, 905), (290, 950)], INK, 36); ln(d, [(180, 960), (180, 905), (250, 880), (290, 905), (290, 950)], GR, 22); rr(d, 20, 1010, 430, 1060, 14, (252, 252, 246), 8); pol(d, [(60, 1060), (390, 1060), (350, 1130), (100, 1130)], (232, 236, 232), 8); ln(d, [(225, 1130), (225, 1190), (310, 1190), (310, 1330)], INK, 38); ln(d, [(225, 1130), (225, 1190), (310, 1190), (310, 1330)], GR, 24)
    for y in (978, 1000): el(d, 290, y, 7, 10, (92, 172, 214), 4)
    caja(d, 440, 1290); V.pegar(b, L); N.grano(b, 'casa_plomero')
def electricista():
    b, L, d = pared((168, 206, 196), (178, 214, 204), 'raya'); ln(d, [(150, -10), (150, 660)], INK, 9); rr(d, 124, 640, 176, 700, 8, (70, 62, 66), 6); el(d, 150, 750, 60, 64, (255, 232, 130), 7); ln(d, [(130, 760), (142, 730), (158, 730), (170, 760)], (214, 120, 40), 6)
    rr(d, 800, 640, 1050, 1000, 12, (214, 218, 222), 8); rr(d, 826, 668, 1024, 972, 6, (70, 74, 84), 6)
    for r in range(2):
        for i in range(4): rr(d, 838 + i * 45, 692 + r * 140, 876 + i * 45, 800 + r * 140, 5, CR, 5); rr(d, 849 + i * 45, (716 if (i + r) % 3 else 750) + r * 140, 865 + i * 45, (746 if (i + r) % 3 else 780) + r * 140, 3, (62, 140, 84) if (i + r) % 3 else RO, 4)
    ln(d, [(925, 640), (925, -10)], INK, 34); ln(d, [(925, 640), (925, -10)], GR, 20); pol(d, [(925, 1020), (890, 1084), (918, 1084), (902, 1130), (960, 1064), (930, 1064), (948, 1020)], AM, 6)
    rr(d, 60, 1000, 180, 1120, 14, CR, 7); [el(d, x, 1052, 8, 8, INK, 0) for x in (98, 142)]; ln(d, [(120, 1076), (120, 1096)], INK, 9); d.rectangle([0, 1262 * S, 1080 * S, 1326 * S], fill=CR); ln(d, [(0, 1262), (1080, 1262)], INK, 7)
    caja(d, 440, 1290); V.pegar(b, L); N.grano(b, 'casa_electricista')
if __name__ == '__main__': libros(); plomero(); electricista()
