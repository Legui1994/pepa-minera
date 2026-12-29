"""Calle de barrio sanjuanina un día de viento sur, larga para poder correr: 3240 x 1920. Capas separadas para dar profundidad: cielo (atrás), calle (casas, árboles, vereda y acequia).
Uso: python3 pipeline/calle_viento.py  -> assets/backgrounds/calle_viento.png y calle_viento_cielo.png. Los objetos que vuelan se dibujan aparte (vuelan())."""
import math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import navidad as N, fondos_dic25 as F, carousel as K
from fondos_dic25 import B, INK, CR, S, pol, rr, el, ln
W, H = 3240, 1920; F.W, F.H = W, H; HB = 1190; V0, V1, A1 = 1190, 1560, 1690   # pie de las casas, vereda, acequia
FASE = 0.   # momento del flameo (ropa y toldo), en radianes
RO, TE, AM, AZ, GR = (206, 60, 48), (44, 140, 132), (244, 190, 70), (56, 112, 168), (150, 150, 152)
osc = lambda c, k: tuple(int(v * k) for v in c)
def trama(d, x0, y0, x1, y1, c, n, r, w=3, dx=26, dy=20):   # rayitas de lápiz, como en la roca de Pepa
    for _ in range(n): x, y = r.uniform(x0, x1 - dx), r.uniform(y0 + dy, y1); ln(d, [(x, y), (x + dx, y - dy)], c, w)
def ventana(d, x, y, w, h, marco, reja=True, r=None):
    rr(d, x - 14, y - 14, x + w + 14, y + h + 14, 8, marco, 7); rr(d, x, y, x + w, y + h, 4, (88, 132, 150), 6); d.polygon(F.q([(x + 5, y + h * .62), (x + w * .55, y + 5), (x + w * .82, y + 5), (x + 5, y + h * .93)]), fill=(134, 178, 188)); pol(d, [(x + 4, y + 4), (x + w * .34, y + 4), (x + w * .24, y + h * .45), (x + 4, y + h * .8)], (250, 236, 206), 4)
    if reja: [ln(d, [(x + w * i / 5, y - 4), (x + w * i / 5, y + h + 4)], INK, 5) for i in range(1, 5)]; [ln(d, [(x - 4, y + h * k), (x + w + 4, y + h * k)], INK, 5) for k in (.3, .7)]
    rr(d, x - 24, y + h + 12, x + w + 24, y + h + 34, 6, osc(marco, .86), 6)
def puerta(d, x, y, w, h, c):
    rr(d, x - 14, y - h - 14, x + w + 14, y + 2, 6, osc(c, .72), 7); rr(d, x, y - h, x + w, y, 4, c, 6); [rr(d, x + 18, y - h + a * h, x + w - 18, y - h + b * h, 6, osc(c, .84), 5) for a, b in ((.08, .42), (.52, .92))]; el(d, x + w - 13, y - h * .47, 7, 7, AM, 4); rr(d, x - 34, y - 2, x + w + 34, y + 22, 5, (206, 186, 156), 6)
def casa(d, x, w, h, c, techo, r, zoc=True):
    y = HB - h; rr(d, x, y, x + w, HB, 2, c, 7); d.rectangle([(x + 4) * S, (y + 4) * S, (x + w - 4) * S, (y + 52) * S], fill=osc(c, .82)); trama(d, x + 12, y + 60, x + w - 12, HB - 80, osc(c, .90), int(w * h / 5200), r); zoc and rr(d, x, HB - 74, x + w, HB, 2, osc(c, .74), 6); zoc and trama(d, x + 10, HB - 66, x + w - 10, HB - 6, osc(c, .62), int(w / 16), r, 3, 20, 14)
    if techo == 'teja':
        pol(d, [(x - 30, y + 8), (x + 34, y - 104), (x + w - 34, y - 104), (x + w + 30, y + 8)], (194, 92, 62), 7); n = int(w / 46)
        for f in range(3):
            yy = y - 74 + f * 32; e = 40 - f * 30
            for i in range(n + 2): xx = x - 10 + e * .6 + i * (w + 20 - e * 1.2) / (n + 1); d.arc([(xx - 20) * S, (yy - 14) * S, (xx + 20) * S, (yy + 18) * S], 10, 170, fill=(136, 56, 40), width=5 * S)
        rr(d, x + 26, y - 118, x + w - 26, y - 96, 9, (214, 112, 76), 6)
    else: rr(d, x - 16, y - 34, x + w + 16, y + 6, 5, osc(c, 1.0) if sum(c) < 600 else (232, 214, 178), 7); ln(d, [(x - 8, y - 12), (x + w + 8, y - 12)], osc(c, .8), 5)
