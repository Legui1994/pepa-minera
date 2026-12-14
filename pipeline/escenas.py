"""Fondos ilustrados armados en código, para cuando no hay imagen generada.

Combina íconos Fluent Emoji (assets/icons/fluent, licencia MIT) con contorno tinta,
y recortes de nuestros propios fondos (montañas de San Juan) en ventanas o de telón.
Guarda assets/backgrounds/<nombre>.png en 1600×1000. Uso:
    python3 pipeline/escenas.py [nombre ...]
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
SW, SH = 1600, 1000
INK = (38, 22, 16); CREAM = (250, 238, 210)


def icon(name, size, rot=0, outline=9):
    """Ícono como calco: contorno tinta + sombra suave."""
    im = Image.open(ROOT / f'assets/icons/fluent/{name}.png').convert('RGBA')
    im = im.crop(im.getbbox())
    k = size / max(im.size)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    pad = outline + 30
    can = Image.new('RGBA', (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    can.paste(im, (pad, pad), im)
    a = can.getchannel('A').point(lambda v: 255 if v > 90 else 0)
    ring = a.filter(ImageFilter.MaxFilter(2 * outline + 1)).filter(ImageFilter.GaussianBlur(1.2))
    out = Image.new('RGBA', can.size, (0, 0, 0, 0))
    out.paste(INK + (255,), (0, 0), ring)
    out.alpha_composite(can)
    if rot:
        out = out.rotate(rot, resample=Image.BICUBIC, expand=True)
    shadow = Image.new('RGBA', out.size, (0, 0, 0, 0))
    shadow.paste((0, 0, 0, 70), (0, 0), out.getchannel('A'))
    shadow = shadow.filter(ImageFilter.GaussianBlur(9))
    res = Image.new('RGBA', (out.width + 16, out.height + 20), (0, 0, 0, 0))
    res.alpha_composite(shadow, (12, 16))
    res.alpha_composite(out, (0, 0))
    return res


def put(base, name, size, cx, bottom, rot=0):
    """Apoya el ícono con su base en 'bottom' y centrado en cx."""
    ic = icon(name, size, rot)
    base.alpha_composite(ic, (round(cx - ic.width / 2), round(bottom - ic.height + 20)))


def grad(c1, c2, h=SH, w=SW):
    t = np.linspace(0, 1, h)[:, None, None]
    a = (np.array(c1)[None, None] * (1 - t) + np.array(c2)[None, None] * t)
    return Image.fromarray(np.repeat(a, w, axis=1).astype(np.uint8), 'RGB').convert('RGBA')


def paisaje(src, w, h, fy=0.3):
    """Recorte de uno de nuestros fondos para ventanas o telón."""
    im = Image.open(ROOT / f'assets/backgrounds/{src}.png').convert('RGB')
    k = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * k) + 1, round(im.height * k) + 1), Image.LANCZOS)
    y0 = round((im.height - h) * fy); x0 = (im.width - w) // 2
    return im.crop((x0, y0, x0 + w, y0 + h)).convert('RGBA')


def ventana(base, box, src='agua_cordillera', fy=0.25):
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(base)
    d.rounded_rectangle([x0 - 22, y0 - 22, x1 + 22, y1 + 22], 18, fill=(236, 222, 192), outline=INK, width=8)
    base.paste(paisaje(src, x1 - x0, y1 - y0, fy), (x0, y0))
    d.rectangle([x0, y0, x1, y1], outline=INK, width=7)
    xm = (x0 + x1) // 2
    d.line([xm, y0, xm, y1], fill=INK, width=12); d.line([xm, y0 + 4, xm, y1 - 4], fill=(236, 222, 192), width=5)
    d.rounded_rectangle([x0 - 40, y1 + 14, x1 + 40, y1 + 40], 8, fill=(222, 202, 166), outline=INK, width=6)


def escritorio(base, y, x0=60, x1=1280, color=(168, 108, 64)):
    d = ImageDraw.Draw(base)
    d.rounded_rectangle([x0, y, x1, y + 46], 10, fill=color, outline=INK, width=8)
    dark = tuple(int(c * 0.8) for c in color)
    d.rectangle([x0 + 40, y + 46, x1 - 40, SH + 20], fill=dark, outline=INK, width=8)
    for xx in range(x0 + 40, x1 - 40, 260):
        d.line([xx, y + 46, xx, SH], fill=INK, width=6)


def piso(base, y, color):
    d = ImageDraw.Draw(base)
    d.rectangle([0, y, SW, SH], fill=color)
    d.line([0, y, SW, y], fill=INK, width=8)
    dark = tuple(int(c * 0.9) for c in color)
    for k in range(1, 6):
        yy = y + int((SH - y) * (k / 6) ** 1.6)
        d.line([0, yy, SW, yy], fill=dark, width=3)


def granito(base, seed=1):
    """Grano y tono cálido para que combine con los fondos ilustrados."""
    rng = np.random.default_rng(seed)
    a = np.array(base.convert('RGB')).astype(np.int16)
    a += rng.integers(-9, 10, a.shape[:2])[..., None]
    a = np.clip(a * np.array([1.02, 1.0, 0.95]), 0, 255).astype(np.uint8)
    return Image.fromarray(a, 'RGB')


def salud_107():
    im = grad((150, 196, 222), (250, 232, 200))
    tel = paisaje('agua_cordillera', SW, 520, fy=0.18)
    im.alpha_composite(tel, (0, 150))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 640, SW, 720], fill=(214, 200, 170)); d.line([0, 640, SW, 640], fill=INK, width=7)
    d.rectangle([0, 720, SW, SH], fill=(88, 86, 90)); d.line([0, 720, SW, 720], fill=INK, width=8)
    for x in range(-40, SW, 220):
        d.rounded_rectangle([x, 850, x + 130, 870], 8, fill=(250, 214, 90))
    put(im, 'hospital', 430, 900, 665)
    put(im, 'red-heart', 150, 1120, 330, rot=-10)
    put(im, 'ambulance', 560, 430, 900)
    put(im, 'stethoscope', 170, 140, 330, rot=12)
    return granito(im, 1)


def oficina_contable():
    im = grad((196, 222, 210), (236, 226, 200))
    ventana(im, (560, 110, 1000, 440))
    put(im, 'bar-chart', 250, 230, 450, rot=-5)
    escritorio(im, 700)
    put(im, 'desktop-computer', 400, 660, 715)
    put(im, 'ledger', 190, 200, 715, rot=-6)
    put(im, 'file-folder', 170, 340, 715, rot=4)
    put(im, 'abacus', 210, 950, 715, rot=6)
    put(im, 'potted-plant', 220, 1180, 715)
    put(im, 'receipt', 150, 1000, 430, rot=8)
    return granito(im, 2)


def mantenimiento():
    im = grad((160, 204, 226), (250, 236, 206))
    tel = paisaje('agua_cordillera', SW, 540, fy=0.18)
    im.alpha_composite(tel, (0, 150))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 680, SW, SH], fill=(132, 170, 88)); d.line([0, 680, SW, 680], fill=INK, width=8)
    for x in range(0, SW, 46):
        d.line([x, 690, x + 14, 672], fill=(96, 136, 62), width=5)
    put(im, 'office-building', 520, 860, 700)
    # equipo de aire acondicionado con copo de nieve
    d.rounded_rectangle([1080, 330, 1300, 440], 16, fill=(238, 238, 232), outline=INK, width=8)
    for yy in (395, 412, 429):
        d.line([1100, yy, 1280, yy], fill=(150, 150, 150), width=5)
    put(im, 'snowflake', 110, 1190, 395)
    put(im, 'ladder', 470, 560, 900, rot=-12)
    put(im, 'broom', 380, 250, 900, rot=8)
    put(im, 'bucket', 210, 420, 930)
    put(im, 'sponge', 120, 430, 770)
    put(im, 'brick', 150, 1080, 930)
    put(im, 'brick', 150, 1080, 815)
    put(im, 'potted-plant', 230, 1290, 930)
    put(im, 'toolbox', 200, 760, 950)
    return granito(im, 3)


def deposito():
    im = grad((214, 204, 184), (196, 186, 166))
    d = ImageDraw.Draw(im)
    ORA = (222, 120, 52); BLU = (64, 112, 160)
    for x0, x1 in ((40, 620), (720, 1300)):
        for x in (x0, x1):
            d.rectangle([x, 60, x + 34, 860], fill=BLU, outline=INK, width=6)
        for y in (300, 560, 820):
            d.rectangle([x0, y, x1 + 34, y + 30], fill=ORA, outline=INK, width=6)
        for y in (300, 560, 820):
            for k, cx in enumerate(range(x0 + 120, x1 - 40, 170)):
                put(im, 'package', 160 if (k + y) % 3 else 140, cx, y + 6)
    piso(im, 860, (176, 170, 160))
    put(im, 'delivery-truck', 330, 1000, 990)
    put(im, 'package', 210, 250, 990)
    put(im, 'package', 170, 250, 810)
    put(im, 'clipboard', 170, 480, 990, rot=-8)
    put(im, 'label', 130, 600, 980, rot=15)
    return granito(im, 4)


def diseno():
    im = grad((250, 222, 196), (244, 232, 210))
    ventana(im, (720, 110, 1120, 420), src='mina_oro_sanjuan', fy=0.2)
    d = ImageDraw.Draw(im)
    cols = [(240, 90, 70), (255, 196, 40), (60, 170, 150), (70, 120, 200), (200, 90, 160)]
    for k, c in enumerate(cols):
        x = 110 + k * 92; y = 150 + (k % 2) * 30
        d.rounded_rectangle([x, y, x + 78, y + 200], 12, fill=CREAM, outline=INK, width=6)
        d.rounded_rectangle([x + 10, y + 10, x + 68, y + 130], 8, fill=c, outline=INK, width=4)
    escritorio(im, 700, color=(196, 144, 96))
    put(im, 'desktop-computer', 400, 640, 715)
    put(im, 'artist-palette', 230, 260, 715, rot=-8)
    # vaso con pinceles (el vaso va adelante)
    put(im, 'paintbrush', 220, 985, 690, rot=-14)
    put(im, 'pen', 190, 1045, 690, rot=10)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([950, 570, 1070, 712], 14, fill=(70, 160, 170), outline=INK, width=7)
    put(im, 'triangular-ruler', 170, 1190, 715, rot=-6)
    put(im, 'computer-mouse', 100, 880, 715)
    put(im, 'potted-plant', 200, 1380, 715)
    return granito(im, 5)


def taller():
    """Taller metalúrgico: soldadura, calidad, mantenimiento eléctrico."""
    im = grad((172, 184, 196), (224, 214, 194))
    ventana(im, (1000, 120, 1440, 400), src='mina_sanjuan', fy=0.3)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 30, SW, 74], fill=(118, 124, 132), outline=INK, width=7)   # viga del techo
    for x in range(40, SW, 120):
        d.ellipse([x - 7, 45, x + 7, 59], fill=(200, 200, 196), outline=INK, width=3)
    d.line([330, 74, 330, 150], fill=INK, width=6)
    put(im, 'light-bulb', 130, 330, 300, rot=180)
    put(im, 'gear', 270, 660, 440, rot=8)
    d.line([150, 150, 150, 200], fill=INK, width=6)
    put(im, 'safety-vest', 230, 150, 470)
    put(im, 'high-voltage', 140, 870, 300)
    escritorio(im, 700, x0=30, x1=1570, color=(118, 128, 140))
    put(im, 'rescue-workers-helmet', 200, 230, 715)
    put(im, 'wrench', 240, 480, 715, rot=-24)
    put(im, 'hammer', 230, 720, 715, rot=18)
    put(im, 'nut-and-bolt', 140, 900, 715)
    put(im, 'electric-plug', 160, 1060, 715, rot=-12)
    put(im, 'fire', 150, 1220, 715)
    put(im, 'toolbox', 220, 1420, 715)
    return granito(im, 6)


def cocina():
    """Cocina de campamento minero o de restaurante."""
    im = grad((238, 214, 178), (246, 232, 206))
    d = ImageDraw.Draw(im)
    for y in range(440, 700, 64):          # azulejos
        d.line([0, y, SW, y], fill=(214, 194, 160), width=4)
    for x in range(0, SW, 64):
        d.line([x, 440, x, 700], fill=(214, 194, 160), width=4)
    ventana(im, (560, 100, 1040, 400), src='mina_sanjuan', fy=0.3)
    put(im, 'fork-and-knife-with-plate', 180, 200, 400, rot=-8)
    put(im, 'cook', 430, 1330, 770)        # detrás de la mesada
    escritorio(im, 700, color=(156, 166, 172))
    put(im, 'pot-of-food', 270, 300, 715)
    put(im, 'cooking', 220, 570, 715, rot=-6)
    put(im, 'bread', 180, 790, 715)
    put(im, 'green-salad', 200, 1000, 715)
    put(im, 'steaming-bowl', 180, 1200, 715)
    return granito(im, 7)


def telecom():
    """Antena de comunicaciones en la cordillera, con camioneta."""
    im = grad((150, 196, 226), (250, 232, 200))
    im.alpha_composite(paisaje('mina_sanjuan', SW, 700, fy=0.22), (0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 690, SW, SH], fill=(198, 170, 128)); d.line([0, 690, SW, 690], fill=INK, width=8)
    # torre reticulada
    top, base, cx, half = 150, 700, 1160, 110
    l0, r0 = (cx - half, base), (cx + half, base)
    d.line([l0, (cx - 16, top)], fill=INK, width=14); d.line([r0, (cx + 16, top)], fill=INK, width=14)
    for k in range(9):
        t0, t1 = k / 9, (k + 1) / 9
        xa = cx - half + (half - 16) * t0; xb = cx + half - (half - 16) * t1
        ya = base - (base - top) * t0; yb = base - (base - top) * t1
        col = (210, 70, 50) if k % 2 else (245, 245, 240)
        d.line([(xa, ya), (xb, yb)], fill=INK, width=12); d.line([(xa, ya), (xb, yb)], fill=col, width=5)
        d.line([(2 * cx - xa, ya), (2 * cx - xb, yb)], fill=INK, width=12)
        d.line([(2 * cx - xa, ya), (2 * cx - xb, yb)], fill=col, width=5)
    put(im, 'satellite-antenna', 150, cx, top + 60)
    put(im, 'antenna-bars', 150, 1380, 300, rot=8)
    put(im, 'satellite-antenna', 330, 330, 780)
    put(im, 'pickup-truck', 420, 760, 910)
    put(im, 'radio', 170, 120, 950, rot=-6)
    put(im, 'mobile-phone', 150, 1450, 950, rot=10)
    return granito(im, 8)


def laboratorio():
    """Laboratorio de bodega: análisis de uvas y vinos."""
    im = grad((222, 232, 236), (242, 234, 218))
    ventana(im, (1000, 110, 1440, 400), src='agua_cordillera', fy=0.2)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([60, 360, 820, 386], 8, fill=(196, 160, 116), outline=INK, width=6)   # estante
    put(im, 'test-tube', 150, 150, 368, rot=-6)
    put(im, 'alembic', 190, 330, 368)
    put(im, 'petri-dish', 130, 520, 368)
    put(im, 'dna', 150, 690, 368, rot=8)
    escritorio(im, 700, color=(228, 228, 224))
    put(im, 'microscope', 320, 320, 715)
    put(im, 'grapes', 210, 640, 715, rot=-6)
    put(im, 'wine-glass', 240, 840, 715)
    put(im, 'test-tube', 190, 1030, 715, rot=12)
    put(im, 'clipboard', 180, 1230, 715, rot=-6)
    return granito(im, 9)


def crecida():
    """Río cordillerano crecido que corta un camino de ripio, con ganado y casa en la orilla."""
    im = grad((150, 196, 226), (250, 232, 200))
    im.alpha_composite(paisaje('mina_sanjuan', SW, 640, fy=0.22), (0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 600, SW, SH], fill=(222, 204, 160)); d.line([0, 600, SW, 600], fill=INK, width=8)
    # río: banda ondulada de agua turbia (marrón chocolate) que cruza todo el ancho
    xs = np.arange(0, SW + 41, 40)
    top = [(x, 655 + 22 * np.sin(x / 140) + 10 * np.sin(x / 47)) for x in xs]
    bot = [(x, 865 + 20 * np.sin(x / 120 + 1.3) + 8 * np.sin(x / 39)) for x in xs[::-1]]
    d.polygon(top + bot, fill=(118, 90, 64))
    d.line(top, fill=INK, width=8); d.line(bot, fill=INK, width=8)
    for k, yb in enumerate((700, 745, 790, 835)):      # espuma y corriente
        pts = [(x, yb + 12 * np.sin(x / 70 + k)) for x in range(0, SW + 1, 20)]
        for a in range(0, len(pts) - 6, 11):
            d.line(pts[a + k % 3:a + k % 3 + 5], fill=(238, 226, 204), width=7)
    # camino de ripio que llega al río y queda cortado, con la barrera en la orilla de acá
    d.polygon([(540, SH), (1000, SH), (880, 868), (650, 868)], fill=(176, 168, 156), outline=INK, width=8)
    for yy in (905, 950):
        d.line([(765, yy), (765, yy + 26)], fill=(250, 238, 210), width=8)
    d.polygon([(705, 652), (815, 652), (790, 600), (728, 600)], fill=(176, 168, 156), outline=INK, width=6)
    put(im, 'construction', 210, 770, 990)
    put(im, 'police-car-light', 90, 620, 985)
    put(im, 'no-entry', 120, 500, 985, rot=-8)
    put(im, 'warning', 130, 1040, 990, rot=8)
    # lo que arrastra el agua
    put(im, 'rock', 110, 330, 815, rot=-10)
    put(im, 'wood', 150, 990, 835, rot=18)
    put(im, 'water-wave', 125, 470, 820, rot=-4)
    put(im, 'water-wave', 120, 1320, 835, rot=6)
    # orilla de enfrente: casa y ganado
    put(im, 'house', 210, 200, 655)
    put(im, 'cow', 170, 1170, 650)
    put(im, 'goat', 120, 1350, 648, rot=-4)
    put(im, 'cloud-with-snow', 210, 1400, 250, rot=6)
    return granito(im, 10)


def nevar(im, seed=3, n=900, ymax=None):
    """Copos cayendo: puntos blancos de distintos tamaños, algunos apenas desenfocados."""
    rng = np.random.default_rng(seed); ymax = ymax or SH
    lay = Image.new('RGBA', (SW, SH), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for _ in range(n):
        x, y = rng.uniform(0, SW), rng.uniform(0, ymax); r = rng.choice([2, 3, 3, 4, 5, 7])
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, int(rng.uniform(150, 235))))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(0.8)))


def nevado(src, w, h, fy, umbral=0.42, seed=4):
    """Recorte de un fondo nuestro con nieve: lo claro y lo que mira para arriba queda blanco."""
    im = paisaje(src, w, h, fy).convert('RGB')
    a = np.array(im).astype(np.float32) / 255
    lum = a @ np.array([0.3, 0.55, 0.15])
    up = np.clip(lum - np.roll(lum, 6, axis=0), 0, 1)           # bordes que miran al cielo
    rng = np.random.default_rng(seed)
    ruido = np.array(Image.fromarray((rng.random((h // 16 + 1, w // 16 + 1)) * 255).astype(np.uint8))
                     .resize((w, h), Image.BICUBIC)).astype(np.float32) / 255
    m = np.clip((lum + 1.6 * up + 0.25 * ruido - umbral) / 0.18, 0, 1)
    m = np.array(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))).astype(np.float32) / 255
    nieve = np.stack([0.86 + 0.12 * lum, 0.9 + 0.09 * lum, 0.96 + 0.04 * lum], -1)   # blanco apenas celeste
    gris = a * 0.55 + np.array([0.42, 0.45, 0.5]) * 0.45                              # día nublado
    out = gris * (1 - m[..., None]) + nieve * m[..., None]
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8), 'RGB').convert('RGBA')


def veladero_nieve():
    """Mina de alta montaña tapada de nieve, con la camioneta parada esperando que mejore el tiempo."""
    im = nevado('mina_sanjuan', SW, SH, fy=0.42)
    sky = grad((150, 160, 176), (205, 212, 222), h=320)
    sky.putalpha(Image.fromarray(np.repeat(np.linspace(210, 0, 320)[:, None], SW, 1).astype(np.uint8)))
    im.alpha_composite(sky)
    put(im, 'cloud-with-snow', 230, 260, 300, rot=-6)
    put(im, 'cloud-with-snow', 180, 1380, 250, rot=8)
    put(im, 'pickup-truck', 360, 560, 960)
    put(im, 'warning', 140, 860, 975, rot=6)
    put(im, 'snowflake', 120, 1150, 560, rot=10)
    put(im, 'thermometer', 150, 140, 970, rot=-8)
    nevar(im)
    return granito(im, 11)


def ruta20_autopista():
    """Autopista en obra en el valle: dos calzadas con barrera de hormigón, un puente y máquinas."""
    im = grad((150, 196, 226), (250, 232, 200))
    im.alpha_composite(paisaje('agua_cordillera', SW, 520, fy=0.08), (0, 0))
    d = ImageDraw.Draw(im)
    hz = 500
    d.rectangle([0, hz, SW, SH], fill=(200, 190, 140)); d.line([0, hz, SW, hz], fill=INK, width=8)
    for k in range(9):                                           # hileras de viña a los costados
        yy = hz + 18 + int((SH - hz) * (k / 9) ** 1.7)
        d.line([0, yy, SW, yy], fill=(150, 160, 96), width=4 + k)
    vx = 800
    def carril(x0b, x1b, x0t, x1t, col):
        d.polygon([(x0b, SH), (x1b, SH), (x1t, hz), (x0t, hz)], fill=col, outline=INK)
    carril(120, 760, 770, 794, (96, 96, 100))                    # calzada de ida
    carril(840, 1480, 806, 830, (96, 96, 100))                   # calzada de vuelta
    d.polygon([(760, SH), (840, SH), (806, hz), (794, hz)], fill=(214, 208, 196), outline=INK)   # barrera de hormigón
    d.line([(760, SH), (794, hz)], fill=INK, width=6); d.line([(840, SH), (806, hz)], fill=INK, width=6)
    for side in (-1, 1):                                         # líneas de carril
        for k in range(10):
            t0 = (k / 10) ** 1.8; t1 = ((k + 0.5) / 10) ** 1.8
            for f in (0.5,):
                xb = vx + side * (40 + 320 * 2 * f); xt = vx + side * (12 + 6)
                y0 = SH - (SH - hz) * t0; y1 = SH - (SH - hz) * t1
                xa = xb + (xt - xb) * t0; xc = xb + (xt - xb) * t1
                d.line([(xa, y0), (xc, y1)], fill=(250, 238, 210), width=max(2, int(12 * (1 - t0))))
    # puente que cruza más adelante
    py = 600
    d.rectangle([0, py - 44, SW, py], fill=(222, 214, 198), outline=INK, width=7)
    d.line([0, py - 58, SW, py - 58], fill=INK, width=6)
    for x in range(40, SW, 120):
        d.line([x, py - 58, x, py - 44], fill=INK, width=5)
    for x in (430, 1170):
        d.rectangle([x - 26, py, x + 26, py + 70], fill=(200, 192, 178), outline=INK, width=6)
    put(im, 'construction', 220, 300, 985, rot=-4)
    put(im, 'construction', 150, 1320, 960, rot=5)
    put(im, 'building-construction', 260, 1420, 560)
    put(im, 'delivery-truck', 260, 560, 880)
    put(im, 'safety-vest', 120, 1520, 985, rot=8)
    put(im, 'warning', 120, 120, 980, rot=-8)
    return granito(im, 12)


def cobre_mercado():
    """Oficina de mercado: pantalla con el precio del cobre y una pila de cátodos."""
    im = grad((236, 222, 200), (246, 232, 206))
    ventana(im, (980, 100, 1460, 380), src='mina_oro_sanjuan', fy=0.35)
    escritorio(im, 700, x0=40, x1=1560)
    d = ImageDraw.Draw(im)
    # monitor con gráfico de línea (sube fuerte en el año y afloja al final)
    x0, y0, x1, y1 = 120, 300, 760, 660
    d.rounded_rectangle([x0 - 18, y0 - 18, x1 + 18, y1 + 18], 22, fill=(60, 52, 48), outline=INK, width=8)
    d.rectangle([x0, y0, x1, y1], fill=(30, 40, 52))
    for k in range(1, 4):
        yy = y0 + (y1 - y0) * k / 4; d.line([x0, yy, x1, yy], fill=(70, 84, 100), width=2)
    pts = [0.78, 0.74, 0.7, 0.6, 0.52, 0.44, 0.3, 0.12, 0.2, 0.34, 0.46, 0.4, 0.43]
    xy = [(x0 + 30 + (x1 - x0 - 60) * k / (len(pts) - 1), y0 + 30 + (y1 - y0 - 60) * v) for k, v in enumerate(pts)]
    d.line(xy, fill=(232, 140, 72), width=10, joint='curve')
    ex, ey = xy[-1]; d.ellipse([ex - 14, ey - 14, ex + 14, ey + 14], fill=(250, 200, 90), outline=INK, width=4)
    d.rectangle([410, y1 + 18, 470, 700], fill=(60, 52, 48), outline=INK, width=6)
    # pila de cátodos de cobre sobre un pallet
    bx, by = 860, 700
    d.rectangle([bx - 20, by - 40, bx + 420, by], fill=(176, 128, 76), outline=INK, width=6)
    for k in range(5):
        yy = by - 40 - (k + 1) * 34
        d.rectangle([bx, yy, bx + 400, yy + 34], fill=(196, 104, 58) if k % 2 else (214, 122, 70), outline=INK, width=5)
        d.line([bx + 12, yy + 9, bx + 388, yy + 9], fill=(240, 170, 120), width=3)
    put(im, 'bar-chart', 150, 1400, 470, rot=6)
    put(im, 'globe-showing-americas', 130, 860, 460, rot=-6)
    return granito(im, 13)


def pizarron(base, box, seed=5):
    """Pizarrón verde con marco de madera y dibujos de tiza: cerro con tajo en terrazas."""
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(base)
    d.rounded_rectangle([x0 - 26, y0 - 26, x1 + 26, y1 + 26], 14, fill=(150, 96, 56), outline=INK, width=8)
    d.rectangle([x0, y0, x1, y1], fill=(46, 84, 66), outline=INK, width=6)
    rng = np.random.default_rng(seed)
    a = np.array(base).astype(np.int16)          # textura de tiza borrada
    blot = rng.integers(0, 14, (y1 - y0, x1 - x0))
    a[y0:y1, x0:x1, :3] += blot[..., None]
    base.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA'))
    d = ImageDraw.Draw(base)
    chalk = (236, 236, 226)
    w, h = x1 - x0, y1 - y0
    X = lambda f: x0 + w * f; Y = lambda f: y0 + h * f
    # cerro con el tajo abierto en escalones (mitad derecha: la que queda a la vista)
    d.line([(X(0.36), Y(0.86)), (X(0.52), Y(0.40)), (X(0.58), Y(0.28)), (X(0.64), Y(0.34)),
            (X(0.80), Y(0.30)), (X(0.98), Y(0.86))], fill=chalk, width=6, joint='curve')
    xl, xr, yy = X(0.54), X(0.84), Y(0.36)
    for k in range(4):                                   # terrazas del tajo
        d.line([xl, yy, xr, yy], fill=chalk, width=4)
        d.line([xl, yy, xl + 14, yy + h * 0.08], fill=chalk, width=4)
        d.line([xr, yy, xr - 14, yy + h * 0.08], fill=chalk, width=4)
        xl += 14 + w * 0.012; xr -= 14 + w * 0.012; yy += h * 0.08
    d.line([X(0.32), Y(0.86), X(0.99), Y(0.86)], fill=chalk, width=4)
    # sol
    sx, sy, r = X(0.20), Y(0.22), h * 0.08
    d.ellipse([sx - r, sy - r, sx + r, sy + r], outline=(250, 224, 120), width=5)
    for ang in range(0, 360, 45):
        t = np.radians(ang)
        d.line([sx + np.cos(t) * r * 1.35, sy + np.sin(t) * r * 1.35,
                sx + np.cos(t) * r * 1.8, sy + np.sin(t) * r * 1.8], fill=(250, 224, 120), width=4)
    # bandeja con tizas
    d.rounded_rectangle([x0 - 10, y1 + 26, x1 + 10, y1 + 46], 6, fill=(170, 112, 66), outline=INK, width=6)
    for k, col in enumerate([(250, 250, 240), (250, 214, 90), (240, 150, 150)]):
        tx = x0 + 60 + k * 70
        d.rounded_rectangle([tx, y1 + 12, tx + 50, y1 + 28], 6, fill=col, outline=INK, width=3)


def aula_minera():
    """Aula de la facultad: pizarrón con el cerro, ventana a la mina y el escritorio con libros, birrete y casco."""
    im = grad((238, 222, 190), (246, 232, 204))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, SW, 70], fill=(210, 186, 146)); d.line([0, 70, SW, 70], fill=INK, width=6)
    pizarron(im, (220, 150, 930, 560))
    ventana(im, (1050, 150, 1440, 500), src='mina_oro_sanjuan', fy=0.35)
    put(im, 'compass', 120, 1130, 660, rot=-8)
    desk = 720; b = desk + 58          # 'put' deja aire bajo el ícono: lo bajo para apoyarlo
    escritorio(im, desk, x0=80, x1=1520, color=(176, 116, 70))
    put(im, 'hammer-and-pick', 200, 330, b, rot=-6)
    put(im, 'books', 250, 560, b)
    put(im, 'graduation-cap', 220, 565, b - 168, rot=-8)
    put(im, 'rescue-workers-helmet', 230, 800, b, rot=6)
    put(im, 'rock', 120, 975, b)
    put(im, 'gem-stone', 90, 1075, b, rot=10)
    put(im, 'open-book', 220, 1250, b, rot=-4)
    put(im, 'straight-ruler', 170, 1430, b, rot=18)
    return granito(im, 17)

def planta_minera():
    """Planta de proceso al pie del tajo: fábrica, engranaje y caja de herramientas, bajos y chicos
    para que entren enteros en la franja que deja ver el panel de texto."""
    im = paisaje('mina_oro_sanjuan', SW, SH, fy=0.55)
    d = ImageDraw.Draw(im)
    g = 885
    d.rectangle([0, g, SW, SH], fill=(214, 176, 128)); d.line([0, g, SW, g], fill=INK, width=8)
    for x in range(-60, SW, 260):                                  # huellas de camión en el ripio
        d.rounded_rectangle([x, g + 50, x + 150, g + 62], 6, fill=(190, 150, 104))
    b = g + 40
    put(im, 'rock', 110, 455, b)
    put(im, 'factory', 270, 625, b)
    put(im, 'gear', 140, 800, b, rot=12)
    put(im, 'toolbox', 120, 920, b)
    return granito(im, 21)

def cerros(d, y0, amp, col, seed, width=7):
    """Cordón de cerros pelados: perfil ondulado relleno hasta abajo."""
    xs = np.arange(0, SW + 41, 40)
    pts = [(x, y0 + amp * np.sin(x / 190 + seed) + amp * 0.45 * np.sin(x / 61 + 2 * seed)) for x in xs]
    d.polygon(pts + [(SW, SH), (0, SH)], fill=col)
    d.line(pts, fill=INK, width=width)


def antofagasta_empleo():
    """Antofagasta: el mar y la ciudad al pie de los cerros, el tajo en el desierto,
    y adelante lo de buscar trabajo (valija, compu, casco, lupa)."""
    im = grad((140, 192, 228), (250, 226, 190))
    d = ImageDraw.Draw(im)
    put(im, 'sun', 190, 1240, 250)
    cerros(d, 300, 55, (190, 126, 90), 0.4)
    cerros(d, 400, 34, (212, 152, 106), 2.1, width=6)
    # desierto: el pie de los cerros baja hasta el llano
    d.rectangle([0, 560, SW, SH], fill=(226, 186, 136)); d.line([0, 560, SW, 560], fill=INK, width=7)
    # mar a la izquierda: cuña con la costa en curva
    xs = np.arange(0, 821, 20)
    costa = [(x, 470 + 92 * (1 - x / 820) ** 0.55) for x in xs]
    d.polygon([(0, 470), (820, 470)] + costa[::-1], fill=(70, 140, 186))
    d.line([(0, 470), (820, 470)], fill=INK, width=6); d.line(costa, fill=INK, width=7)
    for k, yy in enumerate((488, 510, 532)):
        for x in range(20 + 40 * k, 780 - 120 * k, 110):
            d.arc([x, yy - 6, x + 46, yy + 10], 200, 340, fill=(220, 236, 244), width=4)
    # la ciudad sobre la costa
    for cx, sz in ((200, 130), (330, 170), (820, 180), (950, 130)):   # dos barrios; el mar queda a la vista en el medio
        put(im, 'office-building', sz, cx, 640)
    # el tajo: terrazas que bajan, cada vez más oscuras y corridas hacia abajo
    cx, cy = 1230, 740
    for k, (rw, rh) in enumerate(((340, 118), (282, 96), (226, 76), (170, 56), (114, 37), (60, 19))):
        t = k / 5
        col = tuple(int(c * (1 - 0.32 * t)) for c in (210, 166, 120))
        d.ellipse([cx - rw, cy - rh + 9 * k, cx + rw, cy + rh + 9 * k], fill=col, outline=INK, width=6)
    d.line([(cx + 300, cy - 50), (cx + 60, cy + 40)], fill=(236, 214, 176), width=14)   # rampa
    put(im, 'factory', 170, 1500, 620)
    put(im, 'pickup-truck', 130, 1430, 690)
    # adelante: buscar trabajo
    put(im, 'briefcase', 150, 470, 985, rot=-6)
    put(im, 'laptop', 190, 680, 990)
    put(im, 'rescue-workers-helmet', 140, 880, 985, rot=6)
    put(im, 'magnifying-glass-tilted-left', 130, 1080, 980, rot=-8)
    put(im, 'safety-vest', 120, 260, 985, rot=8)
    return granito(im, 31)


def cordillera_tratado():
    """La cordillera compartida: un camino sube al paso con el hito de frontera, y a cada lado una mina.
    Sin banderas enfrentadas: el tratado (pergamino) y el apretón de manos van en el medio."""
    im = grad((150, 196, 226), (250, 232, 200))
    im.alpha_composite(paisaje('agua_cordillera', SW, 620, fy=0.1), (0, 0))
    d = ImageDraw.Draw(im)
    g = 600
    d.rectangle([0, g, SW, SH], fill=(214, 190, 146)); d.line([0, g, SW, g], fill=INK, width=8)
    # camino de ripio en zigzag que sube al paso, a la izquierda (a la derecha va Pepa en la tapa)
    hx = 610
    path = [(520, SH), (420, 900), (720, 800), (500, 700), (hx, 612)]
    d.line(path, fill=INK, width=64, joint='curve')
    d.line(path, fill=(176, 168, 156), width=48, joint='curve')
    # hito de frontera en el paso
    d.polygon([(hx - 30, 615), (hx + 30, 615), (hx + 18, 470), (hx - 18, 470)], fill=(236, 230, 218), outline=INK, width=7)
    d.polygon([(hx - 22, 470), (hx + 22, 470), (hx, 436)], fill=(236, 230, 218), outline=INK, width=7)
    put(im, 'scroll', 120, 515, 610, rot=-8)        # abajo del título de la tapa, a los lados del hito
    put(im, 'handshake', 130, 1105, 560, rot=8)
    # una mina de cada lado
    put(im, 'hammer-and-pick', 120, 200, 700, rot=-8)
    put(im, 'factory', 170, 330, 690)
    put(im, 'factory', 170, 1290, 690)
    put(im, 'hammer-and-pick', 120, 1420, 700, rot=8)
    put(im, 'pickup-truck', 170, 870, 960)
    put(im, 'rock', 100, 300, 975, rot=-6)
    put(im, 'construction', 140, 1100, 985)
    put(im, 'snow-capped-mountain', 120, 160, 980)
    return granito(im, 32)


def crecida_noche():
    """El río crecido de noche: luna, cerros con nieve que se derrite, la regla que mide el agua."""
    im = nevado('mina_sanjuan', SW, 640, fy=0.3).convert('RGB')
    a = np.array(im).astype(np.float32) * np.array([0.42, 0.46, 0.66])            # todo en clave noche
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
    base = grad((22, 30, 64), (64, 70, 110))
    base.alpha_composite(im, (0, 0))
    im = base
    sky = grad((18, 24, 56), (40, 48, 90), h=300)
    sky.putalpha(Image.fromarray(np.repeat(np.linspace(235, 0, 300)[:, None], SW, 1).astype(np.uint8)))
    im.alpha_composite(sky)
    rng = np.random.default_rng(7); d = ImageDraw.Draw(im)
    for _ in range(140):                                                         # estrellas
        x, y = rng.uniform(0, SW), rng.uniform(0, 260); r = rng.choice([2, 2, 3, 4])
        d.ellipse([x - r, y - r, x + r, y + r], fill=(250, 244, 220))
    put(im, 'crescent-moon', 150, 1110, 250, rot=-10)
    d.rectangle([0, 600, SW, SH], fill=(110, 100, 86)); d.line([0, 600, SW, 600], fill=INK, width=8)
    # río ancho y turbio
    xs = np.arange(0, SW + 41, 40)
    top = [(x, 640 + 20 * np.sin(x / 140) + 9 * np.sin(x / 47)) for x in xs]
    bot = [(x, 900 + 18 * np.sin(x / 120 + 1.3) + 8 * np.sin(x / 39)) for x in xs[::-1]]
    d.polygon(top + bot, fill=(92, 72, 56))
    d.line(top, fill=INK, width=8); d.line(bot, fill=INK, width=8)
    for k, yb in enumerate((690, 740, 790, 840)):
        pts = [(x, yb + 12 * np.sin(x / 70 + k)) for x in range(0, SW + 1, 20)]
        for s in range(0, len(pts) - 6, 11):
            d.line(pts[s + k % 3:s + k % 3 + 5], fill=(196, 188, 170), width=6)
    # regla hidrométrica: franjas, con la marca roja tapada por el agua
    rx, ry0, ry1 = 560, 560, 880
    d.rectangle([rx - 26, ry0, rx + 26, ry1], fill=(244, 236, 214), outline=INK, width=6)
    for k, yy in enumerate(range(ry0 + 20, ry1, 40)):
        d.rectangle([rx - 20, yy, rx + (20 if k % 2 else 0), yy + 16], fill=(214, 60, 48) if yy > 720 else INK)
    put(im, 'warning', 130, 380, 985, rot=-6)
    put(im, 'flashlight', 140, 760, 990, rot=-12)
    put(im, 'alarm-clock', 120, 980, 985, rot=6)
    put(im, 'wood', 140, 1160, 860, rot=18)
    put(im, 'rock', 100, 300, 820, rot=-10)
    return granito(im, 33)


ESCENAS = {'salud_107': salud_107, 'oficina_contable': oficina_contable, 'mantenimiento': mantenimiento,
           'deposito': deposito, 'diseno': diseno,
           'taller': taller, 'cocina': cocina, 'telecom': telecom, 'laboratorio': laboratorio,
           'crecida': crecida, 'veladero_nieve': veladero_nieve, 'ruta20_autopista': ruta20_autopista,
           'cobre_mercado': cobre_mercado, 'aula_minera': aula_minera, 'planta_minera': planta_minera,
           'antofagasta_empleo': antofagasta_empleo, 'cordillera_tratado': cordillera_tratado,
           'crecida_noche': crecida_noche}

if __name__ == '__main__':
    for name in sys.argv[1:] or ESCENAS:
        out = ROOT / f'assets/backgrounds/{name}.png'
        ESCENAS[name]().save(out)
        print(out)
