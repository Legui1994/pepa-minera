"""Renderiza un episodio de Pepa Minera (1080x1920, 30 fps) a partir de un JSON de episodio.

Uso: python3 pipeline/render.py episodes/vicuna.json out/vicuna.mp4
"""
import json, sys, os, math, random, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS = 1080, 1920, 30
SCALE = 1.85                  # escala de Pepa respecto a las poses originales
MOUTH_X, FEET_Y = 540, 1735   # boca centrada en x; pies en y
FONT = '/usr/share/fonts/opentype/inter/Inter-Black.otf'
FONT_B = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
INK = (38, 22, 16); CREAM = (250, 238, 210); GOLD = (255, 196, 40); COPPER = (196, 98, 45); RED = (200, 55, 40)
VIS_MAP = {'A': 'A', 'B': 'B', 'C': 'C', 'D': 'D', 'E': 'E', 'F': 'F', 'G': 'G', 'H': 'H', 'X': 'X'}

def P(p): return os.path.join(ROOT, p)

def ease_out_back(t):
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2

class Pose:
    def __init__(self, name, meta):
        sc = lambda im: im.resize((round(im.width * SCALE), round(im.height * SCALE)), Image.LANCZOS)
        self.open = sc(Image.open(P(f'assets/anim/{name}_open.png')).convert('RGBA'))
        self.blink = sc(Image.open(P(f'assets/anim/{name}_blink.png')).convert('RGBA'))
        self.mouth = {}
        for k, (x, y) in meta['visemes'].items():
            sp = sc(Image.open(P(f'assets/anim/{name}_m{k}.png')).convert('RGBA'))
            self.mouth[k] = (sp, (round(x * SCALE), round(y * SCALE)))
        d, (dx, dy) = self.mouth['D']
        self.mouth_cx = dx + d.width / 2
        self.cache = {}

    def frame(self, vis, blink):
        key = (vis, blink)
        if key not in self.cache:
            im = (self.blink if blink else self.open).copy()
            sp, pos = self.mouth[vis]
            im.alpha_composite(sp, pos)
            self.cache[key] = im
        return self.cache[key]

def load_bg(name):
    im = Image.open(P(f'assets/backgrounds/{name}.png')).convert('RGB')
    s = max(W / im.width, H / im.height) * 1.08  # margen para el zoom lento
    return im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)

def bg_frame(bg, prog):
    z = 1.0 + 0.07 * prog   # zoom suave a lo largo de la escena
    cw, ch = bg.width / z, bg.height / z
    x0 = (bg.width - cw) / 2; y0 = (bg.height - ch) * 0.4
    return bg.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))

def text_size(draw, txt, font):
    b = draw.textbbox((0, 0), txt, font=font); return b[2] - b[0], b[3] - b[1]