def tanque(d, x, y): [ln(d, [(x + o, y), (x + o, y - 44)], INK, 9) for o in (-44, 44)]; rr(d, x - 66, y - 170, x + 66, y - 40, 26, (118, 158, 190), 7); [ln(d, [(x - 62, y - k), (x + 62, y - k)], (82, 120, 154), 6) for k in (74, 108)]; rr(d, x - 40, y - 190, x + 40, y - 166, 9, (150, 184, 208), 6)
def maceta(d, x, y, r, k=1., flor=RO):
    for i in range(13): a = r.uniform(.15, 1.5); l = r.uniform(50, 96) * k; X, Y = x + l * math.cos(a) * .9, y - 58 * k - l * math.sin(a); ln(d, [(x, y - 56 * k), (x + l * .3, y - 56 * k - l * .7 * math.sin(a)), (X, Y)], INK, 9); ln(d, [(x, y - 56 * k), (x + l * .3, y - 56 * k - l * .7 * math.sin(a)), (X, Y)], (84, 140, 66), 5); i % 2 or el(d, X, Y, 11 * k, 11 * k, flor, 4)
    pol(d, [(x - 44 * k, y - 62 * k), (x + 44 * k, y - 62 * k), (x + 32 * k, y), (x - 32 * k, y)], (190, 96, 62), 6); rr(d, x - 50 * k, y - 76 * k, x + 50 * k, y - 54 * k, 6, (214, 118, 78), 6)
def alamo(im, x, y, h, k, r):   # el viento lo dobla: copa de manchitas, como los árboles de la calle original
    n = 40; dx = 230 * k; P = [(x + dx * (u / n) ** 2.1, y - h * u / n * (1 - .07 * (u / n) ** 2)) for u in range(n + 1)]; L, d = F.capa(); m = 15; ln(d, P[:m + 6], INK, 46 * k); ln(d, P[:m + 6], (120, 82, 56), 32 * k); ln(d, [(a - 7 * k, b) for a, b in P[:m + 4]], (150, 108, 76), 7 * k)
    Z = Image.new('RGBA', (W, H)); e = ImageDraw.Draw(Z); C = []
    for i in range(m, n + 1): v = (i - m) / (n - m); w = 104 * k * math.sin(math.pi * min(1, .10 + v * .90)) ** .62 * (1 - .28 * v); C += [(P[i][0] + r.uniform(-w, w) + 26 * k * v, P[i][1] + r.uniform(-14, 14), r.uniform(26, 44) * k) for _ in range(5)]
    for a, b, q in C: e.ellipse([a - q - 7, b - q * .8 - 7, a + q + 7, b + q * .8 + 7], fill=INK)
    for a, b, q in C: e.ellipse([a - q, b - q * .8, a + q, b + q * .8], fill=(62, 104, 48))
    for a, b, q in C:
        for _ in range(9): t = r.uniform(0, 6.3); z = q * r.uniform(0, .9); u, v = a + z * math.cos(t), b + z * .8 * math.sin(t); g = r.uniform(5, 13) * k; e.ellipse([u - g * 1.5, v - g * .7, u + g * 1.5, v + g * .7], fill=r.choice(((62, 104, 48), (86, 134, 60), (74, 120, 52), (112, 158, 74) if u < a else (50, 88, 42))))
    F.pegar(im, L); im.alpha_composite(Z)
    L, d = F.capa()   # hojas largas que se sueltan de la punta
    for i in range(12): v = r.uniform(.2, 1); j = int(m + v * (n - m)); a, b = P[j]; a += 96 * k * (1 - .3 * v); pol(d, [(a, b), (a + 26 * k, b - 9 * k), (a + 50 * k, b - 2), (a + 24 * k, b + 8 * k)], (86, 134, 60), 4)
    F.pegar(im, L)
