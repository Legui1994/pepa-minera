"""Tito y Pepita (familia.py) contando una noticia con voz completa y gratis (voz_familia.py + unir_dialogo.py).
  python3 pipeline/dialogo.py bocas|video episodes/ID.json      |  ver episodes/ID.json x.jpg 1,5,9
El guion tiene un renglón por frase (mismo orden que build/ID_turnos.json): {fondo, corre, carteles: [[fracción, cartel]], tito: [[fracción, mano, mano]], pepita: [...]}.
'entra': número de frase en la que Pepita llega de un salto."""
import json, math, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv2, numpy as np
import familia as Fa, pepa_presenta as PP
from PIL import Image
A, O, Gi, G, E, sm, cl, canal = PP.A, PP.O, Fa.Gi, PP.G, PP.E, PP.sm, PP.cl, PP.canal; R, W, H, FPS, GY, PX, CW, CH, PISO, VU = PP.R, PP.W, PP.H, PP.FPS, PP.GY, PP.PX, PP.CW, PP.CH, PP.PISO, PP.VU
AB = dict(A=.05, X=0, B=.5, C=.85, D=1.1, E=.75, F=.45, G=.5, H=.75); C = {}
def carga(p):
    E.clear(); E.update(json.load(open(p))); T = json.load(open(R + f'build/{E["id"]}_turnos.json')); E['dur'] = round(T[-1]['end'] + E.get('cola', 1.9), 2); L = E['frases']; assert len(L) == len(T); A.LLEGA = O.FRENTE = -9.
    vis = R + f'build/{E["id"]}_visemes.json'; V0 = json.load(open(vis))['mouthCues'] if os.path.exists(vis) else []; E['fondos'], E['carteles'], E['golpes'] = [], [], []; sal = {'tito': [], 'pepita': []}; E['entra_t'] = max(0, T[E['entra']]['start'] - .45); E['sonrie'] = []
    for i, (l, t) in enumerate(zip(L, T)):
        a = 0 if i == 0 else t['start'] - .1; b = T[i + 1]['start'] - .1 if i + 1 < len(T) else E['dur'] + 1; d = t['end'] - t['start']
        if 'fondo' in l: E['fondos'].append([a if i != E['entra'] else E['entra_t'] - .05, l['fondo'], l.get('corre', 0)])
        q = [(a if f == 0 else t['start'] + d * f, c) for f, c in l['carteles']]
        for k, (s, c) in enumerate(q): E['carteles'].append({**c, 'de': s + .02, 'a': q[k + 1][0] if k + 1 < len(q) else (E['entra_t'] - .05 if i + 1 == E['entra'] else b)})
        [sal[w].append(t['start'] + d * f) for w, f in l.get('saltos', [])]; E.setdefault('efectos', []).extend((t['start'] + d * f, x) for f, x in l.get('efectos', []))
    sal = {w: [round(s / .5) * .5 for s in x] for w, x in sal.items()}; E['saltos'] = sal['tito'] + sal['pepita'] + ([E['entra_t']] if E['entra_t'] > .3 else []); en_ = E['entra_t']
    for w in ('tito', 'pepita'):
        o = 'pepita' if w == 'tito' else 'tito'; g = []; ca = []; per = []
        for i, (l, t) in enumerate(zip(L, T)):
            d = t['end'] - t['start']; [g.append((t['start'] - .12 + d * f, x, y)) for f, x, y in l.get(w, [])]; hab = t['quien'] == w; duo = i >= E['entra']; s = 1 if i % 2 else -1; m = -1 if w == 'tito' else 1; ult = i == len(L) - 1
            if ult: ca.append((t['start'], 0, 3 * s, 0, 0, .8))
            elif hab and w == 'pepita': ca.append((t['start'] - .15, 0, 3, .7, .2, .8)); per.append((t['start'] - .3, t['end'] + .25))
            elif not hab: ca.append((t['start'] - .05, m * 16 if duo else 0, 3 * s, m * .8 if duo else 0, -.1 if w == 'tito' else .3, .5))
            else: ca += [(t['start'] - .1, (m * 14 if duo else 5 * s), 4 * s, (m * .6 if duo else 0), 0, .7), (t['start'] + d * .3, 4 * s, -3 * s, 0, 0, .4), (t['start'] + d * .68, -6 * s, 3 * s, 0, 0, .8)]
        g = g or [(0, 'suelta', 'suelta')]; vis_ = [c for c in V0 if any(t['quien'] == w and t['start'] - .05 <= (c['start'] + c['end']) / 2 <= t['end'] + .05 for t in T)]
        C[w] = dict(gi=[(-1, 1, G[g[0][1]])] + [(a, .3, G[x]) for a, x, _ in g[1:]], gd=[(-1, 1, A.esp(G[g[0][2]]))] + [(a + .05, .32, A.esp(G[y])) for a, _, y in g[1:]], cara=ca, per=per, sal=sal[w] + ([en_] if w == 'pepita' else [en_ + .1]), vis=vis_, saluda=([(.0, g[1][0] + .1)] if g[0][1] == 'saluda' and len(g) > 1 else []) + ([(T[-1]['start'] + .5, E['dur'] + 1)] if 'saluda' in g[-1] else []), gol=[t['start'] + .1 for t in T if t['quien'] == w] + [t['start'] + (t['end'] - t['start']) * .55 for t in T if t['quien'] == w], tu=[(t['start'], t['end']) for t in T if t['quien'] == w], fel=[(T[-1]['end'] + .05, E['dur'] + 1)] + [(s, s + .75) for s in sal[w] if not any(t['quien'] == w and t['start'] < s + .4 < t['end'] - .1 for t in T)])
