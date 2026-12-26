"""Pepa en 3D (Blender como módulo de Python: bpy). Modelo, huesos y gestos. El fondo sigue siendo 2D retro.
Entorno: uv venv --python 3.13 b3 && uv pip install --python b3/bin/python bpy scikit-image opencv-python-headless pillow scipy
Coordenadas propias: x = derecha de la pantalla, y = arriba, z = hacia la cámara. 1 unidad = 100 px del dibujo original.
Las manos se orientan con dos flechas (dedos y palma): el pulgar sale solo del lado correcto, así nunca quedan cambiadas."""
import math, sys
import numpy as np, bpy
from scipy.spatial import Delaunay
from skimage.measure import marching_cubes
V = lambda *a: np.array(a, float); nz = lambda v: v / (np.linalg.norm(v) + 1e-9)
CV = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.]])   # a ejes de Blender
lin = lambda c: tuple(((v / 255 + .055) / 1.055) ** 2.4 if v > 10 else v / 255 / 12.92 for v in c)
INK, CREMA, TEAL, ORO = (50, 32, 18), (255, 232, 190), (28, 150, 144), (255, 186, 14)
def Tr(v): M = np.eye(4); M[:3, 3] = v; return M
def Es(x, y=None, z=None): return np.diag([x, x if y is None else y, x if z is None else z, 1.])
def Rot(eje, g):
    a = math.radians(g); c, s = math.cos(a), math.sin(a); M = np.eye(4); i, j = {'x': (1, 2), 'y': (2, 0), 'z': (0, 1)}[eje]; M[i, i] = M[j, j] = c; M[i, j] = -s; M[j, i] = s; return M
ap = lambda M, p: (M @ np.append(p, 1.))[:3]; di = lambda M, p: M[:3, :3] @ p

# ---------- materiales
MAT = {}
def mat(n, col=None, rug=.5, metal=0., sss=0., tinta=False, attr=False, coat=0.):
    if n in MAT: return MAT[n]
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial')
    if tinta:
        e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*lin(col), 1); g = t.nodes.new('ShaderNodeNewGeometry'); tr = t.nodes.new('ShaderNodeBsdfTransparent'); mx = t.nodes.new('ShaderNodeMixShader'); t.links.new(g.outputs['Backfacing'], mx.inputs[0]); t.links.new(e.outputs[0], mx.inputs[1]); t.links.new(tr.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], o.inputs[0])
    else:
        b = t.nodes.new('ShaderNodeBsdfPrincipled'); I = b.inputs; I['Roughness'].default_value = rug; I['Metallic'].default_value = metal; I['Coat Weight'].default_value = coat; I['Coat Roughness'].default_value = .15
        if sss: I['Subsurface Weight'].default_value = sss; I['Subsurface Radius'].default_value = (.12, .06, .03)
        if attr: a = t.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; t.links.new(a.outputs[0], I['Base Color'])
        else: I['Base Color'].default_value = (*lin(col), 1)
        t.links.new(b.outputs[0], o.inputs[0])
    MAT[n] = m; return m
OBJ = {}
def malla(n, v, f, m, suave=True, borde=.035, col=None):
    """Crea (o reemplaza) una malla y su contorno de tinta."""
    v = np.asarray(v, float); me = bpy.data.meshes.new(n); me.from_pydata(v.tolist(), [], [list(map(int, q)) for q in f]); me.validate(); me.update()
    if suave: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    me.materials.append(m)
    if col is not None:
        a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); a.data.foreach_set('color', np.repeat(np.c_[col, np.ones(len(col))], [len(q) for q in f], 0).ravel())
    def pon(k, me, tinta=False):
        if k in OBJ: old = OBJ[k].data; OBJ[k].data = me; bpy.data.meshes.remove(old); return
        o = bpy.data.objects.new(k, me); bpy.context.scene.collection.objects.link(o); OBJ[k] = o
        if tinta: o.visible_shadow = o.visible_diffuse = o.visible_glossy = o.visible_transmission = False
    pon(n, me)
    if borde:
        no = np.zeros((len(v), 3)); me.vertices.foreach_get('normal', q := np.zeros(len(v) * 3)); no = q.reshape(-1, 3); b = bpy.data.meshes.new(n + '_t'); b.from_pydata((v + no * borde).tolist(), [], [list(map(int, q[::-1])) for q in f]); b.update(); b.polygons.foreach_set('use_smooth', [True] * len(b.polygons)); b.materials.append(mat('tinta', INK, tinta=True)); pon(n + '_t', b, True)
