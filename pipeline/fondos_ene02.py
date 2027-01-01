"""Fondos del carrusel de tarjetas: tarjeta_cadenas, sala_servidores, mostrador_posnet, mesa_resumen, telefono_anzuelo y banco_esquina."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
import navidad as N, fondos_dic25 as F
from fondos_dic25 import INK, CR, W, H, S, pol, rr, el, ln, brillo
from fondos_oficios import tx, RO, TE, AM, AZ
GR, GO, MA, MO = (176, 184, 190), (110, 118, 130), (186, 122, 66), (150, 96, 54)
def arco(d, x, y, a, b, g0, g1, c, w): d.arc([(x - a) * S, (y - b) * S, (x + a) * S, (y + b) * S], g0, g1, fill=c, width=int(w * S))
def piso(d, y, c, l, junta):
    pol(d, [(-20, y), (W + 20, y), (W + 20, H + 20), (-20, H + 20)], c, 7)
    for k in (.18, .45, .85): ln(d, [(0, y + (H - y) * k), (W, y + (H - y) * k)], l, 4)
    for x in range(-600, 1700, 190): ln(d, [(540 + (x - 540) * junta, y + 4), (540 + (x - 540) * 1.7, H)], l, 4)
def carta(w, h, c, c2):   # tarjeta grande, suelta, para girarla
    L = Image.new('RGBA', (w * S + 40, h * S + 40)); from PIL import ImageDraw; d = ImageDraw.Draw(L); r = lambda a, b, e, f, q, k, g=8: rr(d, a + 10, b + 10, e + 10, f + 10, q, k, g)
    r(0, 0, w, h, 34, c, 11); m = Image.new('L', L.size); ImageDraw.Draw(m).rounded_rectangle([26, 26, w * S + 14, h * S + 14], 60, fill=255); o = Image.new('RGBA', L.size); e = ImageDraw.Draw(o); e.ellipse([w * S * .5, -h * S * .6, w * S * 1.4, h * S * .8], fill=c2); L.paste(o, (0, 0), Image.composite(o.getchannel('A'), Image.new('L', L.size), m))
    r(46, h * .30, 146, h * .52, 12, AM, 7); ln(d, [(56, h * .41 + 10), (156, h * .41 + 10)], INK, 4); ln(d, [(106, h * .30 + 10), (106, h * .52 + 10)], INK, 4); tx(d, 150, 62, 'TARJETA', 46, CR)
    for i in range(16): el(d, 64 + i * 25 + i // 4 * 22, h * .68 + 8, 8, 8, CR, 0)
    r(46, h * .82, 236, h * .87, 6, (190, 212, 226), 0); pol(d, [(w - 150, h * .9), (w - 104, h * .72), (w - 80, h * .8), (w - 68, h * .76), (w - 34, h * .9)], AM, 6); return L
def cadena(d, P, paso=44):
    (x0, y0), (x1, y1) = P; n = int(math.hypot(x1 - x0, y1 - y0) / paso); a = math.atan2(y1 - y0, x1 - x0)
    for i in range(n + 1):
        x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
        if i % 2: ln(d, [(x - 22 * math.cos(a), y - 22 * math.sin(a)), (x + 22 * math.cos(a), y + 22 * math.sin(a))], INK, 22); ln(d, [(x - 20 * math.cos(a), y - 20 * math.sin(a)), (x + 20 * math.cos(a), y + 20 * math.sin(a))], (206, 212, 216), 10)
        else:
            Q = [(x + 32 * math.cos(t) * math.cos(a) - 19 * math.sin(t) * math.sin(a), y + 32 * math.cos(t) * math.sin(a) + 19 * math.sin(t) * math.cos(a)) for t in [k * math.pi / 12 for k in range(26)]]; ln(d, Q, INK, 20); ln(d, Q, GR, 9)
def candado(d, x, y, k=1., c=AM):
    arco(d, x, y - 70 * k, 52 * k, 62 * k, 180, 360, INK, 34 * k); [ln(d, [(x + s * 37 * k, y - 74 * k), (x + s * 37 * k, y - 20 * k)], INK, 32 * k) for s in (-1, 1)]; arco(d, x, y - 70 * k, 45 * k, 55 * k, 180, 360, GR, 18 * k); [ln(d, [(x + s * 36 * k, y - 74 * k), (x + s * 36 * k, y - 20 * k)], GR, 16 * k) for s in (-1, 1)]
    rr(d, x - 82 * k, y - 36 * k, x + 82 * k, y + 88 * k, 20 * k, c, 9); ln(d, [(x - 64 * k, y - 16 * k), (x + 64 * k, y - 16 * k)], (255, 226, 140), 7 * k); el(d, x, y + 16 * k, 17 * k, 17 * k, INK, 0); pol(d, [(x - 9 * k, y + 20 * k), (x + 9 * k, y + 20 * k), (x + 15 * k, y + 60 * k), (x - 15 * k, y + 60 * k)], INK, 0)
def portada():
    b = N.noche('runa_vereda'); N.estrellas(b, 400); brillo(b, [(330, 1020, 330, 230)], (255, 190, 90, 120), 60); brillo(b, [(330, 1268, 300, 30)], (14, 10, 30, 210), 16)
    c = carta(560, 350, (196, 50, 42), (222, 84, 62)).rotate(9, expand=True, resample=Image.BICUBIC); c = c.resize((c.width // S, c.height // S), Image.LANCZOS); b.alpha_composite(c, (20, 830))
    L, d = F.capa(); cadena(d, ((38, 896), (590, 1196))); cadena(d, ((52, 1222), (572, 880))); candado(d, 322, 1040, 1.25)
    for x, y, a in ((74, 800, 220), (170, 770, 250), (590, 800, 310)): ln(d, [(x, y), (x + 46 * math.cos(math.radians(a)), y + 46 * math.sin(math.radians(a)))], INK, 20); ln(d, [(x, y), (x + 44 * math.cos(math.radians(a)), y + 44 * math.sin(math.radians(a)))], AM, 10)
    F.pegar(b, L); N.grano(b, 'tarjeta_cadenas')
def servidores():
    b = Image.new('RGBA', (W, H), (38, 50, 82, 255)); L, d = F.capa(); [ln(d, [(x, 0), (x, 1060)], (33, 44, 74), 5) for x in range(0, W, 120)]; rr(d, -20, 60, W + 20, 96, 4, GO, 7); [ln(d, [(x, 96), (x, 240)], INK, 8) for x in (200, 420, 860)]
    piso(d, 1060, (92, 104, 132), (74, 86, 114), .9)
    for j, x in enumerate((30, 236, 442, 866)):
        rr(d, x, 560, x + 190, 1140, 12, (58, 66, 84), 9); rr(d, x + 16, 580, x + 174, 1116, 6, (30, 36, 52), 6)
        for i in range(8):
            y = 594 + i * 64; rr(d, x + 24, y, x + 166, y + 52, 6, (80, 92, 114), 5); m = (j, i) in ((1, 3), (1, 4), (2, 5)); [ln(d, [(x + 84 + k * 14, y + 14), (x + 84 + k * 14, y + 38)], INK, 4) for k in range(5)]; el(d, x + 42, y + 26, 8, 8, RO if m else (108, 214, 130), 3); el(d, x + 62, y + 26, 8, 8, AM, 3)
    ln(d, [(500, 1140), (480, 1210), (330, 1236), (-10, 1216)], INK, 16); ln(d, [(500, 1140), (480, 1210), (330, 1236), (-10, 1216)], AM, 7)
    rr(d, 268, 520, 400, 548, 6, GO, 7); d.pieslice([284 * S, 446 * S, 384 * S, 590 * S], 180, 360, fill=RO, outline=INK, width=8 * S); ln(d, [(306, 500), (312, 480)], (255, 190, 170), 8)
    F.pegar(b, L); brillo(b, [(334, 490, 190, 130)], (255, 80, 60, 130), 40)
    L, d = F.capa(); pol(d, [(120, 1180), (330, 1180), (356, 1220), (94, 1220)], GO, 8); rr(d, 196, 1136, 254, 1184, 4, GO, 7); rr(d, 60, 916, 390, 1146, 16, (226, 218, 196), 9); rr(d, 82, 938, 368, 1120, 8, (96, 24, 30), 7); pol(d, [(225, 954), (284, 1052), (166, 1052)], AM, 8); tx(d, 225, 1020, '!', 62, INK); tx(d, 225, 1086, 'ALERTA', 44, CR); F.pegar(b, L); brillo(b, [(225, 1030, 200, 130)], (255, 70, 60, 50), 30); N.grano(b, 'sala_servidores')
def posnet():
    b = Image.new('RGBA', (W, H), (238, 206, 148, 255)); L, d = F.capa(); [ln(d, [(x, 0), (x, 1020)], (230, 194, 132), 26) for x in range(20, W, 92)]
    for y in (560, 760):
        rr(d, 20, y, 1060, y + 26, 4, MA, 8)
        for i, x in enumerate(range(50, 1030, 84)):
            c = (RO, TE, CR, AZ, AM)[(i + y // 200) % 5]; (rr(d, x, y - 96, x + 58, y, 8, c, 7), rr(d, x + 4, y - 66, x + 54, y - 34, 2, CR if c != CR else RO, 0)) if i % 3 else (pol(d, [(x + 6, y), (x + 6, y - 70), (x + 20, y - 92), (x + 20, y - 118), (x + 40, y - 118), (x + 40, y - 92), (x + 54, y - 70), (x + 54, y)], c, 7))
    pol(d, [(-20, 1060), (W + 20, 1060), (W + 20, 1120), (-20, 1120)], (206, 142, 80), 9); pol(d, [(-20, 1120), (W + 20, 1120), (W + 20, H + 20), (-20, H + 20)], MO, 9); [rr(d, x, 1156, x + 250, 1330, 10, (166, 108, 60), 7) for x in (30, 310, 590, 870)]
    # caja antigua
    pol(d, [(30, 1064), (44, 930), (250, 930), (264, 1064)], RO, 9); rr(d, 70, 848, 224, 932, 12, (152, 32, 34), 8); rr(d, 86, 864, 208, 912, 4, CR, 6); tx(d, 147, 889, '$', 42, INK); [el(d, 76 + i * 36, 960 + j * 34, 12, 11, CR, 5) for i in range(5) for j in range(2)]; rr(d, 40, 1030, 254, 1058, 4, AM, 6)
    # posnet grande con tarjeta
    pol(d, [(330, 1080), (352, 820), (566, 820), (588, 1080)], (52, 62, 78), 10); pol(d, [(410, 824), (404, 700), (506, 700), (514, 824)], CR, 8); [ln(d, [(424, y), (490, y)], GR, 6) for y in (726, 750, 774)]
    rr(d, 372, 846, 546, 926, 8, (150, 222, 170), 8); ln(d, [(424, 886), (448, 908), (494, 862)], INK, 15)
    [rr(d, 372 + i * 62, 946 + j * 36, 420 + i * 62, 972 + j * 36, 6, ((RO, AM, (80, 170, 100))[i] if j == 2 else CR), 5) for i in range(3) for j in range(3)]
    pol(d, [(364, 1066), (554, 1066), (554, 1150), (364, 1150)], AZ, 9); rr(d, 384, 1092, 428, 1124, 6, AM, 5); [el(d, 450 + i * 16, 1126, 5, 5, CR, 0) for i in range(6)]
    F.pegar(b, L); N.grano(b, 'mostrador_posnet')
def resumen():
    b = Image.new('RGBA', (W, H), (70, 84, 128, 255)); L, d = F.capa(); [ln(d, [(x, 0), (x, 1040)], (64, 77, 119), 30) for x in range(0, W, 110)]
    rr(d, 640, 470, 1020, 850, 10, (28, 36, 84), 12); pol(d, [(646, 790), (740, 660), (800, 730), (890, 610), (1014, 760), (1014, 844), (646, 844)], (74, 66, 120), 6); pol(d, [(862, 648), (890, 610), (926, 654), (900, 648), (886, 664)], CR, 0); el(d, 720, 560, 34, 34, (255, 244, 204), 5); ln(d, [(830, 476), (830, 844)], INK, 12)
    rr(d, 40, 480, 330, 690, 8, MA, 9); rr(d, 60, 500, 310, 670, 4, CR, 5); pol(d, [(70, 660), (150, 560), (200, 620), (250, 540), (300, 660)], (212, 130, 72), 5)
    pol(d, [(-20, 1030), (W + 20, 1030), (W + 20, H + 20), (-20, H + 20)], (186, 122, 66), 10); [ln(d, [(0, y), (W, y)], (164, 104, 54), 5) for y in (1100, 1190, 1290)]
    F.pegar(b, L); brillo(b, [(180, 1060, 260, 190)], (255, 214, 120, 130), 50); L, d = F.capa()
    el(d, 104, 1050, 72, 20, (152, 32, 34), 8); ln(d, [(104, 1044), (104, 900), (170, 820)], INK, 20); ln(d, [(104, 1044), (104, 900), (170, 820)], GR, 9); pol(d, [(128, 800), (196, 766), (280, 880), (150, 916)], RO, 9)
    P = [(214, 1290), (262, 960), (560, 970), (566, 1300)]; pol(d, P, (254, 248, 230), 9); pol(d, [(262, 964), (558, 974), (559, 1032), (254, 1022)], TE, 6); tx(d, 408, 1000, 'RESUMEN', 42, CR)
    for i, y in enumerate((1066, 1110, 1154, 1198, 1242)): ln(d, [(262 - i * 5, y), (430, y + 3)], (150, 140, 124), 10); ln(d, [(478, y + 3), (538, y + 4)], RO if i == 2 else (150, 140, 124), 10)
    el(d, 508, 1156, 62, 34, None, 8); arco(d, 508, 1156, 58, 31, 0, 360, RO, 6)
    pol(d, [(20, 1150), (170, 1140), (186, 1310), (20, 1324)], (52, 62, 78), 9); pol(d, [(36, 1164), (158, 1156), (161, 1196), (36, 1204)], (170, 214, 180), 6); [el(d, 54 + i * 40, 1226 + j * 30, 12, 10, CR if i < 2 else AM, 4) for i in range(3) for j in range(3)]
    F.pegar(b, L); N.grano(b, 'mesa_resumen')
def telefono():
    b = Image.new('RGBA', (W, H), (150, 54, 58, 255)); L, d = F.capa()
    for x in range(40, W, 120):
        for y in range(40, 1040, 120): pol(d, [(x, y - 22), (x + 16, y), (x, y + 22), (x - 16, y)], (168, 70, 70), 0)
    rr(d, -20, 960, W + 20, 990, 2, CR, 7); piso(d, 990, (126, 78, 54), (108, 64, 44), .9); el(d, 320, 1290, 330, 52, TE, 8); el(d, 320, 1290, 270, 38, (70, 158, 150), 5)
    [rr(d, x, 1130, x + 26, 1296, 4, MO, 8) for x in (110, 470)]; rr(d, 60, 1090, 548, 1136, 10, MA, 9); el(d, 304, 1086, 200, 12, (150, 96, 54), 0)
    # telefono de disco
    pol(d, [(140, 1088), (186, 930), (400, 930), (446, 1088)], (40, 46, 62), 10); ln(d, [(164, 1060), (196, 950)], (92, 102, 124), 9); el(d, 293, 1014, 66, 62, CR, 9); [el(d, 293 + 42 * math.cos(math.radians(a)), 1014 + 40 * math.sin(math.radians(a)), 9, 9, INK, 0) for a in range(0, 330, 36)]; el(d, 293, 1014, 20, 19, AM, 6); [rr(d, x, 900, x + 26, 936, 4, (40, 46, 62), 8) for x in (212, 348)]
    ln(d, [(150, 846), (210, 800), (376, 800), (436, 846)], INK, 62); ln(d, [(150, 846), (210, 800), (376, 800), (436, 846)], (40, 46, 62), 44); [rr(d, x - 42, 834, x + 42, 888, 18, (40, 46, 62), 9) for x in (146, 440)]; ln(d, [(214, 794), (372, 794)], (92, 102, 124), 9)
    for s, x in ((-1, 70), (1, 516)): [ln(d, [(x, 790 + o), (x + s * 48, 770 + o * 1.5)], INK, 20) or ln(d, [(x, 790 + o), (x + s * 46, 770 + o * 1.5)], AM, 10) for o in (-26, 14, 52)]
    # anzuelo con tarjeta
    ln(d, [(640, 0), (640, 850)], INK, 9); ln(d, [(640, 0), (640, 850)], CR, 3); Q = [(640, 850), (640, 940)] + [(600 + 40 * math.cos(t), 940 + 44 * math.sin(t)) for t in [k * math.pi / 12 for k in range(13)]] + [(560, 912)]; ln(d, Q, INK, 24); ln(d, Q, GR, 11); pol(d, [(560, 896), (542, 930), (580, 926)], GR, 6)
    F.pegar(b, L); c = carta(330, 206, (34, 92, 150), (64, 128, 180)).rotate(-16, expand=True, resample=Image.BICUBIC); c = c.resize((int(c.width / S * .62), int(c.height / S * .62)), Image.LANCZOS); b.alpha_composite(c, (478, 950)); N.grano(b, 'telefono_anzuelo')
def banco():
    b = Image.open(F.B + 'runa_vereda.png').convert('RGBA').resize((W, H), Image.LANCZOS); brillo(b, [(330, 1262, 360, 26)], (40, 30, 50, 170), 12); L, d = F.capa(); PI, PO = (240, 224, 188), (216, 192, 146)
    rr(d, 24, 1210, 640, 1262, 4, PO, 9); rr(d, 50, 1168, 614, 1212, 4, PI, 9); rr(d, 76, 770, 588, 1168, 2, (222, 202, 160), 9)
    rr(d, 270, 900, 394, 1168, 8, (92, 58, 40), 9); ln(d, [(332, 904), (332, 1166)], INK, 7); [rr(d, x, 926, x + 30, 1060, 4, (160, 210, 216), 5) for x in (287, 347)]; [el(d, x, 1088, 6, 6, AM, 4) for x in (320, 344)]
    for x in (88, 196, 410, 518): rr(d, x, 800, x + 58, 1150, 4, PI, 8); [ln(d, [(x + k, 812), (x + k, 1138)], PO, 5) for k in (18, 32, 45)]; rr(d, x - 10, 782, x + 68, 808, 4, PI, 7); rr(d, x - 10, 1142, x + 68, 1168, 4, PI, 7)
    rr(d, 50, 700, 614, 782, 4, PI, 9); tx(d, 332, 742, 'BANCO', 62, (62, 52, 60)); pol(d, [(36, 702), (332, 566), (628, 702)], PI, 10); pol(d, [(116, 684), (332, 588), (548, 684)], PO, 6); el(d, 332, 646, 32, 32, AM, 7); tx(d, 332, 647, '$', 40, INK)
    F.pegar(b, L); N.grano(b, 'banco_esquina')
if __name__ == '__main__': [f() for k, f in dict(portada=portada, servidores=servidores, posnet=posnet, resumen=resumen, telefono=telefono, banco=banco).items() if len(sys.argv) < 2 or k in sys.argv[1:]]
