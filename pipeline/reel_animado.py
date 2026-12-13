"""Carrusel animado: arma un video vertical (1080x1920, 30 fps) para Reels, TikTok y Shorts, sin gastar créditos.

Cada lámina se dibuja con carousel.py, pero por capas:
  - el texto aparece por renglones (de a un punto en las listas; los números grandes, con un saltito);
  - Pepa entra desde abajo (o aparece con un rebote en los avisos) y después se balancea;
  - el globo de diálogo y el sello de la tapa aparecen con un saltito;
  - entre lámina y lámina, la siguiente empuja a la anterior, como al deslizar un carrusel.
Arriba hay una barra de progreso tipo historias. La lámina va un poco arriba del centro
para que la descripción y los botones de la app no la tapen.

Audio: música de fondo y efectos sincronizados con cada animación (whoosh al pasar de lámina,
pop en títulos y globos, tic en cada renglón, boing de Pepa y golpe de sello), todo armado en código
por audio_reel.py: sin derechos de terceros y sin créditos. En TikTok o Instagram se le puede sumar
un sonido de la app y bajar el volumen del original. Con --mudo sale con una pista muda, como antes.
Saca también portada_reel.jpg, por si la app pide una portada.

Uso: python3 pipeline/reel_animado.py posts/ID.json [publish/ID/reel_animado.mp4] [--mudo]
"""
import json, math, os, subprocess, sys
from contextlib import contextmanager

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import carousel as C
import audio_reel as A

VW, VH, FPS = 1080, 1920, 30
SW, SH = C.W, C.H            # lámina: 1080 x 1350
TOP = 210                    # dónde arranca la lámina dentro del video
PUSH = 0.32                  # segundos del empujón entre láminas
GAP = 20                     # renglones a menos de esto se revelan juntos (un punto de la lista)

def ease_out_back(t):
    t = min(max(t, 0.0), 1.0); c1 = 1.70158
    return 1 + (c1 + 1) * (t - 1) ** 3 + c1 * (t - 1) ** 2

def ease_out(t):
    t = min(max(t, 0.0), 1.0); return 1 - (1 - t) ** 3

def ease_in_out(t):
    t = min(max(t, 0.0), 1.0); return 0.5 - 0.5 * math.cos(math.pi * t)

def with_alpha(im, a):
    if a >= 0.999: return im
    out = im.copy(); out.putalpha(im.getchannel('A').point(lambda v: int(v * a))); return out

# ---------- capas de cada lámina ----------
REC = {}
ORIG = {k: getattr(C, k) for k in ('shadowed', 'say', 'sticker', 'job_content')}

def rec_shadowed(base, im, xy, blur=14, off=(0, 10), alpha=70):
    REC['pepa'] = dict(im=im, xy=xy, blur=blur, off=off, alpha=alpha)

def rec_say(im, s, px, py, p, dy):
    if C.CTX['measure']: return
    lay = Image.new('RGBA', (SW, SH), (0, 0, 0, 0))
    ORIG['say'](lay, s, px, py, p, dy)
    REC['bubble'] = lay

def rec_sticker(im, lines, cx, cy, r=175, angle=10):
    lay = Image.new('RGBA', (SW, SH), (0, 0, 0, 0))
    ORIG['sticker'](lay, lines, cx, cy, r=r, angle=angle)
    REC['sticker'] = lay

@contextmanager
def patched(**kw):
    old = {k: getattr(C, k) for k in kw}
    for k, v in kw.items(): setattr(C, k, v)
    try: yield
    finally:
        for k, v in old.items(): setattr(C, k, v)

def cover_empty(s):
    """La tapa sin textos: fondo, degradado y franja (igual que slide_cover)."""
    bg = Image.open(C.P(f"assets/backgrounds/{s['background']}.png")).convert('RGB')
    sc = max(SW / bg.width, SH / bg.height)
    bg = bg.resize((round(bg.width * sc), round(bg.height * sc)), Image.LANCZOS)
    x0 = round((bg.width - SW) * s.get('bg_fx', 0.5)); top = round((bg.height - SH) * 0.15)
    im = bg.crop((x0, top, x0 + SW, top + SH)).convert('RGBA')
    g = np.zeros((SH, SW, 4), np.uint8); g[..., :3] = C.INK
    g[..., 3] = (np.clip(1 - np.arange(SH) / 700, 0, 1) ** 1.3 * 215).astype(np.uint8)[:, None]
    im.alpha_composite(Image.fromarray(g, 'RGBA'))
    C.hazard(ImageDraw.Draw(im), 0)
    return im

