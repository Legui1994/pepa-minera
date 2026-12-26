"""Pepa 3D (pepa3d.py) actuando sobre la mina 2D en capas (pepa_viva.py), con su voz original.
  python video_pepa3d.py dibujar CARPETA k n           cuadros de Pepa con fondo transparente (retoma lo que falta)
  python video_pepa3d.py prueba CARPETA salida.jpg 1,2,3 cuadros sueltos en baja
  python video_pepa3d.py armar CARPETA salida.mp4        junta todo"""
import json, math, os, subprocess, sys
from functools import lru_cache
from multiprocessing import Pool
import numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ); R = os.path.dirname(AQ) + '/'
ID = '2026-12-26-pepa-3d'; FPS, DUR = 24, 14.8; N = int(FPS * DUR); PX = 150; CW, CH, PISO = 1040, 1020, 60
cl = lambda v: max(0., min(1., v)); sm = lambda a, b, t: (lambda k: k * k * (3 - 2 * k))(cl((t - a) / (b - a)))
LLEGA = 2.25; PASOS = 6; A = .52; X0 = -5.35; X1 = X0 + PASOS * 2 * A
VIS = json.load(open(R + f'build/{ID}_visemes.json'))['mouthCues']; PAL = json.load(open(R + f'build/{ID}_words.json'))['words']
BO = dict(A=(.40, 0, .5, 0), B=(.43, .13, .7, 0), C=(.44, .28, .7, 0), D=(.48, .46, .8, 0), E=(.32, .30, .3, .5), F=(.19, .17, .1, 1), G=(.42, .10, .5, 0), H=(.42, .26, .7, 0), X=(.50, 0, 1., 0))
def rebote(k):   # llega, se pasa un poquito y se acomoda
    k = cl(k); return 1 + 2.0 * (k - 1) ** 3 + 1.0 * (k - 1) ** 2
def canal(t, ks, suave=False):
    """ks: [(empieza, dura, valor)]"""
    v = np.array(ks[0][2], float)
    for a, d, w in ks[1:]:
        if t > a: q = (t - a) / d; e = sm(0, 1, q) if suave else (sm(0, 1, q * 1.0) * .35 + rebote(q) * .65 if q < 1 else 1); v = v + (np.array(w, float) - v) * e
    return v
# --- gestos: (momento, duración, mano, dedos, palma, forma, codo)
CI, PI_ = ((1.95, 1.38, .35), (.05, -1, .1), (-1, 0, .25), 'suelta', (1, -.15, -.35)), None
esp = lambda g: ((-g[0][0], *g[0][1:]), (-g[1][0], *g[1][1:]), (-g[2][0], *g[2][1:]), g[3], (-g[4][0], *g[4][1:]))
SALUDO = ((2.12, 3.50, .55), (.12, 1, .05), (0, .05, 1), 'abierta', (1, -.7, -.1)); PECHO = ((1.22, 1.56, 1.25), (-1, .22, .05), (0, .1, -1), 'palma', (1, -.35, .1)); ABRE = ((1.86, 2.55, .95), (1, .62, .35), (-.25, .6, 1), 'palma', (.35, -1, -.1))
IDEA = ((1.98, 3.15, .70), (0, 1, .08), (-.35, 0, 1), 'indice', (1, -.6, 0)); CINTURA = ((1.52, 1.95, .55), (-.45, -1, .05), (-.5, .2, -1), 'punio', (1, .15, -.35)); ACA = ((1.18, 1.95, 1.45), (-.30, -1, .30), (.1, -.25, -1), 'indice', (1, .1, .1)); PULGAR = ((1.80, 2.05, 1.15), (-1, .05, .3), (-.2, 0, -1), 'pulgar', (1, -.6, 0)); ARRIBA = ((1.95, 3.72, .35), (.35, 1, .1), (0, 0, 1), 'abierta', (1, -.3, 0)); LADO = ((1.90, 2.72, .80), (1, .25, .2), (0, 0, 1) if False else (-.1, .1, 1), 'palma', (.3, -1, 0)); NO = ((1.92, 2.95, .95), (.05, 1, .15), (0, -.1, 1), 'indice', (1, -.7, 0))
GI = [(-1, 1, CI), (2.45, .30, SALUDO), (4.10, .30, CI), (5.22, .30, ABRE), (6.50, .28, IDEA), (7.98, .26, ACA), (8.80, .30, CI), (9.88, .26, LADO), (10.65, .28, CI), (11.28, .26, LADO), (11.78, .26, NO), (13.02, .16, ARRIBA), (13.62, .28, PULGAR)]
GD = [(-1, 1, esp(CI)), (4.22, .32, esp(PECHO)), (5.22, .30, esp(ABRE)), (6.50, .30, esp(CINTURA)), (8.00, .26, esp(ACA)), (8.80, .30, esp(PECHO)), (9.80, .26, esp(CI)), (10.68, .26, esp(LADO)), (11.30, .28, esp(LADO)), (11.78, .28, esp(CINTURA)), (13.02, .16, esp(ARRIBA)), (13.62, .28, esp(PULGAR))]
def manos(G, t, an, s, lado):
    r = [canal(t, [(a, d, g[j]) for a, d, g in G]) for j in (0, 1, 2, 4)]; q = CI[3]
    for a, d, g in G:
        if t > a + d * .38: q = g[3]
    if an > 0:   # braceo al caminar, opuesto a las piernas
        m = np.array((lado * 1.42, 1.62 + .16 * abs(s), .30 + .78 * s)); f = np.array((-lado * .1, -1, .15 + .75 * s)); r[0] = r[0] * (1 - an) + m * an; r[1] = r[1] * (1 - an) + f * an; r[3] = r[3] * (1 - an) + np.array((lado * .5, .1, -1)) * an
    return r[0], r[1], r[2], q, r[3]
