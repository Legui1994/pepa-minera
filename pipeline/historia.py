"""Historia vertical 1080x1920. Uso: historia.py salida.jpg fondo pose altura "KICKER" "linea|*linea*" "texto|texto" "fuente" """
import os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import carousel as c
out, bg, pose, alto, kick, tit, txt, fue = sys.argv[1:9]; W, H = 1080, 1920
b = Image.open(c.P(f'assets/backgrounds/{bg}.png')).convert('RGB'); k = max(W / b.width, H / b.height); b = b.resize((round(b.width * k), round(b.height * k)), Image.LANCZOS); x = b.width - W if len(sys.argv) > 9 else (b.width - W) // 2; im = b.crop((x, 0, x + W, H)).convert('RGBA')
g = np.zeros((H, W, 4), np.uint8); g[..., :3] = c.INK; g[..., 3] = (np.clip(1 - np.arange(H) / 1150, 0, 1) ** 1.1 * 205).astype('uint8')[:, None]; im.alpha_composite(Image.fromarray(g, 'RGBA')); d = ImageDraw.Draw(im)
c.pill(d, 80, 270, kick, c.COPPER, 40); y = 370; f = c.font('black', 132)
for l in tit.split('|'):
    q = l.replace('*', ''); d.text((80, y), q, font=f, fill=c.GOLD if '*' in l else c.CREAM, stroke_width=9, stroke_fill=c.INK); y += 150
y += 36; f = c.font('bold', 46); L = txt.split('|'); d.rounded_rectangle([64, y, W - 64, y + 44 + 68 * len(L)], 30, fill=c.CREAM, outline=c.INK, width=7)
for i, l in enumerate(L): d.text((100, y + 26 + 68 * i), l, font=f, fill=c.INK)
p = c.pepa(pose, int(alto)); c.shadowed(im, p, (W - p.width - 70, H - p.height - 230), blur=18, alpha=110); f = c.font('semi', 26); w = d.textlength(fue, font=f); d.rounded_rectangle([64, H - 300, 64 + w + 40, H - 244], 14, fill=c.CREAM, outline=c.INK, width=4); d.text((84, H - 288), fue, font=f, fill=c.INK)
im.convert('RGB').save(out, quality=93)
