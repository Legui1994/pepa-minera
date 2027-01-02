"""Pepa estudiante: poses fijas para carruseles con la Pepa 3D aprobada, en ángulos y con accesorios nuevos.
  BLENDER_PY pipeline/pepa_estudia.py CARPETA [pose,pose] [alto]     PNG sin fondo, uno por pose
Reglas: el diseño no cambia (los accesorios se suman); nunca un solo dedo hacia arriba; sin viento."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bpy
import pepa_3d as P3, actua_3d as A, boca_es as Bo
from pepa_3d import V, v3, nz, rot, matriz, malla, color, vacio, cil, bola, sdf, torno, lee_textura, INK, CREMA, ORO, TEAL, ROJO_M, PLATA, FUENTE, SC
from PIL import Image, ImageDraw, ImageFont
ft = lambda z: ImageFont.truetype(FUENTE, z)
MADERA, NOCHE, CIELO = (186, 122, 66), (38, 62, 84), (150, 206, 214)

def caja(e, w, h, p, c, cen=(0, 0, 0), tex=None, borde=.035, n='caja'):   # caja con dibujo opcional en la cara +z
    cx, cy, cz = cen; w, h, p = w / 2, h / 2, p / 2
    q = [(cx + x, cy + y, cz + z) for z in (-p, p) for x, y in ((-w, -h), (w, -h), (w, h), (-w, h))]
    malla(q, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], n, [color(c)], borde, suave=False, padre=e)
    if tex is not None:
        o = malla([(cx - w * .94, cy - h * .94, cz + p + .012), (cx + w * .94, cy - h * .94, cz + p + .012), (cx + w * .94, cy + h * .94, cz + p + .012), (cx - w * .94, cy + h * .94, cz + p + .012)], [(0, 1, 2, 3)], n + 'tex', [lee_textura(n + 'tex', np.array(tex))], 0, suave=False, padre=e)
        u = o.data.uv_layers.new(); [setattr(u.data[l.index], 'uv', ((0, 0), (1, 0), (1, 1), (0, 1))[l.vertex_index]) for l in o.data.loops]
def tubo(e, P, r, c, n='tubo', borde=.03): q, t = V.tubo([tuple(map(float, x)) for x in P], r, 10); return malla(q, t, n, [color(c)], borde, padre=e)
def rbox(e, w, h, p, r, c, cen, n, borde=.04):   # caja redondeada, en unidades
    b = np.array((w, h, p)) * 50 - r * 100
    f = lambda P: np.linalg.norm(np.maximum(np.abs(P) - b, 0), axis=-1) + np.minimum(np.max(np.abs(P) - b, -1), 0) - r * 100
    m = np.array((w, h, p)) * 50 + 6; q, t = sdf(f, tuple(-m), tuple(m), 2.4); return malla(q / 100 + np.array(cen), t, n, [color(c, (.70, .64, .62))], borde, padre=e)

def mochila(pepa):   # va en la espalda; las correas siguen la forma del cuerpo
    e = vacio('mochila', pepa.t); y0, z0 = 2.28, -1.06
    rbox(e, 1.36, 1.62, .78, .26, TEAL, (.10, y0, z0), 'bolso'); rbox(e, 1.00, .70, .30, .13, ORO, (.10, y0 - .36, z0 - .42), 'bolsillo', .034)
    rbox(e, 1.30, .50, .60, .20, (24, 104, 100), (.10, y0 + .62, z0 - .12), 'tapa', .034)
    rbox(e, .20, .30, .08, .035, CREMA, (.10, y0 + .34, z0 - .46), 'hebilla', .026); cil((-.18, y0 - .30, z0 - .585), (.38, y0 - .30, z0 - .585), .022, .022, 'cierre', INK, e, 8, 0)
    tubo(e, [(-.10, y0 + .82, z0 + .05), (-.08, y0 + 1.0, z0 + .05), (.10, y0 + 1.07, z0 + .05), (.28, y0 + 1.0, z0 + .05), (.30, y0 + .82, z0 + .05)], .045, (176, 92, 40), 'manija')
    for x, c, h in ((-.62, CREMA, 1.10), ):   # plano enrollado que asoma
        cil((x, y0 - .25, z0 - .02), (x - .12, y0 + h, z0 - .02), .125, .125, 'plano', c, e, 20); cil((x - .055, y0 + .50, z0 - .02), (x - .07, y0 + .64, z0 - .02), .137, .137, 'cinta', ROJO_M, e, 20, .02)
    cil((.76, y0 - .3, z0), (.86, y0 + .86, z0), .055, .055, 'lapiz', (240, 176, 40), e, 8, .026); cil((.86, y0 + .86, z0), (.88, y0 + 1.05, z0), .055, .008, 'punta', (240, 214, 170), e, 8, .024)
    dep = bpy.context.evaluated_depsgraph_get(); cu = next(o for o in pepa.t.children if o.name.startswith('cuerpo') and o.type == 'MESH' and len(o.data.materials) >= 2); 
    for l in (-1, 1):
        P = []   # rodea el hombro por el costado: nunca pasa por la cara
        for y, z in ((3.00, -.62), (3.00, -.25), (2.90, .06), (2.70, .24), (2.42, .30), (2.14, .24), (1.92, .06), (1.80, -.25), (1.74, -.62)):
            ok, loc, *_ = cu.ray_cast((l * 5., -z, y), (-l, 0, 0)); P.append(((loc[0] if ok else l * .8) + l * .03, y, z))
        P = np.array(P); from scipy.interpolate import splprep, splev; tk, _ = splprep(P.T, s=.004, k=3); tubo(e, np.array(splev(np.linspace(0, 1, 40), tk)).T, .072, (176, 92, 40), 'correa', .032)
    return e
def birrete(pepa):   # apoyado arriba del casco, un poco ladeado
    e = vacio('birrete', pepa.t); torno([(.02, -.02), (.50, -.02), (.46, .24), (.02, .24)], 'copa', NOCHE, e, .035); k = .78
    malla([(x * k, y, z * k) for y in (.24, .31) for x, z in ((0, -1), (1, 0), (0, 1), (-1, 0))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], 'tabla', [color((52, 84, 110), (.66, .66, .72))], .04, suave=False, padre=e)
    o = bola(ORO, .06, e); o.location = P3.Bl((0, .35, 0)); tubo(e, [(0, .35, 0), (.30, .355, .28), (.40, .33, .39), (.42, .16, .42), (.42, -.02, .42)], .024, ORO, 'cordon', .018); cil((.42, -.02, .42), (.42, -.28, .42), .045, .085, 'borla', ORO, e, 12, .024); return e
def diploma():
    e = vacio('diploma'); cil((0, -.62, 0), (0, .62, 0), .135, .135, 'rollo', (252, 240, 208), e, 24); [cil((0, y, 0), (0, y + s * .012, 0), .085, .085, 'espiral', (214, 178, 120), e, 20, .014) for y, s in ((.62, 1), (-.62, -1))]
    cil((0, .20, 0), (0, .36, 0), .150, .150, 'cinta', ROJO_M, e, 24, .024); o = bola(ROJO_M, .085, e); o.location = P3.Bl((0, .28, .16)); [malla([(-.02 * s, .27, .17), (.20 * s, .06, .20), (.16 * s, -.04, .20), (.06 * s, .02, .20), (-.06 * s, .24, .18)], [(0, 1, 2, 3, 4)], 'tira', [color(ROJO_M)], .022, suave=False, padre=e) for s in (1, -1)]; return e
def teodolito():   # equipo de topografía sobre trípode; mira a +z y el ojo se pone atrás
    e = vacio('teodolito'); h = 2.10
    for a in (90, 210, 330): x, z = math.cos(math.radians(a)), math.sin(math.radians(a)); cil((x * .14, h, z * .14), (x * .86, .12, z * .86), .062, .046, 'pata', MADERA, e, 12, .03); cil((x * .86, .12, z * .86), (x * .92, -.02, z * .92), .046, .012, 'regaton', PLATA, e, 10, .024); cil((x * .50, h * .52, z * .50), (x * .55, h * .45, z * .55), .078, .078, 'abrazadera', ROJO_M, e, 12, .022)
    cil((0, h - .02, 0), (0, h + .08, 0), .24, .24, 'plato', PLATA, e); cil((0, h + .08, 0), (0, h + .22, 0), .17, .17, 'base', NOCHE, e)
    im = Image.new('RGB', (300, 200), (182, 226, 196)); d = ImageDraw.Draw(im); [d.text((150, y), t, font=ft(62), fill=INK, anchor='mm') for y, t in ((58, 'N 31°'), (140, '3.200 m'))]
    rbox(e, .58, .30, .42, .07, ORO, (0, h + .36, 0), 'cuerpo_t', .036)
    for s in (-1, 1): rbox(e, .12, .62, .36, .05, ORO, (s * .25, h + .74, 0), 'horqueta', .034)
    cil((0, h + .80, -.40), (0, h + .80, .34), .115, .150, 'anteojo', CREMA, e, 24, .034); cil((0, h + .80, .34), (0, h + .80, .50), .175, .185, 'objetivo', NOCHE, e, 24, .03); cil((0, h + .80, .505), (0, h + .80, .515), .13, .13, 'lente', CIELO, e, 24, .012); cil((0, h + .80, -.52), (0, h + .80, -.40), .095, .080, 'ocular', NOCHE, e, 20, .026)
    tubo(e, [(-.25, h + 1.04, 0), (-.20, h + 1.20, 0), (0, h + 1.25, 0), (.20, h + 1.20, 0), (.25, h + 1.04, 0)], .04, NOCHE, 'asa', .024); return e
def handy():   # radio de mina
    e = vacio('handy'); im = Image.new('RGB', (300, 480), (232, 168, 26)); d = ImageDraw.Draw(im); d.rounded_rectangle((40, 40, 260, 150), 16, fill=(182, 226, 196), outline=INK, width=9); d.text((150, 96), 'MINA', font=ft(70), fill=INK, anchor='mm'); [d.line((60, y, 240, y), fill=INK, width=13) for y in range(210, 350, 32)]; [d.ellipse((x - 26, 392, x + 26, 444), fill=c, outline=INK, width=8) for x, c in ((86, ROJO_M), (214, TEAL))]
    caja(e, .46, .84, .22, (232, 168, 26), (0, .32, 0), im, n='handy'); cil((-.14, .74, 0), (-.14, 1.36, 0), .042, .030, 'antena', NOCHE, e, 12, .026); cil((.12, .74, 0), (.12, .84, 0), .06, .06, 'perilla', NOCHE, e, 12, .024); return e
def tablet():   # un brazo robot y la curva que controla
    e = vacio('tablet'); im = Image.new('RGB', (900, 640), (24, 60, 78)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((36, 30, 300, 140), 30, fill=TEAL); d.text((168, 86), 'IA', font=ft(96), fill=CREMA, anchor='mm')
    d.rectangle((70, 540, 330, 590), fill=(200, 206, 204), outline=CREMA, width=6); d.line([(200, 540), (150, 370), (330, 250), (440, 330)], fill=(255, 190, 30), width=44, joint='curve'); [d.ellipse((x - 34, y - 34, x + 34, y + 34), fill=CREMA, outline=(255, 190, 30), width=9) for x, y in ((200, 530), (150, 370), (330, 250))]; d.line([(440, 330), (400, 392)], fill=CREMA, width=20); d.line([(440, 330), (488, 388)], fill=CREMA, width=20)
    for i, h in enumerate((90, 150, 130, 220, 300)): d.rounded_rectangle((560 + i * 62, 560 - h, 606 + i * 62, 560), 8, fill=(255, 190, 30) if i == 4 else (112, 196, 188))
    d.line([(570, 430), (650, 350), (715, 376), (780, 270), (850, 190)], fill=(238, 96, 70), width=14, joint='curve'); caja(e, 1.36, .98, .10, NOCHE, (0, 0, 0), im, n='tablet'); return e
def calendario(mes='FEBRERO', dia='2', n='calen', z=350, zm=128):
    e = vacio(n); im = Image.new('RGB', (640, 720), (254, 246, 224)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 640, 190), fill=ROJO_M); d.text((320, 100), mes, font=ft(zm), fill=CREMA, anchor='mm'); d.text((320, 252), 'ÚLTIMO DÍA', font=ft(88), fill=ROJO_M, anchor='mm'); d.text((320, 452), dia, font=ft(z), fill=INK, anchor='mm')
    caja(e, 1.16, 1.30, .12, CREMA, (0, 0, 0), im, n=n); [tubo(e, [(x, .60, .07), (x, .74, .07), (x, .76, 0), (x, .70, -.07)], .03, PLATA, 'argolla', .02) for x in (-.36, 0, .36)]; return e
def lupa():
    e = vacio('lupa'); an = np.linspace(0, 2 * math.pi, 48); tubo(e, [(.42 * math.cos(a), 1.02 + .42 * math.sin(a), 0) for a in an], .055, ORO, 'aro', .034); cil((0, -.36, 0), (0, .50, 0), .085, .065, 'mango', (150, 78, 38), e, 16); cil((0, .46, 0), (0, .60, 0), .09, .09, 'virola', PLATA, e, 16, .024)
    tubo(e, [(.29 * math.cos(a), 1.02 + .29 * math.sin(a), .02) for a in np.radians(np.linspace(105, 165, 12))], .024, (255, 255, 246), 'brillo', 0); return e
def rollo():   # plano enrollado, a medio abrir
    e = vacio('rollo'); cil((0, -.70, 0), (0, .70, 0), .12, .12, 'rollo', (92, 158, 196), e, 24); [cil((0, y, 0), (0, y + s * .012, 0), .075, .075, 'espiral', CREMA, e, 20, .014) for y, s in ((.70, 1), (-.70, -1))]; cil((0, -.06, 0), (0, .06, 0), .134, .134, 'cinta', CREMA, e, 24, .02); return e
# --- oficios (30/12): diario de avisos, cajón, cuchara de albañil, llave, notebook y planilla ---
def diario():
    e = vacio('diario'); im = Image.new('RGB', (900, 1100), (250, 240, 214)); d = ImageDraw.Draw(im); d.text((450, 118), 'TRABAJOS', font=ft(142), fill=INK, anchor='mm'); [d.line((44, y, 856, y), fill=INK, width=9) for y in (218, 236)]
    for i, (x, y, c) in enumerate(((48, 270, ORO), (466, 270, (150, 206, 214)), (48, 670, (150, 206, 214)), (466, 670, (240, 150, 110)))):
        d.rounded_rectangle((x, y, x + 386, y + 366), 18, outline=INK, width=9, fill=c if i in (0, 3) else None); d.rounded_rectangle((x + 34, y + 36, x + 270, y + 92), 10, fill=INK); [d.line((x + 36, y + k, x + 350 - (k * 7 % 90), y + k), fill=(120, 104, 84) if i not in (0, 3) else INK, width=15) for k in range(142, 330, 46)]
    d.ellipse((430, 640, 880, 1066), outline=ROJO_M, width=24); caja(e, 1.44, 1.76, .10, (250, 240, 214), (0, 0, 0), im, n='diario'); caja(e, 1.40, 1.70, .05, (226, 212, 180), (.07, -.05, -.09), None, .03, 'hojas'); return e
def cajon():   # caja de almacén con latas y botellas
    e = vacio('cajon'); im = Image.new('RGB', (900, 560), (206, 150, 88)); d = ImageDraw.Draw(im); [d.line((0, y, 900, y + 4), fill=(182, 126, 68), width=7) for y in (150, 410)]; d.rounded_rectangle((250, 130, 650, 430), 26, fill=CREMA, outline=INK, width=12); d.text((450, 284), 'YERBA', font=ft(98), fill=ROJO_M, anchor='mm')
    caja(e, 1.50, .92, .92, (206, 150, 88), (0, 0, 0), im, n='cajon')
    for x, z, r, h, c in ((-.48, .10, .17, .34, ROJO_M), (-.10, .16, .17, .28, TEAL), (.24, -.12, .15, .50, ORO), (.52, .12, .16, .32, (92, 158, 196)), (-.28, -.24, .15, .46, (240, 150, 110))): cil((x, .40, z), (x, .46 + h, z), r, r, 'lata', c, e, 20, .03); cil((x, .46 + h, z), (x, .49 + h, z), r * .86, r * .86, 'tapa', PLATA, e, 20, .02)
    return e
def cuchara():   # cuchara de albañil con mezcla
    e = vacio('cuchara'); cil((0, -.34, 0), (0, .34, 0), .085, .075, 'mango', MADERA, e, 16); cil((0, .34, 0), (0, .44, 0), .09, .09, 'virola', ORO, e, 16, .024); tubo(e, [(0, .42, 0), (0, .60, .02), (0, .70, .12), (0, .82, .12)], .045, PLATA, 'cuello', .026)
    a = [(-.10, .78), (.10, .78), (.40, 1.02), (0, 1.72), (-.40, 1.02)]; n = len(a); malla([(x, y, z) for z in (.09, .15) for x, y in a], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], 'hoja', [color((196, 206, 208))], .036, suave=False, padre=e)
    for x, y, r in ((-.10, 1.04, .17), (.12, 1.06, .15), (.01, 1.22, .15)): o = bola((168, 160, 148), r, e); o.location = P3.Bl((x, y, .20))
    return e
def llave():   # llave francesa grande
    e = vacio('llave'); rbox(e, .20, 1.30, .13, .05, PLATA, (0, .20, 0), 'cabo'); rbox(e, .11, .74, .16, .045, ROJO_M, (0, .10, 0), 'grip', .02); f = lambda P: np.minimum(np.maximum(np.maximum(np.linalg.norm((P - np.array((0, 104., 0))) * (1, 1, 0), axis=-1) - 32, np.abs(P[..., 2]) - 9), -np.max(np.abs((P - np.array((0, 132., 0))) * (1, .62, 0)) - np.array((13, 16, 1e3)), -1)), 1e3)
    q, t = sdf(f, (-44, 60, -18), (44, 146, 18), 1.8); malla(q / 100, t, 'boca', [color(PLATA)], .036, padre=e); cil((-.12, .80, .02), (.12, .80, .02), .075, .075, 'rosca', ORO, e, 14, .024); return e
def notebook():
    e = vacio('notebook'); im = Image.new('RGB', (900, 600), (22, 54, 70)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 900, 74), fill=(52, 96, 112)); [d.ellipse((x, 22, x + 32, 54), fill=c) for x, c in ((30, ROJO_M), (80, ORO), (130, TEAL))]
    for y, L in ((130, ((40, 200, ORO), (260, 330, CREMA))), (210, ((100, 300, (150, 206, 214)), (430, 160, (240, 150, 110)))), (290, ((100, 180, CREMA), (310, 360, ORO))), (370, ((160, 330, (240, 150, 110)),)), (450, ((100, 140, ORO), (270, 280, (150, 206, 214)))), (530, ((40, 220, CREMA),))): [d.rounded_rectangle((x, y - 18, x + w, y + 18), 14, fill=c) for x, w, c in L]
    caja(e, 1.46, .98, .09, (200, 208, 208), (0, .50, 0), im, n='note'); b = vacio('base', e); b.matrix_basis = matriz(rot('x', 62), v3(0, 0, .02), 1); tc = Image.new('RGB', (900, 560), (178, 188, 190)); d = ImageDraw.Draw(tc); [d.rounded_rectangle((50 + i * 82, 50 + j * 78, 118 + i * 82, 112 + j * 78), 10, fill=(44, 60, 70)) for i in range(10) for j in range(4)]; d.rounded_rectangle((310, 390, 590, 530), 16, fill=(150, 162, 166), outline=INK, width=6)
    caja(b, 1.46, .90, .09, (178, 188, 190), (0, -.45, 0), tc, n='tecl'); return e
def planilla():
    e = vacio('planilla'); im = Image.new('RGB', (760, 960), (254, 248, 230)); d = ImageDraw.Draw(im); d.rounded_rectangle((90, 110, 670, 200), 20, fill=TEAL); d.text((380, 157), 'SERVICIOS', font=ft(74), fill=CREMA, anchor='mm')
    for i, y in enumerate(range(290, 900, 122)): d.rounded_rectangle((70, y - 36, 142, y + 36), 12, outline=INK, width=10); d.line((190, y, 660 - i * 47 % 150, y), fill=(140, 124, 100), width=20); (i < 4) and d.line([(82, y), (104, y + 26), (152, y - 42)], fill=ROJO_M, width=20, joint='curve')
    caja(e, 1.18, 1.52, .10, MADERA, (0, 0, -.02), None, .035, 'tabla'); caja(e, 1.04, 1.34, .04, CREMA, (0, -.04, .06), im, .02, 'hoja'); rbox(e, .46, .20, .14, .05, PLATA, (0, .70, .09), 'clip', .03); return e
# --- AUH y Verano Tech (30/12): calendario de marzo, libreta, celular, avioncito, joystick y robotito ---
def marzo(): return calendario('MARZO', '31', 'marzo', 330, 150)
def libreta():
    e = vacio('libreta'); im = Image.new('RGB', (720, 940), TEAL); d = ImageDraw.Draw(im); d.rounded_rectangle((44, 40, 676, 900), 30, outline=CREMA, width=12); d.text((360, 150), 'LIBRETA', font=ft(128), fill=CREMA, anchor='mm'); d.text((360, 280), 'AUH', font=ft(150), fill=ORO, anchor='mm')
    d.ellipse((190, 400, 530, 740), fill=CREMA, outline=INK, width=12); d.rounded_rectangle((322, 450, 398, 690), 10, fill=ROJO_M); d.rounded_rectangle((240, 532, 480, 608), 10, fill=ROJO_M); [d.rounded_rectangle((150, y, 570, y + 24), 10, fill=CREMA) for y in (782, 830)]
    caja(e, 1.12, 1.46, .16, (252, 242, 214), (.03, 0, -.02), None, .035, 'hojas'); caja(e, 1.14, 1.50, .05, TEAL, (0, 0, .09), im, .03, 'libreta'); return e
def reloj():   # despertador; las agujas marcan las 10
    e = vacio('reloj'); gira = matriz(rot('x', 90), v3(0, 0, 0), 1)
    def disco(P, n, c, b=.035): o = torno(P, n, c, e, b); o.matrix_basis = gira @ o.matrix_basis
    disco([(.02, -.17), (.66, -.17), (.76, -.10), (.76, .10), (.68, .17), (.02, .17)], 'caja_r', ROJO_M); disco([(.02, .165), (.60, .165), (.60, .20), (.02, .20)], 'cara_r', CREMA, .02)
    for i in range(12): a = math.radians(30 * i); L = .11 if i % 3 == 0 else .06; r = .50; q = np.array([math.sin(a), math.cos(a), 0]); tubo(e, [q * (r - L / 2) + v3(0, 0, .215), q * (r + L / 2) + v3(0, 0, .215)], .022, INK, f'm{i}', 0)
    for h, L, g in ((-60, .28, .042), (0, .42, .032)): a = math.radians(h); tubo(e, [(0, 0, .235), (math.sin(a) * L, math.cos(a) * L, .235)], g, INK, f'ag{h}', 0)
    tubo(e, [(0, 0, .21), (0, 0, .27)], .06, ROJO_M, 'eje', 0)
    for s in (-1, 1): tubo(e, [(s * .40, -.62, 0), (s * .56, -.90, 0)], .07, PLATA, f'pata{s}'); o = torno([(.02, .20), (.16, .17), (.24, .08), (.27, 0), (.02, 0)], f'camp{s}', ORO, e, .03); o.matrix_basis = matriz(rot('z', -s * 32), v3(s * .43, .74, 0), 1) @ o.matrix_basis
    tubo(e, [(-.16, .98, 0), (-.12, 1.14, 0), (.12, 1.14, 0), (.16, .98, 0)], .045, PLATA, 'manija'); return e
def copa():   # copa de brindis
    e = vacio('copa'); torno([(.02, -.50), (.28, -.50), (.28, -.45), (.05, -.41), (.04, -.02), (.09, .10), (.02, .10)], 'pie', (222, 236, 232), e, .028)
    torno([(.02, .10), (.09, .10), (.17, .30), (.205, .62), (.20, .80), (.02, .80)], 'sidra', (252, 226, 128), e, .028); torno([(.02, .80), (.20, .80), (.185, 1.0), (.02, 1.0)], 'borde', (232, 244, 240), e, .028)
    for x, y in ((-.07, .34), (.05, .46), (-.04, .60), (.08, .68), (-.09, .72)): cil((x, y, .21), (x, y, .225), .022, .022, 'burbuja', (255, 255, 246), e, 12, 0)
    for a in (-32, 0, 32): q = v3(math.sin(math.radians(a)), math.cos(math.radians(a)), 0); tubo(e, [q * .16 + v3(0, 1.02, 0), q * .30 + v3(0, 1.02, 0)], .022, ORO, 'chispa', .018)
    return e
def guia():   # la guía en PDF «Tu primer CV minero», como librito
    e = vacio('guia'); im = Image.new('RGB', (720, 940), (38, 88, 128)); d = ImageDraw.Draw(im); d.polygon([(0, 700), (170, 520), (290, 640), (470, 450), (720, 690), (720, 940), (0, 940)], fill=(186, 104, 60)); d.polygon([(400, 524), (470, 450), (548, 524), (500, 512), (462, 540)], fill=CREMA)
    d.text((360, 130), 'TU PRIMER', font=ft(116), fill=CREMA, anchor='mm', stroke_width=9, stroke_fill=INK); d.text((360, 330), 'CV', font=ft(300), fill=ORO, anchor='mm', stroke_width=14, stroke_fill=INK)
    caja(e, 1.12, 1.46, .16, (252, 242, 214), (.03, 0, -.02), None, .035, 'hojas'); caja(e, 1.14, 1.50, .05, (38, 88, 128), (0, 0, .09), im, .03, 'guia'); return e
def celu():
    e = vacio('celu'); im = Image.new('RGB', (560, 1040), (246, 240, 222)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 560, 190), fill=(34, 92, 150)); d.text((280, 100), 'HIJOS', font=ft(128), fill=CREMA, anchor='mm')
    for i, y in enumerate((290, 470, 650)): d.rounded_rectangle((44, y - 66, 516, y + 66), 26, fill=(255, 255, 248), outline=INK, width=9); d.ellipse((70, y - 40, 150, y + 40), fill=TEAL, outline=INK, width=8); d.line([(90, y), (106, y + 18), (134, y - 18)], fill=CREMA, width=13, joint='curve'); d.rounded_rectangle((180, y - 14, 470 - i * 44, y + 14), 10, fill=(120, 132, 140))
    d.rounded_rectangle((80, 800, 480, 930), 40, fill=ORO, outline=INK, width=10); d.text((280, 866), 'SUBIR', font=ft(90), fill=INK, anchor='mm'); rbox(e, .84, 1.46, .13, .06, NOCHE, (0, 0, 0), 'celu_c'); caja(e, .74, 1.32, .03, NOCHE, (0, 0, .065), im, 0, 'celu'); return e
def avion():   # avioncito de aeromodelismo; la trompa mira a +x
    e = vacio('avion'); torno([(.03, -.66), (.10, -.62), (.17, -.10), (.19, .30), (.15, .52), (.03, .56)], 'fuse', ROJO_M, e, .034); f = e.children[-1]; f.matrix_basis = matriz(rot('z', -90), v3(0, 0, 0), 1) @ f.matrix_basis
    ala = lambda P, y, g, n, c=ORO: malla([(x, y + k, z) for k in (-g, g) for x, z in P], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], n, [color(c)], .034, suave=False, padre=e)
    ala([(-.06, -1.02), (.24, -1.02), (.30, 1.02), (-.06, 1.02)], .10, .035, 'ala'); ala([(-.62, -.38), (-.40, -.32), (-.40, .32), (-.62, .38)], .04, .028, 'cola'); malla([(x, y, z) for z in (-.03, .03) for x, y in ((-.62, .04), (-.34, .08), (-.52, .42), (-.66, .42))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], 'timon', [color(ORO)], .034, suave=False, padre=e)
    cil((.54, 0, 0), (.64, 0, 0), .06, .04, 'eje', NOCHE, e, 14, .022); malla([(.62, y, z) for y, z in ((-.40, -.07), (-.40, .07), (.40, .07), (.40, -.07))] + [(.65, y, z) for y, z in ((-.40, -.07), (-.40, .07), (.40, .07), (.40, -.07))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], 'helice', [color(CREMA)], .03, suave=False, padre=e); o = bola(CIELO, .13, e); o.location = P3.Bl((.16, .19, 0)); return e
def joystick():
    e = vacio('joystick'); rbox(e, 1.36, .62, .24, .11, NOCHE, (0, 0, 0), 'pad'); [rbox(e, .42, .74, .26, .12, NOCHE, (s * .52, -.12, 0), 'puno') for s in (-1, 1)]; [rbox(e, w, h, .08, .03, CREMA, (-.40, .06, .14), 'cruz', .022) for w, h in ((.30, .10), (.10, .30))]
    for x, y, c in ((.40, .17, ORO), (.40, -.05, ROJO_M), (.29, .06, TEAL), (.51, .06, CIELO)): cil((x, y, .12), (x, y, .19), .062, .062, 'boton', c, e, 16, .02)
    [cil((s * .15, -.12, .11), (s * .15, -.12, .22), .09, .10, 'palanca', (90, 104, 112), e, 18, .024) for s in (-1, 1)]; return e
def robot():   # robotito amigo, saluda con pinza
    e = vacio('robot'); im = Image.new('RGB', (800, 520), (24, 60, 78)); d = ImageDraw.Draw(im); [d.ellipse((x - 78, 120, x + 78, 276), fill=(150, 236, 226)) for x in (230, 570)]; [d.ellipse((x - 26, 146, x + 26, 198), fill=(255, 255, 250)) for x in (258, 598)]; d.arc((270, 250, 530, 440), 15, 165, fill=(150, 236, 226), width=26)
    for s in (-1, 1): cil((s * .30, .20, 0), (s * .30, .58, 0), .09, .09, 'pierna', PLATA, e, 14, .028); rbox(e, .46, .26, .60, .11, NOCHE, (s * .30, .13, .06), 'pie', .034)
    rbox(e, 1.06, .92, .74, .16, TEAL, (0, 1.00, 0), 'torso'); rbox(e, .62, .40, .08, .05, CREMA, (0, 1.04, .38), 'panel', .026); [cil((x, 1.04, .41), (x, 1.04, .47), .07, .07, 'luz', c, e, 16, .02) for x, c in ((-.18, ROJO_M), (0, ORO), (.18, (112, 196, 120)))]
    cil((0, 1.44, 0), (0, 1.60, 0), .16, .16, 'cuello', PLATA, e, 18, .028); rbox(e, 1.30, .92, .84, .20, ORO, (0, 2.04, 0), 'cabeza'); caja(e, 1.02, .66, .04, NOCHE, (0, 2.03, .42), im, .024, 'cara'); [cil((s * .65, 2.04, 0), (s * .78, 2.04, 0), .17, .15, 'oreja', ROJO_M, e, 18, .028) for s in (-1, 1)]
    cil((0, 2.50, 0), (0, 2.84, 0), .035, .035, 'antena', PLATA, e, 10, .024); o = bola(ROJO_M, .12, e); o.location = P3.Bl((0, 2.92, 0))
    for P, s in (([(-.54, 1.26, 0), (-.84, 1.10, .06), (-.92, .78, .16)], -1), ([(.54, 1.26, 0), (.88, 1.32, .06), (1.04, 1.74, .10)], 1)):
        tubo(e, P, .085, PLATA, 'brazo'); x, y, z = P[-1]; k = s; o = bola(NOCHE, .13, e); o.location = P3.Bl((x, y, z)); [tubo(e, [(x, y + k * .06, z), (x + u * .17, y + k * .18, z), (x + u * .13, y + k * .36, z)], .06, ORO, 'pinza', .026) for u in (-1, 1)]
    return e
# --- Tarjetas (1/1/2027): tarjeta con banda, candado y celular con una llamada sospechosa ---
def tarjeta():
    e = vacio('tarjeta'); im = Image.new('RGB', (1140, 720), (38, 88, 128)); d = ImageDraw.Draw(im); d.ellipse((560, -260, 1400, 580), fill=(52, 112, 156)); d.ellipse((760, -330, 1500, 410), fill=(70, 134, 178))
    d.rounded_rectangle((90, 230, 290, 380), 26, fill=ORO, outline=INK, width=12); [d.line(l, fill=INK, width=9) for l in ((90, 305, 160, 305), (220, 305, 290, 305), (160, 230, 160, 380), (220, 230, 220, 380))]
    d.text((80, 110), 'TARJETA', font=ft(104), fill=CREMA, anchor='lm'); [d.ellipse((90 + 62 * i + 46 * (i // 4), 470, 130 + 62 * i + 46 * (i // 4), 510), fill=CREMA) for i in range(12)]; d.rounded_rectangle((90, 590, 480, 630), 14, fill=(182, 206, 222)); d.polygon([(880, 670), (960, 540), (1000, 600), (1020, 575), (1080, 670)], fill=ORO, outline=INK, width=9)
    caja(e, 1.72, 1.10, .07, (38, 88, 128), (0, 0, 0), im, .035, 'tarj'); return e
def candado():
    e = vacio('candado'); A_ = [(math.cos(math.radians(a)) * .32, .52 + math.sin(math.radians(a)) * .32, 0) for a in range(0, 181, 15)]; tubo(e, [(.32, .20, 0)] + A_ + [(-.32, .20, 0)], .085, PLATA, 'arco', .035)
    rbox(e, 1.06, .86, .40, .12, TEAL, (0, -.10, 0), 'cuerpo_c'); rbox(e, .84, .10, .44, .03, ORO, (0, .17, 0), 'banda1', .02); rbox(e, .84, .10, .44, .03, ORO, (0, -.38, 0), 'banda2', .02); cil((0, -.05, .20), (0, -.05, .235), .10, .10, 'ojo', INK, e, 18, 0); caja(e, .08, .22, .03, INK, (0, -.16, .22), None, 0, 'ranura'); return e
def llamada():
    e = vacio('llamada'); im = Image.new('RGB', (560, 1040), (44, 52, 78)); d = ImageDraw.Draw(im); d.text((280, 130), 'LLAMADA', font=ft(84), fill=CREMA, anchor='mm'); d.ellipse((130, 230, 430, 530), fill=ORO, outline=INK, width=12); d.text((280, 384), '?', font=ft(250), fill=INK, anchor='mm'); d.text((280, 640), 'BANCO', font=ft(124), fill=CREMA, anchor='mm')
    for x, c in ((150, ROJO_M), (410, (70, 160, 96))): d.ellipse((x - 92, 770, x + 92, 954), fill=c, outline=INK, width=11); d.arc((x - 48, 838, x + 48, 920), 200, 340, fill=CREMA, width=30)
    rbox(e, .84, 1.46, .13, .06, NOCHE, (0, 0, 0), 'llam_c'); caja(e, .74, 1.32, .03, NOCHE, (0, 0, .065), im, 0, 'llam'); return e
# --- Motos (1/1/2027): bolso de reparto y casco de moto ---
def bolso():
    e = vacio('bolso'); im = Image.new('RGB', (900, 820), ROJO_M); d = ImageDraw.Draw(im); d.rectangle((0, 0, 900, 150), fill=(150, 34, 36)); d.line((0, 150, 900, 150), fill=INK, width=12); d.rounded_rectangle((370, 105, 530, 205), 22, fill=ORO, outline=INK, width=11); d.text((450, 400), 'REPARTO', font=ft(150), fill=CREMA, anchor='mm'); d.rounded_rectangle((120, 560, 780, 620), 20, fill=ORO); d.rounded_rectangle((120, 670, 780, 700), 14, fill=CREMA)
    caja(e, 1.34, 1.22, .74, ROJO_M, (0, 0, 0), im, .04, 'bolso_c'); tubo(e, [(-.34, .58, 0), (-.30, .86, 0), (0, .96, 0), (.30, .86, 0), (.34, .58, 0)], .065, NOCHE, 'manija_b'); return e
def casco_moto():
    e = vacio('casco_moto'); torno([(.60, -.46), (.68, -.30), (.70, 0), (.62, .30), (.44, .52), (.22, .63), (.02, .66), (.02, -.46)], 'calota', ROJO_M, e, .036)
    f = [(a, y) for y in (-.20, .22) for a in range(-52, 53, 8)]; n = len(f) // 2; R = lambda y: .735 if y < 0 else .69; malla([(math.sin(math.radians(a)) * R(y), y, math.cos(math.radians(a)) * R(y)) for a, y in f], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], 'visor', [color((150, 206, 220))], .034, suave=False, padre=e)
    torno([(.58, -.50), (.66, -.50), (.69, -.42), (.60, -.42)], 'goma', NOCHE, e, .025); tubo(e, [(0, .64, .14), (0, .55, .42), (0, .36, .62)], .06, CREMA, 'franja', .015); return e
# --- Cursos cortos (2/1/2027): notebook y cucharón ---
def compu_curso():
    e = vacio('compu_curso'); im = Image.new('RGB', (1000, 680), (238, 246, 240)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 1000, 130), fill=(40, 116, 104)); d.text((500, 66), 'MI CURSO', font=ft(92), fill=CREMA, anchor='mm'); d.ellipse((90, 220, 350, 480), fill=ORO, outline=INK, width=16); d.line((150, 350, 205, 410, 300, 290), fill=INK, width=34, joint='curve')
    for y in (260, 330, 400): d.rounded_rectangle((430, y, 900, y + 30), 14, fill=(150, 166, 170))
    d.rounded_rectangle((90, 550, 910, 610), 30, fill=CREMA, outline=INK, width=10); d.rounded_rectangle((100, 560, 760, 600), 20, fill=(100, 180, 104))
    caja(e, 1.56, 1.06, .09, NOCHE, (0, .56, 0), None, .05, 'tapa_n'); caja(e, 1.40, .90, .02, CREMA, (0, .57, .055), im, .0, 'pant_n'); caja(e, 1.60, .09, .74, (176, 184, 190), (0, 0, .36), None, .04, 'base_n'); return e
def cucharon():
    e = vacio('cucharon'); tubo(e, [(0, -.60, 0), (0, .2, 0), (0, .98, .02)], .07, (176, 184, 190), 'mango_c'); tubo(e, [(0, -.62, 0), (0, -.1, 0)], .10, ROJO_M, 'puno_c')
    g = vacio('taza_c', e); g.location = (0, 0, 0); torno([(.02, .92), (.24, .96), (.38, 1.10), (.42, 1.30), (.36, 1.30), (.32, 1.14), (.02, 1.02)], 'taza', (176, 184, 190), e, .034); return e
# --- 2/1/2027: linterna, maletín y bandeja de comida ---
def linterna():
    e = vacio('linterna'); torno([(.02, -.52), (.15, -.52), (.15, .30), (.02, .30)], 'mango_l', ROJO_M, e, .032); torno([(.15, .28), (.18, .34), (.31, .62), (.31, .76), (.02, .76)], 'cabeza_l', NOCHE, e, .034); torno([(.02, .74), (.27, .74), (.27, .80), (.02, .82)], 'vidrio_l', (255, 236, 150), e, .024); torno([(.155, -.44), (.18, -.44), (.18, -.34), (.155, -.34)], 'aro_l', ORO, e, .018); return e
def maletin():
    e = vacio('maletin'); im = Image.new('RGB', (1000, 680), (150, 86, 46)); d = ImageDraw.Draw(im); d.rectangle((0, 210, 1000, 228), fill=INK); d.rectangle((0, 0, 1000, 210), fill=(176, 104, 56)); [d.rounded_rectangle((x, 160, x + 120, 290), 20, fill=ORO, outline=INK, width=12) for x in (150, 730)]; d.rounded_rectangle((320, 350, 680, 560), 20, fill=CREMA, outline=INK, width=12); d.text((500, 455), 'PYME', font=ft(120), fill=INK, anchor='mm')
    caja(e, 1.50, 1.02, .44, (150, 86, 46), (0, -.62, 0), im, .04, 'maletin_c'); tubo(e, [(-.30, -.12, 0), (-.28, .06, 0), (0, .12, 0), (.28, .06, 0), (.30, -.12, 0)], .07, NOCHE, 'asa_m'); return e
def vianda():
    e = vacio('vianda'); caja(e, 1.66, .10, .96, (222, 122, 46), (0, .05, 0), None, .04, 'bandeja_v')
    def pone(P, n, c, x, z, b=.03): g = vacio(n + '_g', e); g.location = P3.Bl((x, .10, z)) if hasattr(P3, 'Bl') else (x, -z, .10); torno(P, n, c, g, b)
    pone([(.02, 0), (.20, 0), (.38, .30), (.36, .32), (.02, .26)], 'plato_v', CREMA, -.36, .10); pone([(.02, .28), (.33, .29), (.26, .38), (.02, .44)], 'guiso_v', (196, 96, 44), -.36, .10); pone([(.02, 0), (.13, 0), (.15, .46), (.02, .46)], 'vaso_v', CIELO, .22, -.05); pone([(.02, 0), (.15, .03), (.18, .14), (.13, .27), (.02, .30)], 'fruta_v', ROJO_M, .56, .14); return e
# --- Serie «La alcancía de Pepa»: chanchito, frasco, moneda, almohada, balde y celular con gráfico ---
ROSA = (240, 150, 158)
def chancho():
    e = vacio('chancho'); el_ = lambda P, c, r: np.sqrt((((P - np.array(c)) / np.array(r)) ** 2).sum(-1)) * min(r) - min(r)
    q, t = sdf(lambda P: el_(P, (0, 0, 0), (66, 50, 48)), (-74, -58, -56), (74, 58, 56), 3.); malla(q / 100, t, 'cuerpo_ch', [color(ROSA)], .036, padre=e)
    cil((-.56, .02, .30), (-.74, .02, .42), .19, .19, 'hocico', (226, 116, 128), e); [cil((-.755 + dx, .04, .40 + dz), (-.775 + dx, .04, .42 + dz), .035, .035, 'nariz', INK, e, 12, 0) for dx, dz in ((-.03, -.07), (.05, .06))]
    [cil((x, -.38, z), (x, -.66, z), .13, .12, 'pata', (226, 116, 128), e, 20) for x in (-.34, .34) for z in (-.16, .22)]; [cil((x, .36, .18), (x - .10, .66, .22), .15, .02, 'oreja', (226, 116, 128), e, 16) for x in (-.40, -.12)]
    o = bola(INK, .055, e, 0); o.location = P3.Bl((-.34, .16, .45)); torno([(.02, .46), (.30, .46), (.30, .52), (.02, .52)], 'ranura', (226, 116, 128), e, .018, 20); g = vacio('mon_g', e); g.location = P3.Bl((.06, .74, 0)); cil((0, 0, -.05), (0, 0, .05), .25, .25, 'mon_ch', ORO, g, 28); return e
def frasco():
    e = vacio('frasco'); torno([(.02, -.62), (.44, -.62), (.50, -.54), (.50, .06), (.02, .06)], 'monedas_f', ORO, e, .034); torno([(.02, .05), (.50, .05), (.50, .34), (.40, .48), (.02, .48)], 'vidrio_f', (206, 232, 234), e, .034); torno([(.02, .48), (.44, .48), (.44, .66), (.02, .66)], 'tapa_f', TEAL, e, .034)
    im = Image.new('RGB', (620, 300), CREMA); d = ImageDraw.Draw(im); d.rectangle((0, 0, 619, 299), outline=INK, width=16); d.text((310, 150), 'AHORRO', font=ft(140), fill=INK, anchor='mm'); caja(e, .74, .34, .03, CREMA, (0, -.24, .50), im, .016, 'etiq_f'); [cil((x, y, .49), (x, y, .52), .085, .085, 'mf', (255, 220, 110), e, 18, .014) for x, y in ((-.26, .02), (0, .05), (.26, .01))]; return e
def moneda():
    e = vacio('moneda'); cil((0, 0, -.07), (0, 0, .07), .66, .66, 'canto_m', ORO, e, 44); im = Image.new('RGB', (900, 900), (255, 212, 84)); d = ImageDraw.Draw(im); d.text((450, 440), '$', font=ft(700), fill=(150, 88, 20), anchor='mm'); cil((0, 0, .07), (0, 0, .085), .54, .54, 'cara_m', (255, 212, 84), e, 44, .012)
    caja(e, .66, .66, .012, (255, 212, 84), (0, 0, .094), im, 0, 'signo_m'); return e
def almohada():
    e = vacio('almohada'); im = Image.new('RGB', (1000, 680), (250, 250, 244)); d = ImageDraw.Draw(im); [d.ellipse((x - 34, y - 34, x + 34, y + 34), fill=ORO, outline=INK, width=9) for x, y in ((150, 150), (850, 150), (150, 530), (850, 530))]; d.text((500, 340), 'Zzz', font=ft(300), fill=(58, 92, 150), anchor='mm'); rbox(e, 1.50, 1.02, .36, .16, (250, 250, 244), (0, 0, 0), 'alm_c'); caja(e, 1.10, .72, .02, (250, 250, 244), (0, 0, .185), im, 0, 'alm'); return e
def balde():
    e = vacio('balde'); torno([(.02, -.92), (.40, -.92), (.54, -.14), (.02, -.14)], 'balde_c', (38, 92, 140), e, .034); torno([(.50, -.20), (.58, -.20), (.58, -.10), (.50, -.10)], 'aro_bl', PLATA, e, .024); tubo(e, [(-.52, -.18, 0), (-.34, .06, 0), (0, .14, 0), (.34, .06, 0), (.52, -.18, 0)], .035, PLATA, 'asa_bl', .018); [cil((x, -.10, z), (x, -.02, z + .03), .15, .15, 'mb', ORO, e, 20, .02) for x, z in ((-.24, .10), (.06, .16), (.28, .02))]; [cil((x, y, .52), (x, y, .56), .09, .09, 'fuga', ORO, e, 18, .016) for x, y in ((.02, -.50), (-.16, -.74))]; return e
def celu_inv():
    e = vacio('celu_inv'); im = Image.new('RGB', (560, 1040), (246, 240, 222)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 560, 180), fill=TEAL); d.text((280, 96), 'MI PLAN', font=ft(106), fill=CREMA, anchor='mm'); d.line([(50, 540), (160, 440), (270, 490), (390, 340), (510, 250)], fill=INK, width=40, joint='curve'); d.line([(50, 540), (160, 440), (270, 490), (390, 340), (510, 250)], fill=(70, 160, 96), width=22, joint='curve')
    for y, c, w in ((640, ORO, 430), (770, (214, 222, 220), 340), (900, (214, 222, 220), 400)): d.rounded_rectangle((60, y - 46, 60 + w, y + 46), 26, fill=c, outline=INK, width=9)
    rbox(e, .84, 1.46, .13, .06, NOCHE, (0, 0, 0), 'ci_c'); caja(e, .74, 1.32, .03, NOCHE, (0, 0, .065), im, 0, 'ci'); return e
def enero6(): return calendario('ENERO', '6', 'enero6')
MANO = dict(chancho=chancho, frasco=frasco, moneda=moneda, almohada=almohada, balde=balde, celu_inv=celu_inv, enero6=enero6, linterna=linterna, maletin=maletin, vianda=vianda, compu_curso=compu_curso, cucharon=cucharon, bolso=bolso, casco_moto=casco_moto, tarjeta=tarjeta, candado=candado, llamada=llamada, diploma=diploma, handy=handy, tablet=tablet, calendario=calendario, lupa=lupa, rollo=rollo, diario=diario, cajon=cajon, cuchara=cuchara, llave=llave, notebook=notebook, planilla=planilla, marzo=marzo, lib_auh=libreta, celu=celu, guia=guia, reloj=reloj, copa=copa, avion=avion, joystick=joystick); SUELO = dict(teodolito=teodolito, robot=robot); CUERPO = dict(mochila=mochila, birrete=birrete)

# ---------- poses ----------
def se(i=None, d=None, **x):
    e = {}
    for l, n in (('i', i), ('d', d)):
        if n is None: continue
        g = A.G[n] if isinstance(n, str) else n; g = A.esp(g) if l == 'd' else g; e.update(dict(zip([q + l for q in 'm a n g p'.split()] + ['sigue_' + l], [np.array(v, float) if not isinstance(v, (str, int, float)) else v for v in g])))
    return {**e, **x}
F = Bo.F; ALE = dict(boca=Bo.FELIZ, ceja=(.7, .7))
def paso(ph, a=1.): e = A.anda(ph, a); e.pop('_br'); return e
def POSES():
    return dict(
        ahorra=se(((-1.74, 2.00, 1.12), (.1, .9, .1), (.7, 0, -.6), 'agarra', (-1, -.6, .3), 1), 'saluda', giro=-14, **ALE, mira=(-.2, 0), chancho=('i', (.02, 1, -.02), (-.06, .06, 1), .60, .92, (-.16, 0, .02))),
        frasco=se(((-1.74, 2.00, 1.12), (.1, .9, .1), (.7, 0, -.6), 'agarra', (-1, -.6, .3), 1), 'saluda', giro=-14, **ALE, mira=(-.2, 0), frasco=('i', (.02, 1, -.02), (-.06, .06, 1), .56, .94, (-.14, 0, .02))),
        moneda=se(((-1.74, 2.00, 1.12), (.1, .9, .1), (.7, 0, -.6), 'agarra', (-1, -.6, .3), 1), 'saluda', giro=-14, **ALE, mira=(-.2, .05), moneda=('i', (.04, 1, -.02), (-.08, .06, 1), .62, .98, (-.12, 0, .02))),
        almohada=se(((-1.74, 2.00, 1.12), (.1, .9, .1), (.7, 0, -.6), 'agarra', (-1, -.6, .3), 1), 'saluda', giro=-14, boca=F['o'], ceja=(.6, .9), mira=(-.4, .05), almohada=('i', (.02, 1, -.02), (-.06, .06, 1), .30, .88, (-.20, 0, .02))),
        balde=se(((-1.74, 2.00, 1.12), (.1, .9, .1), (.7, 0, -.6), 'agarra', (-1, -.6, .3), 1), 'saluda', giro=-14, boca=F['o'], ceja=(1.2, 1.2), pupila=.9, mira=(-.4, -.25), balde=('i', (.02, 1, -.02), (-.08, .06, 1), -.14, .96, (-.06, 0, .05))),
        inversora=se(((-1.74, 2.00, 1.12), (.1, .9, .1), (.7, 0, -.6), 'agarra', (-1, -.6, .3), 1), 'saluda', giro=-14, **ALE, mira=(-.2, .05), celu_inv=('i', (-.04, 1, -.05), (-.06, .08, 1), .56, 1.0, (-.14, 0, .04))),
        alumbra=se(((-1.72, 2.12, 1.12), (.1, .9, .1), (.7, 0, -.6), 'agarra', (-1, -.6, .3), 1), 'saluda', giro=-14, boca=F['o'], ceja=(1.2, 1.2), pupila=.9, mira=(-.5, .25), linterna=('i', (-.72, .62, .30), (.3, 0, 1), .16, 1.05)),
        negocia=se(((-1.72, 1.92, 1.05), (.1, .9, .1), (.7, 0, -.6), 'agarra', (-1, -.6, .3), 1), 'saluda', giro=-14, **ALE, mira=(-.1, .05), maletin=('i', (.02, 1, -.02), (-.10, .04, 1), 0, .84, (-.06, 0, .05))),
        sirve=se(((-1.70, 1.78, 1.12), (.1, .9, .1), (.7, 0, -.6), 'agarra', (-1, -.6, .3), 1), 'saluda', giro=-14, **ALE, mira=(-.25, 0), vianda=('i', (.03, 1, .16), (-.08, -.16, 1), .14, .92, (-.16, 0, .05))),
        compu=se(((-1.62, 1.86, 1.12), (.1, .9, .1), (.7, 0, -.6), 'agarra', (-1, -.6, .3), 1), 'saluda', giro=-14, **ALE, mira=(-.2, .05), compu_curso=('i', (.03, 1, -.05), (-.10, .08, 1), .10, .92, (-.16, 0, .02))),
        cocinera=se(((-1.74, 2.30, .90), (-.2, 1, .1), (.5, 0, -.8), 'agarra', (-1, -.5, .2), 1), 'cintura', giro=16, boca=F['i'], ceja=(.7, .9), mira=(-.35, .05), cucharon=('i', (-.22, 1, .04), (.1, 0, 1), .30, 1.05)),
        reparte=se(((-1.74, 2.06, 1.12), (.1, .9, .1), (.7, 0, -.6), 'agarra', (-1, -.6, .3), 1), 'saluda', giro=-16, **ALE, mira=(-.15, .05), bolso=('i', (.02, 1, -.04), (-.12, .06, 1), .52, .96, (-.14, 0, .02))),
        motera=se(((-1.64, 1.96, 1.10), (.1, .9, .1), (.7, 0, -.6), 'agarra', (-1, -.6, .3), 1), 'cintura', giro=18, boca=F['i'], ceja=(.6, .8), mira=(-.3, 0), casco_moto=('i', (-.06, 1, -.04), (.22, .04, 1), .66, .92, (-.20, 0, .02))),
        tarjeta=se(((-1.66, 2.06, 1.10), (.1, .9, .1), (.7, 0, -.6), 'agarra', (-1, -.6, .3), 1), ((-1.20, 3.10, .55), (.45, .9, .1), (.1, -.1, -1), 'abierta', (-1, -.3, .1), 1), giro=-12, boca=F['o'], ceja=(1.4, 1.4), pupila=.82, mira=(-.5, .1), tarjeta=('i', (-.14, 1, -.06), (-.05, .06, 1), .50, .96, (-.12, 0, .04))),
        paga=se(((-1.72, 2.30, 1.05), (.1, .9, .1), (.7, 0, -.6), 'agarra', (-1, -.6, .3), .8), 'cintura', giro=18, **ALE, mira=(-.3, .1), tarjeta=('i', (-.20, 1, -.06), (-.05, .06, 1), .50, .86, (-.16, 0, .04))),
        candado=se(((-1.62, 1.96, 1.10), (.1, .9, .1), (.7, 0, -.6), 'agarra', (-1, -.6, .3), 1), 'cintura', giro=-20, boca=Bo.FELIZ, ceja=(.3, .9), mira=(-.1, .05), candado=('i', (-.06, 1, -.04), (.05, .04, 1), .58, 1.12, (-.20, 0, .02))),
        llamada=se(((-1.60, 1.90, 1.08), (.1, .9, .1), (.7, 0, -.6), 'agarra', (-1, -.6, .3), 1), 'cintura', giro=14, boca=F['u'], ceja=(-.2, 1.3), mira=(-.75, .05), inclina=-3, llamada=('i', (-.10, 1, -.08), (-.05, .08, 1), .74, 1.14, (-.18, 0, .06))),
        mochilera=se('saluda', 'suelta', giro=-32, mochila=1, **ALE, **{**paso(.02, .9)}, mira=(.1, .1)),
        camina=se('suelta', 'suelta', giro=-62, mochila=1, **ALE, **paso(.03, 1.1)),
        radio=se(((-1.16, 1.98, 1.02), (.18, 1, .1), (.5, 0, .85), 'agarra', (-1, -.5, .4), .3), 'cintura', giro=24, boca=F['a'], ceja=(.5, .5), mira=(-.2, 0), handy=('i', (-.22, 1, 0), (.45, .1, 1), .12, 1.0)),
        topografa=se('suelta', ((-.50, 1.98, 1.30), (.2, .6, .8), (0, 0, 1), 'punio', (-1, -.5, .2), 1), giro=68, x=-.75, inclina=7, boca=Bo.F['i'], par=(1., 1.), ceja=(.3, .9), mira=(.2, .1), teodolito=((1.02, 0, .30), 90, 1.13)),
        ia=se(((-1.02, 1.36, 1.15), (.1, .8, .1), (.7, 0, -.6), 'agarra', (-1, -.6, .3), 1), 'presenta', giro=-18, **ALE, mira=(-.5, -.3), tablet=('i', (-.10, 1, -.16), (-.05, .16, 1), .52, 1.12, (-.22, 0, .04))),
        fecha6=se(((-1.50, 1.78, .95), (.25, 1, 0), (.9, 0, .3), 'agarra', (-1, -.6, .3), 0), 'cintura', giro=16, boca=F['o'], ceja=(1., 1.), mira=(-.5, .1), enero6=('i', (-.05, 1, -.05), (.14, .02, 1), .72, 1.08, (-.16, 0, .02))),
        fecha=se(((-1.50, 1.78, .95), (.25, 1, 0), (.9, 0, .3), 'agarra', (-1, -.6, .3), 0), 'cintura', giro=16, boca=F['o'], ceja=(1., 1.), mira=(-.5, .1), calendario=('i', (-.05, 1, -.05), (.14, .02, 1), .72, 1.08, (-.16, 0, .02))),
        asombro=se(((-1.20, 3.16, .55), (.45, .9, .1), (.1, -.1, -1), 'abierta', (-1, -.3, .1), 1), ((-1.20, 3.16, .55), (.45, .9, .1), (.1, -.1, -1), 'abierta', (-1, -.3, .1), 1), giro=0, boca=F['o'], ceja=(1.5, 1.5), pupila=.8, inclina=-4),
        espaldas=se('suelta', 'arriba', giro=142, mochila=1, boca=Bo.FELIZ, gira_t=-14),
        lupa=se(((-1.12, 1.86, 1.15), (.12, 1, 0), (.2, 0, -1), 'agarra', (-1, -.6, .3), .3), 'cintura', giro=-26, boca=F['u'], ceja=(.2, 1.3), mira=(-.7, .1), inclina=5, lupa=('i', (-.10, 1, 0), (.1, 0, 1), .05, 1.05)),
        diario=se(((-1.42, 1.74, 1.05), (.25, 1, 0), (.9, 0, .3), 'agarra', (-1, -.6, .3), 0), 'saluda', giro=14, boca=Bo.FELIZ, ceja=(.9, .9), mira=(-.1, .05), diario=('i', (-.06, 1, -.05), (.14, .02, 1), .70, .98, (-.26, 0, .04))),
        almacen=se(((-.90, 1.00, 1.30), (.05, .15, 1), (1, 0, 0), 'abierta', (-1, -.5, -.1), 1), ((-.90, 1.00, 1.30), (.05, .15, 1), (1, 0, 0), 'abierta', (-1, -.5, -.1), 1), giro=-34, **ALE, **paso(.04, .7), mira=(-.1, 0), cajon=('raiz', (0, 1.02, 1.66), .88)),
        albanil=se(((-1.78, 2.16, .70), (-.1, 1, .1), (.5, 0, .85), 'agarra', (-1, -.5, .3), .3), 'cintura', giro=28, boca=Bo.FELIZ, ceja=(.7, .7), mira=(-.4, .2), cuchara=('i', (-.34, 1, .05), (.2, .1, 1), .05, 1.05)),
        mecanica=se(((-1.72, 2.62, .55), (-.1, 1, 0), (.4, 0, .9), 'agarra', (-1, -.5, 0), .2), 'cintura', giro=-38, boca=F['e'], ceja=(.3, .9), mira=(.1, .1), llave=('i', (-.38, 1, 0), (.3, 0, 1), .02, 1.15)),
        sistemas=se(((-.98, 1.36, 1.18), (.1, .8, .1), (.7, 0, -.6), 'agarra', (-1, -.6, .3), 1), 'presenta', giro=20, boca=F['a'], ceja=(.6, 1.0), mira=(-.4, -.2), notebook=('i', (-.06, 1, -.10), (-.05, .16, 1), .10, 1.0, (-.34, 0, .06))),
        jefa=se(((-1.20, 1.56, 1.15), (.1, .9, .1), (.7, 0, -.6), 'agarra', (-1, -.6, .3), 1), 'cintura', giro=-22, boca=F['i'], ceja=(.4, 1.1), mira=(-.5, -.1), planilla=('i', (-.08, 1, -.12), (-.05, .12, 1), .55, 1.0, (-.24, 0, .04))),
        plazo=se(((-1.50, 1.78, .95), (.25, 1, 0), (.9, 0, .3), 'agarra', (-1, -.6, .3), 0), 'saluda', giro=12, **ALE, mira=(-.2, .1), marzo=('i', (-.05, 1, -.05), (.14, .02, 1), .76, 1.12, (-.22, 0, .02))),
        carnet=se(((-1.24, 1.66, 1.10), (.1, .9, .1), (.7, 0, -.6), 'agarra', (-1, -.6, .3), 1), 'presenta', giro=-24, boca=F['a'], ceja=(.6, .9), mira=(-.4, 0), lib_auh=('i', (-.10, 1, -.08), (-.05, .08, 1), .58, 1.0, (-.22, 0, .04))),
        reloj=se(((-1.62, 2.02, 1.10), (.1, .9, .1), (.7, 0, -.6), 'agarra', (-1, -.6, .3), 1), 'presenta', giro=-14, boca=F['o'], ceja=(1., 1.), mira=(-.45, .1), reloj=('i', (-.08, 1, -.04), (-.05, .04, 1), .86, 1.0, (-.20, 0, .02))),
        brinda=se(((-1.86, 2.62, .60), (-.2, 1, 0), (.4, 0, -.9), 'agarra', (-1, -.5, 0), .2), 'cintura', giro=16, boca=Bo.FELIZ, ceja=(.8, .8), mira=(-.35, .3), copa=('i', (-.18, 1, 0), (0, 0, 1), .10, 1.22)),
        espera=se(((-1.86, 2.62, .60), (-.2, 1, 0), (.4, 0, -.9), 'agarra', (-1, -.5, 0), .2), 'cintura', giro=16, boca=F['i'], ceja=(.9, .5), mira=(-.6, .05), copa=('i', (-.18, 1, 0), (0, 0, 1), .10, 1.22)),
        guia=se(((-1.62, 2.10, 1.10), (.1, .9, .1), (.7, 0, -.6), 'agarra', (-1, -.6, .3), 1), 'saluda', giro=-14, **ALE, mira=(-.15, .05), guia=('i', (-.10, 1, -.08), (-.05, .08, 1), .58, 1.22, (-.24, 0, .04))),
        celular=se(((-1.46, 1.66, 1.02), (.1, .9, .1), (.7, 0, -.6), 'agarra', (-1, -.6, .3), 1), 'cintura', giro=22, boca=F['i'], ceja=(.5, .8), mira=(-.5, 0), celu=('i', (-.10, 1, -.08), (-.05, .08, 1), .78, 1.08, (-.14, 0, .06))),
        festeja=se('arriba', 'arriba', giro=-12, y=.6, boca=Bo.FELIZ, feliz=1., ceja=(1., 1.), pie_i=(-.62, .60, -.25), pie_d=(.72, .75, -.35), pt_i=-28., pt_d=-34.),
        robotito=se('saluda', 'presenta', giro=10, x=-1.05, **ALE, mira=(.45, .0), robot=((1.72, 0, .10), -12, 1.02)),
        piloto=se(((-2.02, 3.16, .50), (-.2, 1, 0), (.4, 0, .9), 'agarra', (-1, -.5, 0), .2), 'cintura', giro=-30, boca=F['o'], ceja=(1., 1.), mira=(-.6, .6), avion=('i', (-.22, 1, 0), (-.35, 0, -1), .24, 1.05)),
        jugadora=se(((-.76, 1.42, 1.42), (.35, .5, .8), (.8, 0, -.3), 'agarra', (-1, -.5, .1), 1), ((-.76, 1.42, 1.42), (.35, .5, .8), (.8, 0, -.3), 'agarra', (-1, -.5, .1), 1), giro=26, boca=F['e'], ceja=(.2, .8), mira=(0, -.4), inclina=5, joystick=('raiz', (0, 1.50, 1.74), .98)),
        egresada=se(((-1.78, 3.02, .30), (-.3, 1, 0), (.4, 0, -1), 'agarra', (-1, -.5, 0), .1), 'arriba', giro=14, birrete=1, y=.55, boca=Bo.FELIZ, feliz=1., ceja=(.9, .9), diploma=('i', (-.55, 1, 0), (0, 0, 1), .10, 1.12), pie_i=(-.62, .55, -.25), pie_d=(.72, .70, -.35), pt_i=-28., pt_d=-34.))

def saluda(t):   # tapa animada: ciclo de 2 s (saluda, rebota apenas y pestañea); empieza y termina igual
    e = dict(POSES()[os.environ.get('TAPA', 'mochilera')]); h = 'd' if any(e.get(q) for q in ('diario', 'marzo', 'linterna', 'maletin', 'vianda', 'chancho', 'frasco', 'moneda', 'almohada', 'balde', 'celu_inv')) else 'i'; o = 'i' if h == 'd' else 'd'; w = 2 * math.pi * t; e.get('robot') and e.update(robot=(e['robot'][0], -12 + 9 * math.sin(w), e['robot'][2])); e['m' + h] = e['m' + h] + v3(.15 * math.sin(2 * w), .03 * math.cos(2 * w), 0); e['a' + h] = e['a' + h] + v3(.42 * math.sin(2 * w - .7), 0, 0); b = math.cos(w); e['aplaste'] = .012 * b; e['baja'] = e.get('baja', 0) - .03 + .03 * b; e['ladea'] = e.get('ladea', 0) + 1.6 * math.sin(w); e['m' + o] = e['m' + o] + v3(0, .03 * b, .05 * math.sin(w)); e['par'] = (A.parpado(t % 2, (1.35,)),) * 2; return e
if __name__ == '__main__':
    d = sys.argv[1]; os.makedirs(d, exist_ok=True); alto = int(sys.argv[3]) if len(sys.argv) > 3 else 1500; Q = POSES(); L = [x for x in (sys.argv[2].split(',') if len(sys.argv) > 2 and sys.argv[2] != 'todas' else Q)]
    if L[0].startswith('anima'): i = int(L[0][5:]); Q = {f'a{f:02d}': saluda(f / 24) for f in range(i, 48, 4)}; L = list(Q)   # anima0 … anima3: un cuarto cada uno
    AL = 6.7; s, cam = V.escena(int(alto * .92), alto, AL, 3., 16); cam.location = (0, -16 * math.cos(.12), 2.75 + 16 * math.sin(.12)); cam.rotation_euler = (math.pi / 2 - .12, 0, 0); s.render.use_persistent_data = True; p = P3.Pepa(); propio = {}
    for n in L:
        e = Q[n]; an = 1.3 if e.get('robot') else .92; s.render.resolution_x = int(alto * an); s.camera.data.ortho_scale = AL * max(1, an); p.pose({k: v for k, v in e.items() if k in P3.BASE or k in ('baja', 'cadera')})
        for a in list(MANO) + list(CUERPO) + list(SUELO):
            q = e.get(a)
            if q is None and a not in propio: continue
            if a not in propio: propio[a] = CUERPO[a](p) if a in CUERPO else {**SUELO, **MANO}[a]()
            o = propio[a]; [setattr(x, 'hide_render', q is None) for x in o.children_recursive]
            if q is None: continue
            if a == 'birrete': o.matrix_basis = matriz(rot('z', 5) @ rot('x', -8), v3(-.02, 4.62, .02), 1.12)
            elif a in SUELO: o.matrix_basis = matriz(rot('y', q[1]), v3(*q[0]), q[2])
            elif a == 'mochila': pass
            elif q[0] == 'raiz': o.parent = p.r; o.matrix_basis = matriz(np.eye(3), v3(*q[1]), q[2])
            elif a in MANO:
                o.parent = p.r; h, ej, fr, sube, k = q[:5]; B, M = p.B[h]; ej = nz(np.array(ej, float)); fr = np.array(fr, float); fr = nz(fr - ej * (fr @ ej)); c = M + B @ v3(.03 if h == 'i' else -.03, .40, .165) + (np.array(q[5]) if len(q) > 5 else 0)
                R_ = rot('y', -e.get('giro', 0)) if a in ('tablet', 'calendario', 'diario', 'notebook', 'planilla', 'marzo', 'lib_auh', 'celu', 'guia', 'reloj', 'copa', 'tarjeta', 'candado', 'llamada', 'bolso', 'casco_moto', 'compu_curso', 'maletin', 'vianda', 'chancho', 'frasco', 'moneda', 'almohada', 'balde', 'celu_inv', 'enero6') else np.eye(3); o.matrix_basis = matriz(R_ @ np.stack([np.cross(ej, fr), ej, fr], 1), c + R_ @ ej * sube, k)
        s.render.filepath = f'{d}/est_{n}.png'; bpy.ops.render.render(write_still=True); print('ok', n, flush=True)
