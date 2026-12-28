"""El restaurante de Pepa: un salón ancho (3000 x 2000) hecho en 3D con la tinta y el sombreado de siempre. Tres sectores: ventana a la cordillera (540), barra (1500) y pizarrón (2460).
  b3/bin/python pipeline/restaurante_3d.py [salida.png] [porcentaje]        Texturas pintadas acá mismo; la vista de la ventana sale de runa_avenida y las lámparas de estudio_noticias."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, bpy
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import pepa_3d as P3
V = P3.V; v3 = P3.v3; INK = P3.INK; B = P3.R + 'assets/backgrounds/'; W, H, FP, D, HO, EY = 3000, 2000, 2500, 14., 894, 4.5
CR, ORO, TEAL = (244, 228, 192), (240, 180, 52), (58, 112, 110); MAD, MAD2, OSC = (134, 78, 46), (104, 58, 36), (74, 42, 28); ROJO = (196, 62, 46); ZP = -7.
def grano(a, k=5., s=1): g = np.random.default_rng(s); n = cv2.GaussianBlur(g.normal(0, 1, a.shape[:2]).astype(np.float32), (0, 0), 1.1) * 2.2 + cv2.resize(g.normal(0, 1, (a.shape[0] // 60 + 2, a.shape[1] // 60 + 2)).astype(np.float32), a.shape[1::-1], interpolation=cv2.INTER_CUBIC) * .9; return (a.astype(np.float32) + n[..., None] * k).clip(0, 255).astype(np.uint8)
def tex(n, a, som=(1, 1, 1)): p = V.TMP + n + '.png'; cv2.imwrite(p, np.asarray(a.convert('RGB') if hasattr(a, 'convert') else a)[..., ::-1]); return V.material(n, p, som=som)
def vetas(d, x0, y0, x1, y1, c, r, hor=True, n=None):   # vetas de madera a pluma
    for _ in range(n or int((x1 - x0) * (y1 - y0) / 5200) + 3):
        if hor: y = r.uniform(y0 + 4, y1 - 4); a = r.uniform(x0, x1); l = r.uniform(40, 260); d.line([(a, y), (min(x1, a + l / 2), y + r.uniform(-2, 2)), (min(x1, a + l), y)], fill=c, width=2)
        else: x = r.uniform(x0 + 4, x1 - 4); a = r.uniform(y0, y1); l = r.uniform(30, 160); d.line([(x, a), (x + r.uniform(-2, 2), min(y1, a + l / 2)), (x, min(y1, a + l))], fill=c, width=2)
def osc(c, k): return tuple(int(q * k) for q in c)
def quad(n, p, m, uv=((0, 0), (1, 0), (1, 1), (0, 1))):   # rectángulo con dibujo
    o = P3.malla(p, [(0, 1, 2, 3)], n, [m], 0, suave=False); u = o.data.uv_layers.new(); [setattr(u.data[l.index], 'uv', uv[l.vertex_index]) for l in o.data.loops]; return o
def caja(x0, x1, y0, y1, z0, z1, c, borde=.05, som=(.74, .66, .62), n='caja'):
    q = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]; f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]; return P3.malla(q, f, n, [P3.color(c, som)], borde, suave=False)
def torno(P, x, y, z, c, n='torno', borde=.04, k=28, som=(.72, .64, .60)):   # sólido de revolución: P = [(radio, alto)]
    q = [(x + r * math.cos(a), y + h, z + r * math.sin(a)) for r, h in P for a in np.linspace(0, 2 * math.pi, k, endpoint=False)]; m = len(P); f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(m - 1) for j in range(k)] + [tuple(range(k)), tuple(range((m - 1) * k, m * k))]; return P3.malla(q, f, n, [P3.color(c, som)], borde)
def pared():
    k = 110; w, h = 30 * k, 13 * k; im = Image.new('RGB', (w, h), (232, 212, 174)); d = ImageDraw.Draw(im); r = random.Random(4); Y = lambda y: h - y * k
    for i in range(-1, 62):   # empapelado: rayas suaves y rombitos
        x = i * 55; d.rectangle([x, 0, x + 26, h], fill=(226, 203, 162))
        for j in range(26): cx, cy = x + 40, j * 56 + (28 if i % 2 else 0); d.polygon([(cx, cy - 9), (cx + 6, cy), (cx, cy + 9), (cx - 6, cy)], fill=(208, 172, 118))
    d.rectangle([0, 0, w, Y(10.9)], fill=(44, 82, 84)); [d.line([(x := r.uniform(0, w), y := r.uniform(0, Y(11))), (x + 70, y + 44)], fill=(36, 70, 72), width=2) for _ in range(420)]
    def liston(y0, y1, c=MAD): d.rectangle([0, Y(y1), w, Y(y0)], fill=c, outline=INK, width=5); d.rectangle([0, Y(y1) + 5, w, Y(y1) + 11], fill=osc(c, 1.25)); vetas(d, 0, Y(y1) + 10, w, Y(y0) - 6, osc(c, .74), r)
    liston(10.55, 10.95); d.rectangle([0, Y(3.), w, Y(.45)], fill=(66, 120, 118))
    for x in range(0, w, 62): d.line([(x, Y(3.)), (x, Y(.45))], fill=(34, 72, 74), width=5); d.line([(x + 6, Y(3.)), (x + 6, Y(.45))], fill=(92, 146, 140), width=3)
    vetas(d, 0, Y(3.), w, Y(.45), (48, 96, 96), r, False, 700); liston(2.95, 3.3); liston(0, .5, MAD2)
    for _ in range(900): x, y = r.uniform(0, w), Y(3.3) - abs(r.gauss(0, 60)); d.line([(x, y), (x, y - r.uniform(12, 46))], fill=(206, 178, 132), width=2)
    quad('pared', [(-15, 0, ZP), (15, 0, ZP), (15, 13, ZP), (-15, 13, ZP)], tex('pared', grano(np.asarray(im), 4)))
def piso():   # damero crema y verde, gastado
    n = 60; k = 40; im = Image.new('RGB', (n * k, 24 * k)); d = ImageDraw.Draw(im); r = random.Random(2)
    for i in range(n):
        for j in range(24): c = (232, 210, 168) if (i + j) % 2 else (56, 102, 102); q = r.uniform(.94, 1.04); d.rectangle([i * k, j * k, i * k + k, j * k + k], fill=tuple(min(255, int(a * q)) for a in c), outline=(46, 40, 36), width=1)
    im = im.resize((n * k * 2, 24 * k * 2), Image.LANCZOS); quad('piso', [(-22, 0, 8), (22, 0, 8), (22, 0, ZP), (-22, 0, ZP)], tex('piso', grano(np.asarray(im), 5, 3), (1, 1, 1)))
def sombra_piso(x, z, a, b): q = [(x, .012, z)] + [(x + a * math.cos(t), .012, z + b * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)]; P3.malla(q, [(0, i + 1, (i + 1) % 40 + 1) for i in range(40)], 'sombra', [sombra_m()], 0, suave=False)
def sombra_m():
    if 'so' in P3.MT: return P3.MT['so']
    m = bpy.data.materials.new('so'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); o, e, t, x = [N.new('ShaderNode' + q) for q in ('OutputMaterial', 'Emission', 'BsdfTransparent', 'MixShader')]; e.inputs[0].default_value = (*V.lin((44, 26, 22)), 1); x.inputs[0].default_value = .42; L.new(t.outputs[0], x.inputs[1]); L.new(e.outputs[0], x.inputs[2]); L.new(x.outputs[0], o.inputs[0]); P3.MT['so'] = m; return m
def ventana(x, y0, y1, a):
    im = Image.open(B + 'runa_avenida.png').convert('RGB'); s = a / (y1 - y0); w = 930; h = int(w / s); im = im.crop((560, 108, 560 + w, 108 + h)); ar = np.asarray(im).astype(np.float32); ar = ar * .93 + np.array((255, 236, 200)) * .07; z = ZP + .06; quad('vista', [(x - a / 2, y0, z), (x + a / 2, y0, z), (x + a / 2, y1, z), (x - a / 2, y1, z)], tex('vista', ar.clip(0, 255).astype(np.uint8)))
    f = .26; X0, X1 = x - a / 2, x + a / 2; z1 = ZP + .32
    for q in ((X0 - f, X0 + .04, y0 - f, y1 + f), (X1 - .04, X1 + f, y0 - f, y1 + f), (X0 - f, X1 + f, y1 - .04, y1 + f), (X0 - f, X1 + f, y0 - f, y0 + .04)): caja(*q, ZP, z1, MAD)
    for u in (1 / 3, 2 / 3): caja(X0 + a * u - .07, X0 + a * u + .07, y0, y1, ZP, z1 - .1, MAD, .035)
    yy = y0 + (y1 - y0) * .70; caja(X0, X1, yy - .07, yy + .07, ZP, z1 - .08, MAD, .035); caja(X0 - .5, X1 + .5, y0 - f - .16, y0 - f + .04, ZP, ZP + .75, MAD2)
    P3.cil((X0 - .9, y1 + .5, ZP + .5), (X1 + .9, y1 + .5, ZP + .5), .08, .08, 'barral', ORO, None); [setattr(P3.bola(ORO, .17, None), 'location', P3.Bl((q, y1 + .5, ZP + .5))) for q in (X0 - .95, X1 + .95)]
    for g, xb in ((1, X0 - .72), (-1, X1 + .72)):   # cortina recogida
        n, m = 40, 26; q = []
        for i in range(m + 1):
            t = i / m; yy = y1 + .5 - t * (y1 - y0 + .9); tie = math.exp(-((t - .62) / .13) ** 2); an = (1.75 - .75 * math.sin(min(1, t / .62) * math.pi / 2) if t < .62 else 1.0 + .35 * (t - .62) / .38) * (1 - .35 * tie)
            q += [(xb + g * an * u, yy, ZP + .5 + .13 * (1 - .5 * tie) * math.sin(u * math.pi * 9)) for u in np.linspace(0, 1, n + 1)]
        P3.malla(q, [(i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j) for i in range(m) for j in range(n)], 'cortina', [P3.color(ROJO, (.70, .60, .62))], .04); yt = y1 + .5 - .62 * (y1 - y0 + .9); caja(min(xb - g * .03, xb + g * .72), max(xb - g * .03, xb + g * .72), yt - .10, yt + .10, ZP + .3, ZP + .74, ORO, .035)
def silla(x, z, g):   # de respaldo curvo, mirando a la mesa
    R = lambda p: tuple(P3.rot('y', g) @ v3(*p) + v3(x, 0, z)); c = MAD2
    [P3.cil(R((a, 0, b)), R((a * .9, 1.35, b * .9)), .06, .075, 'pata', c, None, 10, .03) for a in (-.5, .5) for b in (-.45, .45)]; q = [R((.62 * math.copysign(abs(math.cos(t)) ** .7, math.cos(t)), h, .58 * math.copysign(abs(math.sin(t)) ** .7, math.sin(t)))) for h in (1.35, 1.52) for t in np.linspace(0, 2 * math.pi, 24, endpoint=False)]; P3.malla(q, [(j, (j + 1) % 24, 24 + (j + 1) % 24, 24 + j) for j in range(24)] + [tuple(range(24)), tuple(range(24, 48))], 'asiento', [P3.color(ROJO)], .04, suave=False)
    L = [R(p) for p in ((-.52, 1.4, -.5), (-.56, 2.4, -.62), (-.40, 3.0, -.70), (0, 3.2, -.72), (.40, 3.0, -.70), (.56, 2.4, -.62), (.52, 1.4, -.5))]; q, t = V.tubo(np.array(L), .075, 10); P3.malla(q, t, 'respaldo', [P3.color(c)], .035); [P3.cil(R((a, 1.45, -.52)), R((a * 1.1, 3.02 - abs(a) * .3, -.69)), .045, .045, 'barrote', c, None, 8, .025) for a in (-.25, 0, .25)]
def mesa(x, z, cosas=1, s=1.):   # mantel a cuadros que cae en ondas
    r, h = 1.45 * s, 2.35; n = 72; C = Image.new('RGB', (1024, 1024), (250, 240, 216)); d = ImageDraw.Draw(C); [d.rectangle([i * 64, 0, i * 64 + 32, 1024], fill=(226, 120, 98)) for i in range(16)]; O = Image.new('RGB', (1024, 1024), (250, 240, 216)); e = ImageDraw.Draw(O); [e.rectangle([0, i * 64, 1024, i * 64 + 32], fill=(226, 120, 98)) for i in range(16)]; A = np.minimum(np.asarray(C).astype(int), 255) * np.asarray(O).astype(int) // 250; M = P3.MT.get('mantel') or tex('mantel', A.clip(0, 255).astype(np.uint8), (.80, .72, .70)); P3.MT['mantel'] = M
    q = [(x, h, z)]; an = np.linspace(0, 2 * math.pi, n, endpoint=False)
    for rr, yy, on in ((r * .5, h, 0), (r * .97, h, 0), (r, h - .04, 0), (r * 1.02, h - .45, .02), (r * 1.05, h - .95, .06), (r * 1.08, h - 1.3, .09)): q += [(x + (rr + on * math.cos(9 * t)) * math.cos(t), yy - (.10 * (math.cos(9 * t) + 1) if on > .08 else 0), z + (rr + on * math.cos(9 * t)) * math.sin(t)) for t in an]
    f = [(0, 1 + j, 1 + (j + 1) % n) for j in range(n)] + [(1 + i * n + j, 1 + i * n + (j + 1) % n, 1 + (i + 1) * n + (j + 1) % n, 1 + (i + 1) * n + j) for i in range(5) for j in range(n)]; o = P3.malla(q, f, 'mantel', [M], .05); u = o.data.uv_layers.new(); uv = [((p[0] - x) / 5 + .5, (p[2] - z) / 5 + .5) for p in q]
    for i in range(6): uv[1 + i * n:1 + (i + 1) * n] = [((a[0] - .5) * k + .5, (a[1] - .5) * k + .5) for a, k in ((c, 1 + (.0, .0, .0, .28, .6, .85)[i]) for c in uv[1 + i * n:1 + (i + 1) * n])]
    [setattr(u.data[l.index], 'uv', uv[l.vertex_index]) for l in o.data.loops]; P3.cil((x, 0, z), (x, h - .3, z), .16, .12, 'pie', MAD2, None); torno([(.75, 0), (.75, .10), (.2, .24)], x, 0, z, MAD2); sombra_piso(x + .3, z + .1, r * 1.35, r * 1.05)
    if cosas: plato(x - .62, h, z + .55); plato(x + .66, h, z + .5); botella(x + .06, h, z - .35, (52, 92, 60)); [copa(x + a, h, z + b) for a, b in ((-.42, -.12), (.62, -.18))]; vela(x - .12, h, z + .28)
def plato(x, y, z, r=.42): torno([(r * .55, .0), (r, .06), (r * .97, .085), (r * .6, .035)], x, y, z, (252, 246, 230), 'plato', .028)
def botella(x, y, z, c, h=1.): torno([(.15, 0), (.165, .03), (.165, .55 * h), (.14, .66 * h), (.055, .80 * h), (.055, 1.0 * h), (.07, 1.01 * h), (.07, 1.07 * h)], x, y, z, c, 'botella', .032, 20); torno([(.170, .16), (.170, .44 * h)], x, y, z, CR, 'etiqueta', .0, 20)
def copa(x, y, z): torno([(.13, 0), (.13, .02), (.02, .05), (.02, .30), (.10, .36), (.145, .48), (.12, .64)], x, y, z, (206, 226, 222), 'copa', .024, 18)
def vela(x, y, z): torno([(.13, 0), (.13, .05), (.06, .07)], x, y, z, ORO, 'pie', .024, 18); torno([(.05, .06), (.05, .34)], x, y, z, (255, 248, 228), 'vela', .022, 14); torno([(.005, .36), (.045, .43), (.03, .50), (.004, .60)], x, y, z, (255, 176, 44), 'llama', .016, 12, (1, 1, 1))
def barra():   # estantería con botellas y el mostrador
    x0, x1 = -3.0, 3.0; caja(x0 - .3, x1 + .3, 3.5, 9.7, ZP, ZP + .14, OSC, .05, (1, 1, 1)); r = random.Random(8)
    for q in ((x0 - .42, x0 - .1), (x1 + .1, x1 + .42)): caja(*q, 3.4, 9.8, ZP, ZP + 1.0, MAD)
    caja(x0 - .65, x1 + .65, 9.8, 10.15, ZP, ZP + 1.2, MAD); cols = ((52, 92, 60), (150, 62, 40), (212, 158, 60), (60, 104, 110), (110, 48, 52), (226, 206, 160))
    for i, y in enumerate((4.7, 6.35, 8.0)):
        caja(x0 - .12, x1 + .12, y - .14, y, ZP, ZP + .95, MAD); x = x0 + .35
        while x < x1 - .2:
            k = r.random()
            if i == 1 and abs(x) < 1.35: x = 1.4 if x < 1.3 else x + .1; continue
            if k < .74: botella(x, y, ZP + .55, r.choice(cols), r.uniform(1.0, 1.3)); x += r.uniform(.42, .52)
            elif k < .88: [torno([(.2, .09 * j), (.33, .07 + .09 * j)], x + .12, y, ZP + .55, (250, 240, 218), 'pila', .024, 20) for j in range(6)]; x += .8
            else: copa(x, y, ZP + .55); copa(x + .33, y, ZP + .6); x += .66
    im = Image.new('RGB', (900, 420), TEAL); d = ImageDraw.Draw(im); d.rounded_rectangle((18, 18, 882, 402), 34, outline=CR, width=12); f = lambda s: ImageFont.truetype(P3.FUENTE, s); d.text((450, 150), 'COMEDOR', font=f(150), fill=(255, 208, 70), anchor='mm', stroke_width=8, stroke_fill=INK); d.text((450, 300), 'SAN JUAN', font=f(118), fill=CR, anchor='mm', stroke_width=7, stroke_fill=INK); caja(-1.36, 1.36, 6.28, 7.64, ZP + .1, ZP + .5, MAD2); quad('cartel', [(-1.26, 6.38, ZP + .56), (1.26, 6.38, ZP + .56), (1.26, 7.54, ZP + .56), (-1.26, 7.54, ZP + .56)], tex('cartel', im))
    caja(-4.1, 4.1, 0, 2.85, -5.9, -4.6, MAD2); caja(-4.35, 4.35, 2.85, 3.1, -6.1, -4.35, MAD, .055); [caja(-3.8 + i * 1.95, -2.15 + i * 1.95, .55, 2.45, -4.6, -4.52, MAD, .04) for i in range(4)]; caja(-4.2, 4.2, 0, .3, -5.9, -4.5, OSC); sombra_piso(.4, -4.4, 4.9, .75)
    y = 3.1; torno([(.55, 0), (.6, .05), (.1, .12), (.1, .2)], -2.7, y, -5.2, (250, 240, 218)); [setattr(P3.bola(c, .19, None), 'location', P3.Bl((-2.7 + a, y + b, -5.2 + e))) for a, b, e, c in ((-.2, .3, .1, (214, 70, 50)), (.17, .3, .14, (236, 166, 48)), (0, .32, -.18, (214, 70, 50)), (0, .55, .02, (120, 156, 60)))]
    torno([(.34, 0), (.34, .06), (.30, .10), (.26, .34), (.08, .44), (.05, .52)], -3.75, y, -5.0, ORO, 'timbre'); torno([(.24, 0), (.3, .5), (.32, .5)], 3.8, y, -5.3, (196, 98, 60), 'maceta'); [P3.malla([v3(3.8, y + .5, -5.3), v3(3.8 + .3 * math.cos(a) - .07, y + 1.0, -5.3 + .3 * math.sin(a)), v3(3.8 + .62 * math.cos(a), y + 1.15 + .25 * (i % 2), -5.3 + .5 * math.sin(a)), v3(3.8 + .3 * math.cos(a) + .1, y + .86, -5.3 + .3 * math.sin(a))], [(0, 1, 2, 3)], 'hoja', [P3.color((84, 132, 70))], .03, suave=False) for i, a in enumerate(np.linspace(0, 2 * math.pi, 9, endpoint=False))]
PIZ = (2460, 610, 880, 640)   # centro y tamaño del pizarrón en la imagen, para escribir encima
def pizarron():
    k = FP / (D - ZP - .2); x = (PIZ[0] - W / 2) / k; y = EY + (HO - PIZ[1]) / k; a, h = PIZ[2] / k / 2, PIZ[3] / k / 2; f = .28; z = ZP + .2; im = Image.new('RGB', (1100, 800), (40, 66, 60)); d = ImageDraw.Draw(im, 'RGBA'); r = random.Random(1); [d.line([(p := r.uniform(-100, 1100), q := r.uniform(0, 800)), (p + r.uniform(80, 340), q + r.uniform(-40, 40))], fill=(210, 224, 212, 13), width=r.choice((14, 26, 40))) for _ in range(90)]; im = im.filter(ImageFilter.GaussianBlur(5)); quad('pizarra', [(x - a, y - h, z), (x + a, y - h, z), (x + a, y + h, z), (x - a, y + h, z)], tex('pizarra', grano(np.asarray(im), 3)))
    for q in ((x - a - f, x - a, y - h - f, y + h + f), (x + a, x + a + f, y - h - f, y + h + f), (x - a - f, x + a + f, y + h, y + h + f), (x - a - f, x + a + f, y - h - f, y - h)): caja(*q, ZP, z + .2, MAD)
    caja(x - a * .8, x + a * .8, y - h - f - .1, y - h - f + .06, ZP, ZP + .8, MAD2); [P3.cil((x - 1 + i * .55, y - h - f + .13, ZP + .6), (x - .62 + i * .55, y - h - f + .13, ZP + .64), .06, .06, 'tiza', c, None, 10, .022) for i, c in enumerate(((250, 246, 234), (246, 206, 90), (236, 140, 120)))]; caja(x + 1.1, x + 1.75, y - h - f + .06, y - h - f + .34, ZP + .4, ZP + .7, (176, 120, 72), .03)
def cuadro(x, y, w, crop, n):
    im = Image.open(B + 'estudio_noticias.png').convert('RGB').crop(crop); h = w * im.height / im.width; caja(x - w / 2 - .14, x + w / 2 + .14, y - h / 2 - .14, y + h / 2 + .14, ZP, ZP + .14, MAD2, .04); quad(n, [(x - w / 2, y - h / 2, ZP + .2), (x + w / 2, y - h / 2, ZP + .2), (x + w / 2, y + h / 2, ZP + .2), (x - w / 2, y + h / 2, ZP + .2)], tex(n, im))
def termina(p, q):   # luz cálida, lámparas pintadas, papel
    a = cv2.imread(p)[..., ::-1].astype(np.float32); h, w = a.shape[:2]; k = w / W; Y, X = np.mgrid[0:h, 0:w].astype(np.float32) / k; L = np.zeros((h, w), np.float32)
    for x in LAMP: L += np.exp(-((X - x) / 420) ** 2 - ((Y - 640) / 620) ** 2)
    a = a * (.80 + .30 * np.clip(L, 0, 1.2))[..., None] * (1 + np.clip(L, 0, 1)[..., None] * np.array((.05, .01, -.06), np.float32)); a = a * (1 - .16 * np.clip((Y - 1650) / 350, 0, 1))[..., None]; im = Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert('RGBA'); la = lampara(); la = la.resize((int(330 * k), int(330 * k * la.height / la.width)), Image.LANCZOS)
    g = Image.new('RGBA', im.size); d = ImageDraw.Draw(g)
    for x in LAMP: d.ellipse([(x - 150) * k, 170 * k, (x + 150) * k, 420 * k], fill=(255, 226, 150, 120))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(60 * k)))
    d = ImageDraw.Draw(im)
    for i, x in enumerate(LAMP): q_ = x + (-62 if i % 2 == 0 else 62); d.line([(q_ * k, 0), (q_ * k, 120 * k)], fill=INK, width=max(2, int(17 * k))); d.line([(q_ * k, 0), (q_ * k, 116 * k)], fill=(92, 74, 60), width=max(1, int(7 * k)))
    for i, x in enumerate(LAMP): im.alpha_composite(la if i % 2 == 0 else la.transpose(Image.FLIP_LEFT_RIGHT), (int((x - 165) * k), 0))
    Image.fromarray(grano(np.asarray(im.convert('RGB')), 3.2, 9)).save(q)
LAMP = (150, 1010, 1990, 2850)
def lampara():   # la lámpara del estudio, recortada
    a = np.asarray(Image.open(B + 'estudio_noticias.png').convert('RGB'))[0:290, 80:345]; m = np.full(a.shape[:2], cv2.GC_PR_BGD, np.uint8); m[:, :8] = m[:, -4:] = cv2.GC_BGD; m[284:] = cv2.GC_BGD; P = np.array([(58, 0), (78, 0), (80, 60), (112, 82), (118, 110), (200, 136), (244, 190), (238, 205), (160, 230), (60, 275), (22, 276), (18, 240), (30, 180), (52, 130), (22, 116), (20, 70), (56, 44)]); cv2.fillPoly(m, [P], cv2.GC_PR_FGD); cv2.grabCut(a[..., ::-1].copy(), m, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK); z = np.isin(m, (1, 3)).astype(np.uint8); z = cv2.morphologyEx(z, cv2.MORPH_CLOSE, np.ones((5, 5))); n, l, st, _ = cv2.connectedComponentsWithStats(z); z = (l == 1 + st[1:, 4].argmax()).astype(np.float32); return Image.fromarray(np.dstack([a, (cv2.GaussianBlur(z, (0, 0), .8) * 255).astype(np.uint8)]))
if __name__ == '__main__':
    sal = sys.argv[1] if len(sys.argv) > 1 else B + 'comedor_sanjuan.png'; pc = int(sys.argv[2]) if len(sys.argv) > 2 else 100; s, cam = V.escena(W, H, 6., 0, 16); c = cam.data; c.type = 'PERSP'; c.lens_unit = 'MILLIMETERS'; c.sensor_fit = 'HORIZONTAL'; c.sensor_width = 36.; c.lens = FP / W * 36; c.shift_y = (HO - H / 2) / W; cam.location = (0, -D, EY); s.render.film_transparent = False; s.render.resolution_percentage = pc
    pared(); piso(); ventana(-8.05, 3.9, 8.9, 6.2); barra(); pizarron();
    for x, z in ((-8.6, -3.6), (9.6, -3.4)): mesa(x, z)
    for x, z, g in ((-10.7, -3.7, 90), (-6.5, -3.7, -90), (7.6, -3.5, 90), (11.6, -3.5, -90)): silla(x, z, g)
    s.render.filepath = V.TMP + 'salon.png'; bpy.ops.render.render(write_still=True); termina(V.TMP + 'salon.png', sal); print('ok', sal)
