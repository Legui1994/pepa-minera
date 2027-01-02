"""Dibuja un carrusel de Instagram (1080x1350) de Pepa Minera a partir de un JSON de post.

Uso: python3 pipeline/carousel.py posts/ID.json out/ID/
Sale una imagen PNG por lámina (01.png, 02.png...) y una hoja de contacto (sheet.jpg).
No gasta créditos: usa las poses y fondos que ya están en assets/.
Fondo temático en láminas interiores: "bg": "nombre" en la lámina, o "inner_bg" en el post
(una lámina con "bg": null queda lisa).
"""
import re
import json, os, sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1080, 1350
M = 64                                    # margen lateral
FONTDIR = '/usr/share/fonts/opentype/inter/'
INK = (38, 22, 16); CREAM = (250, 238, 210); GOLD = (255, 196, 40); COPPER = (196, 98, 45); RED = (200, 55, 40)
BROWN = (110, 70, 45); MUTED = (140, 110, 85); PAPER = (255, 246, 226); TEAL = (32, 118, 116)

def P(p): return os.path.join(ROOT, p)
def font(w, size): return ImageFont.truetype(FONTDIR + {'black': 'Inter-Black.otf', 'bold': 'Inter-Bold.otf', 'semi': 'Inter-SemiBold.otf'}[w], size)
def tsize(d, t, f):
    b = d.textbbox((0, 0), t, font=f); return b[2] - b[0], b[3] - b[1]

def wrap(d, text, f, maxw):
    lines, cur = [], ''
    for w in re.split(r'[ \t\n]+', text.strip()):
        t = (cur + ' ' + w).strip()
        if tsize(d, t, f)[0] > maxw and cur: lines.append(cur); cur = w
        else: cur = t
    return lines + ([cur] if cur else [])

def fit(d, text, weight, size, maxw):
    f = font(weight, size)
    while tsize(d, text, f)[0] > maxw: f = font(weight, f.size - 4)
    return f

def cutout_alpha(rgb):
    """Alfa que vuelve transparente el blanco que toca el borde (igual que build_assets)."""
    white = (rgb.min(axis=2) > 225).astype(np.uint8)
    n, lab = cv2.connectedComponents(white)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])))
    bg = np.isin(lab, [b for b in border if b != 0 or white[0, 0]]) & white.astype(bool)
    return cv2.GaussianBlur(np.where(bg, 0, 255).astype(np.uint8), (3, 3), 0)

_poses = {}
def pepa(name, height):
    """Pepa recortada (sin fondo blanco) con la altura pedida."""
    if name not in _poses:
        if name.startswith('est_'):   # poses de la Pepa 3D (pepa_estudia.py): ya vienen sin fondo
            im = Image.open(P(f'assets/poses/{name}.png')).convert('RGBA')
        else:
            rgb = np.array(Image.open(P(f'assets/poses/{name}.png')).convert('RGB'))
            im = Image.fromarray(np.dstack([rgb, cutout_alpha(rgb)]), 'RGBA')
        _poses[name] = im.crop(im.getbbox())
    im = _poses[name]
    return im.resize((round(im.width * height / im.height), height), Image.LANCZOS)

def shadowed(base, im, xy, blur=14, off=(0, 10), alpha=70):
    sh = Image.new('RGBA', base.size, (0, 0, 0, 0))
    m = im.getchannel('A').point(lambda v: v * alpha // 255)
    sh.paste(Image.new('RGBA', im.size, (0, 0, 0, 255)), (xy[0] + off[0], xy[1] + off[1]), m)
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))
    base.alpha_composite(im, xy)

def pill(d, x, y, text, fill, size=36):
    f = font('black', size); tw, th = tsize(d, text, f)
    d.rounded_rectangle([x, y, x + tw + 48, y + size + 30], 22, fill=fill, outline=INK, width=5)
    d.text((x + 24, y + 13), text, font=f, fill=CREAM)
    return x + tw + 48

def hazard(d, y, h=16):
    """Franja de seguridad minera (dorado y tinta en diagonal)."""
    d.rectangle([0, y, W, y + h], fill=GOLD)
    for x in range(-h, W + h, 36):
        d.polygon([(x, y + h), (x + 18, y + h), (x + 18 + h, y), (x + h, y)], fill=INK)

def header(d, i, n, dark=False):
    hazard(d, 0)
    f = font('black', 30)
    d.ellipse([M, 52, M + 26, 78], fill=GOLD, outline=INK, width=4)
    if dark: d.text((M + 40, 48), 'PEPA MINERA', font=f, fill=CREAM, stroke_width=3, stroke_fill=INK)
    else: d.text((M + 40, 48), 'PEPA MINERA', font=f, fill=INK)
    progress(d, i, n, W - M, 56, dark)

def progress(d, i, n, right, y, dark=False):
    """Avance del carrusel: un segmento por lámina; las vistas en dorado, la actual más larga."""
    sw, cw, gap, h = 18, 46, 8, 16
    x = right - (n - 1) * sw - cw - (n - 1) * gap
    for k in range(1, n + 1):
        w = cw if k == i else sw
        fill = COPPER if k == i else GOLD if k < i else (236, 220, 188)
        d.rounded_rectangle([x, y, x + w, y + h], h // 2, fill=fill, outline=INK if (k <= i or dark) else MUTED, width=3)
        x += w + gap

def bubble(base, text, box_right, y, maxw=520):
    """Globo de diálogo con la cola hacia la derecha (hacia Pepa)."""
    d = ImageDraw.Draw(base); f = font('bold', 36)
    lines = wrap(d, text, f, maxw - 64)
    lh = 46; bw = max(tsize(d, l, f)[0] for l in lines) + 64; bh = len(lines) * lh + 42
    x0, R = box_right - bw, box_right
    d.rounded_rectangle([x0 + 6, y + 8, R + 6, y + bh + 8], 30, fill=(0, 0, 0, 40))
    d.rounded_rectangle([x0, y, R, y + bh], 30, fill='white', outline=INK, width=5)
    t0, t1 = y + bh * 0.42, y + bh * 0.72
    d.polygon([(R - 8, t0), (R - 8, t1), (R + 46, y + bh * 0.66)], fill='white', outline=INK, width=5)
    d.rectangle([R - 12, t0 + 5, R + 1, t1 - 5], fill='white')
    for k, l in enumerate(lines):
        d.text((x0 + 32, y + 20 + k * lh), l, font=f, fill=INK)
    return y + bh

def footer(d, text, maxw=560, label=None):
    if CTX['measure']: return
    f = font('semi', 24); lines = wrap(d, text, f, maxw)
    if CTX['bg'] if label is None else label:   # sobre el fondo, la fuente va en una etiqueta crema para que se lea
        tw = max(tsize(d, l, f)[0] for l in lines)
        y0 = H - 58 - (len(lines) - 1) * 32 - 12
        d.rounded_rectangle([M - 16, y0, M + tw + 16, H - 58 + 24 + 14], 14, fill=CREAM, outline=INK, width=3)
    for k, l in enumerate(lines):
        d.text((M, H - 58 - (len(lines) - 1 - k) * 32), l, font=f, fill=MUTED)

def hero(d, text, y, size=230, color=INK, x=None, maxw=W - 2 * M, mark=True):
    f = fit(d, text, 'black', size, maxw); b = d.textbbox((0, 0), text, font=f)
    tw, th = b[2] - b[0], b[3] - b[1]
    x = M if x is None else x
    # resaltador dorado detrás de la mitad inferior del número
    if mark: d.rounded_rectangle([x - 14, y + th * 0.52, x + tw + 14, y + th + 18], 16, fill=GOLD)
    d.text((x - b[0], y - b[1]), text, font=f, fill=color)
    return y + th

# Fondo temático en las láminas interiores ("bg" en la lámina o "inner_bg" en el post).
# Se dibuja en dos pasadas: la primera mide hasta dónde llega el texto (CTX['measure']) y la
# segunda pone la imagen, un panel crema detrás del texto y a Pepa parada sobre el fondo.
CTX = {'measure': False, 'bg': None, 'panel': None, 'grade': None}

def scene_bg(name):
    bg = Image.open(P(f"assets/backgrounds/{name}.png")).convert('RGB')
    sc = max(W / bg.width, H / bg.height)
    bg = bg.resize((round(bg.width * sc), round(bg.height * sc)), Image.LANCZOS)
    x0 = (bg.width - W) // 2; y0 = bg.height - H          # anclado abajo: ahí está el piso para Pepa
    im = grade(bg.crop((x0, y0, x0 + W, y0 + H)), CTX.get('grade'))
    im.alpha_composite(Image.new('RGBA', (W, H), CREAM + (40,)))   # lo entona con la paleta
    bottom = CTX['panel']
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([-40, -60, W + 40, bottom + 14], 56, fill=(0, 0, 0, 90))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    pn = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(pn).rounded_rectangle([-40, -60, W + 40, bottom], 56, fill=CREAM + (238,), outline=INK, width=6)
    im.alpha_composite(pn)
    return im

def paper_bg(sun=True):
    if CTX['measure']:
        return Image.new('RGBA', (W, H), CREAM + (255,))
    if CTX['bg']:
        return scene_bg(CTX['bg'])
    im = Image.new('RGBA', (W, H), CREAM + (255,))
    d = ImageDraw.Draw(im)
    if sun: d.ellipse([560, 760, 1240, 1440], fill=(246, 224, 178))   # sol detrás de Pepa
    topo(im)
    return im

_topo = {}
def topo(im, seed=7, alpha=34):
    """Curvas de nivel finas, como un plano topográfico de mina, apenas marcadas sobre el papel."""
    if seed not in _topo:
        rng = np.random.default_rng(seed)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        f = np.zeros((H, W), np.float32)
        for _ in range(6):
            fx, fy = rng.uniform(0.0018, 0.0062, 2); px, py = rng.uniform(0, 6.3, 2)
            f += rng.uniform(0.5, 1.2) * np.sin(xx * fx + px) * np.cos(yy * fy + py)
        v = f * 3.2
        dist = np.abs(v - np.round(v)) / (np.hypot(*np.gradient(v)) + 1e-6)   # distancia en px a la curva
        _topo[seed] = np.clip(1.6 - dist, 0, 1)
    lay = np.zeros((H, W, 4), np.uint8); lay[..., :3] = BROWN
    lay[..., 3] = (_topo[seed] * alpha).astype(np.uint8)
    im.alpha_composite(Image.fromarray(lay, 'RGBA'))

GRADES = {   # luz de color (arriba, abajo) que se funde en "luz suave" sobre el fondo pintado
    'cobre': ((255, 128, 52), (150, 70, 60), 0.75),       # atardecer cobrizo
    'amanecer': ((255, 170, 120), (70, 96, 150), 0.6),    # primera luz del turno
    'frio': ((150, 186, 236), (96, 112, 170), 0.55),      # altura, viento y frío
}
def grade(im, kind):
    if not kind: return im.convert('RGBA')
    top, bot, k = GRADES[kind]
    a = np.asarray(im.convert('RGB')).astype(np.float32) / 255
    t = np.linspace(0, 1, a.shape[0])[:, None, None]
    b = (np.array(top) * (1 - t) + np.array(bot) * t) / 255
    soft = (1 - 2 * b) * a ** 2 + 2 * b * a
    out = a * (1 - k) + soft * k
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).convert('RGBA')

