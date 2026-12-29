"""Video «¡Se me voló el casco!»: Pepita 3D corre atrás de su casco por una calle sanjuanina y avisa del viento sur. Todo atado a las palabras de la voz.
  q/bin/python  pipeline/casco_3d.py letras DIR | bv/bin/python pipeline/casco_3d.py CARPETA parte partes [porcentaje] | CARPETA ver 1,2.5 [i n]
  python3       pipeline/casco_3d.py tiempos | armar CARPETA salida.mp4 desde hasta | sonido salida.wav | hoja CARPETA salida.jpg 1,2,3"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, actua_3d as A, boca_es as Bo, mozos_3d as M
from guion_casco_voz import G as GU, COLA
R, FPS, W, H = A.R, A.FPS, A.W, A.H; v3, sm, llave, parpado = A.v3, A.sm, A.llave, A.parpado; DV = os.environ.get('VOZM', R + 'assets/voces/casco')
M.GU, M.COLA, M.DV = GU, COLA, DV; C, P, habla, boca, golpes, carga = M.C, M.P, M.habla, M.boca, M.golpes, M.carga
PXU, PIE = 160., 1560; CY = 3 + (PIE - H / 2) / PXU / .993 - 3; TX = 1.1; Y0 = 55   # px por unidad, línea del piso, zoom y borde de arriba de la calle
def rot(e, g): g = math.radians(g); c, s = math.cos(g), math.sin(g); return np.array(dict(x=[[1, 0, 0], [0, c, -s], [0, s, c]], y=[[c, 0, s], [0, 1, 0], [-s, 0, c]], z=[[c, -s, 0], [s, c, 0], [0, 0, 1]])[e], float)
def reb(t, t0, k=7., w=17.): q = t - t0; return math.exp(-k * q) * math.cos(w * q) if q > 0 else 0.
# ---------- poses: cada una es un punto de llegada; mez() pasa de una a otra ----------
ESP = lambda q: ((.22 - q[0][0], *q[0][1:]), (-q[1][0], *q[1][1:]), (-q[2][0], *q[2][1:]), q[3], (-q[4][0], *q[4][1:])); BR = lambda i, d: {**{k + 'i': v for k, v in zip('mangp', i)}, **{k + 'd': v for k, v in zip('mangp', d)}}
AG_I = ((-1.20, 3.12, 1.62), (.30, 1, -.12), (.55, 0, -1), 'agarra', (-1, -.3, .1)); EQ_D = ((1.72, 2.30, .30), (.95, .35, .1), (0, .2, 1), 'abierta', (.3, -1, 0))
CA_I, CA_D = ((-1.02, 3.56, .74), (.42, 1, -.34), (.1, -.35, -1), 'palma', (-1, -.2, .1)), ((1.12, 3.56, .98), (-.42, 1, -.34), (-.1, -.35, -1), 'palma', (1, -.2, .1))
AR_I, AR_D = ((-1.50, 3.52, .15), (-.10, 1, .05), (0, 0, 1), 'abierta', (-1, -.5, 0)), ((1.62, 3.70, .30), (.05, 1, .05), (0, 0, 1), 'abierta', (1, -.5, 0))
ABRE = ((-1.60, 2.66, .2), (-.9, .5, 0), (0, .1, 1), 'palma', (-.4, -1, 0)); ATRAS = ((-1.42, 2.70, -.45), (-1, .25, -.3), (0, .5, 1), 'abierta', (-.5, -1, 0)); CINT = ((-.98, 1.74, .30), (.75, -.6, .15), (0, 0, -1), 'punio', (-1, .15, -.1)); SALUDA = ((-1.72, 2.98, .15), (-.25, 1, 0), (0, 0, 1), 'abierta', (-1, -.8, 0)); CONT = ((-1.50, 2.72, .45), (-.75, .65, .1), (0, .3, 1), 'palma', (-.6, -1, .1))
AT_I, AT_D = ((-.98, 4.02, .66), (.12, 1, .02), (.4, 0, 1), 'agarra', (-1, -.4, 0)), ((1.18, 4.02, .66), (-.12, 1, .02), (-.4, 0, 1), 'agarra', (1, -.4, 0)); PONE_I, PONE_D = ((-1.12, 3.20, .80), (.35, 1, -.1), (.5, 0, -1), 'agarra', (-1, -.3, .1)), ((1.34, 3.20, .80), (-.35, 1, -.1), (-.5, 0, -1), 'agarra', (1, -.3, .1))
MENT_I = ((-.50, 1.62, 1.42), (.85, .30, .1), (.5, .2, -1), 'agarra', (-1, -.4, .2)); ALC = ((1.42, 3.92, .5), (.05, 1, .1), (0, 0, 1), 'abierta', (1, -.4, 0)); PIDE = ((1.72, 2.86, .75), (.72, .68, .2), (-.2, .2, 1), 'abierta', (.8, -.6, 0))
DE0, TR0 = v3(-.92, 1.18, 1.10), v3(-1.22, 1.80, -.86)
QUIETO = dict(giro=0., x=0., y=0., aplaste=0., inclina=0., ladea=0., gira_t=0., baja=0., pie_i=(-.43, 0, 0), pie_d=(.58, 0, 0), abre=66., pt_i=0., pt_d=0., mira=(0, 0), pupila=1., ceja=(.3, .3), ceja_g=(0, 0), casco_g=(0, 0), feliz=0., sigue_i=.6, sigue_d=.6, **BR(CINT, ESP(CINT)))
def pz(**k): return {**QUIETO, **k}
def mez(a, b, u, reb_=False):
    w = A.rebote(u) if reb_ else sm(0, 1, u); o = {}
    for k in QUIETO:
        x, y = a[k], b[k]; o[k] = (x if u < .4 else y) if isinstance(x, str) else (np.array(x, float) * (1 - w) + np.array(y, float) * w + (1e-3 if k[0] in 'an' and len(k) == 2 else 0)) if not isinstance(x, (int, float)) else x * (1 - w) + y * w
    q = math.sin(math.pi * min(1., max(0., u)))   # las manos viajan en arco, por adelante del cuerpo
    for k in 'id': d = min(1.2, np.linalg.norm(np.array(a['m' + k]) - np.array(b['m' + k]))); o['m' + k] = o['m' + k] + v3((-.14 if k == 'i' else .14) * q * d, 0, .24 * q * d)
    return o
def pistas(K, t):   # K: [(momento, pose, dura)]
    i = max([k for k, x in enumerate(K) if x[0] <= t] or [0]); return dict(K[0][1]) if i == 0 else mez(K[i - 1][1] if i < 2 or t - K[i][0] > .5 else pistas(K[:i], min(t, K[i][0] + .2)), K[i][1], (t - K[i][0]) / K[i][2], K[i][2] < .5)
def corre(ph, amp):   # carrera de verdad: hay un momento con los dos pies en el aire. ph en ciclos (2 pasos); amp: medio paso, en unidades
    e = {}; q_ = min(1., amp / .5)
    for k, d, x in (('i', 0., -.18), ('d', .5, .40)):
        q = (ph + d) % 1.
        if q < .40: u = q / .40; z = amp * (1 - 2 * u); y = 0.; pt = 16 * (1 - sm(0, .3, u)) - 34 * sm(.55, 1, u)
        else: u = (q - .40) / .60; m = amp * 3 * .30; z = np.interp(0, [0, 1], [0, 0]) + (2 * u ** 3 - 3 * u ** 2 + 1) * -amp + (-2 * u ** 3 + 3 * u ** 2) * amp + (u ** 3 - 2 * u ** 2 + u) * -m + (u ** 3 - u ** 2) * -m; y = .60 * math.sin(math.pi * u ** .82); pt = -34 - 34 * math.sin(math.pi * min(1, u * 1.6)) if u < .625 else -34 + 50 * sm(.625, .97, u); pt = -34 + 34 * sm(.55, .9, u) - 30 * math.sin(math.pi * min(1, u / .6)) + 16 * sm(.75, 1, u)
        e['pie_' + k] = (x, y * q_, z); e['pt_' + k] = pt * q_
    e['baja'] = (-.05 + .075 * math.cos(4 * math.pi * (ph - .47))) * q_; s = math.cos(2 * math.pi * (ph - .02)); e['ladea'] = -2.4 * s * q_; e['gira_t'] = -7 * s * q_; e['inclina'] = 14 * q_; w = (1 - s) / 2   # brazos al revés de las piernas
    for k, u in (('i', w), ('d', 1 - w)):
        m = DE0 * u + TR0 * (1 - u) + v3(-.10 * math.sin(math.pi * u), 0, 0); a = v3(.25, .55, .55) * u + v3(-.35, -.65, -.75) * (1 - u) + v3(0, -.25, .1) * math.sin(math.pi * u); n = v3(.9, 0, -.2) * u + v3(1, 0, 0) * (1 - u); p = v3(-.8, -1, -.1) * u + v3(-.6, .5, -1.) * (1 - u); g = (m, a, n, 'punio', p); g = ESP(tuple(tuple(x) if not isinstance(x, str) else x for x in g)) if k == 'd' else g; e.update({c + k: v for c, v in zip('mangp', g)})
    return pz(abre=9., giro=45., sigue_i=1., sigue_d=1., ceja=(.6, .6), **e)
# ---------- la carrera: cuánto avanza la calle ----------
T_PASO = .50
def tiempos():
    if 'k' in C: return C['k']
    carga(); p = P; k = {}; k['vuela'] = p('casco') - .16; k['arranca'] = p('nota1') - .42; k['frena'] = p('nota2', fin=True) + .18; k['ar2'] = p('casi', 'ya') - .20; k['fr2'] = p('casi', fin=True) - .05; k['s1'] = p('casi', fin=True) + .30; k['s2'] = p('tengo') - .42; k['pone'] = p('tengo', fin=True) + .22; k['puesto'] = k['pone'] + .42; k['ata'] = k['puesto'] + .08; k['atado'] = p('atado', 'atado'); C['k'] = k
    n = int(C['DUR'] * 240) + 2; t = np.arange(n) / 240.; S = lambda a, b: np.clip((t - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((t - a) / (b - a), 0, 1)); am = np.maximum(S(k['arranca'], k['arranca'] + .45) * (1 - S(k['frena'], k['frena'] + .40)), S(k['ar2'], k['ar2'] + .3) * (1 - S(k['fr2'], k['fr2'] + .3))); u = np.where(am > .01, np.clip(am * 1.6, .55, 1), 0); C['fase'] = np.cumsum(u) / 240 / T_PASO; ve = 2 * am * u / (.40 * T_PASO) * math.sin(math.radians(45)) * PXU / TX; m1 = t < k['frena'] + .6; d1, d2 = ve[m1].sum() / 240, ve[~m1].sum() / 240
    ob = 1530 - 1255 + 3400; k['A1'] = A1 = (ob + 3400) / d1 if (ob + 3400) / d1 < .82 else ob / d1; k['A2'] = A2 = min(.80, 1010 / d2); C['am'] = np.where(m1, am * A1, am * A2); C['cam'] = 1255 + np.cumsum(ve * np.where(m1, A1, A2)) / 240; return k
def en_(n, t): return float(C[n][min(len(C[n]) - 1, max(0, int(t * 240)))])
def cam(t): tiempos(); return en_('cam', t)
# ---------- el casco ----------
def atrapa_y(t): k = tiempos(); return alza(t)
def vuelo(t):   # (matriz, lugar, tamaño, cuánto de suelto) o None si está puesto
    k = tiempos(); a = k['vuela']
    if t < a or t >= k['puesto']: return None
    q = t - a; g = v3(1.62 + .22 * math.sin(t * 2.3), 4.72 + .26 * math.sin(t * 3.1), .4); G = rot('y', 150 * q) @ rot('z', -24 + 16 * math.sin(t * 2.7)) @ rot('x', -26 + 20 * math.sin(t * 1.9)); w = sm(0, .22, q)
    P0 = v3(-.1, 4.0, .3); u = min(1., q / .9); p = P0 * (1 - sm(0, 1, u)) + v3(1.15, 6.25, -.2) * sm(0, 1, u) + v3(-.55 * math.sin(math.pi * u), .25 * math.sin(math.pi * u), 0)
    p = p + v3(.12 * math.sin(4 * q), .16 * math.sin(5 * q), 0) * sm(.8, 1.2, q); r = sm(k['arranca'] - .1, k['arranca'] + .8, t); p = p * (1 - r) + g * r; s = sm(k['frena'] - .1, k['frena'] + .75, t); p = p + v3(3.6 * s, 1.3 * s, 0)   # se escapa del cuadro mientras da los consejos
    v = sm(P('casi') - .25, P('casi') + .35, t)
    if v > 0: p = v3(5.2, 5.6, .4) * (1 - v) + v3(1.72 + .12 * math.sin(t * 3), 5.0 + .20 * math.sin(t * 4), .5) * v
    e1 = k['s1'] + .30; h = sm(k['s1'], k['s1'] + .22, t) * (1 - sm(k['s2'] - .12, k['s2'] + .24, t)); p = p + v3(.10, .95, 0) * h; c = sm(k['s2'] - .05, k['s2'] + .27, t)   # primer salto: se le escapa para arriba; segundo: lo agarra
    if c > 0: m = v3(.10 + equis(t), 4.33 + alza(t), .30); p = p * (1 - c) + m * c; an = lambda x: (x + 180) % 360 - 180; G = rot('y', an(150 * (k['s2'] + .27 - a)) * (1 - c)) @ rot('z', (-24 + 16 * math.sin(t * 2.7)) * (1 - c) - 5 * c) @ rot('x', (-26 + 20 * math.sin(t * 1.9)) * (1 - c) + 8 * c)
    if t > k['pone']: w = 1 - sm(k['pone'], k['puesto'], t)
    return G, p, 1., w
XC, XF = -.72, -.10   # dónde corre y dónde termina, en unidades desde el centro
def equis(t): k = tiempos(); return llave([(0, -.15), (k['arranca'] - .05, XC), (k['frena'] + .1, 0.), (P('casi') - .2, XC), (k['s2'] - .1, XF), (P('chau') - .2, 0.)], t, .6)
def saltos(): k = tiempos(); return [(k['vuela'] + .02, .38, .16), (k['s1'], .46, .62), (k['s2'], .50, .72), (P('chau', fin=True) + .15, .48, .34)]
def alza(t): return sum(A.salto(t, a, d, h)[0] for a, d, h in saltos())
def caidas(): return [a + d for a, d, _ in saltos()]
# ---------- actuación ----------
SG = dict(sigue_i=1., sigue_d=1.)
AGUANTA = pz(giro=38, inclina=13, abre=9, pie_i=(-.22, 0, -.58), pie_d=(.50, 0, .52), pt_i=-16, ceja=(.9, .9), ceja_g=(14, 14), mira=(.1, .8), pupila=.85, **SG, **{k: v for k, v in BR(AG_I, EQ_D).items()})
FUERTE = {**AGUANTA, 'inclina': 21., 'giro': 40., 'casco_g': (-9, 0)}; HOLA = {**AGUANTA, 'giro': 16., 'inclina': 5., 'mira': (0, 0), 'pupila': 1., 'ceja': (.6, .6), 'ceja_g': (0, 0), 'pie_i': (-.34, 0, -.25), 'pie_d': (.54, 0, .22), 'pt_i': 0., 'abre': 34., 'mi': (-1.10, 3.14, 1.05), 'ni': (.55, 0, -1), 'md': ESP(SALUDA)[0], 'ad': ESP(SALUDA)[1], 'nd': ESP(SALUDA)[2], 'pd': ESP(SALUDA)[4]}
VUELA = pz(giro=20, inclina=-6, abre=40, ceja=(1.1, 1.1), pupila=.72, mira=(.35, .95), **SG, **BR(AR_I, AR_D)); LLAMA = pz(giro=36, inclina=9, abre=30, ceja=(1., 1.), mira=(.5, .8), pupila=.85, pie_i=(-.34, 0, -.3), pie_d=(.52, 0, .3), **SG, **BR(ATRAS, PIDE))
TOCA = pz(giro=-6, inclina=2, ceja=(1., 1.), ceja_g=(10, 10), pupila=.88, mira=(0, 0), **SG, **BR(CA_I, CA_D)); C1 = pz(giro=-12, ceja=(.7, .7), **BR(CONT, ESP(CINT))); C2 = pz(giro=12, ceja=(.6, .6), **BR(CINT, ESP(CONT))); C3 = pz(giro=0, inclina=4, ceja=(.2, .2), ceja_g=(-8, -8), **BR(CINT, ESP(SALUDA)))
MIRA = pz(giro=32, inclina=3, abre=34, ceja=(1., 1.), mira=(.5, .8), pie_i=(-.34, 0, -.25), pie_d=(.54, 0, .25), **SG, **BR(CINT, PIDE)); AIRE = pz(giro=32, inclina=2, ladea=-8, abre=12, pie_i=(-.22, .16, -.5), pt_i=-38, pie_d=(.44, .03, .30), pt_d=-20, ceja=(.8, .8), mira=(.3, .9), **SG, **BR(ATRAS, ALC)); LISTA = {**MIRA, 'pie_i': (-.34, 0, -.2), 'pie_d': (.54, 0, .2), 'md': (1.55, 3.2, .8)}
ARRIBA = pz(giro=-4, ceja=(.8, .8), abre=50, mira=(0, .3), **SG, **BR(AT_I, AT_D)); PONE = pz(giro=0, ceja=(.6, .6), mira=(0, .6), **SG, **BR(PONE_I, PONE_D)); ATA = pz(giro=0, inclina=-2, ceja=(.4, .4), mira=(0, -.6), **SG, **BR(MENT_I, ESP(MENT_I))); LISTO = pz(giro=10, ceja=(.7, .7), **BR(CINT, ESP(ABRE))); VOS = pz(giro=14, ceja=(1., .2), **BR(CINT, ESP(CONT))); FIN = pz(giro=-6, ceja=(.7, .7), **BR(ABRE, ESP(ABRE))); CHAU = pz(giro=0, ceja=(.7, .7), **BR(CINT, ESP(SALUDA)))
GRITO, UY, OH = (1.0, 1.25, .35, .1, 0, .2), (1.10, .42, 0, 1., 0, -.6), Bo.F['o']
def pose(t):
    k = tiempos(); p = P; g = golpes(t); fin = p('chau', fin=True); K = [(0, HOLA, .1), (p('hola', 'uy') - .30, AGUANTA, .4), (p('hola', 'viento') - .1, FUERTE, .4), (k['vuela'], VUELA, .24), (p('casco', 'volvé') - .15, LLAMA, .36)]; am = en_('am', t); R1 = k['frena'] + .16
    K += [(R1, TOCA, .42), (p('c1') - .15, C1, .36), (p('c2') - .15, C2, .36), (p('c3') - .15, C3, .36), (p('casi') - .25, MIRA, .36), (k['fr2'] + .12, LISTA, .22), (k['s1'], AIRE, .16), (k['s1'] + .44, LISTA, .2), (k['s2'] + .02, ARRIBA, .22), (k['pone'], PONE, .36), (k['ata'], ATA, .28), (k['atado'] - .12, LISTO, .34), (p('chau') - .15, VOS, .36), (p('chau', 'contame') - .12, FIN, .36), (p('chau', 'pepa') - .10, CHAU, .34)]
    e = pistas(K, t); r = max(sm(k['arranca'] - .02, k['arranca'] + .30, t) * (1 - sm(k['frena'] + .12, k['frena'] + .42, t)), sm(k['ar2'] - .02, k['ar2'] + .22, t) * (1 - sm(k['fr2'] + .06, k['fr2'] + .30, t)))
    if r > 0: c = corre(en_('fase', t) + .2, am); seg = t > k['frena'] + 1; c['giro'] = 45.; e = mez(e, c, r) if r < 1 else c
    if r > 0:   # mira el casco, y a cámara cuando cuenta
        seg = t > k['frena'] + 1; mi = (.45, .85) if seg else llave([(0, (.45, .8)), (p('nota1', 'el') + .1, (-.25, .02)), (p('nota1', 'ráfagas') - .15, (.45, .75)), (p('nota1', 'pueden') , (-.25, .02)), (p('nota2') - .1, (-.25, .02)), (p('nota2', 'san') - .1, (.45, .75)), (p('nota2', 'desde'), (-.25, .02))], t, .12); e['mira'] = tuple(np.array(e['mira'], float) * (1 - r) + np.array(mi) * r)
        if seg: m = v3(1.60, 3.0, .75) + v3(.05 * math.sin(t * 13), .10 * math.sin(t * 9), 0); e['md'] = np.array(e['md']) * (1 - r) + m * r; e['ad'] = np.array(e['ad'], float) * (1 - r) + v3(.5, .85, .2) * r; e['nd'] = np.array(e['nd'], float) * (1 - r) + v3(-.2, .2, 1) * r; e['pd'] = np.array(e['pd'], float) * (1 - r) + v3(.8, -.6, 0) * r; e['gd'] = 'abierta' if r > .5 else e['gd']
    # posición en el cuadro, saltos y peso
    e['x'] = equis(t); y = alza(t); ap = max(-.17, sum(A.salto(t, a, d, h)[1] for a, d, h in saltos())); e['y'] = y; q = r < .5
    if q and k['s1'] - .01 > t > k['fr2'] + .3 or 0 < t - (fin + .15) < .48: pass
    if 0 < t - k['s2'] < .5 or 0 < t - (fin + .15) < .48: z = min(1, y / .3); e['pie_i'] = tuple(np.array(e['pie_i'], float) + v3(.1, .10, -.18) * z); e['pie_d'] = tuple(np.array(e['pie_d'], float) + v3(-.1, .04, .1) * z); e['pt_i'] = -30 * z; e['pt_d'] = -22 * z
    sil = (k['s1'] - .1 < t < k['s1'] + .30 and 'g') or None; e['aplaste'] = ap - .018 * g * q; e['inclina'] = e['inclina'] + 1.6 * g; e['ladea'] = e['ladea'] + (1.5 * math.sin(t * 4.1) + .7 * math.sin(t * 7.3)) * q
    # manos vivas
    def mano(l, dx, dy=0., dg=0.): e['m' + l] = np.array(e['m' + l], float) + v3(dx, dy, 0); e['a' + l] = np.array(e['a' + l], float) + v3(dg, 0, 0)
    z = math.sin(t * 12) * (1 - sm(p('hola', 'uy') - .45, p('hola', 'uy') - .25, t)) * sm(.1, .3, t); mano('d', .13 * z, 0, .38 * z); z = math.sin((t - p('c3')) * 13) * sm(p('c3', 'pares') - .5, p('c3', 'pares') - .3, t) * (1 - sm(p('c3', 'árbol') - .1, p('c3', 'árbol') + .1, t)); mano('d', .12 * z, 0, .25 * z); e['gira_t'] += 7 * z
    z = math.sin((t - fin) * 11.5) * sm(p('chau', 'pepa') + .2, p('chau', 'pepa') + .45, t); mano('d', .14 * z, 0, .40 * z); z = math.sin(t * 24) * sm(k['ata'] + .15, k['ata'] + .25, t) * (1 - sm(k['atado'] - .2, k['atado'] - .1, t)); mano('i', .03 * z, .02 * z); mano('d', -.03 * z, .02 * z); z = sm(k['vuela'] + .15, k['vuela'] + .3, t) * (1 - sm(p('casco', 'volvé') - .2, p('casco', 'volvé'), t)); mano('i', .06 * math.sin(t * 15) * z, .08 * math.sin(t * 13) * z); mano('d', .06 * math.sin(t * 15 + 1) * z, .08 * math.sin(t * 13 + 1) * z)
    for l, s_ in (('i', 0), ('d', 1.7)): mano(l, 0, .018 * math.sin(t * 5.3 + s_) * q)
    # casco: tironea antes de volarse
    tir = sm(p('hola', 'uy') - .2, k['vuela'], t) * (t < k['vuela']); e['casco_g'] = (np.array(e['casco_g'], float) + v3(5 * tir * math.sin(t * 21), 3 * tir * math.sin(t * 17), 0)[:2]) if t < k['vuela'] else (1.5 * g + 9 * reb(t, k['puesto']), 0); e['casco'] = v3(0, .05 * tir * (1 + math.sin(t * 19)), 0) if t < k['vuela'] else v3(0, 0, 0)
    f = vuelo(t)
    if f: e['casco_suelto'] = f
    e['barbijo'] = 1 if t > k['atado'] - .16 else 0
    # cara
    if k['vuela'] - .02 < t < p('casco') - .02: e['boca'] = GRITO
    elif habla(t): e['boca'] = boca(t)
    elif k['arranca'] - .1 < t < p('nota1'): e['boca'] = UY
    elif p('nota2', fin=True) < t < p('vos'): e['boca'] = OH
    elif k['fr2'] < t < k['s1'] + .30: e['boca'] = Bo.FELIZ
    elif k['s1'] + .30 <= t < p('tengo'): e['boca'] = UY if t < k['s2'] - .1 else Bo.FELIZ
    elif p('tengo', fin=True) + .1 < t < p('atado') - .05 or t > fin + .12 or p('atado', fin=True) + .1 < t < p('chau') - .1: e['boca'] = Bo.FELIZ
    else: e['boca'] = Bo.REPOSO
    if p('casco') - .1 < t < k['arranca']: m_ = list(e['boca']); m_[0] *= .82; m_[2] = max(m_[2], .72); m_[3] *= .4; m_[5] = min(m_[5], -.6); e['boca'] = tuple(m_); e['ceja_g'] = (13., 13.)   # susto: boca ovalada y comisuras para abajo (la media luna parece sonrisa)
    e['ceja'] = tuple(np.array(e['ceja'], float) + .45 * g); pes = [.9, p('hola', 'uy') - .3, k['arranca'], p('nota1', 'ráfagas') - .1, p('nota1', 'noventa'), p('nota2') - .1, p('nota2', 'san'), k['frena'] + .2, p('c1') - .15, p('c2') - .15, p('c3') - .15, p('c3', 'árbol'), k['fr2'] + .1, k['pone'], k['atado'] - .1, p('chau') - .15, p('chau', 'contame') - .1]; e['par'] = (parpado(t, pes),) * 2; e['feliz'] = 1. if fin + .2 < t < fin + .72 or p('tengo', fin=True) - .05 < t < k['pone'] - .02 else 0.; e['t'] = t
    for c in ('pie_i', 'pie_d', 'mira', 'ceja', 'ceja_g', 'casco_g'): e[c] = tuple(float(x) for x in e[c])
    return e
# ---------- calle viva ----------
INK = (54, 34, 20); PER = 3400; V0, V1 = 1190, 1560
def sx(x, t, g=1.): return W / 2 + ((x - cam(t) + PER / 2) % PER - PER / 2) * TX * g
class Calle:
    def __init__(s):
        import cv2, pepa_viva as Vv; s.cv, s.Vv = cv2, Vv; L = lambda n: Vv.pre(cv2.cvtColor(cv2.imread(R + n, -1), cv2.COLOR_BGRA2RGBA)); D = 'assets/anim/calle_viva/'; f = L(D + 'fija.png'); s.f = np.concatenate([f, f[:, :1300]], 1); s.v = [L(D + f'viva{i:02d}.png') for i in range(12)]; s.a = L(D + 'arbol.png'); s.c = cv2.imread(R + 'assets/backgrounds/calle_viento_cielo.png')[..., ::-1].astype(np.float32); r = np.random.default_rng(4); s.h = [(r.uniform(0, 2600), r.uniform(180, 1640), r.uniform(430, 900), r.uniform(20, 32), r.uniform(0, 6.3), r.uniform(5, 11), ((214, 130, 52), (134, 150, 62), (190, 96, 48), (98, 142, 66))[r.integers(4)]) for _ in range(34)]
    def rafaga(s, t): return .55 + .25 * math.sin(t * 1.7) + .2 * math.sin(t * 4.3 + 1)
    def fondo(s, t):
        cv = s.cv; c = cam(t); cc = 1392 + (c - 1255) * .10 + 5 * t; fr = cv.warpAffine(s.c, np.float32([[TX, 0, W / 2 - TX * cc], [0, TX, -TX * Y0]]), (W, H), borderMode=cv.BORDER_REFLECT)
        so = s.Vv.sobre; m = c % PER; m = m if m > 540 else m + PER; so(fr, cv.warpAffine(s.f, np.float32([[TX, 0, W / 2 - TX * m], [0, TX, -TX * Y0]]), (W, H)))
        Y = [V0 + (V1 - V0) * (i / 5) ** 1.35 for i in range(6)]; g = lambda y: .847 + .20 * (y - V0) / (V1 - V0); col = (178, 146, 110); yy = lambda y: (y - Y0) * TX; q = lambda x, y: (int(round(x * 16)), int(round(y * 16)))   # juntas de las baldosas, con perspectiva que acompaña
        for y in Y[1:-1]: cv.line(fr, q(-5, yy(y)), q(W + 5, yy(y)), col, 5, cv.LINE_AA, 4)
        for f in range(5):
            for i in range(int((c - 640) / 118) - 1, int((c + 640) / 118) + 2): x = i * 118 + (59 if f % 2 else 0); cv.line(fr, q(W / 2 + (x - c) * TX * g(Y[f]), yy(Y[f] + (34 if f == 0 else 0))), q(W / 2 + (x - c) * TX * g(Y[f + 1]), yy(Y[f + 1])), col, 5, cv.LINE_AA, 4)
        x = sx(760, t)
        for z in (x, x - PER * TX, x + PER * TX):
            if -1220 * TX < z < W: so(fr, cv.warpAffine(s.v[int(t * 16) % 12], np.float32([[TX, 0, z], [0, TX, (740 - Y0) * TX]]), (W, H)))
        for i, x0 in enumerate((766, 2120, 3130)):   # el árbol se dobla desde el pie
            z = sx(x0, t)
            if not -900 < z < W + 420: continue
            h, w = s.a.shape[:2]; yv, xv = np.mgrid[0:H, 0:W].astype(np.float32) if not hasattr(s, 'm') else s.m; s.m = (yv, xv); sy = (yv / TX + Y0) - 300; u = np.clip((V0 + 60 - 300 - sy) / 820, 0, 1.2); b = 26 * s.rafaga(t + i * .7) + 5 * math.sin(t * 9 + i); so(fr, cv.remap(s.a, (xv - z) / TX + 300 - b * u ** 2 - 2.5 * u * np.sin(sy / 38 + t * 11), sy, cv.INTER_LINEAR))
        self_ = [(100 + 211 * i, 1652 - Y0) for i in range(16)]   # reflejos del agua que corren
        for i, (xw, _) in enumerate(self_):
            X = sx(xw + 60 * t, t); y0 = (1645 + (i * 37) % 32 - Y0) * TX; bx = [sx(b, t) for b in (520, 2030)]
            if 0 < X < W and not any(b - 40 * TX < X < b + 260 * TX for b in bx): P_ = np.array([(X + 7 * j, y0 + 3 * math.sin(j + t * 6)) for j in range(9)]); cv.polylines(fr, [np.int32(P_ * 16)], False, (214, 240, 236), 5, cv.LINE_AA, 4)
        return fr
    def hojas(s, fr, t, delante):
        cv = s.cv; F = s.rafaga(t); av = (cam(t) - 1255) * TX
        for i, (x, y, v, k, f, w, c) in enumerate(s.h):
            de = i % 4 == 0
            if de != delante: continue
            if de: y = 1590 + (y % 120) if i % 8 else 200 + (y % 420)
            X = (x + v * t - av * (1.06 if de else .9)) % (W + 700) - 350; Yy = y + 34 * math.sin(t * w * .45 + f) + 10 * math.sin(t * w + f); a = f + math.sin(t * w * .6 + f) * 1.6; e = .35 + .65 * abs(math.cos(t * w * .5 + f)); u, n = np.array((math.cos(a), math.sin(a))) * k, np.array((-math.sin(a), math.cos(a))) * k * .62 * (.45 + .55 * e); p = np.array((X, Yy)); Q = np.int32(np.array([p - u, p - .1 * u + n, p + u, p - .1 * u - n]) * 16); cv.fillPoly(fr, [Q], c, cv.LINE_AA, 4); cv.polylines(fr, [Q], True, INK, 4, cv.LINE_AA, 4); cv.line(fr, tuple(int(z) for z in Q[0]), tuple(int(z) for z in Q[2]), INK, 3, cv.LINE_AA, 4)
    def rulos(s, fr, t, L):   # ráfagas dibujadas: la línea nace, se enrula y se va
        cv = s.cv
        for t0, x, y, l, q in L:
            u = (t - t0) / .85
            if not 0 < u < 1: continue
            Pt = [(x + l * i / 24, y + 11 * math.sin(i / 3.4)) for i in range(25)]; X, Yy = Pt[-1]; Pt += [(X + q * (1 - a / 430) * math.sin(math.radians(a)), Yy - q + q * (1 - a / 430) * math.cos(math.radians(a))) for a in range(0, 310, 10)]; n = len(Pt); a, b = int(n * sm(.42, 1, u)), int(n * sm(0, .55, u)); Z = np.int32((np.array(Pt[a:max(a + 2, b)]) + (150 * u, 0)) * 16)
            if len(Z) > 5: [cv.polylines(fr, [Z], False, c, w, cv.LINE_AA, 4) for c, w in ((INK, 20), ((255, 244, 218), 11))]
def lista_rulos():
    k = tiempos(); r = np.random.default_rng(8); L = []; t = .1
    while t < C['DUR'] - .8:
        lado = r.integers(2); L.append((t, (30, 690)[lado] + r.uniform(-20, 40), r.uniform(640, 860) if r.random() < .6 else r.uniform(1330, 1480), r.uniform(150, 240), r.uniform(24, 34))); t += r.uniform(.5, .95)
    return L + [(k['vuela'] - .35, 40, 900, 330, 40), (k['vuela'] - .22, 60, 1010, 300, 34), (k['vuela'] - .28, 20, 760, 280, 36)]
def pisadas():
    k = tiempos(); L = []; f = C['fase'] + .2; am = C['am']
    for d in (0., .5): i = np.where((np.floor(f[1:] + d) > np.floor(f[:-1] + d)) & (am[1:] > .15))[0]; L += [x / 240. for x in i]
    return sorted(L)
def carteles():
    p, k = P, tiempos(); return [dict(tipo='tarjeta', arriba='MIÉRCOLES 30', valor='Viento sur', abajo='Puede superar los 90 km/h', color='rojo', de=p('nota1') - .10, a=p('nota2') - .08), dict(tipo='tarjeta', arriba='ALERTA AMARILLA', valor='14 departamentos', abajo='Desde la mañana. Gran San Juan, Caucete, Valle Fértil y más', color='cobre', de=p('nota2') - .06, a=k['frena'] + .25),
        dict(tipo='lista', arriba='ANTES DE QUE LLEGUE', items=['Entrá macetas y sillas', 'Descolgá la ropa', 'Lejos de árboles y carteles'], tt=[p('c1') - .05, p('c2') - .05, p('c3', 'pares') - .1], color='teal', de=p('c1') - .15, a=p('casi') - .18)]
def textos():   # (de, hasta, líneas, cuerpo, dorado, y)
    p, k = P, tiempos(); fin = C['DUR']; return [(-1, k['vuela'] - .05, ('¡ALERTA POR', 'VIENTO SUR!'), 122, (1,), 330), (k['vuela'] + .05, k['arranca'] + .15, ('¡MI CASCO!',), 132, (0,), 270), (p('vos') - .1, p('c1') - .2, ('¿YA GUARDASTE', 'TODO?'), 116, (1,), 330), (k['s1'] + .20, k['s2'] + .05, ('¡CASI!',), 140, (0,), 270), (p('tengo') - .05, k['ata'] + .1, ('¡LO AGARRÉ!',), 126, (0,), 290), (p('atado', 'atado') - .1, p('chau') - .15, ('¡CON BARBIJO', 'NO SE VUELA!'), 112, (0,), 330), (p('chau', 'qué') - .1, p('chau', 'seguí') - .1, ('¿QUÉ SE TE', 'VOLÓ A VOS?'), 118, (1,), 330), (p('chau', 'seguí') - .1, 99, ('SEGUÍ A',), 92, (), 260)]
def zoom(t): p, k = P, tiempos(); return llave([(0, 1.10), (k['vuela'] - .1, 1.0), (k['frena'] + .1, 1.07), (p('casi') - .2, 1.0), (k['ata'], 1.13)], t, .6)
def armador(d):
    import cv2, movimiento as Mo, pepa_viva as Vv, short2d as Z, carteles as Ca; from PIL import Image
    tiempos(); K = carteles(); T = textos(); CL = Calle(); RU = lista_rulos(); PI = pisadas(); CA = caidas()
    def cuadro(t):
        k = tiempos(); fr = CL.fondo(t); CL.hojas(fr, t, False); CL.rulos(fr, t, RU); e = pose(t); f = min(int(round(t * FPS)), int(C['DUR'] * FPS) - 1); im = cv2.imread(f'{d}/{f:04d}.png', -1)
        if im.shape[0] != H: im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LINEAR)
        y = max(e['y'], 0); x = W / 2 + (e['x'] + .10) * PXU; s = np.zeros((H, W), np.uint8); q = 1 - .35 * min(1, y); cv2.ellipse(s, (int(x), PIE - 6), (int(215 * q), int(36 * q)), 0, 0, 360, 255, -1, cv2.LINE_AA); s = cv2.GaussianBlur(s, (0, 0), 6)[..., None] / 255. * .42; fr *= 1 - s; fr += np.array((48, 28, 22), np.float32) * s
        for i, a in enumerate(PI): 0 < t - a < .5 and Vv.polvo(fr, x - 60 - (cam(t) - cam(a)) * TX, PIE + 6, (t - a) / .5, .9, i)
        Vv.sobre(fr, Vv.pre(cv2.cvtColor(im, cv2.COLOR_BGRA2RGBA)))
        for a in CA: 0 < t - a < .6 and [Vv.polvo(fr, x + q, PIE, (t - a) / .6, 1.2, 40 + (q > 0)) for q in (-150, 170)]
        if 0 < t - k['atado'] + .12 < .4:   # chispas cuando la hebilla hace clic
            u = (t - k['atado'] + .12) / .4; X, Yy = x + 5, PIE - 1.50 * PXU; [cv2.line(fr, (int(X + r0 * math.cos(b)), int(Yy + r0 * math.sin(b))), (int(X + r1 * math.cos(b)), int(Yy + r1 * math.sin(b))), c, w, cv2.LINE_AA) for b in np.linspace(0, 2 * math.pi, 11)[:-1] for r0, r1 in [(50 + 120 * u, 50 + 120 * u + 60 * (1 - u))] for c, w in ((INK, 20), ((255, 206, 60), 10))]
        CL.hojas(fr, t, True); z = zoom(t); fr = cv2.warpAffine(fr, np.float32([[z, 0, W / 2 * (1 - z)], [0, z, 1250 * (1 - z)]]), (W, H), borderMode=cv2.BORDER_REFLECT); fr = Mo.golpe(fr.clip(0, 255).astype(np.uint8), t, CA); im = Image.fromarray(fr).convert('RGBA')
        for c in K:
            if not c['de'] < t < c['a']: continue
            if c['tipo'] == 'lista': g = Ca.lista({**c, 'en': c['tt']}, t); e_ = A.rebote((t - c['de']) / .33); o = sm(c['a'] - .16, c['a'], t); Z.put(im, g, W / 2, 380 - (1 - min(1, e_)) * 110, e_ * (1 - .3 * o), 0, 1 - o)
            else: Mo.pone(im, c, t, W / 2, 370)
        for a, b, L, cu, oro, yy in T:
            if a < t < b: Z.put(im, Z.outlined(L, cu, oro), W / 2, yy, A.rebote((t - a) / .3), 0, 1 - sm(b - .14, b, t))
        s = P('chau', 'seguí') - .1
        if t > s + .1: Z.put(im, M.pastilla('PEPA MINERA', Z.TEAL, 100), W / 2, 410, A.rebote((t - s - .1) / .3))
        M.subtitulo(im, t); return Mo.cierre(np.asarray(im.convert('RGB')), t, C['DUR'], W / 2, 1180)
    return cuadro
def armar(d, sal, a, b):
    import subprocess, cv2; cv2.setNumThreads(1); q = armador(d); p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '18', '-preset', 'fast', '-threads', '1', '-pix_fmt', 'yuv420p', sal], stdin=subprocess.PIPE)
    for f in range(int(round(a * FPS)), int(round(min(b, C['DUR']) * FPS))): p.stdin.write(np.asarray(q(f / FPS)).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()
def eventos():
    p, k = P, tiempos(); E = [(.05, 'pop'), (.25, 'rafaga'), (p('hola', 'uy') - .3, 'rafaga'), (k['vuela'] - .2, 'whoosh'), (k['vuela'], 'boing'), (k['arranca'] - .1, 'rafaga'), (k['frena'] + .2, 'boing_baja'), (p('vos') - .1, 'pop'), (p('c1') - .15, 'tarjeta'), (p('casi') - .2, 'whoosh'), (k['s1'], 'boing'), (k['s1'] + .2, 'pop_globo'), (k['s2'], 'boing'), (p('tengo') - .02, 'logro'), (k['puesto'], 'sello'), (k['ata'] + .2, 'tic'), (k['ata'] + .35, 'tic'), (k['atado'] - .12, 'campanita'), (k['atado'] + .05, 'fanfarria'), (p('chau', 'qué') - .1, 'pop'), (p('chau', 'seguí') - .1, 'pop'), (p('chau', 'pepa'), 'campanita'), (p('chau', fin=True) + .15, 'boing')]
    return E + [(x, 'tic') for c in carteles() if c['tipo'] == 'lista' for x in c['tt']] + [(c['de'], 'tarjeta') for c in carteles() if c['tipo'] == 'tarjeta'] + [(x, 'caida' if i else 'paso') for i, x in enumerate(caidas())] + [(x, 'paso') for x in pisadas()]
def sonido(sal):
    import banda as Ba, audio_reel as AR
    tiempos(); Ba.EV['paso'] = ('caida', .10, -.1); Ba.EV['rafaga'] = ('whoosh_suave', .30, -.3); D = C['DUR']; m, mus, fx = Ba.pista([(max(.02, t), n) for t, n in eventos() if t < D - .05], D, fondos=[(0, 'viento')]); am = m - .5 * mus - fx; n = len(m); v = np.zeros(n, np.float32); SR = AR.SR
    for q, d in C['tr'].items(): x = M.lee(f'{DV}/{q}.wav', SR)[max(0, int(d['corte'][0] * SR)):int(d['corte'][1] * SR)].copy(); x *= .16 / np.sqrt((x[np.abs(x) > .02] ** 2).mean()); j = int(.015 * SR); x[:j] *= np.linspace(0, 1, j); x[-j:] *= np.linspace(1, 0, j); i = int(d['de'] * SR); v[i:i + len(x)] += x[:n - i]
    d = np.clip(np.convolve(np.abs(v) > .02, np.ones(SR // 5) / (SR // 5), 'same') * 2.5, 0, 1)[:, None]; x = mus * .5 * (1 - .66 * d) + fx * (1 - .35 * d) + am * (1 - .3 * d) + v[:, None] * .95; AR.guardar_wav(sal, np.tanh(x) if np.abs(x).max() > 1 else x)
if __name__ == '__main__':
    o = sys.argv[1]
    if o == 'letras':
        d = sys.argv[2]
        for n, tx, fo, _, _ in GU: L, T = Bo.letras(f'{d}/{n}.wav', fo or tx); json.dump(L, open(f'{d}/{n}.json', 'w'), ensure_ascii=False); print(n, round(L[0][1], 2), round(L[-1][2], 2), 'confianza', round(float(np.mean([l[3] for l in L])), 2), flush=True)
    elif o == 'tiempos': k = tiempos(); print(C['DUR'], {a: round(float(b), 2) for a, b in k.items()}, {n: (round(d['de'], 2), round(d['a'], 2)) for n, d in C['tr'].items()}, 'cam', C['cam'][-1])
    elif o == 'armar': armar(sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5]))
    elif o == 'sonido': sonido(sys.argv[2])
    elif o == 'hoja':
        from PIL import Image; q = armador(sys.argv[2]); L = [Image.fromarray(q(float(x))).resize((432, 768), 1) for x in sys.argv[4].split(',')]; c = min(5, len(L)); h = Image.new('RGB', (c * 440, -(-len(L) // c) * 776)); [h.paste(x, (i % c * 440, i // c * 776)) for i, x in enumerate(L)]; h.save(sys.argv[3], quality=88)
    else:
        import bpy, pepita_3d as PT; V = PT.V; tiempos(); d = o; os.makedirs(d, exist_ok=True); s, ca = V.escena(W, H, H / PXU, CY, 6); ca.location = (0, -16 * math.cos(.12), CY + 16 * math.sin(.12)); ca.rotation_euler = (math.pi / 2 - .12, 0, 0); s.render.use_persistent_data = True; s.render.threads_mode = 'FIXED'; s.render.threads = 1; p = PT.Pepita(); N = int(C['DUR'] * FPS)
        if sys.argv[2] == 'ver': i, n = [int(x) for x in sys.argv[4:6]] if len(sys.argv) > 5 else (0, 1); F = [int(round(float(x) * FPS)) for x in sys.argv[3].split(',')][i::n]; s.render.resolution_percentage = 50
        else: F = range(int(sys.argv[2]), N, int(sys.argv[3])); s.render.resolution_percentage = int(sys.argv[4]) if len(sys.argv) > 4 else 100
        for f in F:
            o = f'{d}/{f:04d}.png'
            if os.path.exists(o) and sys.argv[2] != 'ver': continue
            p.pose(pose(f / FPS)); s.render.filepath = o; bpy.ops.render.render(write_still=True); print('seg', f, flush=True)
