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


# --- Escenas pintadas, sin íconos: todo dibujado en el mismo trazo fino que los paisajes ---

LINEA = (70, 52, 40)


def follaje(base, poly, escala, seed, verde=(86, 120, 58)):
    """Rellena un polígono con hojitas de varios verdes, más chicas cuanto más lejos (escala 0..1)."""
    rng = np.random.default_rng(seed)
    m = Image.new('L', (SW, SH), 0); ImageDraw.Draw(m).polygon(poly, fill=255)
    lay = Image.new('RGBA', (SW, SH), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.polygon(poly, fill=tuple(int(c * 0.78) for c in verde) + (255,))
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    area = max(1, (x1 - x0) * (y1 - y0))
    for _ in range(int(min(5000, area / 90))):
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        t = (y - y0) / max(1, y1 - y0)                    # arriba más luz, abajo más sombra
        r = rng.uniform(3, 9) * (0.35 + escala)
        k = rng.uniform(0.75, 1.25) * (1.18 - 0.42 * t)
        col = tuple(int(np.clip(c * k, 0, 255)) for c in verde)
        d.ellipse([x - r, y - r * 0.8, x + r, y + r * 0.8], fill=col + (255,))
    base.paste(lay, (0, 0), Image.composite(lay, Image.new('RGBA', (SW, SH)), m).getchannel('A'))


def vinedo(im, vp, y_hor, filas, seed=1, alto=170, ancho=150, sep=300):
    """Hileras de viña que se van al punto de fuga vp, con postes y la sombra en el suelo."""
    d = ImageDraw.Draw(im)
    vx, vy = vp
    orden = sorted(filas, key=lambda j: -abs(j))           # de afuera hacia el centro: las de adelante tapan
    for j in orden:
        xb = vx + j * sep
        def punto(t, alt=0.0, lado=0.0):
            s = 1 - t
            x = xb + (vx - xb) * t + lado * ancho * s
            y = (SH + 40) + (vy - (SH + 40)) * t - alt * alto * s
            return (x, y)
        ts = np.linspace(0, 0.985, 40)
        sombra = [punto(t, 0, -0.9) for t in ts] + [punto(t, 0, 0.9) for t in ts[::-1]]
        d.polygon(sombra, fill=(150, 116, 80))
        lado = 0.5 if j < 0 else -0.5                      # se ve la cara que da al centro
        poly = [punto(t, 1.0, 0) for t in ts] + [punto(t, 0.0, lado) for t in ts[::-1]]
        follaje(im, [(round(x), round(y)) for x, y in poly], 1.0, seed * 100 + (j + 50) * 7)
        d = ImageDraw.Draw(im)
        for t in (0.0, 0.32, 0.55, 0.7, 0.8, 0.87, 0.92):  # postes, cada vez más juntos
            x, yb = punto(t, 0, 0); _, yt = punto(t, 1.15, 0)
            w = max(1, round(9 * (1 - t)))
            d.line([(x, yb), (x, yt)], fill=(96, 70, 48), width=w)
        d.line([punto(t, 1.08, 0) for t in ts], fill=(120, 110, 96), width=2)   # alambre


def valle(subir=150):
    """agua_cordillera corrido hacia arriba: cielo, cordillera y cerros verdes hasta y = 620 - subir."""
    src = paisaje('agua_cordillera', SW, SH, fy=0.0)
    im = Image.new('RGBA', (SW, SH)); im.paste(src, (0, -subir))
    return im


def hileras_lejos(im, y0, y1, seed=5, n=7):
    """Viña de costado, lejos: hileras horizontales cada vez más separadas hacia adelante."""
    for k in range(n):
        t0 = (k / n) ** 1.6; t1 = ((k + 0.55) / n) ** 1.6
        ya = y0 + (y1 - y0) * t0; yb = y0 + (y1 - y0) * t1
        xs = np.arange(0, SW + 21, 20)
        top = [(x, ya + 3 * np.sin(x / 37 + k)) for x in xs]
        follaje(im, [(round(x), round(y)) for x, y in top] + [(SW, round(yb)), (0, round(yb))], 0.2 + 0.6 * k / n, seed + k)


def alamos(im, y, x0=0, x1=SW, alto=120, paso=34, seed=11):
    """Cortina de álamos en el horizonte, como las que cortan el viento en las fincas de Cuyo."""
    rng = np.random.default_rng(seed)
    for x in range(x0, x1, paso):
        h = alto * rng.uniform(0.8, 1.15); w = h * 0.2
        cx = x + rng.uniform(-8, 8)
        pts = [(cx + w * np.sin(a) * (1 - abs(np.cos(a)) * 0.2), y - h / 2 - h / 2 * np.cos(a)) for a in np.linspace(0, 2 * np.pi, 24)]
        follaje(im, [(round(a), round(b)) for a, b in pts], 0.05, seed + x, verde=(70, 104, 54))


def suelo(im, y_hor, c_lejos=(206, 178, 132), c_cerca=(176, 134, 92)):
    g = grad(c_lejos, c_cerca, h=SH - y_hor)
    im.paste(g, (0, y_hor))


def tanque(d, x, y_base, w, h, sombra_der=True):
    """Tanque de acero inoxidable: cilindro con brillo vertical, cono arriba y anillos."""
    for k in range(w):
        t = k / w
        v = 150 + 85 * np.exp(-((t - 0.3) / 0.16) ** 2) - 60 * t ** 2   # brillo a la izquierda
        c = int(np.clip(v, 90, 245))
        d.line([(x + k, y_base - h), (x + k, y_base)], fill=(c, c + 4, c + 10))
    d.polygon([(x, y_base - h), (x + w, y_base - h), (x + w * 0.62, y_base - h - w * 0.32), (x + w * 0.38, y_base - h - w * 0.32)],
              fill=(196, 202, 210), outline=LINEA)
    d.rectangle([x, y_base - h, x + w, y_base], outline=LINEA, width=2)
    for f in (0.25, 0.6):
        yy = y_base - h * f; d.line([(x, yy), (x + w, yy)], fill=(120, 126, 134), width=2)
    d.ellipse([x + w * 0.42, y_base - h * 0.2, x + w * 0.58, y_base - h * 0.2 + w * 0.16], fill=(90, 96, 104), outline=LINEA)
    for k in range(3):                                      # patas
        xx = x + w * (0.12 + 0.38 * k); d.line([(xx, y_base), (xx, y_base + 14)], fill=LINEA, width=3)


def vinedo_sanjuan():
    """Viñedo en el valle, con la cordillera nevada atrás y una bodega chica a lo lejos."""
    y_hor = 470
    im = valle(150)
    suelo(im, y_hor)
    alamos(im, y_hor + 8, x1=1150)
    d = ImageDraw.Draw(im)
    # bodega a lo lejos: nave blanca con techo de tejas y tanques al costado
    bx, by = 1180, y_hor + 6
    d.rectangle([bx, by - 62, bx + 230, by], fill=(238, 228, 206), outline=LINEA, width=2)
    d.polygon([(bx - 10, by - 62), (bx + 240, by - 62), (bx + 210, by - 88), (bx + 20, by - 88)], fill=(176, 88, 60), outline=LINEA)
    for k in range(4):
        d.rectangle([bx + 24 + k * 52, by - 44, bx + 44 + k * 52, by - 22], fill=(92, 74, 60))
    for k in range(4):
        tanque(d, bx + 250 + k * 30, by, 24, 58)
    d.line([(0, y_hor), (SW, y_hor)], fill=(150, 130, 96), width=2)
    vinedo(im, (760, y_hor), y_hor, range(-5, 6), seed=3, alto=250, ancho=80, sep=340)
    out = im.filter(ImageFilter.GaussianBlur(0.5))
    return granito(out, 41)


def bodega_tanques():
    """Patio de una bodega: fila de tanques de acero, la nave, un pallet con cajas y la viña detrás."""
    y_hor = 470
    im = valle(150)
    suelo(im, y_hor, c_lejos=(204, 182, 140), c_cerca=(170, 132, 92))
    alamos(im, y_hor + 8)
    hileras_lejos(im, y_hor + 10, 780, seed=9)
    d = ImageDraw.Draw(im)
    # nave de la bodega a la derecha
    nx0, ny = 1020, 760
    d.rectangle([nx0, ny - 300, SW, ny], fill=(236, 226, 204), outline=LINEA, width=3)
    d.polygon([(nx0 - 20, ny - 300), (SW, ny - 300), (SW, ny - 360), (nx0 + 30, ny - 360)], fill=(170, 84, 58), outline=LINEA)
    for k in range(9):
        d.line([(nx0 + 30 + k * 66, ny - 360), (nx0 + 6 + k * 66, ny - 300)], fill=(140, 66, 46), width=3)
    d.rectangle([nx0 + 120, ny - 210, nx0 + 380, ny], fill=(96, 78, 62), outline=LINEA, width=3)     # portón
    for k in range(1, 6):
        yy = ny - 210 + k * 35; d.line([(nx0 + 120, yy), (nx0 + 380, yy)], fill=(78, 62, 50), width=2)
    for k in range(3):
        d.rectangle([nx0 + 430 + k * 50, ny - 240, nx0 + 462 + k * 50, ny - 196], fill=(120, 150, 170), outline=LINEA, width=2)
    # patio de cemento
    d.polygon([(0, ny), (SW, ny), (SW, SH), (0, SH)], fill=(188, 182, 170))
    for k in range(1, 5):
        yy = ny + int((SH - ny) * (k / 5) ** 1.4); d.line([(0, yy), (SW, yy)], fill=(172, 166, 154), width=2)
    for x in range(-200, SW + 200, 220):
        d.line([(800 + (x - 800) * 0.4, ny), (x, SH)], fill=(172, 166, 154), width=2)
    # fila de tanques
    for k, (x, w, h) in enumerate(((60, 150, 380), (240, 150, 400), (420, 150, 380), (600, 150, 400), (780, 150, 380))):
        tanque(d, x, ny + 10, w, h)
    d.line([(40, ny - 300), (940, ny - 300)], fill=(110, 116, 124), width=6)      # pasarela
    for x in range(40, 941, 60):
        d.line([(x, ny - 300), (x, ny - 330)], fill=(110, 116, 124), width=3)
    d.line([(40, ny - 330), (940, ny - 330)], fill=(110, 116, 124), width=4)
    # pallet con cajas de vino en el patio
    px, py = 500, 960
    d.rectangle([px, py - 22, px + 300, py], fill=(176, 132, 84), outline=LINEA, width=3)
    for r in range(3):
        for c in range(4 - (r == 2)):
            x0 = px + 8 + c * 72 + (r == 2) * 36; y0 = py - 22 - (r + 1) * 58
            d.rectangle([x0, y0, x0 + 68, y0 + 56], fill=(204, 160, 110), outline=LINEA, width=3)
            d.line([(x0 + 34, y0), (x0 + 34, y0 + 56)], fill=(176, 130, 84), width=4)
    out = im.filter(ImageFilter.GaussianBlur(0.5))
    return granito(out, 42)


def volcan(d, cx, base, w, h, col, nieve=0.0, seed=0, sombra=0.82):
    """Cono volcánico de laderas cóncavas, con la cara derecha en sombra y la cumbre nevada."""
    rng = np.random.default_rng(seed)
    ts = np.linspace(-1, 1, 61)
    prof = [(cx + t * w, base - h * min(1, (1 - abs(t)) ** 1.7 / 0.86) + rng.uniform(-2, 2)) for t in ts]
    d.polygon(prof + [(cx + w, base), (cx - w, base)], fill=col)
    osc = tuple(int(c * sombra) for c in col)
    der = [p for p in prof if p[0] >= cx - w * 0.04]
    d.polygon(der + [(cx + w, base), (cx + w * 0.1, base)], fill=osc)
    for q in rng.uniform(-0.8, 0.8, 9):                     # quebradas que bajan de la cumbre
        x0 = cx + q * w * 0.18; y0 = base - h * 0.8
        x1 = cx + q * w * 1.05; c = tuple(int(v * (0.9 if q < 0 else 0.74)) for v in col)
        d.line([(x0, y0), ((x0 + x1) / 2 + rng.uniform(-8, 8), (y0 + base) / 2), (x1, base)], fill=c, width=2)
    if nieve:
        lim = base - h * (1 - nieve)
        cap = [(x, y) for x, y in prof if y < lim]
        if len(cap) > 2:
            borde = [(x, lim + rng.uniform(-6, 10) + 14 * np.sin(x / 9)) for x, _ in cap[::-1]]
            d.polygon(cap + borde, fill=(240, 242, 248))
            mitad = [(x, y) for x, y in cap if x >= cx - w * 0.04]
            if len(mitad) > 2:
                d.polygon(mitad + [(x, y) for x, y in borde if x >= cx - w * 0.04], fill=(204, 210, 228))


def cordon_suave(d, y0, amp, col, seed, paso=24):
    """Serranía baja y suave, rellena hasta abajo."""
    rng = np.random.default_rng(seed)
    xs = np.arange(-paso, SW + paso + 1, paso)
    fase = rng.uniform(0, 6.3, 3)
    pts = [(x, y0 - amp * (0.55 * np.sin(x / 260 + fase[0]) + 0.3 * np.sin(x / 97 + fase[1]) + 0.15 * np.sin(x / 41 + fase[2]))) for x in xs]
    d.polygon(pts + [(SW, SH), (0, SH)], fill=col)


def matas(im, y0, y1, n, seed, evitar=None, col=(198, 170, 98)):
    """Paja brava: matas de pasto duro, más grandes cuanto más cerca."""
    rng = np.random.default_rng(seed); d = ImageDraw.Draw(im)
    pts = sorted(((rng.uniform(-40, SW + 40), y0 + (y1 - y0) * rng.uniform(0, 1) ** 1.8) for _ in range(n)), key=lambda p: p[1])
    for x, y in pts:
        if evitar and evitar(x, y): continue
        k = 0.15 + 0.85 * (y - y0) / (y1 - y0)
        r = 34 * k; hgt = 46 * k
        d.ellipse([x - r, y - 4 * k, x + r, y + 6 * k], fill=(120, 104, 84))       # sombra en el suelo
        for b in range(int(14 + 20 * k)):
            a = rng.uniform(-1.2, 1.2); L = hgt * rng.uniform(0.6, 1.1)
            tono = rng.uniform(0.78, 1.12)
            c = tuple(int(np.clip(v * tono, 0, 255)) for v in col)
            d.line([(x + a * r * 0.3, y), (x + a * r * 0.95, y - L)], fill=c, width=max(1, round(2.4 * k)))


def cielo_puna(im, seed, y_hor):
    """Nubes lenticulares (típicas del viento de altura) y bruma sobre el horizonte."""
    rng = np.random.default_rng(seed)
    lay = Image.new('RGBA', (SW, SH), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for _ in range(3):
        cx, cy, w = rng.uniform(150, 1450), rng.uniform(60, 200), rng.uniform(220, 420)
        for k in range(4):
            ww = w * (1 - 0.18 * k); hh = 16 + 5 * k
            d.ellipse([cx - ww, cy - hh - 9 * k, cx + ww, cy + hh - 9 * k], fill=(246, 246, 252, 120 + 25 * k))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(5)))
    bruma = np.zeros((SH, SW, 4), np.uint8); bruma[..., :3] = (222, 222, 236)
    yy = np.arange(SH)[:, None]
    bruma[..., 3] = np.clip(150 * np.exp(-((yy - y_hor) / 70.0) ** 2), 0, 255).astype(np.uint8)
    return bruma


