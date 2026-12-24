"""Short vertical (1080x1920) con Pepa hablando en 2D: labios sincronizados, cámara, saltitos y elementos animados. 0 créditos.

Uso: python3 pipeline/short2d.py episodes/ID.json out/ID.mp4 [segundos sueltos para vista previa: 1,5,9]
El episodio lleva la voz, los tiempos (pipeline/tiempos_voz.py), las bocas (Rhubarb) y las tomas:
  shots: [{start, bg, pose, scale, x, feet, items: [{type, start, end?, ...}]}]
  items: gancho | tarjeta | tapas | lista | chat | sello | seguir
"""
import json, math, os, random, subprocess, sys
from functools import lru_cache
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_reel as AR

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = lambda p: os.path.join(ROOT, p)
W, H, FPS = 1080, 1920, 30
INK, CREAM, GOLD, COPPER, RED, TEAL = (38, 22, 16), (250, 238, 210), (255, 196, 40), (196, 98, 45), (200, 55, 40), (30, 128, 128)
F = lru_cache(None)(lambda s, b='Black': ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{b}.otf', s))
_d = ImageDraw.Draw(Image.new('RGB', (8, 8))); tw = lambda s, f: _d.textlength(s, font=f)
clamp = lambda v, a=0., b=1.: max(a, min(b, v))
back = lambda t: 1 + 2.70158 * (t - 1) ** 3 + 1.70158 * (t - 1) ** 2
out3 = lambda t: 1 - (1 - t) ** 3

def wrap(s, f, w):
    L, c = [], ''
    for x in s.split():
        if c and tw(c + ' ' + x, f) > w: L.append(c); c = x
        else: c = (c + ' ' + x).strip()
    return L + [c]

def shadowed(im, o=12, blur=10, a=110):
    s = Image.new('RGBA', (im.width + 60, im.height + 60)); al = im.getchannel('A').point(lambda v: v * a // 255)
    s.paste((20, 10, 5, 255), (30, 30 + o), al); s = s.filter(ImageFilter.GaussianBlur(blur)); s.alpha_composite(im, (30, 30)); return s

def box(w, h, fill=CREAM, r=40, line=8, outline=INK):
    im = Image.new('RGBA', (w, h)); ImageDraw.Draw(im).rounded_rectangle([3, 3, w - 4, h - 4], r, fill=fill, outline=outline, width=line); return im

@lru_cache(None)
def outlined(lines, size, hl):
    f = F(size); lh = int(size * 1.08); w = int(max(tw(l, f) for l in lines)) + 60
    im = Image.new('RGBA', (w, lh * len(lines) + 50)); d = ImageDraw.Draw(im)
    for i, l in enumerate(lines): d.text((w / 2, 20 + i * lh), l, font=f, anchor='ma', fill=GOLD if i in hl else (255, 255, 255), stroke_width=13, stroke_fill=INK)
    return shadowed(im, 8, 8, 150)

@lru_cache(None)
def tarjeta(kicker, value, sub, color=COPPER):
    s = 118
    while tw(value, F(s)) > 840: s -= 4
    L = wrap(sub, F(48, 'Bold'), 820) if sub else []
    w = int(max(620, tw(value, F(s)) + 110, *[tw(l, F(48, 'Bold')) + 110 for l in L])); h = 90 + s + 30 + 62 * len(L) + 40
    im = Image.new('RGBA', (w, h + 40)); im.alpha_composite(box(w, h), (0, 40)); d = ImageDraw.Draw(im)
    kw = tw(kicker, F(44)) + 56; d.rounded_rectangle([44, 4, 44 + kw, 78], 24, fill=color, outline=INK, width=7); d.text((44 + kw / 2, 41), kicker, font=F(44), fill=CREAM, anchor='mm')
    d.text((w / 2, 102), value, font=F(s), fill=INK, anchor='ma')
    for i, l in enumerate(L): d.text((w / 2, 102 + s + 34 + 62 * i), l, font=F(48, 'Bold'), fill=(96, 58, 36), anchor='ma')
    return shadowed(im)

@lru_cache(None)
def tapa(path, w):
    im = Image.open(P(path)).convert('RGB'); h = round(w * im.height / im.width); im = im.resize((w, h), Image.LANCZOS)
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], 26, fill=255)
    fr = box(w + 24, h + 24, CREAM, 38, 7); fr.paste(im, (12, 12), m); return shadowed(fr, 16, 14, 140)