def tela(d, x0, x1, l, col, soga, kx, forma, rayas, r):
    f = lambda u, v: (x0 + (x1 - x0) * u + kx * v ** .9 + 8 * math.sin(6 * v + 5 * u - FASE) + 9 * v * math.sin(FASE), soga(x0 + (x1 - x0) * u) + l * v * (.86 - .16 * u) + 13 * v * math.sin(7 * u + 2 * v - FASE)); P = []
    for a, b in zip(forma, forma[1:] + forma[:1]): P += [f(a[0] + (b[0] - a[0]) * t / 6, a[1] + (b[1] - a[1]) * t / 6) for t in range(6)]
    pol(d, P, col, 7)
    for v, c, w in rayas: ln(d, [f(i / 14, v) for i in range(1, 14)], c, w)
    for u in (.3, .62): ln(d, [f(u, .25 + .5 * t / 6) for t in range(7)], osc(col, .84), 5)
    for u in (.06, .94): x, y = f(u, 0); rr(d, x - 7, y - 20, x + 7, y + 16, 3, AM, 4)
CAMISA = [(0, 0), (.3, 0), (.5, .13), (.7, 0), (1, 0), (1.42, .30), (1.22, .52), (1, .40), (1, 1), (.5, .98), (0, 1), (0, .40), (-.22, .52), (-.42, .30)]; PANT = [(0, 0), (1, 0), (1.1, .5), (1.18, 1), (.70, 1.02), (.55, .42), (.40, 1.03), (-.08, 1), (-.03, .5)]; SABANA = [(0, 0), (1, 0), (1, 1), (0, 1)]
def cielo():
    a = Image.open(B + 'calle_sanjuan.png').convert('RGB').crop((0, 0, 1600, 536)); k = 1240 / 536; a = a.resize((round(1600 * k), 1240), Image.LANCZOS); im = Image.new('RGB', (W, H), (214, 178, 128)); im.paste(a, (-1190, 0)); m = a.transpose(Image.FLIP_LEFT_RIGHT); im.paste(m, (a.width - 1190, 0)); z = np.asarray(im).astype(float); y = np.mgrid[:H, :W][0]
    q = np.clip((y - 300) / 900, 0, 1)[..., None] * .46; z = z * (1 - q) + np.array((226, 176, 116)) * q; im = Image.fromarray(z.clip(0, 255).astype('uint8')).convert('RGBA'); r = random.Random(3); Z = Image.new('RGBA', (W, H)); e = ImageDraw.Draw(Z)
    for _ in range(34): x, y, w = r.uniform(-100, W), r.uniform(760, 1200), r.uniform(200, 520); e.ellipse([x, y, x + w, y + w * .22], fill=(236, 200, 148, 110))
    im.alpha_composite(Z.filter(ImageFilter.GaussianBlur(26))); return im
