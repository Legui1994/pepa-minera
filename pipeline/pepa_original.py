"""La Pepa de siempre, con los movimientos nuevos. NO se redibuja nada: cuerpo, casco, ojos, boca, guantes y botas son recortes del dibujo original
(assets/anim). La actuación (codos, paso, salto, gestos, mirada) sale de video_pepa3d.pose(t). Regla de Legui: el diseño de Pepa no se cambia.
  python pepa_original.py lamina salida.jpg 1,2,3     fotos para aprobar
  python pepa_original.py dibujar CARPETA             cuadros con fondo transparente; 
  python pepa_original.py armar CARPETA salida.mp4   fondo retro, sombra, textos y sonido"""
import json, math, os, sys
from functools import lru_cache
from multiprocessing import Pool
import cv2, numpy as np
from PIL import Image
import video_pepa3d as A
R = A.R; CW, CH, PISO, PX = A.CW, A.CH, A.PISO, A.PX; Q = PX / 100; INK = (54, 38, 22); V = lambda *a: np.array(a, float); nz = lambda v: v / (np.linalg.norm(v) + 1e-9)
# final sin pulgares (no existen en el dibujo original): saluda y mano en la cintura
# nada de un dedo solo hacia arriba: con este guante se puede leer mal. Se usa la palma.
PRESENTA = ((1.72, 2.95, .8), (1, .75, .2), (0, 0, 1), 'palma', (.5, -1, 0)); LADO = ((1.66, 2.62, .8), (1, .45, .2), (0, 0, 1), 'palma', (.3, -1, 0)); ALTO = ((1.98, 3.05, .8), (.1, 1, .1), (0, 0, 1), 'abierta', (1, -.7, 0))
for G_, m_ in ((A.GI, lambda g: g), (A.GD, A.esp)):
    for i_, (a_, d_, g_) in enumerate(G_):
        for viejo, nuevo in ((A.IDEA, PRESENTA), (A.LADO, LADO), (A.NO, ALTO)):
            if g_ == m_(viejo): G_[i_] = (a_, d_, m_(nuevo))
SAL = ((2.42, 3.62, .55),) + A.SALUDO[1:]; A.GI[:] = [(a, d, SAL if g == A.SALUDO else g) for a, d, g in A.GI]; A.GI[-1] = (13.62, .28, SAL); A.GD[-1] = (13.62, .28, A.esp(A.CINTURA))
A.PASOS, A.A = 4, .72; A.AVANCE = A.PASOS * 2 * A.A * PX; A.CACTUS = False; A.PARP = .175
def Tr(v): M = np.eye(4); M[:3, 3] = v; return M
def Es(x, y=None, z=None): return np.diag([x, x if y is None else y, x if z is None else z, 1.])
def Rot(eje, g):
    a = math.radians(g); c, s = math.cos(a), math.sin(a); M = np.eye(4); i, j = {'x': (1, 2), 'y': (2, 0), 'z': (0, 1)}[eje]; M[i, i] = M[j, j] = c; M[i, j] = -s; M[j, i] = s; return M
