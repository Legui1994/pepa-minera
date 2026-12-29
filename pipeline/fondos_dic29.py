"""Fondos: link_anzuelo (pagina falsa), viento_sur (tendedero y alamos doblados) y celular_cv (CV desde el celular)."""
import math, os, random, sys
from multiprocessing import Pool
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import navidad as N, fondos_dic25 as F, fondos_dic26 as G
from fondos_dic25 import B, INK, CR, S, W, H, pol, rr, el, ln, brillo
from fondos_oficios import tx, RO, TE, AM, AZ, GR
def trazo(d, P, c, w, b=9): ln(d, P, INK, w + b); [el(d, *p, (w + b) / 2, (w + b) / 2, INK, 0) for p in (P[0], P[-1])]; ln(d, P, c, w); [el(d, *p, w / 2, w / 2, c, 0) for p in (P[0], P[-1])]
def celu(d, x0, y0, x1, y1, pant):
    rr(d, x0, y0, x1, y1, 44, (58, 54, 66), 9); rr(d, x0 + 20, y0 + 44, x1 - 20, y1 - 46, 14, pant, 6); rr(d, (x0 + x1) / 2 - 34, y0 + 18, (x0 + x1) / 2 + 34, y0 + 30, 6, GR, 3); el(d, (x0 + x1) / 2, y1 - 23, 13, 13, GR, 4)
def anzuelo():
    b = Image.new('RGBA', (W, H), (48, 74, 110, 255)); L, d = F.capa()
    for x in range(0, W, 108): d.rectangle([x * S, 0, (x + 54) * S, 1010 * S], fill=(56, 86, 124))
    d.rectangle([0, 1010 * S, W * S, H * S], fill=(132, 84, 58)); rr(d, -10, 996, 1090, 1024, 2, CR, 5)
    for y in (1090, 1180, 1290): ln(d, [(0, y), (W, y)], (104, 64, 46), 5)
    for i in range(12): x = (i * 211) % W; y = (1026, 1092, 1182)[i % 3]; ln(d, [(x, y), (x - 8, y + (62, 86, 106)[i % 3])], (104, 64, 46), 5)
    F.pegar(b, L); brillo(b, [(300, 1246, 250, 30)], (20, 12, 12, 180), 14); L, d = F.capa()
    celu(d, 130, 716, 456, 1246, (246, 240, 224)); rr(d, 162, 776, 424, 830, 24, (252, 214, 206), 6); tx(d, 304, 803, 'cidi.uno', 36, RO); el(d, 186, 803, 9, 9, RO, 3)
    pol(d, [(214, 930), (214, 1018), (372, 1018), (372, 930)], (242, 206, 150), 7); pol(d, [(192, 936), (293, 852), (394, 936)], RO, 7); rr(d, 272, 960, 314, 1018, 3, AZ, 5); rr(d, 226, 950, 256, 980, 3, (150, 206, 214), 4); rr(d, 330, 950, 360, 980, 3, (150, 206, 214), 4)
    rr(d, 172, 1050, 414, 1122, 20, (60, 156, 92), 7); tx(d, 293, 1087, 'ANOTATE', 40, CR)
    for y, w in ((1146, 210), (1170, 150)): ln(d, [(188, y), (188 + w, y)], (180, 170, 154), 8)
    # cana y anzuelo que engancha el boton
    trazo(d, [(-20, 700), (90, 672), (500, 690)], (176, 116, 66), 11); el(d, 500, 690, 13, 13, AM, 5); ln(d, [(500, 690), (500, 960)], CR, 5)
    el(d, 500, 972, 14, 14, GR, 6)
    A = [(500, 984), (500, 1090)] + [(500 - 46 + 46 * math.cos(math.radians(a)), 1090 + 52 * math.sin(math.radians(a))) for a in range(0, 181, 9)] + [(408, 1070)]
    trazo(d, A, (206, 212, 218), 13, 11); pol(d, [(408, 1040), (394, 1082), (436, 1078)], (206, 212, 218), 6)
    pol(d, [(88, 940), (164, 1080), (12, 1080)], AM, 9); rr(d, 80, 984, 96, 1036, 7, INK, 0); el(d, 88, 1056, 9, 9, INK, 0)
    F.pegar(b, L); N.grano(b, 'link_anzuelo')