def pone(n, M):
    from mathutils import Matrix
    for k in (n, n + '_t'):
        if k in OBJ: OBJ[k].matrix_world = Matrix((CV @ M).tolist())
def ver(n, si):
    for k in (n, n + '_t'):
        if k in OBJ: OBJ[k].hide_render = not si

# ---------- formas suaves (campos de distancia fundidos)
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def capsula(P, a, b, r0, r1=None):
    a, b = V(*a), V(*b); r1 = r0 if r1 is None else r1; d = b - a; t = np.clip(((P - a) @ d) / (d @ d), 0, 1); return np.linalg.norm(P - a - t[..., None] * d, axis=-1) - (r0 + (r1 - r0) * t)
def elip(P, c, r): q = (P - V(*c)) / V(*r); n = np.linalg.norm(q, axis=-1); return (n - 1) * min(r)
def toro(P, c, R, r, ry=1.): q = P - V(*c); return np.hypot(np.hypot(q[..., 0], q[..., 2]) - R, q[..., 1] / ry) - r
def caja(P, c, h, r): q = np.abs(P - V(*c)) - V(*h) + r; return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r
def hacer(f, lo, hi, paso=.022):
    ax = [np.arange(l, h, paso) for l, h in zip(lo, hi)]; P = np.stack(np.meshgrid(*ax, indexing='ij'), -1); v, t, _, _ = marching_cubes(f(P), 0, spacing=(paso,) * 3); v += V(*lo); a, b, c = v[t[0]]; return v, (t[:, ::-1] if volumen(v, t) < 0 else t)
def volumen(v, t): a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]; return np.einsum('ij,ij->i', a, np.cross(b, c)).sum()

# mano IZQUIERDA del personaje (la que se ve a la derecha): muñeca en el origen, dedos a +y, palma a +z, pulgar a -x. La derecha es su espejo.
def mano(pose):
    def f(P):
        d = elip(P, (0, .34, 0), (.30, .30, .19)); d = smin(d, capsula(P, (0, .02, 0), (0, .2, 0), .16), .08); bases = [(-.17, .52, .0), (.02, .57, .0), (.20, .50, .0)]
        if pose == 'abierta': pt = [(-.30, .92, .03), (.03, 1.02, .03), (.37, .88, .03)]; md = None; pul = [(-.20, .28, .06), (-.47, .50, .12)]
        elif pose == 'suelta': pt = [(-.17, .78, .16), (.02, .84, .17), (.19, .76, .16)]; md = 1; pul = [(-.20, .30, .08), (-.27, .60, .20)]
        elif pose == 'palma': pt = [(-.22, .93, .07), (.0, 1.00, .10), (.21, .92, .07)]; md = None; pul = [(-.20, .26, .06), (-.44, .48, .20)]
        else: pt = [None] * 3; pul = None
        for i, (b, e) in enumerate(zip(bases, pt)):
            if e is not None: d = smin(d, capsula(P, b, e, .125, .118), .035 if pose == 'abierta' else .028)
        doblados = {'indice': (1, 2), 'pulgar': (0, 1, 2), 'punio': (0, 1, 2)}.get(pose, ())
        for i in doblados:
            b = V(*bases[i]) * V(1, .93, 1); k = b + V(0, .10, .05); q = b + V(0, .02, .25); w = b + V(0, -.16, .22); d = smin(d, np.minimum(capsula(P, b, k, .125), np.minimum(capsula(P, k, q, .122), capsula(P, q, w, .115))), .022)
        if doblados: d = smin(d, elip(P, (.02, .42, .15), (.27, .20, .16)), .05)
        if pose == 'indice': d = smin(d, capsula(P, bases[0], (-.18, 1.05, .02), .128, .118), .03); pul = [(-.18, .26, .12), (.02, .36, .36)]
        if pose == 'pulgar': pul = [(-.18, .30, .05), (-.62, .40, .06)]
        if pose == 'punio': pul = [(-.18, .26, .12), (.06, .36, .36)]
        return smin(d, capsula(P, *pul, .135, .12), .05)
    return hacer(f, (-.85, -.2, -.35), (.65, 1.25, .62), .024)
def punio_manga(): return hacer(lambda P: toro(P, (0, 0, 0), .165, .085, 1.15), (-.35, -.2, -.35), (.35, .2, .35), .02)
def pinzas():   # las tres costuras del dorso, bien de dibujito
    L = []
    for x in (-.13, .02, .17): p = np.array([(x * .8, .24 + .07 * k, -.19 + .012 * (k - 1.5) ** 2 + abs(x) * .12) for k in range(4)]); L.append(tubo(p, .018, 6))
    return unir(L)