def text_block(d, s, y):
    acc = RED if s.get('style') == 'warning' else COPPER
    pill(d, M, y, s['kicker'], acc)
    y += 104
    f = font('black', 52)
    for l in wrap(d, s['lead'], f, W - 2 * M):
        d.text((M, y), l, font=f, fill=INK); y += 64
    return y + 26

def free_right(p, px, py, y0, y1):
    """x más a la izquierda que ocupa Pepa entre las filas y0..y1 (para arrimar el globo)."""
    a = np.array(p.getchannel('A'))[max(0, y0 - py):max(0, y1 - py)] > 40
    cols = np.where(a.any(axis=0))[0]
    return px + (int(cols.min()) if len(cols) else p.width)

def say(im, s, px, py, p, dy):
    """Globo arrimado a la silueta de Pepa, a la altura py+dy."""
    if CTX['measure']: return
    y = py + dy
    right = free_right(p, px, py, y, y + 140) - 50
    bubble(im, s['bubble'], right, y, maxw=min(620, right - 40))

class Hueco:   # sin pose: queda una esquina libre abajo a la derecha para pegar a Pepa a mano
    def __init__(self, w, h): self.width, self.height = w, h

def place_pepa(im, s, height=530, right=W - 30):
    if not s.get('pose'):
        p = Hueco(*s.get('hueco', (300, 360)))
        return right - p.width, H - 40 - p.height, p
    p = pepa(s['pose'], height)
    x, y = right - p.width, H - 40 - p.height
    if not CTX['measure']: shadowed(im, p, (x, y))
    return x, y, p

def slide_cover(s, i, n):
    bg = Image.open(P(f"assets/backgrounds/{s['background']}.png")).convert('RGB')
    sc = max(W / bg.width, H / bg.height)   # cubre toda la lámina, también con fondos apaisados
    bg = bg.resize((round(bg.width * sc), round(bg.height * sc)), Image.LANCZOS)
    x0 = round((bg.width - W) * s.get('bg_fx', 0.5)); top = round((bg.height - H) * 0.15)
    im = grade(bg.crop((x0, top, x0 + W, top + H)), s.get('grade', CTX.get('grade')))
    # degradado oscuro arriba para que el título se lea
    g = np.zeros((H, W, 4), np.uint8); g[..., :3] = INK
    g[..., 3] = (np.clip(1 - np.arange(H) / 700, 0, 1) ** 1.3 * 215).astype(np.uint8)[:, None]
    im.alpha_composite(Image.fromarray(g, 'RGBA'))
    d = ImageDraw.Draw(im)
    hazard(d, 0)
    pill(d, M, 70, s['kicker'], COPPER)
    f = font('black', s.get('title_size', 104)); y = 180
    for line in s['title']:
        parts = line.split('*'); x = M
        for k, part in enumerate(parts):
            if not part: continue
            col = GOLD if k % 2 else CREAM
            d.text((x, y), part, font=f, fill=col, stroke_width=8, stroke_fill=INK)
            x += tsize(d, part, f)[0] + (12 if part.endswith(' ') else 0)
        y += round(f.size * 1.17)
    fs = font('black', 46)
    t = s['sub'] + '  →'; tw, _ = tsize(d, t, fs)
    d.rounded_rectangle([M, y + 26, M + tw + 56, y + 26 + 82], 41, fill=GOLD, outline=INK, width=6)
    d.text((M + 28, y + 40), t, font=fs, fill=INK)
    if s.get('pose'):
        p = pepa(s['pose'], s.get('pose_height', 640))
        shadowed(im, p, ((W - p.width) // 2 + s.get('pose_dx', 150), H - p.height - 30), blur=18, alpha=110)
    if 'sticker' in s: sticker(im, s['sticker'], *s.get('sticker_at', (220, 1060)), r=s.get('sticker_r', 175))
    return im

def sticker(im, lines, cx, cy, r=175, angle=10):
    """Sello tipo estrella, girado, para el gancho de la tapa. lines: [(texto, tamaño), ...]"""
    S = 2 * r + 60; lay = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); c = S / 2
    pts = []
    for k in range(48):
        rr = r if k % 2 == 0 else r * 0.88
        a = np.pi * 2 * k / 48
        pts.append((c + rr * np.cos(a), c + rr * np.sin(a)))
    d.polygon([(x + 8, y + 10) for x, y in pts], fill=(0, 0, 0, 90))
    d.polygon(pts, fill=RED, outline=INK, width=7)
    d.ellipse([c - r * 0.74, c - r * 0.74, c + r * 0.74, c + r * 0.74], outline=CREAM, width=4)
    fs = [(t, font('black', z)) for t, z in lines]
    hs = [d.textbbox((0, 0), t, font=f) for t, f in fs]
    gap = 6; tot = sum(b[3] - b[1] for b in hs) + gap * (len(fs) - 1); y = c - tot / 2
    for (t, f), b in zip(fs, hs):
        w = b[2] - b[0]; d.text((c - w / 2 - b[0], y - b[1]), t, font=f, fill=CREAM, stroke_width=3, stroke_fill=INK)
        y += b[3] - b[1] + gap
    lay = lay.rotate(angle, resample=Image.BICUBIC)
    im.alpha_composite(lay, (int(cx - S / 2), int(cy - S / 2)))

def slide_stat(s, i, n):
    im = paper_bg(); d = ImageDraw.Draw(im); header(d, i, n)
    y = text_block(d, s, 150)
    y = hero(d, s['value'], y + 10, size=s.get('value_size', 230))
    f = font('bold', 42)
    for l in wrap(d, s['sub'], f, W - 2 * M):
        d.text((M, y + 40), l, font=f, fill=BROWN); y += 54
    px, py, p = place_pepa(im, s, height=s.get('pose_height', 530))
    say(im, s, px, py, p, s.get('bubble_dy', 10))
    footer(ImageDraw.Draw(im), s['source'], maxw=px - M - 20)
    return im

def slide_compare(s, i, n):
    im = paper_bg(); d = ImageDraw.Draw(im); header(d, i, n)
    y = text_block(d, s, 150) + 10
    fl = font('bold', 34)
    a, b = s['from'], s['to']
    # antes (apagado) → después (resaltado)
    d.text((M, y), a['label'], font=fl, fill=MUTED)
    fa = font('black', 150); d.text((M, y + 40), a['value'], font=fa, fill=MUTED)
    aw, ah = tsize(d, a['value'], fa)
    ax = M + aw + 40; ay = y + 40 + 95
    d.line([(ax, ay), (ax + 90, ay)], fill=INK, width=12)
    d.polygon([(ax + 86, ay - 30), (ax + 128, ay), (ax + 86, ay + 30)], fill=INK)
    bx = ax + 160
    d.text((bx, y), b['label'], font=fl, fill=BROWN)
    nb = hero(d, b['value'], y + 58, size=150, x=bx, maxw=W - M - bx)
    # sello ×8 sobre la esquina del número resaltado
    cx, cy, r = W - M - 40, nb + 70, 64
    d.ellipse([cx - r + 6, cy - r + 8, cx + r + 6, cy + r + 8], fill=(0, 0, 0, 45))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=COPPER, outline=INK, width=6)
    lines = s['badge'].split('\n')   # "1 de\ncobre" va en dos renglones
    sz = 64  # achicar si el texto no entra en el sello ("−21%")
    while max(tsize(d, t, font('black', sz))[0] for t in lines) > 2 * r - 26 and sz > 30:
        sz -= 2
    fb = font('black', sz); lh = round(sz * 1.0)
    for k, t in enumerate(lines):
        bw, bh = tsize(d, t, fb); bb = d.textbbox((0, 0), t, font=fb)
        ty = cy - lh * len(lines) / 2 + lh * k + (lh - bh) / 2
        d.text((cx - bw / 2 - bb[0], ty - bb[1]), t, font=fb, fill=CREAM)
    px, py, p = place_pepa(im, s, height=540)
    say(im, s, px, py, p, s.get('bubble_dy', 230))
    footer(ImageDraw.Draw(im), s['source'], maxw=px - M - 20)
    return im