ap = lambda M, p: (M @ np.append(p, 1.))[:3]; di = lambda M, p: M[:3, :3] @ p
u_ = lambda x, y, z=0: V((x - 205) / 100, (540 - y) / 100, z); pant = lambda p: V(CW / 2 + p[0] * PX, CH - PISO - p[1] * PX)
def abre(n):
    a = np.array(Image.open(R + f'assets/anim/{n}.png').convert('RGBA')); al = a[..., 3]; borde = cv2.dilate((al < 250).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    a[..., :3][borde] = INK; a[..., 3] = np.clip((cv2.GaussianBlur(al.astype(np.float32), (0, 0), .9) - 95) * 2.2, 0, 255); return a   # el borde siempre es tinta: sin halo blanco
def pre(a): a = a.astype(np.float32); a[..., :3] *= a[..., 3:] / 255; return a
def sobre(b, s): b *= 1 - s[..., 3:] / 255; b += s
def poli(sh, P): m = np.zeros(sh[:2], np.uint8); cv2.fillPoly(m, [np.int32(P)], 255, cv2.LINE_AA); return m
def piel(a, m):   # rellena con el amarillo de alrededor, más las pintitas del dibujo
    c = a[..., :3].astype(np.float32); ok = ((np.abs(c - V(255, 186, 16)).max(-1) < 26) & (m == 0)).astype(np.float32); n = cv2.GaussianBlur(c * ok[..., None], (0, 0), 14); d = cv2.GaussianBlur(ok, (0, 0), 14)[..., None]; f = n / np.maximum(d, 1e-4)
    p = c[96:118, 200:236]; r = p - cv2.GaussianBlur(p, (0, 0), 5); f += np.tile(r, (a.shape[0] // 22 + 1, a.shape[1] // 36 + 1, 1))[:a.shape[0], :a.shape[1]] * .7; k = cv2.GaussianBlur(cv2.dilate(m, np.ones((3, 3), np.uint8)), (0, 0), .8)[..., None] / 255.
    a[..., :3] = (c * (1 - k) + f * k).clip(0, 255)
OJ = ((175, 189), (249, 189)); K = 2   # la cara se arma al doble de tamaño
def mano(n, P, esc=1.): a = abre(n); a[..., 3] = cv2.min(a[..., 3], poli(a.shape, P)); return pre(a), esc
@lru_cache(None)
def piezas():
    P = {}; a = abre('saludo_open'); a[..., 3] = cv2.min(a[..., 3], poli(a.shape, CUERPO)); a = a[:400, :380]; h, w = a.shape[:2]; o = a.copy(); lum = o[..., :3].astype(int).sum(-1)
    zona = poli(a.shape, [(150, 241), (277, 241), (272, 262), (246, 282), (236, 326), (194, 326), (168, 296), (152, 262)]); dif = (np.abs(o[..., :3].astype(int) - (255, 186, 16)).max(-1) > 22).astype(np.uint8) * 255; oj = np.zeros((h, w), np.uint8); [cv2.ellipse(oj, c, (36, 55), 0, 0, 360, 255, -1) for c in OJ]
    m = cv2.dilate(cv2.bitwise_and(cv2.bitwise_and(zona, dif), 255 - oj), np.ones((5, 5), np.uint8)); m = cv2.bitwise_and(m, 255 - oj); piel(a, m)
    ce = np.zeros((h, w), np.uint8); ce[108:134, 150:192] = 255; ce[108:134, 230:272] = 255; os_ = (lum < 330).astype(np.uint8) * 255; tin = cv2.GaussianBlur(np.clip((390 - lum) / 200., 0, 1).astype(np.float32), (0, 0), .5)
    for i, x0 in enumerate((150, 230)): s = np.zeros((h, w), np.float32); s[108:134, x0:x0 + 42] = tin[108:134, x0:x0 + 42] * 255; _, lb, st, _ = cv2.connectedComponentsWithStats((s > 40).astype(np.uint8)); s *= cv2.dilate((lb == 1 + st[1:, 4].argmax()).astype(np.uint8), np.ones((3, 3), np.uint8)); P['ceja%d' % i] = s   # solo la ceja, sin restos del recorte
    ojg = np.zeros((h, w), np.uint8); [cv2.ellipse(ojg, c, (37, 57), 0, 0, 360, 255, -1) for c in OJ]; piel(a, cv2.bitwise_and(255 - ojg, cv2.dilate(cv2.bitwise_and(ce, (lum < 400).astype(np.uint8) * 255), np.ones((7, 7), np.uint8))))
    P['int'] = []
    for i, c in enumerate(OJ):   # pupila aparte: así puede mirar
        dentro = np.zeros((h, w), np.uint8); cv2.ellipse(dentro, (c[0] + (-1 if i == 0 else 1), c[1]), (29, 48), 0, 0, 360, 255, -1); z = np.zeros((h, w), np.uint8); z[165:228, (166 if i == 0 else 224):(200 if i == 0 else 257)] = 255; pu = np.clip((500 - lum) / 330., 0, 1).astype(np.float32) * (cv2.bitwise_and(z, dentro) > 0) * 255; P['pup%d' % i] = pu
        q = cv2.dilate(((pu > 8) * 255).astype(np.uint8), np.ones((7, 7), np.uint8)); k = cv2.GaussianBlur(q, (0, 0), .7)[..., None] / 255. * (cv2.erode(dentro, np.ones((2, 2), np.uint8))[..., None] > 0); a[..., :3] = a[..., :3] * (1 - k) + V(255, 230, 178) * k; P['int'].append(dentro)
    b = a.copy(); q = np.zeros((h, w), np.uint8); [cv2.ellipse(q, c, (35, 55), 0, 0, 360, 255, -1) for c in OJ]; piel(b, q); P['sin'] = b; P['base'] = a
    g = lambda x: cv2.resize(x, None, fx=K, fy=K, interpolation=cv2.INTER_CUBIC)
    P = {k: ([g(i) for i in v] if isinstance(v, list) else g(v)) for k, v in P.items()}; P['alfa'] = P['base'][..., 3].astype(np.float32)
    mt = json.load(open(R + 'assets/anim/assets.json'))['saludo']['visemes']
    for n, (x, y) in mt.items(): s = pre(np.array(Image.open(R + f'assets/anim/saludo_m{n}.png').convert('RGBA'))); P['m' + n] = (g(s).clip(0, 255), x * K, y * K)
    og = cv2.imread(R + 'assets/poses/saludo.png')[..., ::-1]; pat = cv2.imread(R + 'assets/anim/saludo_open.png')[10:110, 110:330, ::-1]; _, _, _, (ox, oy) = cv2.minMaxLoc(cv2.matchTemplate(og, pat, cv2.TM_CCOEFF_NORMED)); og = og[oy - 10:oy - 10 + h, ox - 110:ox - 110 + w]
    zz = cv2.bitwise_and(poli((h, w), [(146, 236), (281, 236), (276, 266), (248, 292), (238, 328), (190, 328), (164, 296), (150, 266)]), 255 - oj); zz = cv2.GaussianBlur(cv2.erode(zz, np.ones((3, 3), np.uint8)), (0, 0), 1.2); P['boca'] = (g(og).astype(np.float32), g(zz)[..., None].astype(np.float32) / 255)
    P['abierta'] = mano('saludo_open', [(352, 122), (378, 78), (415, 78), (425, 104), (455, 104), (482, 138), (482, 162), (443, 184), (428, 200), (422, 214), (402, 216), (382, 206), (368, 192), (366, 172), (374, 158)]) + ((397, 201), (424, 104), 1)
    P['punio'] = mano('saludo_open', [(16, 312), (82, 312), (98, 370), (98, 396), (60, 420), (-4, 400), (-4, 362), (18, 340)]) + ((48, 322), (45, 410), -1)
    P['palma'] = mano('explicando_open', [(413, 230), (430, 220), (438, 180), (455, 180), (474, 190), (473, 216), (515, 205), (534, 232), (515, 262), (470, 278), (440, 284), (422, 274), (411, 256)], 1.17) + ((418, 252), (520, 236), 1)
    P['indice'] = mano('senalando_open', [(14, 250), (80, 250), (100, 300), (98, 330), (84, 330), (84, 372), (48, 372), (48, 340), (20, 332), (-2, 310), (4, 284), (14, 272)]) + ((48, 256), (66, 372), -1)
    d = P['palma'][0]; al = np.zeros(d.shape[:2], np.uint8); cv2.fillPoly(al, [np.int32([(440, 236), (472, 238), (472, 252), (440, 250)])], 255); al = cv2.GaussianBlur(al, (0, 0), 1)[..., None] / 255.; d[..., :3] = d[..., :3] * (1 - al) + V(255, 229, 176) * al   # sin la rayita de la palma, sirve de dorso
    P['bota_i'] = mano('saludo_open', [(216, 408), (296, 408), (360, 470), (360, 542), (216, 542)]); P['bota_d'] = mano('saludo_open', [(100, 408), (180, 408), (184, 542), (40, 542), (40, 480)])
    return P
CUERPO = [(95, 0), (354, 0), (354, 140), (368, 182), (359, 212), (337, 243), (334, 265), (343, 290), (300, 340), (285, 354), (262, 393), (245, 386), (225, 375), (195, 364), (160, 372), (135, 378), (111, 352), (86, 318), (88, 290), (93, 270), (90, 256), (60, 246), (46, 220), (11, 170), (68, 104), (99, 114)]
def tinta(a, m): m = m[..., None] / 255.; a *= 1 - m; a += m * V(*INK).astype(np.float32)
def cara(e, vis):
    P = piezas(); fel = e['feliz'] > .5; a = P['sin' if fel else 'base'][..., :3].astype(np.float32); h, w = a.shape[:2]; mv = lambda s, dx, dy: cv2.warpAffine(s, np.float32([[1, 0, dx], [0, 1, dy]]), (w, h))
    for i, c in enumerate(OJ):
        cx, cy = c[0] * K, c[1] * K; par = e['par_i' if i else 'par_d']; sg = 1 if i else -1
        if fel: t = np.linspace(-1, 1, 30); q = np.c_[cx + 27 * K * t, cy + (14 - 30 * (1 - t ** 2)) * K]; m = np.zeros((h, w), np.uint8); cv2.polylines(m, [np.int32(q * 16)], False, 255, 8 * K, cv2.LINE_AA, 4); tinta(a, m.astype(np.float32))
        else:
            d = P['int'][i].astype(np.float32); tinta(a, np.minimum(mv(P['pup%d' % i], e['mirx'] * 6 * K, -e['miry'] * 9 * K), d))
            if par < .97:   # el párpado baja, con su línea
                y0 = cy + (-50 + 98 * (1 - par)) * K; t = np.linspace(-1, 1, 40); q = np.c_[cx + 40 * K * t, y0 - (8 - 22 * (1 - par)) * (1 - t ** 2) * K]; m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.int32(np.r_[q, [(cx + 40 * K, 0), (cx - 40 * K, 0)]])], 255, cv2.LINE_AA); m = np.minimum(m, d)[..., None] / 255.; a = a * (1 - m) + m * V(250, 176, 14); m = np.zeros((h, w), np.uint8); cv2.polylines(m, [np.int32(q * 16)], False, 255, 6 * K, cv2.LINE_AA, 4); tinta(a, np.minimum(m, d))
        r = -sg * e['enojo'] * 14; M = cv2.getRotationMatrix2D((cx - sg * 4 * K, 120 * K), r, 1); M[1, 2] += -max(-.6, min(1, e['cej'])) * 7 * K; tinta(a, cv2.warpAffine(P['ceja%d' % i], M, (w, h)))
    a = np.dstack([a, np.full((h, w), 255, np.float32)]); s, x, y = P['m' + vis]
    if vis == 'D' and not fel: o, z = P['boca']; a[..., :3] = a[..., :3] * (1 - z) + o * z
    elif vis == 'D': o, z = P['boca']; z = z * (np.mgrid[:h, :w][0][..., None] > 243 * K); a[..., :3] = a[..., :3] * (1 - z) + o * z
    else: sobre(a[y:y + s.shape[0], x:x + s.shape[1]], s)
    al = P['alfa'][..., None]; a[..., :3] *= al / 255; a[..., 3:] = al; return a
CASCO = [(101, 120), (101, 97), (112, 80), (120, 48), (150, 14), (178, 0), (219, 1), (232, 14), (262, 33), (274, 57), (290, 68), (290, 90), (276, 91), (238, 79), (179, 90), (135, 107), (118, 123)]
@lru_cache(None)
def volumen():
    """Roca y casco como cuerpos con espesor: máscara sin contorno, relleno del borde y panza (z) de cada uno."""
    P = piezas(); al = P['alfa']; h, w = al.shape; y, x = np.mgrid[:h, :w].astype(np.float32); O = {}; ca = cv2.bitwise_and(poli((h, w), np.array(CASCO) * K), ((al > 128) * 255).astype(np.uint8)); el = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))
    ro = cv2.bitwise_and(((al > 128) * 255).astype(np.uint8), 255 - ca); ro = cv2.bitwise_or(ro, poli((h, w), np.array([(112, 122), (128, 100), (150, 74), (250, 66), (284, 84), (280, 112)]) * K)); ro = cv2.morphologyEx(ro, cv2.MORPH_CLOSE, el(9)); ro = cv2.erode(ro, el(8 * K + 1)); n, lab, st, _ = cv2.connectedComponentsWithStats(ro); ro = ((lab == 1 + st[1:, 4].argmax()) * 255).astype(np.uint8); ca = cv2.erode(ca, el(7 * K + 1))
    malo = {'roca': poli((h, w), np.array([(40, 244), (108, 244), (110, 284), (70, 290)]) * K) | poli((h, w), np.array([(324, 236), (360, 230), (360, 272), (326, 270)]) * K) | poli((h, w), np.array(CASCO) * K) | cv2.dilate(((P['sin'][..., :3].sum(2) < 420) & (y < 126 * K) & (x > 100 * K) & (x < 290 * K)).astype(np.uint8) * 255, np.ones((13, 13), np.uint8)), 'casco': np.zeros((h, w), np.uint8)}
    for n, m, D, cx, cy, rx, ry in (('roca', ro, 1.42, 205, 232, 178, 190), ('casco', ca, .98, 196, 96, 96, 100)):
        bueno = ((m > 0) & (malo[n] == 0)); _, lb = cv2.distanceTransformWithLabels((~bueno).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); yy, xx = np.nonzero(bueno); L = np.zeros(lb.max() + 1, int); L[lb[bueno]] = np.arange(len(yy)); q = L[lb]
        dt = np.minimum(cv2.distanceTransform((m > 0).astype(np.uint8), cv2.DIST_L2, 5) / (62. * K if n == 'roca' else 40. * K), 1); bo = np.sqrt(np.clip(1 - (1 - dt) ** 2, 0, 1)); do = np.sqrt(np.clip(1 - ((x - cx * K) / (rx * K)) ** 2 - ((y - cy * K) / (ry * K)) ** 2, 0, 1)); z = D * 100 * K * (.45 * bo + .55 * np.minimum(do, bo * 1.6)); z = cv2.GaussianBlur(z, (0, 0), 5 * K) * np.clip(dt * 7, 0, 1)
        f = [(np.nonzero(c)[0][[0, -1]] if c.any() else None) for c in m > 0]; O[n] = (yy[q], xx[q], z.astype(np.float32), f, cx * K)
    return O