def recorrido(t): k = cl(t / LLEGA); return PASOS * (k if k < .75 else .75 + .25 * math.sin((k - .75) * 4 * math.pi / 2) * 1. if k < 1 else 1) if False else PASOS * k
SALTO = 13.06; VUELO = .5
def alto_salto(t): u = (t - SALTO) / VUELO; return .72 * 4 * u * (1 - u) if 0 < u < 1 else 0.
def boca_en(t):
    P = np.zeros(4); w = 0
    for d, k in ((-.035, 1), (0, 2), (.035, 1)):
        q = next((c['value'] for c in VIS if c['start'] <= t + d < c['end']), 'X'); P += k * np.array(BO[q]); w += k
    return P / w
def fuerza(t): return max([0.] + [math.exp(-((t - p['start'] - .07) / .10) ** 2) for p in PAL if p['text'].strip('¡!,.').lower() in ('hola', 'juan', 'pepa', 'todo', 'reales', 'acá', 'seguí', 'tiktok', 'instagram', 'youtube', 'próxima')])
def pose(t):
    r = recorrido(t); an = 1 - sm(LLEGA - .12, LLEGA + .16, t); s = math.cos(r * math.pi); e = {}
    e['giro'] = 60 * (1 - sm(LLEGA - .1, LLEGA + .32, t)) + float(canal(t, [(-1, 1, 0), (2.6, .3, -8), (4.15, .35, 12), (5.2, .3, 0), (6.5, .3, -14), (7.95, .25, 0), (9.85, .25, 22), (10.62, .25, -22), (11.28, .25, 0), (11.8, .3, 10), (12.9, .15, 0), (13.6, .3, -9)])) + 1.6 * math.sin(t * 1.9) * (1 - an)
    # caminar: pie de apoyo quieto en el piso, el otro pasa por adelante
    for k, l in ((0, 'i'), (1, 'd')):
        q = (r + k) % 2
        if q < 1: z, y, p = A * (1 - 2 * q), 0, -24 * max(0, 1 - q * 6) + 30 * max(0, (q - .72) / .28)
        else: u = q - 1; z, y, p = A * (-1 + 2 * sm(0, 1, u)), .36 * math.sin(u * math.pi) ** .9, 30 * (1 - u * 2.2) if u < .5 else -24 * (u - .5) * 2 - 3
        sg = 1 if l == 'i' else -1; v = alto_salto(t) / .72; qx = sg * (.50 + .10 * v); e['pie_' + l] = (sg * .34 * an + qx * (1 - an), y * an + .0, z * an); e['g' + l] = sg * (6 * an + 28 * (1 - an) + 12 * v); e['t' + l] = p * an + 14 * v
    e['y'] = alto_salto(t); ac = fuerza(t); e['alto'] = (.10 * abs(math.sin(r * math.pi)) - .07) * an + .012 * math.sin(t * 3.1) * (1 - an) + .045 * ac
    e['incl'] = 7 * an + float(canal(t, [(-1, 1, 0), (LLEGA, .2, -6), (LLEGA + .22, .3, 0), (6.5, .3, -4), (7.95, .25, 9), (8.85, .3, 0), (11.8, .3, 5), (12.85, .12, 10), (13.05, .1, -5), (13.6, .25, 0)]))
    e['rol'] = 4.5 * math.sin(r * math.pi) * an + (1 - an) * (1.6 * math.sin(t * 2.3)) + float(canal(t, [(-1, 1, 0), (2.45, .3, 5), (4.15, .3, -4), (5.2, .3, 0), (6.5, .3, 6), (7.95, .25, 0), (9.85, .25, -6), (10.62, .25, 6), (11.28, .25, 0), (11.8, .3, -5), (12.9, .15, 0), (13.6, .3, 5)]))
    ap = .14 * sm(SALTO - .22, SALTO - .06, t) * (1 - sm(SALTO - .05, SALTO + .04, t)) - .08 * sm(SALTO - .02, SALTO + .05, t) * (1 - sm(SALTO + .12, SALTO + .4, t)); u = t - SALTO - VUELO; ap += .15 * math.exp(-8 * u) * math.cos(19 * u) if u > 0 else 0; u = t - LLEGA; ap += .06 * math.exp(-7 * u) * math.sin(18 * u) if u > 0 else 0; ap += an * .03 * math.cos(2 * r * math.pi); e['ap'] = ap - .025 * ac
    e['casco'] = max(0, .16 * math.sin(math.pi * cl((t - SALTO - .12) / .5))) + .02 * ac
    for G, l, sg, ss in ((GI, 'i', 1, -s), (GD, 'd', -1, s)): e['m' + l], e['f' + l], e['p' + l], e['s' + l], e['c' + l] = manos(G, t, an, ss, sg)
    k = sm(2.62, 2.75, t) * (1 - sm(4.0, 4.12, t)); w = math.sin((t - 2.62) * 12.5) * k; e['mi'] = e['mi'] + np.array((.24 * w, -.06 * abs(w), 0)); e['fi'] = e['fi'] + np.array((.42 * math.sin((t - 2.62) * 12.5 - .6) * k, 0, 0))   # la mano sigue al antebrazo
    k = sm(11.98, 12.1, t) * (1 - sm(12.8, 12.95, t)); w = math.sin((t - 12) * 14) * k; e['fi'] = e['fi'] + np.array((.38 * w, 0, 0)); e['mi'] = e['mi'] + np.array((.07 * w, 0, 0))   # dedito que dice que no
    k = sm(8.15, 8.25, t) * (1 - sm(8.65, 8.8, t)); w = abs(math.sin((t - 8.15) * 9)) * k; e['mi'] = e['mi'] + np.array((0, -.14 * w, 0)); e['md'] = e['md'] + np.array((0, -.14 * w, 0))
    e['bw'], e['bo'], e['bs'], e['br'] = boca_en(t); al = sm(12.98, 13.1, t); fe = al * (1 - sm(14.2, 14.4, t) * 0)
    if fe: e['bw'], e['bo'], e['bs'], e['br'] = .5, .44 * fe, 1, 0
    e['mirx'] = float(canal(t, [(-1, 1, .5), (LLEGA - .25, .12, 0), (5.2, .1, 0), (6.45, .1, .5), (7.0, .15, 0), (9.75, .1, 1.), (10.52, .1, -1.), (11.2, .1, 0)], True)) ; e['miry'] = float(canal(t, [(-1, 1, 0), (6.45, .1, .7), (7.0, .15, 0), (7.95, .1, -.6), (8.6, .15, 0)], True))
    e['cej'] = float(canal(t, [(-1, 1, 0), (2.4, .15, .9), (4.1, .2, 0), (5.25, .15, .7), (6.5, .15, 1), (7.95, .15, 0), (8.95, .15, .7), (9.8, .2, .2), (11.8, .15, 0), (13, .1, 1)], True)) + .25 * ac; e['enojo'] = float(canal(t, [(-1, 1, 0), (11.8, .15, -.7), (12.8, .15, 0)], True))
    p = 1.
    for b in (.62, LLEGA + PARP, 4.12, 5.9, 6.46, 7.9, 9.4, 10.55, 11.7): u = (t - b) / .15; p = min(p, abs(2 * u - 1) * 1.1 - .1 if 0 <= u <= 1 else 1)
    e['feliz'] = float(13.62 < t < 14.35)
    e['par_i'] = e['par_d'] = max(0., min(1., p)); return e

