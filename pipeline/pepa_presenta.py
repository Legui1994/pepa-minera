"""Pepa (dibujo original, pepa_original.py) presenta una noticia parada, sin la caminata: gestos, carteles y frases guardadas de SU voz.
  python3 pipeline/pepa_presenta.py voz episodes/ID.json            arma audio/ID.wav y las bocas (Rhubarb)
  python3 pipeline/pepa_presenta.py ver episodes/ID.json x.jpg 1,5  cuadros de control
  python3 pipeline/pepa_presenta.py video episodes/ID.json          publish/ID/short.mp4
Guion: dur, voz [{archivo, de, a, en}], fondos [[seg, nombre, corrimiento]], gestos [[seg, mano izq, mano der]], cara [[seg, giro, rol, mirx, miry, ceja]],
carteles [{de, a, tipo: texto|tarjeta, ...}], golpes [seg] (énfasis), saltos [seg], saluda [[de, a]], feliz [[de, a]]"""
import json, math, os, subprocess, sys
from functools import lru_cache
from multiprocessing import Pool
import cv2, numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import video_pepa3d as A, pepa_original as O, pepa_viva as Vv, short2d as Z, audio_reel as AR, movimiento as Mo, banda as Ba
R = A.R; W, H, FPS, GY, PX, CW, CH, PISO = 1080, 1920, 24, 1500, A.PX, A.CW, A.CH, A.PISO; sm, cl, canal = A.sm, A.cl, A.canal
G = dict(suelta=A.CI, saluda=O.SAL, pecho=A.PECHO, abre=A.ABRE, presenta=O.PRESENTA, cintura=A.CINTURA, aca=A.ACA, arriba=A.ARRIBA, lado=O.LADO, alto=O.ALTO); E = {}
def carga(p):
    E.clear(); E.update(json.load(open(p))); A.LLEGA = O.FRENTE = -9.; A.VIS = json.load(open(R + f'build/{E["id"]}_visemes.json'))['mouthCues'] if os.path.exists(R + f'build/{E["id"]}_visemes.json') else []
    E['gi'] = [(-1, 1, G[E['gestos'][0][1]])] + [(a, .3, G[i]) for a, i, _ in E['gestos'][1:]]; E['gd'] = [(-1, 1, A.esp(G[E['gestos'][0][2]]))] + [(a + .05, .32, A.esp(G[d])) for a, _, d in E['gestos'][1:]]
    A.pose = pose; A.alto_salto = salto
VU = .5
def salto(t): return max([0.] + [E.get("salto", .62) * 4 * u * (1 - u) for s in E['saltos'] if 0 < (u := (t - s) / VU) < 1])
def pose(t):
    e = {}; v = salto(t) / .72; cara = lambda j, suave=False: float(canal(t, [(-1, 1, E['cara'][0][j])] + [(c[0], .28, c[j]) for c in E['cara'][1:]], suave)); gol = sum(math.exp(-((t - g - .06) / .10) ** 2) for g in E['golpes'])
    e['giro'] = cara(1) + 2.2 * math.sin(t * 1.9); e['rol'] = cara(2) + 1.8 * math.sin(t * 2.3); e['mirx'], e['miry'], e['cej'] = cara(3, True), cara(4, True), cara(5, True) + .25 * gol; e['enojo'] = 0.; e['incl'] = 0.
    for l, s in (('i', 1), ('d', -1)): e['pie_' + l] = (s * (.50 + .1 * v), 0., 0.); e['g' + l] = s * (28 + 12 * v); e['t' + l] = 14 * v
    e['y'] = salto(t); e['alto'] = .020 * Mo.compas(t) + .05 * gol; a = -.025 * gol - .012 * Mo.compas(t)
    for s in E['saltos']: u = t - s - VU; a += .14 * sm(s - .2, s - .05, t) * (1 - sm(s - .04, s + .05, t)) - .07 * sm(s - .02, s + .05, t) * (1 - sm(s + .12, s + .4, t)) + (.13 * math.exp(-8 * u) * math.cos(19 * u) if u > 0 else 0)
    e['ap'] = a; e['casco'] = 0.
    for l, g, s in (('i', E['gi'], 1), ('d', E['gd'], -1)): e['m' + l], e['f' + l], e['p' + l], e['s' + l], e['c' + l] = A.manos(g, t, 0, 0, s); e['m' + l] = e['m' + l] + np.array((0, .035 * math.sin(t * 2.6 + s), 0))
    for a0, b0 in E['saluda']: k = sm(a0, a0 + .15, t) * (1 - sm(b0 - .15, b0, t)); w = math.sin((t - a0) * 12.5) * k; e['mi'] = e['mi'] + np.array((.24 * w, -.06 * abs(w), 0)); e['fi'] = e['fi'] + np.array((.42 * math.sin((t - a0) * 12.5 - .6) * k, 0, 0))
    e['bw'] = e['bs'] = e['br'] = 0; e['bo'] = 0; e['feliz'] = float(any(a0 < t < b0 for a0, b0 in E['feliz'])); p = 1.; b = 1.1; j = 0
    while b < E['dur']: u = (t - b) / .15; p = min(p, abs(2 * u - 1) * 1.1 - .1 if 0 <= u <= 1 else 1); b += (2.3, 3.1, 1.9, 2.7)[j % 4]; j += 1
    e['par_i'] = e['par_d'] = cl(p); return e
