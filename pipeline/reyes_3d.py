"""Poses de Pepita para «Queridos Reyes: este año no quiero juguetes». La carta y el lápiz son objetos 3D que van en la mano.
  bv/bin/python pipeline/reyes_3d.py CARPETA NOMBRE,NOMBRE   (PCT=50 para pruebas)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bpy
from PIL import Image, ImageDraw, ImageFont
import pepa_3d as P3, pepita_3d as PT, boca_es as Bo, carousel as K
v3, SG, BR, ESP = P3.v3, PT.SG, PT.BR, PT.ESP
def carta():   # hoja de cuaderno con la carta escrita; se agarra de abajo, mira a +z
    e = P3.vacio('carta'); X, Y0, Y1 = .62, -.10, 1.42; im = Image.new('RGB', (620, 760), (255, 248, 228)); d = ImageDraw.Draw(im); f = lambda k: ImageFont.truetype(K.FONTDIR + 'Inter-Black.otf', k)
    [d.line([(0, y), (620, y)], fill=(170, 200, 214), width=4) for y in range(150, 760, 74)]; d.line([(78, 0), (78, 760)], fill=(226, 120, 110), width=5); d.text((330, 82), 'Queridos Reyes:', font=f(60), fill=(54, 34, 20), anchor='mm')
    for i, w in enumerate((400, 330, 440)): y = 204 + i * 148; d.line([(110 + t * 8, y + 13 * np.sin(t * .9 + i)) for t in range(w // 8)], fill=(70, 90, 140), width=9); d.line([(96, y + 10), (120 + w, y - 12)], fill=(206, 52, 42), width=13)
    P3.malla([(x, y, z) for x in (-X, X) for y in (Y0, Y1) for z in (-.02, .02)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], 'hoja', [P3.color((255, 248, 228))], .045, suave=False, padre=e)
    o = P3.malla([(-X, Y0, .03), (X, Y0, .03), (X, Y1, .03), (-X, Y1, .03)], [(0, 1, 2, 3)], 'letra', [P3.lee_textura('carta', np.array(im))], 0, suave=False, padre=e); u = o.data.uv_layers.new(); [setattr(u.data[l.index], 'uv', ((0, 0), (1, 0), (1, 1), (0, 1))[l.vertex_index]) for l in o.data.loops]; return e
MESA_I = ((-.86, 1.46, 1.05), (.45, .15, .9), (0, 1, -.2), 'palma', (-1, -.3, .1)); ESC = ((.62, 1.52, 1.22), (-.45, .05, .8), (-.4, .6, .5), 'agarra', (1, -.3, .1)); LAP = ('d', (-.35, -.80, .30), (0, 0, 1), .10, 1.15)
AGC = ((-.62, 1.30, 1.12), (.42, .72, .30), (.4, .1, 1), 'agarra', (-1, -.4, .1)); PENSA = ((.86, 2.02, 1.16), (-.45, .85, .05), (0, .1, 1), 'punio', (1, -.5, .1)); PECHO_D = ((.66, 1.42, 1.24), (-.85, .40, .1), (0, 0, 1), 'palma', (1, -.4, .1))
POSES = dict(
    escribe=dict(giro=-10, inclina=9, mira=(.15, -.85), boca=Bo.F['i'], ceja=(.3, .3), lapiz=LAP, **SG, **BR(MESA_I, ESC)),
    muestra=dict(giro=8, boca=Bo.F['e'], ceja=(.6, .6), mira=(0, 0), libreta=('i', (.06, 1, -.12), (0, .1, 1), .02, 1.0), **SG, **BR(((-1.42, 2.02, .75), (-.30, .95, .1), (.2, 0, 1), 'agarra', (-1, -.7, 0)), PT.ABRE and ESP(PT.ABRE))),
    duda=dict(giro=-12, inclina=2, ladea=5, boca=PT.UY, ceja=(1., .1), ceja_g=(8, -4), mira=(.55, .85), **SG, **BR(MESA_I, PENSA)),
    suspira=dict(giro=30, inclina=5, boca=(.62, 0, 0, 0, 0, -.35), ceja=(.5, .5), ceja_g=(16, 16), mira=(.45, .45), par=(.86, .86), **SG, **BR(((-1.02, 1.30, .55), (.25, -.95, .1), (0, 0, 1), 'palma', (-1, -.2, -.1)), PECHO_D)),
    ofrece=dict(giro=26, inclina=9, boca=Bo.F['a'], ceja=(.5, .5), mira=(.3, -.6), **SG, **BR(PT.CINT, ((1.55, 1.75, .75), (.85, .10, .4), (0, .5, 1), 'palma', (.4, -1, 0)))),
    oye=dict(giro=42, inclina=-4, boca=PT.OH, ceja=(1.1, 1.1), pupila=.74, mira=(.6, .2), **SG, **BR(PT.AR_I, ((1.50, 2.95, .4), (.1, 1, .05), (0, 0, 1), 'abierta', (1, -.5, 0)))),
    papa=dict(giro=30, y=.45, inclina=-3, abre=14, pie_i=(-.30, .15, -.45), pt_i=-34, pie_d=(.50, .05, .25), pt_d=-16, feliz=1., boca=Bo.FELIZ, ceja=(.9, .9), **SG, **BR(PT.AR_I, PT.AR_D)),
    chau=dict(giro=0, boca=Bo.FELIZ, ceja=(.4, .4), **SG, **BR(PT.CINT, PT.AR_D)))
if __name__ == '__main__':
    d = sys.argv[1]; os.makedirs(d, exist_ok=True); s, c = PT.camara(900, 1100, 7.3, 3.1); s.render.resolution_percentage = int(os.environ.get('PCT', 100)); p = PT.Pepita(); q = carta(); q.parent = p.r; p.acc['libreta'] = q
    for n in sys.argv[2].split(','): p.pose(POSES[n]); s.render.filepath = f'{d}/{n}.png'; bpy.ops.render.render(write_still=True)
