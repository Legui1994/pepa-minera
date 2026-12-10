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


ESCENAS = {'salud_107': salud_107, 'oficina_contable': oficina_contable, 'mantenimiento': mantenimiento,
           'deposito': deposito, 'diseno': diseno,
           'taller': taller, 'cocina': cocina, 'telecom': telecom, 'laboratorio': laboratorio,
           'crecida': crecida}

if __name__ == '__main__':
    for name in sys.argv[1:] or ESCENAS:
        out = ROOT / f'assets/backgrounds/{name}.png'
        ESCENAS[name]().save(out)
        print(out)