CARAS = {'luz': [((60, 165), (84, 180), (112, 151)), ((101, 313), (137, 309), (138, 284)), ((282, 304), (307, 260), (313, 279)), ((246, 324), (270, 314), (260, 372))],
         'oro': [((29, 166), (70, 122), (60, 162)), ((302, 116), (326, 132), (342, 102)), ((190, 210), (262, 214), (226, 130)), ((160, 300), (232, 300), (200, 240)), ((334, 176), (354, 189), (340, 194))],
         'som': [((62, 170), (90, 200), (72, 236)), ((100, 320), (136, 313), (132, 360)), ((92, 200), (124, 206), (104, 234)), ((142, 316), (168, 340), (138, 364)), ((280, 312), (328, 288), (284, 334)), ((102, 290), (110, 250), (136, 280))],
         'osc': [((172, 341), (206, 332), (194, 356)), ((318, 214), (346, 206), (326, 238)), ((226, 332), (222, 360), (252, 378)), ((29, 174), (50, 172), (62, 236))]}
def giro_suave(a, yaw):   # la roca tiene panza: al girar, la cara se corre y los bordes se achican
    h, w = a.shape[:2]; y, x = np.mgrid[:h, :w].astype(np.float32); cx = 205 * K; X, Y = (x - cx) / (100 * K), (232 * K - y) / (100 * K); s, c = math.sin(math.radians(yaw)), math.cos(math.radians(yaw)); q = X / c
    for _ in range(14): q = (X - .62 * np.clip(1 - (q / 1.62) ** 2 - (Y / 1.95) ** 2, 0, 1) * s * 1.25) / c
    return cv2.remap(a, q * 100 * K + cx, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
def facetas(col, izq, bor, filas):
    """Cara lateral que el dibujo no tiene: facetas rectas copiadas de la misma roca, entre la silueta (izq) y el filo del frente (bor)."""
    T = piezas()['sin'][..., :3].clip(0, 255).astype(np.float32); h, w = col.shape[:2]; F = [-.12, .30, .66, 1.0]; N = {}; cu = dict.fromkeys(CARAS, 0); lin = []; L = col.copy(); ME = [(0, 0), (.05, 8), (-.07, -7), (.06, 6), (-.05, -8), (.05, 5), (0, 0)]
    for j, y in enumerate(filas):
        for i, f in enumerate(F): dx, dy = ME[(j + 2 * i) % 7] if 0 < i < 3 and 0 < j < len(filas) - 1 else (0, 0); y_ = int(np.clip(y + dy * K, 0, h - 1)) if i < 3 else y; N[i, j] = V(izq[y_] + (bor[y_] - izq[y_]) * (f + dx), y_)
    TON = [('luz', 'oro', 'oro'), ('oro', 'luz', 'luz'), ('som', 'oro', 'som'), ('som', 'som', 'osc'), ('oro', 'luz', 'som'), ('osc', 'som', 'osc')]
    for j in range(len(filas) - 1):
        for i in range(3):
            A0, B0, C0, D0 = N[i, j], N[i + 1, j], N[i + 1, j + 1], N[i, j + 1]; par = (i + j) % 2; tr = ((A0, B0, D0), (B0, C0, D0)) if par else ((A0, B0, C0), (A0, C0, D0)); c0 = TON[min(j, 5)][i]; c1 = {'luz': 'oro', 'oro': 'oro', 'som': 'osc', 'osc': 'som'}[c0]
            for c, t in zip((c0, c1), tr):
                src = np.float32(CARAS[c][cu[c] % len(CARAS[c])]) * K; cu[c] += 1; t = np.float32(t); M = cv2.getAffineTransform(src, t); m = np.zeros((h, w), np.uint8); cv2.fillConvexPoly(m, np.round(t).astype(np.int32), 255); m = cv2.dilate(m, np.ones((3, 3), np.uint8)); z = cv2.warpAffine(T, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); L[m > 0] = z[m > 0]
                if c in ('luz', 'som'): lin.append((t[0], t[1]))
    for a, b in lin: cv2.line(L, tuple(int(v) for v in a), tuple(int(v) for v in b), (255, 222, 116), int(1.4 * K), cv2.LINE_AA)
    return cv2.GaussianBlur(L, (0, 0), .7)
FONDO = .42   # cuánto cuerpo tiene hacia atrás (1 = muy gordita)
# el mismo casco en dos vistas, punto por punto: de frente (calcado del original) y de perfil (visera hacia adelante)
CF = dict(domo=[(119, 90), (122, 70), (133, 48), (148, 33), (163, 24), (167, 14), (181, 9), (197, 7), (211, 10), (219, 20), (240, 30), (254, 45), (263, 58)],
          ala=[(119, 92), (138, 82), (160, 72), (182, 64), (205, 58), (230, 56), (263, 58), (275, 62), (282, 70), (281, 82), (268, 76), (240, 73), (210, 75), (180, 82), (150, 94), (126, 110), (113, 120), (108, 114), (110, 103)],
          n1=[(165, 18), (173, 30), (178, 48), (182, 64)], n2=[(221, 18), (226, 35), (230, 56)], h1=[(140, 48), (133, 60), (131, 77)], h2=[(150, 44), (144, 56), (143, 71)], h3=[(243, 33), (249, 42), (252, 51)])
CP = dict(domo=[(-76, 8), (-76, 30), (-67, 52), (-52, 69), (-37, 78), (-31, 86), (-12, 91), (8, 91), (28, 86), (46, 75), (60, 57), (69, 36), (73, 14)],
          ala=[(-77, 9), (-60, 6), (-38, 5), (-14, 4), (12, 5), (42, 8), (73, 14), (94, 12), (112, 3), (113, -7), (92, -6), (66, -7), (36, -11), (4, -13), (-30, -13), (-60, -12), (-80, -11), (-87, -5), (-85, 4)],
          n1=[(-37, 78), (4, 74), (42, 55), (60, 12)], n2=[(-31, 86), (24, 80), (68, 24)], h1=[(-57, 48), (-62, 36), (-62, 20)], h2=[(-44, 52), (-49, 40), (-50, 23)], h3=[(14, 52), (24, 42), (29, 29)])
def suave(P, n=60, cer=False):
    P = np.array(P, float); Q_ = np.vstack([P[-1:], P, P[:2]]) if cer else np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(1, len(Q_) - 2):
        a, b, c, d = Q_[i - 1:i + 3]; u = np.linspace(0, 1, 9)[:-1, None]; o.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3))
    return np.vstack(o + ([] if cer else [P[-1:]]))
