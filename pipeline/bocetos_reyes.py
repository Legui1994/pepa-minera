"""Guion en dibujos de «Queridos Reyes: este año no quiero juguetes».  python3 pipeline/bocetos_reyes.py CARPETA_POSES SALIDA"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import casa_pepita as CP, carousel as K
from casa_pepita import F, S, pol, rr, el, ln, INK, CR, RO, TE, AM, AZ, luz
D, O = sys.argv[1], sys.argv[2]; os.makedirs(O, exist_ok=True); W, H = 1080, 1920; f = lambda k, n='Black': ImageFont.truetype(K.FONTDIR + f'Inter-{n}.otf', k)
BG, BA, ES, ME = CP.casa(), CP.casa(1.), CP.escritorio(), CP.mesa()
def rec(im, x, y, z): w, h = W / z, H / z; x = max(w / 2, min(3240 - w / 2, x)); y = max(h, min(1920, y)); return im.crop(tuple(map(round, (x - w / 2, y - h, x + w / 2, y)))).resize((W, H), Image.LANCZOS)
def mundo(im, n, x, pie, u, y=0., sombra=1):   # Pepita en coordenadas de la casa
    a = Image.open(f'{D}/{n}.png').convert('RGBA'); k = u / (1100 / 7.3); a = a.resize((round(a.width * k), round(a.height * k)), Image.LANCZOS); base = (3.1 + 7.3 / 2) * u
    if sombra: Z = Image.new('RGBA', im.size); ImageDraw.Draw(Z).ellipse([x - 1.3 * u, pie - .16 * u, x + 1.5 * u, pie + .2 * u], fill=(48, 24, 20, 120)); im.alpha_composite(Z.filter(ImageFilter.GaussianBlur(7)))
    t = Image.new('RGBA', im.size); t.paste(a, (round(x - a.width / 2), round(pie - base - y * u))); im.alpha_composite(t)
def noche(im, L):   # penumbra azulada, con charcos de luz cálida
    m = Image.new('L', im.size, 92); d = ImageDraw.Draw(m)
    for x, y, a, b in L: d.ellipse([x - a, y - b, x + a, y + b], fill=0)
    Z = Image.new('RGBA', im.size, (24, 26, 74, 0)); Z.putalpha(m.filter(ImageFilter.GaussianBlur(150))); im.alpha_composite(Z)
def titulo(o, y, L):
    d = ImageDraw.Draw(o)
    for t, k, c in L: d.text((W / 2, y + 7), t, font=f(k), fill=INK, anchor='mm', stroke_width=15, stroke_fill=INK); d.text((W / 2, y), t, font=f(k), fill=c, anchor='mm', stroke_width=11, stroke_fill=INK); y += k * 1.12
def sub(o, t): titulo(o, 1790, [(t, 50, (255, 255, 255))])
def capa_wh(fn):   # dibuja con las herramientas de la casa en un lienzo de 1080 x 1920
    L = Image.new('RGBA', (W * S, H * S)); fn(ImageDraw.Draw(L)); return L.resize((W, H), Image.LANCZOS)
def camion(d, x, y, k, c=AM):   # camión minero de juguete
    q = lambda P: [(x + a * k, y + b * k) for a, b in P]; pol(d, q([(-150, -40), (-176, -138), (84, -138), (60, -40)]), c, 7); [ln(d, q([(o, -132), (o + 8, -46)]), CP.osc(c, .78), 6) for o in (-120, -70, -20, 30)]; pol(d, q([(60, -40), (70, -168), (128, -168), (150, -96), (176, -92), (176, -20), (-150, -20), (-150, -40)]), CP.osc(c, .9), 7); pol(d, q([(84, -154), (120, -154), (134, -102), (84, -102)]), (190, 224, 230), 5)
    for o in (-92, 104): el(d, x + o * k, y - 14 * k, 48 * k, 48 * k, (62, 54, 56), 7); el(d, x + o * k, y - 14 * k, 20 * k, 20 * k, CR, 5)
def lista(d):
    x, y, w = 200, 210, 680; rr(d, x, y, x + w, y + 470, 26, (255, 248, 228), 9); d.text((540 * S, (y + 62) * S), 'Queridos Reyes:', font=CP.ft(56), fill=RO, anchor='mm')
    for i, t in enumerate(('Una bici', 'Una muñeca', 'Un camión minero')): yy = y + 168 + i * 106; ln(d, [(x + 40, yy + 46), (x + w - 40, yy + 46)], (170, 200, 214), 4); d.text(((x + 70) * S, yy * S), t, font=CP.ft(54), fill=INK, anchor='lm'); i < 2 and ln(d, [(x + 60, yy + 10), (x + 410 + 60 * i, yy - 8)], RO, 14)
def nube(d):
    P = [(330, 440, 150), (480, 340, 160), (660, 320, 170), (820, 420, 150), (700, 520, 150), (470, 530, 150)]; B_ = [(790, 660, 34), (740, 730, 22)]
    for x, y, r in P + B_: el(d, x, y, r + 8, r * .82 + 8, INK, 0)
    for x, y, r in P + B_: el(d, x, y, r, r * .82, (255, 250, 236), 0)
    camion(d, 575, 520, 1.35)
def zapatos(im, x, y):   # botitas con pasto, agua para los camellos y la carta
    L, d = F.capa()
    for o in (0, 120):
        for i in range(9): a = x + o - 34 + i * 9; ln(d, [(a, y - 96), (a + (i - 4) * 7, y - 150 - (i % 3) * 14)], INK, 11); ln(d, [(a, y - 96), (a + (i - 4) * 7, y - 150 - (i % 3) * 14)], (104, 160, 74), 6)
        pol(d, [(x + o - 40, y - 104), (x + o + 40, y - 104), (x + o + 42, y - 50), (x + o + 92, y - 34), (x + o + 98, y), (x + o - 44, y)], (146, 96, 190), 7); rr(d, x + o - 48, y - 118, x + o + 48, y - 90, 10, CR, 6); rr(d, x + o - 48, y - 12, x + o + 102, y + 6, 5, CR, 6)
    pol(d, [(x + 260, y - 104), (x + 400, y - 104), (x + 382, y + 4), (x + 278, y + 4)], (120, 160, 186), 7); el(d, x + 330, y - 104, 70, 17, (150, 206, 222), 6)
    pol(d, [(x + 66, y - 230), (x + 196, y - 244), (x + 206, y - 150), (x + 76, y - 136)], (255, 248, 228), 7); ln(d, [(x + 68, y - 226), (x + 138, y - 182), (x + 194, y - 240)], INK, 6); el(d, x + 138, y - 184, 13, 13, RO, 5); F.pegar(im, L)
def papa(im, x, pie, k=1., blur=2):   # solo la sombra: casco con lámpara, cuerpo de roca, bolso al hombro
    L, d = F.capa(); q = lambda P: [(x + a * k, pie - b * k) for a, b in P]; N = (44, 26, 34); p = lambda P: pol(d, q(P), N, 0); r = lambda P, g: (ln(d, q(P), N, g * k), [el(d, *q([z])[0], g * k / 2, g * k / 2, N, 0) for z in P])
    p([(-78, 432), (-70, 486), (-38, 520), (0, 530), (40, 520), (70, 486), (78, 432)]); rr(d, *q([(-104, 442)])[0], *q([(104, 422)])[0], 9, N, 0); p([(-20, 470), (20, 470), (26, 516), (-26, 516)]); p([(-13, 520), (13, 520), (13, 548), (-13, 548)])
    p([(-84, 424), (84, 424), (112, 352), (92, 306), (104, 262), (62, 178), (18, 138), (-20, 150), (-58, 184), (-100, 256), (-88, 312), (-112, 350)])
    r([(-34, 170), (-38, 40)], 27); r([(34, 170), (38, 40)], 27); [p([(o - 24, 74), (o + 24, 74), (o + 26, 0), (o - 26 - 26 * (o < 0), 0), (o - 30 - 26 * (o < 0), 26)]) if o < 0 else p([(o - 24, 74), (o + 24, 74), (o + 56, 26), (o + 52, 0), (o - 26, 0)]) for o in (-38, 38)]
    r([(-96, 300), (-128, 238), (-116, 176)], 25); el(d, *q([(-114, 160)])[0], 24 * k, 24 * k, N, 0); r([(96, 300), (124, 240), (112, 190)], 25); p([(62, 196), (150, 196), (158, 104), (54, 104)]); L = L.filter(ImageFilter.GaussianBlur(blur * S)); F.pegar(im, L)
def haz(im, x0, x1, y, x2, x3, y2, a=130): m = Image.new('L', im.size, 0); ImageDraw.Draw(m).polygon([(x0, y), (x1, y), (x3, y2), (x2, y2)], fill=a); Z = Image.new('RGBA', im.size, (255, 222, 140, 0)); Z.putalpha(m.filter(ImageFilter.GaussianBlur(9))); im.alpha_composite(Z)
E_ = []; U = 165
def desk(n): im = BG.copy(); mundo(im, n, 520, 1510, U, sombra=0); im.alpha_composite(ES); noche(im, [(620, 1180, 520, 460)]); luz(im, 850, 1190, 420, 330); return im
o = rec(desk('escribe'), 540, 1850, 1.0); titulo(o, 190, [('ESTE AÑO NO', 116, (255, 255, 255)), ('QUIERO JUGUETES', 100, AM)]); sub(o, 'Queridos Reyes…'); E_.append((o, '1. «Queridos Reyes: este año no quiero juguetes»', 'Escribe de noche, a la luz del velador'))
o = rec(desk('muestra'), 540, 1850, 1.0); o.alpha_composite(capa_wh(lista)); sub(o, '¡La bici, no! ¡La muñeca, tampoco!'); E_.append((o, '2. Tacha los juguetes, uno por uno', 'La lista se va tachando mientras habla'))
o = rec(desk('duda'), 540, 1850, 1.0); o.alpha_composite(capa_wh(nube)); sub(o, '¿Y el camión minero? Mmm…'); E_.append((o, '3. «¿Y el camión minero gigante?»', '¡Ese le cuesta! Lo piensa… y también lo tacha'))
im = BG.copy(); im.alpha_composite(ME); mundo(im, 'suspira', 1400, 1590, U); noche(im, [(1680, 1150, 560, 560)]); luz(im, 1620, 560, 430, 420, a=80); o = rec(im, 1660, 1860, 1.0); titulo(o, 200, [('14 DÍAS', 150, AM), ('SIN VERLO', 104, (255, 255, 255))]); sub(o, 'Mi papá trabaja en la mina'); E_.append((o, '4. Lo que quiere no entra en una caja', 'La silla vacía y los días tachados en la pared'))
im = BG.copy(); zapatos(im, 2590, 1580); mundo(im, 'ofrece', 2270, 1590, U); noche(im, [(2480, 1300, 520, 480)]); luz(im, 2560, 1300, 420, 380, a=60); o = rec(im, 2480, 1860, 1.0); titulo(o, 230, [('¿ME LO TRAEN', 104, (255, 255, 255)), ('PARA LA CENA?', 104, AM)]); sub(o, 'Pastito y agua para los camellos'); E_.append((o, '5. «Reyes, ¿me lo traen para la cena?»', 'Deja la carta en las botitas'))
im = BA.copy(); noche(im, [(2720, 1150, 330, 560)]); papa(im, 2764, 1318, 1.0); haz(im, 2640, 2888, 1322, 2100, 2760, 1900); mundo(im, 'oye', 2280, 1600, U); o = rec(im, 2480, 1870, 1.0); sub(o, '¿…Papá?'); E_.append((o, '6. Se abre la puerta…', 'Solo se ve una sombra con casco'))
im = BA.copy(); noche(im, [(2600, 1150, 700, 700)]); papa(im, 2764, 1318, 1.0); haz(im, 2640, 2888, 1322, 2100, 2760, 1900); mundo(im, 'papa', 2290, 1600, U, 0); luz(im, 2700, 1000, 480, 520, a=90); o = rec(im, 2480, 1870, 1.0); titulo(o, 230, [('¡PAPÁ!', 190, AM)]); sub(o, '¡Papá! ¡Llegaste!'); E_.append((o, '7. «¡Papá! ¡Llegaste!»', 'Salta de alegría: el regalo era él'))
im = BG.copy(); im.alpha_composite(CP.mesa(True)); mundo(im, 'chau', 1420, 1590, U); luz(im, 1620, 560, 480, 460, a=110); o = rec(im, 1660, 1860, 1.0); titulo(o, 200, [('¿A QUIÉN', 116, (255, 255, 255)), ('ESPERÁS VOS?', 116, AM)]); sub(o, 'Contame, y seguí a Pepa Minera'); E_.append((o, '8. «¿A quién esperás vos en casa?»', 'El casco de papá, colgado en su silla'))
w, h, p, tx = 520, 924, 24, 112; bo = Image.new('RGB', (4 * w + 5 * p, 2 * (h + tx) + 3 * p + 96), (250, 236, 206)); d = ImageDraw.Draw(bo); d.text((bo.width / 2, 60), '«QUERIDOS REYES»  ·  Guion en dibujos', font=f(50), fill=RO, anchor='mm')
for i, (o, a, b) in enumerate(E_):
    o.convert('RGB').save(f'{O}/esc{i + 1}.png'); x, y = p + i % 4 * (w + p), 110 + i // 4 * (h + tx + p); bo.paste(o.convert('RGB').resize((w, h), Image.LANCZOS), (x, y)); d.rectangle([x, y, x + w, y + h], outline=INK, width=6); d.text((x + 4, y + h + 34), a, font=f(21), fill=INK, anchor='lm'); d.text((x + 4, y + h + 70), b, font=f(20, 'Bold'), fill=(110, 80, 56), anchor='lm')
bo.save(f'{O}/guion.png')
