"""Viste a San Juan de Navidad: poses navidad_* (Pepa con gorro de Papá Noel) y fondos navidad_calle / navidad_colectivo."""
import math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import carousel as c
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/assets/'; INK = (46, 30, 26); CR = (250, 240, 218)
ROJO, OSC, LUZ = (206, 48, 42), (158, 30, 32), (232, 92, 74)
# extremos del ala del casco, medidos sobre la pose recortada a 480 px de alto
ALA = dict(sorprendida=((90, 110), (240, 52)), explicando=((164, 110), (322, 54)), senalando=((105, 110), (270, 64)), saltando=((145, 108), (283, 74)), festejando=((176, 114), (338, 62)), pensando=((62, 102), (225, 46)), saludo=((94, 104), (256, 64)))
def bez(P, n=40):
    out = []
    for i in range(0, len(P) - 1, 3):
        p = P[i:i + 4]
        for t in np.linspace(0, 1, n): out.append(tuple(sum(b * q[k] for b, q in zip(((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3), p)) for k in (0, 1)))
    return out
def gorro(k):
    im = Image.open(A + f'poses/{k}.png').convert('RGB'); a = c.cutout_alpha(np.array(im)); x0, y0, x1, y1 = Image.fromarray(a).getbbox(); e = (y1 - y0) / 480
    S = 2; pad = round(120 * e); b = Image.new('RGB', (im.width, im.height + pad), (255, 255, 255)); b.paste(im, (0, pad)); b = b.resize((b.width * S, b.height * S), Image.LANCZOS); d = ImageDraw.Draw(b)
    (ax, ay), (bx, by) = [((x0 + p[0] * e) * S, (y0 + pad + p[1] * e) * S) for p in ALA[k]]
    w = math.hypot(bx - ax, by - ay); u = ((bx - ax) / w, (by - ay) / w); v = (u[1], -u[0]); m = ((ax + bx) / 2, (ay + by) / 2)
    T = lambda p: (m[0] + (p[0] * u[0] + p[1] * v[0]) * w, m[1] + (p[0] * u[1] + p[1] * v[1]) * w); g = round(.042 * w)
    cono = bez([(-.47, .05), (-.5, .42), (-.28, .86), (.12, .92), (.44, .95), (.68, .74), (.76, .44), (.66, .52), (.56, .55), (.46, .5), (.5, .34), (.5, .2), (.47, .05)]); P = [T(p) for p in cono]
    d.polygon(P, fill=ROJO); d.polygon([T(p) for p in bez([(.76, .44), (.66, .52), (.56, .55), (.46, .5), (.5, .34), (.5, .2), (.47, .05), (.3, .05), (.25, .05), (.2, .05), (.36, .3), (.3, .62), (.42, .7), (.55, .7), (.68, .62), (.76, .44)])], fill=OSC)
    d.line([T(p) for p in bez([(-.36, .3), (-.32, .55), (-.18, .74), (.02, .8)])], fill=LUZ, width=round(.05 * w), joint='curve'); d.line([T(p) for p in bez([(.46, .5), (.38, .5), (.3, .56), (.26, .64)])], fill=INK, width=round(.026 * w), joint='curve')
    d.line(P + P[:2], fill=INK, width=g, joint='curve')
    def pelusa(C, col=CR):
        for q, f in ((g, INK), (0, col)):
            for (x, y, r) in C: x, y = T((x, y)); r = r * w + q; d.ellipse([x - r, y - r, x + r, y + r], fill=f)
    pelusa([(-.55 + i * .1, .035 + .012 * (-1) ** i - .05 * (1 - (abs(i - 5.5) / 5.5) ** 2) * -1, .098) for i in range(12)])
    for i in range(1, 11, 2): x, y = T((-.55 + i * .1, .05)); r = .05 * w; d.arc([x - r, y - r, x + r, y + r], 20, 130, fill=(214, 196, 164), width=round(.02 * w))
    pelusa([(.76 + .055 * math.cos(t), .36 + .055 * math.sin(t), .075) for t in np.linspace(0, 6.28, 8)[:-1]] + [(.76, .36, .1)])
    r = b.resize((b.width // S, b.height // S), Image.LANCZOS); n = np.array(r); al = c.cutout_alpha(n)   # huecos blancos encerrados junto al gorro: sombra
    h = (n.min(2) > 236) & (al > 0); h[:int(ay / S - 60 * e)] = 0; h[int(ay / S + 25 * e):] = 0; m = np.asarray(Image.fromarray((h * 255).astype('uint8')).filter(ImageFilter.MaxFilter(5))) > 0; n[m & (n.min(2) > 200) & (al > 0)] = (70, 44, 26); r = Image.fromarray(n)
    r.save(A + f'poses/navidad_{k}.png')
def noche(n):
    im = Image.open(A + f'backgrounds/{n}.png').convert('RGB').resize((1080, 1350), Image.LANCZOS); a = np.asarray(im).astype(float); g = a.mean(2, keepdims=True); a = (a * .5 + g * .5) * [.4, .45, .74] + [12, 14, 34]; return Image.fromarray(a.clip(0, 255).astype('uint8')).convert('RGBA')
COL = [(255, 214, 96), (236, 84, 70), (96, 200, 150), (110, 180, 240), (250, 150, 70)]
def luces(im, P):
    L = Image.new('RGBA', im.size); e = ImageDraw.Draw(L)
    for x, y, r, k in P: e.ellipse([x - r * 3.4, y - r * 3.4, x + r * 3.4, y + r * 3.4], fill=k + (150,))
    im.alpha_composite(L.filter(ImageFilter.GaussianBlur(14))); d = ImageDraw.Draw(im)
    for x, y, r, k in P: d.ellipse([x - r, y - r * 1.2, x + r, y + r * 1.2], fill=k, outline=INK, width=3); d.ellipse([x - r * .45, y - r * .7, x, y - r * .2], fill=(255, 250, 226))
def guirnalda(im, x0, y0, x1, y1, caida, n, r=10):
    f = lambda t: (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + caida * 4 * t * (1 - t)); ImageDraw.Draw(im).line([f(t) for t in np.linspace(0, 1, 60)], fill=INK, width=5, joint='curve'); return [(*(lambda p: (p[0], p[1] + r))(f((i + .5) / n)), r, COL[i % 5]) for i in range(n)]
def arbol(im, cx, piso, h):
    rn = random.Random(5); S = 2; T = Image.new('RGBA', (im.width * S, im.height * S)); d = ImageDraw.Draw(T); q = lambda P: [(x * S, y * S) for x, y in P]; L = []
    d.rectangle([(cx - h * .045) * S, (piso - h * .14) * S, (cx + h * .045) * S, piso * S], fill=(104, 66, 44), outline=INK, width=6 * S)
    for i, (y1, y0, w) in enumerate(((.12, .48, .36), (.32, .68, .29), (.52, .85, .21), (.7, .97, .13))):
        yb, yt, w = piso - h * y1, piso - h * y0, w * h; n = 7; B = [(cx - w + 2 * w * j / n, yb + (h * .012 if j % n else -h * .02)) for j in range(n + 1)]; P = [(cx, yt)] + [p for j in range(n, -1, -1) for p in ([B[j]] + ([((B[j][0] + B[j - 1][0]) / 2, yb + h * .04)] if j else []))]
        c0 = [(34, 92, 72), (38, 102, 78), (44, 112, 84), (50, 122, 90)][i]; d.polygon(q(P), fill=c0); d.polygon(q([(cx, yt), (cx + w, yb - h * .02), (cx + w * .72, yb + h * .04), (cx + w * .25, yb + h * .01)]), fill=tuple(round(k * .74) for k in c0))
        for _ in range(34):
            t = rn.uniform(.25, .95); s = rn.uniform(-.85, .85); x, y = cx + w * t * s, yt + (yb - yt) * t; d.line(q([(x, y), (x + s * 9, y + 15)]), fill=tuple(round(k * 1.32) for k in c0) if s < .1 else INK, width=3 * S)
        d.line(q(P + P[:1]), fill=INK, width=6 * S, joint='curve')
        for j in range(5 - i // 2 - (i == 3)):
            t = (j + .5) / (5 - i // 2 - (i == 3)); L.append((cx - w * .74 + 1.48 * w * t, yb - h * .05 + math.sin(t * 3.14) * h * .03, h * .016, COL[(j + 2 * i) % 5]))
    y = piso - h * .985; r = h * .062; E = [(cx + (r if k % 2 == 0 else r * .45) * math.sin(k * math.pi / 5), y - (r if k % 2 == 0 else r * .45) * math.cos(k * math.pi / 5)) for k in range(10)]
    for x, w, a, k, m in ((cx - h * .25, .15, .11, (206, 48, 42), (250, 214, 110)), (cx + h * .09, .17, .13, (40, 124, 132), CR), (cx - h * .09, .12, .085, (232, 168, 60), (206, 48, 42))):
        X, Y, w, a = x, piso + h * .02, w * h, a * h; d.rectangle([X * S, (Y - a) * S, (X + w) * S, Y * S], fill=k, outline=INK, width=5 * S); d.rectangle([(X + w * .42) * S, (Y - a) * S, (X + w * .58) * S, Y * S], fill=m, outline=INK, width=3 * S)
        for s in (-1, 1): d.ellipse([(X + w / 2 + s * w * .15 - w * .15) * S, (Y - a - h * .035) * S, (X + w / 2 + s * w * .15 + w * .15) * S, (Y - a + 3) * S], fill=m, outline=INK, width=4 * S)
    G = Image.new('RGBA', im.size); e = ImageDraw.Draw(G); e.ellipse([cx - h * .5, piso - h * .06, cx + h * .5, piso + h * .1], fill=(255, 206, 110, 120)); e.ellipse([cx - r * 2.4, y - r * 2.4, cx + r * 2.4, y + r * 2.4], fill=(255, 226, 130, 200)); im.alpha_composite(G.filter(ImageFilter.GaussianBlur(30)))
    d.polygon(q(E), fill=(255, 214, 90)); d.line(q(E + E[:1]), fill=INK, width=5 * S, joint='curve'); im.alpha_composite(T.resize(im.size, Image.LANCZOS)); luces(im, L)
def grano(im, n):
    r = np.random.default_rng(3); a = np.asarray(im.convert('RGB')).astype(float) + ((r.random((im.height, im.width)) - .5) * 12)[..., None]; Image.fromarray(a.clip(0, 255).astype('uint8')).save(A + f'backgrounds/{n}.png')
def estrellas(im, y):
    rn = random.Random(4); d = ImageDraw.Draw(im)
    for _ in range(120): x, z, r = rn.uniform(330, 1080), rn.uniform(0, y), rn.choice((1, 1.6, 2.4)); d.ellipse([x - r, z - r, x + r, z + r], fill=(255, 246, 214))
if __name__ == '__main__':
    for k in ALA: gorro(k)
    b = noche('runa_vereda'); estrellas(b, 430); P = guirnalda(b, -20, 560, 700, 600, 70, 13) + guirnalda(b, 420, 640, 1100, 540, 60, 12); luces(b, P); arbol(b, 285, 1210, 560); grano(b, 'navidad_calle')
    b = noche('colectivo_calle'); estrellas(b, 430); P = guirnalda(b, -20, 500, 1100, 470, 90, 19, 11); luces(b, P)
    G = Image.new('RGBA', b.size); e = ImageDraw.Draw(G)
    for x in (253, 520): e.ellipse([x - 75, 975, x + 75, 1125], fill=(255, 232, 150, 235)); e.polygon([(x - 40, 1080), (x + 40, 1080), (x + 130, 1290), (x - 150, 1290)], fill=(255, 226, 150, 110))
    e.rounded_rectangle([205, 775, 575, 925], 20, fill=(255, 214, 120, 130)); b.alpha_composite(G.filter(ImageFilter.GaussianBlur(18))); grano(b, 'navidad_colectivo')
