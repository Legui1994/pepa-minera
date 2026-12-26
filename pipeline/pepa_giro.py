"""Pepa girando de verdad: perfil (u=0, idea 3) -> tres cuartos (u=.5, idea 5) -> frente (u=1, calcado del original).
Las tres vistas tienen los mismos puntos, así la roca, los ojos, la boca y el casco pasan de una a otra sin saltos."""
import math, numpy as np, cv2
from functools import lru_cache
import perfiles as F
K, V, INK, H, W = F.K, F.V, F.INK, F.H, F.W
A3 = lambda *q: np.array(q, float)
SIL = A3([(200, 96), (250, 90), (280, 92), (306, 116), (306, 158), (320, 196), (305, 228), (309, 272), (282, 314), (252, 372), (204, 350), (146, 366), (114, 314), (120, 268), (72, 236), (54, 178), (92, 122), (140, 120)],
         [(200, 96), (256, 92), (292, 72), (322, 104), (314, 156), (334, 190), (312, 226), (318, 278), (280, 316), (262, 372), (212, 350), (150, 366), (118, 314), (124, 268), (74, 236), (52, 176), (92, 122), (140, 124)],
         [(186, 62), (264, 66), (328, 77), (345, 99), (345, 165), (356, 189), (329, 243), (331, 289), (283, 337), (258, 381), (195, 357), (138, 367), (94, 317), (99, 262), (68, 240), (26, 169), (74, 118), (124, 130)])
def _an(S, fc):
    n = len(S); f = (S[:, 0] - S[:, 0].min()) / np.ptp(S[:, 0]); r = .60 + .33 * np.clip(f * 1.15 - .05, 0, 1) ** 1.3 + np.where(np.arange(n) % 2, .05, -.05) * (f < .8); return fc + (S - fc) * r[:, None]
INT = A3(_an(SIL[0], V(250, 214)), _an(SIL[1], V(256, 212)), [(202, 100), (252, 110), (299, 118), (326, 135), (331, 168), (314, 215), (318, 232), (311, 283), (277, 309), (246, 324), (222, 329), (172, 339), (138, 310), (139, 281), (107, 233), (86, 182), (92, 152), (140, 138)])
CEJA = A3([(-20, -58), (-5, -66), (12, -63)], [(-21, -58), (-5, -66), (12, -63)], [(-19, -63), (-4, -79), (12, -74)])
OJO1, OJO2 = A3((268, 192, .72, .98), (264, 196, .74, .98), (174, 187, 1, 1)), A3((318, 192, .04, .88), (302, 192, .40, .88), (249, 187, 1, 1))
LAB1 = A3([(306, 260), (288, 268), (266, 265), (249, 250)], [(316, 258), (297, 264), (274, 262), (252, 249)], [(256, 260), (232, 270), (192, 271), (167, 258)])
LAB2 = A3([(249, 250), (258, 279), (278, 291), (296, 289), (305, 277)], [(252, 249), (262, 278), (283, 294), (304, 292), (316, 280)], [(167, 258), (185, 290), (212, 302), (238, 292), (256, 260)])
CAS = A3((202, 114, 1.), (201, 116, .92), (196, 97, 0.))
CEJ_G = (2.6, 5.6)   # grosor de cejas (Tito las tiene gruesas)
def en(T, u): return T[0] + (T[1] - T[0]) * u * 2 if u < .5 else T[1] + (T[2] - T[1]) * (u * 2 - 1)
@lru_cache(None)
def tonos():   # color y retazo de cada faceta, fijos durante todo el giro
    S, I = SIL[1], INT[1]; n = len(S); o = []; cu = dict.fromkeys(F.O.CARAS, 5); cen = S.mean(0)
    for i in range(n):
        j = (i + 1) % n; tr = (('S', i, 'S', j, 'I', j), ('S', i, 'I', j, 'I', i)) if i % 2 else (('S', i, 'S', j, 'I', i), ('S', j, 'I', j, 'I', i))
        for q, t in enumerate(tr):
            P = np.array([{'S': S, 'I': I}[t[k]][t[k + 1]] for k in (0, 2, 4)]); d = P.mean(0) - cen; al = -d[1] / 150
            c = ('oro', 'luz')[(q + i) % 2] if al > .42 else ((('som', 'oro') if d[0] < 0 else ('oro', 'som'))[(q + i) % 2] if al > -.05 else ('som', 'osc', 'som', 'luz')[(q + 2 * i) % 4]); o.append((t, F.O.CARAS[c][cu[c] % len(F.O.CARAS[c])], c, q)); cu[c] += 1
    return o
