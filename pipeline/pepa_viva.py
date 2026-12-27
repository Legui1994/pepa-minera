"""Pepa articulada (brazos, piernas, manos y giro de cabeza) sobre una mina en capas con profundidad. Sin créditos.
Uso: python3 pipeline/pepa_viva.py salida.mp4            (video completo)
     python3 pipeline/pepa_viva.py salida.jpg 0.5,1.2    (cuadros sueltos)
Las piezas salen de assets/anim (saludo y explicando); la mina, de assets/backgrounds/mina_oro_sanjuan.png."""
import math, os, subprocess, sys
from functools import lru_cache
from multiprocessing import Pool
import cv2, numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import short2d as Z, audio_reel as AR
cv2.setNumThreads(1)
R = Z.ROOT + '/'; W, H, FPS, DUR = 1080, 1920, 30, 10.4; N = int(DUR * FPS); SC = 1.36; GY = 1475; U0 = np.array([200., 540.])
INK = (54, 38, 22); cl = Z.clamp; sm = lambda a, b, t: (lambda k: k * k * (3 - 2 * k))(cl((t - a) / (b - a)))
# --- tiempos
LLEGA, SALUDA, SENALA, SALTA = 3.0, 3.35, 6.0, 8.75; PASO = 100 * SC; X0, X1 = -215, -215 + 8 * PASO

def pre(im): a = im.astype(np.float32); a[..., :3] *= a[..., 3:] / 255; return a
def sobre(b, s): b *= 1 - s[..., 3:] / 255; b += s[..., :b.shape[2]]
def recorte(n, P):
    a = np.array(Image.open(R + f'assets/anim/{n}.png').convert('RGBA')); m = np.zeros(a.shape[:2], np.uint8); cv2.fillPoly(m, [np.int32(P)], 255, cv2.LINE_AA); a[..., 3] = cv2.min(a[..., 3], m); return a

# ---------- personaje
CUERPO = [(95, 0), (354, 0), (354, 140), (366, 182), (357, 212), (335, 243), (332, 265), (341, 290), (300, 338), (285, 352), (262, 391), (245, 386), (225, 375), (195, 364), (160, 371), (135, 376), (113, 352), (88, 318), (90, 290), (95, 270), (92, 256), (62, 244), (48, 220), (13, 170), (70, 106), (99, 116)]
@lru_cache(None)
def piezas():
    P = {}; mt = __import__('json').load(open(R + 'assets/anim/assets.json'))['saludo']['visemes']
    for e in ('open', 'blink'):
        for b in 'DX':
            im = Image.open(R + f'assets/anim/saludo_{e}.png').convert('RGBA'); im.alpha_composite(Image.open(R + f'assets/anim/saludo_m{b}.png').convert('RGBA'), tuple(mt[b])); a = np.array(im); m = np.zeros(a.shape[:2], np.uint8); cv2.fillPoly(m, [np.int32(CUERPO)], 255, cv2.LINE_AA); a[..., 3] = cv2.min(a[..., 3], m)
            P[e + b] = a[:400, :380]
    P['abierta'] = recorte('saludo_open', [(356, 120), (380, 84), (415, 84), (425, 105), (455, 106), (476, 140), (476, 162), (440, 190), (426, 212), (392, 212), (368, 194)])
    P['punio'] = recorte('saludo_open', [(18, 316), (76, 316), (96, 370), (96, 396), (60, 418), (0, 398), (0, 362), (20, 340)])
    P['palma'] = recorte('explicando_open', [(413, 232), (432, 222), (436, 195), (450, 180), (466, 185), (473, 211), (515, 205), (533, 232), (515, 259), (470, 273), (447, 283), (425, 276), (413, 258)])
    P['bota_d'] = recorte('saludo_open', [(216, 411), (296, 411), (360, 470), (360, 542), (216, 542)]); P['bota_i'] = recorte('saludo_open', [(100, 411), (178, 411), (182, 542), (40, 542), (40, 480)])
    # volumen: luz suave desde arriba a la derecha
    h, w = 400, 380; y, x = np.mgrid[:h, :w].astype(np.float32); nx, ny = (x - 190) / 190, (y - 215) / 200; P['luz'] = np.clip(1.0 + .13 * nx - .15 * ny - .10 * np.clip(nx * nx + ny * ny - .35, 0, 1), .72, 1.2)[..., None]
    return P