def fuerza(t):   # volumen de la voz en este instante: abre y cierra la boca con cada sílaba
    if 'env' not in C: v = np.abs(PP.lee(f'audio/{E["id"]}.wav', 16000)); n = 640; e = np.sqrt(np.convolve(v ** 2, np.ones(n) / n, 'same'))[::160]; C['env'] = np.clip(e / np.percentile(e[e > e.max() * .05], 88), 0, 1.1)
    i = int(t * 100); return float(C['env'][i]) if 0 <= i < len(C['env']) else 0.
def salto(q, t): return max([0.] + [.42 * 4 * u * (1 - u) for s in C[q]['sal'] if 0 < (u := (t - s) / VU) < 1])
def u_de(q, t): return 1 - .45 * max([0.] + [sm(a, a + .28, t) * (1 - sm(b - .28, b, t)) for a, b in C[q]['per']])
def pose(q, t):
    c = C[q]; e = {}; v = salto(q, t) / .72; k0 = c['cara'][0]; w = lambda j, s=False: float(canal(t, [(-1, 1, k0[j])] + [(x[0], .3, x[j]) for x in c['cara'][1:]], s)); gol = sum(math.exp(-((t - g - .06) / .10) ** 2) for g in c['gol']); f = 0 if q == 'tito' else 1.3; hab = any(a <= t <= b for a, b in c['tu']); viv = 1.5 if hab else .8
    e['giro'] = w(1) + 1.8 * math.sin(t * 1.9 + f); e['rol'] = w(2) + 1.5 * viv * math.sin(t * (2.3 + .3 * f) + f); e['mirx'], e['miry'], e['cej'] = w(3, True), w(4, True), w(5, True) + .3 * gol; e['enojo'] = e['incl'] = e['casco'] = 0.
    for l, s in (('i', 1), ('d', -1)): e['pie_' + l] = (s * (.50 + .1 * v), 0., 0.); e['g' + l] = s * (28 + 12 * v); e['t' + l] = 14 * v
    e['y'] = salto(q, t); e['alto'] = .020 * PP.Mo.compas(t) + .05 * gol; a = -.025 * gol - .012 * PP.Mo.compas(t)
    for s in c['sal']: u = t - s - VU; a += .12 * sm(s - .2, s - .05, t) * (1 - sm(s - .04, s + .05, t)) - .07 * sm(s - .02, s + .05, t) * (1 - sm(s + .12, s + .4, t)) + (.12 * math.exp(-8 * u) * math.cos(19 * u) if u > 0 else 0)
    e['ap'] = a
    for l, g, s in (('i', c['gi'], 1), ('d', c['gd'], -1)): e['m' + l], e['f' + l], e['p' + l], e['s' + l], e['c' + l] = A.manos(g, t, 0, 0, s); e['m' + l] = e['m' + l] + np.array((0, (.06 if hab else .025) * math.sin(t * (5.2 if hab else 2.6) + s + f), 0))
    for a0, b0 in c['saluda']: k = sm(a0, a0 + .15, t) * (1 - sm(b0 - .15, b0, t)); z = math.sin((t - a0) * 12.5) * k; e['mi'] = e['mi'] + np.array((.24 * z, -.06 * abs(z), 0)); e['fi'] = e['fi'] + np.array((.42 * math.sin((t - a0) * 12.5 - .6) * k, 0, 0))
    e['bw'] = e['bs'] = e['br'] = e['bo'] = 0; e['feliz'] = float(any(a0 < t < b0 for a0, b0 in c['fel'])); p = 1.; b = .9 + f; j = 0; B = [x for a0, b0 in c['per'] for x in (a0 - .06, b0 - .09)]
    while b < E['dur']: B += [b] if all(abs(b - x) > .5 for x in B) else []; b += (2.3, 3.1, 1.9, 2.7)[(j + int(f)) % 4]; j += 1
    for b in B: u = (t - b) / .15; p = min(p, abs(2 * u - 1) * 1.1 - .1 if 0 <= u <= 1 else 1)
    e['par_i'] = e['par_d'] = cl(p); return e
