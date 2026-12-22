"""Lámina con la familia de Pepa (nombres, rol y rasgo). Uso: python3 pipeline/ficha_familia.py salida.jpg"""
import json, sys
from PIL import Image, ImageDraw, ImageFilter
import short2d as S
A = S.P('assets/anim/'); M = json.load(open(A + 'assets.json')); W, H = 1080, 1350
b = Image.open(S.P('assets/backgrounds/mina_sanjuan.png')).convert('RGB'); z = max(W / b.width, H / b.height); b = b.resize((round(b.width * z), round(b.height * z))); b = b.crop(((b.width - W) // 2, b.height - H, (b.width - W) // 2 + W, b.height)).filter(ImageFilter.GaussianBlur(3)).convert('RGBA')
def pers(k, q, sc):
    im = Image.open(f'{A}{k}_open.png').convert('RGBA'); im.alpha_composite(Image.open(f'{A}{k}_m{q}.png').convert('RGBA'), tuple(M[k]['visemes'][q])); return im.resize((round(im.width * sc), round(im.height * sc)), Image.LANCZOS)
S.put(b, S.outlined(('LA FAMILIA', 'DE PEPA MINERA'), 92, (1,)), W / 2, 150)
for k, q, sc, x, n, r, c in [('tito_senalando', 'D', .98, 195, 'TITO', 'El hermano mayor', S.COPPER), ('saludo', 'D', .90, 552, 'PEPA', 'La periodista', S.TEAL), ('pepita_saludo', 'D', .66, 895, 'PEPITA', 'La más chiquita', (214, 44, 88))]:
    im = pers(k, q, sc); y = 1010
    sh = Image.new('RGBA', (W, H)); ImageDraw.Draw(sh).ellipse([x - 130 * sc, y - 24, x + 130 * sc, y + 18], fill=(20, 10, 8, 130)); b.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    b.alpha_composite(im, (max(0, round(x - im.width / 2)), y - im.height))
    t = S.box(330, 170, S.CREAM, 34); d = ImageDraw.Draw(t); d.text((165, 24), n, font=S.F(62), fill=c, anchor='ma'); d.text((165, 104), r, font=S.F(33, 'Bold'), fill=S.INK, anchor='ma'); S.put(b, S.shadowed(t), x if 180 < x < 900 else (188 if x < 200 else 892), 1140)
b.convert('RGB').save(sys.argv[1], quality=93)
