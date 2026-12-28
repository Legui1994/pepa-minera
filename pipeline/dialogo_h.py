"""Tito y Pepita en horizontal (1920x1080, YouTube) con cámara, planos y efectos; usa los mismos actores que dialogo.py.
  python3 pipeline/dialogo_h.py bocas|video episodes/ID.json     |  ver episodes/ID.json x.jpg 1,5,9     |  srt episodes/ID.json
Cada frase admite además 'plano': duo (los dos a los costados, cartel al medio) | tito | pepita (se acerca a quien habla) | fondo (solo el escenario, sin personajes),
y carteles tipo 'lista' (items que se suman), 'cuenta' (renglones que se restan) y 'barras'."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv2, numpy as np
from functools import lru_cache
from PIL import Image, ImageDraw
import pepa_presenta as PP
PP.W, PP.H, PP.GY = 1920, 1080, 1010
import dialogo as D
PP.CENTRO = (960, 560)
Z, sm, cl, E, FPS = PP.Z, PP.sm, PP.cl, PP.E, PP.FPS; W, H, GY = PP.W, PP.H, PP.GY; D.W, D.H, D.GY = W, H, GY
LUGAR = dict(tito=(330, .70), pepita=(1600, .56)); CAM = dict(duo=(960, 540, 1.), tito=(645, 600, 1.34), pepita=(1280, 660, 1.42), fondo=(960, 560, 1.06))
def carga(p):
    D.carga(p); T = D.json.load(open(PP.R + f'build/{E["id"]}_turnos.json')); a = '~'; K = []
    for i, (l, t) in enumerate(zip(E['frases'], T)):
        q = l.get('plano', 'duo'); s = 0 if i == 0 else t['start'] - .1
        if q != a or 'fondo' in l: K.append((s, q, 'fondo' in l or q == 'fondo' or a == 'fondo')); a = q
    E['cam'] = K; E['entra_t'] = -9.
    for w in ('tito', 'pepita'): D.C[w]['sal'] = [s for s in D.C[w]['sal'] if s > .3]
    E['saltos'] = [s for w in ('tito', 'pepita') for s in D.C[w]['sal']]
def camara(t):
    K = E['cam']; i = max(k for k, x in enumerate(K) if x[0] <= t + 1e-6); a = K[i]; b = K[i + 1][0] if i + 1 < len(K) else E['dur']; c = np.array(CAM[a[1]], float)
    if not a[2] and i: k = sm(a[0], a[0] + .34, t); c = np.array(CAM[K[i - 1][1]], float) * (1 - k) + c * k
    u = (t - a[0]) / max(.1, b - a[0]); c[2] *= 1 + .035 * min(1.4, u * (b - a[0]) / 6); return c, a[1]
@lru_cache(4)
def fondo(n): a = cv2.imread(PP.R + f'assets/backgrounds/{n}.png')[..., ::-1]; k = 2160 / a.shape[1]; k = max(k, H * 1.12 / a.shape[0]); return cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
from carteles import cartel
PLANO_X = dict(duo=960, fondo=960, tito=1375, pepita=570)
def panea(i, t):
    (cx, cy, z), _ = camara(t); a = fondo(E['fondos'][i][1]); h, w = a.shape[:2]; fx = 1 + (z - 1) * .55; bx = w / 2 + (cx - 960) * .5; by = h * .53 + (cy - 540) * .4; x0 = np.clip(bx - 960 / fx, 0, w - W / fx); y0 = np.clip(by - 540 / fx, 0, h - H / fx)
    return cv2.warpAffine(a, np.float32([[fx, 0, -fx * x0], [0, fx, -fx * y0]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
def cuadro(f):
    t = f / FPS; (cx, cy, z), pl = camara(t); i = max(k for k, b in enumerate(E['fondos']) if b[0] <= t + 1e-6); fr = panea(i, t); q = (t - E['fondos'][i][0]) / PP.Mo.IRIS
    if i and q < 1: fr = PP.Mo.iris(panea(i - 1, t), fr, q, W / 2, H * .55)
    ac = E['cam'][max(k for k, x in enumerate(E['cam']) if x[0] <= t + 1e-6)]
    if pl != 'fondo':
        for q in ('tito', 'pepita'):
            x, e = LUGAR[q]; X = (x - cx) * z + 960; e = e * z; G = (GY + (0 if q == 'tito' else 18) - cy) * z + 540
            if X < -330 or X > W + 330: continue
            y = D.salto(q, t) * PP.PX * e; pj = cv2.warpAffine(D.actor(q, t), np.float32([[e, 0, X - e * PP.CW / 2], [0, e, G - e * (PP.CH - PP.PISO)]]), (W, H), flags=cv2.INTER_AREA if e < .8 else cv2.INTER_LINEAR)
            k = 1 - y / 260
            if G < H + 60: el = np.zeros((H // 2, W // 2), np.float32); cv2.ellipse(el, (int(X / 2), int(G / 2)), (int(132 * k * e), int(19 * k * e)), 0, 0, 360, .5 * k, -1, cv2.LINE_AA); el = cv2.resize(cv2.GaussianBlur(el, (0, 0), 5), (W, H))[..., None]; fr = fr * (1 - el) + el * np.array((44, 26, 24), np.float32)
            for s in D.C[q]['sal']: PP.Vv.polvo(fr, X - 110 * e, G - 6, (t - s - PP.VU) / .6, 1.3 * e, 40); PP.Vv.polvo(fr, X + 110 * e, G - 6, (t - s - PP.VU) / .6, 1.3 * e, 41)
            PP.Vv.sobre(fr, pj)
    im = Image.new('RGBA', (W, H)); wv = math.sin(t * 2.2)
    for c in E['carteles']:
        if c['de'] <= t < c['a']:
            g = cartel(c, t); m = c.get('escala', .92 if c['tipo'] != 'texto' else 1.); m = min(m, dict(duo=1000, fondo=1300).get(pl, 930) / g.width); y = c.get('y', 60) + g.height * m / 2
            PP.Mo.pone(im, c, t, c.get('x', PLANO_X[pl]), y, m, wv * (.5 if c['tipo'] == 'texto' else 1.))
    PP.Vv.sobre(fr, PP.Vv.pre(np.array(im))); return Image.fromarray(fr.clip(0, 255).astype(np.uint8))
def mira(o, T):
    with PP.Pool(4) as p: F = p.map(cuadro, [int(float(x) * FPS) for x in T.split(',')], 1)
    n = 3; s = Image.new('RGB', (n * 640, math.ceil(len(F) / n) * 360)); [s.paste(q.resize((636, 357)), (i % n * 640, i // n * 360)) for i, q in enumerate(F)]; s.save(o, quality=90)
def srt():
    T = D.json.load(open(PP.R + f'build/{E["id"]}_turnos.json')); g = lambda s: f'{int(s // 3600):02d}:{int(s // 60 % 60):02d}:{int(s % 60):02d},{int(s * 1000 % 1000):03d}'; os.makedirs(PP.R + f'publish/{E["id"]}', exist_ok=True)
    open(PP.R + f'publish/{E["id"]}/subtitulos.srt', 'w').write('\n'.join(f'{i + 1}\n{g(x["start"])} --> {g(x["end"])}\n{x["texto"]}\n' for i, x in enumerate(T)))
if __name__ == '__main__':
    cv2.setNumThreads(1); m = sys.argv[1]; carga(sys.argv[2]); PP.cuadro = cuadro
    if m == 'ver': mira(sys.argv[3], sys.argv[4])
    if m == 'srt': srt()
    if m == 'video': PP.exporta()