def tubo(p, r, n=14, tapas=True):
    p = np.asarray(p, float); r = np.broadcast_to(r, len(p)); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9; u = np.cross(t[0], V(0, 0, 1)); u = u if np.linalg.norm(u) > .05 else np.cross(t[0], V(1, 0, 0)); v = []
    for i in range(len(p)): u = nz(u - t[i] * (u @ t[i])); w = np.cross(t[i], u); a = np.linspace(0, 2 * np.pi, n, endpoint=False)[:, None]; v.append(p[i] + r[i] * (np.cos(a) * u + np.sin(a) * w))
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(p) - 1) for j in range(n)]
    if tapas: f += [tuple(range(n))[::-1], tuple((len(p) - 1) * n + j for j in range(n))]
    return np.concatenate(v), f
def unir(L):
    v, f, k = [], [], 0
    for a, b in L: v.append(a); f += [tuple(np.array(q) + k) for q in b]; k += len(a)
    return np.concatenate(v), f

# ---------- cuerpo: la silueta del dibujo, inflada y con facetas
SIL = [(70, 108), (105, 118), (140, 95), (180, 84), (235, 80), (262, 98), (292, 84), (330, 72), (353, 92), (353, 140), (365, 185), (356, 212), (335, 243), (330, 264), (340, 290), (300, 335), (262, 389), (225, 374), (195, 362), (138, 373), (114, 350), (89, 318), (94, 270), (97, 256), (62, 244), (47, 220), (16, 170)]
CX, CY, DF = 205., 3.05, 1.12; px = lambda x, y: V((x - CX) / 100, (540 - y) / 100)
_s = np.array([px(*p) - V(0, CY) for p in SIL]); _a = np.arctan2(_s[:, 1], _s[:, 0]); _o = np.argsort(_a); ANG, RAD = _a[_o], np.linalg.norm(_s, axis=1)[_o]; RM = 1.62
rad = lambda a: np.interp(a, np.r_[ANG - 2 * np.pi, ANG, ANG + 2 * np.pi], np.tile(RAD, 3))
def zr(r): return DF * np.clip(1 - np.clip(r, 0, 1) ** 2.7, 0, 1) ** .62
def cara_z(x, y): return zr(np.hypot(x, np.asarray(y) - CY) / RM)
def cuerpo():
    R = np.random.default_rng(11); pts = [(1., a, 0) for a in ANG]
    for r, n, j in ((.82, 12, 1), (.66, 14, 1), (.54, 22, 0), (.38, 16, 0), (.2, 9, 0)): pts += [(r + j * R.uniform(-.045, .045), 2 * np.pi * (i + (R.uniform(-.25, .25) if j else 0)) / n - np.pi + .1, j) for i in range(n)]
    pts.append((0, 0, 0)); p = np.array(pts); q = np.c_[p[:, 0] * np.cos(p[:, 1]), p[:, 0] * np.sin(p[:, 1])]; T = Delaunay(q).simplices; n = len(p); nb = len(ANG)
    def pos(sg):
        k = np.clip((p[:, 0] - .5) / .42, 0, 1); k = k * k * (3 - 2 * k); rr = p[:, 0] * (RM * (1 - k) + rad(p[:, 1]) * k); z = zr(p[:, 0]) * (1 if sg > 0 else .85); z = z + (p[:, 2] * R.uniform(-.13, .10, n)) + (0 if sg > 0 else (p[:, 0] < .6) * R.uniform(-.1, .1, n)); return np.c_[rr * np.cos(p[:, 1]), CY + rr * np.sin(p[:, 1]), sg * z]
    a, b = pos(1), pos(-1); a[:nb, 2] = 0; v = np.r_[a, b[nb:]]; ix = np.r_[np.arange(nb), np.arange(n, n + n - nb)]; F = []
    for t in T: s = np.cross(a[t[1]] - a[t[0]], a[t[2]] - a[t[0]])[2] > 0; F.append(tuple(t if s else t[::-1])); F.append(tuple((ix[t[::-1]] if s else ix[t])))
    PAL = [(255, 208, 50), (255, 184, 16), (244, 156, 8), (214, 118, 6), (255, 226, 110)]; col = []
    for i, t in enumerate(F):
        c = v[list(t)].mean(0); nn = nz(np.cross(v[t[1]] - v[t[0]], v[t[2]] - v[t[0]])); r = np.hypot(c[0], c[1] - CY) / RM
        if c[2] > 0 and r < .56: k = (255, 186, 16)
        else: g = nn[1] + .35 * nn[0] + R.uniform(-.35, .35); k = PAL[3 if g < -.45 else 2 if g < -.05 else 1 if g < .4 else 0 if g < .85 else 4]
        col.append(lin(k))
    return v, F, np.array(col)