def casco_lado(k, h, w, esp):
    """Casco entre frente (k=0) y perfil (k=1), con el color y el trazo del original. Devuelve color, máscara."""
    an_ = math.radians(10); R2 = np.array([[math.cos(an_), -math.sin(an_)], [math.sin(an_), math.cos(an_)]]); G = {}
    for n in CF: q = (np.array(CP[n], float) * .93) @ R2.T; q = np.c_[192 + q[:, 0], 97 - q[:, 1]]; q[:, 0] = 384 - q[:, 0] if esp else q[:, 0]; f = np.array(CF[n], float); q = q if not esp else q; G[n] = f * (1 - k) + q * k
    fx = lambda q: np.round(q * K * 16).astype(np.int32); ab = suave(G['ala'], cer=True); do = suave(G['domo']); m = np.zeros((h, w), np.uint8)
    for q in (np.vstack([do, G['ala'][3:4]]), ab): cv2.fillPoly(m, [fx(q)], 255, cv2.LINE_AA, 4); cv2.polylines(m, [fx(q)], True, 255, int(6.5 * K), cv2.LINE_AA, 4)
    cr = piezas()['sin'][int(40 * K), int(200 * K), :3].astype(np.float32); col = np.full((h, w, 3), cr, np.float32); col += cv2.GaussianBlur(np.random.default_rng(3).normal(0, 9, (h, w)).astype(np.float32), (0, 0), 2 * K)[..., None]; t = np.zeros((h, w), np.uint8)
    def linea(q, g): q = suave(q); L = len(q) - 1; [cv2.line(t, tuple(int(v) for v in fx(q[i])), tuple(int(v) for v in fx(q[i + 1])), 255, max(2, int(round(g(i / L) * K))), cv2.LINE_AA, 4) for i in range(L)]
    for n in ('n1', 'n2'): linea(G[n], lambda u: 3.6 + 1.2 * u)
    for n in ('h1', 'h2', 'h3'): linea(G[n], lambda u: 1.6 + 2.6 * math.sin(math.pi * min(1, u * .8 + .1)))
    cv2.polylines(t, [fx(do)], False, 255, int(7.5 * K), cv2.LINE_AA, 4); d = np.zeros((h, w), np.uint8); cv2.fillPoly(d, [fx(ab)], 255, cv2.LINE_AA, 4); t = np.minimum(t, 255 - d); cv2.polylines(t, [fx(ab)], True, 255, int(7.5 * K), cv2.LINE_AA, 4)
    i_ = t[..., None] / 255.; return (col * (1 - i_) + V(*INK) * i_).astype(np.float32), m
