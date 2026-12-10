"""Revisa clips de Google Flow (Veo): dónde empieza y termina la voz, y si Pepa quedó cortada.

Uso: python3 pipeline/revisar_clips.py clip1.mp4 [clip2.mp4 ...]

Mide el volumen cada 1/8 de segundo. El ruido del río es lo más bajo y la voz lo más alto;
si los últimos 0,25 s suenan como voz, el clip termina con Pepa hablando (cortado).
Es una estimación: conviene escuchar los que den "CORTADO".
"""
import subprocess, sys
import numpy as np

SR, STEP = 16000, 0.125


def niveles(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'],
                         check=True, capture_output=True).stdout
    a = np.frombuffer(raw, dtype=np.int16).astype(float) / 32768
    n = int(SR * STEP)
    return np.array([20 * np.log10(np.sqrt(np.mean(a[k:k + n] ** 2)) + 1e-9) for k in range(0, len(a) - n + 1, n)])


def revisar(path):
    e = niveles(path)
    ruido, voz = np.percentile(e, 10), np.percentile(e, 90)
    umbral = ruido + 0.6 * (voz - ruido)
    habla = np.where(e > umbral)[0]
    if voz - ruido < 8 or not len(habla):
        return f'{path}: no se distingue voz'
    ini, fin = habla[0] * STEP, (habla[-1] + 1) * STEP
    dur = len(e) * STEP
    cola = e[-2:].mean()
    cortado = cola > umbral - 2
    estado = 'CORTADO (termina hablando)' if cortado else f'completo (sobran {dur - fin:.2f} s)'
    return f'{path}: voz de {ini:.2f} a {fin:.2f} s de {dur:.2f} s → {estado}'


if __name__ == '__main__':
    for p in sys.argv[1:]:
        print(revisar(p))