def puna_ruta():
    """La Puna: una ruta de ripio vacía que se pierde entre volcanes, con paja brava a los costados."""
    y_hor = 560
    im = grad((96, 140, 196), (214, 214, 226))
    d = ImageDraw.Draw(im)
    for x, w, h, c, nv, sd in ((1180, 300, 190, (160, 158, 188), 0.0, 7), (230, 360, 230, (150, 150, 182), 0.3, 1),
                               (760, 460, 360, (138, 136, 170), 0.24, 2), (1420, 330, 280, (146, 144, 176), 0.3, 3)):
        volcan(d, x, y_hor + 10, w, h, c, nieve=nv, seed=sd)
    bruma = cielo_puna(im, 3, y_hor)
    im.alpha_composite(Image.fromarray(bruma, 'RGBA')); d = ImageDraw.Draw(im)
    cordon_suave(d, y_hor + 4, 26, (168, 150, 150), 5)
    cordon_suave(d, y_hor + 30, 18, (182, 160, 140), 6)
    # el llano: frío lejos, ocre cerca
    llano = grad((196, 182, 162), (176, 146, 110), h=SH - y_hor - 40)
    im.paste(llano, (0, y_hor + 40))
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(8)
    for _ in range(260):                                   # vetas de tierra y piedritas
        y = y_hor + 44 + (SH - y_hor) * rng.uniform(0, 1) ** 1.7; k = (y - y_hor) / (SH - y_hor)
        x = rng.uniform(0, SW); L = 40 + 140 * k
        d.line([(x, y), (x + L, y + rng.uniform(-2, 2))], fill=(164, 136, 104) if rng.uniform() < 0.6 else (206, 188, 160), width=max(1, round(3 * k)))
    # la ruta de ripio hacia el punto de fuga
    vx, vy = 830, y_hor + 42
    def borde(t, lado):
        return (vx + (lado * 330 + (800 - vx) * 0) * t + (800 - vx) * t * 0, vy + (SH + 20 - vy) * t)
    izq = [(vx - 4 + (470 - vx) * t ** 1.0, vy + (SH + 20 - vy) * t) for t in np.linspace(0, 1, 30)]
    der = [(vx + 4 + (1190 - vx) * t ** 1.0, vy + (SH + 20 - vy) * t) for t in np.linspace(0, 1, 30)]
    d.polygon(izq + der[::-1], fill=(214, 194, 160))
    for f, c in ((0.3, (196, 172, 136)), (0.7, (196, 172, 136))):   # huellas de ruedas
        hu = [(a[0] + (b[0] - a[0]) * f, a[1]) for a, b in zip(izq, der)]
        for j in range(len(hu) - 1):
            t = j / len(hu)
            d.line([hu[j], hu[j + 1]], fill=c, width=max(1, round(16 * t)))
    for j in range(0, 30, 1):                               # piedras sueltas sobre la ruta
        t = rng.uniform(0.1, 1); a = izq[int(t * 29)]; b = der[int(t * 29)]
        x = a[0] + (b[0] - a[0]) * rng.uniform(0.05, 0.95); y = a[1]; r = 2 + 6 * t
        d.ellipse([x - r, y - r * 0.6, x + r, y + r * 0.6], fill=(170, 150, 124))
    def en_ruta(x, y):
        t = (y - vy) / (SH + 20 - vy)
        return vx + (470 - vx) * t - 30 * t < x < vx + (1190 - vx) * t + 30 * t
    matas(im, y_hor + 46, SH + 30, 420, 9, evitar=en_ruta)
    out = im.filter(ImageFilter.GaussianBlur(0.6))
    return granito(out, 51)


