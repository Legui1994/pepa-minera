"""Fondo pueblo_carteles: calle de pueblo con cordillera y un poste con los cuatro departamentos."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
import navidad as N, fondos_dic25 as F
from fondos_dic25 import INK, CR, W, H, pol, rr, el, ln
from fondos_oficios import tx, RO, TE, AM, AZ
def flecha(d, y, t, c, der, w=360, h=92, cx=250):
    a, b = cx - w / 2, cx + w / 2; s = 1 if der else -1; x0, x1 = (a, b) if der else (b, a)
    pol(d, [(x0, y - h / 2), (x1, y - h / 2), (x1 + s * 48, y), (x1, y + h / 2), (x0, y + h / 2), (x0 + s * 18, y)], c, 8)
    ln(d, [(x0 + s * 30, y - h / 2 + 13), (x1 - s * 8, y - h / 2 + 13)], tuple(min(255, v + 38) for v in c), 5); tx(d, cx + s * 14, y + 3, t, 44, CR)
def pueblo():
    b = Image.open(N.R + 'assets/backgrounds/runa_vereda.png').convert('RGBA').resize((W, H), Image.LANCZOS) if hasattr(N, 'R') else Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../assets/backgrounds/runa_vereda.png')).convert('RGBA').resize((W, H), Image.LANCZOS)
    L, d = F.capa(); el(d, 262, 1306, 120, 20, (40, 34, 60, 120), 0); rr(d, 234, 770, 268, 1300, 6, (150, 96, 54), 8); ln(d, [(244, 790), (244, 1290)], (186, 128, 78), 6); el(d, 251, 768, 24, 18, AM, 7)
    pol(d, [(196, 1312), (214, 1278), (250, 1290), (292, 1274), (312, 1312)], (150, 138, 126), 7)
    for y, t, c, s in ((834, 'CALINGASTA', TE, 0), (938, 'IGLESIA', RO, 1), (1042, 'JÁCHAL', (34, 92, 150), 0), (1146, 'SARMIENTO', (196, 112, 30), 1)): flecha(d, y, t, c, s)
    F.pegar(b, L); N.grano(b, 'pueblo_carteles')
if __name__ == '__main__': pueblo()
