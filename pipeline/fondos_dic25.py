"""Fondos: trencito_parque (tren del parque al anochecer), belen_quebrada (pesebre en la quebrada) y sueldo_bolsillo (billetera y monedas en la calle)."""
import math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import navidad as N
B = N.A + 'backgrounds/'; INK = N.INK; CR = N.CR; S = 2; W, H = 1080, 1350
q = lambda P: [(x * S, y * S) for x, y in P]
def capa(): L = Image.new('RGBA', (W * S, H * S)); return L, ImageDraw.Draw(L)
def pegar(im, L): im.alpha_composite(L.resize((W, H), Image.LANCZOS))
def pol(d, P, f, w=6): d.polygon(q(P), fill=f); w and d.line(q(list(P) + list(P[:2])), fill=INK, width=w * S, joint='curve')
def rr(d, x0, y0, x1, y1, r, f, w=6): d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], r * S, fill=f, outline=INK if w else None, width=w * S)
def el(d, x, y, a, b, f, w=6): d.ellipse([(x - a) * S, (y - b) * S, (x + a) * S, (y + b) * S], fill=f, outline=INK if w else None, width=w * S)
def ln(d, P, f, w): d.line(q(P), fill=f, width=int(w * S), joint='curve')
def brillo(im, C, col, bl=22):
    Z = Image.new('RGBA', im.size); e = ImageDraw.Draw(Z)
    for x, y, a, b in C: e.ellipse([x - a, y - b, x + a, y + b], fill=col)
    im.alpha_composite(Z.filter(ImageFilter.GaussianBlur(bl)))
def trencito():
    b = N.noche('runa_vereda'); a = np.asarray(b.convert('RGB')).astype(float); b = Image.fromarray((a * [1.25, 1.05, .98]).clip(0, 255).astype('uint8')).convert('RGBA'); N.estrellas(b, 400)
    L, d = capa(); y = 1130
    pol(d, [(-20, y + 34), (1100, y + 34), (1100, y + 96), (-20, y + 96)], (120, 96, 84)); [pol(d, [(x, y + 40), (x + 34, y + 40), (x + 26, y + 90), (x - 8, y + 90)], (92, 60, 44), 3) for x in range(-10, 1100, 74)]; [ln(d, [(-20, y + k), (1100, y + k)], INK, 11) or ln(d, [(-20, y + k), (1100, y + k)], (196, 200, 210), 5) for k in (44, 78)]
    RO, OS, TE, AM = (206, 52, 44), (152, 32, 34), (40, 128, 128), (244, 186, 64)
    # vagon
    for x0, c in ((-150, TE),):
        rr(d, x0, y - 118, x0 + 330, y + 4, 14, c); ln(d, [(x0 + 14, y - 56), (x0 + 316, y - 56)], AM, 10); [ln(d, [(x, y - 116), (x, y - 268)], INK, 15) or ln(d, [(x, y - 116), (x, y - 268)], CR, 6) for x in (x0 + 18, x0 + 165, x0 + 312)]
        rr(d, x0 - 18, y - 300, x0 + 348, y - 258, 20, RO); [el(d, x, y - 150, 27, 30, (222, 164, 122), 5) for x in (x0 + 200, x0 + 262)]; [d.pieslice([(x - 31) * S, (y - 190) * S, (x + 31) * S, (y - 126) * S], 180, 360, fill=k, outline=INK, width=5 * S) for x, k in ((x0 + 200, (56, 38, 32)), (x0 + 262, (206, 80, 66)))]
        for x in (x0 + 200, x0 + 262): [el(d, x + o, y - 146, 3, 4, INK, 0) for o in (-9, 9)]; d.arc([(x - 10) * S, (y - 146) * S, (x + 10) * S, (y - 130) * S], 20, 160, fill=INK, width=4 * S)
        [el(d, x, y + 14, 34, 34, (70, 62, 66)) or el(d, x, y + 14, 12, 12, AM, 4) for x in (x0 + 70, x0 + 262)]
    ln(d, [(180, y - 10), (226, y - 10)], INK, 14)
    # locomotora
    rr(d, 220, y - 236, 372, y + 4, 12, RO); rr(d, 246, y - 212, 346, y - 124, 8, (255, 224, 140)); rr(d, 200, y - 268, 392, y - 228, 16, OS); rr(d, 366, y - 150, 596, y + 4, 30, TE); [ln(d, [(x, y - 148), (x, y + 2)], AM, 11) for x in (430, 520)]
    pol(d, [(520, y - 148), (512, y - 226), (494, y - 250), (572, y - 250), (554, y - 226), (548, y - 148)], (70, 62, 66)); el(d, 448, y - 156, 28, 26, AM); rr(d, 588, y - 118, 616, y - 62, 8, (255, 240, 180)); pol(d, [(590, y - 4), (664, y + 40), (560, y + 40)], RO); rr(d, 210, y - 14, 600, y + 14, 6, OS)
    for x, r in ((290, 46), (420, 34), (520, 34)): el(d, x, y + 8, r, r, (206, 52, 44)); [ln(d, [(x - r * .8 * math.cos(t), y + 8 - r * .8 * math.sin(t)), (x + r * .8 * math.cos(t), y + 8 + r * .8 * math.sin(t))], INK, 5) for t in (0, 1.05, 2.1)]; el(d, x, y + 8, 11, 11, AM, 4)
    ln(d, [(290, y + 8), (520, y + 8)], INK, 14); ln(d, [(290, y + 8), (520, y + 8)], (206, 206, 214), 6)
    for x, yy, r in ((560, y - 292, 34), (520, y - 346, 46), (456, y - 398, 56)): el(d, x, yy, r, r * .82, (236, 230, 236))
    brillo(b, [(720, y - 60, 170, 70), (296, y - 168, 90, 70)], (255, 226, 140, 150), 30); pegar(b, L)
    N.luces(b, N.guirnalda(b, -20, 470, 540, 500, 60, 11, 12) + N.guirnalda(b, 540, 500, 1100, 450, 60, 11, 12)); N.grano(b, 'trencito_parque')
