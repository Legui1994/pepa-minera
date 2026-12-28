"""Pepa con volumen real en Blender (módulo bpy, sin conector MCP) hecha CON su dibujo original: de frente es el mismo dibujo; al girar aparece el espesor.
Cada esquina de la pepita dibujada es un vértice 3D. Casco, botas y brazos siguen la lámina de Legui (assets/referencias/pepa_angulos.png). Regla: el diseño no se cambia.
Entorno: python3 -m venv b3 && b3/bin/pip install bpy scikit-image opencv-python-headless pillow scipy
  b3/bin/python pipeline/pepa_volumen.py CARPETA giro,giro,...      fotos (grados)
Unidades: 1 = 100 px del dibujo; x derecha, y arriba, z hacia la cámara."""
import math, os, sys
import numpy as np, cv2, bpy
from PIL import Image
from scipy.interpolate import LinearNDInterpolator
from scipy.ndimage import distance_transform_edt as DT, gaussian_filter as GF
from skimage.measure import marching_cubes
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', ''); TMP = R + f'build/vol_{os.getpid()}/'; os.makedirs(TMP, exist_ok=True); INK = (54, 34, 20); K = 2; OX, OY = 252., 484.   # centro y piso en el dibujo
lin = lambda c: tuple(((v / 255 + .055) / 1.055) ** 2.4 for v in c)
def dibujo(ojos='open', boca='D'):
    from json import load
    a = Image.open(R + 'assets/anim/explicando_' + ojos + '.png').convert('RGBA'); m = load(open(R + 'assets/anim/assets.json'))['explicando']['visemes'][boca]; a.alpha_composite(Image.open(R + 'assets/anim/explicando_m' + boca + '.png').convert('RGBA'), tuple(m)); p = 40
    b = Image.new('RGBA', (a.width + 2 * p, a.height + 2 * p)); b.paste(a, (p, p)); return np.array(b.resize((b.width * K, b.height * K), Image.LANCZOS)), p
A, P0 = dibujo(); HH, WW = A.shape[:2]; YY, XX = np.mgrid[:HH, :WW]; X, Y = XX / K - P0, YY / K - P0   # coordenadas del dibujo
def poli(P): m = np.zeros((HH, WW), np.uint8); cv2.fillPoly(m, [np.int32((np.array(P, float) + P0) * K)], 255); return m > 0
al = A[..., 3] > 128
# contorno de la pepita y esquinas pintadas (x, y, profundidad)
BORDE = [(87, 170), (128, 108), (168, 112), (186, 80), (240, 52), (296, 62), (322, 78), (366, 60), (395, 84), (394, 146), (412, 174), (403, 201), (378, 222), (364, 252), (365, 281), (344, 303), (310, 350), (290, 343), (258, 329), (198, 334), (163, 292), (167, 262), (161, 236), (133, 226), (117, 203), (95, 190)]
ESQ = [(125, 153, 44), (110, 165, 24), (152, 163, 58), (135, 130, 34), (150, 138, 48), (178, 125, 62), (190, 183, 70), (157, 178, 54), (145, 200, 40), (203, 250, 72), (200, 282, 60), (225, 303, 54), (282, 298, 60), (318, 288, 58), (342, 243, 62), (364, 195, 58), (372, 213, 40), (342, 272, 42), (388, 178, 44), (375, 148, 58), (370, 118, 56), (340, 100, 56), (298, 96, 62), (322, 116, 70), (276, 72, 66), (205, 97, 58), (200, 130, 74), (250, 165, 84), (305, 165, 84), (263, 250, 82), (300, 120, 78), (235, 100, 76), (215, 200, 78), (340, 170, 74)]
GUI, GUD = [(-10, 175), (80, 175), (86, 206), (98, 226), (118, 232), (118, 250), (112, 290), (-10, 290)], [(412, 290), (412, 222), (425, 175), (545, 175), (545, 290)]
BOI, BOD = [(110, 376), (255, 376), (255, 500), (110, 500)], [(262, 376), (400, 376), (400, 500), (262, 500)]
CASCO = [(150, 112), (166, 114), (175, 117), (188, 104), (208, 89), (240, 74), (272, 64), (281, 68), (292, 78), (304, 86), (314, 82), (330, 66), (345, 20), (300, -20), (180, -20), (150, 60)]
def redondo(m, r, k=1.): d = DT(m) / K; d = np.minimum(d, r); return np.sqrt(d * (2 * r - d)) * k
def rellena(tex, donde, ok):   # color del vecino sano más cercano, suavizado
    i = DT(~ok, return_distances=False, return_indices=True); t = tex[i[0], i[1]].astype(np.float32); t = np.where(donde[..., None], GF(t, (3, 3, 0)), tex); return t
