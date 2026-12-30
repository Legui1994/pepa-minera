"""Tapa de carrusel que se mueve: python3 pipeline/tapa_animada.py POST_ID CARPETA_CUADROS salida.mp4 [vueltas]
Los cuadros (est_a00 … est_a47, ciclo de 2 s) salen de pepa_estudia.py CARPETA anima0..3 780."""
import json, subprocess, sys, glob
import numpy as np
from PIL import Image
import carousel as C
i, d, sal = sys.argv[1:4]; n = int(sys.argv[4]) if len(sys.argv) > 4 else 3; W, H = C.W, C.H
s = json.load(open(C.P(f'posts/{i}.json')))['slides'][0]; fijo = Image.open(C.P(f"assets/poses/{s['pose']}.png")); b = fijo.getbbox(); L = sorted(glob.glob(d + '/est_a??.png')); assert len(L) == 48, len(L)
k = s['pose_height'] / (b[3] - b[1]); w = round((b[2] - b[0]) * k); x = (W - w) // 2 + s.get('pose_dx', 150) - round(b[0] * k); y = H - s['pose_height'] - 30 - round(b[1] * k); tam = (round(fijo.width * k), round(fijo.height * k))
C.CTX.update(measure=False, bg=None, panel=None, grade=None); base = C.slide_cover({**s, 'pose': None}, 1, 1); F = []
for f in L:
    im = base.copy(); p = Image.new('RGBA', (W, H)); m = Image.open(f).convert('RGBA').resize(tam, Image.LANCZOS); p.paste(m, (x, y)); C.shadowed(im, p, (0, 0), blur=18, alpha=110); F.append(np.asarray(im.convert('RGB')).tobytes())
q = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', sal], stdin=subprocess.PIPE)
for _ in range(n): [q.stdin.write(f) for f in F]
q.stdin.close(); sys.exit(q.wait())
