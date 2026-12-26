"""Ideas de Pepa de perfil: mismos ojos, casco, guantes, botas y textura del original; cambia la forma de la roca y cuánto se la ve de costado.
  python pipeline/perfiles.py CARPETA [1,4,7]     deja lamina.jpg + una imagen por idea"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
import pepa_original as O
K, V, INK = O.K, O.V, O.INK; H, W = 800, 760

def ojo():   # el ojo izquierdo del dibujo, con sus pestañas y la arruguita
    e = {'feliz': 0., **O.A.pose(3.)}; e['mirx'], e['miry'], e['cej'] = .55, 0, 0; a = O.cara(e, 'X'); l = a[..., :3].sum(2); m = np.zeros((H, W), np.uint8); cv2.ellipse(m, (174 * K, 187 * K), (int(35.2 * K), int(54 * K)), 0, 0, 360, 255, -1, cv2.LINE_AA)
    c = np.zeros((H, W), np.float32); c[138 * K:236 * K, 119 * K:166 * K] = 1; t = np.clip((420 - l) / 190., 0, 1) * c * 255; _, lb = cv2.connectedComponents((np.maximum(m, t) > 60).astype(np.uint8)); t = t * (cv2.dilate((lb == lb[187 * K, 174 * K]).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0); m = np.maximum(m, t); rgb = np.where((m > 0)[..., None] & (t >= m)[..., None] & (t > 0)[..., None] & (np.hypot((np.mgrid[:H, :W][1] / K - 174) / 35.2, (np.mgrid[:H, :W][0] / K - 187) / 54) > 1)[..., None], V(*INK), a[..., :3]); return np.dstack([rgb * m[..., None] / 255, m]).astype(np.float32)
def pone(a, s, c, d, sx=1, sy=1, g=0):   # lleva el sprite s con centro c al punto d
    M = O.t2(*(V(*d) * K)) @ O.r2(g) @ np.diag([sx, sy, 1.]) @ O.t2(*(-V(*c) * K)); O.sobre(a, cv2.warpAffine(s, np.float32(M[:2]), (W, H), flags=cv2.INTER_LINEAR))
def cruz(a, b): return float(a[0] * b[1] - a[1] * b[0])
def pt(q): return tuple(int(round(v * K * 16)) for v in q)
def trazo(a, P, g0, g1=None, col=INK):   # línea de tinta con grosor variable
    P = O.suave(P); n = len(P) - 1; m = np.zeros((H, W), np.uint8); g1 = g0 if g1 is None else g1
    for i in range(n): u = i / n; cv2.line(m, pt(P[i]), pt(P[i + 1]), 255, max(1, int(round((g0 + (g1 - g0) * u) * K))), cv2.LINE_AA, 4)
    k = m[..., None] / 255.; a[..., :3] = a[..., :3] * (1 - k) + V(*col) * k; a[..., 3] = np.maximum(a[..., 3], m)

def roca(sil, fc, atras=.60, frente=.93, sem=1, fino=False):
    """Roca de facetas: silueta + centro liso de la cara (fc), con anillos de facetas más anchos atrás que adelante."""
    T = O.piezas()['sin'][..., :3].clip(0, 255).astype(np.float32); R = np.random.default_rng(sem); S = np.array(sil, float); fc = V(*fc); n = len(S); xs = S[:, 0]; f = (xs - xs.min()) / np.ptp(xs); r = atras + (frente - atras) * np.clip(f * 1.15 - .05, 0, 1) ** 1.3; r = r + np.where(np.arange(n) % 2, .05, -.05) * (f < .8)
    I = fc + (S - fc) * r[:, None]; dos = np.linalg.norm(S - I, axis=1).max() > 88; L = [S, I] if not dos else [S, S + (I - S) * (.50 + R.uniform(-.10, .10, n))[:, None] + R.uniform(-5, 5, (n, 2)), I]
    col = np.zeros((H, W, 3), np.float32); col[:] = V(253, 186, 18); gr = T[96 * K // 2 * 2:118 * K, 200 * K:236 * K]; gr = gr - cv2.GaussianBlur(gr, (0, 0), 8); col += np.tile(gr, (H // gr.shape[0] + 1, W // gr.shape[1] + 1, 1))[:H, :W] * .8; cu = dict.fromkeys(O.CARAS, sem); lin = []; cen = S.mean(0)
    for k in range(len(L) - 1):
        for i in range(n):
            j = (i + 1) % n; a0, b0, c0, d0 = L[k][i], L[k][j], L[k + 1][j], L[k + 1][i]; tr = ((a0, b0, c0), (a0, c0, d0)) if (i + k) % 2 else ((a0, b0, d0), (b0, c0, d0))
            for q, t in enumerate(tr):
                t = np.array(t); d = t.mean(0) - cen; an = math.degrees(math.atan2(-d[1], d[0])); alt = -d[1] / 150
                if alt > .42: c = ('oro', 'luz')[(q + i) % 2]
                elif alt > -.05: c = (('som', 'oro') if d[0] < 0 else ('oro', 'som'))[(q + i + k) % 2]
                else: c = (('som', 'osc', 'som', 'luz') if k == len(L) - 2 else ('osc', 'som', 'som', 'som'))[(q + 2 * i) % 4]
                src = np.float32(O.CARAS[c][cu[c] % len(O.CARAS[c])]) * K; cu[c] += 1; tt = np.float32(t) * K
                if abs(cruz(tt[1] - tt[0], tt[2] - tt[0])) < 60: continue
                if cruz(tt[1] - tt[0], tt[2] - tt[0]) * cruz(src[1] - src[0], src[2] - src[0]) < 0: src = src[[1, 0, 2]]
                m = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(m, np.round(tt).astype(np.int32), 255); m = cv2.dilate(m, np.ones((3, 3), np.uint8)); z = cv2.warpAffine(T, cv2.getAffineTransform(src, tt), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); osc = z.sum(2) < 230; z[osc] = V(120, 62, 8) if c in ('som', 'osc') else V(250, 180, 20); col[m > 0] = z[m > 0]
                if q == 0: lin.append((t[0], t[-1]))
            if k == len(L) - 2: lin.append((c0, d0))
    for p, q in lin: cv2.line(col, pt(p), pt(q), (255, 226, 124), int(1.3 * K), cv2.LINE_AA, 4)
    col = cv2.GaussianBlur(col, (0, 0), .7); m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.int32(np.round(S * K * 16))], 255, cv2.LINE_AA, 4); g = np.zeros((H, W), np.uint8); cv2.polylines(g, [np.int32(np.round(S * K * 16))], True, 255, int(8.5 * K), cv2.LINE_AA, 4)
    al = np.maximum(m, g).astype(np.float32); k = g[..., None] / 255.; col = col * (1 - k) + V(*INK) * k; return np.dstack([col * al[..., None] / 255, al]).astype(np.float32), m
def casco(a, x, y, g=0, e=1., k=1.):
    c, m = O.casco_lado(k, H, W, False); s = np.dstack([c * (m[..., None] / 255.), m]).astype(np.float32); M = lambda dy: np.float32((O.t2(x * K, (y + dy) * K) @ O.r2(g) @ np.diag([e, e, 1.]) @ O.t2(-196 * K, -97 * K))[:2]); sb = cv2.warpAffine(m, M(9), (W, H)); k_ = cv2.GaussianBlur(sb, (0, 0), 1.2)[..., None] / 255. * (a[..., 3:] > 200) * .8; a[..., :3] = a[..., :3] * (1 - k_) + V(70, 40, 14) * k_; O.sobre(a, cv2.warpAffine(s, M(0), (W, H), flags=cv2.INTER_LINEAR))
def boca(a, x, y, w, tipo, g=0):   # x = borde de adelante; la sonrisa entra hacia el cachete
    q = lambda *P: [V(x, y) + (O.r2(g)[:2, :2] @ (V(*p) * w / 60)) for p in P]
    if tipo == 'abierta':
        B = np.vstack([O.suave(q((2, -3), (-18, 3), (-40, 1), (-60, -12))), O.suave(q((-60, -12), (-50, 16), (-30, 32), (-10, 30), (2, 18)))]); m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.int32(np.round(B * K * 16))], 255, cv2.LINE_AA, 4); l = np.zeros((H, W), np.uint8); c = q((-20, 31))[0]; cv2.ellipse(l, (int(c[0] * K), int(c[1] * K)), (int(21 * w / 60 * K), int(13 * w / 60 * K)), g - 8, 0, 360, 255, -1, cv2.LINE_AA); d = a[..., 3:] / 255 * (m[..., None] / 255.); a[..., :3] = a[..., :3] * (1 - d) + V(*INK) * d; d = d * (l[..., None] / 255.); a[..., :3] = a[..., :3] * (1 - d) + V(226, 84, 66) * d; t = a.copy(); trazo(t, q((2, -3), (-18, 3), (-40, 1), (-60, -12)), 4, 5); a[:] = t
    else: trazo(a, q((0, 2), (-18, 9), (-40, 6), (-58, -10)), 5.5, 6)
    trazo(a, q((-66, -5), (-61, -13), (-53, -17)), 2.4, 3.6)
# ------------------------------------------------------------------ las ideas
SP = [(196, 92), (262, 88), (300, 112), (318, 150), (316, 196), (326, 226), (314, 262), (296, 312), (252, 356), (206, 366), (150, 352), (112, 312), (104, 262), (86, 214), (98, 160), (128, 116)]
ID = {
 1: dict(n='Tres cuartos suave', d='Apenas girada, se le ve toda la cara', yaw=30),
 2: dict(n='Clásica de dibujito', d='Perfil con los dos ojos, como en los años 30', sil=SP, fc=(262, 214), ojos=[(306, 184, .42, .90, 1), (266, 188, .74, .98, 0)], boca=(316, 256, 62, 'cerrada'), casco=(204, 98, 0, 1.)),
 3: dict(n='Perfil puro', d='De costado total: un solo ojo', sil=[(192, 94), (256, 88), (296, 108), (316, 148), (308, 200), (322, 234), (306, 282), (276, 330), (226, 372), (170, 350), (118, 352), (110, 292), (74, 250), (92, 196), (72, 146), (128, 118)], fc=(256, 214), ojos=[(272, 186, .72, .98, 0)], boca=(313, 256, 64, 'cerrada'), casco=(202, 98, 0, 1.)),
 4: dict(n='Con naricita', d='Una punta de la roca hace de nariz', sil=[(196, 92), (258, 88), (292, 112), (306, 156), (308, 196), (340, 222), (312, 242), (306, 276), (288, 318), (248, 356), (204, 366), (150, 350), (114, 310), (106, 260), (88, 212), (100, 158), (128, 116)], fc=(254, 214), ojos=[(266, 184, .70, .96, 0)], boca=(306, 268, 60, 'abierta'), casco=(202, 98, 0, 1.)),
 5: dict(n='Con sus puntas', d='Mantiene las puntas de la Pepa de frente', sil=[(200, 96), (256, 92), (292, 72), (322, 104), (314, 156), (334, 190), (312, 226), (318, 278), (280, 316), (262, 372), (212, 350), (150, 366), (118, 314), (124, 268), (74, 236), (52, 176), (92, 122), (140, 124)], fc=(256, 212), ojos=[(304, 186, .40, .88, 1), (264, 190, .74, .98, 0)], boca=(314, 256, 62, 'abierta'), casco=(200, 100, 0, 1.)),
 6: dict(n='Flaquita', d='Roca angosta y alta, más estilizada', sil=[(190, 90), (246, 84), (282, 108), (298, 152), (294, 200), (304, 232), (290, 276), (272, 326), (238, 366), (200, 374), (162, 352), (142, 306), (140, 254), (126, 206), (134, 154), (152, 114)], fc=(244, 214), ojos=[(286, 184, .38, .90, 1), (250, 188, .66, .98, 0)], boca=(293, 258, 52, 'cerrada'), casco=(204, 96, 0, .92)),
 7: dict(n='Pepita compacta', d='Más redondita y tierna', sil=[(196, 100), (258, 98), (302, 126), (328, 172), (332, 222), (322, 274), (292, 320), (248, 350), (196, 358), (144, 344), (102, 308), (80, 258), (78, 204), (96, 154), (134, 116)], fc=(262, 218), ojos=[(312, 190, .42, .92, 1), (270, 194, .78, 1.0, 0)], boca=(325, 262, 66, 'cerrada'), casco=(204, 104, -2, 1.06)),
 8: dict(n='Cristal de oro', d='Facetas grandes, bien angulosa', sil=[(186, 90), (268, 86), (322, 138), (316, 208), (326, 246), (286, 322), (228, 374), (164, 356), (104, 292), (112, 230), (76, 178), (124, 112)], fc=(260, 212), ojos=[(306, 184, .40, .90, 1), (266, 188, .74, .98, 0)], boca=(320, 256, 62, 'abierta'), casco=(200, 97, 0, 1.)),
 9: dict(n='Cabezona simpática', d='Frente grande, abajo finita, ojos enormes', sil=[(184, 92), (268, 86), (320, 120), (342, 172), (334, 222), (318, 262), (292, 306), (254, 348), (216, 370), (176, 356), (146, 314), (122, 264), (86, 222), (76, 168), (116, 118)], fc=(266, 206), ojos=[(318, 184, .46, 1.0, 1), (272, 190, .86, 1.10, 0)], boca=(312, 266, 58, 'abierta'), casco=(202, 97, 0, 1.08)),
 10: dict(n='Decidida', d='Inclinada hacia adelante, puntas al viento', sil=[(200, 94), (264, 88), (304, 116), (322, 160), (314, 204), (326, 236), (306, 286), (270, 338), (222, 368), (160, 350), (96, 344), (112, 292), (58, 256), (94, 208), (50, 152), (124, 120)], fc=(260, 212), ojos=[(306, 184, .42, .90, 1), (266, 188, .74, .98, 0)], boca=(316, 256, 62, 'abierta'), casco=(204, 98, -5, 1.), incl=9)}
def cuerpo(n):
    I = ID[n]; a = np.zeros((H, W, 4), np.float32); s = ojo(); dy = 6; c = (174, 187); r, m = roca(I['sil'], I['fc'], sem=n)
    for x, y, sx, sy, at in [(x, y + dy, *q) for x, y, *q in I['ojos']]:
        if at: o = s.copy(); o[:, :int(138.6 * K)] = 0; pone(a, o, c, (x, y), sx, sy)
    if any(o[4] for o in I['ojos']): b = a.copy()
    O.sobre(a, r)
    for x, y, sx, sy, at in [(x, y + dy, *q) for x, y, *q in I['ojos']]:
        if at: q = b.copy(); q[:, :int((x - 35 * sx) * K)] = 0; O.sobre(a, q)   # el ojo de atrás asoma por el borde
        else: pone(a, s, c, (x, y), sx, sy); trazo(a, [(x - 24 * sx - 3, y - 58 * sy), (x - 6 * sx, y - 66 * sy), (x + 16 * sx, y - 63 * sy)], 2.6, 5.4)
    boca(a, I['boca'][0], I['boca'][1] + 5, *I['boca'][2:]); casco(a, *I['casco']); return cv2.warpAffine(a, np.float32([[1, 0, 0], [0, 1, I.get('baja', 16) * K]]), (W, H))
def figura(n):
    I = ID[n]; g0, p0 = O.giro, O.A.pose; t = 1.2
    if 'yaw' in I: O.giro = lambda a, y, c=False: g0(a, I['yaw'], True)
    else: b = cuerpo(n); O.giro = lambda a, y, c=False: b
    if I.get('incl'):
        P0 = O.pega; f = O.math.radians(I['incl']); O.pega = lambda fr, a, M: P0(fr, a, M @ O.t2(200 * K, 366 * K) @ O.r2(I['incl']) @ O.t2(-200 * K, -366 * K) if a.shape[:2] == (H, W) else M)
    q = O.cuadro(t); O.giro = g0; 
    if I.get('incl'): O.pega = P0
    return q
def ficha(n):
    I = ID[n]; q = Image.fromarray(figura(n)); bb = (150, 60, 910, 1000); w, h = 900, 1180; f = Image.new('RGB', (w, h), (244, 226, 190)); d = ImageDraw.Draw(f); d.rounded_rectangle((14, 14, w - 14, h - 14), 46, fill=(228, 190, 132), outline=(54, 38, 24), width=8); d.ellipse((230, 925, 690, 985), fill=(196, 152, 96)); q = q.crop(bb).resize((760, 940), Image.LANCZOS); f.paste(q, (75, 85), q); fu = lambda z, b='Black': ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{b}.otf', z)
    d.ellipse((40, 40, 150, 150), fill=(30, 130, 130), outline=(54, 38, 24), width=7); d.text((95, 94), str(n), font=fu(62), fill='white', anchor='mm'); d.text((w / 2, 1072), I['n'], font=fu(50), fill=(54, 38, 24), anchor='mm'); d.text((w / 2, 1126), I['d'], font=fu(29, 'Bold'), fill=(92, 62, 36), anchor='mm'); f.save(f'{D}/perfil_{n:02d}.png'); return n
D = '.'
if __name__ == '__main__':
    D = sys.argv[1]; os.makedirs(D, exist_ok=True); L = [int(v) for v in sys.argv[2].split(',')] if len(sys.argv) > 2 else list(ID); cv2.setNumThreads(1)
    with Pool(4) as p: p.map(ficha, L, 1)
    c = 5 if len(L) > 6 else min(3, len(L)); r = -(-len(L) // c); o = Image.new('RGB', (900 * c, 1180 * r), (244, 226, 190)); [o.paste(Image.open(f'{D}/perfil_{n:02d}.png'), (900 * (i % c), 1180 * (i // c))) for i, n in enumerate(L)]; o.resize((o.width // 2, o.height // 2), Image.LANCZOS).save(f'{D}/lamina.jpg', quality=93)
