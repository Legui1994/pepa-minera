"""Miniatura 1280x720 de "Ideas de negocios en San Juan": python3 pipeline/miniatura_yt.py fondo NUMERO "LINEA 1" "LINEA 2" "ETIQUETA" salida.jpg"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dialogo_h as Dh, numpy as np
from PIL import Image, ImageDraw
D, PP, Z, E = Dh.D, Dh.PP, Dh.Z, Dh.E
def actor(q, t):
    return Image.fromarray((lambda a: np.dstack([np.where(a[..., 3:] > 0, a[..., :3] * 255. / np.maximum(a[..., 3:], 1), 0), a[..., 3]]).clip(0, 255).astype('uint8'))(D.actor(q, t)))
def hacer(ep, fondo, num, l1, l2, eti, o, tt, tp):
    Dh.carga(ep); b = Image.open(PP.R + f'assets/backgrounds/{fondo}.png').convert('RGBA').resize((1408, 792), Image.LANCZOS).crop((64, 20, 1344, 740))
    for q, t, e, x, y in (('tito', tt, .57, -75, 190), ('pepita', tp, .50, 850, 236)): a = actor(q, t); a = a.resize((int(a.width * e), int(a.height * e)), Image.LANCZOS); b.alpha_composite(a, (max(0, x), y), (max(0, -x), 0))
    for i, (l, s, c) in enumerate(((l1, 96, None), (l2, 132, 0))): Z.put(b, Z.outlined((l,), s, (0,) if c == 0 else ()), 640, 72 + i * 114, 1.)
    d = ImageDraw.Draw(b); w = Z.tw(eti, Z.F(46)) + 60; x = 640 - w / 2; d.rounded_rectangle([x, 632, x + w, 706], 24, fill=Z.RED, outline=Z.INK, width=7); d.text((640, 669), eti, font=Z.F(46), fill=Z.CREAM, anchor='mm')
    b.convert('RGB').save(o, quality=93)
if __name__ == '__main__': a = sys.argv; hacer(a[1], a[2], a[3], a[4], a[5], a[6], a[7], float(a[8]), float(a[9]))