def rayas(v, F, col):
    """Rayitas de tinta en las facetas oscuras, como en el dibujo original."""
    L = []; R = np.random.default_rng(5)
    for t, c in zip(F, col):
        a, b, d = v[t[0]], v[t[1]], v[t[2]]; m = (a + b + d) / 3; n = np.cross(b - a, d - a); ar = np.linalg.norm(n) / 2; n = nz(n)
        if c[1] > lin((0, 160, 0))[1] or ar < .10 or m[2] < -.2: continue
        k = int(R.integers(4, 7)); w0 = R.uniform(.12, .2)
        for i in range(k): q = w0 + .11 * i; p0, p1 = a + (b - a) * q, a + (d - a) * q; p0, p1 = p0 + (p1 - p0) * R.uniform(.08, .25), p1 + (p0 - p1) * R.uniform(.12, .4); q < .8 and L.append(tubo(np.linspace(p0, p1, 4) + n * .004, np.array([.003, .010, .010, .003]), 5))
    return unir(L)
def casco():
    """Casco con copa, alero y tres nervios. Origen en el centro de la base."""
    v = []; n, m = 48, 14
    cop = hacer(lambda P: np.maximum(elip(P, (0, 0, 0), (.98, .92, 1.02)), -P[..., 1] - .02), (-1.1, -.15, -1.15), (1.1, 1.05, 1.15), .035)
    ala = hacer(lambda P: smin(elip(P, (0, 0, .02), (1.10, .12, 1.12)), elip(P, (0, .0, .40), (.84, .10, .92)), .1), (-1.3, -.2, -1.35), (1.3, .2, 1.7), .03)
    ner = []
    for x in (-.40, 0, .40): a = np.linspace(-.12, np.pi * .93, 30); k = math.sqrt(1 - (x / .98) ** 2); ner.append(tubo(np.c_[np.full(30, x), .93 * k * np.sin(a) + .02, 1.03 * k * np.cos(a)], .085 if x == 0 else .065, 10))
    return cop, ala, unir(ner)
def bota():
    """Bota: tobillo en el origen, punta hacia +z, suela en y = -1.16."""
    cana = lambda P: smin(capsula(P, (0, -.12, 0), (0, -.62, .02), .29, .31), smin(elip(P, (0, -.80, .42), (.40, .33, .52)), elip(P, (0, -.84, -.02), (.36, .30, .36)), .12), .14)
    c = hacer(lambda P: np.maximum(cana(P), -(P[..., 1] + 1.0)), (-.5, -1.1, -.5), (.5, .05, 1.1), .028)
    s = hacer(lambda P: np.maximum(smin(elip(P * V(1, .001, 1), (0, 0, .42), (.46, 9, .60)) * 1., elip(P * V(1, .001, 1), (0, 0, -.04), (.41, 9, .42)), .15), np.abs(P[..., 1] + 1.06) - .10) - .02, (-.6, -1.3, -.6), (.6, -.85, 1.2), .028)
    return c, s, hacer(lambda P: toro(P, (0, -.10, 0), .27, .115, 1.05), (-.5, -.35, -.5), (.5, .15, .5), .024)

# ---------- cara
def ojo_malla():
    a = np.linspace(0, np.pi, 24); b = np.linspace(0, 2 * np.pi, 40, endpoint=False); v = np.array([(.315 * math.sin(i) * math.cos(j), .52 * math.sin(i) * math.sin(j), .13 * math.cos(i)) for i in a for j in b]); n = 40; return v, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j)[::-1] for i in range(23) for j in range(n)]
def parpado_malla():   # media esfera que baja como un párpado de verdad, con su línea de tinta
    a = np.linspace(0, np.pi / 2, 14); b = np.linspace(0, 2 * np.pi, 36, endpoint=False); v = np.array([(math.sin(i) * math.cos(j), math.cos(i), math.sin(i) * math.sin(j)) for i in a for j in b]); f = [(i * 36 + j, i * 36 + (j + 1) % 36, (i + 1) * 36 + (j + 1) % 36, (i + 1) * 36 + j)[::-1] for i in range(13) for j in range(36)]; c = np.linspace(0, 2 * np.pi, 49); return (v, f), tubo(np.c_[np.cos(c), 0 * c, np.sin(c)], .05, 6, False)