def salar_jujuy():
    """Salar de la Puna jujeña: costra blanca, piletas turquesa y cerros rojizos con nieve."""
    y_hor = 500
    im = grad((60, 118, 190), (206, 222, 236))
    d = ImageDraw.Draw(im)
    for x, w, h, c, nv, sd in ((1000, 280, 160, (160, 136, 146), 0.0, 9), (180, 320, 210, (150, 128, 140), 0.22, 4),
                               (640, 420, 290, (140, 120, 136), 0.25, 5), (1360, 400, 240, (150, 126, 136), 0.2, 6)):
        volcan(d, x, y_hor + 6, w, h, c, nieve=nv, seed=sd)
    bruma = cielo_puna(im, 4, y_hor)
    im.alpha_composite(Image.fromarray(bruma, 'RGBA')); d = ImageDraw.Draw(im)
    cordon_suave(d, y_hor + 4, 30, (184, 122, 92), 7)
    cordon_suave(d, y_hor + 24, 16, (204, 146, 104), 8)
    # costra de sal
    sal = grad((236, 236, 234), (248, 246, 240), h=SH - y_hor - 30)
    im.paste(sal, (0, y_hor + 30))
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(12)
    vx, vy = 800, y_hor + 30
    # polígonos de la costra: filas que se abren hacia adelante, con bordes levantados
    filas = [vy + (SH + 40 - vy) * (k / 16) ** 1.9 for k in range(1, 17)]
    for k, y in enumerate(filas):
        t = (y - vy) / (SH - vy)
        pts = [(x, y + rng.uniform(-3, 3) * (0.3 + t) + 5 * t * np.sin(x / (30 + 90 * t) + k)) for x in range(0, SW + 21, 20)]
        d.line(pts, fill=(208, 206, 198), width=max(1, round(1 + 4 * t)))
        if k:
            y0 = filas[k - 1]; paso = 40 + 260 * t
            for x in np.arange(rng.uniform(0, paso), SW, paso):
                xb = vx + (x - vx) * 1.0; xt = vx + (x - vx) * ((y0 - vy) / max(1, y - vy))
                d.line([(xt + rng.uniform(-6, 6), y0), (xb + rng.uniform(-8, 8), y)], fill=(212, 210, 202), width=max(1, round(1 + 3 * t)))
    # piletas turquesa en perspectiva, separadas por bordos blancos
    tonos = [(64, 190, 196), (104, 208, 204), (40, 156, 178), (132, 214, 200), (52, 176, 190), (90, 200, 206)]
    yA, yB = y_hor + 60, y_hor + 150
    for j, x0 in enumerate(range(120, 1500, 230)):
        a = (vx + (x0 - vx) * 0.55, yA); b = (vx + (x0 + 205 - vx) * 0.55, yA)
        c = (vx + (x0 + 205 - vx) * 0.9, yB); e = (vx + (x0 - vx) * 0.9, yB)
        d.polygon([a, b, c, e], fill=tonos[j % len(tonos)], outline=(246, 246, 242))
        d.line([a, b], fill=(246, 246, 242), width=3); d.line([e, c], fill=(246, 246, 242), width=5)
        d.line([(a[0] + 8, a[1] + 10), (b[0] - 10, b[1] + 10)], fill=(200, 238, 236), width=2)   # brillo
    yC = y_hor + 168
    for j, x0 in enumerate(range(-80, 1700, 300)):
        a = (vx + (x0 - vx) * 0.95, yC); b = (vx + (x0 + 270 - vx) * 0.95, yC)
        c = (vx + (x0 + 270 - vx) * 1.45, yC + 120); e = (vx + (x0 - vx) * 1.45, yC + 120)
        d.polygon([a, b, c, e], fill=tonos[(j + 3) % len(tonos)])
        d.line([a, b], fill=(246, 246, 242), width=4); d.line([e, c], fill=(246, 246, 242), width=7)
        d.line([(a[0] + 12, a[1] + 16), (b[0] - 14, b[1] + 16)], fill=(200, 238, 236), width=3)
    out = im.filter(ImageFilter.GaussianBlur(0.6))
    return granito(out, 52)