def calle(parte='todo'):   # 'fija': sin lo que se mueve (ropa, toldo, árboles, hojas, juntas de baldosas), para el video; 'viva': solo ropa y toldo
    fija, viva = parte == 'fija', parte == 'viva'
    im = Image.new('RGBA', (W, H)); r = random.Random(11); L, d = F.capa(); ft = lambda k: ImageFont.truetype(K.FONTDIR + 'Inter-Black.otf', k * S)
    if viva: return ropa_toldo(im, L, d, r)
    # paredón de atrás y poste con cables que se hamacan
    rr(d, -10, 960, W + 10, HB, 2, (206, 176, 138), 6); trama(d, 0, 980, W, HB, (184, 152, 116), 420, r)
    for x0, x1 in (((-300, 1010), (1010, 2130), (2130, 3400)) if not fija else ((2130 - W, 1010), (1010, 2130), (2130, 1010 + W))):
        for o, s in ((0, 70), (26, 88), (52, 78)): ln(d, [(x0 + (x1 - x0) * t / 30, 420 + o + s * 4 * (t / 30) * (1 - t / 30) - 12 * math.sin(t / 3)) for t in range(31)], INK, 5)
    for x in (1010, 2130): ln(d, [(x, HB), (x + 6, 372)], INK, 34); ln(d, [(x, HB), (x + 6, 372)], (134, 98, 72), 21); ln(d, [(x - 84, 430), (x + 96, 416)], INK, 26); ln(d, [(x - 84, 430), (x + 96, 416)], (134, 98, 72), 14); [rr(d, x + o - 9, 392, x + o + 9, 420, 5, (226, 236, 232), 4) for o in (-70, 0, 84)]
    # casa 1: rosa vieja con tejas
    casa(d, 60, 700, 440, (232, 158, 124), 'teja', r); ventana(d, 140, 860, 170, 190, CR); puerta(d, 420, HB, 128, 296, TE); ventana(d, 610, 884, 96, 130, CR, False); maceta(d, 372, HB + 6, r, 1.); rr(d, 566, 966, 594, 1000, 4, (58, 90, 140), 4); d.text((580 * S, 983 * S), '20', font=ft(19), fill=CR, anchor='mm')
    # patio con ropa tendida
    soga = lambda x: 852 + 40 * math.sin(math.pi * (x - 810) / 560); 
    for x in (810, 1370): ln(d, [(x, HB), (x, 820)], INK, 28); ln(d, [(x, HB), (x, 820)], (160, 106, 66), 16)
    ln(d, [(x, soga(x)) for x in range(810, 1371, 10)], INK, 6)
    if not fija: tela(d, 838, 976, 262, CR, soga, 128, SABANA, [(v, RO, 13) for v in (.16, .40, .64, .88)], r); tela(d, 1040, 1140, 176, TE, soga, 96, CAMISA, [(.62, AM, 14)], r); tela(d, 1240, 1322, 220, AZ, soga, 108, PANT, [(.07, AM, 10)], r)
    # casa 2: kiosco verde agua con toldo que flamea
    casa(d, 1420, 640, 500, (150, 196, 176), 'liso', r); tanque(d, 1900, HB - 534); rr(d, 1500, 900, 1810, 1080, 6, (70, 60, 58), 7); r2 = random.Random(5)
    for f in range(2):
        y = 984 + f * 84; ln(d, [(1506, y), (1804, y)], (190, 130, 84), 9); x = 1518
        while x < 1786: w = r2.uniform(20, 38); h = r2.uniform(34, 60); rr(d, x, y - h - 4, x + w, y - 5, 5, r2.choice((RO, AM, AZ, CR, (232, 128, 60), (120, 168, 88))), 4); x += w + 6
    rr(d, 1486, 1076, 1824, 1100, 5, (190, 130, 84), 7); n = 8; T = lambda i: 1466 + i * 380 / n
    for i in range(0 if fija else n): a, b = T(i), T(i + 1); s = lambda q: 12 * math.sin(q / 34. - FASE); pol(d, [(a, 800), (b, 800), (b + 40, 886 + s(b) - 16), ((a + b) / 2 + 42, 914 + s(a)), (a + 40, 886 + s(a) - 16)], (RO, CR)[i % 2], 6)
    rr(d, 1480, 728, 1826, 792, 12, (250, 226, 160), 7); d.text((1653 * S, 761 * S), 'KIOSCO', font=ft(48), fill=RO, anchor='mm'); puerta(d, 1884, HB, 122, 290, (214, 142, 62)); rr(d, 1512, 1106, 1640, 1160, 6, (250, 226, 160), 5); d.text((1576 * S, 1133 * S), 'HAY HIELO', font=ft(20), fill=AZ, anchor='mm')
    # casa 3: amarilla con enredadera
    casa(d, 2190, 600, 420, (240, 202, 120), 'teja', r); ventana(d, 2260, 886, 160, 170, (250, 240, 214)); puerta(d, 2530, HB, 126, 286, (176, 72, 60)); maceta(d, 2476, HB + 6, r, .95, (236, 120, 160)); maceta(d, 2722, HB + 6, r, .8, AM)
    casa(d, 2850, 460, 520, (172, 186, 206), 'liso', r); ventana(d, 2930, 820, 180, 210, CR); tanque(d, 3060, HB - 554)
    # sombra al pie de las casas y vereda de baldosas
    pol(d, [(-20, V0), (W + 20, V0), (W + 20, V1), (-20, V1)], (226, 202, 162), 7); d.rectangle([0, (V0 + 4) * S, W * S, (V0 + 34) * S], fill=(188, 158, 122)); Y = [V0 + (V1 - V0) * (i / 5) ** 1.35 for i in range(6)]
    for y in Y[1:-1] if not fija else (): ln(d, [(0, y), (W, y)], (178, 146, 110), 5)
    for f in range(0 if fija else 5):
        for i in range(-2, 34): k = 118 * (1 + .0); x = i * k + (59 if f % 2 else 0); c = W / 2; g0, g1 = .90 + .20 * (Y[f] - V0) / (V1 - V0), .90 + .20 * (Y[f + 1] - V0) / (V1 - V0); ln(d, [(c + (x - c) * g0, Y[f]), (c + (x - c) * g1, Y[f + 1])], (178, 146, 110), 5)
    trama(d, 0, V0 + 40, W, V1, (206, 178, 138), 240, r, 3, 30, 8)
    # cordón, acequia con agua y calle
    pol(d, [(-20, V1), (W + 20, V1), (W + 20, V1 + 26), (-20, V1 + 26)], (240, 224, 190), 7); d.rectangle([0, (V1 + 29) * S, W * S, A1 * S], fill=(128, 104, 88)); trama(d, 0, V1 + 32, W, V1 + 76, (102, 80, 68), 260, r, 4, 14, 18); pol(d, [(-20, V1 + 74), (W + 20, V1 + 74), (W + 20, A1), (-20, A1)], (96, 158, 166), 5)
    for i in range(80): x, y = r.uniform(0, W), r.uniform(V1 + 88, A1 - 12); ln(d, [(x + t * 6, y + 3 * math.sin(t)) for t in range(r.randint(6, 14))], r.choice(((172, 214, 212), (66, 124, 136), (208, 234, 228))), 5)
    pol(d, [(-20, A1), (W + 20, A1), (W + 20, A1 + 24), (-20, A1 + 24)], (240, 224, 190), 7); d.rectangle([0, (A1 + 27) * S, W * S, H * S], fill=(112, 106, 108)); trama(d, 0, A1 + 40, W, H, (96, 90, 94), 500, r, 4, 34, 3); trama(d, 0, A1 + 40, W, H, (134, 126, 124), 260, r, 4, 40, 3)
    for x in (520, 2030): pol(d, [(x, V1 + 4), (x + 230, V1 + 4), (x + 246, A1 + 22), (x - 16, A1 + 22)], (214, 194, 160), 7); trama(d, x + 6, V1 + 20, x + 222, A1 + 10, (190, 166, 130), 40, r, 3, 26, 8)
    F.pegar(im, L)
    if fija: return im
    for x, h, k in ((766, 800, 1.), (2120, 850, 1.05), (3130, 780, 1.)): alamo(im, x, V0 + 60, h, k, r)
    L, d = F.capa()   # cazoleta de los árboles y montoncitos de hojas
    for x in (766, 2120, 3130): el(d, x, V0 + 62, 62, 17, (134, 96, 68), 6); [ln(d, [(x + o, V0 + 54), (x + o + 12, V0 + 32 - abs(o) % 7)], (96, 142, 70), 5) for o in range(-46, 50, 13)]
    for _ in range(70): x, y, a = r.uniform(0, W), r.uniform(V0 + 40, V1 - 10), r.uniform(-.4, .4); u, v = 15 * math.cos(a), 15 * math.sin(a); pol(d, [(x - u, y - v), (x + v * .4, y - 6), (x + u, y + v), (x - v * .4, y + 6)], r.choice(((214, 140, 60), (150, 154, 66), (190, 104, 54))), 4)
    F.pegar(im, L); return im
