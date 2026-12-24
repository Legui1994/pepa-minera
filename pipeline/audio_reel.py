"""Audio para los videos de Pepa, armado en código: música de fondo y efectos sincronizados.

Todo se sintetiza con numpy (sin samples ni pistas de terceros), así que no hay problemas de derechos
ni gasta créditos. reel_animado.py le pasa la lista de eventos (cuándo aparece cada cosa) y la duración.

  - Música: loop alegre a 108 BPM (Sol–Re–Mim–Do), con marimba, bajo, bombo, aplauso suave y hi-hat.
  - Efectos: «whoosh» al pasar de lámina, «pop» en títulos, cifras y globos, «tic» suave en cada renglón,
    «boing» cuando entra Pepa y un golpe de sello en la tapa.

Uso suelto (para probar): python3 pipeline/audio_reel.py salida.wav 20
"""
import sys, wave

import numpy as np

SR = 44100
BPM = 108
BEAT = 60 / BPM
# Sol mayor: I–V–vi–IV, un compás por acorde (fundamental en Hz y notas del arpegio)
NOTE = lambda m: 440.0 * 2 ** ((m - 69) / 12)
CHORDS = [(43, [55, 59, 62, 67]), (38, [54, 57, 62, 66]), (40, [52, 55, 59, 64]), (36, [52, 55, 60, 64])]


def _env(n, attack=0.004, decay=0.2):
    t = np.arange(n) / SR
    return np.minimum(1, t / attack) * np.exp(-t / decay)


def _bandnoise(n, lo, hi, rng):
    """Ruido blanco filtrado por FFT entre lo y hi Hz."""
    x = rng.standard_normal(n)
    X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    y = np.fft.irfft(X, n)
    return y / (np.abs(y).max() + 1e-9)


def _add(buf, x, t, gain=1.0, pan=0.0):
    """Suma x (mono) en el segundo t, con paneo -1 (izq) a 1 (der)."""
    i = int(round(t * SR))
    if i >= len(buf) or i + len(x) <= 0: return
    if i < 0: x = x[-i:]; i = 0
    x = x[:len(buf) - i] * gain
    buf[i:i + len(x), 0] += x * np.sqrt(0.5 * (1 - pan))
    buf[i:i + len(x), 1] += x * np.sqrt(0.5 * (1 + pan))


# --- instrumentos ---
def marimba(f, dur=0.35):
    n = int(dur * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t / 0.05)) * _env(n, 0.002, 0.16)


def bajo(f, dur=0.5):
    n = int(dur * SR); t = np.arange(n) / SR
    x = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t)
    return np.tanh(1.6 * x) * _env(n, 0.006, 0.28)


def bombo():
    n = int(0.22 * SR); t = np.arange(n) / SR
    f = 50 + 110 * np.exp(-t / 0.03)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.001, 0.09)


def aplauso(rng):
    n = int(0.16 * SR)
    return _bandnoise(n, 900, 5000, rng) * _env(n, 0.002, 0.045)


def hihat(rng):
    n = int(0.05 * SR)
    return _bandnoise(n, 7000, 16000, rng) * _env(n, 0.001, 0.012)


# --- efectos ---
def whoosh(rng, dur=0.36):
    n = int(dur * SR); t = np.arange(n) / SR
    x = np.zeros(n); parts = 6
    for k in range(parts):        # barrido de graves a agudos: el ruido «pasa»
        lo = 300 * 2 ** (k * 0.7); seg = _bandnoise(n, lo, lo * 3, rng)
        w = np.exp(-((t / dur - (k + 0.5) / parts) ** 2) / 0.02)
        x += seg * w
    return x / (np.abs(x).max() + 1e-9) * np.sin(np.pi * t / dur) ** 1.5


def pop(f0=820, dur=0.09):
    n = int(dur * SR); t = np.arange(n) / SR
    f = f0 * (1 + 0.9 * np.exp(-t / 0.012))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.001, 0.03)


def tic(f0=1900):
    n = int(0.035 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * f0 * t) * _env(n, 0.0005, 0.007)


def boing(subida=True, dur=0.38):
    n = int(dur * SR); t = np.arange(n) / SR
    base = 220 + 260 * (t / dur if subida else 1 - t / dur)
    f = base * (1 + 0.06 * np.sin(2 * np.pi * 18 * t))      # vibrato de resorte
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.25 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    return x * _env(n, 0.004, 0.16)