# --- Escenas de ciudad y depósito (sin íconos), para avisos que no son de minería ---

def persp(vx, vy, yn):
    """Proyección de un punto: x0 lateral en el plano cercano, z profundidad (1 = adelante), alto h."""
    def f(x0, z, h=0.0):
        return (vx + (x0 - vx) / z, vy + (yn - vy) / z - h / z)
    return f


def arbol(im, x, y, alto, r, seed, verde=(80, 116, 56)):
    d = ImageDraw.Draw(im)
    d.line([(x, y), (x + r * 0.05, y - alto * 0.65)], fill=(92, 70, 52), width=max(2, round(r * 0.14)))
    pts = [(x + r * np.cos(a) * (1 + 0.12 * np.sin(5 * a + seed)), y - alto * 0.7 - r * 0.75 * np.sin(a) * (1 + 0.1 * np.cos(4 * a)))
           for a in np.linspace(0, 2 * np.pi, 40)]
    follaje(im, [(round(a), round(b)) for a, b in pts], min(1.0, r / 120), seed, verde=verde)


def calle_sanjuan():
    """Una avenida de San Juan: árboles, casas bajas, la cordillera al fondo y un auto que sale a recorrer clientes."""
    vx, vy, yn = 800, 540, SH + 80
    im = valle(90)
    d = ImageDraw.Draw(im)
    P = persp(vx, vy, yn)
    d.polygon([(0, vy), (SW, vy), (SW, SH), (0, SH)], fill=(210, 200, 182))                 # veredas
    d.polygon([P(360, 1), P(1240, 1), P(1240, 60), P(360, 60)], fill=(104, 104, 112))        # asfalto
    for a, b in ((P(360, 1), P(360, 60)), (P(1240, 1), P(1240, 60))):
        d.line([a, b], fill=(236, 232, 220), width=10)                                       # cordones
    z = 1.05
    while z < 40:                                                                             # línea discontinua
        d.polygon([P(792, z), P(808, z), P(808, z * 1.25), P(792, z * 1.25)], fill=(244, 214, 90)); z *= 1.6
    # casas bajas a los dos lados, con frentes de colores
    rng = np.random.default_rng(21)
    colores = [(236, 214, 176), (214, 160, 120), (232, 228, 214), (196, 182, 150), (226, 190, 150), (206, 214, 206)]
    for lado in (-1, 1):
        x0 = vx + lado * 900
        zs = [1.0]
        while zs[-1] < 30: zs.append(zs[-1] * rng.uniform(1.25, 1.45))
        for k in range(len(zs) - 1, 0, -1):
            za, zb = zs[k - 1], zs[k]; h = rng.choice([280, 300, 420])
            c = colores[k % len(colores)]
            quad = [P(x0, za), P(x0, zb), P(x0, zb, h), P(x0, za, h)]
            d.polygon(quad, fill=c, outline=LINEA)
            for wz in np.linspace(za, zb, 4)[1:-1]:                                          # ventanas
                a, b = P(x0, wz, 110), P(x0, wz * 1.06, 230)
                d.polygon([a, (b[0], a[1] - (P(x0, wz, 110)[1] - P(x0, wz * 1.06, 110)[1]) * 0), b, (a[0], b[1])], fill=(96, 120, 140), outline=LINEA)
            d.line([P(x0, za, h), P(x0, zb, h)], fill=LINEA, width=max(1, round(5 / za)))
    # árboles de vereda, de atrás para adelante
    for lado, x0 in ((-1, 250), (1, 1350)):
        for z in sorted([1.15 * 1.42 ** k for k in range(9)], reverse=True):
            bx, by = P(x0, z)
            arbol(im, bx, by, 520 / z, 170 / z, int(z * 100) + (lado > 0) * 7)
    # el auto, de atrás, en el carril derecho
    d = ImageDraw.Draw(im)
    z = 1.55; cx, cy = P(1010, z); w, h = 400 / z, 190 / z
    d.ellipse([cx - w * 0.62, cy - h * 0.12, cx + w * 0.62, cy + h * 0.16], fill=(70, 70, 76))
    d.rounded_rectangle([cx - w / 2, cy - h * 0.62, cx + w / 2, cy - h * 0.08], round(h * 0.12), fill=(178, 40, 36), outline=LINEA, width=3)
    d.polygon([(cx - w * 0.38, cy - h * 0.6), (cx + w * 0.38, cy - h * 0.6), (cx + w * 0.3, cy - h), (cx - w * 0.3, cy - h)], fill=(160, 34, 32), outline=LINEA)
    d.polygon([(cx - w * 0.33, cy - h * 0.64), (cx + w * 0.33, cy - h * 0.64), (cx + w * 0.27, cy - h * 0.94), (cx - w * 0.27, cy - h * 0.94)], fill=(120, 150, 170))
    for sx in (-1, 1):
        d.rounded_rectangle([cx + sx * w * 0.46 - w * 0.06, cy - h * 0.5, cx + sx * w * 0.46 + w * 0.06, cy - h * 0.38], 3, fill=(250, 120, 90), outline=LINEA)
        d.rounded_rectangle([cx + sx * w * 0.36 - w * 0.08, cy - h * 0.12, cx + sx * w * 0.36 + w * 0.08, cy + h * 0.08], 4, fill=(30, 30, 34))
    d.rectangle([cx - w * 0.12, cy - h * 0.36, cx + w * 0.12, cy - h * 0.24], fill=(240, 240, 236), outline=LINEA)
    out = im.filter(ImageFilter.GaussianBlur(0.5))
    return granito(out, 61)


