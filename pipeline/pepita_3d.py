"""Pepita en 3D: el mismo esqueleto de Pepa 3D (pepa_3d.py) con los colores y detalles de su dibujo: casco rosa con moño, cachetes con pecas y botas violetas.
El casco es una pieza aparte y rígida, hueca y con arnés: se puede volar sin deformarse. Abajo la cabeza está terminada, con sus facetas.
  bv/bin/python pipeline/pepita_3d.py boceto CARPETA NOMBRE,NOMBRE     láminas de prueba (ver FOTOS)"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, bpy
from mathutils import Matrix
import pepa_3d as P3, boca_es as Bo
V, v3, nz, rot, Bl, INK = P3.V, P3.v3, P3.nz, P3.rot, P3.Bl, P3.INK
ROSA, ROSA_S, VIOLETA, FRESA, FRESA2, LUNAR = (246, 138, 158), (.84, .72, .78), (146, 96, 190), (214, 44, 88), (236, 74, 112), (255, 236, 214)
ALTO = .94
def tinte(a):   # el amarillo de Pepita: más clarito que el oro de Pepa (misma cuenta que en personajes.py)
    b = np.clip(a, 0, 255).astype(np.uint8); h = cv2.cvtColor(b, cv2.COLOR_RGB2HSV).astype(np.float32); m = ((h[..., 0] > 9) & (h[..., 0] < 33) & (h[..., 1] > 105) & (h[..., 2] > 70)).astype(np.float32); m = cv2.GaussianBlur(m, (0, 0), .8)[..., None]
    h[..., 0] += 1; h[..., 1] = np.clip(h[..., 1] * .80, 0, 255); h[..., 2] = np.clip(h[..., 2] * 1.06, 0, 255); return b * (1 - m) + cv2.cvtColor(h.astype(np.uint8), cv2.COLOR_HSV2RGB).astype(np.float32) * m
_material, _capa = V.material, P3.capa_cara
def material(n, img=None, *a, **k):
    if n == 'piel':
        for q in ('fr', 'la', 'at'): p = V.TMP + q + '.png'; cv2.imwrite(p, tinte(cv2.imread(p)[..., ::-1]).clip(0, 255).astype(np.uint8)[..., ::-1])
    return _material(n, img, *a, **k)
CACH = ((192., 214.), (346., 214.))
def capa_cara(e):   # cachetes y pecas van debajo de los ojos y la boca
    a = _capa(e).astype(np.float32); a[..., :3] = tinte(a[..., :3]); n = a.shape[0]; X = lambda x, y: (int((x - P3.CX0) * P3.CE * 16), int((y - P3.CY0) * P3.CE * 16)); m, p = np.zeros((n, n), np.uint8), np.zeros((n, n), np.uint8); r = lambda v: int(v * P3.CE * 16)
    for x, y in CACH:
        cv2.ellipse(m, X(x, y), (r(17), r(11)), 0, 0, 360, 255, -1, cv2.LINE_AA, 4); [cv2.circle(p, X(x + u, y + w), r(1.9), 255, -1, cv2.LINE_AA, 4) for u, w in ((-7, -2), (3, -5), (0, 4))]
    al = m / 255. * .66; c = np.ones((n, n, 3)) * (244, 120, 96); k = (p / 255.)[..., None]; c = c * (1 - k) + np.array((160, 82, 40)) * k; al = np.maximum(al, p / 255.); s = a[..., 3] / 255.; o = s + al * (1 - s); a[..., :3] = (a[..., :3] * s[..., None] + c * (al * (1 - s))[..., None]) / np.maximum(o, 1e-4)[..., None]; a[..., 3] = o * 255; return a
def monio(padre):   # el moño fucsia a lunares, prendido adelante y a un costado
    e = P3.vacio('monio_casco', padre); c = v3(.36, .50, .84); M = rot('y', 20) @ rot('x', -20) @ rot('z', 9); U = lambda q: (np.asarray(q, float) / 100 * 1.22) @ M.T + c
    for g in (-1, 1):
        def ala(P): x = P[..., 0] * g; h = 6 + .50 * np.clip(x, 0, 60); return np.maximum(np.maximum(np.sqrt((P[..., 1] / h) ** 2 + (P[..., 2] / 9.) ** 2) * 8 - 8, x - 47 + .010 * P[..., 1] ** 2), -x)
        q, t = P3.sdf(ala, (-56, -38, -14), (56, 38, 14), 1.5); P3.malla(U(q), t, 'ala', [P3.color(FRESA, (.74, .62, .70))], 0, padre=e); P3.halo(ala, (-56, -38, -14), (56, 38, 14), 1.5, 2.1, e, 'ala', U)
        for x, y in ((21, 9), (36, 17), (24, -8), (41, -3), (33, -13)):   # lunares apoyados en la tela
            h = 6 + .5 * x; z = 9 * math.sqrt(max(0, 1 - (y / h) ** 2)); an = np.linspace(0, 2 * math.pi, 18, endpoint=False); L = [(x + 4 * math.cos(a), y + 4 * math.sin(a)) for a in an]; q = [(g * u, w, 9 * math.sqrt(max(0, 1 - (w / (6 + .5 * u)) ** 2)) + .7) for u, w in L] + [(g * x, y, z + .8)]; P3.malla(U(q), [(i, (i + 1) % 18, 18) for i in range(18)], 'lunar', [P3.color(LUNAR, (1, 1, 1))], 0, padre=e)
    q, t = P3.sdf(lambda P: np.linalg.norm(P / (11, 13, 12), axis=-1) * 11 - 11, (-16, -18, -17), (16, 18, 17), 1.2); P3.malla(U(q + (0, 0, 2)), t, 'nudo', [P3.color(FRESA2, (.74, .62, .70))], .044, padre=e); return e
def casco(padre):
    c1, c2, s1, s2 = V.CREMA, P3.CREMA, V.SC, P3.SC; V.CREMA = P3.CREMA = ROSA; V.SC = P3.SC = ROSA_S; e = _casco(padre); V.CREMA, P3.CREMA, V.SC, P3.SC = c1, c2, s1, s2
    for x in [x for x in e.children if x.name.startswith(('casco_dentro', 'casco_ala', 'casco_domo', 'casco_banda'))]: bpy.data.objects.remove(x)
    # hueco de verdad: domo de 6 px de espesor, visera en anillo, interior, vincha y cintas del arnés
    O = np.array((V.OX, V.OY, 0)); dom = lambda P: np.maximum(np.maximum(V.eli(P, (0, 0, 0), (V.AC, V.HC, V.BC)), -V.eli(P, (0, 0, 0), (V.AC - 7, V.HC - 7, V.BC - 7))), P[..., 1] - 3)
    def ala(P): x, y, z = P[..., 0], P[..., 1], P[..., 2]; l = np.where(z > 0, V.BC + 27, V.BC + 11); r = np.sqrt((x / (V.AC + 13)) ** 2 + (z / l) ** 2); r2 = np.sqrt((x / (V.AC - 4)) ** 2 + (z / (V.BC - 4)) ** 2); return np.maximum(np.maximum((r - 1) * 70, (1 - r2) * 70), np.abs(y - 2) - 5.) - 1.5
    ban = lambda P: np.maximum(np.maximum(np.maximum(V.eli(P, (0, 0, 0), (V.AC + 2, V.HC + 4.5, V.BC + 4)), -V.eli(P, (0, 0, 0), (V.AC - 4, V.HC - 4, V.BC - 4))), np.abs(P[..., 0]) - 19 - .07 * np.abs(P[..., 2])), P[..., 1] + 9); q, t = V.sdf(ban, (-30, -98, -96), (30, 4, 96)); V.objeto('casco_banda', q + O, t, e, tex=False, col=ROSA, som2=ROSA_S, borde=3.4)
    q, t = V.sdf(dom, (-90, -98, -100), (90, 14, 100)); V.objeto('casco_domo', q + O, t, e, tex=False, col=ROSA, som2=ROSA_S); q, t = V.sdf(ala, (-96, -10, -106), (96, 16, 122)); V.objeto('casco_ala', q + O, t, e, tex=False, col=ROSA, som2=ROSA_S)
    D = [((V.AC - 9) * math.cos(a) * math.cos(b), -(V.HC - 9) * math.sin(b) + 5, (V.BC - 9) * math.sin(a) * math.cos(b)) for b in np.linspace(0, 1.55, 12) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)]; k = 40
    H = lambda q: np.c_[np.asarray(q, float)[:, 0], -np.asarray(q, float)[:, 1], np.asarray(q, float)[:, 2]] / 100
    P3.malla(H(D), [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(11) for j in range(k)], 'casco_hueco', [P3.color((150, 70, 92), (1, 1, 1))], 0, padre=e)
    an = np.linspace(0, 2 * math.pi + .25, 60); q, t = V.tubo(H([((V.AC - 10) * math.cos(a), -1, (V.BC - 10) * math.sin(a)) for a in an]), .036, 8); P3.malla(q, t, 'vincha', [P3.color((255, 232, 186))], .02, padre=e)
    for g in (40, 140): a = math.radians(g); q, t = V.tubo(H([((V.AC - 11) * math.cos(a) * u, 1 - 34 * (1 - u * u), (V.BC - 11) * math.sin(a) * u) for u in np.linspace(-1, 1, 11)]), .04, 8); P3.malla(q, t, 'cinta', [P3.color((255, 232, 186))], .018, padre=e)
    monio(e); return e
_casco = P3.casco
def rulo(padre):   # un solo rulito, como los dibujos de los años 30
    e = P3.vacio('rulo', padre); T = [(0, -.10), (0, .10), (.03, .24), (.13, .35), (.28, .36), (.36, .25), (.33, .13), (.23, .09), (.16, .15), (.18, .22)]; b = v3((262 - V.OX) / 100, (V.OY - 56) / 100, .10); q, t = V.tubo([b + v3(x, y, .10 * y) for x, y in T], .062, 14); P3.malla(q, t, 'rulo', [P3.color((255, 206, 92), (.86, .72, .56))], .042, padre=e)
    for i in (0, -1): o = P3.bola((255, 206, 92), .062, e, .042); o.location = Bl(b + v3(*T[i], .10 * T[i][1]))
    return e
def barbijo(padre, h):   # la cinta del casco: baja por los costados de la cara y se cierra en la pera con una hebilla
    e = P3.vacio('barbijo', padre); from scipy.ndimage import grey_dilation; h = grey_dilation(h[::2, ::2], (13, 13)).repeat(2, 0).repeat(2, 1); z = lambda x, y: h[int((y + V.P0) * V.K), int((x + V.P0) * V.K)] + 16; L = [(172, 112), (173, 138), (180, 180), (190, 232), (214, 280), (244, 304), (270, 311), (298, 302), (328, 272), (348, 226), (355, 176), (346, 118), (312, 76)]
    from scipy.interpolate import CubicSpline as CS; C = CS(range(len(L)), np.array(L, float)); u = np.linspace(0, len(L) - 1, 60); P = C(u); D = C(u, 1); D = np.c_[-D[:, 1], D[:, 0]] / np.linalg.norm(D, axis=1)[:, None]; Z = P3.V.GF(np.array([z(*p) for p in P]), 3); U = lambda x, y, z: ((x - V.OX) / 100, (V.OY - y) / 100, z / 100); w = 5.2
    q = [U(*(p + d * w * s_), zz) for p, d, zz in zip(P, D, Z) for s_ in (-1, 1)] + [U(*(p + d * w * s_), zz - 5) for p, d, zz in zip(P, D, Z) for s_ in (-1, 1)]; n = len(P); f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)] + [(2 * n + 2 * i, 2 * n + 2 * i + 2, 2 * n + 2 * i + 3, 2 * n + 2 * i + 1) for i in range(n - 1)] + [(2 * i + k, 2 * i + 2 + k, 2 * n + 2 * i + 2 + k, 2 * n + 2 * i + k) for i in range(n - 1) for k in (0, 1)]
    P3.malla(q, f, 'cinta', [P3.color(FRESA, (.78, .66, .72))], .034, padre=e); c = np.array(U(270, 311, z(270, 305) + 3)); q, t = P3.sdf(lambda P: (lambda q: np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - 2.5)(np.abs(P) - (9, 7, 2)), (-15, -13, -8), (15, 13, 8), 1.); P3.malla(q / 100 + c, t, 'hebilla', [P3.color((255, 236, 214))], .034, padre=e); return e
class Pepita(P3.Pepa):
    def __init__(s, cabeza='liso', calidad=.9):
        V.material, P3.capa_cara, P3.casco, t = material, capa_cara, casco, P3.TEAL; P3.TEAL = VIOLETA; super().__init__(calidad); P3.TEAL = t; s.jo = rulo(s.t) if cabeza == 'rulo' else None; s.ba = None; s.cb = s.ca.matrix_basis.copy()
    def pose(s, e):
        r = super().pose(e); s.r.matrix_basis = s.r.matrix_basis @ Matrix.Diagonal((1, 1, ALTO, 1)); q = r.get('casco_suelto')   # casco_suelto: (matriz, lugar) en el mundo, sin aplastarse ni seguir al cuerpo
        for o in s.ca.children_recursive: o.hide_render = bool(r.get('sin_casco'))
        if r.get('barbijo') and not s.ba: s.ba = barbijo(s.t, P3.relieve()[0])
        if s.ba: [setattr(o, 'hide_render', not r.get('barbijo')) for o in s.ba.children_recursive]
        if s.jo: [setattr(o, 'hide_render', not (r.get('sin_casco') or q)) for o in s.jo.children_recursive]
        w = (q[3] if len(q) > 3 else 1.) if q else 0.   # cuánto de suelto: 1 en el aire, 0 puesto; en el medio, viaja derechito de un lugar al otro
        if s.ca.parent is None: s.ca.parent = s.t; s.ca.matrix_basis = s.cb; super().pose(e); s.r.matrix_basis = s.r.matrix_basis @ Matrix.Diagonal((1, 1, ALTO, 1))
        if q:
            bpy.context.view_layer.update(); m0 = s.ca.matrix_world.copy(); m1 = P3.matriz(np.asarray(q[0], float), np.asarray(q[1], float), q[2] if len(q) > 2 else 1.); l0, r0, e0 = m0.decompose(); l1, r1, e1 = m1.decompose(); s.ca.parent = None; s.ca.matrix_world = Matrix.LocRotScale(l0.lerp(l1, w), r0.slerp(r1, w), e0.lerp(e1, w)) if w < 1 else m1
        return r
def camara(w, h, alto, cy=2.45, m=6): s, c = V.escena(w, h, alto, cy, m); s.render.threads_mode = 'FIXED'; s.render.threads = 1; return s, c
nada = dict(sin_casco=1); BR = lambda i, d: {**{k + 'i': v for k, v in zip('mangp', i)}, **{k + 'd': v for k, v in zip('mangp', d)}}
ESP = lambda q: ((.22 - q[0][0], *q[0][1:]), (-q[1][0], *q[1][1:]), (-q[2][0], *q[2][1:]), q[3], (-q[4][0], *q[4][1:]))
CORRE_D = ((-.92, 1.18, 1.10), (.25, .55, .55), (.9, 0, -.2), 'punio', (-.8, -1, -.1)); CORRE_T = ((-1.22, 1.80, -.86), (-.35, -.65, -.75), (1, 0, 0), 'punio', (-.6, .5, -1.))
AG_I, AG_D = ((-1.20, 3.12, 1.62), (.30, 1, -.12), (.55, 0, -1), 'agarra', (-1, -.3, .1)), ((1.26, 3.10, 2.05), (-.30, 1, -.20), (-.55, 0, -1), 'agarra', (1, -.3, .1)); CA_I, CA_D = ((-1.02, 3.56, .74), (.42, 1, -.34), (.1, -.35, -1), 'palma', (-1, -.2, .1)), ((1.12, 3.56, .98), (-.42, 1, -.34), (-.1, -.35, -1), 'palma', (1, -.2, .1))
AR_I = ((-1.50, 3.52, .15), (-.10, 1, .05), (0, 0, 1), 'abierta', (-1, -.5, 0)); AR_D = ((1.62, 3.70, .30), (.05, 1, .05), (0, 0, 1), 'abierta', (1, -.5, 0)); HU_I = ((-.92, 1.02, 1.02), (.25, 1, .15), (.9, .1, -.5), 'palma', (-1, -.4, .1)); HU_D = ESP(HU_I)
ABRE = ((-1.60, 2.66, .2), (-.9, .5, 0), (0, .1, 1), 'palma', (-.4, -1, 0)); ATRAS = ((-1.42, 2.70, -.45), (-1, .25, -.3), (0, .5, 1), 'abierta', (-.5, -1, 0)); CINT = ((-.98, 1.74, .30), (.75, -.6, .15), (0, 0, -1), 'punio', (-1, .15, -.1))
SG = dict(sigue_i=1, sigue_d=1)
OH, UY, GRITO = Bo.F['o'], (1.10, .42, 0, 1., 0, -.6), (1.0, 1.25, .35, .1, 0, .2)
def corre(ph, amp=1.6): import actua_3d as A; e = A.anda(ph, amp); e.pop('_br'); e.update(inclina=16, baja=-.02, giro=47, abre=9); return e
POSES = dict(
    aguanta=dict(giro=38, inclina=17, abre=9, pie_i=(-.22, 0, -.58), pie_d=(.50, 0, .52), pt_i=-16, casco_g=(-7, 0), boca=UY, ceja=(.9, .9), ceja_g=(14, 14), mira=(.1, .8), pupila=.85, **SG, **BR(AG_I, ((1.72, 2.30, .30), (.95, .35, .1), (0, .2, 1), 'abierta', (.3, -1, 0)))),
    vuela=dict(giro=20, y=.10, inclina=-6, abre=40, boca=GRITO, ceja=(1.1, 1.1), pupila=.72, mira=(.35, .95), casco_suelto=(rot('z', -28) @ rot('x', -22), (1.05, 5.55, -.3)), **SG, **BR(AR_I, AR_D)),
    toca=dict(giro=-8, inclina=2, boca=OH, ceja=(1., 1.), ceja_g=(12, 12), pupila=.8, mira=(0, .7), **nada, **SG, **BR(CA_I, CA_D)),
    **{f'corre{i}': {**corre(i / 4), 'boca': GRITO, 'ceja': (.5, .5), 'mira': (.3, .4), **SG, **nada, **(BR(CORRE_T, ESP(CORRE_D)) if i in (0, 3) else BR(CORRE_D, ESP(CORRE_T)))} for i in range(4)},
    salta=dict(giro=34, y=.75, inclina=4, ladea=-9, abre=12, pie_i=(-.22, .25, -.55), pt_i=-38, pie_d=(.44, .05, .30), pt_d=-20, boca=Bo.FELIZ, ceja=(.8, .8), mira=(.3, .9), **nada, **SG, **BR(ATRAS, ((1.42, 3.92, .5), (.05, 1, .1), (0, 0, 1), 'abierta', (1, -.4, 0)))),
    atrapa=dict(giro=-10, feliz=1., boca=Bo.FELIZ, ceja=(.8, .8), casco_suelto=(rot('z', -5) @ rot('x', 8), (.10, 4.33, .30)), **SG, **BR(((-.98, 4.02, .66), (.12, 1, .02), (.4, 0, 1), 'agarra', (-1, -.4, 0)), ((1.18, 4.02, .66), (-.12, 1, .02), (-.4, 0, 1), 'agarra', (1, -.4, 0)))),
    avisa=dict(giro=12, boca=Bo.F['a'], ceja=(.4, .4), barbijo=1, **BR(CINT, ESP(ABRE))))
if __name__ == '__main__':
    m, d, F = sys.argv[1], sys.argv[2], sys.argv[3].split(','); os.makedirs(d, exist_ok=True); cab = sys.argv[4] if len(sys.argv) > 4 else 'liso'
    s, c = camara(700, 760, 6.4, 2.6) if m == 'boceto' else camara(900, 1100, 7.3, 3.1); s.render.resolution_percentage = int(os.environ.get('PCT', 100)); p = Pepita(cab)
    G_ = dict(frente=0, izq=-40, tres=35, sesenta=60, perfil=80, atras=180, der=40)
    for n in F:
        if m == 'poses': e = POSES[n]
        elif m == 'casco': gx, gy, gz = [float(x) for x in n.split('_')]; e = dict(y=-60, casco_suelto=(rot('y', gy) @ rot('x', gx) @ rot('z', gz), (0, 2.7 if gx < 90 else 2.5, 0), 2.1))
        else: g = G_[n.replace('sin_', '')]; e = dict(giro=g, abre=9 if abs(g) in (60, 80) else 66, boca=Bo.FELIZ, sin_casco=n.startswith('sin_'))
        p.pose(e); s.render.filepath = f'{d}/{cab}_{n}.png'; bpy.ops.render.render(write_still=True)