def belen():
    b = N.noche('runa_vereda'); L, d = capa()
    for i in range(H): d.line([0, i * S, W * S, i * S], fill=tuple(round(a + (c - a) * min(1, i / 900)) for a, c in zip((16, 22, 58), (92, 74, 124))) + (255,), width=1); d.line([0, i * S + 1, W * S, i * S + 1], fill=tuple(round(a + (c - a) * min(1, i / 900)) for a, c in zip((16, 22, 58), (92, 74, 124))) + (255,), width=1)
    r = random.Random(6)
    for _ in range(150): x, y, k = r.uniform(0, W), r.uniform(0, 640), r.choice((1.4, 2, 3)); el(d, x, y, k, k, (255, 246, 214), 0)
    def cerro(P, c, l):
        pol(d, P + [(1100, 1400), (-20, 1400)], c)
        for (x, y) in P[1:-1:2]: d.polygon(q([(x, y + 6), (x + 90, y + 150), (x + 20, y + 240), (x - 24, y + 120)]), fill=l)
    cerro([(-20, 700), (110, 590), (230, 680), (360, 560), (500, 720), (640, 640), (770, 540), (900, 660), (1000, 580), (1100, 690)], (66, 52, 92), (84, 66, 108))
    pol(d, [(-20, 640), (90, 690), (170, 850), (260, 960), (300, 1130), (-20, 1200)], (112, 66, 70)); pol(d, [(1100, 620), (980, 700), (930, 860), (830, 980), (800, 1130), (1100, 1200)], (112, 66, 70))
    for x, y, k in ((40, 780, 1), (110, 900, 1), (170, 1000, 1), (1000, 800, -1), (940, 930, -1), (880, 1030, -1)): ln(d, [(x, y), (x + 34 * k, y + 70), (x + 24 * k, y + 130)], (74, 42, 50), 7)
    pol(d, [(-20, 1090), (300, 1060), (800, 1060), (1100, 1090), (1100, 1400), (-20, 1400)], (150, 104, 84)); pegar(b, L)
    brillo(b, [(400, 950, 250, 190)], (255, 206, 110, 190), 50); brillo(b, [(400, 470, 90, 90)], (255, 232, 150, 220), 34); L, d = capa(); cx = 400
    d.polygon(q([(cx - 9, 520), (cx + 9, 520), (cx + 60, 790), (cx - 60, 790)]), fill=(255, 236, 170, 70)); E = [(cx + (62 if i % 2 == 0 else 19) * math.sin(i * math.pi / 5), 470 - (62 if i % 2 == 0 else 19) * math.cos(i * math.pi / 5)) for i in range(10)]; pol(d, E, (255, 220, 100), 5)
    rr(d, cx - 190, 850, cx + 190, 1110, 4, (255, 206, 120)); [rr(d, x, 840, x + 28, 1118, 4, (120, 76, 46)) for x in (cx - 204, cx + 176)]; pol(d, [(cx, 740), (cx + 260, 868), (cx + 232, 896), (cx, 786), (cx - 232, 896), (cx - 260, 868)], (206, 156, 78)); [ln(d, [(cx + o, 768 + abs(o) * .49), (cx + o * 1.05, 792 + abs(o) * .49)], (150, 100, 48), 5) for o in range(-220, 230, 40)]
    def fig(x, y, manto, tunica, h, barba=False):
        pol(d, [(x - 56, y), (x - 40, y - h * .62), (x, y - h * .74), (x + 40, y - h * .62), (x + 56, y)], tunica); pol(d, [(x - 60, y), (x - 46, y - h * .8), (x, y - h * 1.04), (x + 46, y - h * .8), (x + 60, y), (x + 30, y), (x + 26, y - h * .62), (x - 26, y - h * .62), (x - 30, y)], manto); el(d, x, y - h * .77, 25, 28, (206, 148, 106), 5); [el(d, x + o, y - h * .77, 3, 4, INK, 0) for o in (-9, 9)]
        if barba: d.pieslice([(x - 25) * S, (y - h * .77 - 20) * S, (x + 25) * S, (y - h * .77 + 38) * S], 10, 170, fill=(90, 56, 40), outline=INK, width=4 * S)
        else: d.arc([(x - 9) * S, (y - h * .77 + 2) * S, (x + 9) * S, (y - h * .77 + 15) * S], 20, 160, fill=INK, width=4 * S)
    fig(cx - 108, 1106, (74, 128, 190), (250, 240, 222), 200); fig(cx + 108, 1106, (150, 96, 60), (92, 140, 110), 220, True)
    pol(d, [(cx - 60, 1050), (cx + 60, 1050), (cx + 40, 1112), (cx - 40, 1112)], (150, 96, 54)); [ln(d, [(cx + o, 1056), (cx + o * 1.35, 1030)], (240, 200, 100), 7) for o in range(-48, 50, 12)]; rr(d, cx - 30, 1022, cx + 36, 1056, 16, CR, 5); el(d, cx - 26, 1036, 17, 17, (222, 164, 122), 5)
    pegar(b, L); brillo(b, [(400, 990, 150, 90)], (255, 226, 150, 60), 30); N.grano(b, 'belen_quebrada')
