"""Fondos de los avisos de trabajo: carniceria (mostrador y ganchera), tablero_taller (tablero eléctrico y herramientas) y gondola_super (pasillo de supermercado)."""
import math, os, random, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import navidad as N
from fondos_dic25 import capa, pegar, pol, rr, el, ln, q, brillo, INK, CR, S, W, H
RO, OS, TE, AM, MA = (200, 58, 48), (146, 34, 36), (40, 128, 128), (244, 186, 64), (150, 92, 54)

def base(pared, piso, y=880):
    im = Image.new('RGBA', (W, H), pared); L, d = capa()
    for i in range(y): k = 1 - .16 * abs(i - 420) / 480; d.line([0, i * S, W * S, i * S], fill=tuple(int(c * k) for c in pared) + (255,), width=S + 1)
    rr(d, -20, y, 1100, 1400, 0, piso); return im, L, d
def baldosas(d, y, a, b):
    for r in range(6):
        y0, y1 = y + (H - y) * (r / 6) ** 1.35, y + (H - y) * ((r + 1) / 6) ** 1.35; f = lambda c, yy: 540 + (c - 6) * (150 + 230 * (yy - y) / (H - y))
        for c in range(13): d.polygon(q([(f(c, y0), y0), (f(c + 1, y0), y0), (f(c + 1, y1), y1), (f(c, y1), y1)]), fill=a if (r + c) % 2 else b)
    ln(d, [(-20, y), (1100, y)], INK, 7)

