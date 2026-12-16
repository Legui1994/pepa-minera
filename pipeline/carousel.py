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
        rgb = np.array(Image.open(P(f'assets/poses/{name}.png')).convert('RGB'))
        a = cutout_alpha(rgb)
        im = Image.fromarray(np.dstack([rgb, a]), 'RGBA')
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

def header(d, i, n):
    hazard(d, 0)
    f = font('black', 30)
    d.ellipse([M, 52, M + 26, 78], fill=GOLD, outline=INK, width=4)
    d.text((M + 40, 48), 'PEPA MINERA', font=f, fill=INK)
    progress(d, i, n, W - M, 56)

def progress(d, i, n, right, y):
    """Avance del carrusel: un segmento por lámina; las vistas en dorado, la actual más larga."""
    sw, cw, gap, h = 18, 46, 8, 16
    x = right - (n - 1) * sw - cw - (n - 1) * gap
    for k in range(1, n + 1):
        w = cw if k == i else sw
        fill = COPPER if k == i else GOLD if k < i else (236, 220, 188)
        d.rounded_rectangle([x, y, x + w, y + h], h // 2, fill=fill, outline=INK if k <= i else MUTED, width=3)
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

def footer(d, text, maxw=560):
    if CTX['measure']: return
    f = font('semi', 24); lines = wrap(d, text, f, maxw)
    if CTX['bg']:   # sobre el fondo, la fuente va en una etiqueta crema para que se lea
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

def place_pepa(im, s, height=530, right=W - 30):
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
    for b in s['bullets']:
        lines = wrap(d, b['text'], fb, W - 2 * M - 120)
        hh = len(lines) * lh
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
        'vinedo_sanjuan': 0.55, 'bodega_tanques': 0.6}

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
    y += 16; x = M; fc = font('bold', 30)
    for c in [c for c in (s.get('lugar'), s.get('jornada')) if c]:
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

RENDER = {'job': slide_job, 'timeline': slide_timeline, 'points': slide_points, 'cover': slide_cover, 'stat': slide_stat, 'compare': slide_compare, 'meter': slide_meter, 'cta': slide_cta,
          'bars': slide_bars, 'versus': slide_versus, 'calendar': slide_calendar}

def main(post_path, out_dir):
    post = json.load(open(post_path)); os.makedirs(out_dir, exist_ok=True)
    slides = post['slides']; n = len(slides); ims = []
    for i, s in enumerate(slides, 1):
        bg = None if s['type'] == 'cover' else s.get('bg', post.get('inner_bg'))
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