def layers(post, i, s, n):
    """Lámina completa sin Pepa/globo/sello, la misma sin textos, y las capas sueltas."""
    bg = None if s['type'] == 'cover' else s.get('bg', post.get('inner_bg'))
    C.CTX.update(measure=False, bg=None, panel=None)
    if bg and s['type'] == 'job':
        C.CTX['bg'] = bg
    elif bg:   # misma medición que carousel.main, para que el panel quede igual
        C.CTX['measure'] = True
        a = np.array(C.RENDER[s['type']](s, i, n).convert('RGB')).astype(int)
        rows = np.where((np.abs(a - np.array(C.CREAM)).sum(axis=2) > 30).any(axis=1))[0]
        C.CTX.update(measure=False, bg=bg, panel=int(rows.max()) + 44 if len(rows) else 300)
    REC.clear()
    with patched(shadowed=rec_shadowed, say=rec_say, sticker=rec_sticker):
        full = C.RENDER[s['type']](s, i, n).convert('RGBA')
        rec = dict(REC)
        if s['type'] == 'cover':
            empty = cover_empty(s)
        elif s['type'] == 'job':
            scratch = lambda d, ss, y: ORIG['job_content'](ImageDraw.Draw(Image.new('RGB', (SW, SH))), ss, y)
            with patched(job_content=scratch):
                empty = C.RENDER['job'](s, i, n).convert('RGBA')
        else:
            empty = C.paper_bg().convert('RGBA'); C.header(ImageDraw.Draw(empty), i, n)
    return full, empty, rec

def bands(full, empty):
    """Partes de texto que aparecen: grupos de renglones donde la lámina completa difiere de la vacía."""
    f = np.array(full.convert('RGB')).astype(np.int16); e = np.array(empty.convert('RGB')).astype(np.int16)
    diff = (np.abs(f - e).sum(axis=2) > 0)
    rows = np.where(diff.any(axis=1))[0]
    groups = []
    for r in rows:
        if groups and r - groups[-1][1] <= GAP: groups[-1][1] = r
        else: groups.append([r, r])
    out, static = [], []
    for y0, y1 in groups:
        if y0 > SH - 150:          # la fuente, abajo: queda fija desde el principio
            static.append((y0, y1)); continue
        m = diff[y0:y1 + 1]; cols = np.where(m.any(axis=0))[0]
        x0, x1 = int(cols.min()), int(cols.max())
        crop = full.crop((x0, y0, x1 + 1, y1 + 1))
        a = (m[:, x0:x1 + 1] * 255).astype(np.uint8)
        crop.putalpha(Image.fromarray(a))
        out.append(dict(x=x0, y=y0, im=crop, h=y1 - y0 + 1))
    base = empty.copy()
    for y0, y1 in static:
        base.paste(full.crop((0, y0, SW, y1 + 1)), (0, y0))
    return base, out