@lru_cache(None)
def renglon(txt, w=800, alerta=False):
    im = box(w, 128, CREAM, 36); d = ImageDraw.Draw(im); d.ellipse([26, 24, 106, 104], fill=RED if alerta else TEAL, outline=INK, width=7)
    if alerta: d.text((66, 63), '!', font=F(62), fill=CREAM, anchor='mm')
    else: d.line([(46, 66), (61, 82), (88, 48)], fill=CREAM, width=13, joint='curve')
    d.text((134, 64), txt, font=F(56), fill=INK, anchor='lm'); return shadowed(im)

@lru_cache(None)
def globo(who, txt, mine):
    f = F(52, 'Bold'); L = wrap(txt, f, 600); w = int(max(max(tw(l, f) for l in L), tw(who, F(34)))) + 90; h = 78 + 64 * len(L) + 34
    im = Image.new('RGBA', (w, h + 34)); d = ImageDraw.Draw(im); c = (255, 226, 150) if mine else (255, 255, 255)
    tip = [(w - 110, h - 12), (w - 40, h + 30), (w - 56, h - 12)] if mine else [(56, h - 12), (40, h + 30), (110, h - 12)]
    d.polygon(tip, fill=INK); im.alpha_composite(box(w, h, c)); q = [(x + (6 if x == min(a for a, _ in tip) else -6 if x == max(a for a, _ in tip) else 0), y - 13) for x, y in tip]; d.polygon(q, fill=c)
    d.text((44, 26), who, font=F(34), fill=COPPER if mine else TEAL)
    for i, l in enumerate(L): d.text((44, 74 + 64 * i), l, font=f, fill=INK)
    return shadowed(im)

@lru_cache(None)
def sello(l1, l2):
    n = 600; im = Image.new('RGBA', (n, n)); d = ImageDraw.Draw(im)
    pts = [(n / 2 + (292 if k % 2 else 262) * math.cos(k * math.pi / 28), n / 2 + (292 if k % 2 else 262) * math.sin(k * math.pi / 28)) for k in range(56)]
    d.polygon(pts, fill=RED, outline=INK, width=9); d.ellipse([62, 62, n - 62, n - 62], outline=CREAM, width=6)
    s = 104
    while tw(l1, F(s)) > 420: s -= 2
    d.text((n / 2, n / 2 - 34), l1, font=F(s), fill=CREAM, anchor='mm'); s2 = 58
    while tw(l2, F(s2)) > 390: s2 -= 2
    d.text((n / 2, n / 2 + 58), l2, font=F(s2), fill=GOLD, anchor='mm'); return shadowed(im.rotate(9, Image.BICUBIC))

@lru_cache(None)
def boton(txt, c):
    w = int(tw(txt, F(76))) + 130; im = box(w, 140, c, 70, 9); ImageDraw.Draw(im).text((w / 2, 68), txt, font=F(76), fill=CREAM, anchor='mm'); return shadowed(im)

@lru_cache(None)
def anio(n, w=640):   # cartel de años tipo reloj de estación
    im = box(w, 250, (52, 34, 28), 44, 9); d = ImageDraw.Draw(im); t = str(n); cw = (w - 60) / 4
    for i, c in enumerate(t):
        x = 30 + i * cw; d.rounded_rectangle([x + 6, 28, x + cw - 6, 222], 22, fill=CREAM, outline=INK, width=6); d.text((x + cw / 2, 124), c, font=F(172), fill=INK, anchor='mm'); d.line([(x + 9, 125), (x + cw - 9, 125)], fill=(150, 120, 90), width=4)
    return shadowed(im)