def make_card(card):
    warn = card.get('style') == 'warning'
    fk, fv, fs = ImageFont.truetype(FONT, 46), ImageFont.truetype(FONT, 118), ImageFont.truetype(FONT_B, 44)
    tmp = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
    value = card['value']
    while text_size(tmp, value, fv)[0] > 860: fv = ImageFont.truetype(FONT, fv.size - 6)
    sub = card.get('sub', '')
    # partir el subtítulo en líneas
    lines, cur = [], ''
    for w in sub.split():
        t = (cur + ' ' + w).strip()
        if text_size(tmp, t, fs)[0] > 820 and cur: lines.append(cur); cur = w
        else: cur = t
    if cur: lines.append(cur)
    vw, vh = text_size(tmp, value, fv)
    cw = max(620, min(980, max([vw] + [text_size(tmp, l, fs)[0] for l in lines]) + 110))
    chh = 70 + vh + 40 + len(lines) * 56 + 40
    im = Image.new('RGBA', (cw + 20, chh + 70), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    bgc = (255, 236, 200) if not warn else (255, 228, 205)
    acc = COPPER if not warn else RED
    d.rounded_rectangle([14, 50, cw + 10, chh + 60], 34, fill=(0, 0, 0, 90))                     # sombra
    d.rounded_rectangle([4, 40, cw, chh + 50], 34, fill=bgc + (255,), outline=INK, width=7)
    # etiqueta superior
    kw, kh = text_size(d, card['kicker'], fk)
    d.rounded_rectangle([40, 14, 40 + kw + 50, 14 + 66], 22, fill=acc, outline=INK, width=6)
    d.text((65, 20), card['kicker'], font=fk, fill=CREAM)
    d.text(((cw - vw) / 2, 108), value, font=fv, fill=INK if not warn else RED)
    y = 108 + vh + 48
    for l in lines:
        lw, _ = text_size(d, l, fs); d.text(((cw - lw) / 2, y), l, font=fs, fill=(90, 55, 35)); y += 56
    return im

def caption_groups(words, maxw=3, gap=0.35):
    groups, cur = [], []
    for w in words:
        if w.get('type', 'word') != 'word': continue
        if cur and (len(cur) >= maxw or w['start'] - cur[-1]['end'] > gap or cur[-1]['text'][-1] in '.,:!?'):
            groups.append(cur); cur = []
        cur.append(w)
    if cur: groups.append(cur)
    return groups

def draw_caption(frame, group, t):
    f = ImageFont.truetype(FONT, 84)
    d = ImageDraw.Draw(frame)
    txts = [w['text'].upper() for w in group]
    sp = text_size(d, ' ', f)[0]
    widths = [text_size(d, x, f)[0] for x in txts]
    total = sum(widths) + sp * (len(txts) - 1)
    scale = min(1.0, 980 / total)
    if scale < 1: f = ImageFont.truetype(FONT, int(84 * scale)); widths = [text_size(d, x, f)[0] for x in txts]; sp = text_size(d, ' ', f)[0]; total = sum(widths) + sp * (len(txts) - 1)
    x = (W - total) / 2; y = 1470
    for w, txt, ww in zip(group, txts, widths):
        active = w['start'] - 0.04 <= t < w['end'] + 0.08
        d.text((x, y), txt, font=f, fill=GOLD if active else (255, 255, 255), stroke_width=9, stroke_fill=INK)
        x += ww + sp

def mouth_at(cues, t):
    for c in cues:
        if c['start'] <= t < c['end']: return VIS_MAP.get(c['value'], 'X')
    return 'X'

def pop_sound(sr=44100):
    n = int(sr * 0.09); tt = np.arange(n) / sr
    s = np.sin(2 * np.pi * (900 - 4000 * tt) * tt) * np.exp(-tt * 45)
    return (s * 0.18).astype(np.float32)

def main(ep_path, out_path, preview=None):
    ep = json.load(open(ep_path))
    meta = json.load(open(P('assets/anim/assets.json')))
    words = json.load(open(P(ep['words'])))['words']
    cues = json.load(open(P(ep['visemes'])))['mouthCues']
    dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', P(ep['audio'])]))
    total = dur + 0.6
    nframes = int(total * FPS)
    poses = {n: Pose(n, meta[n]) for n in {s['pose'] for s in ep['scenes']}}
    bgs = {n: load_bg(n) for n in {s['bg'] for s in ep['scenes']}}
    cards = [(c, make_card(c)) for c in ep['cards']]
    groups = caption_groups(words)
    scenes = ep['scenes'] + [{'start': total}]
    # envolvente de volumen para el "rebote" al hablar
    pcm = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', P(ep['audio']), '-ac', '1', '-ar', '8000', '-f', 's16le', '-'])
    a = np.abs(np.frombuffer(pcm, np.int16).astype(np.float32)) / 32768
    hop = 8000 // FPS
    env = np.array([a[i * hop:(i + 1) * hop].mean() if i * hop < len(a) else 0 for i in range(nframes)])
    env = np.convolve(env, np.ones(4) / 4, 'same'); env = env / (env.max() + 1e-6)
    # parpadeos
    rnd = random.Random(7); blinks = []; tb = 1.2
    while tb < total: blinks.append(tb); tb += rnd.uniform(2.4, 4.6)
    shadow = Image.new('RGBA', (520, 90), (0, 0, 0, 0)); ImageDraw.Draw(shadow).ellipse([0, 0, 520, 90], fill=(0, 0, 0, 80))
    shadow = shadow.filter(ImageFilter.GaussianBlur(10))

    os.makedirs(os.path.dirname(P(out_path)) or '.', exist_ok=True)
    silent = P('build/_video.mp4')
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', silent], stdin=subprocess.PIPE)
    pop_times = []
    frame_ids = range(nframes) if preview is None else [int(x * FPS) for x in preview]
    for fi in frame_ids:
        t = fi / FPS
        si = max(i for i, s in enumerate(scenes[:-1]) if s['start'] <= t)
        sc, nxt = scenes[si], scenes[si + 1]
        # fondo (con fundido si cambia)
        j = si
        while j > 0 and scenes[j - 1]['bg'] == sc['bg']: j -= 1
        bg_start = scenes[j]['start']
        bg_end = next((s['start'] for s in scenes[si + 1:] if s.get('bg') != sc['bg']), total)
        prog = (t - bg_start) / max(bg_end - bg_start, 0.1)
        frame = bg_frame(bgs[sc['bg']], prog)
        if si > 0 and scenes[si - 1]['bg'] != sc['bg'] and t - sc['start'] < 0.3:
            prev = scenes[si - 1]
            pf = bg_frame(bgs[prev['bg']], 1.0)
            frame = Image.blend(pf, frame, (t - sc['start']) / 0.3)
        frame = frame.convert('RGBA')
        # Pepa
        pose = poses[sc['pose']]
        vis = mouth_at(cues, t)
        blink = any(0 <= t - b < 0.1 for b in blinks)
        body = pose.frame(vis, blink)
        since = t - sc['start']
        pop = ease_out_back(min(since / 0.22, 1.0)) if (si == 0 or scenes[si - 1]['pose'] != sc['pose']) else 1.0
        if si > 0 and scenes[si - 1]['pose'] != sc['pose'] and since < 1 / FPS: pop_times.append(t)
        s = (0.86 + 0.14 * pop) * (1 + 0.025 * env[fi])
        bob = 7 * math.sin(2 * math.pi * 0.8 * t)
        bw, bh = round(body.width * s), round(body.height * s)
        b2 = body.resize((bw, bh), Image.BILINEAR) if abs(s - 1) > 1e-3 else body
        x = round(MOUTH_X - pose.mouth_cx * s); y = round(FEET_Y - bh + bob)
        frame.alpha_composite(shadow, (MOUTH_X - 260, FEET_Y - 50))
        frame.alpha_composite(b2, (x, y))
        # cartel con datos
        for c, im in cards:
            if c['start'] <= t < c['end']:
                k = min((t - c['start']) / 0.25, 1.0); out = min((c['end'] - t) / 0.15, 1.0)
                cs = max(0.05, ease_out_back(k)) * (0.6 + 0.4 * out)
                ci = im.resize((max(1, round(im.width * cs)), max(1, round(im.height * cs))), Image.BILINEAR)
                if out < 1: ci.putalpha(ci.getchannel('A').point(lambda v: int(v * out)))
                frame.alpha_composite(ci, (round(W / 2 - ci.width / 2), round(400 - ci.height / 2)))
                if t - c['start'] < 1 / FPS: pop_times.append(t)
        # subtítulos
        for g in groups:
            if g[0]['start'] - 0.05 <= t < g[-1]['end'] + 0.25:
                draw_caption(frame, g, t); break
        if preview is not None:
            frame.convert('RGB').save(P(f'build/preview_{t:05.1f}.png')); continue
        ff.stdin.write(frame.convert('RGB').tobytes())
        if fi % 150 == 0: print(f'  frame {fi}/{nframes}', flush=True)
    ff.stdin.close(); ff.wait()
    if preview is not None: return
    # audio: voz + "pops" sutiles en cada cartel/cambio de pose
    sr = 44100
    pcm = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', P(ep['audio']), '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'])
    voice = np.frombuffer(pcm, np.float32).copy()
    mix = np.zeros(int(total * sr), np.float32); mix[:len(voice)] += voice
    ps = pop_sound(sr)
    for pt in pop_times:
        i = int(pt * sr); mix[i:i + len(ps)] += ps[:max(0, len(mix) - i)]
    mix = np.clip(mix, -1, 1)
    wav = P('build/_mix.wav')
    with wave.open(wav, 'wb') as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr); wf.writeframes((mix * 32767).astype(np.int16).tobytes())
    subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', silent, '-i', wav, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', P(out_path)])
    print('listo:', out_path)

if __name__ == '__main__':
    pv = [float(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else None
    main(sys.argv[1], sys.argv[2], pv)
