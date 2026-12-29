"""La casa de Pepita de noche, larga para poder caminar: 3240 x 1920. Escritorio y ventana (x 540), mesa con la silla vacía (1620) y puerta de calle (2700).
Uso: python3 pipeline/casa_pepita.py prueba.jpg. casa(abierta=0..1) es el fondo; escritorio() y mesa() van adelante de Pepita."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import calle_viento as C, carousel as K
from calle_viento import F, INK, CR, S, pol, rr, el, ln, trama, osc, maceta, RO, TE, AM, AZ, B
W, H, PI = 3240, 1920, 1300   # PI: donde la pared toca el piso
MAD, MAD2, PARED = (176, 112, 66), (140, 84, 50), (92, 142, 146)
ft = lambda k: ImageFont.truetype(K.FONTDIR + 'Inter-Black.otf', round(k * S))
def estrella(d, x, y, r, c): pol(d, [(x + r * (1 if i % 2 == 0 else .42) * math.sin(i * math.pi / 5), y - r * (1 if i % 2 == 0 else .42) * math.cos(i * math.pi / 5)) for i in range(10)], c, 4)
def ventana(im, L, d, x, y, w, h, r):   # noche con luna y cordillera nevada
    rr(d, x - 26, y - 26, x + w + 26, y + h + 26, 10, MAD, 8); rr(d, x, y, x + w, y + h, 4, (38, 58, 104), 7); d.rectangle([(x + 5) * S, (y + h * .5) * S, (x + w - 5) * S, (y + h - 5) * S], fill=(62, 84, 128)); el(d, x + w * .76, y + h * .22, 38, 38, (255, 240, 196), 5); el(d, x + w * .76 - 10, y + h * .22 - 8, 7, 7, (236, 214, 160), 0)
    for _ in range(26): a, b = r.uniform(x + 14, x + w - 14), r.uniform(y + 12, y + h * .5); abs(a - x - w * .76) > 60 and el(d, a, b, *(2 * [r.choice((2, 3, 4))]), (255, 244, 210), 0)
    b = y + h - 4; P = [(x + 4, b), (x + 4, y + h * .72), (x + w * .16, y + h * .58), (x + w * .26, y + h * .66), (x + w * .46, y + h * .40), (x + w * .62, y + h * .62), (x + w * .74, y + h * .54), (x + w - 4, y + h * .72), (x + w - 4, b)]; pol(d, P, (92, 96, 132), 6)
    for cx, cy, k in ((.46, .40, .10), (.16, .58, .06), (.74, .54, .06)): X, Y = x + w * cx, y + h * cy; pol(d, [(X, Y), (X + w * k, Y + h * k * 1.3), (X + w * k * .4, Y + h * k * 1.0), (X, Y + h * k * 1.6), (X - w * k * .4, Y + h * k), (X - w * k, Y + h * k * 1.3)], (236, 240, 246), 4)
    pol(d, [(x + 4, b), (x + 4, y + h * .86), (x + w * .4, y + h * .80), (x + w - 4, y + h * .88), (x + w - 4, b)], (58, 66, 100), 5)
    X, Y = x + w * .46, y + h * .845; el(d, X, Y, 6, 6, (255, 206, 92), 3); el(d, X + 24, Y + 6, 5, 5, (255, 206, 92), 3); el(d, X - 20, Y + 8, 5, 5, (255, 206, 92), 3)   # las lucecitas del campamento
    ln(d, [(x + w / 2, y), (x + w / 2, y + h)], INK, 18); ln(d, [(x + w / 2, y), (x + w / 2, y + h)], MAD, 8); ln(d, [(x, y + h * .5), (x + w, y + h * .5)], INK, 18); ln(d, [(x, y + h * .5), (x + w, y + h * .5)], MAD, 8)
    rr(d, x - 90, y - 62, x + w + 90, y - 44, 9, MAD2, 6)
    for g in (-1, 1):   # cortinas recogidas
        X = x - 60 if g < 0 else x + w + 60; pol(d, [(X, y - 48), (X - g * 120, y - 48), (X - g * 96, y + h * .3), (X - g * 26, y + h * .62), (X - g * 66, y + h + 36), (X, y + h + 40)], (214, 92, 96), 7); [ln(d, [(X - g * o, y - 40), (X - g * o * .6, y + h * .4), (X - g * (o * .3 + 6), y + h * .6)], (170, 62, 70), 5) for o in (28, 58, 88)]; rr(d, min(X - g * 40, X + g * 6), y + h * .60, max(X - g * 40, X + g * 6), y + h * .66, 6, AM, 5)
def cuadro(d, x, y, w, h, c): rr(d, x - w / 2 - 14, y - h / 2 - 14, x + w / 2 + 14, y + h / 2 + 14, 6, MAD, 7); rr(d, x - w / 2, y - h / 2, x + w / 2, y + h / 2, 3, c, 5)
def silla(d, x, y, k=1., c=TE):   # respaldo de frente; y: patas en el piso
    for o in (-62, 62): ln(d, [(x + o * k, y), (x + o * k, y - 420 * k)], INK, 28); ln(d, [(x + o * k, y), (x + o * k, y - 420 * k)], c, 15)
    [rr(d, x + o * k - 14, y - 440 * k, x + o * k + 14, y - 412 * k, 9, c, 6) for o in (-62, 62)]
    for o in (400, 330, 260): rr(d, x - 66 * k, y - o * k, x + 66 * k, y - (o - 40) * k, 9, c, 6)
    rr(d, x - 88 * k, y - 196 * k, x + 88 * k, y - 160 * k, 10, osc(c, .84), 7)
def puerta(d, x, y, w, h, ab):
    rr(d, x - 30, y - h - 30, x + w + 30, y + 4, 8, MAD2, 8); rr(d, x, y - h, x + w, y, 2, (255, 222, 150) if ab else (40, 50, 80), 6); q = 1 - .80 * ab; X = x + w * q; k = 26 * ab
    pol(d, [(x, y - h), (X, y - h - k), (X, y + k), (x, y)], (190, 74, 62), 8)
    for a, b in ((.07, .44), (.52, .93)): u, v = x + w * q * .15, x + w * q * .85; s = lambda z, yy: yy + (yy - (y - h / 2)) * (2 * k / h) * (z - x) / (w * q); pol(d, [(u, s(u, y - h + a * h)), (v, s(v, y - h + a * h)), (v, s(v, y - h + b * h)), (u, s(u, y - h + b * h))], (160, 56, 48), 5)
    el(d, X - 24 * q - 6, y - h * .47, 11 * q + 3, 12, AM, 5)
def casa(ab=0.):
    im = Image.new('RGBA', (W, H)); r = random.Random(7); L, d = F.capa(); d.rectangle([0, 0, W * S, PI * S], fill=PARED)
    for x in range(0, W, 120):   # empapelado a rayas con pepitas
        d.rectangle([x * S, 0, (x + 60) * S, PI * S], fill=osc(PARED, .93)); [pol(d, [(x + 30 + 60 * (j % 2) - 10, y), (x + 30 + 60 * (j % 2), y - 12), (x + 30 + 60 * (j % 2) + 11, y - 2), (x + 30 + 60 * (j % 2) + 2, y + 11)], (150, 176, 150), 0) for j, y in enumerate(range(90, 1100, 128))]
    trama(d, 0, 20, W, 1080, osc(PARED, .84), 360, r); rr(d, -10, 1080, W + 10, PI, 2, (206, 176, 132), 7); [ln(d, [(x, 1090), (x, PI - 40)], (170, 138, 98), 5) for x in range(40, W, 80)]; rr(d, -10, 1066, W + 10, 1092, 4, MAD, 7); rr(d, -10, PI - 44, W + 10, PI + 4, 4, MAD, 7)
    pol(d, [(-10, PI + 4), (W + 10, PI + 4), (W + 10, H + 10), (-10, H + 10)], (190, 128, 80), 7); ys = [PI + 4 + (H - PI) * (i / 6) ** 1.25 for i in range(7)]
    for a, b in zip(ys, ys[1:]):
        ln(d, [(0, a), (W, a)], (140, 86, 52), 6); x = r.uniform(0, 300)
        while x < W: ln(d, [(x, a), (x, b)], (140, 86, 52), 5); x += r.uniform(300, 560)
    trama(d, 0, PI + 30, W, H, (164, 104, 62), 420, r, 4, 60, 3)
    ventana(im, L, d, 330, 470, 430, 480, r)
    cuadro(d, 1010, 640, 170, 210, (250, 226, 160)); pol(d, [(966, 640), (984, 612), (1036, 610), (1058, 644), (1040, 684), (980, 686)], (244, 186, 56), 5); [ln(d, [(974 + 9 * t, 672 - 5 * t + (-1) ** t * 8) for t in range(8)], (226, 156, 40), 4)]; pol(d, [(966, 616), (976, 578), (1010, 562), (1044, 576), (1056, 614)], (80, 128, 176), 5); el(d, 1010, 592, 9, 9, (255, 244, 190), 4)
    for o in (-15, 15): el(d, 1010 + o, 640, 4, 6, INK, 0); ln(d, [(1010 + o, 686), (1010 + o * 1.3, 706)], INK, 6); ln(d, [(1010 + o * 3, 650), (1010 + o * 4.6, 632)], INK, 6)
    ln(d, [(996 + 4 * t, 658 + 8 * math.sin(math.pi * t / 7)) for t in range(8)], INK, 5); d.text((1010 * S, 727 * S), 'PAPÁ', font=ft(26), fill=RO, anchor='mm')
    # comedor: lámpara, almanaque con los días tachados y guirnalda
    ln(d, [(1620, -10), (1620, 330)], INK, 10); pol(d, [(1560, 330), (1680, 330), (1760, 440), (1480, 440)], RO, 8); el(d, 1620, 446, 34, 24, (255, 240, 180), 6)
    rr(d, 1960, 560, 2180, 840, 8, CR, 7); rr(d, 1960, 560, 2180, 628, 8, RO, 7); d.text((2070 * S, 595 * S), 'TURNO DE PAPÁ', font=ft(23), fill=CR, anchor='mm')
    for i in range(14):
        x, y = 1996 + i % 5 * 37, 668 + i // 5 * 54; rr(d, x - 14, y - 18, x + 14, y + 18, 3, (240, 224, 190), 3)
        if i < 13: ln(d, [(x - 10, y - 12), (x + 10, y + 12)], RO, 5); ln(d, [(x + 10, y - 12), (x - 10, y + 12)], RO, 5)
        else: estrella(d, x, y, 15, AM)
    puerta(d, 2560, PI + 20, 330, 760, ab); rr(d, 2520, PI + 24, 2930, PI + 66, 8, TE, 7); d.text((2725 * S, (PI + 45) * S), 'BIENVENIDO', font=ft(28), fill=CR, anchor='mm')
    rr(d, 3010, 700, 3200, 726, 6, MAD, 6); [(ln(d, [(x, 726), (x, 756)], INK, 9), el(d, x, 758, 9, 9, AM, 4)) for x in (3050, 3110, 3165)]; maceta(d, 2400, PI + 50, r, 1.3)
    F.pegar(im, L); return im
def escritorio():   # va ADELANTE de Pepita. Tapa: y 1338
    im = Image.new('RGBA', (W, H)); L, d = F.capa(); r = random.Random(4); pol(d, [(130, 1338), (930, 1338), (980, 1412), (80, 1412)], (206, 140, 86), 8); trama(d, 150, 1350, 920, 1404, (180, 116, 68), 40, r, 4, 60, 3); rr(d, 70, 1410, 990, 1446, 6, MAD, 8); rr(d, 100, 1446, 960, 1660, 4, osc(MAD, .9), 8)
    for x in (130, 690): rr(d, x, 1470, x + 240, 1560, 8, MAD, 6); el(d, x + 120, 1515, 14, 14, AM, 5)
    pol(d, [(400, 1348), (640, 1348), (664, 1402), (376, 1402)], (255, 248, 228), 6); [ln(d, [(418 - i * 6, 1360 + i * 13), (600 - i * 50, 1360 + i * 13)], (70, 90, 140), 5) for i in range(3)]
    # velador y vaso con lápices
    ln(d, [(850, 1376), (850, 1236)], INK, 20); ln(d, [(850, 1376), (850, 1236)], AM, 9); el(d, 850, 1380, 52, 15, AM, 7); pol(d, [(806, 1130), (894, 1130), (936, 1244), (764, 1244)], (255, 226, 150), 8)
    for o, c in ((-20, RO), (0, AZ), (18, TE)): ln(d, [(196 + o, 1330), (190 + o * 1.7, 1252)], INK, 17); ln(d, [(196 + o, 1330), (190 + o * 1.7, 1254)], c, 9)
    rr(d, 160, 1300, 232, 1392, 8, (120, 168, 190), 7); F.pegar(im, L); return im
def cascote(d, x, y):   # el casco azul de papá, colgado del respaldo
    pol(d, [(x - 82, y)] + [(x + 82 * math.cos(math.pi - math.pi * t / 14), y - 92 * math.sin(math.pi * t / 14)) for t in range(15)] + [(x + 82, y)], (72, 118, 176), 8); pol(d, [(x - 20, y - 6), (x - 16, y - 100), (x + 16, y - 100), (x + 20, y - 6)], (96, 144, 200), 6); rr(d, x - 104, y - 12, x + 104, y + 14, 12, (72, 118, 176), 8); rr(d, x - 24, y - 66, x + 24, y - 24, 8, (90, 84, 86), 6); el(d, x, y - 45, 15, 15, (255, 240, 180), 5)
def mesa(llena=False):   # mesa del comedor con la silla vacía atrás, del lado derecho
    im = Image.new('RGBA', (W, H)); L, d = F.capa(); silla(d, 1870, 1520, 1.12); llena and cascote(d, 1870, 1056); ln(d, [(1700, 1420), (1700, 1660)], INK, 40); ln(d, [(1700, 1420), (1700, 1660)], MAD, 26); ln(d, [(2090, 1420), (2090, 1660)], INK, 40); ln(d, [(2090, 1420), (2090, 1660)], MAD, 26); [rr(d, x - 22, 1652, x + 22, 1672, 6, MAD2, 6) for x in (1700, 2090)]; pol(d, [(1680, 1300), (2110, 1300), (2160, 1392), (1630, 1392)], CR, 8)
    pol(d, [(1630, 1392), (2160, 1392), (2160, 1450)] + [(2160 - 53 * i, 1450 + (22 if i % 2 else 0)) for i in range(11)] + [(1630, 1450)], (240, 218, 176), 7); [ln(d, [(1650 + i * 62, 1396), (1650 + i * 62, 1446)], RO, 11) for i in range(9)]
    el(d, 1880, 1344, 82, 22, (250, 250, 246), 7); el(d, 1880, 1342, 50, 12, (226, 232, 232), 4); llena and (el(d, 1880, 1330, 52, 20, (214, 120, 60), 5), [ln(d, [(1862 + o + 7 * math.sin(t), 1300 - t * 7) for t in range(9)], (250, 244, 226), 6) for o in (0, 34)]); ln(d, [(1772, 1362), (1784, 1326)], INK, 9); ln(d, [(1980, 1362), (1972, 1326)], INK, 9); rr(d, 2030, 1286, 2070, 1354, 6, (150, 196, 206), 6); F.pegar(im, L); return im
def luz(im, x, y, rx, ry, c=(255, 214, 130), a=120): Z = Image.new('RGBA', im.size, c + (0,)); m = Image.new('L', im.size, 0); ImageDraw.Draw(m).ellipse([x - rx, y - ry, x + rx, y + ry], fill=a); Z.putalpha(m.filter(ImageFilter.GaussianBlur(rx * .32))); im.alpha_composite(Z)
if __name__ == '__main__':
    from multiprocessing import Pool
    with Pool(3) as p: a, b, c = [q.get() for q in (p.apply_async(casa), p.apply_async(escritorio), p.apply_async(mesa))]
    a.alpha_composite(b); a.alpha_composite(c); a.convert('RGB').resize((1620, 960), Image.LANCZOS).save(sys.argv[1], quality=90)