@lru_cache(None)
def linea(anios, k):   # línea de tiempo; k = avance en décimas de tramo
    w = 940; im = Image.new('RGBA', (w, 150)); d = ImageDraw.Draw(im); n = len(anios); X = [70 + i * (w - 140) / (n - 1) for i in range(n)]; px = X[0] + (X[-1] - X[0]) * k / (10 * (n - 1))
    d.rounded_rectangle([X[0] - 12, 34, X[-1] + 12, 58], 12, fill=INK); d.rounded_rectangle([X[0] - 7, 39, max(px, X[0]) + 7, 53], 7, fill=GOLD)
    for x, a in zip(X, anios): on = x <= px + 1; d.ellipse([x - 25, 21, x + 25, 71], fill=GOLD if on else CREAM, outline=INK, width=8); d.text((x, 80), str(a), font=F(46), fill=GOLD if on else (255, 255, 255), stroke_width=8, stroke_fill=INK, anchor='ma')
    return im

@lru_cache(None)
def perro(pose, sc):
    im = Image.open(P(f'assets/anim/pirquin_{pose}.png')).convert('RGBA'); return im.resize((round(im.width * sc), round(im.height * sc)), Image.LANCZOS)

@lru_cache(None)
def nota(j):
    im = Image.new('RGBA', (130, 150)); d = ImageDraw.Draw(im); c = (GOLD, (240, 120, 130), (150, 220, 210), CREAM)[j % 4]
    for o, w, f in ((0, 9, INK), (0, 0, c)):
        d.ellipse([18 - w, 96 - w, 62 + w, 132 + w], fill=f); d.ellipse([78 - w * (j % 2), 84 - w, 118 + w, 118 + w], fill=f) if j % 2 else 0; d.rectangle([52 - w, 24 - w, 62 + w, 114], fill=f)
        d.polygon([(52 - w, 16 - w), (118 + w, 8 - w), (118 + w, 34 + w), (52 - w, 44 + w)], fill=f) if j % 2 else d.polygon([(62, 24 - w), (104 + w, 62), (92 + w, 84 + w), (62, 52 + w)], fill=f); d.rectangle([108 - w, 16, 118 + w, 100], fill=f) if j % 2 else 0
    return im

@lru_cache(None)
def chapita(l1, l2):   # medalla del collar en grande
    im = Image.new('RGBA', (620, 700)); d = ImageDraw.Draw(im); d.arc([240, 6, 380, 146], 0, 360, fill=INK, width=34); d.arc([249, 15, 371, 137], 0, 360, fill=(206, 200, 192), width=16)
    d.ellipse([30, 100, 590, 660], fill=GOLD, outline=INK, width=12); d.ellipse([70, 140, 550, 620], outline=(206, 140, 24), width=8); d.arc([92, 162, 528, 598], 190, 250, fill=(255, 240, 180), width=16)
    d.text((310, 335), l1, font=F(92), fill=INK, anchor='mm'); d.text((310, 440), l2, font=F(56), fill=(120, 60, 20), anchor='mm'); return shadowed(im)

def put(fr, im, cx, cy, s=1., rot=0., a=1.):
    if s <= .02 or a <= .01: return
    if abs(s - 1) > .004: im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.BILINEAR)
    if abs(rot) > .15: im = im.rotate(rot, Image.BICUBIC, expand=True)
    if a < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    x, y = round(cx - im.width / 2), round(cy - im.height / 2); sx, sy = max(0, -x), max(0, -y)
    if sx < im.width and sy < im.height and x < W and y < H: fr.alpha_composite(im, (max(0, x), max(0, y)), (sx, sy))

class Cuerpo:
    def __init__(s, name, meta, sc):
        z = lambda im: im.resize((round(im.width * sc), round(im.height * sc)), Image.LANCZOS)
        rd = lambda k: z(Image.open(P(f'assets/anim/{name}_{k}.png')).convert('RGBA'))
        s.op, s.bl = rd('open'), rd('blink'); s.m = {k: (rd('m' + k), (round(x * sc), round(y * sc))) for k, (x, y) in meta['visemes'].items()}
        s.cx = s.m['D'][1][0] + s.m['D'][0].width / 2; s.c = {}
    def get(s, v, b):
        if (v, b) not in s.c: im = (s.bl if b else s.op).copy(); im.alpha_composite(*s.m[v]); s.c[v, b] = im
        return s.c[v, b]

