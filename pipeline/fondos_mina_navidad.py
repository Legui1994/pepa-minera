"""Fondos de la Navidad en la mina: campamento_navidad, comedor_navidad (cena de mineros) y mesa_casa (el lugar guardado)."""
import math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import navidad as N, pirquin as p
R = p.R + 'assets/backgrounds/'; W, H = 1080, 1920; CR = p.CR; INK = p.INK; p.S = S = 2; el, rr, pol, tr, bez, q, luz = p.el, p.rr, p.pol, p.tr, p.bez, p.q, p.luz
# 1) campamento con arbol y guirnaldas
b = Image.open(R + 'campamento_noche.png').convert('RGBA'); w, h = b.size
P = N.guirnalda(b, -20, 610, 400, 640, 60, 9, 11) + N.guirnalda(b, 400, 640, 740, 640, 50, 8, 11) + N.guirnalda(b, 740, 640, 1100, 600, 60, 8, 11); N.luces(b, P); N.arbol(b, 540, 1010, 430); b.convert('RGB').save(R + 'campamento_navidad.png')
def fin(L, n, luces=(), caja=None):
    im = L.convert('RGB').resize((W, H), Image.LANCZOS).convert('RGBA')
    for c, k, r in luces: luz(im, c, k, r)
    return im
def guardar(im, n): p.grano(im, 6, 14).convert('RGB').save(R + n + '.png')
def pared(d, c1, c2, piso):
    d.rectangle([0, 0, W * S, H * S], fill=c1); [d.rectangle([x * S, 0, (x + 6) * S, piso * S], fill=c2) for x in range(0, W, 120)]
    d.rectangle([0, piso * S, W * S, H * S], fill=(150, 96, 62)); [d.line(q([(0, y), (W, y)]), fill=(116, 70, 44), width=5 * S) for y in (piso + 40, piso + 110, piso + 210, piso + 350, piso + 520)]; rr(d, -20, piso - 34, W + 20, piso + 8, 4, (240, 222, 186), 7)