def giro(a, yaw, pit):   # la cara se corre más que el borde: parece que gira la cabeza
    h, w = a.shape[:2]; y, x = np.mgrid[:h, :w].astype(np.float32); k = np.clip(1 - ((x - 195) / 172) ** 2 - ((y - 215) / 165) ** 2, 0, 1); k = k * k * (3 - 2 * k)
    return cv2.remap(a, x - yaw * 21 * k, y - pit * 15 * k, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
def T(x, y): return np.array([[1, 0, x], [0, 1, y], [0, 0, 1.]])
def E(a, b): return np.diag([a, b, 1.])
def Ro(g): c, s = math.cos(math.radians(g)), math.sin(math.radians(g)); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
def pieza(fr, a, M): sobre(fr, cv2.warpAffine(pre(a), M[:2], (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT))
def tubo(fr, a, b, L, lado, g):   # brazo o pierna de manguera: curva entre dos puntos
    a, b = np.array(a, float), np.array(b, float); d = b - a; n = np.linalg.norm(d) + 1e-6; c = (a + b) / 2 + lado * np.array([-d[1], d[0]]) / n * math.sqrt(max(0, L * L - n * n)) * .85
    t = np.linspace(0, 1, 24)[:, None]; q = (1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b; m = np.zeros((H, W), np.uint8); cv2.polylines(m, [np.int32(q * 16)], False, 255, max(2, round(g)), cv2.LINE_AA, 4)
    s = np.zeros((H, W, 4), np.float32); s[..., 3] = m; s[..., :3] = np.array(INK, np.float32) * (m[..., None] / 255.); sobre(fr, s); v = b - c; return math.degrees(math.atan2(v[1], v[0]))

def resorte(obj, w=15., z=.5):   # las manos llegan con rebote, no en seco
    o = np.array(obj, float); y = o[0].copy(); v = np.zeros_like(y); S = []; dt = 1 / FPS / 4
    for g in o:
        for _ in range(4): v += ((g - y) * w * w - 2 * z * w * v) * dt; y = y + v * dt
        S.append(y.copy())
    return np.array(S)
def recorrido(t): return (X1 - X0) * (lambda k: k if k < .8 else .8 + .2 * math.sin((k - .8) / .3183 * math.pi / 2) * 1.0 if k < 1 else 1)(cl(t / LLEGA))
@lru_cache(None)
def estados():
    A, B, G = [], [], []
    for f in range(N):
        t = f / FPS; ph = recorrido(t) / PASO * math.pi; an = 1 - sm(LLEGA - .25, LLEGA + .05, t); s = math.sin(ph)
        i = np.array([60 + 62 * s * an, 372 - 26 * abs(s) * an]); d = np.array([372 - 70 * s * an, 366 - 26 * abs(s) * an]); gi, gd = 100 - 30 * s * an, 80 - 30 * s * an
        if t >= LLEGA + .05: i = np.array([42 + 4 * math.sin(t * 2.4), 350.]); gi = 96; d = np.array([366., 372]); gd = 84
        if SALUDA <= t < SENALA - .25: q = math.sin((t - SALUDA) * 11.5); d = np.array([396 + 15 * q, 160 - 6 * abs(q)]); gd = -90 + 26 * q
        if SENALA - .25 <= t < SENALA: d = np.array([392., 330]); gd = 60; i = np.array([30., 330])
        if SENALA <= t < SALTA - .2: d = np.array([398., 150 + 7 * math.sin((t - SENALA) * 7)]); gd = -24; i = np.array([52., 330]); gi = 70
        if SALTA - .2 <= t < SALTA: d = np.array([376., 372]); i = np.array([40., 372]); gd = gi = 90
        if t >= SALTA: q = 9 * math.sin(t * 13); d = np.array([428 + q, 126.]); i = np.array([-22 + q, 132.]); gd = -72 + q; gi = -108 + q
        A.append(i); B.append(d); G.append((gi, gd))
    return resorte(A), resorte(B), resorte([[x] for x, _ in G], 17, .5)[:, 0], resorte([[x] for _, x in G], 17, .5)[:, 0]
def salto(t): u = (t - SALTA) / .62; return 4 * u * (1 - u) if 0 < u < 1 else 0
def aplaste(t):   # >0 se agacha, <0 se estira
    k = .13 * sm(SALTA - .2, SALTA - .05, t) * (1 - sm(SALTA - .03, SALTA + .05, t)); k -= .09 * sm(SALTA, SALTA + .08, t) * (1 - sm(SALTA + .15, SALTA + .45, t))
    u = t - SALTA - .62; k += .15 * math.exp(-7 * u) * math.cos(17 * u) if u > 0 else 0; u = t - LLEGA; k += .07 * math.exp(-6 * u) * math.sin(16 * u) if u > 0 else 0; return k
def pepa(f, X):
    t = f / FPS; P = piezas(); hi, hd, gi, gd = (x[f] for x in estados()); fr = np.zeros((H, W, 4), np.float32); an = 1 - sm(LLEGA - .25, LLEGA + .05, t); ph = recorrido(t) / PASO * math.pi; alt = 135 * salto(t); ap = aplaste(t)
    B0 = T(X, GY - alt) @ E(SC, SC) @ T(-U0[0], -U0[1]); quieto = 1 - an
    bob = -9 * abs(math.sin(ph)) * an + 3 * an - 2.5 * math.sin(t * 3.4) * quieto; lean = 6 * an + 2.2 * math.sin(ph) * an + quieto * (2.6 * math.sin(t * 2.6) + (-5 * sm(SENALA, SENALA + .2, t) * (1 - sm(SALTA - .3, SALTA, t))))
    B = B0 @ T(200, 420 + bob + 60 * ap) @ Ro(lean) @ E(1 + ap * .8, 1 - ap) @ T(-200, -420); pt = lambda M, x, y: (M @ np.array([x, y, 1.]))[:2]
    # piernas
    pies = []
    for k, (cad, rep, bota, anc) in enumerate((((160, 366), (140, 0), 'bota_i', (146, 424)), ((238, 372), (258, 0), 'bota_d', (252, 424)))):
        q = (ph / math.pi + k) % 2; dx, up, pit = ((50 - 100 * q, 0, -16 * max(0, 1 - q * 5) + 22 * max(0, q - .75) * 4 * .8) if q < 1 else (-50 + 100 * (q - 1), 34 * math.sin((q - 1) * math.pi), 20 * math.cos((q - 1) * math.pi) * .9 - 8 * (q - 1)))
        ax = (200 + (k * 2 - 1) * 14 + dx) * an + rep[0] * quieto; ay = 424 - up * an; pit *= an
        if alt > 0: ay += 10; pit = (18 if k else -18) * salto(t)
        pies.append((k, cad, ax, ay, pit, 'bota_d' if an > .5 else bota))
    for k, cad, ax, ay, pit, bota in (pies if not an > .5 else [pies[1], pies[0]]):
        anc = (252, 424) if bota == 'bota_d' else (146, 424); tubo(fr, pt(B, *cad), pt(B0, ax, ay + 4), 74 * SC, -1 if an > .5 else (1 if k == 0 else -1) * .5, 24 * SC); piv = (290, 535) if bota == 'bota_d' else (110, 535)
        M = B0 @ T(ax - anc[0], ay - anc[1]) @ T(*piv) @ Ro(pit) @ T(-piv[0], -piv[1]); pieza(fr, P[bota], M)
    # brazo derecho (atrás), cuerpo y brazo izquierdo (adelante)
    def brazo(hom, mano, g, lado, spr, espejo=False):
        a, b = pt(B, *hom), pt(B, *mano); tubo(fr, a, b, 150 * SC, lado, 23 * SC); anc, ang = {'abierta': ((409, 203), -90), 'punio': ((48, 322), 90), 'palma': ((420, 252), 0)}[spr]
        pieza(fr, P[spr], T(*b) @ E(SC, SC) @ Ro(g + lean - 0) @ (E(1, -1) if espejo else np.eye(3)) @ Ro(-ang) @ T(-anc[0], -anc[1]))
    sd = 'abierta' if SALUDA <= t < SENALA - .2 or t >= SALTA else 'palma' if SENALA - .03 <= t < SALTA - .1 else 'punio'
    brazo((326, 250), hd, gd, -1 if hd[1] < 300 else -.8, sd)
    yaw = .95 * an - .1 * quieto + quieto * .25 * math.sin(t * 1.5) + .5 * sm(SENALA, SENALA + .25, t) * (1 - sm(SALTA - .2, SALTA, t)); pit = -.9 * sm(SENALA, SENALA + .25, t) * (1 - sm(SALTA - .2, SALTA, t)) - .5 * salto(t)
    ojo = 'blink' if any(0 <= t - b < .11 for b in (1.3, 3.15, 4.7, 7.3, 9.9)) or 0 <= t - SALTA + .16 < .12 else 'open'; boca = 'X' if t < LLEGA + .1 or SENALA - .3 < t < SENALA else 'D'
    a = P[ojo + boca].astype(np.float32); a[..., :3] = np.clip(a[..., :3] * P['luz'], 0, 255); pieza(fr, giro(a, yaw, pit), B)
    si = 'abierta' if t >= SALTA else 'punio'; brazo((100, 262), hi, gi, 1 if hi[1] < 300 else .8, si, espejo=si == 'abierta')
    return fr, alt

# ---------- mina en capas
K = H / 1168.
@lru_cache(None)
def capas():
    im = np.array(Image.open(R + 'assets/backgrounds/mina_oro_sanjuan.png').convert('RGB')); h, w = im.shape[:2]; L = im.mean(2); y, x = np.mgrid[:h, :w]
    fil = np.interp(np.arange(w), [0, 60, 100, 180, 200, 235, 270, 320, 350, 385, 440, 497, 540, 590, 655, 700, 745, 770, 800, 880], [322, 330, 318, 302, 296, 308, 330, 335, 355, 366, 360, 350, 365, 384, 372, 384, 397, 385, 374, 387]).astype(int)
    for c in range(w): q = L[fil[c] - 9:fil[c] + 10, c]; fil[c] += int(np.argmin(q)) - 10
    az = cv2.GaussianBlur(im.astype(np.float32), (3, 3), 0); az = az[..., 2] - az[..., 0]   # picos grises: donde deja de ser azul
    for c in range(372, 764): y0 = 343 if c < 590 else 351; q = np.where(az[y0:430, c] < 14)[0]; fil[c] = y0 + (q[0] if len(q) else 40)
    fil = np.array([int(np.median(fil[max(0, c - 4):c + 5])) for c in range(w)]); ed = np.interp(np.arange(w), [0, 60, 145, 275, 310, 365, 395, 470, 500, 560, 600, 655, 700, 770, 800, 840, 880], [410, 420, 450, 455, 482, 486, 508, 512, 538, 545, 580, 575, 604, 612, 628, 632, 668]).astype(int)
    for c in range(w): s = L[ed[c] - 9:ed[c] + 10, c]; ed[c] += int(np.argmin(s)) - 9
    ed = np.array([int(np.median(ed[max(0, c - 5):c + 6])) for c in range(w)]); cielo = y < fil[None]; mina = y >= ed[None] - 2; f32 = im.astype(np.float32)
    # cielo limpio + nubes sueltas
    nube = (cielo & (f32[..., 0] > f32[..., 2] + 28) & (y > 205)).astype(np.uint8) * 255; nube = cv2.morphologyEx(nube, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)); nube = cv2.morphologyEx(nube, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    fila = np.array([np.median(im[r][cielo[r] & (nube[r] == 0)], 0) if (cielo[r] & (nube[r] == 0)).sum() > 30 else [np.nan] * 3 for r in range(h)]); ok = ~np.isnan(fila[:, 0]); fila = np.stack([np.interp(np.arange(h), np.where(ok)[0], fila[ok, c]) for c in range(3)], 1); fila = cv2.GaussianBlur(fila.astype(np.float32), (1, 31), 0)
    sk = np.repeat(fila[:, None], w, 1) + (np.random.default_rng(2).random((h, w, 1)) - .5) * 9; C = [np.dstack([im, cv2.GaussianBlur(np.where(x < 420 if k == 0 else x >= 420, nube, 0).astype(np.uint8), (3, 3), 0)]) for k in (0, 1)]
    for c in C: c[fil[None].repeat(h, 0) - 3 <= y] = 0
    def tapar(b, m, r=9): m = m.astype(np.uint8) * 255; return cv2.inpaint(b, m, r, cv2.INPAINT_TELEA)
    ce = tapar(im, mina & (y < ed[None] + 46)); ce = np.dstack([ce, (y >= fil[None] - 1).astype(np.uint8) * 255])
    def objeto(x0, y0, x1, y1):
        m = np.zeros((h, w), np.uint8); cv2.grabCut(cv2.cvtColor(im, cv2.COLOR_RGB2BGR), m, (x0, y0, x1 - x0, y1 - y0), np.zeros((1, 65)), np.zeros((1, 65)), 5, cv2.GC_INIT_WITH_RECT); m = ((m == 1) | (m == 3)).astype(np.uint8); n, lb, st, _ = cv2.connectedComponentsWithStats(m); return lb == 1 + int(np.argmax(st[1:, 4]))
    cam = objeto(116, 750, 251, 848); cam = cv2.morphologyEx(cam.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)) > 0
    fren = np.zeros((h, w), np.uint8); cv2.fillPoly(fren, [np.int32([(0, 1012), (60, 1012), (125, 1000), (200, 1040), (262, 1010), (320, 1075), (400, 1085), (470, 1100), (560, 1112), (640, 1140), (705, 1150), (760, 1168), (0, 1168)])], 1); cac = objeto(312, 910, 418, 1108); fren = (fren > 0) | cac | objeto(446, 1000, 498, 1102)
    d = cv2.dilate; k5 = np.ones((7, 7), np.uint8); mi = tapar(im, d((cam | (fren & (d((~fren).astype(np.uint8), np.ones((75, 75), np.uint8)) > 0))).astype(np.uint8), k5) > 0, 7)
    ar = im[885 + np.abs((y - 885) % 200 - 100).astype(int), 540 + np.abs((x % 600) - 300)].astype(np.float32); mk = cv2.GaussianBlur((d((fren & (y > 880)).astype(np.uint8), np.ones((9, 9), np.uint8)) * 1.0).astype(np.float32), (0, 0), 3)[..., None]; mi = (mi * (1 - mk) + ar * mk).astype(np.uint8)   # arena detrás de los cactus
    soft = lambda m: cv2.GaussianBlur(m.astype(np.uint8) * 255, (3, 3), 0); mi = np.dstack([mi, mina.astype(np.uint8) * 255]); fr = np.dstack([im, soft(fren)]); cm = np.dstack([im, soft(cam)])[745:852, 110:256]; cc = np.dstack([im, soft(cac)])[905:1110, 308:420]
    g = lambda a: cv2.resize(pre(a), None, fx=K, fy=K, interpolation=cv2.INTER_CUBIC).clip(0, 255); big = cv2.resize(pre(cc), None, fx=6.2, fy=6.2, interpolation=cv2.INTER_CUBIC).clip(0, 255); big[..., :3] *= .5; big = cv2.GaussianBlur(big, (0, 0), 9)
    return dict(sky=cv2.resize(sk.astype(np.float32), None, fx=K, fy=K), nubes=[g(c) for c in C], cerros=g(ce), mina=g(mi), frente=g(fr), camion=g(cm), cactus=big)
def camara(t): return 25 + 300 * sm(.1, LLEGA + .25, t), 1.055 + .075 * sm(SALUDA, SALUDA + 1.2, t) - .05 * sm(SENALA - .3, SENALA + .4, t) + .05 * sm(SALTA - .3, SALTA + .5, t)
FX, FY = 560, 1080
def ver(a, cam, z, p, dx=0, dy=0, borde=cv2.BORDER_CONSTANT):   # p = cercanía: 0 lejos, 1 donde pisa Pepa
    zz = 1.055 + (z - 1.055) * p; s = 180 + (cam - 180) * p; M = np.float32([[zz, 0, (dx - s - FX) * zz + FX], [0, zz, (dy - FY) * zz + FY + (GY - FY) * (1 - zz) * 0]]); return cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=borde)
def ver_piso(a, cam, z):   # el piso no es una lámina: cada fila tiene su propia distancia
    y, x = np.mgrid[:H, :W].astype(np.float32); sy = (y - FY) / z + FY; p = np.interp(sy[:, 0], [600, 1080, GY, H], [.72, .84, 1., 1.16]).astype(np.float32)[:, None]; zz = 1.055 + (z - 1.055) * p; return cv2.remap(a, (x - FX) / zz + FX + 180 + (cam - 180) * p, (y - FY) / zz + FY, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
PISADAS = [(X0 + k * PASO + 50 * SC, None) for k in range(9)]
def t_de(d): return next((f / FPS for f in range(N) if recorrido(f / FPS) >= d - 1), 0)
TP = [t_de(k * PASO) for k in range(1, 9)]
def polvo(fr, X, Y, u, esc=1., sem=0):
    if not 0 <= u < 1: return
    r = np.random.default_rng(sem); L = np.zeros(fr.shape[:2], np.float32)
    for _ in range(7): a, v = r.uniform(-1, 1), r.uniform(.4, 1); cv2.circle(L, (int(X + a * 95 * esc * (.3 + u)), int(Y - v * 46 * esc * u)), int((12 + 26 * v * u) * esc), .5 * (1 - u) ** 1.4, -1, cv2.LINE_AA)
    L = cv2.GaussianBlur(L, (0, 0), 5)[..., None]; fr *= 1 - L; fr += L * np.array((250, 214, 160), np.float32)

def cuadro(f):
    t = f / FPS; C = capas(); cam, z = camara(t); fr = cv2.resize(C['sky'][:, :W], (W, H)).copy()
    for k, n in enumerate(C['nubes']): sobre(fr, ver(n, cam, z, .12, dx=(26 if k == 0 else 34) * (t - 3), dy=(-14 if k else -22)))
    sobre(fr, ver(C['cerros'], cam, z, .4, borde=cv2.BORDER_REPLICATE)); sobre(fr, ver_piso(C['mina'], cam, z))
    a = C['camion']; dxi = -34 + 25 * t; av = dxi * K; ea = 1 - .0011 * max(0, dxi); full = np.zeros((H, W, 4), np.float32); p = .88; zz = 1.055 + (z - 1.055) * p; s = 180 + (cam - 180) * p; tx, ty = 110 * K + av, 745 * K - av * (.10 if av < 0 else .27) + 107 * K * (1 - ea) + 2 * math.sin(t * 23); qx, qy = (tx - s - FX) * zz + FX, (ty - FY) * zz + FY
    for j in range(7): u = (t * .9 + j / 7) % 1; polvo(fr, qx + 30 * zz - 130 * u, qy + 158 * zz * ea, u, 1.0, j)
    full = cv2.warpAffine(a, np.float32([[zz * ea, 0, qx], [0, zz * ea, qy]]), (W, H)); sobre(fr, full)
    im = Image.new('RGBA', (W, H)); w = math.sin(t * 2.2)
    def tx(L, hl, a, b, s, yy=350):
        if a <= t < b: Z.put(im, Z.outlined(L, s, hl), W / 2, yy, Z.back(cl((t - a) / .28)) if a else 1, w, cl((b - t) / .12))
    tx(('¿QUIÉN LLEGÓ', 'A LA MINA?'), (1,), 0, SALUDA - .1, 124); tx(('¡HOLA,', 'SAN JUAN!'), (1,), SALUDA, SENALA - .1, 140)
    if SENALA <= t: Z.put(im, Z.tarjeta('PEPA MINERA', 'Trabajo y minería', 'Las noticias de San Juan', Z.TEAL), W / 2, 380, Z.back(cl((t - SENALA - .08) / .3)), w * .7)
    sobre(fr, pre(np.array(im)))
    X = X0 + recorrido(t); pj, alt = pepa(f, X - cam + 25); Zp = np.float32([[z / 1.055, 0, FX * (1 - z / 1.055)], [0, z / 1.055, FY * (1 - z / 1.055)]]) @ np.vstack([np.float32([[1.055, 0, FX * (1 - 1.055)], [0, 1.055, FY * (1 - 1.055)]]), [0, 0, 1]]); pant = lambda x, y: ((x - FX) * z + FX, (y - FY) * z + FY)
    sx, sy = X - cam + 25, GY   # sombra proyectada: la silueta acostada sobre el piso
    Ms = np.float32([[1, .55, -.55 * GY - 0], [0, -.20, GY * 1.20 - 6]]) if False else np.float32([[1, .75, -.75 * GY], [0, .17, GY * .83 - 4]]); so = cv2.warpAffine(pj[..., 3], (np.float32(Zp) @ np.vstack([Ms, [0, 0, 1]])).astype(np.float32), (W, H)); so = cv2.GaussianBlur(so, (0, 0), 6 + alt * .05) / 255 * (.36 - .001 * alt)
    e = np.zeros((H, W), np.float32); c = pant(sx, sy - 8); k = 1 - alt / 420; cv2.ellipse(e, (int(c[0]), int(c[1])), (int(175 * k * z), int(24 * k * z)), 0, 0, 360, .42 * k, -1, cv2.LINE_AA); e = cv2.GaussianBlur(e, (0, 0), 9); so = np.maximum(so, e)[..., None]; fr *= 1 - so; fr += so * np.array((60, 28, 24), np.float32)
    for j, tp in enumerate(TP): xx, yy = pant(X0 + (j + 1) * PASO + 30 - cam + 25, GY - 6); polvo(fr, xx, yy, (t - tp) / .5, .8, 20 + j)
    xx, yy = pant(sx, GY - 6); polvo(fr, xx - 90, yy, (t - SALTA - .62) / .6, 1.5, 40); polvo(fr, xx + 90, yy, (t - SALTA - .62) / .6, 1.5, 41)
    sobre(fr, cv2.warpAffine(pj, Zp.astype(np.float32), (W, H), flags=cv2.INTER_LINEAR)); sobre(fr, ver(C['frente'], cam, z, 1.45, borde=cv2.BORDER_REFLECT))
    b = C['cactus']; sobre(fr, cv2.warpAffine(b, np.float32([[1, 0, 700 - (cam - 25) * 5.1], [0, 1, 830]]), (W, H)))   # cactus pegado a la cámara
    y, x = np.mgrid[:H:8, :W:8].astype(np.float32); v = cv2.resize(np.clip(1.06 - .30 * (((x - 640) / 900) ** 2 + ((y - 800) / 1400) ** 2), .7, 1.1), (W, H)); fr *= v[..., None]
    return Image.fromarray(fr.clip(0, 255).astype(np.uint8))
def tramo(a):
    k, n = a; o = R + f'build/_viva_{k}.mp4'; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-threads', '1', '-pix_fmt', 'yuv420p', o], stdin=subprocess.PIPE)
    for f in range(N * k // n, N * (k + 1) // n): p.stdin.write(cuadro(f).tobytes())
    p.stdin.close(); p.wait(); return o
if __name__ == '__main__':
    if len(sys.argv) > 2:
        TT = [float(x) for x in sys.argv[2].split(',')]
        with Pool(4) as po: F = po.map(cuadro, [int(t * FPS) for t in TT])
        n = 6; o = Image.new('RGB', (min(n, len(F)) * 326, math.ceil(len(F) / n) * 576)); [o.paste(q.resize((320, 569)), (i % n * 326, i // n * 576)) for i, q in enumerate(F)]; o.save(sys.argv[1]); sys.exit()
    with Pool(4) as po: L = po.map(tramo, [(k, 4) for k in range(4)])
    open(R + 'build/_v.txt', 'w').write(''.join(f"file '{p}'\n" for p in L)); ev = [(x, 'tic') for x in TP] + [(SALUDA, 'pop'), (SENALA - .1, 'whoosh'), (SENALA + .1, 'pop'), (SALTA, 'boing'), (SALTA + .62, 'sello')]; AR.guardar_wav(R + 'build/_v.wav', AR.pista(ev, DUR) * .6)
    subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', R + 'build/_v.txt', '-i', R + 'build/_v.wav', '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9', '-ar', '44100', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', sys.argv[1]]); [os.remove(p) for p in L]; print('listo')