def giro(a, yaw, cuerpo=False):
    """Gira de verdad: el frente se corre y aparece el costado, hecho con las facetas del mismo dibujo. A 0 grados queda el original."""
    h, w = a.shape[:2]; P = piezas(); th = math.radians(abs(yaw)); esp = yaw < 0; c, s = math.cos(th), math.sin(th); out = np.zeros((h, w, 4), np.float32); mez = A.sm(1, 2.4, abs(yaw)) if cuerpo else 0
    if mez <= 0: return giro_suave(a, yaw)
    for n in ('roca',):
        iy, ix, z, filas, cx = volumen()[n]; T0 = a[..., :3][iy, ix]
        if n == 'roca': o = cv2.GaussianBlur(T0, (0, 0), 1.2); fuera = (np.abs(iy - np.arange(h)[:, None]) + np.abs(ix - np.arange(w)) > 0)[..., None]; T0 = np.where(fuera, o, T0); yy = np.arange(h)[:, None]; q = P['sin'][..., :3].astype(np.float32).sum(2); f_ = cv2.dilate((((q < 445) | (yy < 100 * K)) & (yy < np.where(np.arange(w) < 148 * K, 136 * K, 126 * K)) & (np.arange(w) > 104 * K) & (np.arange(w) < 292 * K)).astype(np.float32), np.ones((7, 7), np.uint8)); f_[int(104 * K):, int(148 * K):int(274 * K)] = 0; f_ = cv2.GaussianBlur(f_, (0, 0), 2.)[..., None]; T0 = T0 * (1 - f_) + V(253, 186, 20) * f_   # frente limpia: la sombra del casco se dibuja aparte
        mx = np.full((h, w), -1, np.float32); bk = np.zeros((h, w), np.float32); mz = np.zeros((h, w), np.float32); BO = np.full(h, np.nan); GX = {}; PR = np.interp(np.arange(h) / K, [60, 112, 165, 222, 280, 334, 390], [.72, 1.04, .80, 1.10, .84, 1.04, .6]) if n == 'roca' else np.ones(h); m = np.zeros((h, w), np.uint8); uo = np.arange(w, dtype=np.float32) - cx; uo = -uo if esp else uo
        for y in range(h):
            if filas[y] is None: continue
            x0, x1 = filas[y]
            if x1 - x0 < 12: continue
            xs = np.arange(x0, x1 + 1, 2); zz = z[y, xs]; X = xs - cx
            if esp: xs, X, zz = xs[::-1], -X[::-1], zz[::-1]
            uf = X * c + zz * s; ub = X * c - zz * s * PR[y] * FONDO; kb = int(ub.argmin()); kf = int(uf.argmax()); U = np.r_[ub[:kb + 1][::-1], uf[:kf + 1]]; U = np.maximum.accumulate(U); q = np.r_[-np.arange(kb, -1, -1.) - 1, np.arange(kf + 1.)]
            v = (uo >= U[0]) & (uo <= U[-1])
            if not v.any(): continue
            g = np.interp(uo[v], U + np.arange(len(U)) * 1e-4, q); at = g < -.5; idx = np.where(at, -g - 1, np.maximum(g, 0)); L = len(xs) - 1; pos = np.where(at, (L - idx * .9 - .06 * L), idx); mx[y, v] = np.interp(pos, np.arange(L + 1), xs); bk[y, v] = at; m[y, v] = 255; mz[y, v] = np.interp(idx, np.arange(L + 1), zz) * np.where(at, -1, 1); GX[y] = (v, at, np.interp(idx, np.arange(L + 1), X)); st = np.gradient(uf) / np.maximum(np.gradient(X), 1e-3); ma = np.nonzero((st[:int(L * .45)] > 1.75))[0]; BO[y] = X[ma[-1]] if len(ma) else X[0]
        my = np.mgrid[:h, :w][0].astype(np.float32); F = cv2.remap(T0, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        fi = np.nonzero(~np.isnan(BO))[0]; m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); c_ = max(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea); m = np.zeros_like(m); cv2.fillPoly(m, [cv2.approxPolyDP(c_, 4.5 * K, True)], 255, cv2.LINE_AA)   # silueta de roca: tramos rectos y puntas
        su = np.convolve(np.pad(BO[fi], 40, 'edge'), np.ones(81) / 81, 'valid'); fl = np.linspace(fi[0], fi[-1], 7).astype(int); zg = np.array([0, 10, -8, 12, -10, 8, 0]) * K; ub_ = np.full(h, cx); iz = np.full(h, cx)
        for y, (v, at, X) in GX.items():
            u = np.nonzero(v)[0]; q = ~at; X_ = X[q]; U_ = u[q]; o = np.argsort(X_); lim = np.interp(y, fi, su); ub_[y] = np.interp(lim, X_[o], U_[o]) if len(X_) else u[0]; iz[y] = u[-1] if esp else u[0]
        bor = np.interp(np.arange(h), fl, ub_[fl] + zg * (-1 if esp else 1)); La = facetas(F, iz, bor, fl); k = np.clip((bor[:, None] - np.arange(w)) * (-1 if esp else 1) / 2. + .5, 0, 1)[..., None]; col = F * (1 - k) + La * k; fz = np.clip(1.6 - np.abs(bor[:, None] - np.arange(w)) / (1.0 * K), 0, 1)[..., None]; col = col * (1 - .85 * fz) + V(255, 226, 124) * .85 * fz; so = np.clip((bor[:, None] - np.arange(w)) * (-1 if esp else 1) / (150. * K), 0, 1)[..., None]; col *= 1 - .20 * so
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
        m = (cv2.GaussianBlur(m, (0, 0), 2.2) > 127).astype(np.uint8) * 255; e = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17 * K // 2 * 2 + 1 - 2, 17 * K // 2 * 2 + 1 - 2)); con = cv2.GaussianBlur(cv2.dilate(m, e), (0, 0), 1.)[..., None].astype(np.float32); mi = cv2.GaussianBlur(m, (0, 0), 1.)[..., None].astype(np.float32) / 255; rgb = V(*INK) * (1 - mi) + col * mi; sobre(out, np.dstack([rgb * con / 255, con]).astype(np.float32))
    # el casco gira con ella: de perfil al caminar y, de frente, igual al original
    kp = min(1, s / math.sin(math.radians(40))); cc, ca = casco_lado(kp, h, w, esp); M = np.float32([[1, 0, (-1 if esp else 1) * 8 * K * s], [0, 1, 0]]); W_ = lambda z: cv2.warpAffine(z, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    sb = cv2.GaussianBlur(np.roll(W_(ca), int(8 * K), 0), (0, 0), 1.2)[..., None] / 255. * (out[..., 3:] > 200) * .8; out[..., :3] = out[..., :3] * (1 - sb) + V(70, 40, 14) * sb; z = W_(ca)[..., None].astype(np.float32); sobre(out, np.dstack([W_(cc) * z / 255, z]).astype(np.float32))
    return out if mez >= 1 else giro_suave(a, yaw) * (1 - mez) + out * mez
def pega(fr, a, M): sobre(fr, cv2.warpAffine(a, np.float32(M[:2]), (CW, CH), flags=cv2.INTER_LINEAR))
def t2(x, y): return np.array([[1, 0, x], [0, 1, y], [0, 0, 1.]])
def r2(g): c, s = math.cos(math.radians(g)), math.sin(math.radians(g)); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
def hueso(fr, P, g):   # solo trabaja en el recuadro del brazo o la pierna
    q = np.array([pant(p) for p in P]); m0 = int(g * Q) + 8; x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - m0, 0); x1, y1 = np.ceil(q.max(0)).astype(int) + m0; x1, y1 = min(x1, CW), min(y1, CH)
    if x1 <= x0 or y1 <= y0: return
    q = np.int32((q - (x0, y0)) * 16); m = np.zeros((y1 - y0, x1 - x0), np.uint8); n = m.copy(); cv2.polylines(m, [q], False, 255, round(g * Q), cv2.LINE_AA, 4); m = m.astype(np.float32)[..., None]; cv2.polylines(n, [q], False, 255, round(g * Q * .45), cv2.LINE_AA, 4); n = cv2.GaussianBlur(n, (0, 0), 2)[..., None] / 255.; sobre(fr[y0:y1, x0:x1], np.dstack([(V(50, 34, 20) * (1 - n) + V(70, 49, 31) * n) * m / 255, m]).astype(np.float32))
