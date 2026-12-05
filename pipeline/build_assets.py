"""Genera los recursos de animación de Pepa (sin créditos):
 - cuerpo recortado (RGBA) sin boca, con ojos abiertos y con ojos cerrados
 - sprites de boca por visema de Rhubarb (A..H, X)
Todo en coordenadas de la imagen original 1280x720.
"""
import json, sys, os
import numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from mouths import detect_mouth, POSES
from fill import exemplar_fill

SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
INK = (38, 22, 16)

def cutout_alpha(img):
    white = (img.min(axis=2) > 225).astype(np.uint8)
    n, lab = cv2.connectedComponents(white)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])))
    bg = np.isin(lab, [b for b in border if b != 0 or white[0, 0]])
    bg &= white.astype(bool)
    a = np.where(bg, 0, 255).astype(np.uint8)
    a = cv2.GaussianBlur(a, (3, 3), 0)
    return a

def eyes_mask(img, mbox):
    mx0, my0, mx1, my1 = mbox
    cream = ((img[..., 2] > 215) & (img[..., 1] > 190) & (img[..., 0] > 130) & (img[..., 0] < 225)).astype(np.uint8)
    roi = np.zeros_like(cream); roi[max(my0 - 170, 0):my0 - 5, max(mx0 - 90, 0):mx1 + 90] = 1
    cream &= roi
    n, lab, st, cen = cv2.connectedComponentsWithStats(cream)
    comps = sorted([i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > 800 and st[i, 3] > st[i, 2] * 1.1 and st[i, 2] < 100], key=lambda i: -st[i, cv2.CC_STAT_AREA])[:2]
    m = np.zeros_like(cream)
    for i in comps:  # ojo completo: rellenar la pupila (agujero) con el casco convexo
        pts = cv2.findNonZero((lab == i).astype(np.uint8))
        cv2.fillConvexPoly(m, cv2.convexHull(pts), 255)
    return m, [tuple(int(v) for v in st[i, :4]) for i in comps]

def mouth_sprite(img, mask, pad=4):
    ys, xs = np.where(mask > 0)
    x0, x1, y0, y1 = xs.min() - pad, xs.max() + pad, ys.min() - pad, ys.max() + pad
    soft = cv2.GaussianBlur(cv2.dilate(mask, np.ones((3, 3), np.uint8)), (3, 3), 0)
    rgba = np.dstack([cv2.cvtColor(img, cv2.COLOR_BGR2RGB), soft])[y0:y1 + 1, x0:x1 + 1]
    return Image.fromarray(rgba), (int(x0), int(y0), int(x1), int(y1))

# boca en "O" de la pose sorprendida
sor = cv2.imread(f'{SRC}/sorprendida.png')
o_mask = detect_mouth(sor, 637, 375)
o_sprite, _ = mouth_sprite(sor, o_mask)

meta = {}
for name, (cx, cy) in POSES.items():
    img = cv2.imread(f'{SRC}/{name}.png')
    mask = detect_mouth(img, cx, cy)
    sprite, (mx0, my0, mx1, my1) = mouth_sprite(img, mask)
    mw, mh = mx1 - mx0, my1 - my0
    base = exemplar_fill(img, cv2.dilate(mask, np.ones((7, 7), np.uint8)))
    alpha = cutout_alpha(img)
    # ojos cerrados
    em, eyes = eyes_mask(base, (mx0, my0, mx1, my1))
    blink = exemplar_fill(base, cv2.dilate(em, np.ones((15, 15), np.uint8)))
    blink_pil = Image.fromarray(cv2.cvtColor(blink, cv2.COLOR_BGR2RGB))
    d = ImageDraw.Draw(blink_pil)
    for (ex, ey, ew, eh) in eyes:
        yy = ey + eh * 0.55
        d.arc([ex, yy - eh * 0.35, ex + ew, yy + eh * 0.35], 10, 170, fill=INK, width=7)
    ys, xs = np.where(alpha > 10)
    bx0, by0, bx1, by1 = xs.min(), ys.min(), xs.max(), ys.max()
    for tag, im in (('open', Image.fromarray(cv2.cvtColor(base, cv2.COLOR_BGR2RGB))), ('blink', blink_pil)):
        rgba = im.convert('RGBA'); rgba.putalpha(Image.fromarray(alpha))
        rgba.crop((bx0, by0, bx1 + 1, by1 + 1)).save(f'{OUT}/{name}_{tag}.png')
    # sprites por visema (coordenadas relativas al recorte del cuerpo)
    vis = {}
    def put(key, im, x, y):
        im.save(f'{OUT}/{name}_m{key}.png'); vis[key] = [int(x - bx0), int(y - by0)]
    def squash(sy, sx=1.0):
        w, h = max(1, int(sprite.width * sx)), max(1, int(sprite.height * sy))
        return sprite.resize((w, h), Image.LANCZOS)
    # boca cerrada: sonrisa que sigue la curva superior de la boca
    top = []
    for x in range(mx0 + 4, mx1 - 3, 2):
        col = np.where(mask[:, x] > 0)[0]
        if len(col): top.append((x, col.min()))
    top = np.array(top, float)
    k = np.polyfit(top[:, 0], top[:, 1], 2)
    xs_ = np.linspace(top[0, 0] + mw * 0.06, top[-1, 0] - mw * 0.06, 40)
    yy_ = np.polyval(k, xs_) + mh * 0.18
    S = 4
    cw, ch = mw + 30, mh + 30
    c = Image.new('RGBA', (cw * S, ch * S), (0, 0, 0, 0)); dc = ImageDraw.Draw(c)
    pts = [((x - mx0 + 15) * S, (y - my0 + 15) * S) for x, y in zip(xs_, yy_)]
    dc.line(pts, fill=INK + (255,), width=7 * S, joint='curve')
    for p in (pts[0], pts[-1]):
        dc.ellipse([p[0] - 3.5 * S, p[1] - 3.5 * S, p[0] + 3.5 * S, p[1] + 3.5 * S], fill=INK + (255,))
    closed = c.resize((cw, ch), Image.LANCZOS)
    put('A', closed, mx0 - 15, my0 - 15); put('X', closed, mx0 - 15, my0 - 15)
    for key, sy in (('B', 0.38), ('G', 0.32), ('H', 0.6), ('C', 0.7), ('D', 1.05)):
        sp = squash(sy); put(key, sp, mx0 + (sprite.width - sp.width) / 2, my0)
    for key, sc in (('E', 0.62), ('F', 0.42)):
        tw = int(sprite.width * sc); th = int(o_sprite.height * tw / o_sprite.width)
        th = min(th, int(sprite.height * (1.0 if key == 'E' else 0.7)))
        sp = o_sprite.resize((tw, th), Image.LANCZOS)
        put(key, sp, mx0 + (sprite.width - tw) / 2, my0 + sprite.height * 0.12)
    meta[name] = {'body_size': [int(bx1 - bx0 + 1), int(by1 - by0 + 1)], 'visemes': vis}
    print(name, 'cuerpo', meta[name]['body_size'], 'ojos', eyes)
json.dump(meta, open(f'{OUT}/assets.json', 'w'), indent=1)
