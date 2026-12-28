"""Actuación de Pepa 3D: señas, saludos, caminata, micrófono, paraguas y anteojos, con boca en español. Cada escena es una función t -> pose.
  b3/bin/python pipeline/actua_3d.py CARPETA parte partes | ver 1,2.5     cuadros sin fondo a 24 por segundo
  python3 pipeline/actua_3d.py armar CARPETA salida.mp4 [desde hasta]      fondos, lluvia, sol, sombra, voz, música y efectos
Las voces y los momentos de cada letra salen de boca_es.py (assets/voces/letras)."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, boca_es as Bo
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', ''); FPS, W, H, HP = 24, 1080, 1920, 1500; PXU, PISO = 178.6, 1530; v3 = lambda *a: np.array(a, float); sm = lambda a, b, t: (lambda u: u * u * (3 - 2 * u))(min(1., max(0., (t - a) / (b - a)))); com = lambda t: math.cos(2 * math.pi * t)
# señas para la mano del lado izquierdo de la pantalla: muñeca, dedos, palma, forma, codo, sigue el giro (0: siempre al costado de la pantalla; 1: gira con ella)
G = dict(abre=((-1.50, 2.24, .10), (-1, .26, 0), (0, .1, 1), 'palma', (-.2, -1, .2), 0), suelta=((-1.24, 1.60, .16), (-.12, -1, .1), (0, 0, -1), 'punio', (-1, 0, -.1), .5), cintura=((-.98, 1.74, .30), (.75, -.6, .15), (0, 0, -1), 'punio', (-1, .15, -.1), .6), saluda=((-1.72, 2.98, .15), (-.25, 1, 0), (0, 0, 1), 'abierta', (-1, -.8, 0), .15), senala=((-1.62, 2.55, .25), (-1, .3, .1), (0, 0, 1), 'senala', (-.2, -1, 0), .1), presenta=((-1.50, 2.72, .45), (-.75, .65, .1), (0, .3, 1), 'palma', (-.6, -1, .1), .2),
    pecho=((-.72, 1.80, 1.02), (.95, .25, .1), (0, 0, -1), 'palma', (-1, -.4, .3), 1), venia=((-1.12, 3.02, .72), (.62, .75, .05), (.1, -.4, .9), 'palma', (-1, -.2, .1), 1), casco=((-1.05, 3.12, .62), (.55, .8, .1), (.1, -.1, -1), 'agarra', (-1, -.3, .1), 1), arriba=((-1.62, 3.42, .1), (-.35, 1, 0), (0, 0, 1), 'abierta', (-1, -.5, 0), .1), lluvia=((-1.62, 2.40, .55), (-.9, .1, .3), (0, 1, .25), 'palma', (-.3, -1, .1), .2), mic=((-.86, 1.32, 1.12), (.8, .3, .2), (.2, 0, -1), 'agarra', (-1, -.3, .6), 1), paraguas=((-.98, 1.98, .62), (-.3, .6, .6), (1, 0, .3), 'agarra', (-1, -.8, 0), 1), beso=((-.32, 1.98, 1.22), (.35, 1, 0), (0, 0, -1), 'palma', (-1, -.4, .4), 1), sopla=((-1.12, 2.30, 1.0), (-.8, .5, .3), (0, .45, 1), 'palma', (-1, -.8, .3), .7))
def esp(g): m, a, n, f, p, s = g; return ((.22 - m[0], m[1], m[2]), (-a[0], a[1], a[2]), (-n[0], n[1], n[2]), f, (-p[0], p[1], p[2]), s)
def rebote(u): u = min(1., max(0., u)); return 1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2   # llega, se pasa un poquito y vuelve
def brazo(K, t, lado, dur=.34):   # K: [(momento, seña)]
    i = max([k for k, (a, _) in enumerate(K) if a <= t] or [0]); g1 = G[K[i][1]]; g0 = G[K[i - 1][1]] if i else g1; u = (t - K[i][0]) / dur if i else 1.; g0, g1 = (esp(g0), esp(g1)) if lado == 'd' else (g0, g1); w = rebote(u); L = lambda j: np.array(g0[j], float) * (1 - w) + np.array(g1[j], float) * w
    m = L(0); arco = math.sin(math.pi * min(1., max(0., u))); d = np.linalg.norm(np.array(g1[0]) - np.array(g0[0])); m = m + v3((-1 if lado == 'i' else 1) * .16 * arco * min(1, d), 0, .22 * arco * min(1, d)); x = min(1., max(0., u)); n = np.array(g0[2]) * (1 - x) + np.array(g1[2]) * x + 1e-3; return dict(zip([q + lado for q in 'm a n g p'.split()] + ['sigue_' + lado], (m, L(1) + 1e-3, n, g0[3] if u < .45 else g1[3], L(4) + 1e-3, g0[5] * (1 - x) + g1[5] * x)))
def llave(K, t, dur=.4):   # canales sueltos: [(t, valor)]
    i = max([k for k, (a, _) in enumerate(K) if a <= t] or [0]); a = np.array(K[i - 1][1] if i else K[0][1], float); b = np.array(K[i][1], float); u = sm(0, 1, (t - K[i][0]) / dur) if i else 1.; r = a + (b - a) * u; return float(r) if r.ndim == 0 else tuple(r)
def parpado(t, B): p = min([1.] + [abs(2 * u - 1) * 1.15 - .15 if 0 <= (u := (t - b) / .17) <= 1 else 1. for b in B]); return max(0., p)
def anda(ph, amp, base=.21):   # caminata: apoyo de talón, planta, despegue de punta y vuelo con rodilla doblada. ph en ciclos (2 pasos)
    e = {}
    for k, d, x in (('i', 0., -.16), ('d', .5, .36)):
        q = (ph + d) % 1.; A = .56 * amp
        if q < .58: u = q / .58; z = A * (1 - 2 * u); y = 0.; pt = 20 * amp * (1 - sm(0, .16, u)) - 34 * amp * sm(.70, 1., u)
        else: u = (q - .58) / .42; s = sm(0, 1, u); z = -A + 2 * A * s; y = .34 * amp * math.sin(math.pi * u) ** 1.2; pt = amp * (-34 * (1 - sm(0, .5, u)) + 20 * sm(.55, 1., u))
        e['pie_' + k] = (x, y, z); e['pt_' + k] = pt
    b = 2 * math.pi * 2 * ph; e['baja'] = amp * (-.075 + .075 * math.cos(b - 2.6)); s = math.sin(2 * math.pi * ph - 1.65); e['inclina'] = 5. * amp; e['ladea'] = 2.6 * amp * math.sin(2 * math.pi * ph + 1.4); e['gira_t'] = 5 * amp * s; e['casco_g'] = (2.5 * amp * math.sin(b - 1.6), 0); e['_br'] = s; return e
def vel(amp, T): return 2 * .56 * amp / (.58 * T)   # unidades por segundo para que el pie apoyado no patine
VIENTO = 0.   # 0: día calmo (lo normal). 1: día de viento, se hamaca y se le mueve el casco. Se pone en 1 solo si la noticia o el pronóstico hablan de viento
def vida(e, t, hab=0.):   # respiración suave; el vaivén es solo con viento
    e['aplaste'] = e.get('aplaste', 0) + (.007 + .007 * VIENTO) * com(t * (.5 + .5 * VIENTO)); e['ladea'] = e.get('ladea', 0) + 1.3 * math.sin(t * 2.2) * (VIENTO + .5 * hab); e['casco_g'] = tuple(np.array(e.get('casco_g', (0, 0))) + (1.2 * VIENTO * com(t - .12), 0)); return e
def salto(t, t0, dur=.62, alt=.55):   # agacharse, estirarse, volar, caer
    u = (t - t0) / dur; y = alt * 4 * u * (1 - u) if 0 < u < 1 else 0.; a = -.14 * sm(t0 - .24, t0 - .06, t) * (1 - sm(t0 - .05, t0 + .05, t)) + .09 * sm(t0 - .02, t0 + .08, t) * (1 - sm(t0 + .12, t0 + .4, t)); q = t - t0 - dur; return y, a - (.15 * math.exp(-7 * q) * math.cos(17 * q) if 0 <= q < 1 else 0)
# ---------- voz ----------
VOZ = [('l3', 'assets/voces/pepa_hola_san_juan.mp3', 0., 1.49, .35), ('l1', 'audio/vicuna.wav', 0., 10.15, 6.60), ('l2', 'audio/vicuna.wav', 37.55, 41.84, 30.30)]   # letras, archivo, desde, hasta, entra
def lee(p, sr):
    import subprocess; return np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', R + p, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-']), np.float32)
DUR = 35.5; C = {}
def voz():
    if C: return
    v = np.zeros(int(DUR * 16000), np.float32); L = []
    for n, p, a, b, en in VOZ: x = lee(p, 16000)[int(a * 16000):int(b * 16000)]; i = int(en * 16000); v[i:i + len(x)] += x[:len(v) - i]; L += [[c, s - a + en, z - a + en] for c, s, z, _ in json.load(open(R + f'assets/voces/letras/letras_{n}.json'))] + [[' ', b - a + en, b - a + en]]
    k = 480; e = np.sqrt(np.convolve(v ** 2, np.ones(k) / k, 'same'))[::160]; e = np.clip(e / np.percentile(e[e > e.max() * .05], 85), 0, 1.1); C['env'] = lambda t: float(e[int(t * 100)]) if 0 <= int(t * 100) < len(e) else 0.; C['boca'] = Bo.curva(L, C['env'], FPS, DUR); C['L'] = L
def boca(t, ani=0.): q = C['boca'][min(len(C['boca']) - 1, int(t * FPS + 1e-6))]; return tuple(q)
# ---------- escenas ----------
ESC = [('hola', 0., 2.5), ('camina', 2.5, 6.5), ('noticia', 6.5, 17.2), ('lluvia', 17.2, 22.4), ('sol', 22.4, 26.0), ('saludos', 26.0, 30.0), ('cierre', 30.0, 35.5)]
FONDO = dict(hola='runa_avenida', camina='runa_avenida', noticia='estudio_noticias', lluvia='runa_vereda', sol='calor_finca', saludos='barriletes_plaza', cierre='mina_sanjuan')
def hola(t):
    k = math.sin((t - .3) * 11.5) * sm(.3, .5, t); e = {**brazo([(0, 'suelta'), (.12, 'cintura')], t, 'i'), **brazo([(0, 'suelta'), (.10, 'saluda'), (2.05, 'suelta')], t, 'd')}; q = 1 - sm(1.95, 2.1, t); e['md'] = e['md'] + v3(.15 * k * q, -.03 * abs(k), 0); e['ad'] = e['ad'] + v3(.42 * math.sin((t - .3) * 11.5 - .7) * q, 0, 0); y, a = salto(t, .28, .5, .28); g = llave([(0, 0), (.3, -9), (1.2, 7), (2.0, 0)], t, .5)
    return vida({**e, 'giro': g, 'y': y, 'aplaste': a, 'mira': llave([(0, (0, 0)), (1.2, (-.1, .1)), (2.05, (.5, 0))], t, .15), 'ceja': llave([(0, (0, 0)), (.35, (.8, .8)), (1.5, (.2, .2))], t, .2), 'boca': boca(t) if t < 1.75 else Bo.REPOSO, 'par': (parpado(t, (1.75,)),) * 2}, t)
def fase(t):   # arranca de parada, camina a 120 pasos por minuto y frena
    u = np.linspace(0, max(0., t), 60); am = np.array([sm(.15, .7, x) * (1 - sm(3.1, 3.55, x)) for x in u]); return float(np.trapezoid(np.clip(am * 1.35, 0, 1), u)), float(am[-1])
def camina(t):
    ph, am = fase(t); e = anda(ph + .30, am); s = e.pop('_br'); g = llave([(0, 0), (.05, 57), (2.0, 40), (3.15, 0)], t, .5); pasito = am
    q = dict(mi=v3(-1.02 - .10 * abs(s), 1.74 + .10 * abs(s), .78 * s), md=v3(1.24 + .10 * abs(s), 1.74 + .10 * abs(s), -.78 * s)); A = {}
    for k, l in (('i', -1), ('d', 1)): b = brazo([(0, 'suelta')] + ([(3.35, 'saluda')] if k == 'd' else [(3.35, 'cintura')]), t, k); d = nz(q['m' + k] - v3(l * .9 + .1, 2.45, 0)); w = am; A.update(b); A['m' + k] = b['m' + k] * (1 - w) + q['m' + k] * w; A['a' + k] = np.array(b['a' + k]) * (1 - w) + (d + v3(0, 0, .25)) * w; A['n' + k] = np.array(b['n' + k]) * (1 - w) + v3(l * -1., 0, -.15) * w; A['p' + k] = np.array(b['p' + k]) * (1 - w) + v3(l * .5, 0, -1.) * w; A['sigue_' + k] = b['sigue_' + k] * (1 - w) + w
    k0 = 1 - sm(.0, .4, t) + sm(3.2, 3.6, t); e['pie_i'] = tuple(np.array(e['pie_i']) + ((-.27 * k0), 0, 0)); e['pie_d'] = tuple(np.array(e['pie_d']) + (.22 * k0, 0, 0)); e['abre'] = 66 * k0 + 9 * (1 - k0) if k0 > .2 else 9
    return {**e, **A, 'giro': g, 'mira': llave([(0, (.5, 0)), (.6, (0, 0)), (2.0, (-.45, .05)), (3.1, (0, 0))], t, .2), 'feliz': 0., 'boca': (1.0, .0 + .42 * sm(1.9, 2.2, t), 0, .5, 0, 1.), 'par': (parpado(t, (.05, 1.95, 3.1)),) * 2, 'ceja': (.3 + .3 * s * am, .3 + .3 * s * am), 'aplaste': .014 * com(t)}
nz = lambda v: v / (np.linalg.norm(v) + 1e-9)
GOL = (.35, 1.05, 1.75, 2.45, 3.3, 4.95, 5.6, 6.35, 7.0, 8.0, 8.55, 9.6)   # sílabas fuertes: acompaña con la cabeza
def noticia(t):   # micrófono en una mano; la otra explica
    tv = t - .10; e = {**brazo([(0, 'mic')], t, 'i'), **brazo([(0, 'cintura'), (.25, 'arriba'), (1.25, 'abre'), (2.5, 'presenta'), (4.55, 'saluda'), (5.5, 'senala'), (6.95, 'abre'), (7.95, 'pecho'), (8.95, 'presenta'), (10.2, 'cintura')], t, 'd')}; gol = sum(math.exp(-((tv - g) / .11) ** 2) for g in GOL); hab = C['env'](t + ESC[2][1]); y, a = salto(t, .42, .42, .22); f = math.sin(t * 5.1); e['md'] = e['md'] + v3(.04 * f, .07 * math.sin(t * 6.3) * (.3 + hab), 0)
    e['mi'] = e['mi'] + v3(0, .02 * gol, 0); g = llave([(0, 0), (1.2, -20), (2.5, 16), (4.5, -8), (5.5, 26), (7.0, -30), (7.95, 0), (9.0, 14), (10.2, 0)], t, .55); e['mic'] = ('i', (.12 + .02 * gol, 1, -.12), (.1, 0, 1), 0, 1.12)
    return vida({**e, 'giro': g, 'y': y, 'aplaste': a - .022 * gol, 'inclina': llave([(0, 0), (1.3, 3), (4.5, -3), (5.4, 2), (8.0, 0), (9.0, 4), (10.2, 0)], t) + 1.8 * gol, 'mira': llave([(0, (0, 0)), (1.3, (.35, 0)), (2.5, (-.2, .1)), (3.3, (0, 0)), (5.55, (.75, .1)), (6.3, (0, 0)), (7.0, (.45, 0)), (9.0, (-.1, 0))], t, .12), 'ceja': (.35 + .6 * gol, .35 + .6 * gol) if t < 9 else llave([(0, (.3, .3)), (9.0, (1., .1))], t, .2), 'boca': boca(t + ESC[2][1]) if t < 10.2 else Bo.REPOSO, 'par': (parpado(t, (1.2, 2.5, 4.42, 6.95, 8.9, 10.2)),) * 2, 'casco_g': (2.2 * gol, 0)}, t, hab)
def lluvia(t):   # siente una gota, mira para arriba, ¡paf! paraguas
    ab = 1.50; e = {**brazo([(0, 'cintura'), (1.12, 'paraguas')], t, 'i', .3), **brazo([(0, 'suelta'), (.30, 'lluvia'), (1.3, 'suelta'), (2.2, 'presenta'), (3.6, 'lluvia')], t, 'd')}; q = t - ab; k = sm(0, .12, q) * (1 + .30 * math.exp(-9 * max(0, q)) * math.cos(24 * max(0, q))) if q > 0 else 0; bal = math.sin(math.pi * t) * sm(1.8, 2.4, t)
    if t > 1.2: e['paraguas'] = ('i', (.20 + .05 * bal, 1, -.08), (math.sin(.5 * t), 0, math.cos(.5 * t)), 0., 1.); e['abre_par'] = max(.10, k)
    y, a = salto(t, ab, .36, .18); e['mi'] = e['mi'] + v3(0, .03 * bal, 0)
    return vida({**e, 'giro': llave([(0, 0), (.3, 22), (1.2, -6), (2.3, 14), (3.7, 24), (4.6, 0)], t, .5) + 4 * bal, 'x': .12 * bal, 'y': y, 'aplaste': a, 'mira': llave([(0, (0, 0)), (.35, (.7, -.1)), (.8, (.1, .95)), (1.5, (0, 0)), (2.3, (-.2, .1)), (3.7, (.7, .3)), (4.5, (0, 0))], t, .12), 'inclina': llave([(0, 0), (.8, -7), (1.45, 0), (3.7, -3), (4.5, 0)], t), 'ceja': llave([(0, (0, 0)), (.35, (.7, .7)), (.8, (1.1, 1.1)), (1.6, (.4, .4))], t, .15), 'boca': llave([(0, Bo.REPOSO), (.8, Bo.F['o']), (1.45, Bo.FELIZ), (2.5, (1.05, .45, 0, .5, 0, 1.)), (4.5, Bo.REPOSO)], t, .16), 'par': (parpado(t, (.7, 2.3, 3.65)),) * 2}, t)
def sol(t):   # calor: se pone los anteojos
    q = sm(.55, .85, t); e = {**brazo([(0, 'suelta'), (.15, 'venia'), (.95, 'cintura')], t, 'i', .3), **brazo([(0, 'suelta'), (.15, 'venia'), (.95, 'presenta'), (2.4, 'saluda')], t, 'd', .3)}
    if t < .95: d = sm(.1, .4, t) * (1 - sm(.8, .95, t)); e['mi'] = e['mi'] + v3(.12, -.42, .45) * d; e['md'] = e['md'] + v3(-.12, -.42, .45) * d; e['ai'] = np.array(e['ai']) * (1 - d) + v3(.35, 1, .1) * d; e['ad'] = np.array(e['ad']) * (1 - d) + v3(-.35, 1, .1) * d
    if t > .3: e['anteojos'] = 1.6 * (1 - sm(.32, .72, t)) if t < .72 else .0
    b = math.sin(2 * math.pi * t) * sm(1.1, 1.4, t); return vida({**e, 'giro': llave([(0, 0), (1.0, -24), (2.3, 18), (3.2, 0)], t, .45), 'ladea': 5 * b, 'x': .10 * b, 'baja': -.05 * abs(b), 'gira_t': 6 * b, 'boca': llave([(0, Bo.F['i']), (.75, Bo.REPOSO), (1.0, Bo.F['i']), (2.3, Bo.FELIZ)], t, .15), 'par': (.55, .55) if t < .7 else (1., 1.), 'ceja': llave([(0, (-.5, -.5)), (.9, (1.1, 1.1)), (1.3, (.4, .4))], t, .15), 'mira': (0, 0), 'inclina': llave([(0, 4), (.8, -4), (1.4, 0)], t)}, t)
def saludos(t):   # 1) venia al casco  2) se saca el casco y hace la reverencia  3) beso
    e = {**brazo([(0, 'suelta'), (.10, 'venia'), (.95, 'casco'), (2.45, 'cintura')], t, 'i', .28), **brazo([(0, 'cintura'), (1.3, 'presenta'), (2.45, 'beso'), (3.0, 'sopla')], t, 'd', .3)}; k = sm(1.22, 1.55, t) * (1 - sm(2.0, 2.35, t)); 
    e['casco'] = v3(-.62 * k, .62 * k, .10 * k); e['casco_g'] = (-6 * k, -26 * k); e['mi'] = e['mi'] + v3(-.62 * k, .55 * k, .05 * k); venia = sm(.62, .70, t) * (1 - sm(.72, .9, t)); e['mi'] = e['mi'] + v3(-.22 * venia, .16 * venia, .1 * venia); be = 2.62 < t < 3.0
    return vida({**e, 'giro': llave([(0, 0), (.1, -12), (1.0, 10), (2.4, -6), (3.3, 0)], t, .4), 'inclina': 17 * k + llave([(0, 0), (2.45, 3), (3.0, -4), (3.6, 0)], t, .25), 'baja': -.06 * k, 'boca': llave([(0, Bo.REPOSO), (.95, Bo.FELIZ), (2.45, Bo.F['u']), (3.12, Bo.FELIZ), (3.8, Bo.REPOSO)], t, .16), 'feliz': 1. if 1.5 < t < 2.05 or 2.66 < t < 2.98 else 0., 'par': (parpado(t, (.95, 2.4, 3.6)),) * 2, 'ceja': (.6, .6), 'mira': (0, 0) if t < 2.95 else llave([(0, (0, 0)), (3.0, (.3, .2)), (3.7, (0, 0))], t, .15)}, t)
def cierre(t):   # con su voz: seguí a Pepa Minera
    tv = t + ESC[6][1]; e = {**brazo([(0, 'cintura'), (.25, 'pecho'), (1.15, 'senala'), (1.95, 'presenta'), (2.75, 'cintura'), (4.35, 'arriba')], t, 'i'), **brazo([(0, 'suelta'), (1.55, 'senala'), (2.3, 'presenta'), (3.0, 'saluda')], t, 'd')}; q = sm(3.2, 3.5, t); z = math.sin((t - 3.2) * 11.5) * q; e['md'] = e['md'] + v3(.15 * z, 0, 0); e['ad'] = e['ad'] + v3(.42 * math.sin((t - 3.2) * 11.5 - .7) * q, 0, 0); h = C['env'](tv); y, a = salto(t, 4.45, .55, .5)
    if t > 4.5: z2 = math.sin((t - 4.5) * 11.5); e['mi'] = e['mi'] - v3(.12 * z2, 0, 0)
    return vida({**e, 'giro': llave([(0, 0), (.3, 10), (1.15, -18), (1.6, 18), (2.4, -8), (3.1, 8), (4.3, 0)], t, .4), 'y': y, 'aplaste': a - .02 * h, 'inclina': 2.2 * h, 'mira': llave([(0, (0, 0)), (1.2, (-.6, .1)), (1.6, (.6, .1)), (2.2, (0, 0))], t, .12), 'ceja': (.3 + .6 * h, .3 + .6 * h), 'feliz': 1. if 4.6 < t < 5.4 else 0., 'boca': boca(tv) if t < 4.4 else llave([(0, Bo.REPOSO), (4.42, Bo.FELIZ)], t, .15), 'par': (parpado(t, (1.1, 2.35, 3.9)),) * 2}, t, h)
def en(t): n, a, b = next((x for x in ESC if x[1] <= t < x[2]), ESC[-1]); return n, t - a, b - a
def pose(t): n, u, _ = en(t); e = globals()[n](u); e.setdefault('inclina', 0.); return e
if __name__ == '__main__' and sys.argv[1] not in ('armar', 'sonido'):
    import bpy, pepa_3d as P3; V = P3.V; voz(); d = sys.argv[1]; os.makedirs(d, exist_ok=True); s, cam = V.escena(W, HP, HP / PXU, 3., 6); cam.location = (0, -16 * math.cos(.12), 3. + 16 * math.sin(.12)); cam.rotation_euler = (math.pi / 2 - .12, 0, 0); s.render.use_persistent_data = True; s.render.threads_mode = 'FIXED'; s.render.threads = 1; p = P3.Pepa(); par = None
    if sys.argv[2] == 'ver': i, n = [int(x) for x in sys.argv[4:6]] if len(sys.argv) > 4 else (0, 1); L = [int(round(float(x) * FPS)) for x in sys.argv[3].split(',')][i::n]; s.render.resolution_percentage = 50
    else: L = range(int(sys.argv[2]), int(DUR * FPS), int(sys.argv[3]))
    for f in L:
        o = f'{d}/{f:04d}.png'
        if os.path.exists(o) and sys.argv[2] != 'ver': continue
        p.pose(pose(f / FPS)); s.render.filepath = o; t0 = __import__('time').time(); bpy.ops.render.render(write_still=True); print('seg', f, round(__import__('time').time() - t0, 2), flush=True)

# ---------- armado ----------
def corazon(fr, x, y, r, a, gi):
    import cv2; u = np.linspace(0, 2 * math.pi, 50); P = np.c_[16 * np.sin(u) ** 3, -(13 * np.cos(u) - 5 * np.cos(2 * u) - 2 * np.cos(3 * u) - np.cos(4 * u))] / 16 * r; cg, sg = math.cos(gi), math.sin(gi); P = P @ np.array([[cg, sg], [-sg, cg]]) + (x, y); m = np.zeros(fr.shape[:2], np.uint8); cv2.fillPoly(m, [np.int32(P * 16)], 255, cv2.LINE_AA, 4); b = np.zeros_like(m); cv2.polylines(b, [np.int32(P * 16)], True, 255, max(3, int(r * .16)), cv2.LINE_AA, 4)
    for q, c in ((m, (226, 74, 60)), (b, (54, 34, 20))): k = q[..., None] / 255. * a; fr[:] = fr * (1 - k) + np.array(c) * k
def gotas(fr, t, k, delante, tope=None, n=170):   # lluvia de dibujito: rayitas inclinadas. Las de adelante rebotan en lo primero que tocan (el paraguas)
    import cv2; g = np.random.default_rng(3 + delante); x0, v, fa, l = g.uniform(-100, W + 200, n), g.uniform(1500, 2100, n) * (1. if delante else .75), g.uniform(0, 1, n), g.uniform(34, 62, n); m = np.zeros(fr.shape[:2], np.uint8); sp = np.zeros_like(m)
    for i in range(int(n * k)):
        ciclo = (H + 200) / v[i]; q = (t / ciclo + fa[i]) % 1.; y = q * (H + 200) - 100; x = x0[i] - (.03 + .13 * VIENTO) * y; suelo = PISO + 60 + 250 * fa[(i * 7) % n]; xi = int(np.clip(x, 0, W - 1)); lim = min(suelo, tope[xi] if delante and tope is not None and i % 3 else 9999)
        if y < lim: cv2.line(m, (int(x), int(y)), (int(x + (.03 + .13 * VIENTO) * l[i]), int(y - l[i])), 255, 4 if delante else 3, cv2.LINE_AA)
        elif y < lim + v[i] * .10 and 0 < x < W: u = (y - lim) / (v[i] * .10); [cv2.circle(sp, (int(x + s_ * 16 * u), int(lim - 15 * math.sin(math.pi * u * .8))), 4, 255, -1, cv2.LINE_AA) for s_ in (-1, .2, 1)]
    for q, a in ((m, .62 if delante else .4), (sp, .8)): z = q[..., None] / 255. * a; fr[:] = fr * (1 - z) + np.array((206, 230, 240)) * z
def armar(d, sal, a=0., b=DUR):
    import cv2, subprocess, movimiento as Mo, banda as Ba, audio_reel as AR, pepa_viva as Vv
    voz(); BG = {}; piso = PISO
    def fondo(n, desp):
        if n not in BG: q = cv2.imread(R + f'assets/backgrounds/{n}.png')[..., ::-1]; k = H * 1.04 / q.shape[0]; BG[n] = cv2.resize(q, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)
        q = BG[n]; x = np.clip(q.shape[1] / 2 + desp, W / 2 + 1, q.shape[1] - W / 2 - 1); return cv2.getRectSubPix(q, (W, H), (float(x), q.shape[0] / 2)).astype(np.float32)
    tt = np.arange(0, 4.01, .02); f_ = np.array([fase(x) for x in tt]); av = np.r_[0, np.cumsum(np.diff(f_[:, 0]) * 2 * .56 * f_[1:, 1] / .58)] * PXU * np.sin(np.radians(52)); total = av[-1]
    def cuadro(f):
        t = f / FPS; n, u, du = en(t); desp = {'hola': -total / 2, 'camina': -total / 2 + np.interp(u, tt, av), 'cierre': 0.}.get(n, 14 * VIENTO * math.sin(u * .7)); fr = fondo(FONDO[n], desp); im = cv2.cvtColor(cv2.imread(f'{d}/{f:04d}.png', -1), cv2.COLOR_BGRA2RGBA)
        if n == 'lluvia': k = sm(0, .5, u) * .9 + .1; L = fr.mean(-1, keepdims=True); fr = (fr * .45 + L * .55) * np.array((.60, .70, .84)); gotas(fr, t, k, 0)
        if n == 'sol': fr = np.minimum(255, fr * np.array((1.05, 1.0, .90)) + 6)
        dy = BAJA.get(n, 0); piso = PISO + dy; e = pose(t); y = e.get('y', 0.); x = W / 2 + (e.get('x', 0) + .10) * PXU; s = np.zeros((H, W), np.uint8); cv2.ellipse(s, (int(x), piso - 15), (int(250 * (1 - .35 * min(1, y)) * (.72 if n == 'camina' and .3 < u < 3.2 else 1)), int(44 * (1 - .35 * min(1, y)))), 0, 0, 360, 255, -1, cv2.LINE_AA); k = cv2.GaussianBlur(s, (0, 0), 5)[..., None] / 255. * .42; fr = fr * (1 - k) + np.array((48, 28, 22)) * k
        z = np.zeros((H, W, 4), np.uint8); z[Y0 + dy:Y0 + dy + HP] = im[:H - Y0 - dy]; fr = fr.astype(np.float32); Vv.sobre(fr, Vv.pre(z))
        if n == 'lluvia': al = z[..., 3] > 128; tope = np.where(al.any(0), al.argmax(0), 9999); gotas(fr, t, sm(0, .5, u) * .9 + .1, 1, tope, 110)
        if n == 'saludos' and u > 3.08:
            for i, (dx, sube, r, re) in enumerate(((150, 190, 40, 0), (215, 330, 30, .12), (70, 380, 26, .2))): q = (u - 3.08 - re) / .85; (corazon(fr, W / 2 + 190 + dx * q + 14 * math.sin(q * 9 + i), 1130 + BAJA['saludos'] - sube * q, r * min(1, q * 5), 1 - sm(.7, 1., q), .25 * math.sin(q * 7 + i)) if 0 < q < 1 else 0)
        for s0, ti in CAI:
            if 0 < t - ti < .6: [Vv.polvo(fr, W / 2 + q, piso, (t - ti) / .6, 1.4, 40 + (q > 0)) for q in (-170, 190)]
        return Mo.golpe(fr.clip(0, 255).astype(np.uint8), t, [c_[1] for c_ in CAI])
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '18', '-preset', 'fast', '-threads', '1', '-pix_fmt', 'yuv420p', sal], stdin=subprocess.PIPE)
    for f in range(int(round(a * FPS)), int(round(b * FPS))):
        fr = cuadro(f); t = f / FPS
        for n, q0, q1 in ESC[1:]:   # iris entre lugares distintos
            if q0 <= t < q0 + .5 and FONDO[n] != FONDO[en(q0 - .01)[0]]: fr = Mo.iris(cuadro(int(q0 * FPS) - 1), fr, (t - q0 + 1 / FPS) / .5, W / 2, 1080)
        p.stdin.write(np.asarray(Mo.cierre(fr, t, DUR, W / 2, 1060)).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()
BAJA = dict(noticia=235, lluvia=130, hola=60, camina=60, saludos=60)   # en estos fondos se para más abajo, sobre el piso de verdad
Y0 = 236; CAI = [('hola', .78), ('noticia', 6.5 + .84), ('lluvia', 17.2 + 1.86), ('cierre', 35.0)]
def sonido(sal):
    import banda as Ba, audio_reel as AR
    pasos = []; ph0 = 0
    for t in np.arange(0, 4, 1 / 48): ph, am = fase(t); k = math.floor((ph + .30) * 2); pasos += [2.5 + t] if k != ph0 and am > .3 else []; ph0 = k
    ev = [(.28, 'boing'), (.78, 'caida'), (2.6, 'whoosh')] + [(x, 'tic') for x in pasos] + [(6.5, 'whoosh'), (6.92, 'boing'), (7.34, 'caida'), (17.2, 'whoosh'), (17.55, 'tic'), (17.9, 'tic'), (18.7, 'boing'), (18.72, 'pop'), (19.06, 'caida'), (22.4, 'whoosh'), (23.12, 'pop'), (23.3, 'campanita'), (26., 'whoosh'), (26.42, 'tic'), (27.25, 'pop'), (28.32, 'caja'), (29.1, 'campanita'), (30., 'whoosh'), (34.45, 'boing'), (35., 'caida')]
    m, mus, fx = Ba.pista(ev, DUR, fondos=[(0, 'mina_'), (6.5, 'oficina'), (17.2, 'calle'), (22.4, 'finca'), (26., 'plaza'), (30., 'mina_')]); am = m - .5 * mus - fx; n = len(m); v = np.zeros(n, np.float32)
    for _, p, a, b, en_ in VOZ: x = lee(p, AR.SR)[int(a * AR.SR):int(b * AR.SR)].copy(); q = int(.02 * AR.SR); x[:q] *= np.linspace(0, 1, q); x[-q:] *= np.linspace(1, 0, q); i = int(en_ * AR.SR); x = x * (.16 / np.sqrt((x[np.abs(x) > .02] ** 2).mean())); v[i:i + len(x)] += x[:n - i]
    g = np.random.default_rng(1).normal(0, 1, n + 1); g = np.convolve(np.diff(g), np.ones(3) / 3, 'same')[:n]; tt = np.arange(n) / AR.SR; ll = g / g.std() * .022 * np.clip((tt - 17.2) / .5, 0, 1) * np.clip((22.4 - tt) / .3, 0, 1)
    d = np.clip(np.convolve(np.abs(v) > .02, np.ones(AR.SR // 5) / (AR.SR // 5), 'same') * 2.5, 0, 1)[:, None]; x = mus * .5 * (1 - .66 * d) + fx * (1 - .35 * d) + am * (1 - .3 * d) + v[:, None] * .95 + ll[:, None]; AR.guardar_wav(sal, np.tanh(x) if np.abs(x).max() > 1 else x)
if __name__ == '__main__' and sys.argv[1] == 'armar': import cv2; cv2.setNumThreads(1); armar(sys.argv[2], sys.argv[3], *[float(x) for x in sys.argv[4:6]])
if __name__ == '__main__' and sys.argv[1] == 'sonido': sonido(sys.argv[2])