def pupila_malla():   # pupila retro con el corte de torta
    A = np.linspace(math.radians(208), math.radians(208 + 312), 40); R = np.linspace(0, 1, 7); P = [(.135 * r * math.cos(a), .255 * r * math.sin(a)) for a in A for r in R]; P = [(x + (.045 if False else 0), y) for x, y in P]; v = np.array([(x, y, 0) for x, y in P]); return v, [(i * 7 + j, i * 7 + j + 1, (i + 1) * 7 + j + 1, (i + 1) * 7 + j) for i in range(39) for j in range(6)]
OJOS = (px(173, 187), px(251, 187)); BOCA = px(212, 268)
def tira(xs, arr, aba, dz, B, n=5):
    """Superficie entre dos curvas, apoyada sobre la cara."""
    v = []
    for x, a, b in zip(xs, arr, aba):
        for k in range(n + 1): y = a + (b - a) * k / n; X, Y = B[0] + x, B[1] + y; v.append((X, Y, float(cara_z(X, Y)) + dz))
    m = n + 1; return np.array(v), [(i * m + k, i * m + k + 1, (i + 1) * m + k + 1, (i + 1) * m + k) for i in range(len(xs) - 1) for k in range(n)]
def boca(w, o, s, red=0., dientes=1., lengua=1., torc=0.):
    """w ancho, o apertura, s sonrisa (-1..1), red redondez, torc sonrisa de costado."""
    w = max(.06, w); o = max(0., o); t = np.linspace(-1, 1, 41); xs = t * w; arco = s * .20 * w / .5; sup = arco * (t ** 2) - arco * .55 + torc * t * .10; per = (1 - np.abs(t) ** (2.2 + (0 if red > .5 else .8))) ** (.5 + .15 * (1 - red)); arr = sup + red * o * .5 * per; aba = sup - o * per * (1 - .5 * red)
    B = V(BOCA[0], BOCA[1] + (.05 if o > .2 else 0)); m0 = mat('boca', (66, 18, 14), .7)
    if o > .03:
        malla('boca', *tira(xs, arr, aba, .02, B), m0, borde=0); L = np.clip(aba + lengua * min(.55 * o, .24) * np.sqrt(np.clip(1 - (t / .72) ** 2, 0, 1)), aba, arr); malla('lengua', *tira(xs, L, aba, .035, B), mat('lengua', (226, 70, 52), .4), borde=0)
        D = np.maximum(arr - dientes * min(.30 * o, .11), aba); malla('dientes', *tira(xs, arr, D, .04, B), mat('diente', (255, 246, 226), .3), borde=0)
        c = np.r_[np.c_[xs, arr], np.c_[xs[::-1], aba[::-1]][1:]]
    else: c = np.c_[xs, sup]
    [ver(k, o > .03) for k in ('boca', 'lengua', 'dientes')]
    P = np.array([(B[0] + x, B[1] + y, float(cara_z(B[0] + x, B[1] + y)) + .03) for x, y in c]); L = [tubo(P, .026 if o > .03 else .032, 8)]
    for sg in (-1, 1):   # comisuras
        e = np.array([(sg * w, sup[0 if sg < 0 else -1])]) + np.array([(sg * -.02, -.05 - .02 * s), (sg * .02, 0), (sg * .07, .05)]) * (1 - .6 * red); L.append(tubo([(B[0] + x, B[1] + y, float(cara_z(B[0] + x, B[1] + y)) + .035) for x, y in e], .024, 6))
    malla('labio', *unir(L), mat('negro', INK, .6), borde=0)
def arco3(P, r): P = np.asarray(P, float); return tubo(np.c_[P, cara_z(P[:, 0], P[:, 1]) + .045], r, 8)