def dibujar(D, fs, ancho=CW, alto=CH, px=PX, piso=PISO, muestras=6):
    import pepa3d as P
    os.makedirs(D, exist_ok=True); fs = [f for f in fs if not os.path.exists(f'{D}/{f:04d}.png')]
    if not fs: return
    P.construir(); P.bpy.context.scene.cycles.samples = muestras; P.camara(ancho, alto, px, piso)
    P.bpy.context.scene.render.threads_mode = 'FIXED'; P.bpy.context.scene.render.threads = int(os.environ.get('HILOS', 4)); tmp = f'{D}/_t{os.getpid()}.png'
    for f in fs: P.posar(**pose(f / FPS)); P.render(tmp); os.replace(tmp, f'{D}/{f:04d}.png')

# ---------- fondo retro en capas + sombra + textos
def marco():
    global Vv, Z, cv2, Image
    import cv2; from PIL import Image; import pepa_viva as Vv; import short2d as Z
PARP = .02; CACTUS = True; SOMBRA, TONO = 34, (.975, .955, .925)
W, H, GY, ESC = 1080, 1920, 1500, 1.0; AVANCE = PASOS * 2 * A * PX
def cam_(t): return 25 + 150 * sm(0, LLEGA + .1, t), 1.055 + .06 * sm(2.5, 4.2, t) - .05 * sm(5.1, 5.6, t) + .07 * sm(6.4, 7.6, t) - .06 * sm(8.8, 9.8, t) + .05 * sm(12.9, 13.5, t)
@lru_cache(2)
def suelo(): y, x = np.mgrid[:H:8, :W:8].astype(np.float32); return cv2.resize(np.clip(1.07 - .27 * (((x - 620) / 900) ** 2 + ((y - 850) / 1400) ** 2), .72, 1.1), (W, H))[..., None]
TX = [(0.15, 2.4, ('¿QUIÉN LLEGÓ', 'A LA MINA?'), (1,), 122, 0), (2.5, 4.25, ('¡HOLA,', 'SAN JUAN!'), (1,), 146, 0), (4.35, 5.32, ('SOY', 'PEPA MINERA'), (1,), 132, 0), (5.36, 6.5, ('Y TE CUENTO', 'TODO'), (1,), 132, 0), (9.0, 9.95, ('SEGUÍ A', 'PEPA MINERA'), (1,), 132, 0), (10.02, 10.76, ('TIKTOK',), (0,), 150, 110), (10.82, 11.38, ('INSTAGRAM',), (0,), 140, -15), (11.42, 11.88, ('YOUTUBE',), (0,), 150, 0), (11.92, 14.9, ('¡NO TE PIERDAS', 'LA PRÓXIMA!'), (1,), 116, 0)]
def cuadro(a):
    f, D = a; t = f / FPS; V = Vv; K = V.K; C = V.capas(); cam, z = cam_(t); so_ = V.sobre; FX, FY = V.FX, V.FY
    fr = cv2.resize(C['sky'][:, :W], (W, H)).copy()
    for k, n in enumerate(C['nubes']): so_(fr, V.ver(n, cam, z, .12, dx=(14 if k == 0 else 19) * (t - 3), dy=(-14 if k else -22)))
    so_(fr, V.ver(C['cerros'], cam, z, .4, borde=cv2.BORDER_REPLICATE)); so_(fr, V.ver_piso(C['mina'], cam, z))
    dxi = -34 + 20 * t; av = dxi * K; ea = 1 - .0011 * max(0, dxi); zz = 1.055 + (z - 1.055) * .88; s = 180 + (cam - 180) * .88; tx, ty = 110 * K + av, 745 * K - av * (.10 if av < 0 else .27) + 107 * K * (1 - ea) + 2 * math.sin(t * 23); qx, qy = (tx - s - FX) * zz + FX, (ty - FY) * zz + FY
    for j in range(7): u = (t * .9 + j / 7) % 1; V.polvo(fr, qx + 30 * zz - 130 * u, qy + 158 * zz * ea, u, 1.0, j)
    so_(fr, cv2.warpAffine(C['camion'], np.float32([[zz * ea, 0, qx], [0, zz * ea, qy]]), (W, H)))
    im = Image.new('RGBA', (W, H)); w = math.sin(t * 2.2)
    for a0, b0, L, hl, sz, dx in TX:
        if a0 <= t < b0: Z.put(im, Z.outlined(L, sz, hl), W / 2 + dx, 370, Z.back(cl((t - a0) / .24)), w, cl((b0 - t) / .08))
    if 6.55 <= t < 8.95: Z.put(im, Z.tarjeta('TRABAJO', 'Vacantes reales', 'Cuando haya, te aviso acá', Z.TEAL), W / 2, 390, Z.back(cl((t - 6.55) / .28)), w * .7, cl((8.95 - t) / .1))
    so_(fr, V.pre(np.array(im)))
    # Pepa: cámara, posición y sombra
    e = z / 1.055; XF = 540; xp = XF - (AVANCE - recorrido(t) * 2 * A * PX) - (cam - 175); alt = alto_salto(t) * PX; pw = lambda x, y: ((x - FX) * e + FX, (y - FY) * e + FY)
    p = V.pre(np.array(Image.open(f'{D}/{f:04d}.png').convert('RGBA'))); M = np.float32([[e, 0, (xp - CW / 2 - FX) * e + FX], [0, e, (GY + PISO - CH - FY) * e + FY]]); pj = cv2.warpAffine(p, M, (W, H), flags=cv2.INTER_LINEAR); gx, gy = pw(xp, GY + SOMBRA); pj[..., :3] *= np.array(TONO, np.float32)
    so = cv2.warpAffine(pj[..., 3], np.float32([[1, .75, -.75 * gy], [0, .17, gy * .83 + 8]]), (W, H)); so = cv2.GaussianBlur(so, (0, 0), 6 + alt * .05) / 255 * (.36 - .001 * alt)
    el = np.zeros((H, W), np.float32); k = 1 - alt / 260; cv2.ellipse(el, (int(gx), int(gy + 6)), (max(1, int(275 * k * e)), max(1, int(42 * k * e))), 0, 0, 360, .55 * k, -1, cv2.LINE_AA); so = np.maximum(so, cv2.GaussianBlur(el, (0, 0), 9))[..., None]; fr *= 1 - so; fr += so * np.array((60, 28, 24), np.float32)
    for j in range(PASOS + 1): tp = j * LLEGA / PASOS; xw = XF - AVANCE + j * 2 * A * PX + A * PX - (cam - 175); xx, yy = pw(xw - 40, GY + 20); V.polvo(fr, xx, yy, (t - tp) / .5, .8, 20 + j)
    ta = SALTO + VUELO; V.polvo(fr, gx - 110, gy - 6, (t - ta) / .6, 1.5, 40); V.polvo(fr, gx + 110, gy - 6, (t - ta) / .6, 1.5, 41)
    for i in range(9):   # chispitas doradas al festejar
        u = (t - SALTO - .05) / .95
        if 0 < u < 1: an = math.radians(200 + i * 17.5); r = 250 + 330 * (1 - (1 - u) ** 2); x, y = gx + r * math.cos(an) * 1.0, gy - 470 + r * math.sin(an) + 160 * u * u; q = 26 * math.sin(math.pi * u) ** .5 * (.7 + .3 * (i % 3)); P = [(x + (q if j % 2 == 0 else q * .32) * math.sin(j * math.pi / 4), y - (q if j % 2 == 0 else q * .32) * math.cos(j * math.pi / 4)) for j in range(8)]; P = np.int32(np.array(P) * 16); cv2.fillPoly(fr, [P], (255, 214, 60), cv2.LINE_AA, 4); cv2.polylines(fr, [P], True, (54, 38, 22), 4, cv2.LINE_AA, 4)
    so_(fr, pj); so_(fr, V.ver(C['frente'], cam + 90, z, 1.45, borde=cv2.BORDER_REFLECT))
    if CACTUS: so_(fr, cv2.warpAffine(C['cactus'], np.float32([[1, 0, 640 - (cam - 25) * 9.5], [0, 1, 830]]), (W, H)))
    fr *= suelo(); return Image.fromarray(fr.clip(0, 255).astype(np.uint8))