def slide_meter(s, i, n):
    im = paper_bg(); d = ImageDraw.Draw(im); header(d, i, n)
    y = text_block(d, s, 150)
    warn = s.get('style') == 'warning'
    fill_c, track_c = (RED, (242, 200, 188)) if warn else (COPPER, (240, 214, 190))
    y = hero(d, s['value'], y + 10, color=RED if warn else INK, mark=not warn, size=s.get('value_size', 230))
    # medidor: pista en un tono claro del mismo color, relleno en el acento
    y += 56; bh = 48; x0, x1 = M, W - M
    d.rounded_rectangle([x0, y, x1, y + bh], bh // 2, fill=track_c, outline=INK, width=5)
    fx = x0 + max(bh, (x1 - x0) * s['fill'])
    d.rounded_rectangle([x0, y, fx, y + bh], bh // 2, fill=fill_c, outline=INK, width=5)
    fl = font('bold', 32); y += bh + 18
    d.text((x0, y), s['left_label'], font=fl, fill=INK)
    rw, _ = tsize(d, s['right_label'], fl); d.text((x1 - rw, y), s['right_label'], font=fl, fill=BROWN)
    d.text((x0, y + 48), s['sub'], font=font('semi', 30), fill=MUTED)
    px, py, p = place_pepa(im, s, height=s.get('pose_height', 480))
    say(im, s, px, py, p, s.get('bubble_dy', 70))
    footer(ImageDraw.Draw(im), s['source'], maxw=px - M - 20)
    return im

def slide_cta(s, i, n):
    im = paper_bg(); d = ImageDraw.Draw(im); header(d, i, n)
    pill(d, M, 150, s['kicker'], COPPER)
    f = font('black', 78); y = 260
    for l in wrap(d, s['title'], f, W - 2 * M):
        d.text((M, y), l, font=f, fill=INK); y += 92
    y += 40; fb = font('bold', 40)
    for k, b in enumerate(s['bullets']):
        d.rounded_rectangle([M, y, M + 56, y + 56], 14, fill=GOLD, outline=INK, width=5)
        nb = str(k + 1); nw, nh = tsize(d, nb, font('black', 34)); bb = d.textbbox((0, 0), nb, font=font('black', 34))
        d.text((M + 28 - nw / 2 - bb[0], y + 28 - nh / 2 - bb[1]), nb, font=font('black', 34), fill=INK)
        lines = wrap(d, b, fb, s.get('wrap', 520))
        for j, l in enumerate(lines):
            d.text((M + 84, y + 4 + j * 50), l, font=fb, fill=INK)
        y += max(1, len(lines)) * 50 + 34
    px, py, p = place_pepa(im, s, height=s.get('pose_height', 600), right=W - 10)
    if s.get('bubble'): say(im, s, px, py, p, s.get('bubble_dy', 40))
    return im

def slide_points(s, i, n):
    """Título + puntos numerados; un punto con warn=true va en recuadro rojo de advertencia."""
    im = paper_bg(); d = ImageDraw.Draw(im); header(d, i, n)
    pill(d, M, 150, s['kicker'], COPPER)
    f = font('black', 60); y = 254
    for l in wrap(d, s['title'], f, W - 2 * M):
        d.text((M, y), l, font=f, fill=INK); y += 72
    y += 26; fb = font('bold', s.get('bullet_size', 37)); lh = round(fb.size * 1.24); k = 0
    for q, b in enumerate(s['bullets']):
        if q and b.get('warn') and not s['bullets'][q - 1].get('warn'): y += 10   # aire antes del recuadro rojo
        lines = wrap(d, b['text'], fb, W - 2 * M - 120)
        hh = max(len(lines) * lh, 50)   # la ficha del número mide más que un renglón
        if b.get('warn'):
            d.rounded_rectangle([M - 8, y - 18, W - M + 8, y + hh + 14], 22, fill=(255, 228, 205), outline=RED, width=5)
            d.ellipse([M + 8, y - 2, M + 64, y + 54], fill=RED, outline=INK, width=5)
            mk = '!'
        else:
            k += 1; mk = str(b.get('n', k))   # 'n' fija la marca: sigue la numeración de otra lámina o pone '+'
            d.rounded_rectangle([M + 8, y - 2, M + 64, y + 54], 14, fill=GOLD, outline=INK, width=5)
        fm = font('black', 34); bb = d.textbbox((0, 0), mk, font=fm)
        d.text((M + 36 - (bb[2] - bb[0]) / 2 - bb[0], y + 26 - (bb[3] - bb[1]) / 2 - bb[1]), mk, font=fm, fill=CREAM if b.get('warn') else INK)
        for j, l in enumerate(lines):
            d.text((M + 92, y + 2 + j * lh), l, font=fb, fill=INK)
        y += hh + (44 if b.get('warn') else 26)
    px, py, p = place_pepa(im, s, height=s.get('pose_height', 400))
    if s.get('bubble'): say(im, s, px, py, p, s.get('bubble_dy', 20))
    footer(ImageDraw.Draw(im), s['source'], maxw=px - M - 20)
    return im

def slide_timeline(s, i, n):
    """Línea de tiempo: año en una ficha a la izquierda, hito y detalle a la derecha."""
    im = paper_bg(); d = ImageDraw.Draw(im); header(d, i, n)
    pill(d, M, 150, s['kicker'], COPPER)
    f = font('black', 60); y = 254
    for l in wrap(d, s['title'], f, W - 2 * M):
        d.text((M, y), l, font=f, fill=INK); y += 72
    y += 34
    fy, ft, fs = font('black', 32), font('black', 48), font('bold', 35)
    cw = 250; tx = M + cw + 34; tw = W - M - tx
    rows = []
    for e in s['events']:
        tl = wrap(d, e['title'], ft, tw); sl = wrap(d, e['sub'], fs, tw) if e.get('sub') else []
        rows.append((e, tl, sl, max(66, len(tl) * 58 + len(sl) * 44) + 42))
    cx = M + cw // 2
    d.line([(cx, y + 30), (cx, y + sum(r[3] for r in rows[:-1]) + 30)], fill=INK, width=8)
    for e, tl, sl, h in rows:
        hl = e.get('highlight')
        d.rounded_rectangle([M, y, M + cw, y + 62], 31, fill=COPPER if hl else GOLD, outline=INK, width=5)
        bb = d.textbbox((0, 0), e['year'], font=fy)
        d.text((cx - (bb[2] - bb[0]) / 2 - bb[0], y + 31 - (bb[3] - bb[1]) / 2 - bb[1]), e['year'], font=fy, fill=CREAM if hl else INK)
        yy = y + 4
        for l in tl: d.text((tx, yy), l, font=ft, fill=INK); yy += 58
        for l in sl: d.text((tx, yy), l, font=fs, fill=BROWN); yy += 44
        y += h
    px, py, p = place_pepa(im, s, height=s.get('pose_height', 400))
    if s.get('bubble'): say(im, s, px, py, p, s.get('bubble_dy', 40))
    footer(ImageDraw.Draw(im), s['source'], maxw=px - M - 20)
    return im

# punto de interés (0 arriba, 1 abajo) de cada fondo, para el recorte del banner
FOCO = {'mina_sanjuan': 0.56, 'mina_oro_sanjuan': 0.56, 'ruta_camiones_pacifico': 0.64, 'agua_cordillera': 0.5,
        'salud_107': 0.64, 'oficina_contable': 0.5, 'mantenimiento': 0.62, 'deposito': 0.56, 'diseno': 0.46,
        'taller': 0.55, 'cocina': 0.5, 'telecom': 0.52, 'laboratorio': 0.52, 'crecida': 0.66,
        'vinedo_sanjuan': 0.55, 'bodega_tanques': 0.6, 'calle_sanjuan': 0.56, 'obra_ciudad': 0.46,
        'deposito_racks': 0.5, 'atacama_concentradora': 0.6}

def banner_bg(name, band, fy, vis=None):
    """Fondo de aviso: la imagen nítida arriba (alto 'band') y la misma, desenfocada y oscura, abajo.
    El punto fy de la imagen queda centrado en la parte visible (0..vis)."""
    src = Image.open(P(f"assets/backgrounds/{name}.png")).convert('RGB')
    k = max(W / src.width, H / src.height)
    full = src.resize((round(src.width * k) + 1, round(src.height * k) + 1), Image.LANCZOS)
    x0, y0 = (full.width - W) // 2, (full.height - H) // 2
    im = full.crop((x0, y0, x0 + W, y0 + H)).filter(ImageFilter.GaussianBlur(16)).convert('RGBA')
    im.alpha_composite(Image.new('RGBA', (W, H), INK + (120,)))
    k = max(W / src.width, band / src.height)
    b = src.resize((round(src.width * k) + 1, round(src.height * k) + 1), Image.LANCZOS)
    y0 = min(max(0, round(b.height * fy - (vis or band) / 2)), b.height - band); x0 = (b.width - W) // 2
    im.paste(b.crop((x0, y0, x0 + W, y0 + band)), (0, 0))
    return im

def job_content(d, s, y):
    """Texto del aviso desde y; devuelve dónde termina."""
    pill(d, M, y, s['kicker'], COPPER, size=32); y += 92
    f = font('black', s.get('title_size', 60))
    for l in wrap(d, s['puesto'], f, W - 2 * M):
        d.text((M, y), l, font=f, fill=INK); y += round(f.size * 1.16)
    y += 6; fe = font('bold', 34)
    for l in wrap(d, s['empresa'], fe, W - 2 * M):
        d.text((M, y), l, font=fe, fill=BROWN); y += 44
    if s.get('tarea'):   # qué se hace en el puesto, en una o dos líneas
        y += 8; ft = font('semi', 30)
        for l in wrap(d, s['tarea'], ft, W - 2 * M):
            d.text((M, y), l, font=ft, fill=INK); y += 40
    y += 16; x = M; fc = font('bold', 30)
    for c in [c for c in (s.get('lugar'), s.get('jornada'), *s.get('extra', [])) if c]:
        tw, _ = tsize(d, c, fc)
        if x + tw + 44 > W - M: x = M; y += 64
        d.rounded_rectangle([x, y, x + tw + 44, y + 52], 26, fill=PAPER, outline=INK, width=4)
        d.text((x + 22, y + 9), c, font=fc, fill=INK); x += tw + 58
    y += 78
    if s.get('requisitos'):
        d.text((M, y), 'QUÉ PIDEN', font=font('black', 28), fill=COPPER); y += 42
        fr = font('bold', 32)
        for r in s['requisitos']:
            d.ellipse([M + 4, y + 12, M + 22, y + 30], fill=GOLD, outline=INK, width=3)
            for l in wrap(d, r, fr, W - 2 * M - 48):
                d.text((M + 40, y), l, font=fr, fill=INK); y += 40
            y += 8
        y += 14
    fp = font('bold', 32); bw = W - 2 * M
    lines = wrap(d, s['postular'], fp, bw - 56)
    nota = s.get('postular_nota', 'Link completo en la descripción')
    bh = 58 + len(lines) * 40 + (38 if nota else 0) + 18
    d.rounded_rectangle([M, y, M + bw, y + bh], 24, fill=(255, 226, 150), outline=INK, width=5)
    d.text((M + 28, y + 16), 'CÓMO POSTULARTE', font=font('black', 28), fill=INK)
    yy = y + 58
    for l in lines:
        d.text((M + 28, yy), l, font=fp, fill=INK); yy += 40
    if nota: d.text((M + 28, yy + 2), nota, font=font('semi', 26), fill=BROWN)
    return y + bh

def slide_job(s, i, n):
    """Aviso de empleo: imagen del rubro arriba, tarjeta con el aviso y Pepa señalando."""
    pad = 34
    scratch = ImageDraw.Draw(Image.new('RGB', (W, H)))
    hc = job_content(scratch, s, 0)
    top = min(640, H - 100 - hc - 2 * pad)
    if top < 300: print(f'  ojo: lámina {i} muy cargada (tarjeta arranca en {top})')
    name = CTX['bg'] or s.get('bg')
    if name:
        im = banner_bg(name, top + 60, s.get('bg_fy', FOCO.get(name, 0.5)), vis=top)
    else:
        im = paper_bg()
    d = ImageDraw.Draw(im)
    hazard(d, 0)
    f = font('black', 30); fb = font('bold', 30); t = f'{i}/{n}'; tw, _ = tsize(d, t, fb)
    d.rounded_rectangle([M - 18, 38, M + 40 + tsize(d, 'PEPA MINERA', f)[0] + 18, 92], 27, fill=CREAM, outline=INK, width=4)
    d.ellipse([M, 52, M + 26, 78], fill=GOLD, outline=INK, width=4)
    d.text((M + 40, 48), 'PEPA MINERA', font=f, fill=INK)
    if s.get('progress'):   # barra de avance (diseño nuevo) en una pastilla crema
        pw = (n - 1) * (18 + 8) + 46
        d.rounded_rectangle([W - M - pw - 22, 38, W - M + 22, 92], 27, fill=CREAM, outline=INK, width=4)
        progress(d, i, n, W - M, 57)
    else:
        d.rounded_rectangle([W - M - tw - 18, 38, W - M + 18, 92], 27, fill=CREAM, outline=INK, width=4)
        d.text((W - M - tw, 48), t, font=fb, fill=BROWN)
    bottom = top + hc + 2 * pad
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([28, top + 8, W - 28, bottom + 14], 44, fill=(0, 0, 0, 110))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([28, top, W - 28, bottom], 44, fill=CREAM, outline=INK, width=6)
    job_content(d, s, top + pad)
    ph = max(200, min(s.get('pose_height', 330), top - 70))
    p = pepa(s.get('pose', 'senalando'), ph)
    shadowed(im, p, (W - 44 - p.width, top + 40 - p.height), blur=12, alpha=90)
    footer(ImageDraw.Draw(im), s['source'], maxw=W - 2 * M - 40)
    return im

def title_area(im, d, s, i, n):
    """Encabezado común de las láminas de datos: pill, título y bajada opcional. Devuelve y."""
    header(d, i, n)
    pill(d, M, 150, s['kicker'], COPPER)
    f = font('black', s.get('title_size', 60)); y = 254
    for l in wrap(d, s['title'], f, W - 2 * M):
        d.text((M, y), l, font=f, fill=INK); y += round(f.size * 1.2)
    if s.get('lead'):
        fl = font('bold', 36); y += 8
        for l in wrap(d, s['lead'], fl, W - 2 * M):
            d.text((M, y), l, font=fl, fill=BROWN); y += 46
    return y

def centered(d, cx, y, text, f, fill, **kw):
    b = d.textbbox((0, 0), text, font=f); d.text((cx - (b[2] - b[0]) / 2 - b[0], y - b[1]), text, font=f, fill=fill, **kw)
    return b[3] - b[1]

def slide_bars(s, i, n):
    """Columnas desde cero (sin cortar el eje): fecha abajo, valor arriba. 'hl' resalta una columna;
    'delta' marca la distancia entre la primera y la última."""
    im = paper_bg(sun=s.get('sun', False)); d = ImageDraw.Draw(im)
    y = title_area(im, d, s, i, n)
    bars = s['bars']; k = len(bars); vmax = max(b['value'] for b in bars)
    top, base = y + 110, s.get('base_y', 960)
    bw = s.get('bar_w', 190); x0 = M + 10; x1 = W - M - 10
    gap = (x1 - x0 - k * bw) / max(1, k - 1)
    xs = [x0 + j * (bw + gap) for j in range(k)]
    tops = [base - (base - top) * b['value'] / vmax for b in bars]
    # guía punteada a la altura de la primera columna y flecha de la caída hasta la última
    if s.get('delta'):
        yr, yl = tops[0], tops[-1]; xe = xs[-1] + bw / 2
        for x in range(int(xs[0] + bw), int(xe), 26):
            d.line([(x, yr), (min(x + 14, xe), yr)], fill=RED, width=5)
        d.line([(xe, yr), (xe, yl - 34)], fill=RED, width=7)
        d.polygon([(xe - 20, yl - 40), (xe + 20, yl - 40), (xe, yl - 12)], fill=RED)
    fv, fn, fs = font('black', 46), font('black', 32), font('bold', 28)
    for j, (b, x, t) in enumerate(zip(bars, xs, tops)):
        hl = b.get('hl')
        col = COPPER if hl else b.get('color') and tuple(b['color']) or (236, 196, 120)
        d.rounded_rectangle([x + 6, t + 8, x + bw + 6, base], 22, fill=(0, 0, 0, 40), corners=(True, True, False, False))
        d.rounded_rectangle([x, t, x + bw, base], 22, fill=col, outline=INK, width=5, corners=(True, True, False, False))
        vy = t - 64 if not (s.get('delta') and j == k - 1) else t - 64
        lab = b['label']
        if s.get('delta') and j == k - 1:   # el valor de la última va adentro de la columna, en crema
            centered(d, x + bw / 2, t + 26, lab, fv, CREAM)
        else:
            centered(d, x + bw / 2, vy, lab, fv, INK)
        centered(d, x + bw / 2, base + 22, b['name'], fn, INK)
        if b.get('note'): centered(d, x + bw / 2, base + 64, b['note'], fs, BROWN)
    d.line([(M - 6, base), (W - M + 6, base)], fill=INK, width=7)
    if s.get('delta'):   # sello con la caída, al lado de la flecha
        xe = xs[-1] + bw / 2; yc = (tops[0] + tops[-1]) / 2; r = 74
        cx = xe - bw / 2 - r - 22
        d.ellipse([cx - r + 6, yc - r + 8, cx + r + 6, yc + r + 8], fill=(0, 0, 0, 45))
        d.ellipse([cx - r, yc - r, cx + r, yc + r], fill=RED, outline=INK, width=6)
        f = fit(d, s['delta'], 'black', 54, 2 * r - 24)
        b = d.textbbox((0, 0), s['delta'], font=f)
        d.text((cx - (b[2] - b[0]) / 2 - b[0], yc - (b[3] - b[1]) / 2 - b[1]), s['delta'], font=f, fill=CREAM)
    if s.get('pose'):
        px, py, p = place_pepa(im, s, height=s.get('pose_height', 270))
        if s.get('bubble'): say(im, s, px, py, p, s.get('bubble_dy', 30))
        fw = px - M - 20
    else:
        fw = W - 2 * M
    footer(ImageDraw.Draw(im), s['source'], maxw=fw)
    return im

def vote_mark(d, cx, cy, r, yes, col):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col, outline=INK, width=5)
    w = max(6, r // 5)
    if yes:
        d.line([(cx - r * 0.45, cy + r * 0.02), (cx - r * 0.1, cy + r * 0.36), (cx + r * 0.5, cy - r * 0.34)], fill=CREAM, width=w, joint='curve')
    else:
        q = r * 0.38
        d.line([(cx - q, cy - q), (cx + q, cy + q)], fill=CREAM, width=w); d.line([(cx - q, cy + q), (cx + q, cy - q)], fill=CREAM, width=w)

def side_card(d, x0, x1, y, side, measure=False):
    """Una columna del 'versus': franja de color con el título, votos opcionales y puntos."""
    col = tuple(side.get('color', COPPER)); cw = x1 - x0
    ft = font('black', 38); tl = wrap(d, side['title'], ft, cw - 40)
    yy = y + 24 + len(tl) * 46 + 18
    body = []
    if side.get('count'):
        body += [('num', 150), ('votes', 124)]
        if side.get('label'): body.append(('label', 56))
    fi = font('bold', side.get('item_size', 34)); lh = round(fi.size * 1.22)
    items = [wrap(d, t, fi, cw - 74) for t in side.get('items', [])]
    for it in items: body.append(('item', len(it) * lh + 26))
    bottom = yy + 22 + sum(h for _, h in body) + 10
    if measure: return bottom
    d.rounded_rectangle([x0 + 6, y + 8, x1 + 6, bottom + 8], 30, fill=(0, 0, 0, 40))
    d.rounded_rectangle([x0, y, x1, bottom], 30, fill=PAPER, outline=INK, width=5)
    d.rounded_rectangle([x0, y, x1, yy], 30, fill=col, outline=INK, width=5, corners=(True, True, False, False))
    for k, l in enumerate(tl): centered(d, (x0 + x1) / 2, y + 24 + k * 46, l, ft, CREAM)
    y2 = yy + 22; j = 0
    for kind, h in body:
        if kind == 'num':
            centered(d, (x0 + x1) / 2, y2 + 4, str(side['count']), font('black', 140), col)
        elif kind == 'votes':
            c = side['count']; r = 50; span = c * 2 * r + (c - 1) * 18; cx = (x0 + x1) / 2 - span / 2 + r
            for v in range(c): vote_mark(d, cx + v * (2 * r + 18), y2 + r + 4, r, side.get('mark') == 'si', col)
        elif kind == 'label':
            centered(d, (x0 + x1) / 2, y2, side['label'], font('black', 38), INK)
        else:
            d.ellipse([x0 + 24, y2 + 12, x0 + 46, y2 + 34], fill=col, outline=INK, width=3)
            for q, l in enumerate(items[j]): d.text((x0 + 62, y2 + q * lh), l, font=fi, fill=INK)
            j += 1
        y2 += h
    return bottom

def slide_versus(s, i, n):
    """Dos columnas enfrentadas (una votación, dos posturas, lo que cambia y lo que no)."""
    im = paper_bg(); d = ImageDraw.Draw(im)
    y = title_area(im, d, s, i, n) + 34
    g = 26; xm = W / 2
    L, R = s['left'], s['right']
    hb = max(side_card(d, M, xm - g, y, L, True), side_card(d, xm + g, W - M, y, R, True))
    if CTX['measure']:   # en la medición las dos tarjetas ocupan lo mismo
        d.rectangle([M, y, W - M, hb], fill=INK)
    else:
        side_card(d, M, xm - g, y, L); side_card(d, xm + g, W - M, y, R)
    if s.get('center'):
        r = 54; cy = y + 70
        d.ellipse([xm - r, cy - r, xm + r, cy + r], fill=GOLD, outline=INK, width=6)
        f = fit(d, s['center'], 'black', 40, 2 * r - 20); b = d.textbbox((0, 0), s['center'], font=f)
        d.text((xm - (b[2] - b[0]) / 2 - b[0], cy - (b[3] - b[1]) / 2 - b[1]), s['center'], font=f, fill=INK)
    y = hb + 34
    if s.get('verdict'):
        fv = font('black', 40); tw, _ = tsize(d, s['verdict'], fv)
        x = (W - tw - 64) / 2
        d.rounded_rectangle([x + 6, y + 8, x + tw + 70, y + 86], 39, fill=(0, 0, 0, 40))
        d.rounded_rectangle([x, y, x + tw + 64, y + 78], 39, fill=GOLD, outline=INK, width=6)
        d.text((x + 32, y + 16), s['verdict'], font=fv, fill=INK)
    if s.get('pose'):
        px, py, p = place_pepa(im, s, height=s.get('pose_height', 300))
        if s.get('bubble'): say(im, s, px, py, p, s.get('bubble_dy', 30))
        fw = px - M - 20
    else:
        fw = W - 2 * M
    footer(ImageDraw.Draw(im), s['source'], maxw=fw)
    return im

def slide_calendar(s, i, n):
    """Ciclo de turno en fichas de días: cada tramo es una fila con su rótulo (7 de trabajo, 7 de descanso)."""
    im = paper_bg(); d = ImageDraw.Draw(im)
    y = title_area(im, d, s, i, n) + 30
    cols = 7; gap = 14; t = (W - 2 * M - (cols - 1) * gap) / cols
    fl, fn, fd = font('black', 32), font('black', 50), font('bold', 22)
    for blk in s['blocks']:
        col = tuple(blk.get('color', COPPER)); light = blk.get('light', False)
        d.text((M, y), blk['label'], font=fl, fill=col if not light else TEAL); y += 50
        for k in range(blk['days']):
            r, c = divmod(k, cols); x = M + c * (t + gap); yy = y + r * (t + gap)
            fill = (206, 232, 226) if light else col
            d.rounded_rectangle([x + 5, yy + 7, x + t + 5, yy + t + 7], 20, fill=(0, 0, 0, 35))
            d.rounded_rectangle([x, yy, x + t, yy + t], 20, fill=fill, outline=INK, width=5)
            centered(d, x + t / 2, yy + t * 0.2, str(blk.get('start', 1) + k), fn, TEAL if light else CREAM)
            centered(d, x + t / 2, yy + t * 0.68, blk.get('day', 'DÍA'), fd, TEAL if light else CREAM)
        y += ((blk['days'] - 1) // cols + 1) * (t + gap) + 26
    if s.get('note'):
        fb = font('bold', 36); y += 6
        for l in wrap(d, s['note'], fb, s.get('note_w', W - 2 * M)):
            d.text((M, y), l, font=fb, fill=INK); y += 46
    if s.get('pose'):
        px, py, p = place_pepa(im, s, height=s.get('pose_height', 300))
        if s.get('bubble'): say(im, s, px, py, p, s.get('bubble_dy', 30))
        fw = px - M - 20
    else:
        fw = W - 2 * M
    footer(ImageDraw.Draw(im), s['source'], maxw=fw)
    return im

# --- Láminas a sangre y piezas dibujadas (celular, entrada, mapa) ---

def full_bg(name, fx=0.5, kind=None, shade=215, reach=700):
    """Fondo pintado a toda la lámina, con su gradación y un degradé oscuro arriba para el texto."""
    bg = Image.open(P(f"assets/backgrounds/{name}.png")).convert('RGB')
    sc = max(W / bg.width, H / bg.height)
    bg = bg.resize((round(bg.width * sc), round(bg.height * sc)), Image.LANCZOS)
    x0 = round((bg.width - W) * fx); top = round((bg.height - H) * 0.15)
    im = grade(bg.crop((x0, top, x0 + W, top + H)), kind)
    if shade:
        g = np.zeros((H, W, 4), np.uint8); g[..., :3] = INK
        g[..., 3] = (np.clip(1 - np.arange(H) / reach, 0, 1) ** 1.3 * shade).astype(np.uint8)[:, None]
        im.alpha_composite(Image.fromarray(g, 'RGBA'))
    return im

def rich_line(d, x, y, line, f, base=CREAM, hl=GOLD, stroke=8, stroke_base=None):
    """Renglón con *palabras* resaltadas."""
    sb = stroke if stroke_base is None else stroke_base
    for k, part in enumerate(line.split('*')):
        if not part: continue
        st = stroke if k % 2 else sb
        d.text((x, y), part, font=f, fill=hl if k % 2 else base, stroke_width=st, stroke_fill=INK)
        x += tsize(d, part, f)[0] + (12 if part.endswith(' ') else 0)

def card_bullets(d, s, x0, x1, y_bottom, fill=CREAM):
    """Tarjeta crema con puntos (warn=true en rojo), apoyada sobre y_bottom. Devuelve su borde de arriba."""
    fb = font('bold', s.get('bullet_size', 34)); lh = round(fb.size * 1.24)
    rows = [(b, wrap(d, b['text'], fb, x1 - x0 - 130)) for b in s['bullets']]
    hc = sum(len(ls) * lh + 26 for _, ls in rows) + 30
    yc = y_bottom - hc
    d.rounded_rectangle([x0 + 6, yc + 8, x1 + 6, y_bottom + 8], 34, fill=(0, 0, 0, 90))
    d.rounded_rectangle([x0, yc, x1, y_bottom], 34, fill=fill, outline=INK, width=6)
    y = yc + 24; k = 0
    for b, ls in rows:
        if b.get('warn'):
            d.ellipse([x0 + 30, y - 2, x0 + 82, y + 50], fill=RED, outline=INK, width=4); mk = '!'
        else:
            k += 1; mk = str(b.get('n', k))
            d.rounded_rectangle([x0 + 30, y - 2, x0 + 82, y + 50], 13, fill=GOLD, outline=INK, width=4)
        fm = font('black', 32); bb = d.textbbox((0, 0), mk, font=fm)
        d.text((x0 + 56 - (bb[2] - bb[0]) / 2 - bb[0], y + 24 - (bb[3] - bb[1]) / 2 - bb[1]), mk, font=fm, fill=CREAM if b.get('warn') else INK)
        for j, l in enumerate(ls):
            d.text((x0 + 104, y + j * lh), l, font=fb, fill=RED if b.get('warn') else INK)
        y += len(ls) * lh + 26
    return yc

def polaroid(im, pz):
    """Foto instantánea hecha con un recorte de nuestros fondos ilustrados, con marco y epígrafe."""
    w = pz.get('w', 280); ph = round(w * 0.8)
    card = Image.new('RGBA', (w + 36, ph + 100), (252, 250, 244, 255))
    src = Image.open(P(f"assets/backgrounds/{pz['src']}.png")).convert('RGB')
    cx, cy, zoom = pz.get('crop', (0.5, 0.5, 2.0))
    cw = src.width / zoom; ch = cw * ph / w
    x0 = min(max(0, cx * src.width - cw / 2), src.width - cw); y0 = min(max(0, cy * src.height - ch / 2), src.height - ch)
    card.paste(src.crop((round(x0), round(y0), round(x0 + cw), round(y0 + ch))).resize((w, ph), Image.LANCZOS), (18, 18))
    dd = ImageDraw.Draw(card)
    dd.rectangle([0, 0, card.width - 1, card.height - 1], outline=(200, 192, 176), width=3)
    centered(dd, card.width / 2, ph + 40, pz['caption'], fit(dd, pz['caption'], 'black', 34, w), INK)
    card = card.rotate(pz.get('angle', 0), resample=Image.BICUBIC, expand=True)
    shadowed(im, card, (pz['x'], pz['y']), blur=10, off=(6, 10), alpha=120)

def slide_feature(s, i, n):
    """Fondo pintado a sangre: título, un número gigante, chips, fotos y una tarjeta con puntos abajo."""
    im = full_bg(s['background'], s.get('bg_fx', 0.5), s.get('grade', CTX.get('grade')), s.get('shade', 225), s.get('reach', 860))
    d = ImageDraw.Draw(im)
    header(d, i, n, dark=True)
    pill(d, M, 150, s['kicker'], tuple(s.get('kicker_color', COPPER)))
    f = font('black', s.get('title_size', 62)); y = 252
    for line in s['title']:
        rich_line(d, M, y, line, f, stroke=6); y += round(f.size * 1.18)
    y += 18
    fn = font('black', s.get('number_size', 210))
    b = d.textbbox((0, 0), s['number'], font=fn, stroke_width=10)
    d.text((M - b[0], y - b[1]), s['number'], font=fn, fill=GOLD, stroke_width=10, stroke_fill=INK)
    y += b[3] - b[1] + 16
    fl = font('black', 40)
    for l in wrap(d, s['number_label'], fl, s.get('label_w', W - 2 * M)):
        d.text((M, y), l, font=fl, fill=CREAM, stroke_width=5, stroke_fill=INK); y += 52
    if s.get('chips'):
        y += 18; x = M; fc = font('black', 32)
        for c in s['chips']:
            tw, _ = tsize(d, c, fc)
            if x + tw + 48 > W - M: x = M; y += 72
            d.rounded_rectangle([x + 4, y + 6, x + tw + 52, y + 64], 29, fill=(0, 0, 0, 90))
            d.rounded_rectangle([x, y, x + tw + 48, y + 58], 29, fill=PAPER, outline=INK, width=4)
            d.text((x + 24, y + 10), c, font=fc, fill=INK); x += tw + 64
    for pz in s.get('polaroids', []): polaroid(im, pz)
    d = ImageDraw.Draw(im)
    yc = card_bullets(d, s, M - 24, W - M + 24, H - 92)
    if s.get('pose'):
        p = pepa(s['pose'], s.get('pose_height', 300))
        px, py = W - 24 - p.width + s.get('pose_dx', 0), yc - p.height + s.get('pose_dy', 14)
        shadowed(im, p, (px, py), blur=12, alpha=100)
        if s.get('bubble'): say(im, s, px, py, p, s.get('bubble_dy', 20))
    footer(ImageDraw.Draw(im), s['source'], maxw=W - 2 * M - 30, label=True)
    return im

_SJ = []
def sj_outline():
    if not _SJ:
        g = json.load(open(P('assets/geo/san_juan.json')))
        ring = g['coordinates'][0] if g['type'] == 'Polygon' else max((p[0] for p in g['coordinates']), key=len)
        lat0 = np.radians(np.mean([c[1] for c in ring]))
        _SJ.extend((c[0] * np.cos(lat0), -c[1]) for c in ring)
    return _SJ

def slide_goal(s, i, n):
    """Meta contra dato: el mapa de la provincia y una barra con la meta marcada y el dato real (o '?')."""
    im = paper_bg(sun=False); d = ImageDraw.Draw(im)
    y = title_area(im, d, s, i, n) + 34
    # mapa de San Juan
    pts = np.array(sj_outline()); mx, my = pts.min(0); Mx, My = pts.max(0)
    bw, bh = 380, 540; k = min(bw / (Mx - mx), bh / (My - my))
    ox = M + 10 + (bw - (Mx - mx) * k) / 2; oy = y + (bh - (My - my) * k) / 2
    poly = [(ox + (a - mx) * k, oy + (b - my) * k) for a, b in pts]
    d.polygon([(a + 8, b + 10) for a, b in poly], fill=(0, 0, 0, 40))
    d.polygon(poly, fill=GOLD, outline=INK, width=6)
    cxm = ox + (Mx - mx) * k * 0.52; cym = oy + (My - my) * k * 0.5
    centered(d, cxm, cym - 40, 'SAN', font('black', 40), INK)
    centered(d, cxm, cym + 6, 'JUAN', font('black', 40), INK)
    # barra de la meta
    bx0, bx1 = M + 450, M + 540; by0, by1 = y + 10, y + bh
    d.rounded_rectangle([bx0 + 6, by0 + 8, bx1 + 6, by1 + 8], 24, fill=(0, 0, 0, 35))
    d.rounded_rectangle([bx0, by0, bx1, by1], 24, fill=(244, 232, 206), outline=INK, width=5)
    val = s.get('value')
    if val is None:   # sin dato: rayado y un signo de pregunta
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        for t in range(-200, 400, 26):
            ld.line([(bx0, by1 - 60 - t), (bx1, by1 - t)], fill=MUTED + (110,), width=6)
        m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).rounded_rectangle([bx0 + 5, by0 + 5, bx1 - 5, by1 - 5], 20, fill=255)
        im.paste(lay, (0, 0), Image.composite(lay, Image.new('RGBA', (W, H)), m).getchannel('A'))
        d = ImageDraw.Draw(im)
        centered(d, (bx0 + bx1) / 2, by1 - 170, '?', font('black', 110), INK)
    goal = s['goal'] / 100; yg = by1 - (by1 - by0) * goal
    for x in range(int(bx0 - 26), int(bx1 + 40), 22):
        d.line([(x, yg), (x + 12, yg)], fill=RED, width=7)
    d.polygon([(bx1 + 40, yg - 30), (bx1 + 86, yg - 15), (bx1 + 40, yg)], fill=RED, outline=INK, width=3)
    d.line([(bx1 + 40, yg - 32), (bx1 + 40, yg + 4)], fill=INK, width=5)
    fz = font('semi', 26)
    d.text((bx0 - 70, by1 - 18), '0%', font=fz, fill=MUTED); d.text((bx0 - 92, by0 - 4), '100%', font=fz, fill=MUTED)
    xr = bx1 + 104
    hero(d, s['goal_label'], yg - 92, size=140, x=xr, maxw=W - M - xr)
    fl = font('bold', 32); yy = yg + 70
    for l in wrap(d, s['goal_text'], fl, W - M - xr):
        d.text((xr, yy), l, font=fl, fill=BROWN); yy += 42
    fq = font('black', 32); yy = max(yy + 40, by1 - 120)
    for l in wrap(d, s['now_text'], fq, W - M - xr):
        d.text((xr, yy), l, font=fq, fill=TEAL); yy += 42
    # puntos
    y = by1 + 44; fb = font('bold', 34); lh = 42
    for k2, b in enumerate(s['bullets']):
        d.rounded_rectangle([M + 8, y - 2, M + 60, y + 50], 13, fill=GOLD, outline=INK, width=4)
        centered(d, M + 34, y + 9, str(k2 + 1), font('black', 30), INK)
        for j, l in enumerate(wrap(d, b, fb, W - 2 * M - 100)):
            d.text((M + 88, y + j * lh), l, font=fb, fill=INK)
        y += len(wrap(d, b, fb, W - 2 * M - 100)) * lh + 22
    footer(ImageDraw.Draw(im), s['source'], maxw=W - 2 * M)
    return im

def slide_ticket(s, i, n):
    """Entrada con la fecha de cierre en el talón, sobre fondo cobre."""
    im = Image.new('RGBA', (W, H), COPPER + (255,))
    topo(im, seed=11, alpha=60)
    d = ImageDraw.Draw(im); header(d, i, n, dark=True)
    pill(d, M, 150, s['kicker'], INK)
    f = font('black', s.get('title_size', 66)); y = 252
    for line in s['title']:
        rich_line(d, M, y, line, f, stroke=6); y += round(f.size * 1.18)
    tx0, tx1, ty0 = M - 16, W - M + 16, y + 34
    sw = 250; px = tx1 - sw
    fsm, ft, flb, ftx = font('black', 28), font('black', 50), font('black', 24), font('bold', 33)
    mw = px - tx0 - 80
    blocks = [(r['label'], wrap(d, r['text'], ftx, mw)) for r in s['rows']]
    th = 40 + 40 + 68 + sum(34 + len(ls) * 42 + 22 for _, ls in blocks) + 20
    th = max(th, 520)
    d.rounded_rectangle([tx0 + 8, ty0 + 12, tx1 + 8, ty0 + th + 12], 30, fill=(0, 0, 0, 80))
    d.rounded_rectangle([tx0, ty0, tx1, ty0 + th], 30, fill=CREAM, outline=INK, width=6)
    for yy in (ty0, ty0 + th):   # muescas del troquel
        d.ellipse([px - 28, yy - 28, px + 28, yy + 28], fill=COPPER, outline=INK, width=6)
        d.rectangle([px - 30, yy - 31 if yy == ty0 else yy, px + 30, yy if yy == ty0 else yy + 31], fill=COPPER)
    for yy in range(ty0 + 44, ty0 + th - 40, 26):
        d.line([(px, yy), (px, yy + 13)], fill=INK, width=5)
    x = tx0 + 40; yy = ty0 + 36
    d.text((x, yy), s['brand'], font=fsm, fill=COPPER); yy += 40
    d.text((x, yy), s['headline'], font=ft, fill=INK); yy += 68
    for lab, ls in blocks:
        d.text((x, yy), lab, font=flb, fill=MUTED); yy += 34
        for l in ls: d.text((x, yy), l, font=ftx, fill=INK); yy += 42
        yy += 22
    cx = px + sw / 2; yy = ty0 + 60
    yy += centered(d, cx, yy, s['stub_top'], font('black', 30), COPPER) + 22
    yy += centered(d, cx, yy, s['stub_big'], font('black', 170), INK) + 18
    yy += centered(d, cx, yy, s['stub_mid'], font('black', 56), INK) + 24
    centered(d, cx, yy, s['stub_note'], fit(d, s['stub_note'], 'bold', 28, sw - 30), BROWN)
    if s.get('pose'):
        p = pepa(s['pose'], s.get('pose_height', 330))
        ppx, ppy = W - 30 - p.width, H - 36 - p.height
        shadowed(im, p, (ppx, ppy), blur=12, alpha=100)
        if s.get('bubble'): say(im, s, ppx, ppy, p, s.get('bubble_dy', 40))
        fw = ppx - M - 30
    else:
        fw = W - 2 * M
    footer(ImageDraw.Draw(im), s['source'], maxw=fw, label=True)
    return im

def phone(w, h, screen):
    """Celular dibujado: cuerpo tinta, pantalla crema. screen(d, x0, y0, x1, y1, layer) dibuja adentro."""
    lay = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 60, fill=INK)
    d.rounded_rectangle([16, 16, w - 17, h - 17], 46, fill=(252, 249, 242))
    screen(d, 16, 16, w - 17, h - 17, lay)
    d.rounded_rectangle([w / 2 - 60, 26, w / 2 + 60, 52], 13, fill=INK)        # cámara
    return lay

def comment_card(text, w, col, angle):
    f = font('bold', 34); scratch = ImageDraw.Draw(Image.new('RGB', (10, 10)))
    lines = wrap(scratch, text, f, w - 140)
    h = 74 + len(lines) * 42 + 34
    lay = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 30, fill='white', outline=INK, width=5)
    d.ellipse([22, 22, 82, 82], fill=col, outline=INK, width=4)
    d.ellipse([42, 32, 62, 52], fill=CREAM); d.chord([32, 52, 72, 92], 180, 360, fill=CREAM)   # silueta genérica
    d.rounded_rectangle([102, 28, 102 + 150, 44], 8, fill=(222, 214, 200))
    for k, l in enumerate(lines): d.text((102, 56 + k * 42), l, font=f, fill=INK)
    d.text((102, 56 + len(lines) * 42 + 4), 'Responder', font=font('semi', 22), fill=MUTED)
    return lay.rotate(angle, resample=Image.BICUBIC, expand=True)