def ladrillos(d, x, y, w, h, filas=6):
    d.rectangle([x, y, x + w, y + h], fill=(184, 92, 60), outline=LINEA, width=2)
    for k in range(1, filas):
        yy = y + h * k / filas; d.line([(x, yy), (x + w, yy)], fill=(214, 186, 160), width=2)
        off = (k % 2) * w / 8
        for xx in np.arange(x + off, x + w, w / 4):
            d.line([(xx, yy - h / filas), (xx, yy)], fill=(214, 186, 160), width=2)


def obra_ciudad():
    """Una obra en la ciudad: estructura de hormigón con ladrillos, andamio, grúa torre y materiales al pie."""
    y_hor = 600
    im = valle(70)
    suelo(im, y_hor, (206, 186, 150), (176, 146, 108))
    d = ImageDraw.Draw(im)
    # el edificio en construcción
    bx0, bx1, base, fl, pisos = 520, 1120, y_hor + 70, 82, 5
    for f in range(pisos):
        y1 = base - f * fl; y0 = y1 - fl
        if f < 2:
            ladrillos(d, bx0, y0 + 14, bx1 - bx0, fl - 14, filas=5)
            for wx in range(bx0 + 50, bx1 - 60, 140):
                d.rectangle([wx, y0 + 32, wx + 70, y1 - 14], fill=(74, 62, 56))
        else:
            d.rectangle([bx0, y0 + 14, bx1, y1], fill=(98, 86, 78))
        for cx in range(bx0, bx1 + 1, 120):
            d.rectangle([cx - 9, y0, cx + 9, y1], fill=(196, 194, 188), outline=LINEA)
        d.rectangle([bx0 - 16, y0, bx1 + 16, y0 + 16], fill=(210, 208, 202), outline=LINEA, width=2)
    for cx in range(bx0, bx1 + 1, 120):                                     # hierros que asoman arriba
        for dx in (-5, 5): d.line([(cx + dx, base - pisos * fl), (cx + dx, base - pisos * fl - 34)], fill=(110, 80, 60), width=3)
    # andamio adelante del edificio, a la izquierda
    for x in range(380, 560, 60):
        d.line([(x, base), (x, base - 4 * fl)], fill=(124, 128, 136), width=4)
    for k in range(5):
        yy = base - k * fl; d.line([(370, yy), (560, yy)], fill=(124, 128, 136), width=4)
        if k: d.rectangle([370, yy - 8, 560, yy], fill=(186, 140, 90), outline=LINEA)
        d.line([(380, yy), (440, yy - fl)], fill=(124, 128, 136), width=2)
    # grúa torre
    mx = 1290; top = 150
    for k in range(int((base - top) / 30)):
        y0 = base - k * 30
        d.line([(mx - 18, y0), (mx + 18, y0 - 30)], fill=(214, 170, 40), width=3)
        d.line([(mx + 18, y0), (mx - 18, y0 - 30)], fill=(214, 170, 40), width=3)
    d.line([(mx - 18, base), (mx - 18, top)], fill=(200, 150, 30), width=6); d.line([(mx + 18, base), (mx + 18, top)], fill=(200, 150, 30), width=6)
    d.line([(860, top), (1580, top)], fill=(200, 150, 30), width=8); d.line([(860, top + 22), (1290, top + 22)], fill=(200, 150, 30), width=4)
    for x in range(880, 1290, 40): d.line([(x, top + 22), (x + 20, top)], fill=(214, 170, 40), width=2)
    d.polygon([(mx - 26, top), (mx + 26, top), (mx, top - 70)], outline=(200, 150, 30), width=5)
    d.line([(mx, top - 70), (880, top)], fill=(90, 90, 96), width=2); d.line([(mx, top - 70), (1580, top)], fill=(90, 90, 96), width=2)
    d.rectangle([1480, top - 6, 1580, top + 44], fill=(150, 150, 156), outline=LINEA)                     # contrapeso
    d.line([(980, top), (980, 330)], fill=(60, 60, 66), width=2)
    ladrillos(d, 945, 330, 70, 44, filas=3)                                                              # carga en el gancho
    # materiales al pie
    d.polygon([(120, SH - 60), (260, 820), (330, 800), (480, SH - 60)], fill=(222, 196, 150), outline=LINEA)   # arena
    for x, y in ((620, 930), (760, 930), (690, 880)):
        d.rectangle([x - 8, y + 2, x + 128, y + 14], fill=(176, 132, 84), outline=LINEA)
        ladrillos(d, x, y - 60, 120, 62, filas=4)
    for x in (1060, 1130, 1200):                                                                         # bolsas de cemento
        for k in range(3):
            d.rounded_rectangle([x + k * 6, 900 - k * 34, x + 64 + k * 6, 934 - k * 34], 8, fill=(196, 196, 192), outline=LINEA)
    out = im.filter(ImageFilter.GaussianBlur(0.5))
    return granito(out, 62)