def tramo(a):
    k, n, D = a; o = R + f'build/_p3_{k}.mp4'; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-threads', '1', '-pix_fmt', 'yuv420p', o], stdin=subprocess.PIPE)
    for f in range(N * k // n, N * (k + 1) // n): p.stdin.write(cuadro((f, D)).tobytes())
    p.stdin.close(); p.wait(); return o
def sonido(o):
    import audio_reel as AR
    ev = [(j * LLEGA / PASOS, 'tic') for j in range(1, PASOS + 1)] + [(2.45, 'pop'), (4.3, 'whoosh'), (5.3, 'pop'), (6.5, 'whoosh'), (6.62, 'pop'), (10.0, 'pop'), (10.8, 'pop'), (11.4, 'pop'), (SALTO, 'boing'), (SALTO + VUELO, 'sello')]
    m = AR.pista(ev, DUR); v = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', R + f'audio/{ID}.wav', '-ac', '1', '-ar', str(AR.SR), '-f', 'f32le', '-']), np.float32); v = np.pad(v, (0, max(0, len(m) - len(v))))[:len(m)]; n = AR.SR // 8; env = np.convolve(np.abs(v) > .02, np.ones(n) / n, 'same'); AR.guardar_wav(o, m * (.42 - .28 * np.clip(env * 2, 0, 1))[:, None] + v[:, None] * .95)
def armar(D, sal):
    marco()
    with Pool(4) as po: L = po.map(tramo, [(k, 4, D) for k in range(4)])
    open(R + 'build/_p3.txt', 'w').write(''.join(f"file '{p}'\n" for p in L)); sonido(R + 'build/_p3.wav')
    subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', R + 'build/_p3.txt', '-i', R + 'build/_p3.wav', '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9', '-ar', '44100', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', sal]); [os.remove(p) for p in L]; print('listo')