def slide_hook(s, i, n):
    """Tapa de gancho: fondo amarillo casco con franjas negras, un celular y los comentarios que salen de él."""
    im = Image.new('RGBA', (W, H), GOLD + (255,))
    topo(im, seed=5, alpha=46)
    d = ImageDraw.Draw(im)
    for x in range(-200, W + 200, 64):                               # franja ancha de seguridad abajo
        d.polygon([(x, H), (x + 32, H), (x + 32 + 70, H - 70), (x + 70, H - 70)], fill=INK)
    d.rectangle([0, H - 74, W, H - 70], fill=INK)
    hazard(d, 0)
    pill(d, M, 70, s['kicker'], INK)
    f = font('black', s.get('title_size', 112)); y = 168
    for line in s['title']:
        rich_line(d, M, y, line, f, base=INK, hl=CREAM, stroke=8, stroke_base=0); y += round(f.size * 1.14)
    def screen(dd, x0, y0, x1, y1, lay):
        yy = y0 + 64
        dd.ellipse([x0 + 22, yy, x0 + 66, yy + 44], fill=GOLD, outline=INK, width=3)
        dd.text((x0 + 80, yy + 8), 'pepaminera', font=font('black', 24), fill=INK); yy += 62
        src = Image.open(P(f"assets/backgrounds/{s.get('post_bg', 'mina_sanjuan')}.png")).convert('RGB')
        ph = round((x1 - x0) * 0.9); pw = x1 - x0
        cw = min(src.width, round(src.height * pw / ph)); ch = round(cw * ph / pw); cx0 = (src.width - cw) // 2
        crop = src.crop((cx0, src.height - ch, cx0 + cw, src.height)).resize((pw, ph), Image.LANCZOS)
        lay.paste(crop, (x0, yy)); yy += ph + 20
        dd.text((x0 + 22, yy), 'EMPLEO MINERO', font=font('black', 26), fill=COPPER); yy += 40
        for wdt in (0.8, 0.6): dd.rounded_rectangle([x0 + 22, yy, x0 + 22 + (x1 - x0 - 44) * wdt, yy + 14], 7, fill=(222, 214, 200)); yy += 26
    ph_im = phone(400, 800, screen).rotate(-6, resample=Image.BICUBIC, expand=True)
    shadowed(im, ph_im, (W - ph_im.width - 20, y + 10), blur=18, off=(10, 16), alpha=120)
    yc = y + s.get('comments_dy', 60)
    cols = [TEAL, COPPER, BROWN, RED]
    for k, (t, dx, ang) in enumerate(zip(s['comments'], (0, 60, 10), (2, -2, 1.5))):
        c = comment_card(t, s.get('comment_w', 600), cols[k % 4], ang)
        shadowed(im, c, (M - 10 + dx, yc), blur=10, off=(6, 10), alpha=110)
        yc += c.height - 6
    p = pepa(s['pose'], s.get('pose_height', 360))
    shadowed(im, p, (s.get('pose_x', 40), H - 78 - p.height), blur=14, alpha=110)
    if 'sticker' in s: sticker(im, s['sticker'], *s.get('sticker_at', (860, 1120)), r=s.get('sticker_r', 150))
    d = ImageDraw.Draw(im)
    fs = font('semi', 24); t = s['source']; tw, _ = tsize(d, t, fs)
    d.rounded_rectangle([W - M - tw - 20, H - 122, W - M + 12, H - 84], 12, fill=CREAM, outline=INK, width=3)
    d.text((W - M - tw - 4, H - 117), t, font=fs, fill=INK)
    return im