def grupos(words, n=3):
    G, c = [], []
    for w in words:
        if c and (len(c) >= n or w['start'] - c[-1]['end'] > .3 or c[-1]['text'][-1] in '.,:!?' or sum(len(x['text']) for x in c) + len(w['text']) > 19): G.append(c); c = []
        c.append(w)
    return G + [c]

class Peli:
    def __init__(s, ep):
        s.ep = ep; meta = json.load(open(P('assets/anim/assets.json')))
        s.words = json.load(open(P(ep['words'])))['words']; s.cues = json.load(open(P(ep['visemes'])))['mouthCues']; s.G = grupos(s.words)
        pcm = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', P(ep['audio']), '-ac', '1', '-ar', '44100', '-f', 'f32le', '-']), np.float32)
        s.voz = pcm; s.dur = len(pcm) / 44100 + ep.get('tail', 1.2); s.N = int(s.dur * FPS); hop = 44100 // FPS
        e = np.array([np.sqrt((pcm[i * hop:(i + 1) * hop] ** 2).mean()) if i * hop < len(pcm) - hop else 0 for i in range(s.N + 2)]); s.env = np.convolve(e, np.ones(5) / 5, 'same') / (np.percentile(e, 97) + 1e-6)
        s.S = ep['shots']; [sh.setdefault('end', (s.S[i + 1]['start'] if i + 1 < len(s.S) else s.dur)) for i, sh in enumerate(s.S)]
        s.cu = {}; s.bg = {}
        for sh in s.S:
            sh.setdefault('elenco', [sh])   # varios personajes: [{quien, pose, scale, x, feet, entra}]
            for ac in sh['elenco']:
                k = (ac['pose'], ac.get('scale', 1.6))
                if k not in s.cu: s.cu[k] = Cuerpo(k[0], meta[k[0]], k[1])
            if sh['bg'] not in s.bg:
                im = Image.open(P(f"assets/backgrounds/{sh['bg']}.png")).convert('RGB'); z = max(W / im.width, H / im.height) * 1.16; s.bg[sh['bg']] = im.resize((round(im.width * z), round(im.height * z)), Image.LANCZOS)
        r = random.Random(5); s.bk = []; t = 1.1
        while t < s.dur: s.bk.append(t); t += r.uniform(1.8, 3.9)
        # saltito en las palabras con signo de exclamación o las marcadas
        s.turnos = ep.get('turnos', [])   # [{quien, start, end}]: solo mueve la boca el que habla
        s.hops = [w['start'] for w in s.words if '¡' in w['text']] + ep.get('hops', [])
        s.conf = [(r.uniform(0, W), r.uniform(-900, 0), r.uniform(330, 620), r.uniform(12, 26), r.uniform(0, 6), r.choice([GOLD, (255, 226, 140), COPPER, TEAL, CREAM])) for _ in range(90)]
    def fondo(s, i, t):
        sh = s.S[i]; b = s.bg[sh['bg']]; p = clamp((t - sh['start']) / (sh['end'] - sh['start'])); z = 1 + (.12 * p if i % 2 == 0 else .12 * (1 - p))
        cw, ch = W / z, H / z; fx = sh.get('fx', .5) + (.10 if i % 2 else -.10) * (p - .5); x0 = clamp((b.width - cw) * fx, 0, b.width - cw); y0 = (b.height - ch) * sh.get('fy', .6)
        fr = b.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))
        if sh['bg'].startswith('mar_'):   # el mar se mueve: ondas entre el horizonte y la orilla
            import cv2
            yy, xx = np.mgrid[:H, :W].astype(np.float32); f = (y0 + yy * ch / H) / b.height; k = np.clip((f - .37) / .1, 0, 1) * np.clip((.80 - f) / .08, 0, 1)
            mx = xx + k * 15 * np.sin(t * 1.9 + yy * .011); my = yy + k * 17 * np.sin(t * 2.3 + xx * .0075 + yy * .004)
            fr = Image.fromarray(cv2.remap(np.asarray(fr), mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT))
        return fr
    def items(s, fr, sh, t, capa):
        for it in sh.get('items', []):
            u = t - it['start']; e = it.get('end', sh['end'])
            if u < 0 or t >= e or it.get('capa', 'atras') != capa: continue
            k = back(clamp(u / .28)); a = clamp((e - t) / .12); w = math.sin(t * 2.2) * 1.0; y = it.get('y', 430); T = it['type']
            if T == 'gancho': put(fr, outlined(tuple(it['lines']), it.get('size', 128), tuple(it.get('hl', []))), W / 2, y, k * (1 + .02 * math.sin(t * 7)), w, a)
            elif T == 'tarjeta': put(fr, tarjeta(it['kicker'], it['value'], it.get('sub', ''), tuple(it.get('color', COPPER))), W / 2, y, k, w * .7, a)
            elif T == 'tapas':
                n = len(it['files'])
                for j, f in enumerate(it['files']):
                    v = u - j * it.get('step', .45)
                    if v < 0: continue
                    q = back(clamp(v / .4)); tx = W / 2 + (j - (n - 1) / 2) * it.get('gap', 250); rot = (-(j - (n - 1) / 2)) * 7
                    put(fr, tapa(f, it.get('w', 400)), tx + (1 - q) * 900 * (1 if j % 2 else -1), y + 14 * abs(j - (n - 1) / 2) ** 1.5 + 8 * math.sin(t * 2 + j), .8 + .2 * q, rot + (1 - q) * 50, a)
            elif T == 'perro':   # {pose, x, feet, scale, tiembla, salta, bate}
                pose = it['pose'] + (('_a' if int(t * 7) % 2 else '_b') if it['pose'] == 'feliz' else ''); g = perro(pose, it.get('scale', 1)); h = abs(math.sin(u * 5.2)) * it.get('salta', 0); tb = it.get('tiembla', 0); q = 1 if not it.get('entra', True) else .7 + .3 * back(clamp(u / .3)); sy = q * (1 + .012 * math.sin(t * (2 if it['pose'] == 'dormido' else 4)))
                g = g.resize((g.width, max(1, round(g.height * sy))), Image.BILINEAR); X = it['x'] + tb * math.sin(t * 58); Y = it['feet'] - 60 * h
                if it.get('sombra', True): sw = round(g.width * .8); z = Image.new('RGBA', (sw + 80, 120)); ImageDraw.Draw(z).ellipse([40, 40, sw + 40, 84], fill=(20, 10, 8, int(110 * (1 - .4 * h)))); put(fr, z.filter(ImageFilter.GaussianBlur(11)), X, it['feet'] - 12)
                put(fr, g, X, Y - g.height / 2, 1, 0, a)
                if it['pose'] == 'dormido':
                    for j in range(3): v = (t * .5 + j / 3) % 1; put(fr, outlined(('Z',), 70 + 14 * j, (0,)), X - 40 + 150 * v + 14 * math.sin(t * 2 + j), Y - g.height - 20 - 210 * v, .5 + .6 * v, 0, math.sin(math.pi * v))
            elif T == 'chapita': put(fr, chapita(*it['lines']), it.get('x', W / 2), y, k * it.get('s', 1), 7 * math.sin(t * 3), a)
            elif T == 'notas':
                for j in range(4): v = (t * .45 + j / 4) % 1; put(fr, nota(j), it['x'] - 230 * v + 34 * math.sin(t * 2.4 + j * 2), y - 330 * v, .6 + .5 * v, 14 * math.sin(t * 3 + j), math.sin(math.pi * v))
            elif T == 'anio':   # {de, a, dur}: el contador corre hasta el año
                q = clamp((u - .1) / it.get('dur', .9)); n = round(it['de'] + (it['a'] - it['de']) * out3(q)); put(fr, anio(n), W / 2, y + (7 * math.sin(t * 60) if q < 1 else 0), k * (1.06 if q < 1 else 1), 0, a)
            elif T == 'linea': put(fr, linea(tuple(it['anios']), round(10 * (it['de'] + (it['a'] - it['de']) * out3(clamp(u / 1.0))))), W / 2, y, 1, 0, a)
            elif T == 'numero':   # {hasta, pre, post, kicker, sub}: número que sube
                q = out3(clamp((u - .15) / it.get('dur', 1.1))); n = f"{round(it['hasta'] * q / it.get('paso', 1)) * it.get('paso', 1):,}".replace(',', '.'); put(fr, tarjeta(it['kicker'], it.get('pre', '') + n + it.get('post', ''), it.get('sub', ''), tuple(it.get('color', COPPER))), W / 2, y, k, w * .6, a)
            elif T == 'lista':
                for j, (st, tx) in enumerate(it['rows']):
                    if t >= st: q = back(clamp((t - st) / .28)); put(fr, renglon(tx, alerta=it.get('alerta', False)), W / 2 - (1 - q) * 700, y + j * 150, 1, 0, a)
            elif T == 'chat': g = globo(it['who'], it['text'], it.get('mine', False)); put(fr, g, (W - 60 - g.width / 2) if it.get('mine') else 40 + g.width / 2, y, k, 0, a)
            elif T == 'sello': q = clamp(u / .16); put(fr, sello(*it['lines']), it.get('x', W / 2), y, 2.4 - 1.4 * out3(q), (1 - q) * 25 + w, q * a)
            elif T == 'seguir':
                put(fr, tarjeta('SEGUINOS', 'Pepa Minera', it['sub']), W / 2, y, k, w * .6, a); v = t - it['press']
                if u > .35: put(fr, boton('SEGUIR' if v < 0 else '¡SIGUIENDO!', RED if v < 0 else TEAL), W / 2, y + 285, (back(clamp((u - .35) / .28))) * (1 + .05 * math.sin(t * 8) if v < 0 else 1 - .16 * math.exp(-v * 9) * math.cos(v * 26)))
    def habla(s, ac, t): return 'quien' not in ac or any(q['quien'] == ac['quien'] and q['start'] - .06 <= t < q['end'] + .1 for q in s.turnos)
    def pepa(s, fr, i, t, ac):
        S0 = s.S[i]; sh = {**ac, 'start': S0['start'] + ac.get('retraso', 0), 'end': S0['end']}
        if t < sh['start']: return
        hb = s.habla(ac, t); ph = sum(map(ord, ac.get('quien', ''))) % 7; c = s.cu[sh['pose'], sh.get('scale', 1.6)]; fi = int(t * FPS); en = clamp(s.env[min(fi, len(s.env) - 1)], 0, 1.2) * hb; u = t - sh['start']
        v = next((q['value'] for q in s.cues if q['start'] <= t < q['end']), 'X') if hb else ac.get('boca', 'X'); v = v if v in c.m else 'X'
        b = c.get(v, any(0 <= t - x - ph * .23 < .11 for x in s.bk)); inn = clamp(u / .34) if sh.get('entra', True) else 1.
        h = 0.
        hops = [x for x in s.hops if s.habla(ac, x + .05)] if s.turnos and not ac.get('salta') else s.hops
        for x in hops:
            q = (t - x + .06) / .34
            if 0 < q < 1: h = max(h, math.sin(math.pi * q))
        land = max([math.exp(-max(0, t - x - .28) * 13) * (t - x > .28) for x in hops] + [0]) * .055
        sy = (1 + .035 * en + .035 * h - land + .008 * math.sin(t * 4.2 + ph)) * (.72 + .28 * back(inn)); sx = (1 - .018 * en - .02 * h + land * .8) * (.9 + .1 * back(inn))
        rot = 2.6 * math.sin(t * 2.5 + ph) * (.45 + en * .7) + 1.2 * math.sin(t * 5.7 + ph); z = 1 + .05 * out3(clamp(u / max(1., sh['end'] - sh['start'])))
        bw, bh = round(b.width * sx * z), round(b.height * sy * z); b = b.resize((bw, bh), Image.BILINEAR)
        pad = Image.new('RGBA', (bw + 240, bh + 160)); pad.alpha_composite(b, (120, 100)); ax = 120 + c.cx * sx * z; pad = pad.rotate(rot, Image.BICUBIC, center=(ax, 100 + bh))
        X, Y = sh.get('x', 540), sh.get('feet', 1770); vx = ac.get('vx', 0); X += vx * clamp(u - ac.get('sale', 0), 0, ac.get('camina', 99)); Y2 = Y - 85 * h - (22 * abs(math.sin(u * 11)) if vx and 0 < u - ac.get('sale', 0) < ac.get('camina', 99) else 0)
        sw = int(bw * .72 * (1 - .3 * h)); sd = Image.new('RGBA', (sw + 80, 130)); ImageDraw.Draw(sd).ellipse([40, 40, sw + 40, 96], fill=(20, 10, 8, int(120 * (1 - .4 * h)))); sd = sd.filter(ImageFilter.GaussianBlur(12))
        put(fr, sd, X, Y - 14); x, y = round(X - ax), round(Y2 - bh - 100)
        put(fr, pad, x + pad.width / 2, y + pad.height / 2)
    def subt(s, fr, t):
        for j, g in enumerate(s.G):
            fin = min(g[-1]['end'] + .3, s.G[j + 1][0]['start'] - .04 if j + 1 < len(s.G) else 1e9)
            if not g[0]['start'] - .04 <= t < fin: continue
            sz = 92; X = [w['text'].upper() for w in g]
            while tw(' '.join(X), F(sz)) > 900: sz -= 3
            tot = tw(' '.join(X), F(sz)); x = (W - tot) / 2; y = next((h['sub_y'] for h in s.S if h['start'] <= t < h['end'] and 'sub_y' in h), s.ep.get('sub_y', 1440)); sp = tw(' ', F(sz)); d = ImageDraw.Draw(fr); act = max([k for k, w in enumerate(g) if w['start'] - .04 <= t] + [0])
            for k, w in enumerate(X):
                l = tw(w, F(sz)); up = 10 * math.sin(math.pi * clamp((t - g[k]['start'] + .04) / .22)) if k == act else 0
                d.text((x, y - up), w, font=F(sz), anchor='lm', fill=GOLD if k == act else (255, 255, 255), stroke_width=11, stroke_fill=INK); x += l + sp
            return
    def cuadro(s, fi):
        t = fi / FPS; i = max(k for k, sh in enumerate(s.S) if sh['start'] <= t + 1e-6); sh = s.S[i]; fr = s.fondo(i, t).convert('RGBA'); u = t - sh['start']
        if sh.get('cohetes'):   # estallidos en el cielo: [[segundo, x, y, radio, color]]
            L = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(L)
            for t0, cx, cy, R0, c in sh['cohetes']:
                v = t - t0
                if -.45 < v < 0: y = cy + 700 * (-v / .45) ** 1.5; d.line([(cx, y), (cx, y + 70)], fill=(255, 236, 170, 230), width=9)
                elif 0 <= v < 1.3:
                    q = out3(clamp(v / .7)); a = int(255 * clamp((1.3 - v) / .7))
                    for ring, n in ((1, 20), (.6, 12)):
                        for j in range(n): an = 2 * math.pi * j / n + ring; x = cx + R0 * q * ring * math.cos(an); y = cy + R0 * q * ring * math.sin(an) + 90 * v * v; r0 = max(0, q - .35); d.line([(cx + R0 * r0 * ring * math.cos(an), cy + R0 * r0 * ring * math.sin(an) + 80 * v * v), (x, y)], fill=(*c, a), width=7); d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(255, 250, 226, a))
            fr.alpha_composite(L.filter(ImageFilter.GaussianBlur(14))); fr.alpha_composite(L)
        sc = Image.new('RGBA', (W, 700)); 
        s.items(fr, sh, t, 'atras'); [s.pepa(fr, i, t, ac) for ac in sh['elenco']]; s.items(fr, sh, t, 'delante')
        if sh.get('confeti'):
            d = ImageDraw.Draw(fr); v = t - sh['confeti']
            if v > 0:
                for x, y, vy, z, ph, c in s.conf:
                    Y = y + vy * v; X = x + 40 * math.sin(v * 2 + ph)
                    if -40 < Y < H: w = z * abs(math.cos(v * 5 + ph)) + 3; d.polygon([(X - w, Y), (X, Y - z), (X + w, Y), (X, Y + z)], fill=c, outline=INK)
        if sh.get('nieve'):   # copos en tres capas, con viento
            d = ImageDraw.Draw(fr, 'RGBA'); r = random.Random(9); g = sh['nieve']
            for k in range(int(130 * g)):
                z = r.choice((.6, 1, 1.7)); x0, y0 = r.uniform(0, W), r.uniform(0, H); X = (x0 - t * 330 * g * z + 26 * math.sin(t * 2 + k)) % (W + 40) - 20; Y = (y0 + t * 330 * z) % (H + 40) - 20; q = 4.2 * z; d.ellipse([X - q, Y - q, X + q, Y + q], fill=(255, 255, 255, 215))
        s.subt(fr, t)
        if i and u < .2:   # barrido entre tomas
            q = u / .2; d = ImageDraw.Draw(fr); x = -500 + q * (W + 1100)
            for k, c in enumerate([INK, GOLD, COPPER]): d.polygon([(x - k * 150, 0), (x - k * 150 + 150, 0), (x - k * 150 - 150, H), (x - k * 150 - 300, H)], fill=c)
        d = ImageDraw.Draw(fr); d.rectangle([0, 0, int(W * t / s.dur), 11], fill=GOLD)
        return fr.convert('RGB')

