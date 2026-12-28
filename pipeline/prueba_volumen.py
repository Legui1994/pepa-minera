"""Prueba corta de Pepa con volumen: gira, salta con vuelta entera y un carrito minero le da la vuelta por un riel (pasa por atrás y por adelante).
  b3/bin/python pipeline/prueba_volumen.py CARPETA parte partes | ver 1,2,3     cuadros sin fondo, 12 dibujos por segundo como en los años 30
  python3 pipeline/prueba_volumen.py armar CARPETA salida.mp4                    fondo, polvo, iris y sonido"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
DUR, DPS, W, H, HP, Y0 = 9., 12, 1080, 1920, 1360, 440; SALTO, VUELO = 3.5, 1.0   # Y0: dónde arranca el recuadro 3D en la pantalla
sm = lambda a, b, t: (lambda u: u * u * (3 - 2 * u))(min(1., max(0., (t - a) / (b - a)))); com = lambda t: math.cos(2 * math.pi * t)
def giro(t):
    k = [(0, -38), (.9, -38), (1.5, 34), (2.5, 34), (3.0, 0), (6.0, 0), (6.4, -24), (7.3, -24), (7.7, 6), (9, 6)]
    g = next(a[1] + (b[1] - a[1]) * sm(a[0], b[0], t) for a, b in zip(k, k[1:]) if a[0] <= t <= b[0]); return g + 360 * sm(SALTO + .04, SALTO + VUELO - .04, t) + 3 * math.sin(t * 2.1)
def alto(t): u = (t - SALTO) / VUELO; return .92 * 4 * u * (1 - u) if 0 < u < 1 else 0.
def aplaste(t):
    a = .018 * com(t); u = t - SALTO - VUELO; a -= .16 * sm(SALTO - .35, SALTO - .1, t) * (1 - sm(SALTO - .08, SALTO + .04, t)); a += .08 * sm(SALTO, SALTO + .1, t) * (1 - sm(SALTO + .1, SALTO + .4, t)); return a - (.17 * math.exp(-7 * u) * math.cos(17 * u) if 0 <= u < 1.2 else 0)
def carro(t): return math.radians(200 - 360 * (t - 2.) / 5.)   # una vuelta cada 5 segundos
RX, RY = 2.42, 1.78
if __name__ == '__main__' and sys.argv[1] != 'armar':
    import bpy, pepa_volumen as V
    from mathutils import Vector
    s, cam = V.escena(W, HP, 7.6, 2.4, 6); cam.location = (0, -16 * math.cos(.17), 2.62 + 16 * math.sin(.17)); cam.rotation_euler = (math.pi / 2 - .17, 0, 0); r, P = V.pepa(); T = V.rostros([('open', 'D'), ('blink', 'D')]); IM = {k: bpy.data.images.load(v) for k, v in T.items()}; tex = next(n for n in bpy.data.materials['cuerpof'].node_tree.nodes if n.type == 'TEX_IMAGE')
    def grupo(n, p, hijos): e = bpy.data.objects.new(n, None); s.collection.objects.link(e); e.parent = r; e.location = p; [(setattr(P[h], 'parent', e), setattr(P[h], 'location', [-x for x in p])) for h in hijos]; return e
    q = lambda x, y: ((x - V.OX) / 100, 0, (V.OY - y) / 100); bi, bd = grupo('bi', q(168, 236), ['brazo_i', 'guante_i']), grupo('bd', q(358, 236), ['brazo_d', 'guante_d']); arriba = grupo('arr', q(262, 330), ['cuerpo', 'casco']); [(setattr(b, 'parent', arriba), setattr(b, 'location', [a - c for a, c in zip(b.location, arriba.location)])) for b in (bi, bd)]
    MT = {}
    def mat(c, h=False): k = (c, h); MT[k] = MT.get(k) or V.material(f'm{len(MT)}', col=c, hull=h, som=(.62, .56, .56)); return MT[k]
    def malla(n, v, f, c, pa=None, borde=.045, suave=False):
        me = bpy.data.meshes.new(n); me.from_pydata([tuple(map(float, x)) for x in v], [], f); me.update(); import bmesh; b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free(); o = bpy.data.objects.new(n, me); s.collection.objects.link(o); o.parent = pa; me.materials.append(mat(c)); me.polygons.foreach_set('use_smooth', [suave] * len(me.polygons))
        if borde: me.materials.append(mat(V.INK, True)); d = o.modifiers.new('c', 'SOLIDIFY'); d.thickness = borde; d.offset = 1; d.use_flip_normals = True; d.material_offset = 1; d.use_rim = False; d.use_even_offset = True
        return o
    CB = [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    def tronco(n, a, b, z0, z1, c, pa=None, **k): return malla(n, [(-a[0], -a[1], z0), (a[0], -a[1], z0), (a[0], a[1], z0), (-a[0], a[1], z0), (-b[0], -b[1], z1), (b[0], -b[1], z1), (b[0], b[1], z1), (-b[0], b[1], z1)], CB, c, pa, **k)
    # riel ovalado con durmientes
    n = 96; an = [2 * math.pi * i / n for i in range(n)]; nor = lambda a: np.array((math.cos(a) / RX, math.sin(a) / RY)) / np.hypot(math.cos(a) / RX, math.sin(a) / RY); pt = lambda a, d: np.array((RX * math.cos(a), RY * math.sin(a))) + d * nor(a)
    for d0 in (-.27, .27): malla('riel', [(*pt(a, d0 + e), z) for a in an for e, z in ((-.035, .04), (.035, .04), (.035, .13), (-.035, .13))], [(4 * i + j, 4 * i + (j + 1) % 4, 4 * ((i + 1) % n) + (j + 1) % 4, 4 * ((i + 1) % n) + j) for i in range(n) for j in range(4)], (150, 134, 122), borde=.03)
    for i in range(26): a = 2 * math.pi * i / 26; o = tronco('dur', (.42, .075), (.42, .075), -.02, .05, (122, 74, 42), borde=.03); v = nor(a); o.location = (*pt(a, 0), 0); o.rotation_euler = (0, 0, math.atan2(v[1], v[0]))
    ca = bpy.data.objects.new('carro', None); s.collection.objects.link(ca); tronco('caja', (.40, .26), (.58, .40), .30, .92, (196, 74, 44), ca); tronco('filo', (.63, .45), (.63, .45), .88, .98, (236, 196, 130), ca); tronco('base', (.46, .24), (.46, .24), .22, .32, (92, 66, 52), ca)
    def rueda(x, y): k = 18; v = [(x + .15 * math.cos(2 * math.pi * i / k), y + e, .20 + .15 * math.sin(2 * math.pi * i / k)) for e in (-.04, .04) for i in range(k)]; malla('rueda', v, [tuple(range(k)), tuple(range(k, 2 * k))] + [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)], (84, 74, 72), ca, .035)
    [rueda(x, y) for x in (-.28, .28) for y in (-.27, .27)]; g = np.random.default_rng(5)
    for x, y, z, e in ((-.33, -.1, 1.02, .22), (.0, -.14, 1.08, .25), (.33, -.08, 1.02, .21), (-.16, .14, 1.1, .22), (.2, .14, 1.12, .22), (.02, .02, 1.26, .20)):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=e, location=(0, 0, 0)); o = bpy.context.object; v = [np.array(w.co) * g.uniform(.82, 1.15) for w in o.data.vertices]; f = [tuple(p.vertices) for p in o.data.polygons]; bpy.data.objects.remove(o); o = malla('oro', v, f, (255, 190, 30), ca, .035); o.location = (x, y, z)
    # sombra de Pepa sobre el piso
    k = 40; sb = malla('sombra', [(1.35 * math.cos(2 * math.pi * i / k), .62 * math.sin(2 * math.pi * i / k), .0) for i in range(k)], [tuple(range(k))], (60, 34, 20), borde=0); mt = bpy.data.materials.new('so'); mt.use_nodes = True; t_ = mt.node_tree; t_.nodes.clear(); o_, m_, e_, a_ = [t_.nodes.new('ShaderNode' + x) for x in ('OutputMaterial', 'MixShader', 'Emission', 'BsdfTransparent')]; e_.inputs[0].default_value = (*V.lin((60, 34, 20)), 1); m_.inputs[0].default_value = .45; t_.links.new(a_.outputs[0], m_.inputs[1]); t_.links.new(e_.outputs[0], m_.inputs[2]); t_.links.new(m_.outputs[0], o_.inputs[0]); sb.data.materials[0] = mt
    def pone(t):
        a = aplaste(t); y = alto(t); g = math.radians(giro(t)); r.rotation_euler = (0, .035 * math.sin(math.pi * t), g); r.location = (0, 0, y); r.scale = (1 - a * .6, 1 - a * .6, 1 + a); arriba.rotation_euler = (0, .05 * math.sin(math.pi * t + .5), .06 * math.sin(math.pi * t)); v = min(1., y); k = sm(4.9, 5.2, t) * (1 - sm(8.6, 8.9, t))
        bi.rotation_euler = (0, .10 * com(t) + .55 * v, 0); bd.rotation_euler = (0, -.10 * com(t) - .55 * v - k * (.62 + .30 * math.sin((t - 4.9) * 4 * math.pi)), 0); sb.scale = [1 - .35 * v] * 3
        w = carro(t); v2 = nor(w); ca.location = (*pt(w, 0), .10 + .012 * math.sin(t * 40)); ca.rotation_euler = (0, .02 * math.sin(t * 31), math.atan2(v2[1], v2[0]) - math.pi / 2)
        pa = any(abs(t - b) < .06 for b in (1.2, 2.75, 5.0, 6.2, 7.5)); tex.image = IM['blink' if pa else 'open', 'D']
    d = sys.argv[1]; os.makedirs(d, exist_ok=True); L = [int(float(x) * DPS) for x in sys.argv[3].split(',')] if sys.argv[2] == 'ver' else range(int(sys.argv[2]), int(DUR * DPS), int(sys.argv[3])); s.render.threads_mode = 'FIXED'; s.render.threads = 4 if sys.argv[2] == 'ver' else 1
    for f in L: pone(f / DPS); s.render.filepath = os.path.join(d, f'{f:04d}.png'); bpy.ops.render.render(write_still=True)
if __name__ == '__main__' and sys.argv[1] == 'armar':
    import cv2, subprocess, movimiento as Mo, banda as Ba, audio_reel as AR, pepa_viva as Vv
    d, sal = sys.argv[2:4]; a = cv2.imread(Ba.D + '/../backgrounds/mina_sanjuan.png')[..., ::-1]; k = H * 1.05 / a.shape[0]; a = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC); p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', sal + '.v.mp4'], stdin=subprocess.PIPE); piso = 1530
    for f in range(int(DUR * 24)):
        t = f / 24; g = t // (1 / 12) / 12; x = (a.shape[1] - W) / 2 + 30 * math.sin(t * .5); y = (a.shape[0] - H) / 2; fr = cv2.getRectSubPix(a, (W, H), (x + W / 2, y + H / 2)).astype(np.float32); im = cv2.cvtColor(cv2.imread(f'{d}/{f // 2:04d}.png', -1), cv2.COLOR_BGRA2RGBA); z = np.zeros((H, W, 4), np.uint8); z[Y0:Y0 + HP] = im; Vv.sobre(fr, Vv.pre(z))
        for q in (-190, 190): Vv.polvo(fr, W / 2 + q, piso, (g - SALTO - VUELO) / .6, 1.7, 40 + (q > 0))
        fr = Mo.golpe(fr.clip(0, 255).astype(np.uint8), t, [SALTO + VUELO]); p.stdin.write(Mo.cierre(fr, t, DUR, W / 2, 1090).tobytes())
    p.stdin.close(); p.wait(); ev = [(.95, 'whoosh'), (2.6, 'whoosh'), (SALTO, 'boing'), (SALTO + .3, 'whoosh'), (SALTO + VUELO, 'caida'), (5.1, 'campanita'), (6.1, 'whoosh')] + [(x / 2 + .25, 'tic') for x in range(4, 17)]; m, _, _ = Ba.pista(ev, DUR, fondos=[(0, 'mina_')]); AR.guardar_wav(sal + '.wav', m)
    subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', sal + '.v.mp4', '-i', sal + '.wav', '-c:v', 'copy', '-af', 'loudnorm=I=-15:TP=-1.5:LRA=9', '-ar', '44100', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', sal]); [os.remove(sal + x) for x in ('.v.mp4', '.wav')]