def muneca(t):   # sonrisa abierta al festejar y en los momentos marcados
    V0 = A.VIS
    if any(a0 < t < b0 for a0, b0 in E['feliz'] + E.get('sonrie', [])) and next((c['value'] for c in V0 if c['start'] <= t < c['end']), 'X') in 'XA': A.VIS = [dict(start=-1, end=999, value='D')]
    try: return O.cuadro(t)
    finally: A.VIS = V0
@lru_cache(8)
def fondo(n):   # llena el alto con un poco de aire para el paneo
    a = cv2.imread(R + f'assets/backgrounds/{n}.png')[..., ::-1]; k = max(H * 1.06 / a.shape[0], W * 1.08 / a.shape[1]); return cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)
def panea(i, t):
    a0, n, dx = E['fondos'][i]; b0 = E['fondos'][i + 1][0] if i + 1 < len(E['fondos']) else E['dur']; u = (t - a0) / (b0 - a0); z = 1.0 + .045 * u + .05 * (1 - sm(0, .3, t - a0)); a = fondo(n); h, w = a.shape[:2]
    x = np.clip((w - W) / 2 + dx + (14 * u - 7), 0, w - W); fr = cv2.warpAffine(a, np.float32([[z, 0, W / 2 - z * (x + W / 2)], [0, z, GY - z * (h - H * .04 - H + GY)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32); return fr, u
def escena(f):
    t = f / FPS; so_ = Vv.sobre; i = max(k for k, b in enumerate(E['fondos']) if b[0] <= t + 1e-6); fr, u = panea(i, t); q = (t - E['fondos'][i][0]) / Mo.IRIS
    if i and q < 1: fr = Mo.iris(panea(i - 1, t)[0], fr, q, W / 2, GY - 520)
    im = Image.new('RGBA', (W, H)); wv = math.sin(t * 2.2)
    for c in E['carteles']:
        if c['de'] <= t < c['a']:
            import carteles as Kt
            if c['tipo'] in ('lista', 'cuenta', 'barras'): g = Kt.cartel(c, t); m = min(1., 1000 / g.width, 470 / g.height); Mo.pone(im, c, t, W / 2, 165 + g.height * m / 2, m, wv); continue
            Mo.pone(im, c, t, W / 2, 365 if c['tipo'] == 'texto' else 390, 1., wv)
    so_(fr, Vv.pre(np.array(im))); return fr, u
def cuadro(f):
    t = f / FPS; so_ = Vv.sobre; fr, u = escena(f); e = 1.0 + .03 * u; p = Vv.pre(muneca(t).astype(np.uint8)); y = salto(t) * PX
    pj = cv2.warpAffine(p, np.float32([[e, 0, W / 2 - e * CW / 2], [0, e, GY - e * (CH - PISO)]]), (W, H)); el = np.zeros((H, W), np.float32); k = 1 - y / 260; cv2.ellipse(el, (W // 2, GY - 2), (int(265 * k), int(38 * k)), 0, 0, 360, .5 * k, -1, cv2.LINE_AA); el = cv2.GaussianBlur(el, (0, 0), 9)[..., None]; fr = fr * (1 - el) + el * np.array((44, 26, 24), np.float32)
    for s in E['saltos']: Vv.polvo(fr, W / 2 - 120, GY - 6, (t - s - VU) / .6, 1.4, 40); Vv.polvo(fr, W / 2 + 120, GY - 6, (t - s - VU) / .6, 1.4, 41)
    so_(fr, pj); return Image.fromarray(fr.clip(0, 255).astype(np.uint8))
CENTRO = None   # centro del iris final
def final(f): t = f / FPS; a = Mo.golpe(np.asarray(cuadro(f)), t, [s + VU for s in E['saltos']]); return Image.fromarray(Mo.cierre(a, t, int(E['dur'] * FPS) / FPS, *(CENTRO or (W / 2, GY - 330))))
def tramo(a):
    k, n = a; N = int(E['dur'] * FPS); o = R + f'build/_pp_{k}.mp4'; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'fast', '-crf', '17', '-threads', '1', '-pix_fmt', 'yuv420p', o], stdin=subprocess.PIPE)
    for f in range(N * k // n, N * (k + 1) // n): p.stdin.write(final(f).tobytes())
    p.stdin.close(); p.wait(); return o
def lee(p, sr): return np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', R + p, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-']), np.float32)
def voz():
    sr = 44100; v = np.zeros(int(E['dur'] * sr), np.float32)
    for c in E['voz']: x = lee(c['archivo'], sr)[int(c['de'] * sr):int(c['a'] * sr)].copy(); q = int(.025 * sr); x[:q] *= np.linspace(0, 1, q); x[-q:] *= np.linspace(1, 0, q); i = int(c['en'] * sr); v[i:i + len(x)] += x
    o = R + f'audio/{E["id"]}.wav'; AR.guardar_wav(o, np.c_[v, v]); w = R + f'build/{E["id"]}.16k.wav'; subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', o, '-ac', '1', '-ar', '16000', w]); subprocess.check_call([R + 'tools/Rhubarb-Lip-Sync-1.13.0-Linux/rhubarb', '-q', '-r', 'phonetic', '-f', 'json', '--extendedShapes', 'GHX', '-o', R + f'build/{E["id"]}_visemes.json', w])
def eventos():   # cada sonido nace del mismo dato que mueve la imagen, así caen en el mismo cuadro
    ev = [(b[0] + .12, 'whoosh') for b in E['fondos'][1:]] + [(s, 'boing') for s in E['saltos']] + [(s + VU, 'caida') for s in E['saltos']] + [(s, 'sello') for s in E.get('sellos', [])] + [tuple(x) for x in E.get('efectos', [])]
    for c in E['carteles']:
        q = c['tipo']; d = c['de']; largo = c['a'] - d; ev += [] if c.get('sigue') else [(d + .06, 'pop' if q == 'texto' else 'tarjeta')]
        if q == 'tarjeta': ev.append((d + 2.4 * Mo.PASO + .06, 'moneda' if '$' in c['valor'] else 'tic'))
        if q in ('lista', 'cuenta', 'barras'): ev += [(d + largo * k, 'moneda' if q == 'cuenta' else 'tic') for k in c['en'] if not (c.get('sigue') and k <= 0)]
    return ev
def sonido(o):   # la música se agacha cuando hablan; los efectos, apenas
    m, mus, fx = Ba.pista(eventos(), E['dur'], fondos=[(b[0], b[1]) for b in E['fondos']]); am = m - .5 * mus - fx; v = lee(f'audio/{E["id"]}.wav', AR.SR); v = np.pad(v, (0, max(0, len(m) - len(v))))[:len(m)]; n = AR.SR // 5
    d = np.clip(np.convolve(np.abs(v) > .02, np.ones(n) / n, 'same') * 2.5, 0, 1)[:, None]; x = mus * .5 * (1 - .66 * d) + fx * (1 - .35 * d) + am * (1 - .3 * d) + v[:, None] * .95; AR.guardar_wav(o, np.tanh(x * 1.0) if np.abs(x).max() > 1 else x)
def mira(o, T):
    with Pool(4) as p: F = p.map(final, [int(float(x) * FPS) for x in T.split(',')], 1)
    n = 6; h = Image.new('RGB', (n * 320, math.ceil(len(F) / n) * 569)); [h.paste(q.resize((316, 562)), (i % n * 320, i // n * 569)) for i, q in enumerate(F)]; h.save(o, quality=92)
def exporta():
    D = R + f'publish/{E["id"]}'; os.makedirs(D, exist_ok=True)
    with Pool(4) as p: L = p.map(tramo, [(k, 4) for k in range(4)])
    open(R + 'build/_pp.txt', 'w').write(''.join(f"file '{x}'\n" for x in L)); sonido(R + 'build/_pp.wav')
    subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', R + 'build/_pp.txt', '-i', R + 'build/_pp.wav', '-c:v', 'copy', '-af', 'acompressor=threshold=-20dB:ratio=3:attack=8:release=160:makeup=3,loudnorm=I=-14:TP=-1.5:LRA=7', '-ar', '44100', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', D + '/short.mp4']); [os.remove(x) for x in L]; print('listo')
if __name__ == '__main__':
    cv2.setNumThreads(1); m = sys.argv[1]; carga(sys.argv[2])
    if m == 'voz': voz()
    if m == 'ver': mira(sys.argv[3], sys.argv[4])
    if m == 'video': exporta()