def sello(rng):
    n = int(0.25 * SR); t = np.arange(n) / SR
    golpe = np.sin(2 * np.pi * np.cumsum(90 + 80 * np.exp(-t / 0.02)) / SR) * _env(n, 0.001, 0.07)
    return golpe + 0.5 * _bandnoise(n, 1500, 6000, rng) * _env(n, 0.0005, 0.012)


def acorde_final(dur=1.6):
    x = np.zeros(int(dur * SR))
    for m in (55, 59, 62, 67, 71):
        y = marimba(NOTE(m), dur); x[:len(y)] += y
    y = bajo(NOTE(31), dur); x[:len(y)] += y
    return x * _env(len(x), 0.002, 0.6)


def musica(buf, dur, rng, fin=True):
    """Loop de fondo hasta dur; el último compás cierra con un acorde."""
    compas = 4 * BEAT; k = 0
    while k * compas < dur - 0.6:
        t0 = k * compas
        raiz, notas = CHORDS[k % 4]
        for b in range(4):
            tb = t0 + b * BEAT
            if tb >= dur - 0.6: break
            _add(buf, bajo(NOTE(raiz)), tb, 0.55 if b in (0, 2) else 0.32)
            if b in (0, 2): _add(buf, bombo(), tb, 0.5)
            if b in (1, 3): _add(buf, aplauso(rng), tb, 0.22, pan=-0.1)
            _add(buf, hihat(rng), tb + BEAT / 2, 0.12, pan=0.35)
            for e in range(2):        # arpegio en corcheas: sube en la primera mitad, baja en la segunda
                idx = (b * 2 + e) % 8; idx = idx if idx < 4 else 7 - idx
                _add(buf, marimba(NOTE(notas[idx] + 12)), tb + e * BEAT / 2, 0.24, pan=-0.25 + 0.15 * idx)
        k += 1
    if fin:
        _add(buf, acorde_final(), max(0, dur - 1.7), 0.38)


def pista(eventos, dur, seed=7, con_musica=True):
    """eventos: lista de (segundo, tipo) con tipo en whoosh, pop, tic, boing, boing_baja, sello.
    Devuelve audio estéreo float32 (n, 2) normalizado a -1 dBFS."""
    rng = np.random.default_rng(seed)
    n = int(np.ceil(dur * SR)); mus = np.zeros((n, 2)); fx = np.zeros((n, 2))
    if con_musica: musica(mus, dur, rng)
    for t, tipo in sorted(eventos):
        if tipo == 'whoosh': _add(fx, whoosh(rng), t - 0.05, 0.55)
        elif tipo == 'pop': _add(fx, pop(), t, 0.55)
        elif tipo == 'pop_globo': _add(fx, pop(1050), t, 0.5, pan=0.2)
        elif tipo == 'tic': _add(fx, tic(1700 + rng.integers(0, 400)), t, 0.3, pan=-0.15)
        elif tipo == 'boing': _add(fx, boing(True), t, 0.42, pan=0.25)
        elif tipo == 'boing_baja': _add(fx, boing(False), t, 0.35, pan=0.25)
        elif tipo == 'cohete':   # estallido lejano y suave, para no asustar a nadie
            m = int(.9 * SR); u = np.arange(m) / SR; _add(fx, .8 * np.sin(2 * np.pi * np.cumsum(48 + 60 * np.exp(-u / .04)) / SR) * _env(m, .003, .16) + .35 * _bandnoise(m, 300, 1800, rng) * _env(m, .004, .22), t, 0.55, pan=0.15)
        elif tipo == 'sello': _add(fx, sello(rng), t, 0.7, pan=-0.3)
    # la música va abajo de los efectos; fundido al final
    mix = 0.34 * mus + fx
    fade = int(0.4 * SR); mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
    return (mix / (np.abs(mix).max() + 1e-9) * 0.89).astype(np.float32)


def guardar_wav(path, audio):
    a = (np.clip(audio, -1, 1) * 32767).astype('<i2')
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(a.tobytes())


if __name__ == '__main__':
    out, dur = sys.argv[1], float(sys.argv[2])
    ev = [(0.1, 'boing'), (0.55, 'sello')] + [(3 + 4 * k, 'whoosh') for k in range(int(dur // 4))]
    ev += [(3.3 + 4 * k + 0.3 * j, 'tic') for k in range(int(dur // 4)) for j in range(4)]
    guardar_wav(out, pista(ev, dur))
    print(out)
