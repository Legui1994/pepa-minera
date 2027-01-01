"""Fondos del carrusel de motos: calle_motos, taller_motos, moto_reparto y moto_segura."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
import navidad as N, fondos_dic25 as F
from fondos_dic25 import INK, CR, W, H, S, pol, rr, el, ln, brillo
from fondos_oficios import tx, RO, TE, AM, AZ
from fondos_ene02 import GR, GO, MA, MO, arco, piso
NE = (52, 60, 76)
def moto(b, x, y, k=1., c=RO, caja=None, luz=False, casco=None, pie=False):
    """Motito retro de perfil, mira a la derecha. (x, y): centro entre ruedas, a la altura del piso."""
    L, d = F.capa(); P = lambda *q: [(x + a * k, y + o * k) for a, o in q]; w = lambda v: max(2, round(v * k))
    def rueda(a): el(d, x + a * k, y - 74 * k, 74 * k, 74 * k, NE, w(9)); el(d, x + a * k, y - 74 * k, 50 * k, 50 * k, (236, 226, 200), w(7)); [ln(d, [(x + a * k - 48 * k * math.cos(t), y - 74 * k - 48 * k * math.sin(t)), (x + a * k + 48 * k * math.cos(t), y - 74 * k + 48 * k * math.sin(t))], GO, w(5)) for t in (0, .785, 1.57, 2.356)]; el(d, x + a * k, y - 74 * k, 17 * k, 17 * k, GR, w(6))
    rueda(-170); rueda(178)
    ln(d, P((178, -74), (128, -246), (112, -304)), INK, w(30)); ln(d, P((178, -74), (128, -246), (112, -304)), GR, w(15))   # horquilla
    pol(d, P((-178, -74), (-60, -102), (-52, -76), (-176, -56)), GR, w(7)); ln(d, P((-214, -46), (-40, -62)), INK, w(30)); ln(d, P((-210, -46), (-44, -61)), (206, 212, 216), w(15))   # brazo y escape
    rr(d, *P((-72, -140))[0], *P((60, -52))[0], 20 * k, GO, w(8)); [ln(d, P((-54, q), (42, q)), (150, 158, 168), w(6)) for q in (-122, -104, -86)]; el(d, *P((-12, -74))[0], 26 * k, 24 * k, GR, w(7))   # motor
    pol(d, P((-222, -196), (-196, -232), (-90, -236), (-36, -190), (40, -176), (84, -252), (132, -262), (112, -170), (60, -126), (-60, -134), (-120, -150), (-204, -164)), c, w(9)); ln(d, P((-188, -214), (-96, -216), (-36, -172), (48, -158), (90, -216)), tuple(min(255, v + 46) for v in c), w(9))   # carroceria
    pol(d, P((96, -152), (150, -184), (214, -176), (256, -132), (236, -132), (200, -152), (150, -150), (116, -128)), c, w(8)); pol(d, P((-262, -128), (-236, -176), (-186, -192), (-150, -176), (-196, -164), (-238, -120)), c, w(8))   # guardabarros
    pol(d, P((-206, -236), (-190, -266), (-84, -268), (-24, -236), (-30, -214), (-90, -234)), NE, w(8))   # asiento
    ln(d, P((116, -296), (84, -330), (52, -328)), INK, w(24)); ln(d, P((56, -328), (82, -329)), NE, w(10)); ln(d, P((120, -300), (128, -352)), INK, w(11)); el(d, *P((130, -366))[0], 24 * k, 17 * k, GR, w(6))   # manubrio y espejo
    el(d, *P((146, -276))[0], 32 * k, 32 * k, (255, 240, 180), w(8)); rr(d, *P((-242, -214))[0], *P((-216, -188))[0], 5 * k, RO, w(6))
    if pie: ln(d, P((-20, -60), (-54, 0)), INK, w(14))
    if caja: rr(d, *P((-292, -430))[0], *P((-120, -270))[0], 16 * k, caja, w(9)); ln(d, P((-286, -388), (-126, -388)), INK, w(7)); rr(d, *P((-218, -398))[0], *P((-194, -374))[0], 4 * k, AM, w(5)); ln(d, P((-274, -414), (-140, -414)), tuple(min(255, v + 46) for v in caja), w(7))
    if casco: hx, hy = P((-120, -268))[0]; d.pieslice([(hx - 62 * k) * S, (hy - 84 * k) * S, (hx + 62 * k) * S, (hy + 62 * k) * S], 180, 360, fill=casco, outline=INK, width=round(8 * k) * S); rr(d, hx - 66 * k, hy - 18 * k, hx + 66 * k, hy + 2, 8 * k, casco, w(7)); pol(d, [(hx + 4 * k, hy - 52 * k), (hx + 54 * k, hy - 44 * k), (hx + 62 * k, hy - 16 * k), (hx + 2 * k, hy - 16 * k)], (160, 214, 224), w(6))
    brillo(b, [(x, y + 4, 290 * k, 24 * k)], (30, 22, 34, 150), 12); F.pegar(b, L)
    if luz: brillo(b, [(x + 250 * k, y - 270 * k, 120 * k, 60 * k)], (255, 240, 170, 120), 26)
calle = lambda: Image.open(F.B + 'runa_vereda.png').convert('RGBA').resize((W, H), Image.LANCZOS)
def motos():
    b = calle(); moto(b, 590, 1010, .42, AM); moto(b, 330, 1030, .50, AZ); moto(b, 292, 1296, 1.0, RO, pie=True); N.grano(b, 'calle_motos')
def taller():
    b = Image.new('RGBA', (W, H), (96, 150, 146, 255)); L, d = F.capa(); [ln(d, [(0, y), (W, y)], (86, 138, 135), 5) for y in range(40, 1040, 66)]; [ln(d, [(x + (66 if (y // 66) % 2 else 0), y), (x + (66 if (y // 66) % 2 else 0), y + 66)], (86, 138, 135), 5) for y in range(40, 1000, 66) for x in range(0, W, 132)]
    piso(d, 1040, (196, 172, 142), (176, 150, 120), .9); rr(d, 60, 560, 560, 830, 12, (222, 184, 126), 9); [el(d, x, y, 3, 3, (170, 128, 80), 0) for x in range(90, 550, 34) for y in range(590, 820, 34)]
    for i, x in enumerate((120, 190, 260)): ln(d, [(x, 610), (x, 740 - i * 20)], INK, 26); ln(d, [(x, 610), (x, 740 - i * 20)], GR, 13); el(d, x, 606, 24, 24, GR, 7); el(d, x, 606, 9, 9, (222, 184, 126), 5); el(d, x, 744 - i * 20, 20, 20, GR, 7)
    ln(d, [(345, 600), (345, 690)], INK, 32); ln(d, [(345, 600), (345, 690)], RO, 18); ln(d, [(345, 690), (345, 780)], INK, 16); ln(d, [(345, 690), (345, 776)], GR, 7); el(d, 462, 676, 66, 66, NE, 9); el(d, 462, 676, 40, 40, (222, 184, 126), 8)
    rr(d, 640, 600, 1030, 626, 4, MA, 8); [rr(d, x, 520, x + 70, 600, 8, c, 7) for x, c in ((664, RO), (752, AM), (840, TE), (928, AZ))]; rr(d, 40, 1150, 590, 1196, 8, GO, 9); [ln(d, [(x, 1196), (x + k, 1320)], INK, 26) or ln(d, [(x, 1196), (x + k, 1320)], GR, 11) for x, k in ((120, -40), (510, 40))]
    F.pegar(b, L); moto(b, 312, 1152, .86, TE); L, d = F.capa(); rr(d, 600, 1226, 790, 1316, 10, RO, 9); rr(d, 664, 1198, 726, 1228, 8, GO, 8); ln(d, [(606, 1262), (784, 1262)], INK, 6); rr(d, 680, 1252, 710, 1276, 4, AM, 6); F.pegar(b, L); N.grano(b, 'taller_motos')
def reparto():
    b = N.noche('runa_vereda'); N.estrellas(b, 400); brillo(b, [(300, 1290, 330, 40)], (255, 200, 110, 90), 40); moto(b, 312, 1296, .96, AM, caja=RO, luz=True, pie=True); N.grano(b, 'moto_reparto')
def segura():
    b = calle(); moto(b, 300, 1296, .98, TE, casco=CR, pie=True); N.grano(b, 'moto_segura')
def sin_humo():   # trencito_parque sin el humo fijo, para animarlo encima
    t = open(F.__file__).read().split('if __name__')[0].replace("for x, yy, r in ((560, y - 292, 34), (520, y - 346, 46), (456, y - 398, 56)): el(d, x, yy, r, r * .82, (236, 230, 236))", 'pass').replace("'trencito_parque'", "'trencito_sin_humo'"); g = {'__file__': F.__file__}; exec(compile(t, F.__file__, 'exec'), g); g['trencito']()
if __name__ == '__main__': [f() for k, f in dict(motos=motos, taller=taller, reparto=reparto, segura=segura, sin_humo=sin_humo).items() if len(sys.argv) < 2 or k in sys.argv[1:]]