def carniceria():
    im, L, d = base((226, 220, 198), (0, 0, 0)); baldosas(d, 880, (206, 150, 118), (238, 214, 176))
    for y in range(470, 880, 58): [rr(d, x + (29 if (y // 58) % 2 else 0), y, x + 58 + (29 if (y // 58) % 2 else 0), y + 58, 3, (240, 236, 220), 2) for x in range(-60, 1100, 58)]
    rr(d, -20, 452, 1100, 474, 0, TE)
    ln(d, [(-20, 520), (1100, 520)], INK, 18); ln(d, [(-20, 520), (1100, 520)], (190, 196, 204), 9)
    def gancho(x): ln(d, [(x, 520), (x, 560)], INK, 8)
    gancho(230); pol(d, [(196, 562), (264, 562), (286, 650), (262, 742), (214, 752), (178, 664)], RO); ln(d, [(206, 590), (200, 664), (226, 730)], CR, 11); el(d, 236, 640, 17, 20, CR, 5)
    for x in (340, 362): gancho(x)
    for j in range(5): el(d, 351 + (9 if j % 2 else -9), 586 + j * 40, 19, 25, (176, 62, 52), 5)
    gancho(450); pol(d, [(420, 560), (484, 560), (500, 690), (410, 690)], (216, 104, 92)); [ln(d, [(424 - k * 2, 586 + k * 26), (486 + k * 3, 586 + k * 26)], CR, 9) for k in range(4)]
    gancho(850); pol(d, [(824, 560), (876, 560), (906, 660), (884, 752), (820, 752), (794, 660)], RO); el(d, 850, 670, 24, 28, CR, 5); el(d, 850, 670, 10, 12, (214, 160, 130), 4)
    # mostrador vidriado
    rr(d, 60, 790, 560, 1010, 12, (230, 238, 236)); rr(d, 80, 810, 540, 906, 8, (178, 214, 214))
    for j, (x, c) in enumerate(((130, RO), (225, (214, 104, 92)), (320, OS), (415, (222, 128, 110)), (495, RO))): el(d, x, 888, 42, 23, c, 5); ln(d, [(x - 22, 882), (x + 16, 878)], CR, 6)
    ln(d, [(110, 818), (170, 818), (100, 880)], (236, 248, 246), 7); rr(d, 60, 912, 560, 1010, 8, RO); [rr(d, x, 912, x + 50, 1010, 0, CR, 0) for x in range(110, 550, 100)]; rr(d, 60, 912, 560, 1010, 8, None); rr(d, 44, 774, 576, 800, 8, MA)
    rr(d, 440, 722, 536, 776, 8, TE); pol(d, [(426, 712), (550, 712), (534, 726), (442, 726)], (206, 212, 216), 5); el(d, 488, 750, 18, 18, CR, 4); ln(d, [(488, 750), (498, 740)], RO, 4)
    pegar(im, L); N.grano(im, 'carniceria')

def tablero():
    im, L, d = base((116, 146, 144), (156, 148, 138)); rr(d, -20, 620, 1100, 880, 0, (84, 114, 116), 5)
    for x, k in ((590, 8), (640, 8), (690, 8)): ln(d, [(x, -10), (x, 480)], INK, 30); ln(d, [(x, -10), (x, 480)], (188, 178, 160), 17)
    rr(d, 470, 470, 850, 860, 14, (206, 206, 196)); rr(d, 494, 494, 826, 836, 8, (62, 66, 74))
    for y in (512, 596): [rr(d, x, y, x + 40, y + 68, 6, CR, 4) or rr(d, x + 12, y + (12 if (x + y) % 3 else 32), x + 28, y + (36 if (x + y) % 3 else 56), 3, RO if (x + y) % 3 else (40, 40, 46), 3) for x in range(512, 790, 50)]
    for x, c in ((540, (90, 190, 90)), (600, AM), (660, RO)): el(d, x, 712, 18, 18, c, 5)
    rr(d, 700, 690, 806, 740, 8, (150, 210, 190), 5); ln(d, [(712, 724), (736, 706), (756, 722), (792, 702)], INK, 5)
    for k, c in enumerate((RO, AM, TE, CR)): d.line(q([(530 + 14 * t, 780 + 16 * math.sin(t / 2.6 + k) + k * 9) for t in range(20)]), fill=c, width=6 * S)
    pol(d, [(200, 478), (290, 630), (110, 630)], AM); pol(d, [(210, 514), (176, 580), (200, 580), (190, 618), (226, 562), (202, 562)], INK, 0)
    # banco con caja de herramientas
    rr(d, 60, 806, 440, 838, 6, MA); [rr(d, x, 838, x + 28, 1010, 0, (118, 70, 42)) for x in (84, 388)]
    rr(d, 116, 730, 286, 806, 10, RO); rr(d, 108, 712, 294, 742, 8, OS); d.arc([160 * S, 676 * S, 242 * S, 744 * S], 180, 360, fill=INK, width=11 * S); rr(d, 188, 736, 214, 758, 4, AM, 4)
    rr(d, 320, 742, 392, 806, 10, AM); rr(d, 334, 752, 378, 774, 4, (190, 220, 200), 4); el(d, 356, 790, 8, 8, INK, 0)
    brillo(im, [(660, 660, 260, 260)], (255, 240, 190, 70), 60); pegar(im, L); N.grano(im, 'tablero_taller')

def gondola():
    im, L, d = base((240, 222, 176), (0, 0, 0)); baldosas(d, 880, (222, 206, 176), (246, 236, 212)); r = random.Random(4)
    for x in (300, 780): rr(d, x - 90, 40, x + 90, 66, 8, CR); brillo(im, [(x, 60, 130, 60)], (255, 250, 210, 150), 34)
    rr(d, 390, 470, 690, 884, 0, (206, 176, 128)); [rr(d, 420 + 90 * k, 560, 492 + 90 * k, 884, 4, (170, 212, 214)) for k in range(3)]
    C = (RO, TE, AM, (226, 128, 60), CR, (108, 150, 82))
    def estante(m):
        X = lambda x: x if m > 0 else W - x
        P = lambda p, f: (X(-10 + 430 * p), f * 1.0 + (0 if f == 0 else 0))
        top = lambda p: 330 + 190 * p; bot = lambda p: 1090 - 190 * p
        d.polygon(q([(X(-20), top(0)), (X(420), top(1)), (X(420), bot(1)), (X(-20), bot(0))]), fill=(128, 78, 46))
        for f in range(4):
            y = lambda p, k: top(p) + (bot(p) - top(p)) * k; k0, k1 = f / 4 + .035, (f + 1) / 4 - .02; p = 0
            while p < .97:
                w = .085 * (1 - .35 * p); c = C[r.randrange(6)]; kt = k0 + r.choice((.02, .05, .08)); a, b = p + .008, min(1, p + w)
                pol(d, [(X(440 * a - 20), y(a, kt)), (X(440 * b - 20), y(b, kt)), (X(440 * b - 20), y(b, k1)), (X(440 * a - 20), y(a, k1))], c, 4)
                g = (kt + k1) / 2; d.polygon(q([(X(440 * a - 17), y(a, g - .02)), (X(440 * b - 23), y(b, g - .02)), (X(440 * b - 23), y(b, g + .035)), (X(440 * a - 17), y(a, g + .035))]), fill=CR if c != CR else RO); p += w
            ln(d, [(X(-20), y(0, (f + 1) / 4)), (X(420), y(1, (f + 1) / 4))], INK, 17); ln(d, [(X(-20), y(0, (f + 1) / 4)), (X(420), y(1, (f + 1) / 4))], CR, 8)
        ln(d, [(X(420), top(1)), (X(420), bot(1))], INK, 12); ln(d, [(X(-20), top(0)), (X(420), top(1))], INK, 12)
    estante(1); estante(-1); pegar(im, L); N.grano(im, 'gondola_super')
if __name__ == '__main__': carniceria(); tablero(); gondola()