@lru_cache(16)
def roca(u):
    T = F.O.piezas()['sin'][..., :3].clip(0, 255).astype(np.float32); S, I = en(SIL, u), en(INT, u); L = {'S': S, 'I': I}; col = np.zeros((H, W, 3), np.float32); col[:] = V(253, 186, 18); gr = T[96 * K:118 * K, 200 * K:236 * K]; gr = gr - cv2.GaussianBlur(gr, (0, 0), 8); col += np.tile(gr, (H // gr.shape[0] + 1, W // gr.shape[1] + 1, 1))[:H, :W] * .7
    for t, src, c, q in tonos():
        P = np.float32([L[t[k]][t[k + 1]] for k in (0, 2, 4)]) * K; src = np.float32(src) * K; a = F.cruz(P[1] - P[0], P[2] - P[0])
        if abs(a) < 60: continue
        if a * F.cruz(src[1] - src[0], src[2] - src[0]) < 0: src = src[[1, 0, 2]]
        m = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(m, np.round(P).astype(np.int32), 255); m = cv2.dilate(m, np.ones((3, 3), np.uint8)); z = cv2.warpAffine(T, cv2.getAffineTransform(src, P), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); z[z.sum(2) < 230] = V(120, 62, 8) if c in ('som', 'osc') else V(250, 180, 20); col[m > 0] = z[m > 0]
    for t, _, c, q in tonos():
        if q == 0: cv2.line(col, F.pt(L[t[0]][t[1]]), F.pt(L[t[4]][t[5]]), (255, 226, 124), int(1.3 * K), cv2.LINE_AA, 4)
    cv2.polylines(col, [np.int32(np.round(I * K * 16))], True, (255, 226, 124), int(1.3 * K), cv2.LINE_AA, 4)
    col = cv2.GaussianBlur(col, (0, 0), .7); s = [np.int32(np.round(S * K * 16))]; m = np.zeros((H, W), np.uint8); g = m.copy(); cv2.fillPoly(m, s, 255, cv2.LINE_AA, 4); cv2.polylines(g, s, True, 255, int(8.5 * K), cv2.LINE_AA, 4); al = np.maximum(m, g).astype(np.float32); k = g[..., None] / 255.; col = col * (1 - k) + V(*INK) * k; return np.dstack([col * al[..., None] / 255, al]).astype(np.float32)
def ojo(a, der, pest):
    """Recorta un ojo de la cara de este cuadro (con su mirada y su parpadeo)."""
    l = a[..., :3].sum(2); cx = 250 if der else 174; el = np.zeros((H, W), np.uint8); cv2.ellipse(el, (cx * K, 187 * K), (int(35.2 * K), int(54 * K)), 0, 0, 360, 255, -1, cv2.LINE_AA); c = np.zeros((H, W), np.float32)
    if pest: c[138 * K:236 * K, (258 if der else 119) * K:(305 if der else 166) * K] = 1
    t = np.clip((420 - l) / 190., 0, 1) * c * 255; _, lb = cv2.connectedComponents((np.maximum(el, t) > 60).astype(np.uint8)); t = t * (cv2.dilate((lb == lb[187 * K, cx * K]).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0); m = np.maximum(el, t); rgb = np.where(((t > 0) & (el < 128))[..., None], V(*INK), a[..., :3]); return np.dstack([rgb * m[..., None] / 255, m]).astype(np.float32)
def cuerpo(cara, u, abre=0., ceja=0.):
    """cara = O.cara(e, 'X'); u = giro; abre = boca (0 cerrada, 1 abierta)."""
    a = roca(round(u, 3)).copy(); al = a[..., 3:].copy() / 255; o1, o2 = en(OJO1, u), en(OJO2, u)
    if o2[2] > .14:
        s = ojo(cara, True, u > .8); den = np.zeros((H, W), np.uint8); cv2.fillPoly(den, [np.int32(np.round(en(SIL, u) * K * 16))], 255, cv2.LINE_AA, 4); den = cv2.erode(den, np.ones((3 * K, 3 * K), np.uint8))[..., None] / 255.; tp = np.zeros_like(a); F.pone(tp, s, (250, 187), o2[:2], o2[2], o2[3]); F.O.sobre(a, (tp * den).astype(np.float32))
        if u > .62: q = en(CEJA, u) * V(-1, 1) * V(o2[2], o2[3]) + o2[:2] - V(0, ceja * 6); F.trazo(a, q, *CEJ_G)
    F.pone(a, ojo(cara, False, True), (174, 187), o1[:2], o1[2], o1[3]); q = en(CEJA, u) * V(o1[2] if u > .5 else 1, 1) + o1[:2] - V(0, ceja * 6); F.trazo(a, q, *CEJ_G)
    p = en(LAB1, u); b = en(LAB2, u)
    if abre > .04:
        ar = F.O.suave(p[::-1]); t = np.linspace(0, 1, len(b)); c0 = np.array([np.interp(t, np.linspace(0, 1, len(ar)), ar[:, k]) for k in (0, 1)]).T; ba = F.O.suave(c0 + (b - c0) * abre); m = np.zeros((H, W), np.uint8); l = m.copy(); cv2.fillPoly(m, [np.int32(np.round(np.vstack([ar, ba[::-1]]) * K * 16))], 255, cv2.LINE_AA, 4); c = c0[2] + (b[2] - c0[2]) * abre + V(4, 1); cv2.ellipse(l, (int(c[0] * K), int(c[1] * K)), (int(20 * K), int(13 * K * abre)), -8, 0, 360, 255, -1, cv2.LINE_AA); d = al * (m[..., None] / 255.); a[..., :3] = a[..., :3] * (1 - d) + V(*INK) * d; d = d * (l[..., None] / 255.); a[..., :3] = a[..., :3] * (1 - d) + V(226, 84, 66) * d
    F.trazo(a, p, 5, 6); e = p[-1]; F.trazo(a, [e + V(-7, 5), e + V(-2, -3), e + V(6, -7)], 2.2, 3.4)
    x, y, k = en(CAS, u); by = 16 * min(1, 2 - 2 * u); a = cv2.warpAffine(a, np.float32([[1, 0, 0], [0, 1, by * K]]), (W, H)); F.casco(a, x, y, 0, 1., k); return a
if __name__ == '__main__':
    import sys; from PIL import Image
    c = F.O.cara({'feliz': 0., **F.O.A.pose(3.), 'cej': 0, 'mirx': .3, 'miry': 0}, 'X'); us = [0, .2, .35, .5, .65, .8, .9, 1]; o = Image.new('RGB', (4 * 560, 2 * 620), (222, 184, 128))
    for i, u in enumerate(us): q = cuerpo(c, u, max(0, 1 - abs(u - .5) * 3)); q[..., :3] *= 255 / np.maximum(q[..., 3:], 1); q = Image.fromarray(q.clip(0, 255).astype(np.uint8)).resize((570, 600), 1); o.paste(q, (560 * (i % 4), 620 * (i // 4)), q)
    o.save(sys.argv[1], quality=93)