def slide_chat(s, i, n):
    """Alerta de estafa: los pasos a la izquierda, el chat de ejemplo en un celular y el consejo grande abajo."""
    im = Image.new('RGBA', (W, H), (40, 28, 24, 255))
    topo(im, seed=13, alpha=70)
    d = ImageDraw.Draw(im); header(d, i, n, dark=True)
    pill(d, M, 150, s['kicker'], RED)
    f = font('black', s.get('title_size', 62)); y = 252
    for line in s['title']:
        rich_line(d, M, y, line, f, stroke=6); y += round(f.size * 1.18)
    def screen(dd, x0, y0, x1, y1, lay):
        dd.rectangle([x0, y0 + 50, x1, y0 + 118], fill=(214, 204, 186))
        dd.ellipse([x0 + 18, y0 + 62, x0 + 62, y0 + 106], fill=MUTED)
        dd.text((x0 + 76, y0 + 64), s.get('chat_name', 'Reclutador'), font=font('black', 24), fill=INK)
        dd.text((x0 + 76, y0 + 92), 'cuenta de empresa', font=font('semi', 18), fill=BROWN)
        yy = y0 + 140; fm = font('bold', 24)
        for m in s['chat']:
            me = m.get('me'); ls = wrap(dd, m['text'], fm, (x1 - x0) * 0.72)
            bw = max(tsize(dd, l, fm)[0] for l in ls) + 34; bh = len(ls) * 31 + 22
            bx = x1 - 16 - bw if me else x0 + 16
            dd.rounded_rectangle([bx, yy, bx + bw, yy + bh], 18, fill=(214, 240, 206) if me else 'white', outline=(170, 160, 146), width=2)
            for k, l in enumerate(ls): dd.text((bx + 17, yy + 10 + k * 31), l, font=fm, fill=INK)
            yy += bh + 16
    pw, phh = s.get('phone_w', 370), s.get('phone_h', 660)
    ph_im = phone(pw, phh, screen)
    st = Image.new('RGBA', (pw, phh), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    fs = font('black', 74); tw, th = tsize(sd, s['stamp'], fs)
    sx, sy = (pw - tw) / 2, phh * 0.66
    sd.rounded_rectangle([sx - 22, sy - 14, sx + tw + 22, sy + th + 34], 16, outline=RED + (235,), width=9)
    sd.text((sx, sy), s['stamp'], font=fs, fill=RED + (235,))
    ph_im.alpha_composite(st.rotate(18, resample=Image.BICUBIC))
    ph_im = ph_im.rotate(-4, resample=Image.BICUBIC, expand=True)
    phx, phy = W - ph_im.width - 26, y + 26
    shadowed(im, ph_im, (phx, phy), blur=18, off=(10, 16), alpha=150)
    d = ImageDraw.Draw(im)
    tag = s.get('tag', 'EJEMPLO'); ft = font('black', 26); tw, _ = tsize(d, tag, ft)
    d.rounded_rectangle([phx + 40, phy - 20, phx + 40 + tw + 36, phy + 22], 21, fill=GOLD, outline=INK, width=4)
    d.text((phx + 58, phy - 12), tag, font=ft, fill=INK)
    # pasos
    x0, x1 = M, phx - 20; yy = y + 40; fb = font('bold', 34)
    for k, t in enumerate(s['steps'], 1):
        d.ellipse([x0, yy - 4, x0 + 54, yy + 50], fill=RED, outline=CREAM, width=4)
        centered(d, x0 + 27, yy + 8, str(k), font('black', 30), CREAM)
        ls = wrap(d, t, fb, x1 - x0 - 80)
        for j, l in enumerate(ls): d.text((x0 + 76, yy + j * 42), l, font=fb, fill=CREAM)
        yy += len(ls) * 42 + 30
    fe = font('bold', 32)
    for l in wrap(d, s['explain'], fe, x1 - x0):
        d.text((x0, yy), l, font=fe, fill=GOLD); yy += 42
    # consejo grande en la columna de la izquierda, bajo los pasos
    yb = yy + 26
    fn = font('black', s.get('big_size', 124))
    b = d.textbbox((0, 0), s['big'], font=fn, stroke_width=9)
    d.text((M - b[0], yb - b[1]), s['big'], font=fn, fill=GOLD, stroke_width=9, stroke_fill=INK)
    yb += b[3] - b[1] + 12
    for l in wrap(d, s['big_sub'], font('black', 54), x1 - x0):
        d.text((M, yb), l, font=font('black', 54), fill=CREAM); yb += 62
    # el dato útil, en una franja dorada abajo
    ft2 = font('black', 34); tl = wrap(d, s['tip'], ft2, W - 2 * M - 60)
    hb = len(tl) * 44 + 36; yt = H - 100 - hb
    d.rounded_rectangle([M - 16, yt, W - M + 16, yt + hb], 26, fill=GOLD, outline=INK, width=5)
    for j, l in enumerate(tl): d.text((M + 14, yt + 18 + j * 44), l, font=ft2, fill=INK)
    footer(ImageDraw.Draw(im), s['source'], maxw=W - 2 * M - 30, label=True)
    return im

MEDAL = {1: (255, 205, 60), 2: (206, 210, 216), 3: (205, 127, 70)}

def slide_podium(s, i, n):
    """Podio de tres (2.º a la izquierda, 1.º al centro, 3.º a la derecha). Un escalón con hl va en cobre
    y Pepa se para arriba. Las alturas marcan el puesto, no el valor: el valor va escrito."""
    im = paper_bg(); d = ImageDraw.Draw(im)
    title_area(im, d, s, i, n)
    base = s.get('base_y', 1205); sw, g = 300, 18; x0 = (W - 3 * sw - 2 * g) / 2
    hs = s.get('heights', {1: 470, 2: 350, 3: 265}); hs = {int(k): v for k, v in hs.items()}
    order = sorted(s['podium'], key=lambda e: [2, 1, 3].index(e['rank']))
    fr, fn, fv = font('black', 58), font('black', 38), font('black', 54)
    for k, e in enumerate(order):
        x = x0 + k * (sw + g); t = base - hs[e['rank']]; hl = e.get('hl')
        col = COPPER if hl else PAPER; txt = CREAM if hl else INK
        d.rectangle([x + 8, t + 10, x + sw + 8, base], fill=(0, 0, 0, 40))
        d.rounded_rectangle([x, t, x + sw, base + 20], 26, fill=col, outline=INK, width=6, corners=(True, True, False, False))
        cx = x + sw / 2; r = 46; cy = t + 62
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=MEDAL[e['rank']], outline=INK, width=5)
        centered(d, cx, cy - 26, str(e['rank']), fr, INK)
        y = cy + r + 22
        for l in wrap(d, e['name'], fn, sw - 30):
            centered(d, cx, y, l, fn, txt); y += 46
        centered(d, cx, y + 8, e['label'], fit(d, e['label'], 'black', 54, sw - 30), txt)
        if e.get('note'): centered(d, cx, y + 78, e['note'], font('bold', 26), txt)
        if hl and s.get('pose'):
            pp = pepa(s['pose'], s.get('pose_height', 300))
            shadowed(im, pp, (round(cx - pp.width / 2), t - pp.height + 6), blur=10, alpha=80)
            hl_top = (cx, t - pp.height)
    d = ImageDraw.Draw(im)
    d.line([(M - 20, base + 20), (W - M + 20, base + 20)], fill=INK, width=7)
    footer(d, s['source'], maxw=W - 2 * M)
    return im

