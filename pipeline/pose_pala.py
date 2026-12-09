"""Arma assets/poses/pala.png: Pepa saludando con una pala en la mano.

Se dibuja la pala (estilo retro, contorno tinta) detrás de la pose 'saludo',
de modo que el guante la tapa y parece agarrarla. Uso:
    python3 pipeline/pose_pala.py
"""
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import carousel as c

ROOT = Path(__file__).resolve().parent.parent
SS = 4                                # supersampling del dibujo
LINE = (45, 28, 20)


def shovel_layer(size, tip, ang_deg, k, z=1.5):
    """Capa RGBA con la pala. tip = punta de la hoja; ang = ángulo del mango
    (grados desde la horizontal, hacia arriba); k = escala respecto de 700 px."""
    w, h = size
    im = Image.new('RGBA', (w * SS, h * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    a = math.radians(ang_deg)
    du = (math.cos(a), -math.sin(a))          # a lo largo del mango
    dv = (math.sin(a), math.cos(a))           # perpendicular

    def P(v, u):
        v, u = v * z, u * z
        return ((tip[0] + (u * du[0] + v * dv[0]) * k) * SS,
                (tip[1] + (u * du[1] + v * dv[1]) * k) * SS)

    lw = round(7 * k * SS)

    # mango de madera (queda detrás del cuerpo pasado el guante)
    shaft = [P(-10, 150), P(10, 150), P(10, 440), P(-10, 440)]
    d.polygon(shaft, fill=(176, 112, 60), outline=LINE, width=lw)
    d.polygon([P(-4, 160), P(3, 160), P(3, 430), P(-4, 430)], fill=(218, 156, 92))
    for u0 in (190, 245, 300):
        d.line([P(6, u0), P(6, u0 + 30)], fill=(130, 78, 40), width=round(2.5 * k * SS))

    # cubo (unión metálica)
    d.polygon([P(-19, 112), P(19, 112), P(12, 172), P(-12, 172)],
              fill=(118, 126, 132), outline=LINE, width=lw)
    cx, cy = P(0, 150); r = 5 * k * z * SS
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=LINE)          # remache

    # hoja de punta redonda
    edge = []
    for t in np.linspace(-1, 1, 41):
        edge.append(P(54 * t, 78 * abs(t) ** 1.6))
    blade = edge + [P(52, 122), P(-52, 122)]
    d.polygon(blade, fill=(150, 160, 166), outline=LINE, width=lw)
    # brillo y sombra
    d.polygon([P(-30, 40), P(-14, 22), P(-12, 110), P(-30, 110)], fill=(210, 218, 220))
    d.polygon([P(22, 60), P(40, 74), P(42, 112), P(22, 112)], fill=(118, 128, 134))
    # pisador (borde superior doblado)
    d.polygon([P(-56, 112), P(56, 112), P(56, 126), P(-56, 126)],
              fill=(128, 138, 144), outline=LINE, width=lw)
    # tierra en la punta
    d.polygon([P(-16, 6), P(16, 6), P(24, 22), P(4, 30), P(-22, 20)], fill=(120, 78, 48))

    return im.resize((w, h), Image.LANCZOS)


def main():
    c.pepa('saludo', 700)                       # carga el recorte a resolución nativa
    base = c._poses['saludo']
    k = base.height / 700
    margin_l, margin = round(360 * k), round(40 * k)
    W = base.width + margin_l + margin
    H = base.height + 2 * margin
    ox, oy = margin_l, margin
    # el puño izquierdo está en (62, 470) sobre 700 px; la punta queda en el piso
    fist = (ox + 62 * k, oy + 470 * k)
    ang = 48
    u_f = 300
    tip = (fist[0] - u_f * k * math.cos(math.radians(ang)),
           fist[1] + u_f * k * math.sin(math.radians(ang)))
    shovel = shovel_layer((W, H), tip, ang, k)
    canvas = Image.new('RGBA', (W, H), (255, 255, 255, 255))
    canvas.alpha_composite(shovel)
    canvas.alpha_composite(base, (ox, oy))
    out = ROOT / 'assets/poses/pala.png'
    canvas.convert('RGB').save(out)
    print(out, canvas.size)


if __name__ == '__main__':
    main()
