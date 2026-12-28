"""Boca de Pepa en español. 1) 'letras' encuentra el momento exacto de cada letra en el audio (alineación CTC local, gratis).
2) cada letra tiene su forma (a, e, i, o, u, labios cerrados en m/b/p, dientes en f/s, lengua en l/n/t/d/r) y las formas se funden entre sí. 3) 'dibuja' la pinta con la tinta de siempre.
  q/bin/python pipeline/boca_es.py letras AUDIO "texto que dice" salida.json [desde hasta]     MODELO en CTC=carpeta de wav2vec2 español"""
import json, math, os, subprocess, sys, unicodedata
import numpy as np
# ancho, abertura, redondez, dientes, lengua arriba, sonrisa
F = dict(a=(1., 1.18, .10, .15, 0, .6), e=(1.05, .82, .05, .55, 0, .7), i=(1.12, .44, 0, .9, 0, .9), o=(.62, 1.0, .95, 0, 0, .1), u=(.42, .56, 1., 0, 0, 0), m=(.92, 0, 0, 0, 0, .5), f=(.92, .20, 0, 1., 0, .4), s=(1.02, .24, 0, 1., 0, .6), l=(.95, .46, .05, .3, 1., .6), t=(.98, .30, .05, .7, .7, .6), r=(.92, .38, .15, .35, .7, .5), k=(.95, .48, .10, .3, 0, .5), y=(.72, .36, .45, .7, 0, .4), j=(.92, .5, .15, .2, 0, .5))
CLASE = dict(b='m', p='m', v='m', m='m', f='f', s='s', z='s', x='s', l='l', n='t', d='t', t='t', r='r', k='k', g='k', q='k', c='k', j='j', y='y', w='u', ñ='y'); REPOSO = (.88, 0., 0., 0., 0., .85); FELIZ = (1.08, 1.12, .0, .12, 0., 1.)
def limpia(t): return ''.join(c for c in unicodedata.normalize('NFC', t.lower()) if c.isalpha() or c == ' ')
def letras(audio, texto, a=0., b=None):
    import torch; from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
    d = os.environ['CTC']; M = Wav2Vec2ForCTC.from_pretrained(d).eval(); vo = json.load(open(d + '/vocab.json')); x = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', audio, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-']), np.float32)[int(a * 16000):int(b * 16000) if b else None]
    with torch.no_grad(): lp = torch.log_softmax(M(torch.tensor((x - x.mean()) / (x.std() + 1e-7))[None]).logits[0], -1).numpy()
    T = limpia(' '.join(texto.split())).strip(); ids = [vo.get('|' if c == ' ' else c, vo.get(unicodedata.normalize('NFD', c)[0])) for c in T]; n, m = len(lp), len(ids); bl = M.config.pad_token_id; hop = len(x) / 16000 / n
    S = np.full((n + 1, 2 * m + 1), -1e9); B = np.zeros((n + 1, 2 * m + 1), int); S[0, 0] = 0; em = [bl if j % 2 == 0 else ids[j // 2] for j in range(2 * m + 1)]
    for i in range(n):
        for j in range(2 * m + 1):
            c = [(S[i, j], j)] + ([(S[i, j - 1], j - 1)] if j else []) + ([(S[i, j - 2], j - 2)] if j > 1 and j % 2 and em[j] != em[j - 2] else []); v, B[i + 1, j] = max(c); S[i + 1, j] = v + lp[i, em[j]]
    j = 2 * m if S[n, 2 * m] > S[n, 2 * m - 1] else 2 * m - 1; q = [[] for _ in ids]
    for i in range(n, 0, -1):
        if j % 2: q[j // 2].append(i - 1)
        j = B[i, j]
    return [[c, round(a + min(k) * hop, 3), round(a + (max(k) + 1) * hop, 3), round(float(np.mean([lp[u, ids[g]] for u in k])), 2)] for g, (c, k) in enumerate(zip(T, q)) if c != ' ' or 1], T
def claves(L):   # letras -> [(t, forma, dura)]; dígrafos y letras mudas del castellano
    K = []; n = len(L); i = 0
    while i < n:
        c, a, b = L[i][:3]; s = L[i + 1][0] if i + 1 < n else ' '; c0 = unicodedata.normalize('NFD', c)[0] if c != 'ñ' else c; t = (a + b) / 2
        if c0 == ' ' or c0 == 'h': i += 1; continue
        if c0 in 'qg' and s == 'u' and i + 2 < n and unicodedata.normalize('NFD', L[i + 2][0])[0] in 'ei': K.append((t, 'k')); i += 2; continue
        if c0 == 'c' and s == 'h' or c0 == 'l' and s == 'l' or c0 == 'r' and s == 'r': K.append(((a + L[i + 1][2]) / 2, 'r' if c0 == 'r' else 'y')); i += 2; continue
        if c0 == 'c' and unicodedata.normalize('NFD', s)[0] in 'ei': c0 = 's'
        if c0 == 'y' and s == ' ': c0 = 'i'
        K.append((t, c0 if c0 in 'aeiou' else CLASE.get(c0, 'k'))); i += 1
    return K
def curva(L, env, fps, dur, reposo=REPOSO):   # una forma por cuadro. env(t): fuerza de la voz 0..1
    K = claves(L); P = [(0., reposo)]
    for i, (t, k) in enumerate(K):
        f = np.array(F[k]); 
        if k in 'aeiou': f[1] *= .68 + .45 * min(1., env(t + .02))
        if i and t - K[i - 1][0] > .34: P += [(K[i - 1][0] + .15, reposo), (t - .10, reposo)]   # pausa: cierra la boca
        elif i == 0: P.append((max(.001, t - .12), reposo))
        P.append((t, tuple(f)))
    P.append((K[-1][0] + .20, reposo)); P.append((dur + 9, reposo)); T = np.array([p[0] for p in P]); V = np.array([p[1] for p in P], float); o = np.argsort(T, kind='stable'); T, V = T[o], V[o]; f = np.arange(int(dur * fps)) / fps + .5 / fps; f2 = np.arange(-2, 3) / fps / 3.; w = np.array((1, 2, 3, 2, 1.)) / 9; R = np.zeros((len(f), 6))
    for d, k in zip(f2, w): R += k * np.stack([np.interp(f + d - .02, T, V[:, j]) for j in range(6)], 1)   # la boca se adelanta apenas al sonido
    for t, k in K:   # los labios SÍ se tocan en m, b, p
        if k == 'm': R[min(len(f) - 1, max(0, int(round((t - .0) * fps)))), 1] = 0.
    return R
INK, ROJO, ROJO2, CR = (54, 34, 20), (238, 92, 66), (206, 62, 48), (255, 238, 200)
def dibuja(a, s, cx, cy, p, esc=1.):   # a: RGBA float; s: px por unidad del dibujo; (cx, cy): centro de la línea de los labios
    import cv2
    an, ab, re, di, le, so = p; W = 38 * an * esc; D = 50 * ab * esc; H, Wd = a.shape[:2]; X = lambda P: np.int32(np.round((np.array(P, float) + (cx, cy)) * s * 16)); u = np.linspace(-1, 1, 41); inc = 3.2 * (1 - re)
    def pinta(P, c, dentro=None):
        m = np.zeros((H, Wd), np.uint8); cv2.fillPoly(m, [X(P)], 255, cv2.LINE_AA, 4); m = m if dentro is None else np.minimum(m, dentro); k = m[..., None] / 255.; a[..., :3] = a[..., :3] * (1 - k) + np.array(c) * k; a[..., 3:] = np.maximum(a[..., 3:], m[..., None]); return m
    def raya(P, g, c=INK, dentro=None):
        m = np.zeros((H, Wd), np.uint8); cv2.polylines(m, [X(P)], False, 255, max(1, int(round(g * s))), cv2.LINE_AA, 4); m = m if dentro is None else np.minimum(m, dentro); k = m[..., None] / 255.; a[..., :3] = a[..., :3] * (1 - k) + np.array(c) * k; a[..., 3:] = np.maximum(a[..., 3:], m[..., None])
    sag = (4 + 7 * so) * (1 - re); arr = np.c_[W * u, sag * (1 - u ** 2) - so * 5 * u ** 2 * (1 - re) + inc * u]   # labio de arriba: cuelga en el medio, las puntas suben
    if D < 3.2: x = np.linspace(-1.13, 1.13, 45); raya(np.c_[W * x, 3 + sag * (1 - np.abs(x) ** 2.4) - so * 9 * np.maximum(0, np.abs(x) - .55) ** 1.6 * 1.6 + inc * x], 5.); return
    v = np.linspace(0, math.pi, 41); aba = np.c_[W * np.cos(v) * (1 - .10 * np.sin(v)), arr[::-1][:, 1] + (D + 0) * np.sin(v) ** .85]; Rx, Ry = W * 1.0, D * .62 + 4; w = np.linspace(-math.pi, 0, 41)   # de smile a óvalo
    a1 = arr * (1 - re) + re * np.c_[Rx * np.cos(w), D * .42 + Ry * np.sin(w)]; a2 = aba * (1 - re) + re * np.c_[Rx * np.cos(v), D * .42 + Ry * np.sin(v)]; P = np.r_[a1, a2]
    d = pinta(P, (60, 38, 26)); y0, y1 = P[:, 1].min(), P[:, 1].max(); an2 = np.ptp(P[:, 0]) / 2; h = y1 - y0
    if di > .08: al = min(h * .42, 5 + 7 * di); pinta(np.r_[a1 + (0, -3), (a1 + (0, al * min(1., di * 1.3)))[::-1]], CR, d); raya(a1 + (0, al * min(1., di * 1.3)), 1.6, INK, d)
    y = y1 - h * (.36 + .34 * le) ; q = np.linspace(0, 2 * math.pi, 40); r = an2 * .60
    if h > 9:
        for g in (-1, 1): pinta(np.c_[g * r * .45 - 1 + r * .70 * np.cos(q), y + h * .36 + h * (.42 + .15 * le) * np.sin(q)], ROJO, d)
        raya([(-1, y + h * .06), (0, y + h * .30)], 2.2, ROJO2 if h < 20 else INK, d)
    raya(np.r_[P, P[:2]], 5.)
    if re < .5:
        for g, k in ((-1, 0), (1, -1)): x0, yy = a1[k]; raya([(x0 - g * 2, yy + 3), (x0 + g * 4, yy - 2), (x0 + g * 6.5, yy - 7)], 4.2 * (1 - re))
if __name__ == '__main__' and sys.argv[1] == 'letras':
    r = [float(x) for x in sys.argv[5:7]]; L, T = letras(sys.argv[2], sys.argv[3], *r); json.dump(L, open(sys.argv[4], 'w'), ensure_ascii=False); print(T); print(' '.join(f'{l[0]}{l[1]:.2f}' for l in L)); print('confianza media', np.mean([l[3] for l in L]))