def deposito_racks():
    """Depósito de un corralón grande: pasillo con racks de materiales a los dos lados y el portón abierto al fondo."""
    vx, vy, yn = 800, 470, SH + 60
    P = persp(vx, vy, yn)
    im = grad((70, 72, 80), (150, 150, 154))
    d = ImageDraw.Draw(im)
    d.polygon([(0, vy), (SW, vy), (SW, SH), (0, SH)], fill=(176, 176, 172))                       # piso
    piso = grad((196, 196, 192), (150, 150, 146), h=SH - vy)
    im.paste(piso, (0, vy)); d = ImageDraw.Draw(im)
    zf = 7.0
    # paredes laterales de chapa y vigas del techo
    for x0, col in ((-500, (176, 172, 162)), (2100, (164, 160, 150))):
        d.polygon([P(x0, 1), P(x0, zf), P(x0, zf, 1300), P(x0, 1, 1300)], fill=col, outline=LINEA)
        for z in np.linspace(1, zf, 18):
            d.line([P(x0, z), P(x0, z, 1300)], fill=tuple(int(c * 0.9) for c in col), width=max(1, round(4 / z)))
    d.polygon([P(-500, 1, 1300), P(2100, 1, 1300), P(2100, zf, 1300), P(-500, zf, 1300)], fill=(92, 94, 102))
    for z in (1.3, 1.9, 2.8, 4.1, 6.0):
        d.line([P(-500, z, 1300), P(2100, z, 1300)], fill=(66, 68, 76), width=max(2, round(26 / z)))
    # pared del fondo con el portón y la cordillera
    a, b = P(-200, zf, 1300), P(1800, zf)
    d.rectangle([a[0], a[1], b[0], b[1]], fill=(214, 208, 194), outline=LINEA)
    ga, gb = P(560, zf, 900), P(1040, zf)
    im.paste(paisaje('agua_cordillera', int(gb[0] - ga[0]), int(gb[1] - ga[1]), fy=0.2), (int(ga[0]), int(ga[1])))
    d = ImageDraw.Draw(im)
    d.rectangle([ga[0], ga[1], gb[0], gb[1]], outline=LINEA, width=3)
    # líneas amarillas del pasillo
    for x0 in (520, 1080):
        d.polygon([P(x0 - 14, 1), P(x0 + 14, 1), P(x0 + 14, zf), P(x0 - 14, zf)], fill=(238, 196, 52))
    # lámparas del techo
    for z in (1.6, 2.4, 3.6, 5.2):
        x, y = P(800, z, 1500); r = 90 / z
        glow = Image.new('RGBA', (SW, SH), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse([x - r * 2.2, y - r, x + r * 2.2, y + r * 1.4], fill=(255, 246, 210, 90))
        im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(12)))
        d = ImageDraw.Draw(im); d.rectangle([x - r * 1.4, y - r * 0.15, x + r * 1.4, y + r * 0.15], fill=(250, 246, 226), outline=LINEA)
    # racks: parantes azules, largueros naranjas y mercadería
    rng = np.random.default_rng(31)
    niveles = [0, 330, 660, 990]
    for lado, xf, xb in ((-1, 470, 120), (1, 1130, 1480)):
        bahias = [1.0, 1.45, 2.05, 2.85, 3.9, 5.3, 7.0]
        for k in range(len(bahias) - 1, 0, -1):
            za, zb = bahias[k - 1], bahias[k]
            for lv in range(3):
                h0, h1 = niveles[lv] + 30, niveles[lv + 1] - 10
                kind = rng.integers(0, 3)
                for j in range(3):
                    z0 = za + (zb - za) * (0.06 + 0.31 * j); z1 = z0 + (zb - za) * 0.27
                    if kind == 0:   # cajas de cerámica
                        col = (196, 150, 104) if j % 2 else (182, 136, 92); hh = h0 + (h1 - h0) * rng.uniform(0.55, 0.9)
                    elif kind == 1:  # bolsas de cemento
                        col = (204, 204, 198); hh = h0 + (h1 - h0) * rng.uniform(0.4, 0.6)
                    else:            # baldes de pintura
                        col = (236, 236, 232) if j % 2 else (120, 160, 196); hh = h0 + (h1 - h0) * 0.45
                    q = [P(xf, z0, h0), P(xf, z1, h0), P(xf, z1, hh), P(xf, z0, hh)]
                    d.polygon(q, fill=col, outline=LINEA)
                    if kind == 0:
                        d.line([P(xf, (z0 + z1) / 2, h0), P(xf, (z0 + z1) / 2, hh)], fill=(150, 110, 74), width=max(1, round(3 / z0)))
            for h in niveles[1:]:
                d.polygon([P(xf, za, h - 14), P(xf, zb, h - 14), P(xf, zb, h + 14), P(xf, za, h + 14)], fill=(232, 120, 40), outline=LINEA)
        for z in bahias:
            d.line([P(xf, z), P(xf, z, niveles[-1] + 20)], fill=(44, 84, 156), width=max(2, round(22 / z)))
    out = im.filter(ImageFilter.GaussianBlur(0.5))
    return granito(out, 63)