def bez(a, k, b, n=18): t = np.linspace(0, 1, n)[:, None]; return (1 - t) ** 2 * a + 2 * t * (1 - t) * k + t * t * b
CICLO = [(0, 1, 0, 24), (.10, .72, 0, 0), (.25, .05, 0, 0), (.40, -.62, 0, -14), (.50, -1, .04, -38), (.62, -.86, .30, -56), (.75, -.08, .44, -26), (.88, .78, .26, 12), (1, 1, 0, 24)]   # fase, avance, altura, punta (+ arriba)
def pisada(q):
    from numpy import interp as I
    q %= 1; k = np.array(CICLO, float); xs = np.r_[k[:-1, 0] - 1, k[:, 0], k[1:, 0] + 1]; g = np.linspace(-.05, .05, 9); g_ = np.exp(-(g / .028) ** 2); g_ /= g_.sum(); return [float((I(q + g, xs, np.r_[k[:-1, j], k[:, j], k[1:, j]]) * g_).sum()) for j in (1, 2, 3)]
def rodilla(c, t, L, adel=1):
    d = t - c; n = min(np.linalg.norm(d), 2 * L * .998); u = d / (np.linalg.norm(d) + 1e-9); return (c + t) / 2 + V(-u[1], u[0], 0) * adel * math.sqrt(max(0, L * L - n * n / 4))
