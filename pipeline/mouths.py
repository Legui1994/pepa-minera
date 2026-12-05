"""Extrae la boca original de cada pose y arma las variantes de boca (visemas) sin gastar créditos.

Para cada pose:
  1. Detecta la boca (interior oscuro + lengua) cerca de un punto aproximado.
  2. Borra la boca de la cara (inpainting + textura clonada de la pepita).
  3. Guarda la cara sin boca y el recorte de la boca original (RGBA).
"""
import json, sys
import numpy as np, cv2
from PIL import Image

POSES = {  # centro aproximado de la boca en la imagen 1280x720
    'saludo': (625, 350), 'explicando': (630, 370), 'senalando': (645, 370),
    'festejando': (645, 387),
}

def detect_mouth(img_bgr, cx, cy, r=110):
    x0, y0 = cx - r, cy - r
    crop = img_bgr[y0:cy + r, x0:cx + r]
    hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
    b, g, rr = [crop[..., i].astype(int) for i in range(3)]
    dark = hsv[..., 2] < 95
    red = (rr > 150) & (g < 140) & (rr - g > 60) & (b < 150)
    m = (dark | red).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))   # saca líneas finas de facetas
    n, lab, stats, cent = cv2.connectedComponentsWithStats(m)
    # componente grande más cercana al centro
    best, bestd = None, 1e9
    for i in range(1, n):
        if stats[i, cv2.CC_STAT_AREA] < 400: continue
        d = np.hypot(cent[i][0] - r, cent[i][1] - r)
        if d < bestd: best, bestd = i, d
    mask = (lab == best).astype(np.uint8) * 255
    # recuperar el contorno negro fino y las comisuras cercanas que el 'open' borró
    near = cv2.dilate(mask, np.ones((19, 19), np.uint8)) > 0
    ys_, xs_ = np.where(mask > 0)
    near[:max(ys_.min() - 6, 0), :] = False   # no tocar los ojos
    mask = mask | ((dark | red) & near).astype(np.uint8) * 255
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    # rellenar agujeros
    ff = mask.copy(); h, w = ff.shape
    cv2.floodFill(ff, np.zeros((h + 2, w + 2), np.uint8), (0, 0), 255)
    mask = mask | cv2.bitwise_not(ff)
    full = np.zeros(img_bgr.shape[:2], np.uint8)
    full[y0:cy + r, x0:cx + r] = mask
    return full

def remove_mouth(img_bgr, mask):
    grow = cv2.dilate(mask, np.ones((11, 11), np.uint8))
    out = cv2.inpaint(img_bgr, grow, 9, cv2.INPAINT_TELEA)
    # textura: clonar un parche de pepita de debajo de la boca
    ys, xs = np.where(grow > 0)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    w, h = x1 - x0 + 1, y1 - y0 + 1
    src_y = y1 + 25  # parche justo debajo
    patch = img_bgr[src_y:src_y + h, x0:x0 + w].copy()
    pm = grow[y0:y1 + 1, x0:x1 + 1].copy()
    pm = cv2.erode(pm, np.ones((3, 3), np.uint8))
    center = (int(x0 + w / 2), int(y0 + h / 2))
    try:
        out = cv2.seamlessClone(patch, out, pm, center, cv2.NORMAL_CLONE)
    except cv2.error as e:
        print('seamlessClone falló, queda inpaint:', e)
    return out, (int(x0), int(y0), int(x1), int(y1))

def main(src_dir, out_dir):
    meta = {}
    for name, (cx, cy) in POSES.items():
        img = cv2.imread(f'{src_dir}/{name}.png')
        mask = detect_mouth(img, cx, cy)
        clean, bbox = remove_mouth(img, mask)
        cv2.imwrite(f'{out_dir}/{name}_sinboca.png', clean)
        ys, xs = np.where(mask > 0)
        mx0, mx1, my0, my1 = xs.min(), xs.max(), ys.min(), ys.max()
        # boca original con un borde suave para incluir el contorno negro
        soft = cv2.dilate(mask, np.ones((5, 5), np.uint8))
        rgba = cv2.cvtColor(img, cv2.COLOR_BGR2BGRA)
        rgba[..., 3] = cv2.GaussianBlur(soft, (3, 3), 0)
        pad = 4
        sprite = rgba[my0 - pad:my1 + pad + 1, mx0 - pad:mx1 + pad + 1]
        cv2.imwrite(f'{out_dir}/{name}_boca.png', sprite)
        # curva superior de la boca (para la boca cerrada)
        top = []
        for x in range(mx0, mx1 + 1, 2):
            col = np.where(mask[:, x] > 0)[0]
            if len(col): top.append((int(x), int(col.min())))
        meta[name] = {'mouth_bbox': [int(mx0 - pad), int(my0 - pad), int(mx1 + pad), int(my1 + pad)],
                      'top_curve': top, 'erase_bbox': bbox}
        print(name, 'boca', meta[name]['mouth_bbox'], 'area', int((mask > 0).sum()))
    json.dump(meta, open(f'{out_dir}/mouths.json', 'w'))

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