# ---------- armado
def construir():
    bpy.ops.wm.read_factory_settings(use_empty=True); v, f, c = cuerpo(); malla('cuerpo', v, f, mat('oro', None, .34, .08, attr=True, coat=.35), suave=False, borde=.056, col=c); malla('rayas', *rayas(v, f, c), mat('raya', (120, 62, 10), .8), borde=0)
    cr = mat('crema', CREMA, .55, sss=0); te = mat('teal', TEAL, .28, coat=.5); ne = mat('negro', INK, .6)
    for n, m in zip(('copa', 'ala', 'nervios'), casco()): malla(n, *m, mat('casco', (255, 228, 180), .38, coat=.4), borde=.035)
    for P in ('abierta', 'suelta', 'palma', 'indice', 'pulgar', 'punio'):
        v, f = mano(P); malla(f'm_{P}_i', v, f, cr, borde=.032); malla(f'm_{P}_d', v * V(-1, 1, 1), f[:, ::-1], cr, borde=.032)
    for l in 'id':
        malla('puno_' + l, *punio_manga(), cr, borde=.03); v, f = pinzas(); malla('pinza_' + l, v, f, ne, borde=0)
        for n, m, q in zip(('bota', 'suela', 'cuello'), bota(), (te, cr, cr)): malla(f'{n}_{l}', *m, q, borde=.034)
        malla('ojo_' + l, *ojo_malla(), mat('ojo', (255, 246, 222), .22, coat=.6), borde=.04); malla('pup_' + l, *pupila_malla(), mat('pupila', (24, 15, 10), .9), borde=0); a, b = parpado_malla(); malla('parp_' + l, *a, mat('parpado', (255, 176, 14), .45), borde=.085); malla('plin_' + l, *b, ne, borde=0)
        L = []; sg = -1 if l == 'd' else 1
        for g, r in ((18, .17), (42, .16), (-6, .15)): a = math.radians(g); b = V(.335 * math.cos(a), .54 * math.sin(a)); d = V(math.cos(a), math.sin(a) + .25); p = np.array([b + d * r * k + V(0, .10 * k * k) for k in np.linspace(0, 1, 6)]); L.append(tubo(np.c_[p[:, 0] * sg, p[:, 1], np.full(6, .03)], np.linspace(.026, .008, 6), 6))
        malla('pest_' + l, *unir(L), ne, borde=0)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.samples = 12; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = 3; cy.transparent_max_bounces = 12; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .05; cy.caustics_reflective = cy.caustics_refractive = False
    sc.render.film_transparent = True; sc.view_settings.view_transform = 'Standard'; sc.render.use_persistent_data = True; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (*lin((255, 244, 226)), 1); w.node_tree.nodes['Background'].inputs[1].default_value = .62
    def luz(n, p, e, t, col):
        from mathutils import Vector
        l = bpy.data.lights.new(n, 'AREA'); l.energy = e; l.size = t; l.color = lin(col); o = bpy.data.objects.new(n, l); sc.collection.objects.link(o); q = Vector((CV[:3, :3] @ V(*p)).tolist()); o.location = q; o.rotation_euler = (Vector((0, 0, 2.6)) - q).to_track_quat('-Z', 'Y').to_euler()
    luz('sol', (4.5, 8.5, 7.5), 900, 3.2, (255, 238, 205)); luz('relleno', (-7, 3, 7), 200, 6, (255, 214, 170)); luz('contra', (-4.5, 7, -7), 700, 3, (255, 226, 160))
    ca = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', ca); sc.collection.objects.link(co); sc.camera = co; ca.lens_unit = 'FOV'
def camara(ancho, alto, pxu, y0):
    """Cámara de frente. pxu = píxeles por unidad a la altura de Pepa; y0 = píxeles desde abajo hasta el piso."""
    from mathutils import Matrix
    sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = ancho, alto; D = 17.; cy = (alto / 2 - y0) / pxu; ca = sc.camera; ca.data.angle = 2 * math.atan(max(ancho, alto) / 2 / pxu / D); ca.matrix_world = Matrix((CV @ Tr(V(0, cy, D)) @ np.linalg.inv(CV) @ np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.]])).tolist())

L1, L2 = .92, .92   # brazo y antebrazo: largo fijo, con codo
def brazo(l, h, m, codo):
    """Codo real (dos huesos) apenas redondeado."""
    d = m - h; n = np.linalg.norm(d); n2 = min(n, (L1 + L2) * .995); u = d / (n + 1e-9); m2 = h + u * n2; a = (L1 ** 2 - L2 ** 2 + n2 ** 2) / (2 * n2); al = math.sqrt(max(0, L1 ** 2 - a * a)); c = nz(codo - u * (codo @ u)); k = h + u * a + c * al
    q0, q1 = h + (k - h) * .52, k + (m2 - k) * .48; t = np.linspace(0, 1, 14)[:, None]; cur = (1 - t) ** 2 * q0 + 2 * t * (1 - t) * k + t * t * q1; P = np.r_[[h], cur, [m2]]; malla('brazo_' + l, *tubo(P, .115, 14), mat('manga', (64, 40, 24), .42, coat=.25), borde=0); pone('brazo_' + l, np.eye(4)); return m2