def hueso2(a, k, b, r=.55): q0, q1 = a + (k - a) * r, k + (b - k) * (1 - r); return np.r_[[a], bez(q0, k, q1, 14), [b]]
PIERNA = 0.   # piernas más largas (Tito)
def fase(t): return A.recorrido(t) / 2
FRENTE = A.LLEGA + .25   # justo con los ojos cerrados pasa del giro al dibujo de frente
def lado_(t, e):
    """Entra de perfil (idea 3), en los últimos pasos se gira al público (idea 5) y termina de frente."""
    import pepa_giro as Gi
    u = .5 * A.sm(1.28, 1.68, t) + .5 * A.sm(A.LLEGA - .16, A.LLEGA + .22, t); ab = A.sm(1.46, 1.72, t) * (1 - A.sm(A.LLEGA - .14, A.LLEGA + .1, t)); return Gi.cuerpo(cara({**e, 'cej': 0}, 'X'), u, ab, e['cej'])
def cuadro(t):
    P = piezas(); e = {'feliz': 0., 'cab': 0., **A.pose(t)}; an = 1 - A.sm(A.LLEGA - .12, A.LLEGA + .16, t); yaw = e['giro'] * (.60 if e['giro'] > 25 else 1) if an else e['giro']; q_ = fase(t); yaw = e['giro'] * (1 - .27 * A.cl((e['giro'] - 20) / 40)); e['alto'] = e['alto'] * (1 - an) + an * (.36 - .065 * math.cos(4 * math.pi * (q_ - .06))); e['rol'] = e['rol'] * (1 - an) + an * 1.6 * math.sin(4 * math.pi * q_); e['ap'] *= 1 - an; e['alto'] += PIERNA; fr = np.zeros((CH, CW, 4), np.float32); a_ = e['ap']
    B0 = Tr(V(0, e['y'], 0)); B = B0 @ Tr(V(0, 1.55 + e['alto'], 0)) @ Rot('z', e['rol'] - 5 * an) @ Es(1 + a_ * .7, 1 - a_, 1) @ Es(1, 1 - .006 * abs(e['incl']) * (1 - an), 1) @ Tr(V(0, -1.55, 0)); G = B @ Rot('y', yaw); lado = 1
    vis = next((c['value'] for c in A.VIS if c['start'] <= t < c['end']), 'X')
    if e['bo'] > .43 and t > 12.9: vis = 'D'
    # piernas: cadera, rodilla y tobillo; el pie apoya de talón, queda quieto en el piso y empuja con la punta
    L = {}
    P['bota_i'][0][:416, :262] *= 0; P['bota_d'][0][:416, 134:] *= 0   # sin el resto de pierna del recorte: la pierna se dibuja entera
    for l, sg, cad in (('i', 1, (238, 368)), ('d', -1, (160, 362))):
        av, up, pit = pisada(q_ + (.5 if l == 'i' else 0)); x, y, z = e['pie_' + l]; y = up * an + y * (1 - an) + .16 * math.sin(math.pi * an) * (l == 'd'); X = (A.A * av + (.10 if l == 'i' else -.04)) * an + sg * .53 * (1 - an); spr = 'bota_i' if an > .5 else 'bota_' + l; dr = 1 if spr == 'bota_i' else -1
        anc = (252, 424) if dr > 0 else (146, 424); bola = ((236, 534) if pit > 0 else (322, 534)) if an > .5 else ((292, 534) if dr > 0 else (106, 534)); pit = -pit * an + e['t' + l] * dr * (1 - an) * (1 if A.alto_salto(t) else 0)
        M = t2(*pant(V(X, 1.16 + y + e['y'], 0))) @ np.diag([Q, Q, 1]) @ t2(-anc[0], -anc[1]) @ t2(*bola) @ r2(pit) @ t2(-bola[0], -bola[1]); tb = (M @ V(anc[0], anc[1] + 5, 1))[:2]; tb = V((tb[0] - CW / 2) / PX, (CH - PISO - tb[1]) / PX, 0)
        c = ap(G, u_(*cad)); c[2] = 0; w_ = ap(B, V(.12 if l == 'i' else -.02, 1.64, 0)); w_[2] = 0; c = c * (1 - an) + w_ * an; k0 = (c + tb) / 2 + V(sg * .04, 0, 0); k1 = rodilla(c, tb, .46 + PIERNA / 2); k = k0 * (1 - an) + k1 * an; L[l] = (hueso2(c, k, tb, .5), M, spr)
    pierna = lambda l: (hueso(fr, L[l][0], 27), pega(fr, P[L[l][2]][0], L[l][1]))
    if an <= .5: pierna('i'); pierna('d')
    # brazos: hombro, codo y muñeca; el guante es el del dibujo, espejado del lado que toca
    def brazo(l):
        sg = 1 if l == 'i' else -1; HU = .76; s = {'suelta': 'punio'}.get(e['s' + l], e['s' + l]); h = ap(G, u_(*((330, 250) if sg > 0 else (100, 262)), .1)); m = ap(B @ Rot('y', yaw), e['m' + l]); m = h + (m - h) * (.74 if s == 'punio' else .80 if s == 'indice' else .86); d = m - h; n = np.linalg.norm(d); n2 = min(n, 2 * HU * .995); u = d / (n + 1e-9); m = h + u * n2; co = di(G, e['c' + l]); co = nz(co - u * (co @ u)); k = h + u * n2 / 2 + co * math.sqrt(max(0, HU ** 2 - n2 * n2 / 4)); f = di(G, e['f' + l]);
        q0, q1 = h + (k - h) * .22, k + (m - k) * .72; k = k + (k - (h + m) / 2) * .16; rr = .3
        if an > 0:   # al caminar: brazo doblado en el codo, alterna con la pierna de su lado
            fz = 2 * math.pi * (q_ + (.5 if sg > 0 else 0)); sw = -math.cos(fz - .25); al = math.radians(-9 + 27 * sw); be = al + math.radians(27 + 13 * -math.cos(fz - .7)); h1 = ap(B, V(.52 if sg > 0 else -.42, 2.62, 0)); h1[2] = 0; k1 = h1 + .60 * V(math.sin(al), -math.cos(al), 0); m1 = k1 + .50 * V(math.sin(be), -math.cos(be), 0); f1 = V(math.sin(be + .12), -math.cos(be + .12), 0); h, k, m, f = (a0 * (1 - an) + a1 * an for a0, a1 in ((h, h1), (k, k1), (m, m1), (f, f1))); q0, q1 = h + (k - h) * (.22 + .38 * an), k + (m - k) * (.72 - .32 * an)
        q = np.r_[[h], bez(q0, k, q1), [m]]
        im, esc, anc, pun, base = P[s]; arriba = f[1] > 0; esp = (sg != base) if s != 'indice' else ((sg > 0) != arriba)
        if s == 'palma' and f[0] * sg < 0: esp = not esp   # mano al pecho: los dedos cruzan
        ang = math.degrees(math.atan2(-f[1], f[0])); b = math.degrees(math.atan2(pun[1] - anc[1], pun[0] - anc[0])); F = np.diag([-1., 1, 1]) if esp else np.eye(3); b = 180 - b if esp else b; return q, im, t2(*pant(m)) @ np.diag([Q * esc, Q * esc, 1]) @ r2(ang - b) @ F @ t2(-anc[0], -anc[1]), e['m' + l]
    bi, bd = brazo('i'), brazo('d'); del_i = bi[3][0] < 1.5 and an < .5; atras = [] if del_i else [bi]
    for q, im, M, _ in atras: hueso(fr, q, 26)
    if an > .5: pega(fr, bi[1], bi[2]); pierna('i'); pierna('d')   # de costado: brazo de atrás, piernas, cuerpo, brazo de adelante
    c = lado_(t, e) if t < FRENTE else giro(cara(e, vis), yaw); s = B[:2, :2]; o = pant(ap(B, u_(0, 540))); M = np.eye(3); M[:2, 0] = V(s[0, 0], -s[1, 0]) * Q / K; M[:2, 1] = V(-s[0, 1], s[1, 1]) * Q / K; M[:2, 2] = pant(ap(B, u_(0, 0))); pega(fr, c, M)
    if del_i: hueso(fr, bi[0], 26)
    if an <= .5: pega(fr, bi[1], bi[2])
    hueso(fr, bd[0], 26); pega(fr, bd[1], bd[2]); fr = fr.clip(0, 255); al = np.maximum(fr[..., 3:], 1e-3); return np.dstack([fr[..., :3] * 255 / al, fr[..., 3]]).clip(0, 255).astype(np.uint8)
def guarda(a): f, D = a; Image.fromarray(cuadro(f / A.FPS)).save(f'{D}/{f:04d}.png', compress_level=1)
if __name__ == '__main__':
    cv2.setNumThreads(1)
    if sys.argv[1] == 'dibujar':
        os.makedirs(sys.argv[2], exist_ok=True)
        with Pool(4) as p: p.map(guarda, [(f, sys.argv[2]) for f in range(A.N)], 6)
    elif sys.argv[1] == 'armar': A.SOMBRA, A.TONO = -8, (1, 1, 1); A.armar(*sys.argv[2:4])   # sin tocar los colores de Pepa
    else:
        T = [float(x) for x in sys.argv[3].split(',')]; n = int(sys.argv[4]) if len(sys.argv) > 4 else 5; w = 1900 // n
        with Pool(4) as p: F = p.map(cuadro, T)
        o = Image.new('RGB', (n * w, math.ceil(len(F) / n) * w), (201, 160, 106))
        for i, q in enumerate(F): q = Image.fromarray(q).resize((w, w * CH // CW), 1); o.paste(q, (i % n * w, i // n * w), q)
        o.save(sys.argv[2], quality=93)
