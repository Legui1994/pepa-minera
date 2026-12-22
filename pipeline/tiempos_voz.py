"""Tiempos de cada palabra de una voz, sin créditos (faster-whisper). El texto que se muestra es siempre el del guion.
Uso: python3 pipeline/tiempos_voz.py voz.wav guion.txt salida_words.json   (pip install faster-whisper)"""
import json, sys, re, difflib, subprocess
import numpy as np
from faster_whisper import WhisperModel
wav, guion, out = sys.argv[1:4]; T = open(guion).read(); t = T.split()
n = lambda x: re.sub(r'\W', '', x.lower())
pcm = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', wav, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'])
s, _ = WhisperModel('small', device='cpu', compute_type='int8').transcribe(np.frombuffer(pcm, np.float32), language='es', word_timestamps=True)
w = [(x.word.strip(), float(x.start), float(x.end)) for g in s for x in g.words]
R = [None] * len(t)
for op, a0, a1, b0, b1 in difflib.SequenceMatcher(None, [n(x[0]) for x in w], [n(x) for x in t], autojunk=False).get_opcodes():
    if b1 == b0: continue
    if a1 > a0:   # reparte el tramo oído entre las palabras del guion
        i0, i1 = w[a0][1], w[a1 - 1][2]
        for k in range(b1 - b0):
            R[b0 + k] = (w[a0 + k][1], w[a0 + k][2]) if op == 'equal' else (i0 + (i1 - i0) * k / (b1 - b0), i0 + (i1 - i0) * (k + 1) / (b1 - b0))
    if op != 'equal': print(op, [x[0] for x in w[a0:a1]], '→', t[b0:b1])
for k in range(len(R)):
    if R[k] is None: p = R[k - 1][1] if k else 0.0; R[k] = (p, p + .12)
json.dump({'words': [dict(text=x, start=round(a, 3), end=round(b, 3)) for x, (a, b) in zip(t, R)]}, open(out, 'w'), ensure_ascii=False)
print(' '.join(f'{x}[{a:.2f}]' for x, (a, b) in zip(t, R)))