def sueldo():
    b = Image.open(B + 'runa_avenida.png').convert('RGB'); k = max(W / b.width, H / b.height); b = b.resize((round(b.width * k) + 1, round(b.height * k) + 1), Image.LANCZOS); x = (b.width - W) // 2; b = b.crop((x, 0, x + W, H)).convert('RGBA'); brillo(b, [(280, 1190, 250, 40)], (30, 18, 14, 170), 14); L, d = capa(); MA, MO, ML = (150, 88, 52), (112, 62, 40), (190, 124, 78)
    for i, (dx, r) in enumerate(((-96, -16), (-20, -5), (60, 8))):
        cx, cy = 280 + dx, 850; c, s = math.cos(math.radians(r)), math.sin(math.radians(r)); f = lambda X, Y: (cx + X * c - Y * s, cy + X * s + Y * c); pol(d, [f(-74, -170), f(74, -170), f(74, 170), f(-74, 170)], [(126, 176, 120), (150, 196, 140), (110, 162, 112)][i]); pol(d, [f(-58, -154), f(58, -154), f(58, 120), f(-58, 120)], [(150, 198, 142), (176, 216, 162), (136, 186, 134)][i], 3); X, Y = f(0, -100); el(d, X, Y, 32, 32, CR, 4); ln(d, [f(-8, -100), f(8, -100)], (62, 112, 80), 8); ln(d, [f(0, -118), f(0, -82)], (62, 112, 80), 7)
    rr(d, 60, 890, 500, 1180, 34, MA, 8); rr(d, 60, 890, 500, 940, 24, MO, 8); d.rounded_rectangle([78 * S, 958 * S, 482 * S, 1162 * S], 22 * S, outline=ML, width=5 * S); rr(d, 390, 1000, 530, 1090, 30, MO, 8); el(d, 436, 1045, 19, 19, (244, 196, 80), 5)
    for x, n in ((560, 5), (640, 3)): [(el(d, x, 1176 - i * 20, 44, 17, (240, 184, 62), 5), el(d, x, 1174 - i * 20, 28, 9, (252, 214, 112), 0)) for i in range(n)]
    pegar(b, L); N.grano(b, 'sueldo_bolsillo')
if __name__ == '__main__': trencito(); belen(); sueldo()
