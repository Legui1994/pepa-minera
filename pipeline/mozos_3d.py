"""Video: buscan que los mozos de San Juan aprendan inglés. Pepa 3D de moza en su comedor. Todo (gestos, carteles, sonidos) está atado a las palabras de la voz.
  q/bin/python  pipeline/mozos_3d.py letras DIR            momento de cada letra (DIR/tramo.wav, ver guion_mozos.py)
  b3/bin/python pipeline/mozos_3d.py CARPETA parte partes [porcentaje]  |  CARPETA ver 1,2.5 [i n]
  python3       pipeline/mozos_3d.py armar CARPETA salida.mp4 desde hasta  |  sonido salida.wav [mudo]  |  hoja CARPETA salida.jpg 1,2,3
VOZM=DIR elige la carpeta de voces."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, actua_3d as A, boca_es as Bo
from guion_mozos import G as GU, COLA
R, FPS, W, H, HP, PXU = A.R, A.FPS, A.W, A.H, A.HP, A.PXU; v3, sm, llave, brazo, parpado, vida, salto = A.v3, A.sm, A.llave, A.brazo, A.parpado, A.vida, A.salto; DV = os.environ.get('VOZM', R + 'assets/voces/mozos'); nz = A.nz
A.G.update(bandeja=((-1.16, 2.10, .75), (-.55, .05, .6), (0, 1, .05), 'palma', (-.5, -1, -.1), 1), bandeja2=((-1.10, 1.95, .95), (-.45, .05, .7), (0, 1, .05), 'palma', (-.5, -1, -.1), 1), anota=((-1.22, 1.02, 1.30), (.75, .55, .1), (.1, 0, -1), 'agarra', (-1, -.3, .4), 1), escribe=((-.12, 1.22, 1.72), (.8, .35, 0), (0, -.2, -1), 'agarra', (-1, -.2, .5), 1),
    pun1=((-1.52, 3.30, .20), (-.1, 1, 0), (0, 0, 1), 'agarra', (-1, -.5, 0), .1), pun2=((-1.62, 2.92, .25), (-.2, 1, 0), (0, 0, 1), 'agarra', (-1, -.6, 0), .1), pun3=((-1.70, 2.50, .25), (-.3, 1, 0), (0, 0, 1), 'agarra', (-.9, -.8, 0), .1), oreja=((-1.22, 2.72, .55), (.35, 1, .1), (.2, 0, 1), 'palma', (-1, -.5, .1), .8))
# ---------- tiempos ----------
C = {}
def lee(p, sr):
    import subprocess; return np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-']), np.float32)
def carga():
    if C: return
    t = 0.; L = []; tr = {}
    for n, tx, fo, an, es in GU:
        q = json.load(open(f'{DV}/{n}.json')); a, b = q[0][1] - .05, q[-1][2] + .10; t += an; tr[n] = dict(de=t, a=t + b - a, corte=(a, b), L=[[c, s - a + t, z - a + t] for c, s, z, *_ in q], esc=es, tx=tx); L += tr[n]['L'] + [[' ', t + b - a, t + b - a]]; t += b - a
    dur = math.ceil((t + COLA) * 2) / 2; v = np.zeros(int(dur * 16000) + 1, np.float32)
    for n, d in tr.items(): x = lee(f'{DV}/{n}.wav', 16000)[max(0, int(d['corte'][0] * 16000)):int(d['corte'][1] * 16000)]; i = int(d['de'] * 16000); v[i:i + len(x)] += x[:len(v) - i]
    k = 480; e = np.sqrt(np.convolve(v ** 2, np.ones(k) / k, 'same'))[::160]; e = np.clip(e / np.percentile(e[e > e.max() * .05], 85), 0, 1.1); C.update(tr=tr, DUR=dur, env=lambda t: float(e[int(t * 100)]) if 0 <= int(t * 100) < len(e) else 0., L=L); C['boca'] = Bo.curva(L, C['env'], FPS, dur)
    E = []
    for n, d in tr.items():
        if not E or E[-1][0] != d['esc']: E.append([d['esc'], d['de'], 0.])
    for i, x in enumerate(E): ini = 0. if i == 0 else round((x[1] - .30) * FPS) / FPS; x[1] = ini; E[i - 1][2] = ini if i else 0.
    E[-1][2] = dur; C['ESC'] = E
    ac = []   # sílabas fuertes: las vocales donde la voz pega más
    for c, s, z in L:
        if c in 'aeiouáéíóú' and C['env']((s + z) / 2) > .82 and (not ac or s - ac[-1] > .45): ac.append((s + z) / 2)
    C['gol'] = ac
def palabras(n):
    d = C['tr'][n]; P = []; w = ''
    for c, s, z in d['L'] + [[' ', 9e9, 9e9]]:
        if c == ' ':
            if w: P.append((w, s0, z0))
            w = ''
        else: s0 = s if not w else s0; w += c; z0 = z
    return P
def P(n, w=None, d=0., fin=False):   # segundo en que empieza (o termina) una palabra del tramo
    if w is None: return C['tr'][n]['a' if fin else 'de'] + d
    return next(x[2 if fin else 1] for x in palabras(n) if x[0].startswith(w)) + d
def en(t): return next((x for x in C['ESC'] if x[1] <= t < x[2]), C['ESC'][-1])
boca = lambda t: tuple(C['boca'][min(len(C['boca']) - 1, int(t * FPS + 1e-6))])
def habla(t): return any(d['de'] - .1 < t < d['a'] + .1 for d in C['tr'].values())
golpes = lambda t: sum(math.exp(-((t - g) / .11) ** 2) for g in C['gol'])
def base(e, t, K_giro, pest=(), ceja=None, mira=None, hab=None):   # lo común de hablar: boca, acentos con la cabeza, pestañeo y balanceo de peso
    g, h = golpes(t), C['env'](t); r = e.pop('extra_boca', None); a0, c0 = e.pop('ap', 0.), en(t); pes = sorted(set(pest) | {c0[1] + .5 + 2.7 * i for i in range(9)})
    e = {**e, 'giro': llave(K_giro, t, .45), 'aplaste': a0 - .02 * g, 'inclina': e.get('inclina', 0.) + 1.5 * g, 'ladea': e.get('ladea', 0.) + 1.4 * math.sin(t * 1.9), 'x': e.get('x', 0.) + .035 * math.sin(t * 1.9 + .6), 'boca': r or (boca(t) if habla(t) else Bo.REPOSO), 'par': (parpado(t, pes),) * 2, 'casco_g': (2. * g, 0), 'monio': 1, 't': t}
    e['ceja'] = ceja if ceja is not None else (.3 + .55 * g, .3 + .55 * g); e['mira'] = mira if mira is not None else (0, 0); return vida(e, t, h)
# ---------- actuación ----------
TR = v3(-1.50, 2.30, 1.12)   # dónde queda la bandeja
def lleva_bandeja(e, t, quieta=0., tapa=True, temb=0.):   # la bandeja se queda derecha aunque el brazo se mueva; la campana tintinea si hay algo adentro
    b = .035 * math.sin(t * 5.2) * (1 - quieta); e['mi'] = e['mi'] + v3(0, .03 * math.sin(t * 3.8), 0); ej = (b, 1, 0); e['bandeja'] = ('i', ej, (0, 0, 1), 0, 1.)
    if tapa: z = math.sin(t * 61) * temb; e['campana'] = ('i', (b + .13 * z, 1, 0), (0, 0, 1), .05 + .055 * abs(math.sin(t * 47)) * temb, 1.)
    return e
def gancho(t):
    a, c, tr, cu, q, ab, mu = P('gancho1'), P('gancho1', 'cliente'), P('gancho1', 'traje'), P('gancho1', 'cualquier'), P('gancho2', 'qué'), P('gancho2', 'abajo'), P('gancho2', 'te')
    e = {**brazo([(0, 'bandeja')], t, 'i'), **brazo([(0, 'cintura'), (a - .15, 'saluda'), (c - .2, 'cintura'), (P('gancho1', 'pidió'), 'oreja'), (tr - .15, 'abre'), (q - .1, 'pecho'), (ab - .3, 'presenta'), (mu, 'cintura')], t, 'd')}; s = math.sin((t - a) * 12) * sm(a, a + .15, t) * (1 - sm(c - .35, c - .2, t)); e['md'] = e['md'] + v3(.14 * s, 0, 0); e['ad'] = np.array(e['ad']) + v3(.4 * s, 0, 0)
    y, ap = salto(t, cu - .02, .42, .24); temb = sum(math.exp(-((t - x) / .16) ** 2) for x in (q + .12, ab + .2, P('gancho2', fin=True) + .05)); e = lleva_bandeja(e, t, 0, True, temb); t < c - .3 or e.update(repasador='d' if en_cintura(t, [(c - .02, P('gancho1', 'pidió') - .02), (mu + .25, 99)]) else None)
    return base({**e, 'y': y, 'ap': ap, 'inclina': llave([(0, 0), (q - .1, 5), (mu, 0)], t)}, t, [(0, 0), (c - .2, 14), (tr - .1, -6), (q - .15, -16), (mu, 0)], (c - .25, tr - .15, q - .2), ceja=(.95, .95) if cu < t < cu + .9 else (1.1, .1) if q < t < mu else None, mira=llave([(0, (0, 0)), (c, (.5, .3)), (tr - .15, (0, 0)), (q - .1, (-.85, -.35)), (mu, (0, 0))], t, .13))
def en_cintura(t, V): return any(a <= t <= b for a, b in V)
def noticia(t):
    a, mo, ing, mi, ge, lo = P('nota1'), P('nota1', 'mozos'), P('nota1', 'inglés'), P('nota2', 'minería'), P('nota2', 'gente'), P('nota2', 'lo'); e = {**brazo([(0, 'mic')], t, 'i'), **brazo([(0, 'cintura'), (a, 'presenta'), (mo - .1, 'abre'), (ing - .15, 'saluda'), (P('nota2') - .1, 'senala'), (ge - .15, 'abre'), (lo - .1, 'pecho'), (P('nota2', 'hotelera'), 'presenta')], t, 'd')}; e['md'] = e['md'] + v3(.03 * math.sin(t * 5), .05 * math.sin(t * 6), 0); g = golpes(t); e['mi'] = e['mi'] + v3(0, .02 * g, 0); e['mic'] = ('i', (.12 + .02 * g, 1, -.12), (.1, 0, 1), 0, 1.12); y, ap = salto(t, ing - .05, .40, .2)
    return base({**e, 'y': y, 'ap': ap}, t, [(0, 0), (a + .1, -16), (ing - .1, 6), (P('nota2') - .1, 24), (ge - .1, -14), (lo - .1, 8)], (mo - .1, P('nota2') - .1, lo - .1), mira=llave([(0, (0, 0)), (a + .1, (.3, 0)), (mo, (0, 0)), (P('nota2') - .1, (.8, .15)), (ge - .1, (0, 0))], t, .13))
def dato(t):   # libreta de comandas: niega, y anota que hay tiempo
    a, no, pl, se, os_, ti = P('dato'), P('dato', 'no'), P('dato', 'plata'), P('dato', 'semestre'), P('dato', 'o'), P('dato', 'tiempo'); fin = P('dato', fin=True)
    e = {**brazo([(0, 'anota')], t, 'i'), **brazo([(0, 'escribe'), (no - .15, 'saluda'), (P('dato', 'espera') - .1, 'escribe'), (os_ - .1, 'abre'), (ti - .15, 'arriba'), (fin - .35, 'escribe')], t, 'd')}; esc = P('dato', 'espera') < t < os_ - .15 or t > fin; 
    if esc: e['md'] = e['md'] + v3(.07 * math.sin(t * 17), .05 * math.sin(t * 8.3), 0)
    ni = math.sin((t - no) * 15) * sm(no - .1, no, t) * (1 - sm(no + .55, no + .75, t)); e['md'] = e['md'] + v3(.13 * ni, 0, 0); e['libreta'] = ('i', (.10, 1, -.22), (0, .2, 1), .05, 1.12); e['lapiz'] = ('d', (-.75, -.35, -.25) if e['gd'] == 'agarra' and e['md'][1] < 2.2 else (-.2, 1, .1), (0, 0, 1), .12, 1.15) if e['gd'] == 'agarra' else None; y, ap = salto(t, ti - .05, .44, .3)
    return base({**e, 'y': y, 'ap': ap, 'gira_t': 9 * ni, 'inclina': 5. if esc else 0.}, t, [(0, 0), (a, 10), (no - .1, 0), (se, -8), (os_ - .1, 6), (ti, 0)], (no - .15, os_ - .1), ceja=(1., .1) if a < t < no - .1 else None, mira=(-.35, -.7) if esc else llave([(0, (0, 0)), (a, (.3, .3)), (no - .1, (0, 0))], t, .13))
def clase(t):
    q = [P(f'clase{i}') for i in (1, 2, 3)]; K = [(0, 'pun3'), (P('clase0'), 'pun2'), (q[0] - .15, 'pun1'), (q[1] - .2, 'pun2'), (q[2] - .2, 'pun3')]; I = [P('clase1', 'uelcam'), P('clase2', 'ar'), P('clase3', 'jir')]; e = {**brazo(K, t, 'i'), **brazo([(0, 'cintura'), (P('clase0', 'tres') - .1, 'arriba'), (q[0] - .1, 'cintura')] + [z for i, j in zip(I, (P('clase2'), P('clase3'), 99)) for z in ((i - .15, 'abre'), (j - .25, 'cintura'))][:5], t, 'd')}
    tap = sum(math.exp(-((t - x) / .07) ** 2) for x in [i - .05 for i in I] + [P('clase0', 'tres')]); e['mi'] = e['mi'] + v3(0, .10 * tap, 0); e['puntero'] = ('i', (-.10 + .10 * tap, 1, -.1), (0, 0, 1), 0, 1.55); bai = math.sin(2 * math.pi * 1.0 * t) * sum(sm(i, i + .3, t) * (1 - sm(j - .4, j - .1, t)) for i, j in zip(I, (q[1], q[2], P('clase3', fin=True) + .3)))
    return base({**e, 'ladea': 3.2 * bai, 'gira_t': 4 * bai}, t, [(0, 0), (P('clase0'), -16), (I[0] - .1, 8), (q[1] - .1, -18), (I[1] - .1, 8), (q[2] - .1, -18), (I[2] - .1, 6)], [x - .1 for x in q], mira=llave([(0, (0, 0))] + [z for a, b in zip(q, I) for z in ((a - .1, (-.6, .8)), (b - .1, (0, 0)))], t, .13), ceja=(.75, .75) if any(i < t < i + 1.4 for i in I) else None)
def curso(t):
    a, ho, aso, cu, dm, pr = P('curso'), P('curso', 'hotel'), P('curso', 'asociación'), P('curso', 'cursos'), P('curso', 'dos'), P('curso', 'preguntá'); e = {**brazo([(0, 'cintura'), (P('curso', 'restaurante') - .1, 'abre'), (aso - .15, 'cintura'), (dm - .1, 'arriba'), (P('curso', 'más', fin=True) + .05, 'cintura')], t, 'i'), **brazo([(0, 'cintura'), (ho - .15, 'abre'), (aso - .15, 'presenta'), (P('curso', 'personal') - .1, 'pecho'), (dm - .1, 'arriba'), (pr - .1, 'senala'), (P('curso', 'trabajo'), 'saluda')], t, 'd')}; y, ap = salto(t, dm, .42, .26)
    return base({**e, 'y': y, 'ap': ap, 'inclina': llave([(0, 0), (a, 4), (aso, 0), (pr - .1, 6)], t)}, t, [(0, 0), (a, -10), (P('curso', 'restaurante') - .1, 10), (aso - .1, -14), (cu, 4), (dm, 0), (pr - .1, 12), (pr + .8, 0)], (aso - .15, dm - .1, pr - .1), mira=llave([(0, (0, 0)), (aso - .1, (.4, .4)), (cu, (0, 0)), (pr - .1, (.4, 0)), (pr + .5, (0, 0))], t, .13))
CAB = (v3(-.06, 4.80, .16), v3(-.20, 1, .05))   # cómo queda la campana arriba del casco
def vuelo():   # la campana sale disparada, gira arriba y le cae en la cabeza
    a = P('final3') - .10; return a, a + 1.05
def tapa_en(t):
    a, b = vuelo(); u = (t - a) / (b - a)
    if u >= 1: q = t - b; r = math.exp(-6 * q) * math.cos(20 * q); return ('cabeza', nz(CAB[1] + v3(.30 * r, 0, 0)), (0, 0, 1), CAB[0] + v3(0, .10 * abs(r), 0), 1.)
    p = TR + v3(0, .05, 0); f = p * (1 - u) + CAB[0] * u; f[1] += 4 * 2.9 * u * (1 - u); g = 2 * math.pi * 2 * u; return ('abs', (math.sin(g) + CAB[1][0] * u, math.cos(g), .05), (0, 0, 1) if abs(math.cos(g)) > -1 else (0, 0, 1), f, 1.)
def final(t):
    a, ca, cl, so, sp, y_, tj = P('final1'), P('final1', 'campana'), P('final1', 'cliente'), P('final1', 'sup'), P('final1', 'sopa'), P('final2'), P('final2', 'traje'); v0, v1 = vuelo(); ja, let = P('final3', 'jabón'), P('final4', 'letra'); e = {**brazo([(0, 'bandeja'), (v0 + .05, 'bandeja2')], t, 'i'), **brazo([(0, 'cintura'), (a, 'arriba'), (cl - .1, 'oreja'), (so - .1, 'presenta'), (y_ - .1, 'cintura'), (v0, 'arriba'), (v1 + .1, 'presenta'), (P('final4') - .1, 'venia'), (let + .1, 'cintura')], t, 'd')}
    tm = (.25 + .75 * sm(y_, v0, t)) * sm(y_ - .1, y_ + .1, t) + math.exp(-((t - ca) / .2) ** 2); lleva_bandeja(e, t, 1, t < v0, tm if t < v0 else 0)
    if t >= v0: e['jabon'] = ('i', (0, 1, 0), (0, 0, 1), .05, 1.12 + .35 * math.exp(-7 * (t - v0)) * math.cos(22 * (t - v0))); e['campana'] = tapa_en(t)
    y, ap = salto(t, v0 + .02, .40, .22); ap -= .20 * math.exp(-8 * (t - v1)) * math.cos(18 * (t - v1)) if t > v1 else 0; r = Bo.FELIZ if v1 + .12 < t < P('final4') - .15 and not habla(t) else None; sus = v0 < t < P('final3', 'soup') - .04
    return base({**e, 'y': y, 'ap': ap, 'extra_boca': Bo.F['o'] if sus else r, 'inclina': llave([(0, 0), (y_, 4), (v0, -5), (v0 + .5, 0)], t, .2)}, t, [(0, 0), (a, 8), (ca, -10), (cl - .1, 10), (y_ - .1, -10), (v0, 0), (P('final4'), 6), (let, 0)], (ca - .1, cl - .1, y_ - .1, v1, P('final4') - .1), ceja=(1.15, 1.15) if v0 - .1 < t < v1 + .2 else (1., .1) if y_ < t < v0 else None, mira=llave([(0, (0, 0)), (ca, (-.85, -.3)), (cl - .1, (.5, .3)), (so, (0, 0)), (y_ - .1, (-.85, -.3)), (v0, (-.5, .9)), (v0 + .5, (0, 1.)), (v1 + .15, (0, 0)), (ja - .05, (-.8, -.3)), (P('final4') - .1, (0, 0))], t, .11))
def chau(t):
    a, vos, co, se, fin = P('chau'), P('chau', 'vos'), P('chau', 'contame'), P('chau', 'seguí'), P('chau', fin=True); e = {**brazo([(0, 'bandeja2')], t, 'i'), **brazo([(0, 'cintura'), (vos - .2, 'senala'), (P('chau', 'palabra') - .1, 'abre'), (co - .1, 'oreja'), (se - .15, 'pecho'), (P('chau', 'pepa'), 'saluda')], t, 'd')}; q = sm(P('chau', 'pepa') + .3, P('chau', 'pepa') + .5, t); z = math.sin((t - fin) * 11.5) * q; e['md'] = e['md'] + v3(.15 * z, 0, 0); e['ad'] = np.array(e['ad']) + v3(.42 * z, 0, 0); lleva_bandeja(e, t, 1, False); e['jabon'] = ('i', (0, 1, 0), (0, 0, 1), .05, 1.12); e['campana'] = tapa_en(t); y, ap = salto(t, fin + .15, .5, .34)
    return base({**e, 'y': y, 'ap': ap, 'feliz': 1. if fin + .2 < t < fin + .75 else 0., 'extra_boca': Bo.FELIZ if t > fin + .12 else None}, t, [(0, 0), (vos - .2, 14), (co - .1, 10), (se - .1, -6), (fin, 0)], (vos - .2, co - .1), ceja=(1., .1) if P('chau', 'qué') < t < co - .1 else None, mira=llave([(0, (0, 0)), (vos - .2, (.5, 0)), (P('chau', 'qué'), (0, 0))], t, .13))
def pose(t): return globals()[en(t)[0]](t)
# ---------- carteles y efectos ----------
LUG = dict(gancho=1500, noticia=540, dato=1500, clase=2460, curso=540, final=1500, chau=1500); PAN = .46; BAJ = 130; FON = 38
def proy(p): z = p[2]; k = 16 / (16 - .993 * z); return W / 2 + p[0] * PXU * k, A.Y0 + BAJ + HP / 2 - ((p[1] - 3) * .993 - z * .12) * PXU * k
def carteles():
    p = P; f = lambda n: C['ESC'][[e[0] for e in C['ESC']].index(n)][2] - .16
    return [dict(tipo='tarjeta', arriba='SAN JUAN', valor='Mozos con inglés', abajo='También recepcionistas y quienes atienden al público', color='teal', de=p('nota1', 'mozos', -.15), a=p('nota2', 'esperan', -.05)), dict(tipo='tarjeta', arriba='CON LA MINERÍA', valor='Más extranjeros', abajo='Es lo que espera el sector hotelero y gastronómico', color='cobre', de=p('nota2', 'esperan', .02), a=f('noticia')),
     dict(tipo='tarjeta', arriba='PRIMER SEMESTRE', valor='Todavía no', abajo='Recién después esperan que se note la plata de la minería', color='rojo', de=p('dato', 'no', -.05), a=p('dato', 'o', -.05)), dict(tipo='tarjeta', arriba='TU VENTAJA', valor='Hay tiempo', abajo='Empezar ahora es llegar antes', color='teal', de=p('dato', 'tiempo', -.15), a=f('dato')),
     dict(tipo='lista', arriba='CURSOS DE INGLÉS', items=['Para el personal de los socios', 'En 2027 van a sumar más', 'Preguntá en tu trabajo'], tt=[p('curso', 'cursos', -.05), p('curso', 'dos', -.1), p('curso', 'preguntá', -.1)], color='teal', de=p('curso', 'asociación', -.1), a=f('curso'))]
def tiza(d, xy, tx, f, c, u, anc='lm'):   # escribe con tiza de izquierda a derecha
    from PIL import Image, ImageDraw
    if u <= 0: return
    x, y = xy; w = d.textlength(tx, font=f); L = Image.new('L', (W, H)); ImageDraw.Draw(L).text((x, y), tx, font=f, fill=255, anchor=anc); a = np.asarray(L).astype(np.float32); x0 = x - (w / 2 if anc[0] == 'm' else 0); X = np.arange(W); a = a * np.clip((x0 + (w + 20) * min(1, u) - X) / 8, 0, 1) * RUI(); return a, c, (x0 + w * min(1, u), y)
def RUI():
    if 'rui' not in C: import cv2; g = np.random.default_rng(5).normal(0, 1, (H, W)).astype(np.float32); g = cv2.GaussianBlur(g, (0, 0), 1.3); C['rui'] = np.clip(.92 + .75 * g / g.std() * .42, .25, 1.)
    return C['rui']
def pizarra(fr, t, dx):
    import short2d as Z; from PIL import Image, ImageDraw
    if t < P('clase0') - .4: return
    d = ImageDraw.Draw(Image.new('L', (4, 4))); B, Bl, Am = lambda s: Z.F(s), (250, 246, 232), (250, 210, 96); T = [((540, 296), '3 FRASES PARA ATENDER', B(50), Am, (t - P('clase0')) / .8, 'mm')]
    for i, (k, w, en_, es) in enumerate((('clase1', 'uelcam', 'Welcome! Table for two?', 'uélcom · téibol for tu'), ('clase2', 'ar', 'Are you ready to order?', 'ar iu rédi tu órder'), ('clase3', 'jir', 'Here is your bill', 'jir is ior bil'))): y = 408 + 134 * i; T += [((172, y - 46), ('PARA RECIBIR', 'PARA TOMAR EL PEDIDO', 'PARA COBRAR')[i], Z.F(32, 'Bold'), (160, 210, 196), (t - P(k)) / .5, 'lm'), ((172, y + 6), en_, B(60), Bl, (t - P(k, w) + .1) / 1.1, 'lm'), ((172, y + 60), es, Z.F(40, 'Bold'), Am, (t - P(k, w) - .6) / .8, 'lm')]
    for q in T:
        r = tiza(d, *q)
        if r is None: continue
        a, c, (cx, cy) = r; a = np.roll(a, int(dx), 1) if abs(dx) >= 1 else a; k = a[..., None] / 255.; fr *= 1 - k; fr += np.array(c, np.float32) * k
def pompa(fr, x, y, r, a=1.):   # burbuja de jabón de dibujito
    import cv2
    if r < 3 or a <= 0 or not (-r < x < W + r and -r < y < H + r): return
    m = np.zeros(fr.shape[:2], np.uint8); X0, Y0_, X1, Y1 = [int(max(0, v)) for v in (x - r - 6, y - r - 6, x + r + 7, y + r + 7)]; q = np.zeros((Y1 - Y0_, X1 - X0), np.uint8); c = lambda dx=0, dy=0: (int((x + dx - X0) * 16), int((y + dy - Y0_) * 16)); S = fr[Y0_:Y1, X0:X1]
    if S.shape[:2] != q.shape: q = q[:S.shape[0], :S.shape[1]].copy()
    for f, col, al in ((lambda q: cv2.circle(q, c(), int(r * 16), 255, -1, cv2.LINE_AA, 4), (226, 246, 250), .5), (lambda q: cv2.circle(q, c(), int(r * 16), 255, max(3, int(r * .11)), cv2.LINE_AA, 4), INK, .95), (lambda q: cv2.ellipse(q, c(), (int(r * .68 * 16), int(r * .68 * 16)), 0, 195, 260, 255, max(3, int(r * .15)), cv2.LINE_AA, 4), (255, 255, 255), 1.), (lambda q: cv2.ellipse(q, c(), (int(r * .74 * 16), int(r * .74 * 16)), 0, 20, 75, 255, max(2, int(r * .08)), cv2.LINE_AA, 4), (250, 170, 190), .9)): q[:] = 0; f(q); k = q[..., None] / 255. * al * a; S[:] = S * (1 - k) + np.array(col) * k
INK = (54, 34, 20)
def pompas():   # (nace, x0, y0, radio, sube, deriva, dura). Avisos chiquitos antes; fiesta al destapar
    if 'pom' in C: return C['pom']
    g = np.random.default_rng(12); L = []; bx, by = proy(TR + v3(0, .15, .3)); v0, _ = vuelo()
    for t0, n in ((P('gancho2', 'abajo'), 3), (P('gancho2', fin=True) - .1, 3), (P('final1', 'campana'), 3), (P('final2', 'traje') - .1, 4)): L += [(t0 + g.uniform(0, .35), bx + g.uniform(-110, 110), by - 6, g.uniform(9, 19), g.uniform(120, 190), g.uniform(-40, 40), g.uniform(1.0, 1.5)) for _ in range(n)]
    L += [(v0 + abs(g.normal(0, .12)), bx + g.uniform(-90, 90), by - 60, g.uniform(14, 52), g.uniform(330, 760), g.uniform(-160, 330), g.uniform(1.3, 2.7)) for _ in range(46)]; L += [(v0 + .6 + i * .16, bx + g.uniform(-90, 90), by - 70, g.uniform(10, 30), g.uniform(170, 300), g.uniform(-60, 120), g.uniform(1.4, 2.3)) for i in range(int((C['DUR'] - v0 - .6) / .16))]
    for i in range(7): L.append((C['ESC'][2][1] + .5 + i * .75, *MOST, g.uniform(8, 15), g.uniform(90, 150), g.uniform(-30, 30), 1.3))   # en 'dato' la campana espera en el mostrador y se le escapa alguna
    C['pom'] = L; return L
MOST = (861, 960)
def dibuja_pompas(fr, t, sc):
    for i, (n, x, y, r, su, de, du) in enumerate(pompas()):
        u = (t - n) / du
        if not 0 <= u < 1 or (sc in ('noticia', 'clase', 'curso')): continue
        k = 1 - (1 - u) ** 1.7; X = x + de * k + 12 * math.sin(u * 7 + i); Y = y - su * k * du / 1.6; q = min(1, u * 6)
        if u > .94: import cv2; [cv2.line(fr, (int(X + r * .8 * math.cos(b)), int(Y + r * .8 * math.sin(b))), (int(X + r * 1.35 * math.cos(b)), int(Y + r * 1.35 * math.sin(b))), (255, 255, 250), 3, cv2.LINE_AA) for b in np.linspace(0, 2 * math.pi, 7)[:-1]]; continue
        pompa(fr, X, Y, r * q)
def fichas(im, t):   # S O U P -> S O A P: cambia una sola letra
    import short2d as Z; from PIL import Image, ImageDraw
    a, b = P('final1', 'sup') - .12, P('final4') - .1; v = P('final3', 'soup') - .05
    if t < a: return
    fin = C['tr']['final4']['a'] + .22; q = 1 - sm(fin - .16, fin, t)
    if q <= 0: return
    fl = min(1, max(0, (t - v) / .34)); ancho = 176
    for i, c in enumerate('SOUP'):
        e = A.rebote((t - a - i * .05) / .3) if t > a + i * .05 else 0; ca = i == 2; nueva = ca and fl > .5; c = 'A' if nueva else c; sx = abs(math.cos(math.pi * fl)) if ca else 1.; dy = -34 * math.sin(math.pi * fl) if ca else 0; pul = 1 + (.10 * abs(math.sin((t - b) * 9)) if ca and t > b else 0); f = Image.new('RGBA', (190, 220)); d = ImageDraw.Draw(f); d.rounded_rectangle((6, 6, 184, 214), 30, fill=((226, 74, 60) if nueva else Z.TEAL) if ca else Z.CREAM, outline=Z.INK, width=9); d.text((95, 110), c, font=Z.F(150), fill=Z.CREAM if ca else Z.INK, anchor='mm'); s = max(.02, e * q * pul); f = Z.shadowed(f); f = f.resize((max(2, int(f.width * max(.04, sx) * s)), max(2, int(f.height * s))), Image.BILINEAR); im.alpha_composite(f, (int(W / 2 + (i - 1.5) * ancho * 1.08 - f.width / 2), max(0, int(300 + dy - f.height / 2))))
    s0 = P('final1', 'sopa') - .05; ja = P('final3', 'jabón') - .08
    for ini, hasta, tx, col in ((s0, v + .1, '= SOPA', Z.TEAL), (ja, 99, '= JABÓN', (206, 62, 48))):
        if ini < t < hasta: Z.put(im, pastilla(tx, col), W / 2, 500, A.rebote((t - ini) / .28) * q)
def pastilla(tx, col, s=78):
    import short2d as Z; from PIL import Image, ImageDraw
    k = ('pas', tx, col, s)
    if k not in C: w = int(Z.tw(tx, Z.F(s))) + 90; f = Image.new('RGBA', (w, s + 50)); d = ImageDraw.Draw(f); d.rounded_rectangle((5, 5, w - 6, s + 44), (s + 44) // 2, fill=col, outline=Z.INK, width=8); d.text((w / 2, (s + 50) / 2), tx, font=Z.F(s), fill=Z.CREAM, anchor='mm'); C[k] = Z.shadowed(f)
    return C[k]
def globo_cliente(im, t):   # el pedido llega de afuera de cuadro: falta una letra… y es la que importa
    import short2d as Z; from PIL import Image, ImageDraw
    a, b = P('gancho1', 'pidió') - .1, P('gancho1', fin=True) + .1; a2, b2 = P('final1', 'cliente') - .1, P('final1', 'sup') - .14
    for i, f, tx in ((a, b, 'SO_P, please!'), (a2, b2, 'SO_P, please!')):
        if not i < t < f: continue
        k = ('glo', tx)
        if k not in C: q = Image.new('RGBA', (760, 330)); d = ImageDraw.Draw(q); d.polygon([(600, 220), (752, 318), (500, 236)], fill=(255, 255, 250), outline=Z.INK, width=9); d.ellipse((8, 8, 730, 250), fill=(255, 255, 250), outline=Z.INK, width=9); d.polygon([(596, 214), (724, 298), (512, 230)], fill=(255, 255, 250)); d.text((369, 70), 'EL CLIENTE', font=Z.F(38), fill=Z.TEAL, anchor='mm'); d.text((369, 146), tx, font=Z.F(84), fill=Z.INK, anchor='mm'); C[k] = Z.shadowed(q)
        e = A.rebote((t - i) / .3); o = sm(f - .14, f, t); Z.put(im, C[k], 600 + 200 * (1 - e), 390, e * (1 - .4 * o), 2.5 * math.sin(t * 5), 1 - o)
def intriga(im, t):
    import short2d as Z; from PIL import Image, ImageDraw
    h = P('gancho1', 'pidió') - .16
    if t < h: Z.put(im, Z.outlined(('ME PIDIERON', 'UN PLATO', 'EN INGLÉS…'), 122, (2,)), W / 2, 330, .8 + .2 * A.rebote((t + .1) / .3), 0, 1 - sm(h - .14, h, t))
    a, b = P('gancho2', 'qué') - .05, C['ESC'][0][2] - .1; m = P('gancho2', 'te') - .05
    if a < t < b:
        o = 1 - sm(b - .14, b, t); Z.put(im, Z.outlined(('¿QUÉ HAY', 'ACÁ ABAJO?'), 124, (1,)), W / 2, 330, A.rebote((t - a) / .3), 0, o); x, y = proy(TR + v3(0, 1.1, 0)); k = 'fle'
        if k not in C: q = Image.new('RGBA', (170, 210)); d = ImageDraw.Draw(q); p = [(58, 8), (112, 8), (112, 104), (160, 104), (85, 200), (10, 104), (58, 104)]; d.polygon(p, fill=(255, 196, 40)); d.line(p + p[:2], fill=Z.INK, width=10, joint='curve'); C[k] = Z.shadowed(q)
        Z.put(im, C[k], x, y - 140 + 22 * abs(math.sin(t * 7)), .95 * A.rebote((t - a - .2) / .3) if t > a + .2 else 0, 0, o)
        if t > m: Z.put(im, pastilla('TE LO MUESTRO AL FINAL', (206, 62, 48), 54), W / 2, 520, A.rebote((t - m) / .3), 0, o)
def despedida(im, t):
    import short2d as Z
    a, s = P('chau', 'qué') - .1, P('chau', 'seguí') - .1
    if a < t < s: Z.put(im, Z.outlined(('¿QUÉ PALABRA', 'TE CUESTA?'), 118, (1,)), W / 2, 330, A.rebote((t - a) / .3), 0, 1 - sm(s - .14, s, t))
    if t > s: Z.put(im, Z.outlined(('SEGUÍ A',), 92, ()), W / 2, 260, A.rebote((t - s) / .3)); Z.put(im, pastilla('PEPA MINERA', Z.TEAL, 100), W / 2, 410, A.rebote((t - s - .1) / .3) if t > s + .1 else 0)
def grupos():   # subtítulos: de a 3 o 4 palabras, la que suena va en dorado
    if 'sub' in C: return C['sub']
    S = []
    for n, d in C['tr'].items():
        if d['esc'] == 'clase': continue
        w = palabras(n); i = 0; T = []
        for tk in d['tx'].split():
            l = 3 if tk.startswith('2027') else 1; T.append((tk, w[i][1], w[i + l - 1][2])); i += l
        assert i == len(w), (n, i, len(w)); g = []
        for k, x in enumerate(T):
            if g and sum(len(y[0]) + 1 for y in g) + len(x[0]) > 23: S.append(g); g = []
            g.append(x); largo = sum(len(y[0]) + 1 for y in g)
            if x[0][-1] in '.?!:…' or largo > 16 or (x[0][-1] == ',' and largo > 8): S.append(g); g = []
        g and S.append(g)
    for i, g in enumerate(S): S[i] = (g[0][1] - .06, min(g[-1][2] + .30, S[i + 1][0][1] - .06 if i + 1 < len(S) else 1e9), g)
    C['sub'] = S; return S
def subtitulo(im, t):
    import short2d as Z; from PIL import Image, ImageDraw
    for a, b, g in grupos():
        if not a <= t < b: continue
        on = max([i for i, x in enumerate(g) if x[1] - .03 <= t] or [0]); k = ('s', a, on)
        if k not in C:
            f = Z.F(66); tx = [x[0] for x in g]; w = [Z.tw(x + ' ', f) for x in tx]; q = Image.new('RGBA', (int(sum(w)) + 60, 120)); d = ImageDraw.Draw(q); x = 30
            for i, (s, l) in enumerate(zip(tx, w)): d.text((x, 60), s, font=f, fill=(255, 206, 60) if i == on else (255, 255, 255), stroke_width=9, stroke_fill=Z.INK, anchor='lm'); x += l
            C[k] = Z.shadowed(q, 5, 5, 120)
        Z.put(im, C[k], W / 2, 1780, .86 + .14 * A.rebote((t - a) / .2)); return
# ---------- armado ----------
def armador(d):
    import cv2, movimiento as Mo, pepa_viva as Vv, short2d as Z, carteles as Ca; from PIL import Image
    carga(); BG = cv2.imread(R + 'assets/backgrounds/comedor_sanjuan.png')[..., ::-1]; bi = R + 'assets/anim/campana_mostrador.png'; Q = cv2.imread(bi, -1) if os.path.exists(bi) else None; K = carteles(); CA = caidas()
    def fondo(c): x0 = int(round(c - W / 2)); return BG[FON:FON + H, max(0, x0):max(0, x0) + W].astype(np.float32).copy()
    def lente(n): return LUG[n]
    def figura(fr, t, dx):
        f = min(int(round(t * FPS)), int(C['DUR'] * FPS) - 1); im = cv2.imread(f'{d}/{f:04d}.png', -1)
        if im.shape[0] != HP: im = cv2.resize(im, (W, HP), interpolation=cv2.INTER_LINEAR)
        im = cv2.cvtColor(im, cv2.COLOR_BGRA2RGBA); e = pose(t); y = e.get('y', 0.); piso = A.PISO + BAJ; x = W / 2 + (e.get('x', 0) + .10) * PXU + dx; s = np.zeros((H, W), np.uint8); cv2.ellipse(s, (int(x), piso - 15), (int(255 * (1 - .35 * min(1, y))), int(46 * (1 - .35 * min(1, y)))), 0, 0, 360, 255, -1, cv2.LINE_AA); k = cv2.GaussianBlur(s, (0, 0), 5)[..., None] / 255. * .42; fr *= 1 - k; fr += np.array((48, 28, 22), np.float32) * k; z = np.zeros((H, W, 4), np.uint8); z[A.Y0 + BAJ:A.Y0 + BAJ + HP] = im[:H - A.Y0 - BAJ]
        if abs(dx) >= 1: z = cv2.warpAffine(z, np.float32([[1, 0, dx], [0, 1, 0]]), (W, H))
        Vv.sobre(fr, Vv.pre(z))
    def mostrador(fr, n, dx):   # la bandeja tapada espera en la barra mientras Pepa cuenta la noticia
        if n == 'dato' and Q is not None: x, y = int(MOST[0] + dx - Q.shape[1] / 2), 1066 - Q.shape[0]; z = np.zeros((H, W, 4), np.uint8); a, b = max(0, x), min(W, x + Q.shape[1]); (z.__setitem__((slice(y, y + Q.shape[0]), slice(a, b)), cv2.cvtColor(Q, cv2.COLOR_BGRA2RGBA)[:, a - x:b - x]) if b > a else 0); Vv.sobre(fr, Vv.pre(z))
    def cuadro(t):
        n, a, b = en(t); i = [e[0] for e in C['ESC']].index(n); sig = C['ESC'][i + 1] if i + 1 < len(C['ESC']) else None; ant = C['ESC'][i - 1] if i else None; tr = None
        if ant and t < a + PAN / 2 and LUG[ant[0]] != LUG[n]: tr = (ant[0], n, a)
        if sig and t >= b - PAN / 2 and LUG[sig[0]] != LUG[n]: tr = (n, sig[0], b)
        if tr:   # paneo rápido de un sector al otro, con barrido
            u = (t - tr[2] + PAN / 2) / PAN; w = Mo.MUEVE(u); c0, c1 = LUG[tr[0]], LUG[tr[1]]; c = c0 + (c1 - c0) * w; fr = fondo(c); mostrador(fr, tr[0], c0 - c); mostrador(fr, tr[1], c1 - c)
            if 'clase' in tr[:2]: pizarra(fr, t, LUG['clase'] - c)
            for nn, cc, tt in ((tr[0], c0, min(t, tr[2] - 1.01 / FPS)), (tr[1], c1, max(t, tr[2] + .01 / FPS))):
                if abs(cc - c) < W + 200: figura(fr, tt, cc - c)
            v = abs(c1 - c0) * 6 * u * (1 - u) / PAN / FPS * .62; k = int(v) | 1; fr = cv2.blur(fr, (k, 1)) if k > 3 else fr
        else:
            fr = fondo(LUG[n]); mostrador(fr, n, 0)
            if n == 'clase': pizarra(fr, t, 0)
            if n == 'dato': dibuja_pompas(fr, t, n)
            figura(fr, t, 0)
            if n != 'dato': dibuja_pompas(fr, t, n)
        for ti in CA: 0 < t - ti < .6 and [Vv.polvo(fr, W / 2 + q, A.PISO + BAJ, (t - ti) / .6, 1.3, 40 + (q > 0)) for q in (-170, 190)]
        fr = Mo.golpe(fr.clip(0, 255).astype(np.uint8), t, CA); im = Image.fromarray(fr).convert('RGBA')
        for c in K:
            if not c['de'] < t < c['a']: continue
            if c['tipo'] == 'lista': g = Ca.lista({**c, 'en': c['tt']}, t); e = A.rebote((t - c['de']) / .33); o = sm(c['a'] - .16, c['a'], t); Z.put(im, g, W / 2, 380 - (1 - min(1, e)) * 110, e * (1 - .3 * o), 0, 1 - o)
            else: Mo.pone(im, c, t, W / 2, 370)
        globo_cliente(im, t); intriga(im, t); fichas(im, t); despedida(im, t); subtitulo(im, t); return Mo.cierre(np.asarray(im.convert('RGB')), t, C['DUR'], W / 2, 1200)
    return cuadro
def caidas(): p = P; return [p('gancho1', 'cualquier', .40), p('nota1', 'inglés', .35), p('dato', 'tiempo', .39), p('curso', 'dos', .42), vuelo()[0] + .42, p('chau', fin=True) + .65]
def armar(d, sal, a, b):
    import subprocess, cv2; cv2.setNumThreads(1); q = armador(d); p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'fast', '-threads', '1', '-pix_fmt', 'yuv420p', sal], stdin=subprocess.PIPE)
    for f in range(int(round(a * FPS)), int(round(min(b, C['DUR']) * FPS))): p.stdin.write(np.asarray(q(f / FPS)).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()
def eventos():
    p = P; v0, v1 = vuelo(); E = [(.05, 'whoosh'), (p('gancho1', 'pidió', -.1), 'pop_globo'), (p('gancho1', 'cualquier', -.02), 'boing'), (p('gancho1', 'cualquier', .40), 'caida'), (p('gancho2', 'qué', -.05), 'pop'), (p('gancho2', 'qué', .12), 'campanita'), (p('gancho2', 'abajo', .2), 'campanita'), (p('gancho2', 'te', -.05), 'sello')] + [(e[1] - .2, 'whoosh') for e in C['ESC'][1:-1]]
    E += [(c['de'], 'tarjeta') for c in carteles() if c['tipo'] == 'tarjeta'] + [(p('nota1', 'inglés', -.05), 'boing_baja'), (p('dato', 'no'), 'error'), (p('dato', 'espera', .05), 'lapiz'), (p('dato', 'tiempo', -.05), 'boing'), (p('dato', 'tiempo', .39), 'caida'), (p('dato', 'tiempo', .1), 'logro')] + [(x, 'lapiz') for x in (p('clase0'), p('clase1', 'uelcam'), p('clase2', 'ar'), p('clase3', 'jir'))] + [(p('clase0', 'tres'), 'tic')] + [(p('curso', 'asociación', -.1), 'tarjeta')] + [(x, 'pop') for x in (p('curso', 'cursos'), p('curso', 'dos', -.05), p('curso', 'preguntá', -.05))] + [(p('curso', 'dos', .42), 'caida')]
    E += [(p('final1', 'campana'), 'campanita'), (p('final1', 'cliente', -.1), 'pop_globo')] + [(p('final1', 'sup', -.12) + .05 * i, 'tic') for i in range(4)] + [(p('final1', 'sopa', -.05), 'pop'), (max(p('final2') - .05, v0 - 1.5), 'redoble'), (v0, 'explosion_chica'), (v0 + .02, 'boing'), (p('final3', 'soup'), 'sello'), (p('final3', 'jabón', -.08), 'pop'), (v1, 'caida'), (v1 + .02, 'campanita'), (v1 + .2, 'fanfarria'), (p('final4', 'letra', -.05), 'tic'), (p('chau', 'qué', -.1), 'pop'), (p('chau', 'seguí', -.1), 'pop'), (p('chau', 'pepa'), 'campanita'), (p('chau', fin=True) + .15, 'boing'), (p('chau', fin=True) + .65, 'caida')]
    return E
def sonido(sal, mudo=False):
    import banda as Ba, audio_reel as AR
    carga(); Ba.EV['explosion_chica'] = ('cartel', .7, -.2); D = C['DUR']; m, mus, fx = Ba.pista([(max(.02, t), n) for t, n in eventos() if t < D - .05], D, fondos=[(0, 'hotel')]); am = m - .5 * mus - fx; n = len(m); v = np.zeros(n, np.float32); SR = AR.SR
    if not mudo:
        for k, d in C['tr'].items(): x = lee(f'{DV}/{k}.wav', SR)[max(0, int(d['corte'][0] * SR)):int(d['corte'][1] * SR)].copy(); q = int(.015 * SR); x[:q] *= np.linspace(0, 1, q); x[-q:] *= np.linspace(1, 0, q); i = int(d['de'] * SR); v[i:i + len(x)] += x[:n - i]
        v *= .16 / np.sqrt((v[np.abs(v) > .02] ** 2).mean())
    d = np.clip(np.convolve(np.abs(v) > .02, np.ones(SR // 5) / (SR // 5), 'same') * 2.5, 0, 1)[:, None]; s0, v0 = [int(q * SR) for q in (P('final2', fin=True), vuelo()[0])]; cor = np.ones((n, 1)); cor[s0:v0] = .15   # la música se frena justo antes de destapar
    cor = np.convolve(cor[:, 0], np.ones(SR // 25) / (SR // 25), 'same')[:, None]; x = mus * .5 * (1 - .66 * d) * cor + fx * (1 - .35 * d) + am * (1 - .3 * d) + v[:, None] * .95; AR.guardar_wav(sal, np.tanh(x) if np.abs(x).max() > 1 else x)
if __name__ == '__main__':
    o = sys.argv[1]
    if o == 'letras':
        d = sys.argv[2]; import contextlib
        for n, tx, fo, _, _ in GU: L, T = Bo.letras(f'{d}/{n}.wav', fo or tx); json.dump(L, open(f'{d}/{n}.json', 'w'), ensure_ascii=False); print(n, round(L[0][1], 2), round(L[-1][2], 2), 'confianza', round(float(np.mean([l[3] for l in L])), 2), flush=True)
    elif o == 'tiempos': carga(); print(C['DUR'], [(a, round(b, 2), round(c, 2)) for a, b, c in C['ESC']])
    elif o == 'armar': armar(sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5]))
    elif o == 'sonido': sonido(sys.argv[2], 'mudo' in sys.argv)
    elif o == 'hoja':
        from PIL import Image; q = armador(sys.argv[2]); L = [Image.fromarray(np.asarray(q(float(x))).astype(np.uint8)).resize((432, 768), 1) for x in sys.argv[4].split(',')]; c = min(5, len(L)); h = Image.new('RGB', (c * 440, -(-len(L) // c) * 776)); [h.paste(x, (i % c * 440, i // c * 776)) for i, x in enumerate(L)]; h.save(sys.argv[3], quality=88)
    else:
        import bpy, pepa_3d as P3; V = P3.V; carga(); d = o; os.makedirs(d, exist_ok=True); s, cam = V.escena(W, HP, HP / PXU, 3., 6); cam.location = (0, -16 * math.cos(.12), 3. + 16 * math.sin(.12)); cam.rotation_euler = (math.pi / 2 - .12, 0, 0); s.render.use_persistent_data = True; s.render.threads_mode = 'FIXED'; s.render.threads = 1; p = P3.Pepa(); N = int(C['DUR'] * FPS)
        if sys.argv[2] == 'ver': i, n = [int(x) for x in sys.argv[4:6]] if len(sys.argv) > 5 else (0, 1); F = [int(round(float(x) * FPS)) for x in sys.argv[3].split(',')][i::n]; s.render.resolution_percentage = 50
        else: F = range(int(sys.argv[2]), N, int(sys.argv[3])); s.render.resolution_percentage = int(sys.argv[4]) if len(sys.argv) > 4 else 100
        for f in F:
            o = f'{d}/{f:04d}.png'
            if os.path.exists(o) and sys.argv[2] != 'ver': continue
            p.pose(pose(f / FPS)); s.render.filepath = o; bpy.ops.render.render(write_still=True); print('seg', f, flush=True)