def ventana(d, x0, y0, x1, y1, seed):
    r = random.Random(seed); rr(d, x0 - 22, y0 - 22, x1 + 22, y1 + 22, 12, (240, 222, 186)); rr(d, x0, y0, x1, y1, 4, (28, 36, 84)); w = x1 - x0; h = y1 - y0
    [el(d, r.uniform(x0 + 12, x1 - 12), r.uniform(y0 + 12, y0 + h * .5), 2.6, 2.6, (250, 246, 220), 0) for _ in range(28)]
    for a, t, k in ((.3, .42, .30), (.72, .30, .30)):
        cx, top = x0 + w * a, y0 + h * t; hw = w * k; pol(d, [(cx - hw, y1 - 4), (cx, top), (cx + hw, y1 - 4)], (62, 58, 98), 5); pol(d, [(cx - hw * .34, top + (y1 - top) * .34), (cx, top), (cx + hw * .34, top + (y1 - top) * .34), (cx + hw * .12, top + (y1 - top) * .26), (cx, top + (y1 - top) * .4), (cx - hw * .14, top + (y1 - top) * .27)], (214, 222, 242), 4)
    d.line(q([((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)]), fill=(240, 222, 186), width=14 * S)
def plato(d, x, y, k, s=1.):
    el(d, x, y, 84 * s, 26 * s, (250, 244, 232), 6)
    if k == 'pollo': el(d, x, y - 26 * s, 54 * s, 32 * s, (206, 122, 58), 6); el(d, x - 16 * s, y - 38 * s, 16 * s, 7 * s, (236, 164, 92), 0); tr(d, [(x + 46 * s, y - 34 * s), (x + 78 * s, y - 52 * s)], 14 * s); tr(d, [(x + 46 * s, y - 34 * s), (x + 78 * s, y - 52 * s)], 7 * s, CR)
    elif k == 'pan': pol(d, bez([(x - 50 * s, y - 4), (x - 60 * s, y - 84 * s), (x + 60 * s, y - 84 * s), (x + 50 * s, y - 4)]), (190, 110, 56), 6); pol(d, bez([(x - 52 * s, y - 42 * s), (x - 40 * s, y - 84 * s), (x + 40 * s, y - 84 * s), (x + 52 * s, y - 42 * s)]), (252, 244, 230), 5); [el(d, x + o * s, y - 60 * s + abs(o) * .3, 6 * s, 6 * s, c, 0) for o, c in ((-22, (206, 48, 42)), (0, (60, 140, 90)), (22, (206, 48, 42)))]
    elif k == 'ens': [el(d, x + o * s, y - 14 * s - u * s, 20 * s, 14 * s, c, 4) for o, u, c in ((-34, 0, (92, 158, 84)), (34, 0, (92, 158, 84)), (-10, 12, (214, 70, 54)), (16, 14, (246, 206, 100)))]
def vaso(d, x, y, c=(236, 178, 72), s=1.): rr(d, x - 17 * s, y - 62 * s, x + 17 * s, y, 6, (226, 238, 240), 5); rr(d, x - 13 * s, y - 40 * s, x + 13 * s, y - 4, 4, c, 0)
def mesa(d, y, alto, mantel=(196, 50, 46), x0=-30, x1=W + 30):
    rr(d, x0, y, x1, y + alto, 16, mantel); [pol(d, [(x, y + alto - 44), (x + 45, y + alto + 18), (x + 90, y + alto - 44)], CR, 5) for x in range(x0, x1, 90)]; rr(d, x0 - 6, y - 14, x1 + 6, y + 30, 12, CR, 7)
def minero(d, x, y, casco, gorro=False, piel=(196, 134, 92), pelo=(56, 38, 32), s=1.):
    """Minero de espaldas, sentado: chaleco reflectivo y casco."""
    pol(d, bez([(x - 118 * s, y + 250 * s), (x - 130 * s, y + 40 * s), (x - 60 * s, y + 14 * s), (x, y + 14 * s)]) + bez([(x, y + 14 * s), (x + 60 * s, y + 14 * s), (x + 130 * s, y + 40 * s), (x + 118 * s, y + 250 * s)]), (236, 122, 44), 8)
    for o in (-52, 52): d.line(q([(x + o * s, y + 30 * s), (x + o * s, y + 250 * s)]), fill=(250, 236, 150), width=int(17 * s * S))
    d.line(q([(x - 116 * s, y + 160 * s), (x + 116 * s, y + 160 * s)]), fill=(250, 236, 150), width=int(17 * s * S)); rr(d, x - 26 * s, y - 20 * s, x + 26 * s, y + 34 * s, 12, piel, 6)
    for k in (-1, 1): el(d, x + k * 66 * s, y - 60 * s, 13 * s, 19 * s, piel, 6)
    el(d, x, y - 66 * s, 66 * s, 72 * s, pelo, 7)
    if gorro: pol(d, bez([(x - 70 * s, y - 92 * s), (x - 60 * s, y - 210 * s), (x + 40 * s, y - 220 * s), (x + 104 * s, y - 118 * s)]) + bez([(x + 104 * s, y - 118 * s), (x + 80 * s, y - 130 * s), (x + 74 * s, y - 120 * s), (x + 70 * s, y - 92 * s)]), (206, 48, 42), 7); rr(d, x - 80 * s, y - 112 * s, x + 80 * s, y - 72 * s, 20 * s, CR, 7); el(d, x + 108 * s, y - 104 * s, 21 * s, 21 * s, CR, 7)
    else: pol(d, bez([(x - 76 * s, y - 82 * s), (x - 76 * s, y - 178 * s), (x + 76 * s, y - 178 * s), (x + 76 * s, y - 82 * s)]), casco, 7); rr(d, x - 88 * s, y - 94 * s, x + 88 * s, y - 72 * s, 11 * s, casco, 7); d.line(q(bez([(x - 44 * s, y - 112 * s), (x - 40 * s, y - 138 * s), (x - 22 * s, y - 148 * s), (x - 4 * s, y - 150 * s)])), fill=(255, 250, 235), width=int(8 * s * S))
if __name__ == '__main__':
    # 2) comedor de la mina: la mesa larga adelante, los compañeros de espaldas
    L, d = p.lienzo(W, H); pared(d, (206, 150, 96), (190, 134, 82), 1120); ventana(d, 90, 590, 430, 900, 3); ventana(d, 650, 590, 990, 900, 8); mesa(d, 1410, 190); [plato(d, x, 1416, k, 1.05) for x, k in ((160, 'ens'), (400, 'pollo'), (660, 'pan'), (900, 'pollo'))]; [vaso(d, x, 1420, c) for x, c in ((282, (236, 178, 72)), (532, (190, 60, 70)), (780, (236, 178, 72)), (1010, (190, 60, 70)))]
    im = fin(L, '', [([100, 380, 980, 1300], (255, 226, 150, 80), 150)]); N.luces(im, N.guirnalda(im, -20, 470, 540, 470, 60, 11, 12) + N.guirnalda(im, 540, 470, 1100, 470, 60, 11, 12)); L, d = p.lienzo(W, H)
    [minero(d, x, 1750, c, g, pi, pe, 1.0) for x, c, g, pi, pe in ((130, (250, 240, 218), False, (206, 146, 104), (56, 38, 32)), (400, None, True, (172, 112, 76), (40, 28, 26)), (680, (246, 196, 60), False, (222, 164, 122), (110, 66, 40)), (950, None, True, (196, 134, 92), (56, 38, 32)))]
    im.alpha_composite(L.resize((W, H), Image.LANCZOS)); guardar(im, 'comedor_navidad')
    # 3) la mesa de casa, con un lugar guardado
    L, d = p.lienzo(W, H); pared(d, (120, 78, 92), (108, 68, 82), 1180); ventana(d, 120, 560, 420, 860, 5); rr(d, 640, 560, 940, 800, 12, (232, 176, 84)); rr(d, 664, 584, 916, 776, 4, (150, 206, 214), 5); [(el(d, x, 684, 35 * k, 38 * k, pe, 5), el(d, x, 696, 28 * k, 29 * k, (222, 164, 122), 0), [el(d, x + o * k, 692, 3.4, 4.4, INK, 0) for o in (-10, 10)], tr(d, bez([(x - 11 * k, 704), (x - 5 * k, 713), (x + 5 * k, 713), (x + 11 * k, 704)], 10), 4), rr(d, x - 44 * k, 722, x + 44 * k, 776, 10, c, 5)) for x, k, c, pe in ((720, 1, (62, 132, 140), (56, 38, 32)), (790, 1, (206, 80, 66), (120, 66, 40)), (856, .78, (240, 190, 80), (84, 52, 36)))]
    rr(d, 390, 930, 690, 1420, 30, (150, 92, 56)); [rr(d, x, 990, x + 34, 1330, 10, (110, 64, 42)) for x in (440, 523, 606)]   # la silla vacia
    pol(d, bez([(420, 930), (420, 830), (560, 820), (580, 930)]), (250, 238, 212), 7); rr(d, 402, 914, 610, 940, 12, (250, 238, 212), 7)   # el casco colgado en la silla
    mesa(d, 1420, 200); plato(d, 540, 1432, '', 1.35); el(d, 540, 1430, 62, 17, (226, 218, 204), 4); [d.line(q([(x, 1412), (x, 1460)]), fill=INK, width=8 * S) for x in (402, 680)]; vaso(d, 740, 1430); plato(d, 930, 1440, 'pollo', 1.15)
    im = fin(L, '', [([280, 760, 800, 1560], (255, 220, 130, 62), 120)]); N.luces(im, N.guirnalda(im, -20, 440, 540, 440, 70, 11, 12) + N.guirnalda(im, 540, 440, 1100, 440, 70, 11, 12)); guardar(im, 'mesa_casa')