def ropa_toldo(im, L, d, r):
    soga = lambda x: 852 + 40 * math.sin(math.pi * (x - 810) / 560)
    tela(d, 838, 976, 262, CR, soga, 128, SABANA, [(v, RO, 13) for v in (.16, .40, .64, .88)], r); tela(d, 1040, 1140, 176, TE, soga, 96, CAMISA, [(.62, AM, 14)], r); tela(d, 1240, 1322, 220, AZ, soga, 108, PANT, [(.07, AM, 10)], r)
    n = 8; T = lambda i: 1466 + i * 380 / n
    for i in range(n): a, b = T(i), T(i + 1); s = lambda q: 12 * math.sin(q / 34. - FASE); pol(d, [(a, 800), (b, 800), (b + 40, 886 + s(b) - 16), ((a + b) / 2 + 42, 914 + s(a)), (a + 40, 886 + s(a) - 16)], (RO, CR)[i % 2], 6)
    F.pegar(im, L); return im
def guarda(im, n):
    a = np.asarray(im).astype(float); g = ((np.random.default_rng(3).random(a.shape[:2]) - .5) * 12)[..., None]; a[..., :3] += g; Image.fromarray(a.clip(0, 255).astype('uint8')).save(B + n)
if __name__ == '__main__':
    from multiprocessing import Pool
    with Pool(2) as p: a, b = p.apply_async(cielo), p.apply_async(calle); a, b = a.get(), b.get()
    guarda(a.convert('RGB'), 'calle_viento_cielo.png'); guarda(b, 'calle_viento.png')
    a.alpha_composite(b); a.convert('RGB').resize((1620, 960), Image.LANCZOS).save(sys.argv[1]) if len(sys.argv) > 1 else None