def slide_hbars(s, i, n):
    """Barras horizontales desde cero, positivas y negativas. 'rows': [{name, value, hl}].
    El valor de las negativas va del lado derecho del cero, para no pisar los nombres."""
    im = paper_bg(); d = ImageDraw.Draw(im)
    y0 = title_area(im, d, s, i, n) + s.get('gap', 30)
    rows = s['rows']; k = len(rows); y1 = s.get('bottom', 1232)
    rh = min(s.get('max_row', 120), (y1 - y0) / k)
    fs = round(min(44, max(23, rh * s.get('font_k', 0.62)))); fn, fb = font('bold', fs), font('black', fs)
    namew = max(tsize(d, r['name'], fb)[0] for r in rows) + 26
    xl, xr = M + namew, W - M - s.get('right_pad', 110)
    vmin = min(0, min(r['value'] for r in rows)); vmax = max(0, max(r['value'] for r in rows))
    sx = (xr - xl) / (vmax - vmin); xz = xl - vmin * sx
    bh = rh * s.get('bar_k', 0.64); pos, neg = tuple(s.get('pos', TEAL)), tuple(s.get('neg', (214, 104, 78)))
    split = s.get('split')
    for j, r in enumerate(rows):
        y = y0 + j * rh; cy = y + rh / 2; v = r['value']; hl = r.get('hl')
        if hl:
            d.rounded_rectangle([M - 16, y + 1, W - M + 16, y + rh - 1], rh / 2, fill=(255, 226, 150), outline=INK, width=4)
        f = fb if hl else fn
        tw, _ = tsize(d, r['name'], f); bb = d.textbbox((0, 0), r['name'], font=f)
        d.text((xl - 18 - tw - bb[0], cy - (bb[3] - bb[1]) / 2 - bb[1]), r['name'], font=f, fill=INK)
        xe = xz + v * sx; a, b = sorted((xz, xe))
        col = COPPER if hl else pos if v >= 0 else neg
        if b - a >= 2:
            d.rounded_rectangle([a, cy - bh / 2, b, cy + bh / 2], min(bh / 2, 10), fill=col, outline=INK, width=3 if not hl else 4)
        lab = r.get('label', (('+' if v > 0 else '') + f"{v:.1f}").replace('.', ',').replace('-', '−') + s.get('unit', ''))
        lf = font('black', fs + (4 if hl else 0)); lw, _ = tsize(d, lab, lf); lb = d.textbbox((0, 0), lab, font=lf)
        lx = (xe + 12) if v >= 0 else (xz + 12)
        d.text((lx - lb[0], cy - (lb[3] - lb[1]) / 2 - lb[1]), lab, font=lf, fill=INK)
        if split and j == split - 1:   # línea entre los que crecieron y los que cayeron
            yy = y + rh
            for x in range(int(M - 10), int(W - M + 10), 24): d.line([(x, yy), (x + 12, yy)], fill=MUTED, width=3)
    d.line([(xz, y0 - 6), (xz, y0 + k * rh + 6)], fill=INK, width=4)
    for t in s.get('tags', []):   # carteles al costado: [texto, fila, color]
        text, row, c = t; ty = y0 + row * rh; ft = font('black', 30); tw, _ = tsize(d, text, ft)
        x = W - M - tw - 40
        d.rounded_rectangle([x, ty, x + tw + 40, ty + 50], 25, fill=tuple(c), outline=INK, width=4)
        d.text((x + 20, ty + 8), text, font=ft, fill=CREAM)
    if s.get('pose'):
        pp = pepa(s['pose'], s.get('pose_height', 260)); px, py = s['pose_at']
        shadowed(im, pp, (px, py), blur=10, alpha=80)
        if s.get('bubble'): bubble(im, s['bubble'], px - 10, py + s.get('bubble_dy', 0), maxw=s.get('bubble_w', 420))
    footer(ImageDraw.Draw(im), s['source'], maxw=W - 2 * M)
    return im

