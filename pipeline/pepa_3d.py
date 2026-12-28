"""Pepa 3D completa: el dibujo original con volumen (pepa_volumen.py) + cara viva, codos, rodillas, guantes con dedos y accesorios. Se corre con el Blender de la caja (bpy), sin conector.
  b3/bin/python pipeline/pepa_3d.py lamina CARPETA            láminas de ángulos, manos, señas y accesorios
Uso: s, cam = V.escena(...); p = Pepa(); p.pose(e); render. 'e' es un diccionario (ver BASE). Unidades: 1 = 100 px del dibujo. En la pose: x derecha, y arriba, z hacia adelante de Pepa.
Reglas de Legui: el diseño no se cambia; nunca un solo dedo hacia arriba; el pulgar siempre del lado de la cabeza con la palma al frente."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, bpy
from mathutils import Matrix, Vector
from scipy.interpolate import LinearNDInterpolator
from scipy.spatial import Delaunay
from skimage.measure import marching_cubes
import pepa_volumen as V, boca_es as Bo
R, INK, GF, DT = V.R, V.INK, V.GF, V.DT; AMA = np.array((255, 186, 20), np.float32); CREMA, SC = V.CREMA, V.SC; ORO, TEAL, MARR = (255, 190, 30), V.TEAL, (66, 43, 26)
nz = lambda v: v / (np.linalg.norm(v) + 1e-9); v3 = lambda *a: np.array(a, float); Bl = lambda v: (v[0], -v[2], v[1]); sm = lambda a, b, t: (lambda u: u * u * (3 - 2 * u))(min(1., max(0., (t - a) / (b - a))))
def rot(eje, g): c, s = math.cos(math.radians(g)), math.sin(math.radians(g)); return {'x': np.array([[1, 0, 0], [0, c, -s], [0, s, c]]), 'y': np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]), 'z': np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])}[eje]
CAM = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.]])   # pose -> Blender
def matriz(M, p, e=1.): m = np.eye(4); m[:3, :3] = CAM @ M @ CAM.T * e; m[:3, 3] = Bl(p); return Matrix(m)
# ---------- cuerpo: misma cara, roca más redonda y con facetas limpias a los costados ----------
FC, FR = (270, 178), (112, 128)   # centro y tamaño de la cúpula de la cara
OJOS = ((234., 165., 26.2, 46.), (306., 165., 26.2, 46.))
def relieve():
    P = np.array([(x, y, 0) for x, y in V.BORDE] + [q for q in V.ESQ if ((q[0] - FC[0]) / 88) ** 2 + ((q[1] - FC[1]) / 98) ** 2 > 1], float); an = np.linspace(0, 2 * math.pi, 14, endpoint=False); fc = [(FC[0] + 84 * math.cos(a), FC[1] + 92 * math.sin(a)) for a in an] + [(FC[0] + 45 * math.cos(a), FC[1] + 50 * math.sin(a)) for a in an[::2]] + [FC]
    cup = lambda x, y: 40 + 62 * np.sqrt(np.clip(1 - ((x - FC[0]) / FR[0]) ** 2 - ((y - FC[1]) / FR[1]) ** 2, 0, 1)); P = np.r_[P, [(x, y, cup(x, y)) for x, y in fc if V.poli(V.BORDE)[int((y + V.P0) * V.K), int((x + V.P0) * V.K)]]]
    tr = Delaunay(P[:, :2]); h = LinearNDInterpolator(tr, P[:, 2], 0)(V.X, V.Y); k = GF((((V.X - FC[0]) / 80) ** 2 + ((V.Y - FC[1]) / 92) ** 2 < 1).astype(np.float32), 8); h = h * (1 - k) + cup(V.X, V.Y) * k
    for x, y, a, b in OJOS: r2 = ((V.X - x) / (a + 5)) ** 2 + ((V.Y - y) / (b + 5)) ** 2; h = h + 13 * np.sqrt(np.clip(1 - r2, 0, 1))
    return h, P, tr
def lomo():   # espalda: más redondeada que antes
    q = [(205, 128, 62), (300, 118, 64), (352, 165, 46), (196, 222, 60), (268, 205, 80), (322, 238, 54), (240, 290, 48), (138, 165, 36), (368, 112, 32)]; P = np.array([(x, y, 0) for x, y in V.BORDE] + q, float); tr = Delaunay(P[:, :2]); return LinearNDInterpolator(tr, P[:, 2], 0)(V.X, V.Y), P, tr
def facetas(P, tr, tono=1.):   # color plano por faceta, según hacia dónde mira, con la arista clarita
    t = np.zeros((V.HH, V.WW, 3), np.float32); l = np.zeros((V.HH, V.WW), np.uint8); em = np.zeros((V.HH, V.WW), np.float32); L = nz(v3(-.45, .62, .64)); px = lambda q: np.int32((q[:, :2] + V.P0) * V.K)
    for s in tr.simplices:
        q = P[s]; n = np.cross(q[1] - q[0], q[2] - q[0]); n = nz(n * np.sign(n[2] or 1)); d = -n[1] * L[1] + n[0] * L[0] + n[2] * L[2]; c = [(196, 116, 10), (226, 146, 12), (246, 170, 16), (255, 186, 20), (255, 206, 66)][int(np.digitize(d, (.12, .38, .60, .84)))]; cv2.fillPoly(t, [px(q)], tuple(map(float, c)), cv2.LINE_AA); cv2.polylines(l, [px(q)], True, 255, 2, cv2.LINE_AA); m = np.zeros(em.shape, np.uint8); cv2.fillPoly(m, [px(q)], 255); em[m > 0] = 1 - n[2]
    k = GF(l.astype(np.float32) / 255, .7)[..., None] * .5 * tono; return t * (1 - k) + np.array((255, 222, 116), np.float32) * k, em
def malla(q, t, n, mats, borde=.046, uv=None, idx=None, suave=True, padre=None):   # q en unidades de pose
    me = bpy.data.meshes.new(n); me.from_pydata([Bl(v) for v in np.asarray(q, float)], [], [tuple(map(int, f)) for f in t]); me.update(); import bmesh; b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free(); o = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(o); o.parent = padre; me.polygons.foreach_set('use_smooth', [suave] * len(me.polygons))
    for m in mats: me.materials.append(m)
    if borde: me.materials.append(tinta()); d = o.modifiers.new('c', 'SOLIDIFY'); d.thickness = borde; d.offset = 1; d.use_flip_normals = True; d.material_offset = len(mats); d.use_rim = False; d.use_even_offset = not suave
    return o
MT = {}
def halo(f, lo, hi, st, borde, padre, n, U=lambda q: q / 100):   # el contorno es la misma forma un poco más grande y dada vuelta: nunca se cruza consigo misma
    lo, hi = np.array(lo) - 8, np.array(hi) + 8; q, t = V.sdf(lambda P: f(P) - borde, lo, hi, st); return interior(U(q), t, n, padre)
def interior(q, t, n, padre):
    me = bpy.data.meshes.new(n + '_tinta'); me.from_pydata([Bl(v) for v in q], [], [tuple(map(int, f)) for f in t]); me.update(); import bmesh; b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); bmesh.ops.reverse_faces(b, faces=b.faces); b.to_mesh(me); b.free(); o = bpy.data.objects.new(n + '_tinta', me); bpy.context.scene.collection.objects.link(o); o.parent = padre; me.materials.append(tinta()); return o
def tinta(): MT['t'] = MT.get('t') or V.material('tinta', col=INK, hull=True); return MT['t']
def color(c, som=(.66, .58, .56)): MT[c] = MT.get(c) or V.material(f'c{len(MT)}', col=c, som=som); return MT[c]
def vacio(n, padre=None): e = bpy.data.objects.new(n, None); bpy.context.scene.collection.objects.link(e); e.parent = padre; return e
def sdf(f, lo, hi, st): q, t = V.sdf(f, lo, hi, st); return q, t
capsula = lambda P, a, b, r0, r1=None: (lambda a, b: (lambda h: np.linalg.norm(P - a - h[..., None] * (b - a), axis=-1) - (r0 + (r1 - r0) * h if r1 else r0))(np.clip(((P - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)))(np.array(a, float), np.array(b, float))
# ---------- guantes ----------  mano del lado derecho de la pantalla, palma al frente (+z), dedos hacia +y, pulgar hacia -x. La otra es el espejo.
def cadena(P, pts, r): return np.min([capsula(P, a, b, r) for a, b in zip(pts, pts[1:])], 0)
MANOS = dict(
    abierta=dict(palma=((2, 32, 0), (25, 25, 14)), dedos=[[(-6, 44, 0), (-9, 78, 2)], [(10, 44, 0), (22, 73, 2)], [(20, 34, 0), (43, 56, 2)]], pulgar=[(-12, 26, 3), (-33, 46, 8)], r=(11, 11, 10.5, 10.5)),
    palma=dict(palma=((2, 32, 0), (24, 25, 13)), dedos=[[(-8, 44, 0), (-9, 66, 5), (-8, 82, 13)], [(6, 44, 0), (8, 70, 6), (9, 86, 15)], [(18, 38, 0), (24, 60, 5), (26, 74, 13)]], pulgar=[(-14, 24, 4), (-32, 38, 12), (-36, 52, 16)], r=(9.6, 9.8, 9.2, 10)),
    punio=dict(palma=((2, 33, 0), (27, 25, 17)), dedos=[[(-13, 46, 0), (-14, 60, 7), (-12, 50, 20)], [(3, 48, 0), (3, 64, 7), (3, 52, 21)], [(18, 44, 0), (19, 57, 7), (17, 47, 19)]], pulgar=[(-20, 28, 6), (-25, 42, 14), (-10, 46, 27)], r=(11, 11.5, 10.5, 9.5)),
    senala=dict(palma=((2, 33, 0), (26, 25, 16)), dedos=[[(-10, 46, 0), (-11, 92, 0)], [(6, 48, 0), (6, 62, 7), (6, 50, 20)], [(20, 44, 0), (20, 56, 7), (18, 46, 19)]], pulgar=[(-18, 26, 7), (-22, 38, 16), (-6, 44, 26)], r=(10.5, 11.5, 10.5, 9.5)),
    agarra=dict(palma=((3, 31, -3), (24, 25, 13)), dedos=[[(-13, 46, -2), (-13, 56, 14), (-13, 42, 28), (-13, 30, 25)], [(4, 47, -2), (4, 58, 15), (4, 43, 30), (4, 30, 26)], [(20, 43, -2), (20, 53, 14), (19, 40, 27), (19, 29, 24)]], pulgar=[(-18, 20, 6), (-27, 26, 20), (-24, 36, 31)], r=(9.8, 10.2, 9.6, 9.2)))
def mano(n, lado, st=.9):
    d = MANOS[n]; r = d['r']; pc, pr = d['palma']; D = [lambda P, p=p, q=q: cadena(P, p, q) for p, q in zip(d['dedos'], r)]; T = lambda P: cadena(P, d['pulgar'], r[3]); pal = lambda P: V.eli(P, pc, pr); pu = lambda P: np.hypot(np.hypot(P[..., 0], P[..., 2] * 1.12) - 11, (P[..., 1] - 5) * .95) - 9.; k = 7.
    def f(P):
        x = pal(P)
        for g in D: x = V.une(x, g(P), k if n in ('abierta', 'palma') else 4.)
        return np.minimum(V.une(x, T(P), 5.), pu(P))
    q, t = sdf(f, (-60, -12, -26), (66, 106, 48), st); Q = q[None]; E = np.stack([g(Q)[0] for g in D] + [T(Q)[0], pu(Q)[0], pal(Q)[0]]); lin = np.zeros(len(q))   # tinta donde se tocan dos dedos, el pulgar o el puño con la mano
    pares = [(0, 1), (1, 2)] + ([(3, 0), (3, 1)] if n in ('punio', 'senala', 'agarra') else []) + [(4, 5)]
    for i, j in pares: a, b = E[i], E[j]; g = np.abs(a - b); w, h = (3.6, 4.) if (i, j) != (4, 5) else (4.6, 6.); lin = np.maximum(lin, np.clip((w - g) / 1.7, 0, 1) * np.clip((h - np.maximum(a, b)) / 1.5, 0, 1))
    if n in ('abierta', 'palma'): lin *= ~((q[:, 1] < 50) & (q[:, 1] > 20))
    lin *= ~((np.abs(q[:, 0]) < 7) & (q[:, 1] < 22))   # la rayita del puño se corta al medio, como en el dibujo
    q = q * (lado, 1, 1); o = malla(q / 100, t, f'mano_{n}{lado}', [guante()], 0); hl = halo(f, (-60, -12, -26), (66, 106, 48), 1.7, 4.3, o, 'm', lambda q: q * (lado, 1, 1) / 100); at = o.data.color_attributes.new('tinta', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.c_[lin, lin, lin, np.ones(len(q))].ravel()); return o
def guante():
    if 'g' in MT: return MT['g']
    m = V.material('guante', col=CREMA, som=(.88, .80, .68)); N, L = m.node_tree.nodes, m.node_tree.links; e = next(x for x in N if x.type == 'EMISSION'); c = e.inputs[0].links[0].from_socket; a = N.new('ShaderNodeVertexColor'); a.layer_name = 'tinta'; x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; L.new(a.outputs[0], x.inputs[0]); L.new(c, x.inputs[6]); x.inputs[7].default_value = (*V.lin(INK), 1); L.new(x.outputs[2], e.inputs[0]); MT['g'] = m; return m
# ---------- mangueras (brazos y piernas) ----------
class Manguera:
    N, K = 26, 14
    def __init__(s, n, r): s.r = r; s.o = malla(np.random.rand(s.N * s.K, 3), [(i * s.K + j, i * s.K + (j + 1) % s.K, (i + 1) * s.K + (j + 1) % s.K, (i + 1) * s.K + j) for i in range(s.N - 1) for j in range(s.K)], n, [color(MARR, (.8, .8, .8))], borde=.022)
    def pon(s, a, k, b, dureza=.42):   # curva a-k-b: recta, codo redondeado, recta
        q0, q1 = a + (k - a) * dureza, k + (b - k) * (1 - dureza); u = np.linspace(0, 1, 14)[:, None]; C = np.r_[[a + (q0 - a) * w for w in np.linspace(0, .9, 6)], (1 - u) ** 2 * q0 + 2 * u * (1 - u) * k + u * u * q1, [q1 + (b - q1) * w for w in np.linspace(.1, 1, 6)]]; T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; e = nz(np.cross(k - a, b - k)); e = e if np.linalg.norm(np.cross(k - a, b - k)) > 1e-4 else nz(np.cross(b - a, v3(.1, .2, 1))); P = []
        for c, t in zip(C, T): u_ = nz(e - t * (e @ t)); w = np.cross(t, u_); P += [c + s.r * (math.cos(x) * u_ + math.sin(x) * w) for x in np.linspace(0, 2 * math.pi, s.K, endpoint=False)]
        P = np.array(P); s.o.data.vertices.foreach_set('co', np.c_[P[:, 0], -P[:, 2], P[:, 1]].ravel()); s.o.data.update()
def codo(a, b, polo, L, tope=.5): m = (a + b) / 2; d = np.linalg.norm(b - a); q = nz(b - a); p = np.array(polo, float); p = nz(p - q * (p @ q)); return m + p * min(tope, math.sqrt(max(.0025, (L / 2) ** 2 - (d / 2) ** 2)))
# ---------- botas ----------
def bota(n, lado, padre):
    e = vacio(n, padre); arco = lambda z: .0036 * np.maximum(0, z - 28) ** 2 + .010 * np.maximum(0, -z - 14) ** 2; st = 1.6   # la puntera se levanta un poquito
    pie = lambda P, g=0.: V.une(V.eli(P * (1, 0, 1), (0, 0, 40), (32 + g, 900, 40 + g)), V.eli(P * (1, 0, 1), (0, 0, -4), (25 + g, 900, 26 + g)), 12)
    def cana(P): x, y, z = P[..., 0], P[..., 1], P[..., 2]; return np.maximum(np.hypot(x, z + 3) - 19.5 - .04 * np.maximum(0, 60 - y), np.maximum(y - 76, 12 - y))
    up = lambda P: np.maximum(V.une(V.une(V.eli(P, (0, 21, 42), (36, 37, 42)), V.eli(P, (0, 24, -3), (26, 30, 26)), 13), cana(P), 10), 17 + arco(P[..., 2]) - P[..., 1])
    def suela(P):
        y = P[..., 1] - arco(P[..., 2]); a = pie(P, 2.); b = np.abs(y - 9.5) - 9.5; q = np.stack([a + 4, b + 4], -1); d = np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - 4; taco = np.maximum(np.abs(P[..., 2] - 9) - 5.5, y - 7.); return np.maximum(d, -taco)
    U = lambda q: q / 100; q, t = sdf(up, (-44, 4, -40), (44, 92, 92), st); malla(U(q), t, n + '_c', [color(TEAL, (.68, .72, .76))], 0, padre=e); halo(up, (-44, 4, -40), (44, 92, 92), st, 4.4, e, n); q, t = sdf(suela, (-44, -4, -40), (44, 40, 92), st); malla(U(q), t, n + '_s', [color(CREMA, SC)], 0, padre=e); halo(suela, (-44, -4, -40), (44, 40, 92), st, 4.4, e, n); fi = lambda P: np.maximum(np.abs(P[..., 1] - arco(P[..., 2]) - 21.) - 1.7, pie(P, 1.2)); q, t = sdf(fi, (-44, 4, -40), (44, 46, 92), 1.2); malla(U(q), t, n + '_f', [color(INK)], 0, padre=e)
    q, t = sdf(lambda P: np.hypot(np.hypot(P[..., 0], P[..., 2] + 3) - 17, (P[..., 1] - 78) * .85) - 9, (-36, 60, -38), (36, 96, 34), st); malla(U(q), t, n + '_p', [color(CREMA, SC)], padre=e)
    fr = lambda x, y: (lambda z: z[np.argmax(up(np.c_[np.full_like(z, x), np.full_like(z, y), z]) < 0)] + .4)(np.arange(90, -40, -.5)); al = lambda x, z: (lambda y: y[np.argmax(up(np.c_[np.full_like(y, x), y, np.full_like(y, z)]) < 0)] + .3)(np.arange(95, 5, -.5))
    for y, w in ((62, 11), (55, 14)): L = [(w * u, y + 4 * u * u, fr(w * u, y + 4 * u * u)) for u in np.linspace(-1, 1, 9)]; q, t = V.tubo(np.array(L), 1.5, 8); malla(U(q), t, n + '_l', [color(INK)], 0, padre=e)
    q, t = sdf(lambda P: V.eli(P, (-lado * 15, al(-lado * 15, 54), 54), (5.5, 4., 12)), (-34, 20, 34), (34, 76, 74), 1.); malla(U(q), t, n + '_b', [color((255, 244, 214), (1, 1, 1))], 0, padre=e); return e
# ---------- casco: el de V.casco3 más la banda del medio en relieve ----------
def casco(padre):
    e = V.casco3(padre); f = lambda P: np.maximum(np.maximum(V.eli(P, (0, 0, 0), (V.AC + 2, V.HC + 4.5, V.BC + 4)), np.abs(P[..., 0]) - 19 - .07 * np.abs(P[..., 2])), P[..., 1] + 9); q, t = V.sdf(f, (-30, -98, -96), (30, 4, 96)); V.objeto('casco_banda', q + (V.OX, V.OY, 0), t, e, tex=False, col=CREMA, som2=SC, borde=3.4)
    for g in (-1, 1): L = [(g * (20.5 + .07 * abs(V.BC * u)), -(V.HC + 1.5) * math.sqrt(max(0, 1 - (21 / V.AC) ** 2 - (u * .985) ** 2)), V.BC * u * .985) for u in np.linspace(-.97, .97, 25)]; q, t = V.tubo(np.array(L) + (V.OX, V.OY, 0), 2., 8); V.objeto('casco_filo', q, t, e, tex=False, col=INK, borde=0)
    [bpy.data.objects.remove(o) for o in [o for o in e.children if o.name.startswith('casco_raya')][:2]]; return e
# ---------- accesorios ----------
def lee_textura(n, a): p = V.TMP + n + '.png'; cv2.imwrite(p, np.asarray(a)[..., ::-1]); m = V.material(n, p, som=(.74, .66, .62)); return m
def cil(a, b, r0, r1, n, c, padre, k=24, borde=.04, tapas=True):
    a, b = np.array(a, float), np.array(b, float); t = nz(b - a); u = nz(np.cross(t, v3(.3, .1, 1))); w = np.cross(t, u); an = np.linspace(0, 2 * math.pi, k, endpoint=False); q = [p + r * (math.cos(x) * u + math.sin(x) * w) for p, r in ((a, r0), (b, r1)) for x in an]; f = [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)] + ([tuple(range(k)), tuple(range(k, 2 * k))] if tapas else []); return malla(q, f, n, [color(c)], borde, suave=False, padre=padre)
def microfono():   # retro: bocha dorada con reja y cubo de noticiero con su nombre. El eje es +y; la mano agarra en el origen
    from PIL import Image, ImageDraw, ImageFont
    e = vacio('microfono'); cil((0, -.34, 0), (0, .34, 0), .065, .095, 'mango', (60, 44, 40), e); cil((0, -.40, 0), (0, -.33, 0), .078, .078, 'cola', ORO, e); q, t = sdf(lambda P: np.linalg.norm(P, axis=-1) - 20.5, (-24, -24, -24), (24, 24, 24), 1.4); o = malla(q / 100 + (0, .80, 0), t, 'bocha', [color(ORO, (.80, .62, .42))], padre=e)
    for i in range(5): y = -.14 + .07 * i; r = math.sqrt(.207 ** 2 - y ** 2); q, t = V.tubo([(r * math.cos(a), .80 + y, r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 30)], .0075, 6); malla(q, t, 'reja', [color((168, 104, 14))], 0, padre=e)
    for i in range(6): b = math.pi * i / 6; q, t = V.tubo([(.207 * math.cos(a) * math.cos(b), .80 + .207 * math.sin(a), .207 * math.cos(a) * math.sin(b)) for a in np.linspace(0, 2 * math.pi, 30)], .0075, 6); malla(q, t, 'reja', [color((168, 104, 14))], 0, padre=e)
    cil((0, .585, 0), (0, .635, 0), .15, .15, 'aro', CREMA, e, borde=.03); im = Image.new('RGB', (512, 512), TEAL); d = ImageDraw.Draw(im); d.rounded_rectangle((26, 26, 486, 486), 40, outline=CREMA, width=16); ft = lambda z: ImageFont.truetype(FUENTE, z)
    for tx, y, z, c in (('PEPA', 190, 178, CREMA), ('MINERA', 345, 112, (255, 206, 66))): d.text((256, y), tx, font=ft(z), fill=c, anchor='mm', stroke_width=5, stroke_fill=INK)
    a, h0, h1 = .19, .28, .60; q, t, uv = [], [], []
    for g in range(4): M = rot('y', 90 * g); q += [M @ v3(x, y, a) for x, y in ((-a, h0), (a, h0), (a, h1), (-a, h1))]; t.append(tuple(range(4 * g, 4 * g + 4))); uv += [(0, 0), (1, 0), (1, 1), (0, 1)]
    q += [v3(x, h, z) for h in (h0, h1) for x, z in ((-a, -a), (a, -a), (a, a), (-a, a))]; t += [(16, 17, 18, 19), (20, 21, 22, 23)]; uv += [(.02, .5)] * 8; o = malla(q, t, 'cubo', [lee_textura('cubo', np.array(im))], .04, suave=False, padre=e); u = o.data.uv_layers.new(); [setattr(u.data[l.index], 'uv', uv[l.vertex_index]) for l in o.data.loops]; return e
FUENTE = next(p for p in (R + 'assets/fonts/LilitaOne-Regular.ttf', '/usr/share/fonts/opentype/inter/Inter-Black.otf', '/usr/share/fonts/opentype/inter/Inter-Bold.otf') if os.path.exists(p))
def paraguas():   # gajos facetados de oro y teal, como una pepita abierta; puntera de pepita y mango curvo
    e = vacio('paraguas'); n = 8; tela = vacio('tela', e); tela.location = Bl((0, 2.9, 0)); Rr, al = 1.62, .86; y0 = 2.9; q, fo, ft_ = [], [], []; perf = lambda s: (Rr * math.sin(s * 1.32) / math.sin(1.32), y0 + al * (math.cos(s * 1.32) - math.cos(1.32)) / (1 - math.cos(1.32)))
    m = 7; sub = 6; f = {0: [], 1: []}
    for g in range(n):   # cada gajo cuelga un poco entre varillas y termina en onda
        i0 = len(q)
        for i in range(m + 1):
            r, y = perf(i / m)
            for j in range(sub + 1): w = j / sub; a = 2 * math.pi * (g + w) / n; c = math.sin(math.pi * w); k = 1 - .10 * c * (i / m); q.append(v3(r * k * math.cos(a), y + (.13 * c * (i / m) ** 6) - .02 * c * i / m, r * k * math.sin(a)))
        f[g % 2] += [(i0 + i * (sub + 1) + j, i0 + i * (sub + 1) + j + 1, i0 + (i + 1) * (sub + 1) + j + 1, i0 + (i + 1) * (sub + 1) + j) for i in range(m) for j in range(sub)]
    for g, c in ((0, ORO), (1, TEAL)): us = sorted({v for x in f[g] for v in x}); mp = {v: i for i, v in enumerate(us)}; o = malla([q[v] for v in us], [tuple(mp[v] for v in x) for x in f[g]], 'gajo', [color(c, (.72, .62, .55))], 0, padre=tela); d = o.modifiers.new('g', 'SOLIDIFY'); d.thickness = .02; d.offset = 0
    for g in range(n): a = 2 * math.pi * g / n; q2, t2 = V.tubo([(perf(s)[0] * 1.004 * math.cos(a), perf(s)[1] + .008, perf(s)[0] * 1.004 * math.sin(a)) for s in np.linspace(.02, 1.02, 9)], .017, 8); malla(q2, t2, 'var', [color(INK)], 0, padre=tela); o = bola(CREMA, .05, tela); o.location = Bl((Rr * 1.02 * math.cos(a), y0 - .02, Rr * 1.02 * math.sin(a)))
    for x in tela.children: x.location = [a - b for a, b in zip(x.location, Bl((0, 2.9, 0)))]
    L = []
    for g in range(n):
        for w in np.linspace(0, 1, 9)[:-1]: a = 2 * math.pi * (g + w) / n; c = math.sin(math.pi * w); L.append((Rr * (1 - .10 * c) * math.cos(a), .11 * c, Rr * (1 - .10 * c) * math.sin(a)))
    q2, t2 = V.tubo(L + [L[0]], .02, 8); malla(q2, t2, 'filo', [color(INK)], 0, padre=tela); cil((0, -.42, 0), (0, y0 + al, 0), .038, .038, 'palo', (150, 92, 48), e, 14, .03)
    q2, t2 = V.tubo([(0, -.36, 0), (0, -.55, 0), (.05, -.69, 0), (.17, -.74, 0), (.29, -.68, 0), (.32, -.56, 0)], .055, 12); malla(q2, t2, 'mango', [color((196, 74, 44))], .035, padre=e); o = pepita(.12, e); o.location = Bl((0, y0 + al + .10, 0)); return e
def bola(c, r, padre, borde=.025): bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=r); o = bpy.context.object; v = [(w.co[0], w.co[2], w.co[1]) for w in o.data.vertices]; f = [tuple(p.vertices) for p in o.data.polygons]; bpy.data.objects.remove(o); return malla(v, f, 'bola', [color(c)], borde, padre=padre)
def pepita(r, padre, semilla=5): g = np.random.default_rng(semilla); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=r); o = bpy.context.object; v = [np.array(w.co) * g.uniform(.8, 1.18) for w in o.data.vertices]; f = [tuple(p.vertices) for p in o.data.polygons]; bpy.data.objects.remove(o); return malla(v, f, 'pepita', [color(ORO)], .03, suave=False, padre=padre)
def anteojos(padre):   # de sol, retro, para el pronóstico de calor
    e = vacio('anteojos', padre); U = lambda x, y, z: v3((x - V.OX) / 100, (V.OY - y) / 100, z / 100)
    for x in (OJOS[0][0], OJOS[1][0]):
        an = np.linspace(0, 2 * math.pi, 40, endpoint=False); L = [(x + 35.5 * math.cos(a), 165 + 51 * math.sin(a), 130 - .0046 * (x + 35.5 * math.cos(a) - 270) ** 2) for a in an]; c = [U(*p) for p in L] + [U(x, 163, 134 - .0046 * (x - 270) ** 2)]; malla(c, [(i, (i + 1) % 40, 40) for i in range(40)], 'lente', [color((44, 60, 66), (1, 1, 1))], 0, padre=e); q, t = V.tubo([U(*p) for p in L + [L[0]]], .045, 10); malla(q, t, 'marco', [color(TEAL)], .03, padre=e)
        for d in (0, 10): B_ = [U(x - 20 + d + 20 * w, 176 - 40 * w, 134.5 - .0046 * (x - 12 + d - 270) ** 2 + 1.5) for w in (0, 1)]; q, t = V.tubo([B_[0], (B_[0] + B_[1]) / 2, B_[1]], .022 if d == 0 else .012, 6); malla(q, t, 'brillo', [color((255, 244, 214), (1, 1, 1))], 0, padre=e)
    q, t = V.tubo([U(262, 158, 131), U(270, 154, 133), U(278, 158, 131)], .04, 10); malla(q, t, 'puente', [color(TEAL)], .03, padre=e)
    for g, x in ((-1, 198), (1, 342)): q, t = V.tubo([U(x, 160, 106), U(x + g * 10, 158, 72), U(x + g * 16, 156, 30)], .035, 10); malla(q, t, 'patilla', [color(TEAL)], .03, padre=e)
    return e
# ---------- de moza: bandeja, campana, jabón, libreta, lápiz, puntero, moño y repasador ----------
def torno(P, n, c, padre, borde=.035, k=40, som=(.70, .66, .66)):   # sólido de revolución: P = [(radio, alto)]
    q = [(r * math.cos(a), h, r * math.sin(a)) for r, h in P for a in np.linspace(0, 2 * math.pi, k, endpoint=False)]; m = len(P); return malla(q, [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(m - 1) for j in range(k)] + [tuple(range(k)), tuple(range((m - 1) * k, m * k))], n, [color(c, som)], borde, padre=padre)
PLATA, PLATA2 = (206, 212, 210), (244, 246, 240)
def bandeja():   # el origen es donde la sostiene la mano; la tapa mira a +y
    e = vacio('bandeja'); torno([(.30, .0), (.74, .02), (.86, .09), (.84, .115), (.72, .05), (.02, .05)], 'fuente', PLATA, e); q, t = V.tubo([(.85 * math.cos(a), .105, .85 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 60)], .022, 8); malla(q, t, 'filo', [color(PLATA2)], .016, padre=e); return e
def campana():
    e = vacio('campana'); R_, A_ = .62, .60; torno([(R_ + .05, 0), (R_ + .05, .05), (R_, .06)] + [(R_ * math.cos(a), .06 + A_ * math.sin(a)) for a in np.linspace(.05, 1.50, 14)], 'domo', PLATA, e, som=(.72, .74, .78)); torno([(.05, .64), (.05, .72), (.11, .77), (.12, .84), (.06, .91), (.01, .92)], 'perilla', ORO, e, .028, 20)
    for a0, a1, w, g in ((2.02, 2.42, .055, .3), (1.80, 1.90, .04, .3)):   # reflejos pintados
        for u, z in ((np.linspace(g, 1.12, 12), 0),): q, t = [], []; q = [(1.03 * R_ * math.cos(b) * math.cos(a), .06 + 1.03 * A_ * math.sin(b), 1.03 * R_ * math.cos(b) * math.sin(a)) for b in u for a in (a0 + (a1 - a0) * .5 * (1 - math.sin(math.pi * (b - g) / (1.12 - g))), a1 - (a1 - a0) * .5 * (1 - math.sin(math.pi * (b - g) / (1.12 - g))))]; malla(q, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(u) - 1)], 'reflejo', [color((255, 255, 248), (1, 1, 1))], 0, padre=e)
    return e
def jabon():   # pan de jabón con su nombre en relieve, plato y espuma
    from PIL import Image, ImageDraw, ImageFont
    e = vacio('jabon'); torno([(.30, 0), (.52, .05), (.50, .075), (.30, .04), (.02, .04)], 'plato', (252, 246, 230), e, .028); f = lambda P: (lambda q: np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - 9)(np.abs(P * (1, 1, 1)) - (30, 11, 13)); q, t = sdf(f, (-42, -23, -25), (42, 23, 25), 1.6); o = malla(q / 100 + (0, .27, 0), t, 'pan', [color((244, 150, 168), (.80, .66, .74))], .035, padre=e)
    im = Image.new('RGB', (600, 260), (250, 176, 190)); d = ImageDraw.Draw(im); d.rounded_rectangle((8, 8, 592, 252), 60, outline=(206, 92, 118), width=10); d.text((300, 132), 'SOAP', font=ImageFont.truetype(FUENTE, 178), fill=(255, 246, 236), anchor='mm', stroke_width=11, stroke_fill=(176, 62, 92)); a = .29; q = [(-a, .27 - .115, .222), (a, .27 - .115, .222), (a, .27 + .115, .222), (-a, .27 + .115, .222)]; o = malla(q, [(0, 1, 2, 3)], 'nombre', [lee_textura('jabon', np.array(im))], 0, suave=False, padre=e); u = o.data.uv_layers.new(); [setattr(u.data[l.index], 'uv', ((0, 0), (1, 0), (1, 1), (0, 1))[l.vertex_index]) for l in o.data.loops]
    g = np.random.default_rng(3)
    for i in range(15): b = 2 * math.pi * i / 15 + g.uniform(-.1, .1); r = g.uniform(.05, .10); o = bola((238, 248, 250), r, e, .02); z = .20 * math.sin(b) + .04; o.location = Bl((.40 * math.cos(b), .07 + r * .5, z if z < .16 else .27))
    for x, y, z, r in ((-.24, .47, .0, .09), (-.10, .49, .05, .07), (-.33, .42, .06, .06)): o = bola((238, 248, 250), r, e, .02); o.location = Bl((x, y, z))
    return e
def libreta():   # de comandas; se agarra de abajo, la hoja mira a +z
    from PIL import Image, ImageDraw, ImageFont
    e = vacio('libreta'); L = lambda x0, x1, y0, y1, z0, z1, c, b=.035: malla([(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], 'hoja', [color(c)], b, suave=False, padre=e); L(-.36, .36, -.1, .95, -.05, .0, ROJO_M); L(-.32, .32, -.06, .88, 0, .05, (252, 244, 222)); im = Image.new('RGB', (480, 700), (252, 244, 222)); d = ImageDraw.Draw(im); f = lambda z: ImageFont.truetype(FUENTE, z); d.text((240, 74), 'PEDIDO', font=f(84), fill=ROJO_M, anchor='mm'); [d.line((40, y, 440, y), fill=(150, 176, 180), width=6) for y in range(150, 690, 92)];
    q = [(-.32, -.06, .055), (.32, -.06, .055), (.32, .88, .055), (-.32, .88, .055)]; o = malla(q, [(0, 1, 2, 3)], 'renglones', [lee_textura('libreta', np.array(im))], 0, suave=False, padre=e); u = o.data.uv_layers.new(); [setattr(u.data[l.index], 'uv', ((0, 0), (1, 0), (1, 1), (0, 1))[l.vertex_index]) for l in o.data.loops]
    for i in range(6): x = -.26 + i * .104; q, t = V.tubo([(x, .95 + .07 * math.sin(a), .0 + .08 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 14)], .014, 6); malla(q, t, 'aro', [color(PLATA)], .012, padre=e)
    return e
def lapiz(): e = vacio('lapiz'); cil((0, -.42, 0), (0, .34, 0), .05, .05, 'cuerpo', (240, 176, 40), e, 8, .024); cil((0, .34, 0), (0, .50, 0), .05, .012, 'punta', (240, 214, 170), e, 8, .022); cil((0, .46, 0), (0, .52, 0), .018, .004, 'mina', INK, e, 8, 0); cil((0, -.50, 0), (0, -.42, 0), .053, .053, 'goma', (236, 130, 128), e, 8, .024); return e
def puntero(): e = vacio('puntero'); cil((0, -.55, 0), (0, 1.62, 0), .042, .026, 'vara', (176, 112, 60), e, 12, .026); o = bola(ROJO_M, .065, e); o.location = Bl((0, 1.66, 0)); cil((0, -.62, 0), (0, -.28, 0), .062, .058, 'mango', TEAL, e, 12, .026); return e
ROJO_M = (206, 62, 46)
def monio(padre):   # corbata moño, abajo de la sonrisa
    e = vacio('monio', padre); U = lambda x, y, z: v3((x - V.OX) / 100, (V.OY - y) / 100, z / 100); cx, cy, cz = MON
    for g in (-1, 1):
        def ala(P): x = P[..., 0] * g; h = 5 + .40 * np.clip(x, 0, 60); return np.maximum(np.maximum(np.sqrt((P[..., 1] / h) ** 2 + (P[..., 2] / 7.) ** 2) * 6.5 - 6.5, x - 33 + .010 * P[..., 1] ** 2), -x)
        q, t = sdf(ala, (-40, -26, -12), (40, 26, 12), 1.5); malla(q / 100 + U(cx, cy, cz), t, 'ala', [color(ROJO_M, (.74, .62, .66))], .036, padre=e)
        for y in (-5, 5): q, t = V.tubo([U(cx + g * (8 + 15 * u), cy + y * (.4 + .9 * u), cz + 7.6 - 1.4 * u) for u in (0, .5, 1)], .011, 6); malla(q, t, 'pliegue', [color(INK)], 0, padre=e)
    q, t = sdf(lambda P: np.linalg.norm(P / (8, 9.5, 9), axis=-1) * 8 - 8, (-12, -13, -13), (12, 13, 13), 1.2); malla(q / 100 + U(cx, cy, cz + 2), t, 'nudo', [color((232, 92, 66), (.74, .62, .66))], .034, padre=e); return e
MON = (262, 307, 80)
class Repasador:   # paño blanco con guardas, colgado del antebrazo
    n, m = 22, 10
    def __init__(s, padre):
        from PIL import Image, ImageDraw
        im = Image.new('RGB', (400, 800), (252, 246, 230)); d = ImageDraw.Draw(im); [d.rectangle((0, y, 400, y + h), fill=c) for y0 in (0, 1) for y, h, c in ((40 if y0 else 730, 22, ROJO_M), (74 if y0 else 706, 8, ROJO_M))]; s.o = malla(np.random.rand((s.n + 1) * (s.m + 1), 3), [(i * (s.m + 1) + j, i * (s.m + 1) + j + 1, (i + 1) * (s.m + 1) + j + 1, (i + 1) * (s.m + 1) + j) for i in range(s.n) for j in range(s.m)], 'repasador', [lee_textura('repasador', np.array(im))], .034, padre=padre); g = s.o.modifiers.new('g', 'SOLIDIFY'); g.thickness = .05; g.offset = 0; s.o.modifiers.move(1, 0); u = s.o.data.uv_layers.new(); [setattr(u.data[l.index], 'uv', ((l.vertex_index % (s.m + 1)) / s.m, (l.vertex_index // (s.m + 1)) / s.n)) for l in s.o.data.loops]
    def pon(s, a, b, t):   # a, b: codo y muñeca
        ej = nz(b - a); c = a + (b - a) * .58; eh = nz(ej * (1, .30, 1)); la = nz(np.cross(ej, v3(0, 1, 0))); la = la if la[2] > 0 else -la; P = []; r = .165
        for i in range(s.n + 1):
            u = i / s.n * 2 - 1; L = max(0, abs(u) * 1.15 - .22); g = 1 if u > 0 else -1; th = min(1, abs(u) * 1.15 / .22) * math.pi / 2; k = min(1, L * 2.2)
            for j in range(s.m + 1): w = j / s.m - .5; P.append(c + (ej * (1 - k) + eh * k) * w * (.56 + .16 * L) + la * g * (r * math.sin(th) + .05 * k * math.sin(w * 9 + g) * (g > 0) + .03 * L) + v3(.03 * L * math.sin(2.6 * t), r * math.cos(th) - L * (.92 if g > 0 else .74), 0))
        X = np.array(P); s.o.data.vertices.foreach_set('co', np.c_[X[:, 0], -X[:, 2], X[:, 1]].ravel()); s.o.data.update()
# ---------- cara viva: una capa que se pinta en cada cuadro ----------
CX0, CY0, CS, CE = 162, 76, 232, 4   # recuadro de la cara en el dibujo y resolución
CEJAS = ([(206.5, 114.5), (213, 104.5), (222, 97.5), (232, 95.2), (238.5, 100)], [(296.5, 100), (303, 95.2), (312, 97.5), (320.5, 104), (327, 112.5)])
def capa_cara(e):
    n = CS * CE; a = np.zeros((n, n, 4), np.float32); a[..., :3] = AMA; X = lambda P: np.int32(np.round((np.array(P, float) - (CX0, CY0)) * CE * 16)); an = np.linspace(0, 2 * math.pi, 60, endpoint=False)
    def pon(m, c): k = m[..., None] / 255.; a[..., :3] = a[..., :3] * (1 - k) + np.array(c, np.float32) * k; a[..., 3:] = np.maximum(a[..., 3:], m[..., None])
    def relleno(P, c, d=None): m = np.zeros((n, n), np.uint8); cv2.fillPoly(m, [X(P)], 255, cv2.LINE_AA, 4); m = m if d is None else np.minimum(m, d); pon(m, c); return m
    def raya(P, g, d=None): m = np.zeros((n, n), np.uint8); cv2.polylines(m, [X(P)], False, 255, int(round(g * CE)), cv2.LINE_AA, 4); pon(m if d is None else np.minimum(m, d), INK)
    fel = e['feliz']
    for i, (x, y, rx, ry) in enumerate(OJOS):
        s = 1 if i else -1; ab = e['par'][i]; el = np.c_[x + rx * np.cos(an) + s * .035 * ry * np.sin(an), y + ry * np.sin(an)]
        if fel > .5: relleno(np.c_[x + (rx + 8.5) * np.cos(an) + s * .035 * ry * np.sin(an), y + (ry + 8.5) * np.sin(an)], AMA); u = np.linspace(-1, 1, 30); raya(np.c_[x + 25 * u, y + 10 - 26 * (1 - u ** 2)], 6.5); continue
        aro = lambda k: np.c_[x + (rx + k) * np.cos(an) + s * .035 * ry * np.sin(an), y + (ry + k) * np.sin(an)]
        if ab < .06: relleno(aro(7.5), AMA); u = np.linspace(-1, 1, 30); raya(np.c_[x + 28 * u, y + 8 + 15 * (1 - u ** 2)], 6.); continue   # ojo cerrado: una sola pestaña curva
        relleno(aro(5.2), INK); d = relleno(aro(.6), (255, 232, 186)); px, py = x - s * 11 + e['mira'][0] * 13, y + 8 - e['mira'][1] * 17; k = e['pupila']; pu = [(px + 13 * k * math.cos(b), py + 26 * k * math.sin(b)) for b in an]; relleno(pu, (62, 40, 28), d); relleno([(px + s * 16 * k, py - 9 * k), (px + s * 1.5 * k, py), (px + s * 16 * k, py + 9 * k)], (255, 232, 186), d)   # pupila con su porción de torta, como el original
        if ab < .98:   # párpado
            u = np.linspace(-1.25, 1.25, 40); yl = y - ry - 4 + (2 * ry - 3) * (1 - ab) + (12 - 20 * (1 - ab)) * (u ** 2 - 1) * -1 * -1; L = np.c_[x + rx * u, yl]; relleno(np.r_[L, [(x + 40, y - 70), (x - 40, y - 70)]], (250, 176, 14), d); raya(L, 4.5, d)
        if e['par_ab'][i] > .02: u = np.linspace(-1.25, 1.25, 40); L = np.c_[x + rx * u, y + ry - 26 * e['par_ab'][i] + 9 * u ** 2 - 5]; relleno(np.r_[L, [(x + 40, y + 70), (x - 40, y + 70)]], (250, 176, 14), d); raya(L, 4., d)
    from scipy.interpolate import CubicSpline as CSp
    for i, P in enumerate(CEJAS):   # cejas con su trazo gordito
        s = 1 if i else -1; P = np.array(P); c = P.mean(0); g = math.radians(e['ceja_g'][i] * s); M = np.array([[math.cos(g), -math.sin(g)], [math.sin(g), math.cos(g)]]); Q = CSp(range(5), (P - c) @ M.T + c + (0, -8 * e['ceja'][i]))(np.linspace(0, 4, 30)); T = np.gradient(Q, axis=0); T = np.c_[-T[:, 1], T[:, 0]] / np.linalg.norm(T, axis=1)[:, None]; w = np.linspace(.8, 3.9, 30) ** .9; w = w if i == 0 else w[::-1]; relleno(np.r_[Q + T * w[:, None], (Q - T * w[:, None])[::-1]], INK); z = -1 if i == 0 else 0; relleno(np.c_[Q[z][0] + 3.9 * np.cos(an), Q[z][1] + 3.9 * np.sin(an)], INK)
    Bo.dibuja(b := a.astype(float), CE, 266 - CX0, 229 - CY0, e['boca']); return b
def base_cara():   # la piel sin boca, ojos ni cejas (eso va en la capa viva)
    a = V.A[..., :3].astype(np.float32).copy(); g = GF(np.random.default_rng(3).normal(0, 3, a.shape[:2] + (1,)), (1.6, 1.6, 0)) * 2.4; m = np.zeros(a.shape[:2], np.float32); p = lambda x, y: (int((x + V.P0) * V.K), int((y + V.P0) * V.K)); cv2.ellipse(m, p(268, 250), (int(60 * V.K), int(41 * V.K)), 0, 0, 360, 1., -1); cv2.fillPoly(m, [np.int32([p(*q) for q in ((203, 122), (203, 108), (222, 92), (243, 92), (243, 104), (222, 110))]), np.int32([p(*q) for q in ((293, 104), (293, 92), (315, 92), (331, 106), (331, 118), (318, 110))])], 1.); k = GF(m, 3)[..., None]; return a * (1 - k) + (AMA + g) * k
PUESTO = dict(anteojos=anteojos, monio=monio)   # van con el cuerpo
BASE = dict(giro=0., x=0., y=0., z=0., aplaste=0., inclina=0., ladea=0., gira_t=0., mi=v3(-1.50, 2.24, .10), md=v3(1.72, 2.24, .10), ai=(-1., .26, 0), ad=(1., .26, 0), ni=(0, .1, 1.), nd=(0, .1, 1.), gi='palma', gd='palma', pi=(-.2, -1, .2), pd=(.2, -1, .2), sigue_i=0., sigue_d=0., casco=v3(0, 0, 0), casco_g=(0., 0.), pie_i=(-.43, 0., 0.), pie_d=(.58, 0., 0.), abre=66., pt_i=0., pt_d=0., par=(1., 1.), par_ab=(0., 0.), mira=(0., 0.), pupila=1., ceja=(0., 0.), ceja_g=(0., 0.), boca=Bo.REPOSO, feliz=0., mic=None, paraguas=None, anteojos=None, bandeja=None, campana=None, jabon=None, libreta=None, lapiz=None, puntero=None, monio=None, repasador=None)
SI, SD, HI, HD, CENTRO = v3(-.82, 2.45, -.06), v3(1.04, 2.45, -.06), v3(-.24, 1.60, .0), v3(.44, 1.60, .0), v3(.10, 1.50, 0)
def lleva(g): g = (g + 180) % 360 - 180; a = abs(g); return math.copysign(np.interp(a, (0, 78, 102, 180), (0, 12, 168, 180)), g) - g
class Pepa:
    def __init__(s, calidad=.9):
        s.r = vacio('pepa'); s.t = vacio('torso', s.r); h, P, tr = relieve(); hb, Pb, tb = lomo(); s.cuerpo(h, P, tr, hb, Pb, tb); V.TMP and None; s.ca = casco(s.t); s.ca0 = np.array(s.ca.location); s.ca.location = s.ca0; s.manos = {(n, l): mano(n, l, calidad) for n in MANOS for l in (1, -1)}; [setattr(o, 'parent', s.r) for o in s.manos.values()]
        s.br = {k: Manguera('brazo' + k, .112) for k in 'id'}; s.pi = {k: Manguera('pierna' + k, .122) for k in 'id'}; [setattr(m.o, 'parent', s.r) for d in (s.br, s.pi) for m in d.values()]; s.bo = {'i': bota('bota_i', -1, s.r), 'd': bota('bota_d', 1, s.r)}; s.acc = {}
    def cuerpo(s, h, P, tr, hb, Pb, tb):
        V.A[..., :3] = base_cara().clip(0, 255); cu = V.poli(V.BORDE); ca = V.poli(V.CASCO) & V.al; oro = cu & ~V.al; brazo = V.poli([(138, 221), (170, 224), (188, 245), (168, 250), (160, 266), (140, 250)]); d = DT(cu) / V.K; quita = brazo | (V.poli([(296, 62), (356, 40), (360, 100), (296, 100)]) & (V.A[..., :3].astype(int).sum(-1) < 330)) | (DT(~ca) / V.K < 6) | oro | (d < 7.5); f = V.rellena(V.A[..., :3].astype(np.float32), quita | ~cu, cu & ~quita)
        E_ = [q for q in V.ESQ if not (205 < q[0] < 335 and 118 < q[1] < 275) and q[:2] not in ((190, 183), (152, 163), (298, 96), (276, 72), (364, 195))]; P2 = np.array([(x, y, 0) for x, y in V.BORDE] + [(x, y, h[int((y + V.P0) * V.K), int((x + V.P0) * V.K)]) for x, y, _ in E_] + [(270, 180, 105)], float); fa, em = facetas(P2, Delaunay(P2[:, :2])); fb, _ = facetas(P2, Delaunay(P2[:, :2]), 0.); o_ = np.clip((d - 5) / 9, 0, 1)[..., None]; fa = fa * o_ + fb * (1 - o_); lim = np.ones(em.shape + (1,), np.float32); lim *= (1 - GF((((V.X - FC[0]) / 84) ** 2 + ((V.Y - FC[1]) / 100) ** 2 < 1).astype(np.float32), 6))[..., None]; lado = f * (1 - lim) + fa * lim; at, _ = facetas(Pb, tb); g = GF(np.random.default_rng(3).normal(0, 3, (V.HH, V.WW, 1)), (1.2, 1.2, 0)) * 3
        kc = GF((ca | (DT(~ca) / V.K < 7)).astype(np.float32), 2.5)[..., None]; f = f * (1 - kc) + fa * kc
        for n, t in (('fr', f), ('la', lado + g), ('at', at + g)): cv2.imwrite(V.TMP + n + '.png', t.clip(0, 255).astype(np.uint8)[..., ::-1])
        st = 3; s_ = (DT(cu) - DT(~cu)) / V.K - 3.; ys, xs = np.where(cu); y0, y1, x0, x1 = ys.min() - 26, ys.max() + 26, xs.min() - 26, xs.max() + 26; c = lambda a: a[y0:y1:st, x0:x1:st]; hf, hk = c(GF(h, 1.6)), c(GF(hb, 2.)); z = np.arange(-hb.max() - 20, h.max() + 20, 1.5); F = np.minimum(np.minimum(c(s_)[..., None] * 1., (hf[..., None] + 11 - z) * .7), (z + hk[..., None] + 11) * .7); v, t, _, _ = marching_cubes(GF(F, 1.5), 0., step_size=2); q = np.c_[(v[:, 1] * st + x0) / V.K - V.P0, (v[:, 0] * st + y0) / V.K - V.P0, z[0] + v[:, 2] * 1.5]
        s.mc = V.material('piel', V.TMP + 'fr.png', som=(.74, .62, .54)); r_ = next(n for n in s.mc.node_tree.nodes if n.type == 'VALTORGB').color_ramp.elements; r_[0].position, r_[1].position = 0., .012; mb = V.material('lomo', V.TMP + 'at.png', som=(.66, .55, .50)); U = np.c_[(q[:, 0] - V.OX) / 100, (V.OY - q[:, 1]) / 100, q[:, 2] / 100]; v2, t2, _, _ = marching_cubes(GF(F, 1.5), -4.4, step_size=2); q2 = np.c_[(v2[:, 1] * st + x0) / V.K - V.P0, (v2[:, 0] * st + y0) / V.K - V.P0, z[0] + v2[:, 2] * 1.5]; interior(np.c_[(q2[:, 0] - V.OX) / 100, (V.OY - q2[:, 1]) / 100, q2[:, 2] / 100], t2, 'cuerpo', s.t); o = malla(U, t, 'cuerpo', [s.mc, mb], 0, padre=s.t); me = o.data; me.uv_layers.new(name='u'); L = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', L); w = q[L]; me.uv_layers['u'].data.foreach_set('uv', np.c_[(w[:, 0] + V.P0) * V.K / V.WW, 1 - (w[:, 1] + V.P0) * V.K / V.HH].ravel())
        zc = np.empty(len(me.polygons) * 3); me.polygons.foreach_get('center', zc); me.polygons.foreach_set('material_index', (zc[1::3] > .0).astype(int).tolist()); u2 = me.uv_layers.new(name='cara'); u2.data.foreach_set('uv', np.c_[(w[:, 0] - CX0) / CS, 1 - (w[:, 1] - CY0) / CS].ravel()); me.uv_layers.active = me.uv_layers['u']; me.uv_layers['u'].active_render = True
        # nodos: frente original <-> frente con facetas limpias (según el giro), y arriba la cara viva
        N, K = s.mc.node_tree.nodes, s.mc.node_tree.links; tx = next(n for n in N if n.type == 'TEX_IMAGE'); mu = next(n for n in N if n.type == 'MIX'); la = N.new('ShaderNodeTexImage'); la.image = bpy.data.images.load(V.TMP + 'la.png'); la.extension = 'EXTEND'; s.mx = N.new('ShaderNodeMix'); s.mx.data_type = 'RGBA'; K.new(tx.outputs[0], s.mx.inputs[6]); K.new(la.outputs[0], s.mx.inputs[7]); K.new(s.mx.outputs[2], mu.inputs[6])
        em_ = next(n for n in N if n.type == 'EMISSION'); s.im = bpy.data.images.new('cara', CS * CE, CS * CE, alpha=True); s.im.alpha_mode = 'CHANNEL_PACKED'; uvn = N.new('ShaderNodeUVMap'); uvn.uv_map = 'cara'; ci = N.new('ShaderNodeTexImage'); ci.image = s.im; s.ci = ci; ci.extension = 'CLIP'; K.new(uvn.outputs[0], ci.inputs[0]); ce = N.new('ShaderNodeMix'); ce.data_type = 'RGBA'; K.new(ci.outputs[1], ce.inputs[0]); K.new(mu.outputs[2], ce.inputs[6]); K.new(ci.outputs[0], ce.inputs[7]); K.new(ce.outputs[2], em_.inputs[0]); dp = next(n for n in N if n.type == 'VECT_MATH'); rp = next(n for n in N if n.type == 'VALTORGB'); su = N.new('ShaderNodeMath'); su.operation = 'ADD'; su.inputs[1].default_value = .12; K.new(dp.outputs['Value'], su.inputs[0]); K.new(su.outputs[0], rp.inputs[0])
    def usa(s, n):
        if n not in s.acc: s.acc[n] = dict(mic=microfono, paraguas=paraguas, bandeja=bandeja, campana=campana, jabon=jabon, libreta=libreta, lapiz=lapiz, puntero=puntero)[n]() if n not in PUESTO else PUESTO[n](s.t); s.acc[n].parent = s.t if n in PUESTO else s.r
        return s.acc[n]
    def pose(s, e):
        e = {**BASE, **e}; g = e['giro']; a = e['aplaste']; s.r.matrix_basis = Matrix.Translation(Bl((e['x'], e['y'], e['z']))) @ Matrix.Rotation(math.radians(g), 4, 'Z') @ Matrix.Diagonal((1 - a * .55, 1 - a * .55, 1 + a, 1)); T = rot('y', e['gira_t']) @ rot('z', e['ladea']) @ rot('x', e['inclina']); tp = lambda p: T @ (np.array(p) - CENTRO) + CENTRO + v3(0, e.get('baja', 0.), 0); s.t.matrix_basis = matriz(T, tp(v3(0, 0, 0)))
        cg = math.cos(math.radians(g)); s.ca.location = s.ca0 + np.array(Bl(e['casco'])); s.ca.rotation_euler = (math.radians(-14 + e['casco_g'][0]), math.radians(-20 * max(0., cg) - 3 * (1 - max(0., cg)) + e['casco_g'][1]), 0); s.mx.inputs[0].default_value = sm(24, 46, abs((g + e['gira_t'] + 180) % 360 - 180)); w = lleva(g)
        for o in s.manos.values(): o.hide_render = True; o.children[0].hide_render = True
        for k, S0, l in (('i', SI, -1), ('d', SD, 1)):   # brazo: hombro -> codo -> muñeca
            sg = e['sigue_' + k]; Rg = rot('y', w * (1 - sg)); S = tp(S0); c0 = v3(.10, 0, 0); M = Rg @ (np.array(e['m' + k]) - c0) + c0; di = nz(Rg @ np.array(e['a' + k], float)); no = Rg @ np.array(e['n' + k], float); no = nz(no - di * (no @ di)); X = np.cross(di, no); B = np.stack([X, di, no], 1); o = s.manos[e['g' + k], l]; o.hide_render = o.children[0].hide_render = False; o.matrix_basis = matriz(B, M); Q = codo(S, M, Rg @ np.array(e['p' + k], float), 1.06 + .16 * max(0, np.linalg.norm(M - S) - 1), .46); s.br[k].pon(S, Q, M + di * .02); s.codos = getattr(s, 'codos', {}); s.codos[k] = (Q, M); s.B = getattr(s, 'B', {}); s.B[k] = (B, M)
        for k, H0, l in (('i', HI, -1), ('d', HD, 1)):   # pierna: cadera -> rodilla -> tobillo; el pie gira con la pose
            p = np.array(e['pie_' + k], float); c = abs(cg); y = l * (e['abre'] * (.92 * c + .08) if e['abre'] > 20 else e['abre']); pt = e['pt_' + k]; F = rot('y', y) @ rot('x', -pt); al = .84 * max(0, math.sin(math.radians(-pt))) + .30 * max(0, math.sin(math.radians(pt))); q = p + (0, al, 0); s.bo[k].matrix_basis = matriz(F, q, .93); tob = q + F @ v3(0, .70, -.03); H = tp(H0) if e.get('cadera', 1) else H0; s.pi[k].pon(H, codo(H, tob, rot('y', y * .5) @ v3(0, 0, 1.), max(.95, np.linalg.norm(tob - H) * 1.004), .42), tob, .46)
        if e['repasador'] or hasattr(s, 'rep'):   # colgado del antebrazo
            s.rep = getattr(s, 'rep', None) or Repasador(s.r); s.rep.o.hide_render = not e['repasador']; e['repasador'] and s.rep.pon(*s.codos[e['repasador']], e.get('t', 0.))
        for n in ('mic', 'paraguas', 'anteojos', 'bandeja', 'campana', 'jabon', 'libreta', 'lapiz', 'puntero', 'monio'):
            q = e[n]
            if q is None and n not in s.acc: continue
            o = s.usa(n); [setattr(x, 'hide_render', q is None) for x in o.children_recursive]
            if q is None or n == 'monio': continue
            if n == 'anteojos': o.matrix_basis = o.matrix_basis if q is None else matriz(np.eye(3), v3(0, q if isinstance(q, float) else 0, 0)); continue
            if q[0] in ('abs', 'cabeza'):   # suelto en el aire, o apoyado sobre el casco
                ej = nz(np.array(q[1], float)); fr = nz(np.array(q[2], float)); fr = nz(fr - ej * (fr @ ej)); Mb = np.stack([np.cross(ej, fr), ej, fr], 1); o.matrix_basis = matriz(*((T @ Mb, tp(q[3])) if q[0] == 'cabeza' else (Mb, np.array(q[3], float))), q[4] if len(q) > 4 else 1.); continue
            B, M = s.B[q[0]]; c = M + B @ (v3(0, .50, .17) if n in ('bandeja', 'campana', 'jabon') and e['g' + q[0]] == 'palma' else v3((-1 if q[0] == 'd' else 1) * -.03, .40, .165)) + (np.array(q[5], float) if len(q) > 5 else 0); ej = nz(np.array(q[1], float)); fr = nz(np.array(q[2] if len(q) > 2 else (0, 0, 1.), float)); fr = nz(fr - ej * (fr @ ej)); o.matrix_basis = matriz(np.stack([np.cross(ej, fr), ej, fr], 1), c + ej * (q[3] if len(q) > 3 else 0), q[4] if len(q) > 4 else 1.)
            if n == 'paraguas': k = e.get('abre_par', 1.); te = next(x for x in o.children if x.name.startswith('tela')); te.scale = (k, k, 1 + .25 * (1 - min(1, k))); [setattr(x, 'hide_render', False) for x in te.children]
        c = capa_cara(e)[::-1]; c = np.clip(c / 255., 0, 1).astype(np.float32); s.vu = getattr(s, 'vu', 0) + 1; im = bpy.data.images.new(f'cara{s.vu}', CS * CE, CS * CE, alpha=True); im.alpha_mode = 'CHANNEL_PACKED'; im.pixels.foreach_set(c.ravel()); im.update(); v = s.ci.image; s.ci.image = im; bpy.data.images.remove(v); return e   # imagen nueva en cada cuadro: con datos persistentes, si no, la cara sale un cuadro tarde
if __name__ == '__main__':
    print('ok')