def caja(d, x0, y0, x1, y1, dx, dy, frente, lado, techo, nervios=0):
    """Galpón en 2,5D: frente plano, lateral a la derecha que se aleja (dx, dy) y techo."""
    d.polygon([(x1, y0), (x1 + dx, y0 - dy), (x1 + dx, y1 - dy), (x1, y1)], fill=lado, outline=LINEA)
    d.polygon([(x0, y0), (x1, y0), (x1 + dx, y0 - dy), (x0 + dx, y0 - dy)], fill=techo, outline=LINEA)
    d.rectangle([x0, y0, x1, y1], fill=frente, outline=LINEA, width=2)
    for k in range(1, nervios):   # chapa acanalada
        x = x0 + (x1 - x0) * k / nervios
        d.line([(x, y0 + 2), (x, y1 - 1)], fill=tuple(int(c * 0.92) for c in frente), width=1)


def espesador(d, cx, cy, rx, ry, alto):
    """Espesador: tanque circular bajo y ancho, visto desde arriba en ángulo, con el puente rastrillo."""
    d.rectangle([cx - rx, cy, cx + rx, cy + alto], fill=(170, 172, 176))
    d.ellipse([cx - rx, cy + alto - ry, cx + rx, cy + alto + ry], fill=(150, 152, 158), outline=LINEA)
    d.rectangle([cx - rx + 1, cy, cx + rx - 1, cy + alto], fill=(176, 178, 182))
    for k in range(6):
        x = cx - rx + 2 * rx * (k + 0.5) / 6
        d.line([(x, cy + 3), (x, cy + alto - 2)], fill=(156, 158, 164), width=1)
    d.line([(cx - rx, cy), (cx - rx, cy + alto)], fill=LINEA, width=2); d.line([(cx + rx, cy), (cx + rx, cy + alto)], fill=LINEA, width=2)
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(196, 198, 200), outline=LINEA, width=2)
    d.ellipse([cx - rx * 0.9, cy - ry * 0.86, cx + rx * 0.9, cy + ry * 0.86], fill=(112, 132, 128))
    d.ellipse([cx - rx * 0.5, cy - ry * 0.46, cx + rx * 0.5, cy + ry * 0.46], fill=(124, 146, 140))
    d.line([(cx - rx * 0.9, cy), (cx + rx * 0.9, cy)], fill=(214, 120, 40), width=4)    # puente
    d.ellipse([cx - 8, cy - 5, cx + 8, cy + 5], fill=(214, 120, 40), outline=LINEA)


def correa(d, pts, ancho, paso=46, piso=None):
    """Correa transportadora cubierta sobre caballetes, siguiendo la polilínea pts."""
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        L = int(np.hypot(xb - xa, yb - ya))
        for t in np.arange(0, 1, paso / max(L, 1)):
            x, y = xa + (xb - xa) * t, ya + (yb - ya) * t
            base = piso(x) if piso else y + 80
            if base - y > 6:
                d.line([(x - ancho * 0.25, y), (x - ancho * 0.6, base)], fill=(96, 100, 108), width=max(1, round(ancho / 7)))
                d.line([(x + ancho * 0.25, y), (x + ancho * 0.6, base)], fill=(96, 100, 108), width=max(1, round(ancho / 7)))
        d.line([(xa, ya + ancho * 0.25), (xb, yb + ancho * 0.25)], fill=(120, 124, 132), width=max(2, round(ancho * 0.55)))
        d.line([(xa, ya - ancho * 0.1), (xb, yb - ancho * 0.1)], fill=(222, 224, 226), width=max(2, round(ancho * 0.5)))
        d.line([(xa, ya - ancho * 0.38), (xb, yb - ancho * 0.38)], fill=LINEA, width=1)


def domo(d, cx, base, rx, ry):
    """Acopio cubierto: domo geodésico gris claro."""
    d.pieslice([cx - rx, base - ry, cx + rx, base + ry], 180, 360, fill=(214, 216, 220), outline=LINEA, width=2)
    for k in range(1, 8):   # costillas
        a = np.pi * k / 8; x = cx - rx * np.cos(a)
        d.line([(x, base), (cx - rx * np.cos(a) * 0.15, base - ry * 0.99)], fill=(176, 180, 186), width=2)
    for f in (0.35, 0.68):
        d.arc([cx - rx * (1 - f * 0.25), base - ry * (1 - f * 0.4) , cx + rx * (1 - f * 0.25), base + ry * (1 - f * 0.4)], 180, 360,
              fill=(184, 188, 194), width=2)
    d.pieslice([cx, base - ry, cx + rx, base + ry], 270, 360, fill=(188, 192, 198), outline=LINEA, width=2)


def torre_alta(d, x, base, h):
    """Torre de alta tensión liviana."""
    d.line([(x - 14, base), (x - 3, base - h)], fill=(110, 110, 116), width=2); d.line([(x + 14, base), (x + 3, base - h)], fill=(110, 110, 116), width=2)
    for f in (0.3, 0.55, 0.8):
        w = 14 - 11 * f
        d.line([(x - w, base - h * f), (x + w, base - h * f)], fill=(110, 110, 116), width=1)
    d.line([(x - 22, base - h * 0.92), (x + 22, base - h * 0.92)], fill=(110, 110, 116), width=2)