def actor(q, t):
    Fa.usar(q); c = C[q]; A.pose = lambda x: pose(q, x); A.alto_salto = lambda x: salto(q, x); u = u_de(q, t); val = lambda x: next((k['value'] for k in c['vis'] if k['start'] <= x < k['end']), 'X'); A.VIS = [dict(start=-9, end=9999, value='D' if any(a < t < b for a, b in c['fel']) else val(t))]
    ab = (AB[val(t - .035)] + 2 * AB[val(t)] + AB[val(t + .035)]) / 4; ab = min(1., ab * (.05 + 1.45 * fuerza(t) ** 1.3)); O.FRENTE = 9999 if u < .995 else -9.; O.lado_ = lambda x, e: Gi.cuerpo(Fa._cara({**e, 'cej': 0}, 'X'), u, ab, e['cej']); return PP.Vv.pre(O.cuadro(t).astype(np.uint8))
def lugar(q, t):
    k = sm(E['entra_t'], E['entra_t'] + VU, t); return (540 + 180 * k, 1.0 - .17 * k) if q == 'tito' else (-260 + 520 * k, .70)
def cuadro(f):
    t = f / FPS; fr, _ = PP.escena(f)
    for q in ('tito', 'pepita'):
        x, e = lugar(q, t)
        if x < -200: continue
        gy = GY + (0 if q == 'tito' else 34); y = salto(q, t) * PX * e; pj = cv2.warpAffine(actor(q, t), np.float32([[e, 0, x - e * CW / 2], [0, e, gy - e * (CH - PISO)]]), (W, H)); k = 1 - y / 260; el = np.zeros((H, W), np.float32); cv2.ellipse(el, (int(x), gy - 2), (int(265 * k * e), int(38 * k * e)), 0, 0, 360, .5 * k, -1, cv2.LINE_AA); el = cv2.GaussianBlur(el, (0, 0), 9)[..., None]; fr = fr * (1 - el) + el * np.array((44, 26, 24), np.float32)
        for s in C[q]['sal']: PP.Vv.polvo(fr, x - 110 * e, gy - 6, (t - s - VU) / .6, 1.3 * e, 40); PP.Vv.polvo(fr, x + 110 * e, gy - 6, (t - s - VU) / .6, 1.3 * e, 41)
        PP.Vv.sobre(fr, pj)
    return Image.fromarray(fr.clip(0, 255).astype(np.uint8))
if __name__ == '__main__':
    cv2.setNumThreads(1); m = sys.argv[1]; carga(sys.argv[2]); PP.cuadro = cuadro; PP.CENTRO = (lugar('tito', E['dur'])[0], GY - 440)
    if m == 'bocas': w = R + f'build/{E["id"]}.16k.wav'; subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', R + f'audio/{E["id"]}.wav', '-ac', '1', '-ar', '16000', w]); subprocess.check_call([R + 'tools/Rhubarb-Lip-Sync-1.13.0-Linux/rhubarb', '-q', '-r', 'phonetic', '-f', 'json', '--extendedShapes', 'GHX', '-o', R + f'build/{E["id"]}_visemes.json', w])
    if m == 'ver': PP.mira(sys.argv[3], sys.argv[4])
    if m == 'video': PP.exporta()