def pierna(l, c, t, rod):
    d = t - c; n = np.linalg.norm(d); H = .60; k = (c + t) / 2 + rod * math.sqrt(max(0, H * H - n * n / 4)); s = np.linspace(0, 1, 14)[:, None]; malla('pierna_' + l, *tubo((1 - s) ** 2 * c + 2 * s * (1 - s) * k + s * s * t, .125, 14), mat('manga', (64, 40, 24), .42, coat=.25), borde=0); pone('pierna_' + l, np.eye(4))
def base_mano(f, p, l):   # dedos, palma → matriz con el pulgar del lado correcto
    f = nz(np.asarray(f, float)); p = nz(p - f * (np.dot(p, f))); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2] = np.cross(f, p), f, p; return M

DEF = dict(x=0., y=0., giro=0., alto=0., incl=0., cab=0., rol=0., ap=0., casco=0., mi=(1.95, 1.35, .35), fi=(.05, -1, .1), pi=(-1, 0, .25), si='suelta', ci=(1, -.15, -.35), md=(-1.95, 1.35, .35), fd=(-.05, -1, .1), pd=(1, 0, .25), sd='suelta', cd=(-1, -.15, -.35),
           pie_i=(.50, 0, .0), pie_d=(-.50, 0, .0), gi=28., gd=-28., ti=0., td=0., mirx=0., miry=0., par_i=1., par_d=1., feliz=0., cej=0., enojo=0., cej_i=0., bw=.5, bo=.42, bs=1., br=0., bt=0., ot=1.)
def posar(**k):
    """Coloca todo. mi/md = manos y f/p = dedos/palma, en ejes del cuerpo (giran con él); pies en ejes del piso."""
    e = {**DEF, **k}; Rz = Tr(V(e['x'], 0, 0)) @ Rot('y', e['giro']); Bo = Tr(V(e['x'], e['y'], 0)) @ Rot('y', e['giro']); ap_ = e['ap']
    B = Bo @ Tr(V(0, 1.55 + e['alto'], 0)) @ Rot('x', e['incl']) @ Rot('z', e['rol']) @ Es(1 + ap_ * .7, 1 - ap_, 1 + ap_ * .7) @ Tr(V(0, -1.55, 0)); C = B @ Tr(V(0, 2.2, 0)) @ Rot('y', e['cab']) @ Tr(V(0, -2.2, 0)) if False else B
    pone('cuerpo', B); pone('rayas', B); H = B @ Tr(V(-.08, 4.40 + e['casco'], -.16)) @ Rot('z', 7 + e['casco'] * 20) @ Rot('x', -13 - e['casco'] * 30); [pone(n, H @ Es(1.02)) for n in ('copa', 'ala', 'nervios')]
    boca(e['bw'], e['bo'], e['bs'], e['br'], 1. if e['bo'] > .12 else 0, e['ot'], e['bt']); [pone(n, B) for n in ('boca', 'lengua', 'dientes', 'labio')]
    ce = []
    for l, o, sg, par in (('d', OJOS[0], -1, e['par_d']), ('i', OJOS[1], 1, e['par_i'])):
        z = float(cara_z(*o)); O = B @ Tr(V(o[0], o[1], z - .015)) @ Rot('y', 13 * o[0]) @ Rot('x', -13 * (o[1] - CY)); fel = e['feliz'] > .5; ver('ojo_' + l, not fel); ver('pup_' + l, not fel and par > .06); pone('ojo_' + l, O); mx, my = .10 * e['mirx'], .17 * e['miry']; rr = min(.95, math.hypot(mx / .315, my / .52)); pone('pup_' + l, O @ Tr(V(mx, my, .13 * math.sqrt(1 - rr * rr) + .012)) @ Rot('y', 12 * mx / .1)); pone('pest_' + l, O @ Tr(V(0, -.10 * (1 - par), 0)) @ Es(1, .7 + .3 * par, 1))
        L = O @ Es(.328, .535, .165) @ Rot('x', math.degrees(math.asin(max(-1, min(1, 1 - 2 * par * .97))))); [pone(n, L) or ver(n, par < .97 and not fel) for n in ('parp_' + l, 'plin_' + l)]
        t = np.linspace(-1, 1, 12)
        if fel: ce.append(arco3(np.c_[o[0] + .29 * t, o[1] - .16 + .20 * (1 - t ** 2)], .036))   # ojo cerrado y contento
        up = e['cej'] * .16 + (e['cej_i'] * .16 if sg > 0 else 0); ce.append(arco3(np.c_[o[0] + sg * .03 + .19 * t, o[1] + .63 + up + .085 * (1 - t ** 2) + e['enojo'] * .10 * t * sg], np.r_[.022, np.full(10, .043), .022]))
        c = o + V(sg * .10, -.575); ce.append(arco3(np.c_[c[0] + .15 * t, c[1] + .035 * (1 - t ** 2) + sg * .05 * t], np.r_[.012, np.full(10, .022), .012]))
    malla('cejas', *unir(ce), mat('negro', INK, .6), borde=0); pone('cejas', B)
    for l, hom, sg in (('i', V(1.20, 2.86, .12), 1), ('d', V(-1.08, 2.80, .12), -1)):
        h = ap(B, hom); m = ap(B, V(*e['m' + l])); m = brazo(l, h, m, di(B, V(*e['c' + l]))); f = nz(di(B, V(*e['f' + l]))); p = di(B, V(*e['p' + l])); M = Tr(m) @ base_mano(f, p, l)
        for P in ('abierta', 'suelta', 'palma', 'indice', 'pulgar', 'punio'): ver(f'm_{P}_{l}', P == e['s' + l])
        pone(f'm_{e["s" + l]}_{l}', M @ Tr(V(0, .06, 0)) @ Es(1.12)); pone('puno_' + l, M @ Es(1.12)); pone('pinza_' + l, M @ Tr(V(0, .06, 0)) @ Es(1.12))
        pie = V(*e['pie_' + l]); T = Rz @ Tr(V(pie[0], pie[1] + 1.18 + e['y'], pie[2])) @ Rot('y', e['g' + l]) @ Tr(V(0, -1.1, .3)) @ Rot('x', e['t' + l]) @ Tr(V(0, 1.1, -.3)); [pone(f'{n}_{l}', T) for n in ('bota', 'suela', 'cuello')]
        c = ap(B, V(.36 if l == 'i' else -.44, 1.72, 0)); t = ap(T, V(0, -.12, 0)); pierna(l, c, t, nz(di(Rz, V(sg * .5, 0, 1))))