def atacama_concentradora():
    """Desierto de Atacama: la planta concentradora con su domo de acopio, la correa larga y los espesadores."""
    y_hor = 520
    im = grad((60, 112, 186), (232, 214, 196)); d = ImageDraw.Draw(im)
    for x, w, h, c, nv, sd in ((1300, 280, 150, (176, 150, 160), 0.14, 3), (380, 240, 118, (182, 156, 162), 0.1, 6)):
        volcan(d, x, y_hor + 10, w, h, c, nieve=nv, seed=sd)
    bruma = np.zeros((SH, SW, 4), np.uint8); bruma[..., :3] = (236, 222, 206)
    yy = np.arange(SH)[:, None]
    bruma[..., 3] = np.clip(170 * np.exp(-((yy - y_hor) / 60.0) ** 2), 0, 255).astype(np.uint8)
    im.alpha_composite(Image.fromarray(bruma, 'RGBA')); d = ImageDraw.Draw(im)
    cordon_suave(d, y_hor + 8, 34, (192, 142, 104), 11)
    cordon_suave(d, y_hor + 34, 20, (204, 158, 114), 12)
    im.paste(grad((214, 172, 124), (188, 136, 92), h=SH - y_hor - 52), (0, y_hor + 52)); d = ImageDraw.Draw(im)
    rng = np.random.default_rng(21)
    for _ in range(300):                                    # vetas de la pampa
        y = y_hor + 56 + (SH - y_hor) * rng.uniform(0, 1) ** 1.6; k = (y - y_hor) / (SH - y_hor)
        x = rng.uniform(0, SW); L = 30 + 160 * k
        d.line([(x, y), (x + L, y + rng.uniform(-2, 2))], fill=(176, 128, 88) if rng.uniform() < 0.6 else (222, 186, 140), width=max(1, round(3 * k)))
    base = 664
    # tendido eléctrico al fondo
    for x in (90, 300, 1460, 1580): torre_alta(d, x, y_hor + 64, 70)
    d.line([(68, y_hor + 0), (1600, y_hor - 6)], fill=(120, 116, 118), width=1)
    # la correa larga que llega desde la mina (izquierda) hasta el domo
    piso = lambda x: base - 6 + (x < 420) * 0
    correa(d, [(-40, 560), (300, 586), (520, 548)], 16, piso=lambda x: 600 + 40 * (x / 520))
    domo(d, 560, base, 175, 150)
    # correa corta del domo a la molienda
    correa(d, [(640, 560), (790, 470)], 14, piso=lambda x: base)
    # edificio de molienda (alto) y flotación (largo)
    caja(d, 760, 430, 980, base, 70, 44, (226, 228, 232), (178, 184, 194), (150, 156, 168), nervios=12)
    caja(d, 930, 520, 1230, base, 60, 36, (206, 210, 216), (166, 172, 182), (140, 146, 158), nervios=14)
    for x in (790, 850, 910):                               # ventanas altas
        d.rectangle([x, 470, x + 34, 486], fill=(120, 150, 176), outline=LINEA)
    d.rectangle([1020, 600, 1090, base], fill=(96, 100, 110), outline=LINEA)        # portón
    d.rectangle([780, 395, 800, 432], fill=(196, 92, 46), outline=LINEA)           # chimenea / ducto
    tanque(d, 1250, base - 4, 40, 70); tanque(d, 1300, base - 4, 40, 70)
    # espesadores adelante a la derecha
    espesador(d, 1190, 712, 120, 30, 22)
    espesador(d, 1430, 742, 140, 34, 24)
    # camino de servicio y una camioneta blanca
    d.polygon([(0, 860), (700, 724), (760, 724), (180, 1000), (0, 1000)], fill=(222, 190, 148))
    for f in (0.35, 0.7):
        d.line([(0 + 180 * f, 860 + 140 * f), (700 + 60 * f, 724)], fill=(200, 164, 122), width=3)
    cx, cy = 420, 812
    d.rounded_rectangle([cx - 46, cy - 26, cx + 46, cy], 6, fill=(246, 246, 244), outline=LINEA, width=2)
    d.polygon([(cx - 40, cy - 26), (cx - 26, cy - 46), (cx + 4, cy - 46), (cx + 10, cy - 26)], fill=(246, 246, 244), outline=LINEA)
    d.polygon([(cx - 30, cy - 28), (cx - 22, cy - 42), (cx - 2, cy - 42), (cx + 2, cy - 28)], fill=(120, 150, 176))
    for wx in (cx - 28, cx + 28):
        d.ellipse([wx - 11, cy - 10, wx + 11, cy + 12], fill=(54, 50, 50), outline=LINEA)
    d.line([(cx - 40, cy - 20), (cx + 46, cy - 20)], fill=(214, 120, 40), width=3)
    # piedras del desierto
    for _ in range(70):
        y = 760 + 240 * rng.uniform(0, 1) ** 1.3; k = (y - 700) / 300; x = rng.uniform(0, SW)
        if 1050 < x < 1600 and y < 800: continue
        r = 3 + 12 * k
        d.ellipse([x - r, y - r * 0.55, x + r, y + r * 0.5], fill=(150, 108, 76))
        d.ellipse([x - r * 0.8, y - r * 0.6, x + r * 0.5, y + r * 0.2], fill=(178, 132, 94))
    out = im.filter(ImageFilter.GaussianBlur(0.6))
    return granito(out, 77)


ESCENAS = {'salud_107': salud_107, 'oficina_contable': oficina_contable, 'mantenimiento': mantenimiento,
           'deposito': deposito, 'diseno': diseno,
           'taller': taller, 'cocina': cocina, 'telecom': telecom, 'laboratorio': laboratorio,
           'crecida': crecida, 'veladero_nieve': veladero_nieve, 'ruta20_autopista': ruta20_autopista,
           'cobre_mercado': cobre_mercado, 'aula_minera': aula_minera, 'planta_minera': planta_minera,
           'antofagasta_empleo': antofagasta_empleo, 'cordillera_tratado': cordillera_tratado,
           'crecida_noche': crecida_noche, 'vinedo_sanjuan': vinedo_sanjuan, 'bodega_tanques': bodega_tanques,
           'puna_ruta': puna_ruta, 'salar_jujuy': salar_jujuy, 'calle_sanjuan': calle_sanjuan,
           'obra_ciudad': obra_ciudad, 'deposito_racks': deposito_racks,
           'atacama_concentradora': atacama_concentradora}

if __name__ == '__main__':
    for name in sys.argv[1:] or ESCENAS:
        out = ROOT / f'assets/backgrounds/{name}.png'
        ESCENAS[name]().save(out)
        print(out)