def pieza(n, m, h, banda=7.5, tapa=None, quita=None, atras=None, suave=2.):
    """m: silueta; h: media profundidad en px; banda: tinta de afuera que pasa a ser contorno 3D; tapa: zonas donde la tinta pintada se queda."""
    d = DT(m) / K; f = A[..., :3].astype(np.float32); b = d < banda
    if tapa is not None: b &= ~tapa
    if quita is not None: b |= quita
    f = rellena(f, b | ~m, m & ~b); g = f if atras is None else atras(f)
    for q, t in (('f', f), ('b', g)): Image.fromarray(t.clip(0, 255).astype(np.uint8)).save(TMP + f'{n}_{q}.png')
    s = DT(m) - DT(~m); s = s / K - 3.2; ys, xs = np.where(m); y0, y1, x0, x1 = max(0, ys.min() - 12), ys.max() + 12, max(0, xs.min() - 12), xs.max() + 12; st = 3; s, h = s[y0:y1:st, x0:x1:st], GF(h, suave)[y0:y1:st, x0:x1:st]; zm = h.max() + 6; z = np.arange(-zm, zm, 1.6)
    F = np.minimum(s[..., None], (h[..., None] - np.abs(z)[None, None]) * .8); v, t, _, _ = marching_cubes(GF(F, 1.), 0.); q = np.c_[(v[:, 1] * st + x0) / K - P0, (v[:, 0] * st + y0) / K - P0, z[0] + v[:, 2] * (z[1] - z[0])]; return n, q, t