M = None
def tramo(a):
    ep, k, n = a; m = Peli(ep); o = P(f"build/_{ep['id']}_{k}.mp4"); a, b = m.N * k // n, m.N * (k + 1) // n
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', str(ep.get('crf', 18)), '-threads', '1', '-pix_fmt', 'yuv420p', o], stdin=subprocess.PIPE)
    for f in range(a, b): p.stdin.write(m.cuadro(f).tobytes())
    p.stdin.close(); p.wait(); return o

def sonido(m, out):
    ev = []
    for i, sh in enumerate(m.S):
        if i: ev.append((sh['start'], 'whoosh'))
        ev += [(c[0], 'cohete') for c in sh.get('cohetes', [])]
        for it in sh.get('items', []):
            T = it['type']
            if T in ('notas', 'perro'): continue
            if T == 'tapas': ev += [(it['start'] + j * it.get('step', .45), 'whoosh') for j in range(len(it['files']))]
            elif T == 'lista': ev += [(st, 'pop') for st, _ in it['rows']]
            elif T == 'sello': ev.append((it['start'] + .13, 'sello'))
            elif T == 'anio': ev += [(it['start'] + .1 + it.get('dur', .9) * j / 9, 'tic') for j in range(9)] + [(it['start'] + .1 + it.get('dur', .9), 'sello')]
            elif T == 'linea': pass
            else: ev.append((it['start'], 'pop_globo' if T == 'chat' else 'pop'))
            if T == 'seguir': ev.append((it['press'], 'pop'))
    ev += [(x, 'boing') for x in m.hops[:2]]
    fx = AR.pista(ev, m.dur) ; n = len(fx); v = np.zeros(n); v[:len(m.voz)] = m.voz[:n]
    k = np.ones(8820) / 8820; duck = np.convolve(np.abs(v), k, 'same'); duck = 1 - .5 * np.clip(duck / (duck.max() * .35 + 1e-9), 0, 1)   # la música baja cuando habla
    mix = v[:, None] * 1.0 + fx * .30 * duck[:, None]; AR.guardar_wav(out, mix / max(1, np.abs(mix).max() / .95))

if __name__ == '__main__':
    ep = json.load(open(sys.argv[1])); 
    if len(sys.argv) > 3:
        m = Peli(ep); T = [float(x) for x in sys.argv[3].split(',')]; o = Image.new('RGB', (len(T) * 366 if len(T) < 6 else 5 * 366, 650 * math.ceil(len(T) / 5)))
        for k, t in enumerate(T): o.paste(m.cuadro(int(t * FPS)).resize((360, 640)), (k % 5 * 366, k // 5 * 650))
        o.save(sys.argv[2]); sys.exit()
    n = 4
    with Pool(n) as pool: parts = pool.map(tramo, [(ep, k, n) for k in range(n)])
    open(P('build/_l.txt'), 'w').write(''.join(f"file '{p}'\n" for p in parts)); m = Peli(ep); wav = P(f"build/_{ep['id']}_mix.wav"); sonido(m, wav)
    subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', P('build/_l.txt'), '-i', wav, '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9', '-ar', '44100', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', sys.argv[2]])
    [os.remove(p) for p in parts]; print('listo', sys.argv[2], round(m.dur, 1), 's')