def viento():
    hy = 720; b = G.cielo(hy); b = Image.alpha_composite(b, Image.new('RGBA', (W, H), (176, 128, 78, 84))); L, d = F.capa(); r = random.Random(8)
    pol(d, [(-20, hy), (1100, hy), (1100, 1400), (-20, 1400)], (198, 154, 102), 6)
    for _ in range(260): x, y = r.uniform(0, W), r.uniform(hy + 14, H); ln(d, [(x, y), (x + r.uniform(10, 34), y - 2)], r.choice(((172, 128, 82), (222, 184, 132))), 4)
    F.pegar(b, L); brillo(b, [(r.uniform(0, W), r.uniform(740, 930), r.uniform(120, 220), r.uniform(18, 38)) for _ in range(9)], (232, 200, 150, 120), 26); L, d = F.capa()
    for bx, h, k in ((60, 420, 1), (958, 380, .9)):   # alamos doblados
        P = [(bx + 150 * k * (u / 20) ** 2, 1010 - h * u / 20) for u in range(21)]; trazo(d, P[:9], (120, 80, 52), 17)
        I, D = [], []
        for u, (x, y) in enumerate(P[4:]): w = 58 * k * math.sin(math.pi * min(1, (u + 1.2) / 17.5)) ** .7; I.append((x - w, y + 6)); D.append((x + w + 9 * (u % 2), y + 12 * (u % 2)))
        pol(d, I + [(P[-1][0] + 34, P[-1][1] - 16)] + D[::-1], (62, 112, 58), 7)
        for u in range(6, 19, 3): x, y = P[u]; ln(d, [(x - 24, y + 14), (x + 10, y - 2), (x + 34, y - 6)], (92, 146, 74), 6)
    # tendedero
    for x in (40, 600): trazo(d, [(x, 1206), (x, 850)], (150, 96, 58), 15); trazo(d, [(x - 34, 868), (x + 34, 868)], (150, 96, 58), 11)
    c = lambda x: 868 + 34 * math.sin(math.pi * (x - 40) / 560); ln(d, [(x, c(x)) for x in range(40, 601, 10)], INK, 6)
    def tela(x0, x1, l, col, kx=70):   # tela que vuela hacia la derecha
        n = 14; f = lambda u, v: (x0 + (x1 - x0) * u + kx * v + 7 * math.sin(6 * v + 5 * u), c(x0 + (x1 - x0) * u) + l * v * (1 - .12 * u) + 11 * v * math.sin(7 * u + 2 * v)); return f, n
    f, n = tela(74, 210, 210, None, 96); P = [f(i / n, 0) for i in range(n + 1)] + [f(1, i / n) for i in range(n + 1)] + [f(1 - i / n, 1) for i in range(n + 1)] + [f(0, 1 - i / n) for i in range(n + 1)]; pol(d, P, CR, 7)
    for v in (.2, .45, .7, .92): ln(d, [f(i / n, v) for i in range(1, n)], RO, 13)
    f, n = tela(256, 372, 150, None, 72); Q = [(-.02, 0), (.3, 0), (.5, .12), (.7, 0), (1.02, 0), (1.42, .32), (1.2, .55), (1, .4), (1, 1), (.75, 1.03), (.5, .98), (.25, 1.03), (0, 1), (0, .4), (-.2, .55), (-.42, .32)]; pol(d, [f(*z) for z in Q], TE, 7); ln(d, [f(.05, .62), f(.5, .58), f(.95, .62)], AM, 13)
    f, n = tela(430, 520, 170, None, 84); pol(d, [f(*z) for z in ((0, 0), (1, 0), (1.12, .5), (1.2, 1), (.72, 1.02), (.56, .42), (.4, 1.03), (-.1, 1), (-.04, .5))], AZ, 7); ln(d, [f(0, .1), f(1, .1)], AM, 9)
    for x in (80, 204, 262, 366, 436, 514): rr(d, x - 6, c(x) - 17, x + 6, c(x) + 17, 3, AM, 4)
    # silla que rueda
    t = math.radians(24); g = lambda x, y: (250 + x * math.cos(t) - y * math.sin(t), 1190 + x * math.sin(t) + y * math.cos(t))
    for p, s in (((-52, 0), (-64, 66)), ((52, 0), (64, 66)), ((-34, 0), (-38, 58)), ((34, 0), (38, 58))): trazo(d, [g(*p), g(*s)], (238, 236, 228), 9, 8)
    pol(d, [g(-60, -14), g(60, -14), g(66, 10), g(-66, 10)], (238, 236, 228), 7); pol(d, [g(-60, -14), g(-52, -112), g(-30, -126), g(30, -126), g(52, -112), g(60, -14)], (238, 236, 228), 7); [ln(d, [g(o, -106), g(o, -34)], (170, 164, 156), 8) for o in (-24, 0, 24)]
    el(d, 250, 1290, 92, 9, (160, 116, 74), 0)
    def soplo(x, y, l, rr_=25):
        P = [(x + l * i / 20, y + 8 * math.sin(i / 3)) for i in range(21)]; X, Y = P[-1]; P += [(X + rr_ * (1 - a / 420) * math.sin(math.radians(a)), Y - rr_ + rr_ * (1 - a / 420) * math.cos(math.radians(a))) for a in range(0, 300, 12)]; trazo(d, P, CR, 9, 8)
    soplo(300, 780, 210); soplo(20, 1130, 120, 20); soplo(420, 1236, 160, 22)
    for _ in range(22):
        x, y, a = r.uniform(20, W - 20), r.uniform(700, 1310), r.uniform(-.5, .5); u, v = math.cos(a), math.sin(a); pol(d, [(x - 15 * u, y - 15 * v), (x - 8 * v, y + 8 * u), (x + 15 * u, y + 15 * v), (x + 8 * v, y - 8 * u)], r.choice(((214, 130, 52), (150, 150, 62), (190, 96, 48))), 4)
    F.pegar(b, L); N.grano(b, 'viento_sur')