def tubo(P, r, n=16):
    P = np.array(P, float); m_ = max(22, 2 * len(P)); i = np.linspace(0, len(P) - 1, m_); from scipy.interpolate import CubicSpline as CS; C = CS(range(len(P)), P)(i); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; e = np.array((0, 0, 1.)); V = []
    for c, t in zip(C, T): u = np.cross(t, e); u /= np.linalg.norm(u); w = np.cross(u, t); V += [c + r * (math.cos(a) * u + math.sin(a) * w) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    return np.array(V), [(k * n + j, k * n + (j + 1) % n, (k + 1) * n + (j + 1) % n, (k + 1) * n + j) for k in range(m_ - 1) for j in range(n)]
def material(n, img=None, lado=False, col=None, hull=False, som=(.52, .47, .50)):
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; N, L = t.nodes, t.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); e = N.new('ShaderNodeEmission'); g = N.new('ShaderNodeNewGeometry')
    if hull:
        e.inputs[0].default_value = (*lin(col), 1); tr = N.new('ShaderNodeBsdfTransparent'); x = N.new('ShaderNodeMixShader'); L.new(g.outputs['Backfacing'], x.inputs[0]); L.new(e.outputs[0], x.inputs[1]); L.new(tr.outputs[0], x.inputs[2]); L.new(x.outputs[0], o.inputs[0]); return m
    if img: i = N.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(img); i.extension = 'EXTEND'; c = i.outputs[0]
    else: i = N.new('ShaderNodeRGB'); i.outputs[0].default_value = (*lin(col), 1); c = i.outputs[0]
    if lado: v_ = N.new('ShaderNodeVertexColor'); v_.layer_name = 'lado'; y_ = N.new('ShaderNodeMix'); y_.data_type = 'RGBA'; L.new(v_.outputs['Alpha'], y_.inputs[0]); L.new(c, y_.inputs[6]); L.new(v_.outputs['Color'], y_.inputs[7]); c = y_.outputs[2]
    # luz de dibujito: dos tonos. Lo que mira a cámara queda con su color exacto; lo que se da vuelta a la sombra baja un poco
    d = N.new('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; d.inputs[1].default_value = (-.38, -.75, .54); L.new(g.outputs['Normal'], d.inputs[0]); r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .10; r.color_ramp.elements[0].color = (*som, 1); r.color_ramp.elements[1].position = .16; r.color_ramp.elements[1].color = (1, 1, 1, 1); L.new(d.outputs['Value'], r.inputs[0])
    x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1.; L.new(c, x.inputs[6]); L.new(r.outputs[0], x.inputs[7]); L.new(x.outputs[2], e.inputs[0]); L.new(e.outputs[0], o.inputs[0]); return m
def ejes(q): return np.c_[(q[:, 0] - OX) / 100, -q[:, 2] / 100, (OY - q[:, 1]) / 100]   # a ejes de Blender (y hacia atrás)
def objeto(n, q, t, padre, tex=True, col=INK, borde=4.6, som2=None):
    som = (.60, .52, .50) if n in ('cuerpo',) else (.80, .72, .62) if n[0] in 'gc' else (.55, .55, .60)
    me = bpy.data.meshes.new(n); v = ejes(q); me.from_pydata(v.tolist(), [], [tuple(map(int, f)) for f in t]); me.update(); o = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(o); o.parent = padre; bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); o.select_set(False)
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    if tex:
        me.materials.append(material(n + 'f', TMP + n + '_f.png', som=som, lado=n == 'cuerpo')); me.materials.append(material(n + 'b', TMP + n + '_b.png', som=som, lado=n == 'cuerpo')); uv = me.uv_layers.new(); L = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', L); w = q[L]; uv.data.foreach_set('uv', np.c_[(w[:, 0] + P0) * K / WW, 1 - (w[:, 1] + P0) * K / HH].ravel()); [setattr(p, 'material_index', int(p.normal[1] > .02)) for p in me.polygons]
        if n == 'cuerpo':
            N_ = np.array([x.vector[:] for x in me.vertex_normals]); k_ = np.clip((.60 - np.abs(N_[:, 1])) / .16, 0, 1) * ~((q[:, 0] > 196) & (q[:, 0] < 344) & (q[:, 1] > 86) & (q[:, 1] < 292) & (q[:, 2] > 0)); lu = N_ @ np.array((-.45, -.35, .82)); co = np.where(lu[:, None] > .38, (255, 206, 66), np.where(lu[:, None] > -.12, (247, 172, 18), (201, 118, 12))) / 255.; at = me.color_attributes.new('lado', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.c_[((co + .055) / 1.055) ** 2.4, k_].ravel())
    else: me.materials.append(material(n, col=col, som=som2 or (.52, .47, .50)))
    if not borde: return o
    k = len(me.materials); me.materials.append(material(n + '_tinta', col=INK, hull=True)); s = o.modifiers.new('c', 'SOLIDIFY'); s.thickness = borde / 100; s.offset = 1; s.use_flip_normals = True; s.material_offset = k; s.use_rim = False; return o
def sdf(f, lo, hi, st=2.):   # sólido a partir de su distancia, en px del dibujo (x derecha, y abajo, z a cámara)
    g = [np.arange(a, b, st) for a, b in zip(lo, hi)]; P = np.stack(np.meshgrid(*g, indexing='ij'), -1).astype(np.float32); v, t, _, _ = marching_cubes(f(P), 0.); return v * st + np.array(lo, float), t