def shadow_of(p, blur, alpha):
    pad = blur * 3
    sh = Image.new('RGBA', (p.width + 2 * pad, p.height + 2 * pad), (0, 0, 0, 0))
    m = p.getchannel('A').point(lambda v: v * alpha // 255)
    sh.paste(Image.new('RGBA', p.size, (0, 0, 0, 255)), (pad, pad), m)
    return sh.filter(ImageFilter.GaussianBlur(blur)), pad

def words(s):
    parts = []
    for k in ('kicker', 'title', 'lead', 'value', 'sub', 'bubble', 'puesto', 'empresa', 'lugar', 'jornada', 'postular'):
        v = s.get(k); parts += v if isinstance(v, list) else [v] if v else []
    for b in s.get('bullets', []) + s.get('requisitos', []):
        parts.append(b['text'] if isinstance(b, dict) else b)
    return len(' '.join(parts).replace('*', '').split())

class Slide:
    def __init__(self, post, i, s, n, first, last):
        self.s = s; self.first = first
        full, empty, rec = layers(post, i, s, n)
        self.base, self.bands = bands(full, empty)
        # cuándo aparece cada parte: la tapa arranca ya (es el gancho); el resto, apenas termina el empujón
        t = 0.0 if first else 0.15
        for k, b in enumerate(self.bands):
            b['pop'] = b['h'] >= 100
            if first:
                b['t'] = -1.0          # tapa: todo el texto ya está en el primer cuadro (es lo que ve la gente al pasar);
                continue               # ahí se animan Pepa y el sello
            b['t'] = t
            t += min(0.45, max(0.16, 0.10 + b['h'] / 600))
        reveal_end = t + 0.35
        self.pepa = rec.get('pepa'); self.bubble = rec.get('bubble'); self.sticker = rec.get('sticker')
        self.pop_pepa = s['type'] == 'job'
        self.t_pepa = 0.1 if first else 0.25
        if self.pepa:
            p = self.pepa['im']
            self.shadow, self.pad = shadow_of(p, self.pepa['blur'], self.pepa['alpha'])
        self.t_bubble = max(self.t_pepa + 0.75, reveal_end * 0.6)
        if self.bubble is not None:
            bb = self.bubble.getbbox(); self.bub_box = bb; self.bub_im = self.bubble.crop(bb)
        self.t_sticker = 0.55
        if self.sticker is not None:
            sb = self.sticker.getbbox(); self.stk_box = sb; self.stk_im = self.sticker.crop(sb)
        reading = 1.0 + words(s) / 6.5     # se puede pausar: mejor ágil que largo
        self.dur = round(min(7.5, max(reveal_end + 1.4, reading, 3.2)), 2)
        if first: self.dur = 3.0
        if last: self.dur = round(max(self.dur, 4.0), 2)
        # fondo del video: la lámina vacía, agrandada, desenfocada y oscurecida
        k = max(VW / SW, VH / SH)
        bgv = empty.convert('RGB').resize((round(SW * k), round(SH * k)), Image.BILINEAR)
        x0 = (bgv.width - VW) // 2; y0 = (bgv.height - VH) // 2
        bgv = bgv.crop((x0, y0, x0 + VW, y0 + VH)).filter(ImageFilter.GaussianBlur(28))
        self.bgv = (np.array(bgv).astype(np.float32) * 0.55).astype(np.uint8)
        self._done = {}

    def frame(self, t):
        """La lámina (RGBA 1080x1350) en el segundo t desde que entró."""
        done = sum(1 for b in self.bands if t >= b['t'] + 0.35)
        if done not in self._done:
            im = self.base.copy()
            for b in self.bands[:done]: im.alpha_composite(b['im'], (b['x'], b['y']))
            self._done = {done: im}
        im = self._done[done].copy()
        for b in self.bands[done:]:
            u = (t - b['t']) / 0.35
            if u <= 0: break
            if b['pop']:
                sc = 0.55 + 0.45 * ease_out_back(u)
                w, h = max(1, round(b['im'].width * sc)), max(1, round(b['im'].height * sc))
                lay = with_alpha(b['im'].resize((w, h), Image.BILINEAR), ease_out(u * 1.6))
                im.alpha_composite(lay, (b['x'] + (b['im'].width - w) // 2, b['y'] + (b['im'].height - h) // 2))
            else:
                dx = round(-70 * (1 - ease_out(u)))
                im.alpha_composite(with_alpha(b['im'], ease_out(u * 1.4)), (max(0, b['x'] + dx), b['y']))
        if self.sticker is not None and t > self.t_sticker:
            u = (t - self.t_sticker) / 0.45
            sc = max(0.05, ease_out_back(u)); ang = -25 * (1 - ease_out(u))
            lay = self.stk_im.rotate(ang, resample=Image.BICUBIC, expand=True)
            w, h = max(1, round(lay.width * sc)), max(1, round(lay.height * sc))
            lay = lay.resize((w, h), Image.BILINEAR)
            cx = (self.stk_box[0] + self.stk_box[2]) / 2; cy = (self.stk_box[1] + self.stk_box[3]) / 2
            im.alpha_composite(lay, (round(cx - w / 2), round(cy - h / 2)))
        if self.pepa and t > self.t_pepa:
            self.draw_pepa(im, t - self.t_pepa)
        if self.bubble is not None and t > self.t_bubble:
            u = (t - self.t_bubble) / 0.35
            sc = max(0.05, 0.3 + 0.7 * ease_out_back(u))
            x0, y0, x1, y1 = self.bub_box
            w, h = max(1, round((x1 - x0) * sc)), max(1, round((y1 - y0) * sc))
            lay = with_alpha(self.bub_im.resize((w, h), Image.BILINEAR), ease_out(u * 2))
            im.alpha_composite(lay, (round(x1 - w), round((y0 + y1) / 2 - h / 2)))   # crece desde la cola
        return im

    def draw_pepa(self, im, t):
        p = self.pepa['im']; x, y = self.pepa['xy']; ox, oy = self.pepa['off']
        bob = 7 * math.sin(2 * math.pi * max(0.0, t - 0.55) / 1.7) if t > 0.55 else 0.0
        if self.pop_pepa:      # en los avisos Pepa está sobre la tarjeta: aparece con un rebote
            sc = max(0.05, ease_out_back(t / 0.5))
            w, h = max(1, round(p.width * sc)), max(1, round(p.height * sc))
            pp = p.resize((w, h), Image.BILINEAR)
            sh = self.shadow.resize((max(1, round(self.shadow.width * sc)), max(1, round(self.shadow.height * sc))), Image.BILINEAR)
            px = round(x + (p.width - w) / 2); py = round(y + p.height - h + bob)
            im.alpha_composite(sh, (px + ox - round(self.pad * sc), py + oy - round(self.pad * sc)))
            im.alpha_composite(pp, (px, py))
        else:                  # entra desde abajo de la lámina
            dy = (SH - y + 20) * (1 - ease_out_back(t / 0.55))
            py = round(y + dy + bob)
            im.alpha_composite(self.shadow, (x + ox - self.pad, py + oy - self.pad))
            im.alpha_composite(p, (x, py))

def progress(frame, n, k, frac):
    """Barra tipo historias arriba de la lámina: una rayita por lámina."""
    m, gap, h = 64, 10, 8; y = TOP - 34
    seg = (VW - 2 * m - gap * (n - 1)) / n
    for j in range(n):
        x0 = round(m + j * (seg + gap)); x1 = round(x0 + seg)
        frame[y:y + h, x0:x1] = (90, 80, 70)
        f = 1.0 if j < k else frac if j == k else 0.0
        if f > 0: frame[y:y + h, x0:x0 + max(1, round((x1 - x0) * f))] = C.GOLD

def eventos(slides):
    """Cuándo suena cada efecto, en segundos desde el arranque del video (los mismos tiempos que la animación)."""
    ev, cur, n = [], 0.0, len(slides)
    for k, sl in enumerate(slides):
        for b in sl.bands:
            if b['t'] >= 0: ev.append((cur + b['t'], 'pop' if b['pop'] else 'tic'))
        if sl.sticker is not None: ev.append((cur + sl.t_sticker, 'sello'))
        if sl.pepa and (k == 0 or sl.pop_pepa): ev.append((cur + sl.t_pepa, 'boing'))
        if sl.bubble is not None: ev.append((cur + sl.t_bubble, 'pop_globo'))
        cur += round(sl.dur * FPS) / FPS
        if k + 1 < n:
            ev.append((cur, 'whoosh')); cur += round(PUSH * FPS) / FPS
    return ev, cur

def main(post_path, out=None, mudo=False):
    post = json.load(open(post_path, encoding='utf-8'))
    pid = post['id']; out = out or os.path.join(C.ROOT, 'publish', pid, 'reel_animado.mp4')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    n = len(post['slides'])
    slides = [Slide(post, i, s, n, i == 1, i == n) for i, s in enumerate(post['slides'], 1)]
    ev, total = eventos(slides)
    wav = out + '.audio.wav'
    if mudo:
        audio_in = ['-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=stereo']; afilt = []
    else:
        A.guardar_wav(wav, A.pista(ev, total + 0.1))
        audio_in = ['-i', wav]; afilt = ['-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', '44100']
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{VW}x{VH}',
                           '-r', str(FPS), '-i', '-', *audio_in,
                           '-shortest', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
                           *afilt, '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    frames = 0
    def emit(fr):
        nonlocal frames; ff.stdin.write(fr.tobytes()); frames += 1
    for k, sl in enumerate(slides):
        for f in range(round(sl.dur * FPS)):
            t = f / FPS
            fr = sl.bgv.copy()
            fr[TOP:TOP + SH] = np.array(sl.frame(t).convert('RGB'))
            progress(fr, n, k, t / sl.dur)
            emit(fr)
            if k == 0 and f == round(1.6 * FPS):    # portada: la tapa ya armada
                Image.fromarray(fr).save(os.path.join(os.path.dirname(out), 'portada_reel.jpg'), quality=92)
        if k + 1 < n:          # empujón: la lámina que viene empuja a la actual hacia la izquierda
            a = np.array(sl.frame(sl.dur).convert('RGB')); nx = slides[k + 1]
            b = np.array(nx.frame(0.0).convert('RGB'))
            for f in range(round(PUSH * FPS)):
                e = ease_in_out((f + 1) / (PUSH * FPS)); sx = round(e * VW)
                fr = (sl.bgv.astype(np.float32) * (1 - e) + nx.bgv.astype(np.float32) * e).astype(np.uint8)
                strip = np.concatenate([a, b], axis=1)[:, sx:sx + VW]
                fr[TOP:TOP + SH] = strip
                progress(fr, n, k + 1, 0.0)
                emit(fr)
    ff.stdin.close(); ff.wait()
    if os.path.exists(wav): os.remove(wav)
    print(f'{out}: {frames / FPS:.1f} s, láminas {[sl.dur for sl in slides]}, ' +
          ('sin audio' if mudo else f'audio con {len(ev)} efectos'))

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if a != '--mudo']
    main(*args, mudo='--mudo' in sys.argv[1:])