def cv():
    b = Image.open(B + 'living_casa.png').convert('RGB').resize((W, H), Image.LANCZOS).convert('RGBA'); brillo(b, [(250, 1238, 230, 28)], (30, 18, 14, 180), 14); L, d = F.capa()
    celu(d, 96, 800, 410, 1240, (150, 206, 214)); rr(d, 140, 1096, 366, 1164, 20, (60, 156, 92), 7); tx(d, 253, 1131, 'ENVIAR', 40, CR)
    # hoja que sale de la pantalla
    rr(d, 134, 712, 372, 1070, 8, (252, 248, 236), 8); rr(d, 156, 736, 236, 826, 8, AM, 6); el(d, 196, 768, 18, 19, (242, 196, 150), 5); d.pieslice([168 * S, 790 * S, 224 * S, 862 * S], 180, 360, fill=TE, outline=INK, width=5 * S); d.pieslice([174 * S, 742 * S, 218 * S, 786 * S], 180, 360, fill=RO, outline=INK, width=5 * S)
    tx(d, 304, 760, 'MI CV', 32, INK)
    for y, w in ((796, 94), (818, 70)): ln(d, [(258, y), (258 + w, y)], (150, 140, 130), 8)
    for y0, c in ((858, RO), (930, AZ), (1002, TE)): rr(d, 156, y0 - 11, 246, y0 + 9, 6, c, 4); [ln(d, [(156, y0 + v), (156 + w, y0 + v)], (150, 140, 130), 8) for v, w in ((26, 190), (44, 140))]
    # avion de papel
    T = [(420 + 150 * math.sin(u / 13), 1030 - 14 * u) for u in range(0, 19)]
    for i in range(0, 18, 2): ln(d, [T[i], T[i + 1]], INK, 13); ln(d, [T[i], T[i + 1]], CR, 6)
    pol(d, [(452, 726), (648, 640), (560, 792)], (252, 248, 236), 8); pol(d, [(452, 726), (648, 640), (508, 752)], (226, 220, 204), 7); pol(d, [(508, 752), (648, 640), (520, 806)], (200, 192, 178), 7)
    F.pegar(b, L); N.grano(b, 'celular_cv')
def uno(n): globals()[n]()
if __name__ == '__main__':
    with Pool(3) as p: p.map(uno, sys.argv[1:] or ['anzuelo', 'viento', 'cv'])
