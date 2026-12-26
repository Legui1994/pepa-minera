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
    for i, x0 in enumerate((150, 230)): s = np.zeros((h, w), np.float32); s[108:134, x0:x0 + 42] = tin[108:134, x0:x0 + 42] * 255; P['ceja%d' % i] = s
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
def giro(a, yaw):   # la roca tiene panza: al girar, la cara se corre y los bordes se achican
    h, w = a.shape[:2]; y, x = np.mgrid[:h, :w].astype(np.float32); cx = 205 * K; X, Y = (x - cx) / (100 * K), (232 * K - y) / (100 * K); s, c = math.sin(math.radians(yaw)), math.cos(math.radians(yaw)); q = X / c
    for _ in range(14): q = (X - .62 * np.clip(1 - (q / 1.62) ** 2 - (Y / 1.95) ** 2, 0, 1) * s * 1.25) / c
    return cv2.remap(a, q * 100 * K + cx, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
def pega(fr, a, M): sobre(fr, cv2.warpAffine(a, np.float32(M[:2]), (CW, CH), flags=cv2.INTER_LINEAR))
def t2(x, y): return np.array([[1, 0, x], [0, 1, y], [0, 0, 1.]])
def r2(g): c, s = math.cos(math.radians(g)), math.sin(math.radians(g)); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
def hueso(fr, P, g):
    m = np.zeros((CH, CW), np.uint8); q = np.int32(np.array([pant(p) for p in P]) * 16); cv2.polylines(m, [q], False, 255, round(g * Q), cv2.LINE_AA, 4); m = m.astype(np.float32)[..., None]; n = np.zeros((CH, CW), np.uint8); cv2.polylines(n, [q], False, 255, round(g * Q * .45), cv2.LINE_AA, 4); n = cv2.GaussianBlur(n, (0, 0), 2)[..., None] / 255.; sobre(fr, np.dstack([(V(50, 34, 20) * (1 - n) + V(70, 49, 31) * n) * m / 255, m]).astype(np.float32))
def bez(a, k, b, n=18): t = np.linspace(0, 1, n)[:, None]; return (1 - t) ** 2 * a + 2 * t * (1 - t) * k + t * t * b
def cuadro(t):
    P = piezas(); e = {'feliz': 0., 'cab': 0., **A.pose(t)}; an = 1 - A.sm(A.LLEGA - .12, A.LLEGA + .16, t); yaw = e['giro'] * (.60 if e['giro'] > 25 else 1) if an else e['giro']; yaw = e['giro'] * (1 - .42 * A.cl((e['giro'] - 20) / 40)); fr = np.zeros((CH, CW, 4), np.float32); a_ = e['ap']
    B0 = Tr(V(0, e['y'], 0)); B = B0 @ Tr(V(0, 1.55 + e['alto'], 0)) @ Rot('z', e['rol'] - e['incl'] * an) @ Es(1 + a_ * .7, 1 - a_, 1) @ Es(1, 1 - .006 * abs(e['incl']) * (1 - an), 1) @ Tr(V(0, -1.55, 0)); G = B @ Rot('y', yaw); lado = 1
    vis = next((c['value'] for c in A.VIS if c['start'] <= t < c['end']), 'X')
    if e['bo'] > .43 and t > 12.9: vis = 'D'
    # piernas
    L = []
    for l, sg, cad in (('i', 1, (238, 368)), ('d', -1, (160, 362))):
        x, y, z = e['pie_' + l]; X = z * an + sg * .53 * (1 - an) + sg * .06 * an + (.02 if sg > 0 else -.02); spr = 'bota_i' if an > .5 else 'bota_' + l; anc, bola = ((252, 424), (292, 534)) if spr == 'bota_i' else ((146, 424), (106, 534)); pit = e['t' + l] * (1 if spr == 'bota_i' else -1); M = t2(*pant(V(X, 1.16 + y + e['y'], 0))) @ np.diag([Q, Q, 1]) @ t2(-anc[0], -anc[1]) @ t2(*bola) @ r2(pit) @ t2(-bola[0], -bola[1]); tob = (M @ V(anc[0], anc[1] + 5, 1))[:2]; tob = V((tob[0] - CW / 2) / PX, (CH - PISO - tob[1]) / PX, 0)
        c = ap(G, u_(*cad)); c[2] = 0; d = tob - c; n = np.linalg.norm(d[:2]); rod = V(-d[1], d[0], 0) / (n + 1e-6) * (1 if an > .5 else sg * .5); k = (c + tob) / 2 + rod * math.sqrt(max(0, .33 ** 2 - n * n / 4)) * 1.6; L.append((bez(c, k, tob), M, spr))
    for q, M, spr in L: hueso(fr, q, 27); pega(fr, P[spr][0], M)
    # brazos: hombro, codo y muñeca; el guante es el del dibujo, espejado del lado que toca
    def brazo(l):
        sg = 1 if l == 'i' else -1; HU = .76; s = {'suelta': 'punio'}.get(e['s' + l], e['s' + l]); h = ap(G, u_(*((330, 250) if sg > 0 else (100, 262)), .1)); m = ap(B @ Rot('y', yaw), e['m' + l]); m = h + (m - h) * (.74 if s == 'punio' else .80 if s == 'indice' else .86); d = m - h; n = np.linalg.norm(d); n2 = min(n, 2 * HU * .995); u = d / (n + 1e-9); m = h + u * n2; co = di(G, e['c' + l]); co = nz(co - u * (co @ u)); k = h + u * n2 / 2 + co * math.sqrt(max(0, HU ** 2 - n2 * n2 / 4)); f = di(G, e['f' + l]);
        q0, q1 = h + (k - h) * .22, k + (m - k) * .72; k = k + (k - (h + m) / 2) * .16; q = np.r_[[h], bez(q0, k, q1), [m]]
        im, esc, anc, pun, base = P[s]; arriba = f[1] > 0; esp = (sg != base) if s != 'indice' else ((sg > 0) != arriba)
        if s == 'palma' and f[0] * sg < 0: esp = not esp   # mano al pecho: los dedos cruzan
        ang = math.degrees(math.atan2(-f[1], f[0])); b = math.degrees(math.atan2(pun[1] - anc[1], pun[0] - anc[0])); F = np.diag([-1., 1, 1]) if esp else np.eye(3); b = 180 - b if esp else b; return q, im, t2(*pant(m)) @ np.diag([Q * esc, Q * esc, 1]) @ r2(ang - b) @ F @ t2(-anc[0], -anc[1]), e['m' + l]
    bi, bd = brazo('i'), brazo('d'); del_i = bi[3][0] < 1.5 and an < .5; atras = [] if del_i else [bi]
    for q, im, M, _ in atras: hueso(fr, q, 26)
    if an > .5: pega(fr, bi[1], bi[2])
    c = giro(cara(e, vis), yaw); s = B[:2, :2]; o = pant(ap(B, u_(0, 540))); M = np.eye(3); M[:2, 0] = V(s[0, 0], -s[1, 0]) * Q / K; M[:2, 1] = V(-s[0, 1], s[1, 1]) * Q / K; M[:2, 2] = pant(ap(B, u_(0, 0))); pega(fr, c, M)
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