def slide_consulta(s, i, n):
    """«Nos preguntaron»: la consulta de un seguidor (sin nombre ni foto) y la respuesta de Pepa,
    como mensajes privados. Muestra que la cuenta contesta y arma contenido a pedido."""
    im = paper_bg(); d = ImageDraw.Draw(im); header(d, i, n)
    pill(d, M, 150, s['kicker'], COPPER)
    f = font('black', s.get('title_size', 60)); y = 254
    for l in wrap(d, s['title'], f, W - 2 * M):
        d.text((M, y), l, font=f, fill=INK); y += round(f.size * 1.2)
    y += 30; fm = font('bold', s.get('msg_size', 36)); lh = round(fm.size * 1.28)
    fl = font('semi', 24); av = 78
    for m in s['chat']:
        me = m.get('pepa')
        ls = wrap(d, m['text'], fm, W - 2 * M - av - 140)
        bw = max(tsize(d, l, fm)[0] for l in ls) + 52; bh = len(ls) * lh + 34
        label = 'Pepa Minera' if me else m.get('who', 'Un seguidor')
        if me:
            ax = W - M - av; bx = ax - 18 - bw
        else:
            ax = M; bx = M + av + 18
        lw = tsize(d, label, fl)[0]
        d.text((bx + bw - lw - 6 if me else bx + 6, y), label, font=fl, fill=BROWN)
        y += 34
        # avatar: Pepa en un círculo dorado; el seguidor, una silueta genérica (nunca su foto)
        if me:
            d.ellipse([ax, y + bh - av, ax + av, y + bh], fill=GOLD, outline=INK, width=4)
            face = pepa(s.get('avatar_pose', 'saludo'), int(av * 1.25))
            mask = Image.new('L', (av, av), 0); ImageDraw.Draw(mask).ellipse([4, 4, av - 4, av - 4], fill=255)
            crop = Image.new('RGBA', (av, av), (0, 0, 0, 0))
            crop.alpha_composite(face, ((av - face.width) // 2, 2))
            crop.putalpha(Image.fromarray(np.minimum(np.array(crop.getchannel('A')), np.array(mask))))
            im.alpha_composite(crop, (ax, y + bh - av)); d = ImageDraw.Draw(im)
        else:
            d.ellipse([ax, y + bh - av, ax + av, y + bh], fill=(214, 204, 186), outline=INK, width=4)
            cx, cy = ax + av // 2, y + bh - av // 2
            d.ellipse([cx - 14, cy - 24, cx + 14, cy + 4], fill=MUTED)
            d.pieslice([cx - 26, cy + 6, cx + 26, cy + 52], 180, 360, fill=MUTED)
        d.rounded_rectangle([bx + 5, y + 7, bx + bw + 5, y + bh + 7], 28, fill=(0, 0, 0, 35))
        d.rounded_rectangle([bx, y, bx + bw, y + bh], 28, fill=(255, 226, 150) if me else 'white', outline=INK, width=4)
        for k, l in enumerate(ls):
            d.text((bx + 26, y + 17 + k * lh), l, font=fm, fill=INK)
        y += bh + 30
    if s.get('pose'):
        px, py, p = place_pepa(im, s, height=s.get('pose_height', 360))
        if s.get('bubble'): say(im, s, px, py, p, s.get('bubble_dy', 20))
    else:
        px = W - 300
    footer(ImageDraw.Draw(im), s.get('source', ''), maxw=px - M - 20)
    return im

def slide_logos(s, i, n):
    """Lista con el logo original en un cuadrito, el nombre, dónde se usa (celular / compu) y una nota corta."""
    im = paper_bg(); d = ImageDraw.Draw(im); header(d, i, n)
    pill(d, M, 150, s['kicker'], COPPER)
    f = font('black', 60); y = 254
    for l in wrap(d, s['title'], f, W - 2 * M): d.text((M, y), l, font=f, fill=INK); y += 72
    y += 22; T = s.get('tile', 124); fn, ft, fs, fv = font('black', 44), font('black', 27), font('bold', 34), font('black', 46)
    for r in s['rows']:
        tx = M + T + 34; vw = d.textbbox((0, 0), r['value'], font=fv)[2] + 20 if r.get('value') else 0
        nl = wrap(d, r['note'], fs, W - M - tx - vw) if r.get('note') else []; yy = y
        d.rounded_rectangle([M, y, M + T, y + T], 26, fill=(255, 255, 255), outline=INK, width=6)
        if r.get('logo'):
            a = Image.open(P(f"assets/logos/{r['logo']}")).convert('RGBA').resize((T - 12, T - 12), Image.LANCZOS)
            m = Image.new('L', a.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, T - 13, T - 13], 21, fill=255)
            q = Image.new('RGBA', a.size, (255, 255, 255, 255)); q.alpha_composite(a); im.paste(q, (M + 6, y + 6), m)
        hc = 52 + (44 if r.get('tags') else 0) + len(nl) * 41; yy = y + max(0, (T - hc) // 2)
        d.text((tx, yy - 4), r['name'], font=fn, fill=INK); yy += 54
        if r.get('tags'):
            x = tx
            for t in r['tags']:
                w = d.textbbox((0, 0), t, font=ft)[2] + 32; d.rounded_rectangle([x, yy, x + w, yy + 40], 20, fill=(40, 116, 104) if 'CELU' in t else (38, 92, 140) if 'COMPU' in t else COPPER); d.text((x + 16, yy + 3), t, font=ft, fill=CREAM); x += w + 12
            yy += 48
        for l in nl: d.text((tx, yy), l, font=fs, fill=BROWN); yy += 41
        if vw: d.text((W - M - vw + 20, y + T // 2 - 30), r['value'], font=fv, fill=COPPER)
        y += max(T, hc) + s.get('gap', 30)
    px, py, p = place_pepa(im, s, height=s.get('pose_height', 340))
    if s.get('bubble'): say(im, s, px, py, p, s.get('bubble_dy', 20))
    footer(ImageDraw.Draw(im), s['source'], maxw=px - M - 20)
    return im

RENDER = {'logos': slide_logos, 'consulta': slide_consulta, 'job': slide_job, 'timeline': slide_timeline, 'points': slide_points, 'cover': slide_cover, 'stat': slide_stat, 'compare': slide_compare, 'meter': slide_meter, 'cta': slide_cta,
          'bars': slide_bars, 'versus': slide_versus, 'calendar': slide_calendar,
          'feature': slide_feature, 'goal': slide_goal, 'ticket': slide_ticket, 'hook': slide_hook, 'chat': slide_chat,
          'podium': slide_podium, 'hbars': slide_hbars}

def main(post_path, out_dir):
    post = json.load(open(post_path)); os.makedirs(out_dir, exist_ok=True)
    slides = post['slides']; n = len(slides); ims = []
    # Regla de Legui: el guiño es para un súper dato, no para todo el carrusel
    # ("parece que está tuerta"). Como mucho una lámina guiñando por carrusel.
    GUINAN = {'chef_senalando'}   # poses que guiñan aunque el nombre no lo diga
    guinos = [i for i, s in enumerate(slides, 1)
              if 'guino' in str(s.get('pose', '')) or s.get('pose') in GUINAN]
    if len(guinos) > 1 and post.get('id', '') >= '2026-12-21':   # los ya hechos quedan como están
        sys.exit(f'Demasiados guiños ({len(guinos)}, láminas {guinos}): dejá uno solo, '
                 'para el súper dato; en las demás usá poses con los dos ojos abiertos.')
    for i, s in enumerate(slides, 1):
        bg = None if s['type'] in ('cover', 'hook', 'feature', 'ticket', 'chat') else s.get('bg', post.get('inner_bg'))
        CTX.update(measure=False, bg=None, panel=None, grade=post.get('grade'))
        if bg and s['type'] == 'job':
            CTX['bg'] = bg      # el aviso arma su propio banner
        elif bg:   # primera pasada: hasta dónde llega el texto
            CTX['measure'] = True
            a = np.array(RENDER[s['type']](s, i, n).convert('RGB')).astype(int)
            rows = np.where((np.abs(a - np.array(CREAM)).sum(axis=2) > 30).any(axis=1))[0]
            CTX.update(measure=False, bg=bg, panel=int(rows.max()) + 44 if len(rows) else 300)
        im = RENDER[s['type']](s, i, n).convert('RGB')
        im.save(os.path.join(out_dir, f'{i:02d}.png')); ims.append(im)
    th = [im.resize((360, 450), Image.LANCZOS) for im in ims]
    cols = 3; sheet = Image.new('RGB', (cols * 370 + 10, ((n + cols - 1) // cols) * 460 + 10), 'white')
    for k, t in enumerate(th): sheet.paste(t, (10 + (k % cols) * 370, 10 + (k // cols) * 460))
    sheet.save(os.path.join(out_dir, 'sheet.jpg'), quality=88)
    print(f'{n} láminas en {out_dir}')

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