def une(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def eli(P, c, r): q = (P - np.array(c)) / np.array(r); n = np.linalg.norm(q, axis=-1); return (n - 1) * min(r)
CREMA, TEAL, SC = (254, 231, 181), (64, 166, 152), (.86, .79, .70)
AC, BC, HC = 76., 84., 86.   # medio ancho, medio largo y alto del casco
def casco3(padre):
    e = bpy.data.objects.new('casco', None); bpy.context.scene.collection.objects.link(e); e.parent = padre; H = lambda q: np.asarray(q, float) + (OX, OY, 0)
    def dom(P): return np.maximum(eli(P, (0, 0, 0), (AC, HC, BC)), P[..., 1] - 2)
    def ala(P):   # visera: óvalo que adelante sobresale un poco más
        x, y, z = P[..., 0], P[..., 1], P[..., 2]; l = np.where(z > 0, BC + 27, BC + 11); r = np.sqrt((x / (AC + 13)) ** 2 + (z / l) ** 2); return np.maximum((r - 1) * 70, np.abs(y - 2) - 5.) - 1.5
    q, t = sdf(dom, (-90, -98, -100), (90, 12, 100)); objeto('casco_domo', H(q), t, e, tex=False, col=CREMA, som2=SC); q, t = sdf(ala, (-96, -10, -106), (96, 16, 122)); objeto('casco_ala', H(q), t, e, tex=False, col=CREMA, som2=SC)
    q, t = sdf(lambda P: np.maximum(eli(P, (0, 9, 6), (AC + 9, 400, BC + 15)), np.abs(P[..., 1] - 16) - 2.5), (-100, 6, -110), (100, 26, 124)); objeto('casco_dentro', H(q), t, e, tex=False, col=(62, 40, 26), borde=0)
    sup = lambda x, z, k=1.012: (x, -HC * math.sqrt(max(0., 1 - (x / AC) ** 2 - (z / BC) ** 2)) * k, z)
    def raya(P, r): q, t = tubo(H(P), r, 8); objeto('casco_raya', q, t, e, tex=False, col=INK, borde=0)
    for x0 in (-21, 21):
        lz = BC * math.sqrt(1 - (x0 * 1.25 / AC) ** 2) * .985; raya([sup(x0 * (1 + .25 * abs(u) ** 2), lz * u) for u in np.linspace(-1, 1, 15)], 1.9)
    for d in (-1, 1):
        for k, (z, y0, y1) in enumerate(((26, .30, .70), (13, .22, .72), (0, .26, .66))): raya([(d * AC * math.sqrt(max(0, 1 - y ** 2 - (z / BC) ** 2)) * 1.015, -HC * y * 1.01, z) for y in np.linspace(y0, y1, 5)], 1.5)
    raya([((AC + 1.2) * math.cos(a), -5.5, (BC + 1.2) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40)], 2.2)
    e.location = ((244 - OX) / 100, 0, (OY - 83) / 100); return e
def bota3(n, x, padre, lado):   # la punta mira hacia +z; el ángulo lo da la animación
    e = bpy.data.objects.new(n, None); bpy.context.scene.collection.objects.link(e); e.parent = padre; H = lambda q: np.asarray(q, float) + (OX, OY, 0)
    pie = lambda P, g=0.: une(eli(P, (0, 0, 42), (33 + g, 900, 42 + g)), eli(P, (0, 0, -6), (26 + g, 900, 27 + g)), 14)
    def cana(P): x, y, z = P[..., 0], P[..., 1], P[..., 2]; d = np.hypot(x, z + 3) - 21.5 - .03 * (y + 70); return np.maximum(d, np.maximum(-84 - y, y + 14))
    up = lambda P: np.maximum(une(une(eli(P, (0, -24, 43), (38, 43, 46)), eli(P, (0, -28, -4), (27, 32, 27)), 14), cana(P), 9), P[..., 1] + 11)
    def frente(x, y): z = np.arange(90, -40, -.5); d = up(np.c_[np.full_like(z, x), np.full_like(z, y), z]); return z[np.argmax(d < 0)] + .9
    def lomo(x, z): y = np.arange(-95, 0, .5); d = up(np.c_[np.full_like(y, x), y, np.full_like(y, z)]); return y[np.argmax(d < 0)] + .6
    q, t = sdf(up, (-46, -92, -46), (46, 0, 96)); objeto(n + '_cuero', H(q), t, e, tex=False, col=TEAL, som2=(.66, .70, .74)); q, t = sdf(lambda P: np.maximum(pie(P, 3.), np.maximum(P[..., 1] + 1, -15 - P[..., 1])) - 2, (-48, -32, -48), (48, 6, 100)); objeto(n + '_suela', H(q), t, e, tex=False, col=CREMA, som2=SC)
    q, t = sdf(lambda P: np.hypot(np.hypot(P[..., 0], P[..., 2] + 3) - 19, (P[..., 1] + 88) * .85) - 9.5, (-40, -106, -40), (40, -70, 40)); objeto(n + '_puño', H(q), t, e, tex=False, col=CREMA, som2=SC)
    for y, w in ((-70, 12), (-63, 14)): q, t = tubo(H([(w * u, y - 5 * u * u, frente(w * u, y - 5 * u * u)) for u in np.linspace(-1, 1, 9)]), 1.7, 8); objeto(n + '_pliegue', q, t, e, tex=False, col=INK, borde=0)
    q, t = sdf(lambda P: eli(P, (lado * -21, lomo(lado * -21, 52), 52), (6., 4.5, 13)), (-34, -78, 34), (34, -26, 72), 1.); objeto(n + '_brillo', H(q), t, e, tex=False, col=(255, 244, 214), borde=0, som2=(1, 1, 1)); e.location = ((x - OX) / 100, 0, 0); return e
def lleva(g):   # hombros: los brazos acompañan el giro pero la mano siempre queda abierta hacia el costado, como en la lámina
    g = (g + 180) % 360 - 180; a = abs(g); v = np.interp(a, (0, 78, 102, 180), (0, 12, 168, 180)); return math.copysign(v, g) - g
def acomoda(P, g):   # g: giro en grados. Pies hacia afuera de frente y hacia adelante de perfil
    c = math.cos(math.radians(g)); P['casco'].rotation_euler = (math.radians(-14), math.radians(-20 * max(0., c) - 3 * (1 - max(0., c))), 0); w = math.radians(lleva(g))
    for k in ('bi', 'bd'): P[k].rotation_euler[2] = w
    P['bota_i'].rotation_euler = (0, 0, math.radians(-64 * abs(c) - 6)); P['bota_d'].rotation_euler = (0, 0, math.radians(64 * abs(c) + 6))
def grupo(n, x, y, z, hijos, P, padre):
    e = bpy.data.objects.new(n, None); bpy.context.scene.collection.objects.link(e); e.parent = padre; p = ((x - OX) / 100, -z / 100, (OY - y) / 100); e.location = p
    for h in hijos: P[h].parent = e; P[h].location = [a - b for a, b in zip(P[h].location, p)]
    P[n] = e
def pepa():
    raiz = bpy.data.objects.new('pepa', None); bpy.context.scene.collection.objects.link(raiz); ca = poli(CASCO) & al; cu = poli(BORDE)
    pts = [(x, y, 0) for x, y in BORDE]; pts = np.array(pts + ESQ, float); h = LinearNDInterpolator(pts[:, :2], pts[:, 2], 0)(X, Y); brazo = poli([(138, 221), (170, 224), (188, 245), (168, 250), (160, 266), (140, 250)])
    grano = np.random.default_rng(3).normal(0, 3, (HH, WW, 1)); caras = poli([(192, 95), (345, 88), (365, 160), (345, 215), (308, 285), (262, 292), (215, 285), (185, 215), (180, 150)])
    F_ = [([(192, 95), (250, 82), (262, 150), (205, 165)], (255, 198, 44)), ([(250, 82), (345, 88), (322, 140), (262, 150)], (255, 186, 20)), ([(345, 88), (368, 160), (322, 140)], (226, 146, 12)), ([(205, 165), (262, 150), (250, 215), (196, 222)], (255, 186, 20)), ([(262, 150), (322, 140), (330, 205), (250, 215)], (255, 205, 62)), ([(322, 140), (368, 160), (345, 215), (330, 205)], (240, 164, 14)), ([(196, 222), (250, 215), (262, 292), (215, 285)], (240, 164, 14)), ([(250, 215), (330, 205), (308, 285), (262, 292)], (255, 186, 20)), ([(180, 150), (192, 95), (205, 165), (196, 222), (185, 215)], (226, 146, 12))]
    def atras(f):
        t = np.full((HH, WW, 3), (255, 186, 20), np.float32)
        for P, co in F_: t[poli(P)] = co
        l = np.zeros((HH, WW), np.uint8); [cv2.polylines(l, [np.int32((np.array(P, float) + P0) * K)], True, 255, 3, cv2.LINE_AA) for P, _ in F_]; l = l[..., None] / 255. * .7; t = t * (1 - l) + np.array((255, 226, 120), np.float32) * l; k = GF(caras.astype(np.float32), 3)[..., None]; return f * (1 - k) + (t + GF(grano, (1.2, 1.2, 0)) * 3) * k
    ta = poli([(150, 104), (178, 122), (300, 92), (330, 90), (330, 60), (270, 40), (150, 90)]); oro = cu & ~al
    L = [pieza('cuerpo', cu, h, tapa=None, quita=brazo | (DT(~ca) / K < 6) | oro, atras=atras, suave=2.2)]
    for n, p in (('guante_i', GUI), ('guante_d', GUD)): m = poli(p) & al; m &= ~((np.abs(A[..., :3].astype(int) - 0).sum(-1) < 235) & (X > 112) & (X < 420) & (Y > 240)); L.append(pieza(n, m, redondo(m, 26, 1.15)))
    P = {n: objeto(n, q, t, raiz) for n, q, t in L}
    for n, C, r in (('brazo_i', [(172, 235, -8), (148, 258, 0), (126, 263, 2), (102, 256, 2)], 11.5), ('brazo_d', [(355, 235, -8), (380, 258, 0), (402, 263, 2), (426, 256, 2)], 11.5), ('pierna_i', [(228, 315, -4), (222, 350, 0), (214, 376, 0), (209, 408, 0)], 12.5), ('pierna_d', [(296, 315, -4), (300, 350, 0), (305, 376, 0), (310, 408, 0)], 12.5)): q, t = tubo(C, r); P[n] = objeto(n, q, t, raiz, tex=False, col=(66, 43, 26), borde=2.)
    P['casco'] = casco3(raiz); P['bota_i'] = bota3('bota_i', 209, raiz, -1); P['bota_d'] = bota3('bota_d', 310, raiz, 1); grupo('bi', 168, 236, 0, ['brazo_i', 'guante_i'], P, raiz); grupo('bd', 358, 236, 0, ['brazo_d', 'guante_d'], P, raiz); return raiz, P
def rostros(L):   # texturas del cuerpo con otros ojos y bocas: [(ojos, boca)] -> archivos
    global A
    cu = poli(BORDE); ca = poli(CASCO) & al; br = poli([(138, 221), (170, 224), (188, 245), (168, 250), (160, 266), (140, 250)]); q = (DT(cu) / K < 7.5) | br | (DT(~ca) / K < 6) | (cu & ~al); g = A; o = {}
    for oj, bo in L:
        f = dibujo('open', bo)[0][..., :3].astype(np.float32)
        if oj == 'blink':   # párpado liso del mismo amarillo: el contorno y las pestañas del dibujo quedan como están
            m = np.zeros((HH, WW), np.uint8); l = m.copy(); c = lambda x, y: (int((x + P0) * K), int((y + P0) * K)); [cv2.ellipse(m, c(x, 167), (int(28.5 * K), int(46 * K)), 0, 0, 360, 255, -1, cv2.LINE_AA) for x in (235.5, 303.5)]; [cv2.ellipse(l, c(x, 172), (int(27 * K), int(17 * K)), 0, 8, 172, 255, 4 * K, cv2.LINE_AA) for x in (235.5, 303.5)]; m, l = m[..., None] / 255., l[..., None] / 255.; f = f * (1 - m) + np.array((255, 186, 20), np.float32) * m; f = f * (1 - l) + np.array(INK, np.float32) * l
        f = rellena(f, q | ~cu, cu & ~q); o[oj, bo] = TMP + f'cara_{oj}_{bo}.png'; Image.fromarray(f.clip(0, 255).astype(np.uint8)).save(o[oj, bo])
    return o
def escena(w, h, alto=5.6, cy=2.45, muestras=12):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = muestras; s.cycles.use_denoising = False; s.cycles.max_bounces = 1; s.cycles.transparent_max_bounces = 16; s.render.film_transparent = True; s.view_settings.view_transform = 'Standard'; s.render.resolution_x, s.render.resolution_y = w, h; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); s.collection.objects.link(o); s.camera = o; D = 16.; c.lens_unit = 'FOV'; c.sensor_fit = 'VERTICAL'; c.angle = 2 * math.atan(alto / 2 / D); o.location = (0, -D, cy); o.rotation_euler = (math.pi / 2, 0, 0); return s, o
if __name__ == '__main__':
    d = sys.argv[1]; os.makedirs(d, exist_ok=True); s, _ = escena(640, 640, 6.); r, P = pepa()
    for g in map(float, sys.argv[2].split(',')): r.rotation_euler = (0, 0, math.radians(g)); acomoda(P, g); s.render.filepath = os.path.join(d, f'g{int(g):+04d}.png'); bpy.ops.render.render(write_still=True)