def tiempos():
    import time
    for sm, (a, b, q) in ((12, (560, 700, 108)), (4, (560, 700, 108)), (8, (980, 1000, 150)), (4, (980, 1000, 150))): bpy.context.scene.cycles.samples = sm; camara(a, b, q, 50); posar(rol=sm * .1); t = time.time(); render('/tmp/claude-0/s/085707822216/scratchpad/m/t%d_%d.png' % (sm, a)); print('T', sm, a, round(time.time() - t, 1), flush=True)
def render(out): bpy.context.scene.render.filepath = out; bpy.ops.render.render(write_still=True)
if __name__ == '__main__':   # lámina de prueba
    import time; construir(); camara(560, 700, 108, 40); d = sys.argv[1]
    if sys.argv[2:] == ['tiempos']: posar(); render(d + '/x.png'); tiempos(); sys.exit()
    N = sys.argv[2].split(',') if len(sys.argv) > 2 else None
    P = [dict(), dict(giro=35), dict(giro=-40, bo=0, bw=.42), dict(si='abierta', mi=(1.95, 3.7, .5), fi=(.1, 1, 0), pi=(0, 0, 1), ci=(1, -.6, 0)), dict(si='indice', mi=(1.75, 3.5, .7), fi=(0, 1, .1), pi=(-.5, 0, 1), ci=(1, -.6, 0), miry=.6, mirx=.5, cej=1, bo=.2, br=1, bw=.2),
         dict(si='pulgar', mi=(1.5, 2.6, 1.3), fi=(-1, 0, .3), pi=(0, 0, 1) if False else (-.2, 0, -1), ci=(1, -.6, 0), feliz=1), dict(si='palma', sd='palma', mi=(2.2, 2.7, .8), fi=(1, .25, .3), pi=(-.2, .6, 1), md=(-2.2, 2.7, .8), fd=(-1, .25, .3), pd=(.2, .6, 1), ci=(.2, -1, 0), cd=(-.2, -1, 0)), dict(sd='punio', si='punio', mi=(1.5, 2.3, .8), md=(-1.5, 2.3, .8), enojo=-1, bs=-.6, bo=0, cej=-.5)]
    for i, k in enumerate(P):
        if N and str(i) not in N: continue
        t = time.time(); posar(**k); t1 = time.time(); render(f'{d}/{i}.png'); print(i, round(t1 - t, 1), round(time.time() - t1, 1), flush=True)