if __name__ == '__main__':
    m, D = sys.argv[1:3]
    if m == 'dibujar': k, n = map(int, sys.argv[3:5]); dibujar(D, [f for q in (0, 4, 2, 6, 1, 3, 5, 7) for f in range(q, N, 8)][k::n])   # parte k de n; primero salteados, para ver pronto el conjunto
    if m == 'prueba':
        from PIL import Image, ImageDraw
        fs = [int(float(x) * FPS) for x in sys.argv[4].split(',')]; [os.remove(f'{D}/{x}') for x in (os.listdir(D) if os.path.isdir(D) else [])]; dibujar(D, fs, 420, 420, 61, 24, 4); n = 7; o = Image.new('RGB', (n * 275, math.ceil(len(fs) / n) * 275), (201, 160, 106))
        for i, f in enumerate(fs): q = Image.open(f'{D}/{f:04d}.png').resize((275, 275)); o.paste(q, (i % n * 275, i // n * 275), q); ImageDraw.Draw(o).text((i % n * 275 + 5, i // n * 275 + 5), f'{f / FPS:.2f}', fill=0)
        o.save(sys.argv[3])
    if m == 'ver':
        marco(); fs = [int(float(x) * FPS) for x in sys.argv[4].split(',')]; hay = sorted(int(x[:4]) for x in os.listdir(D) if x[0] != '_'); fs = [min(hay, key=lambda h: abs(h - f)) for f in fs]; n = 6
        with Pool(2) as po: F = po.map(cuadro, [(f, D) for f in fs])
        o = Image.new('RGB', (min(n, len(F)) * 326, math.ceil(len(F) / n) * 576)); [o.paste(q.resize((320, 569)), (i % n * 326, i // n * 576)) for i, q in enumerate(F)]; o.save(sys.argv[3])
    if m == 'armar': armar(D, sys.argv[3])
