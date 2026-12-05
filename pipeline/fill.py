import numpy as np, cv2

def exemplar_fill(img, mask, patch=9, search_pad=90, seed=0):
    """Relleno por ejemplos (estilo Criminisi simplificado): copia parches de la textura vecina."""
    img = img.astype(np.float32).copy()
    hole = (mask > 0).copy()
    H, W = hole.shape
    p = patch // 2
    ys, xs = np.where(hole)
    y0, y1 = max(ys.min() - search_pad, p), min(ys.max() + search_pad, H - p - 1)
    x0, x1 = max(xs.min() - search_pad, p), min(xs.max() + search_pad, W - p - 1)
    # parches fuente: completamente fuera del hueco y sin blanco de fondo
    dil = cv2.dilate(hole.astype(np.uint8), np.ones((patch, patch), np.uint8)) > 0
    bright_bg = (img.min(axis=2) > 235) | (img.max(axis=2) < 110)  # ni fondo blanco ni líneas oscuras
    bad = cv2.dilate((dil | bright_bg).astype(np.uint8), np.ones((patch, patch), np.uint8)) > 0
    cand = [(y, x) for y in range(y0, y1, 2) for x in range(x0, x1, 2) if not bad[y, x]]
    cand = np.array(cand)
    src = np.stack([img[y - p:y + p + 1, x - p:x + p + 1] for y, x in cand])  # N,P,P,3
    src_flat = src.reshape(len(cand), -1)
    while hole.any():
        # frente del hueco
        er = cv2.erode(hole.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
        front = np.argwhere(hole & ~er)
        # prioriza puntos del frente con más píxeles conocidos alrededor
        best, bestc = None, -1
        for (y, x) in front[::max(1, len(front) // 60)]:
            c = (~hole[y - p:y + p + 1, x - p:x + p + 1]).sum()
            if c > bestc: best, bestc = (y, x), c
        y, x = best
        tgt = img[y - p:y + p + 1, x - p:x + p + 1]
        known = ~hole[y - p:y + p + 1, x - p:x + p + 1]
        kf = np.repeat(known[..., None], 3, axis=2).reshape(-1)
        d = ((src_flat[:, kf] - tgt.reshape(-1)[kf]) ** 2).sum(axis=1)
        j = int(np.argmin(d))
        fillm = hole[y - p:y + p + 1, x - p:x + p + 1]
        tgt[fillm] = src[j][fillm]
        img[y - p:y + p + 1, x - p:x + p + 1] = tgt
        hole[y - p:y + p + 1, x - p:x + p + 1] = False
    return np.clip(img, 0, 255).astype(np.uint8)
