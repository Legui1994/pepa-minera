"""Fondos verticales (1080x1920) para el video de la Libreta: living_casa y oficina_anses."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import navidad as N, carousel as K
from fondos_dic25 import B, INK, CR, S, q, pol, rr, el, ln, brillo
W, H = 1080, 1920
def capa(): L = Image.new('RGBA', (W * S, H * S)); return L, ImageDraw.Draw(L)
def pegar(im, L): im.alpha_composite(L.resize((W, H), Image.LANCZOS))
def tx(d, x, y, t, k, c): d.text((x * S, y * S), t, font=ImageFont.truetype(K.FONTDIR + 'Inter-Black.otf', k * S), fill=c, anchor='mm')
def piso(d, y, c, c2):
    d.rectangle([0, y * S, W * S, H * S], fill=c); [ln(d, [(540 + i * 90, y), (540 + i * 260, H + 10)], c2, 5) for i in range(-12, 13)]; [ln(d, [(0, y + h), (W, y + h)], c2, 5) for h in (52, 130, 246, 400)]; ln(d, [(0, y), (W, y)], INK, 7)
def living():
    b = Image.new('RGBA', (W, H), (232, 190, 128, 255)); L, d = capa()
    for x in range(0, W, 120): d.rectangle([x * S, 0, (x + 60) * S, 1330 * S], fill=(238, 200, 142))
    d.rectangle([0, 1130 * S, W * S, 1330 * S], fill=(168, 108, 68)); ln(d, [(0, 1130), (W, 1130)], INK, 22); ln(d, [(0, 1130), (W, 1130)], CR, 12); [ln(d, [(x, 1142), (x, 1330)], (124, 76, 48), 5) for x in range(60, W, 120)]
    piso(d, 1330, (190, 128, 80), (142, 90, 56)); el(d, 540, 1520, 500, 96, (44, 128, 124), 7); el(d, 540, 1520, 440, 74, (244, 196, 90), 5); el(d, 540, 1520, 410, 64, (44, 128, 124), 4)
    pegar(b, L); v = Image.open(B + 'runa_vereda.png').convert('RGB'); k = 380 / 1000; w = v.resize((round(v.width * .42), round(v.height * .42)), Image.LANCZOS); w = w.crop((max(0, (w.width - 330) // 2), 40, max(0, (w.width - 330) // 2) + 330, 440)); b.paste(w, (90, 640)); L, d = capa()
    for P in ([(90, 640), (420, 640), (420, 1040), (90, 1040), (90, 640), (420, 640)], [(255, 640), (255, 1040)], [(90, 840), (420, 840)]): ln(d, P, INK, 26); ln(d, P, CR, 14)
    ln(d, [(56, 616), (454, 616)], INK, 16); pol(d, [(62, 620), (170, 620), (120, 830), (62, 1000)], (206, 62, 48)); pol(d, [(448, 620), (340, 620), (390, 830), (448, 1000)], (206, 62, 48)); rr(d, 70, 1046, 440, 1078, 6, CR)
    rr(d, 650, 660, 990, 890, 8, (176, 116, 62), 7); rr(d, 674, 684, 966, 866, 4, (132, 194, 204), 5)   # foto de familia
    for x, r, c, pe in ((740, 34, (206, 62, 48), (70, 42, 32)), (820, 38, (44, 128, 124), (40, 28, 26)), (896, 28, (244, 190, 70), (120, 70, 40))): rr(d, x - r - 6, 812, x + r + 6, 864, 16, c, 5); el(d, x, 782, r, r, (224, 170, 128), 5); d.pieslice([(x - r) * S, (782 - r) * S, (x + r) * S, (782 + r) * S], 185, 355, fill=pe, outline=INK, width=4 * S); [el(d, x + o, 788, 3, 4, INK, 0) for o in (-10, 10)]; d.arc([(x - 10) * S, 788 * S, (x + 10) * S, 804 * S], 20, 160, fill=INK, width=4 * S)
    rr(d, 900, 1180, 1010, 1330, 14, (206, 110, 60), 7); [pol(d, [(955, 1186), (955 + a, 1080 + e), (955 + a * 1.5, 1010 + e), (955 + a * .7, 1050 + e)], (74, 134, 72), 5) for a, e in ((-60, 30), (-26, -20), (22, -30), (52, 20))]
    pegar(b, L); N.grano(b, 'living_casa')
def oficina():
    v = Image.open(B + 'runa_vereda.png').convert('RGB'); k = 1920 / v.height; v = v.resize((round(v.width * k), 1920), Image.LANCZOS); x = (v.width - W) // 2; b = v.crop((x, 0, x + W, H)).convert('RGBA'); L, d = capa(); MU, SO, AZ = (240, 218, 176), (206, 176, 130), (40, 104, 156)
    rr(d, -40, 640, 1120, 1420, 4, MU, 8); pol(d, [(-40, 640), (1120, 640), (1120, 580), (-40, 580)], SO, 8); d.rectangle([0, 1300 * S, W * S, 1416 * S], fill=(186, 140, 100)); ln(d, [(0, 1300), (W, 1300)], INK, 6)
    rr(d, 210, 668, 870, 800, 16, AZ, 8); tx(d, 540, 735, 'ANSES', 104, CR)
    for x0 in (60, 780):
        rr(d, x0, 880, x0 + 240, 1190, 6, (108, 164, 178), 8); pol(d, [(x0 + 24, 1170), (x0 + 130, 900), (x0 + 176, 900), (x0 + 70, 1170)], (164, 206, 208), 0); ln(d, [(x0 + 120, 884), (x0 + 120, 1186)], INK, 9); rr(d, x0 - 16, 1190, x0 + 256, 1222, 4, SO, 6)
        for j in range(5): w = 272 / 5; pol(d, [(x0 - 16 + j * w, 850), (x0 - 16 + (j + 1) * w, 850), (x0 - 24 + (j + 1) * w * 1.03, 926), (x0 - 24 + j * w * 1.03, 926)], (AZ, CR)[j % 2], 5)
    rr(d, 390, 870, 690, 1416, 6, (150, 92, 56), 8); [rr(d, a, 900, a + 116, 1396, 4, (108, 164, 178), 6) or pol(d, [(a + 12, 1180), (a + 70, 930), (a + 100, 930), (a + 42, 1180)], (164, 206, 208), 0) for a in (412, 552)]; [rr(d, a, 1140, a + 14, 1230, 6, (244, 196, 80), 4) for a in (510, 556)]
    d.rectangle([0, 1420 * S, W * S, 1600 * S], fill=(214, 198, 168)); [ln(d, [(540 + (x - 540) * .8, 1420), (x, 1600)], (164, 144, 116), 5) for x in range(-180, 1400, 180)]; ln(d, [(0, 1420), (W, 1420)], INK, 7); ln(d, [(0, 1500), (W, 1500)], (164, 144, 116), 5); rr(d, -20, 1600, 1100, 1636, 2, (176, 160, 136), 7)
    pegar(b, L); N.grano(b, 'oficina_anses')
if __name__ == '__main__': living(); oficina()
