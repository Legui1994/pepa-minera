"""La bandita de Pepa: ragtime propio estilo dibujito de los años 30 + efectos y ambientes del banco assets/sfx (banco_sonidos.py).
A 120 pulsos por minuto cada pulso dura 12 cuadros justos (24 por segundo): los personajes respiran y saltan sobre la música.
  python3 pipeline/banda.py salida.wav 20        para escucharla sola"""
import os, subprocess, sys
from functools import lru_cache
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_reel as AR
SR, BPM, BEAT, SWING = AR.SR, 120, .5, .62; D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'sfx')
HAY = os.path.isdir(D)
@lru_cache(None)
def lee(n):   # devuelve la muestra pareja en volumen y el lugar exacto de su golpe
    x = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', f'{D}/{n}.ogg', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']), np.float32); a = np.abs(x); x = x / a.max(); return x, int(np.argmax(a > .45 * a.max()))
def tono(ins, m, k=1.):   # nota m: la muestra más cercana, corrida unos semitonos
    L = sorted(int(f.split('_')[1][:-4]) for f in os.listdir(D) if f.startswith(ins + '_')); b = min(L, key=lambda q: abs(q - m)); x, _ = lee(f'{ins}_{b}'); r = 2 ** ((m - b) / 12); i = np.arange(0, len(x) - 1, r); y = np.interp(i, np.arange(len(x)), x); n = min(len(y), int(k * SR)); y = y[:n].copy(); q = min(n, int(.03 * SR)); y[-q:] *= np.linspace(1, 0, q); return y
C = dict(G=(43, 50, [59, 62, 67]), E7=(40, 47, [56, 62, 64]), A7=(45, 40, [55, 61, 64]), D7=(38, 45, [54, 60, 66]), C=(48, 43, [55, 60, 64]), Cd=(49, 46, [55, 58, 64]), GD=(50, 43, [55, 59, 62]))
AC = 'G E7 A7 D7 G E7 A7/D7 G C Cd GD E7 A7 A7 D7 D7'.split()
# melodía: compás -> (pulso, nota, largo). El .62 es la corchea con swing.
MEL = {0: [(0, 79, 1), (1, 83, .6), (1.62, 86, 1), (3, 83, .6), (3.62, 79, .4)], 1: [(.62, 80, .4), (1, 83, .6), (1.62, 88, 1.3)], 2: [(0, 85, 1), (1, 81, .6), (1.62, 79, 1), (3, 81, 1)], 3: [(.62, 78, .4), (1, 81, .6), (1.62, 84, 1.3)],
       4: [(0, 83, 1), (1, 86, .6), (1.62, 91, 1), (3, 86, .6), (3.62, 83, .4)], 5: [(.62, 80, .4), (1, 83, .6), (1.62, 88, 1.3)], 6: [(0, 85, .6), (.62, 81, .4), (1, 79, 1), (2, 78, .6), (2.62, 81, .4), (3, 84, 1)], 7: [(0, 83, .6), (.62, 79, 1.2), (2, 86, .5), (3, 91, .5)]}
def musica(dur, rng):
    n = int(np.ceil(dur * SR)); b = np.zeros((n, 2)); fin = max(4, int((dur - 1.6) / BEAT)); p = lambda x, t, g, z=0.: AR._add(b, x, t + rng.normal(0, .003) if t > .05 else t, g * rng.uniform(.92, 1.06), z)
    for q in range(fin):
        c, j = divmod(q, 4); a = AC[c % 16].split('/'); r, v, ac = C[a[-1] if j >= 2 else a[0]]; t = q * BEAT
        if j in (0, 2): m = r if j == 0 or len(a) > 1 else v; p(AR.bajo(AR.NOTE(m), .42), t, .50); p(tono('pizz', m + 12, .5), t, .22, -.1); p(lee('bat_bombo')[0], t, .22)
        else: [p(tono('piano', x, .20), t, .17, -.3) for x in ac]; [p(tono('banjo', x + 12 if x < 57 else x, .22), t + .006 * k, .12, .35) for k, x in enumerate(ac)]; p(lee('bat_escobilla')[0], t, .20, .1)
        p(lee('bat_escobilla')[0], t + SWING * BEAT, .07, .15)
        if c % 16 >= 8:   # segunda parte: el banjo arpegia y el xilofón contesta
            for k, d in enumerate((0, SWING)): p(tono('banjo', ac[(q * 2 + k) % 3] + 12, .3), t + d * BEAT, .15, .3)
            if c % 2 and j == 3: [p(tono('xilo', ac[k] + 24, .3), t + k * BEAT / 3, .13, -.25) for k in range(3)]
        elif j == 0: [p(tono('xilo', m, .3 + l * .3), t + d * BEAT, .23, -.15) for d, m, l in MEL[c % 8] if q + d < fin - .2]
        if c % 8 == 7 and j == 1: p(lee('bat_madera')[0], t + SWING * BEAT, .10, .3); p(lee('bat_madera')[0], t + BEAT, .13, .3)
    t = fin * BEAT; [p(tono('piano', x, 1.3), t, .2, -.2) for x in (55, 59, 62, 67)]; p(AR.bajo(AR.NOTE(43), .9), t, .5); p(tono('xilo', 91, .4), t, .2); p(lee('bat_plato')[0], t, .06); return b
AMB = dict(viento='viento zonda',   # viento solo si la historia habla de viento: lo pidió Legui
     plaza='plaza parque barrilete campo finca vin', arroyo='rio dique laguna agua', taller='taller planta fabrica tren camion sondeo pozos oleoducto voladura', calle='calle avenida vereda ciudad centro obelisco ruta', interior='oficina living casa cocina aula sala banco hotel escritorio')
def ambiente(n): return next((k for k, v in AMB.items() if any(w in n.lower() for w in v.split())), None)   # sin ambiente propio: queda la música
# tipo de evento -> (muestra, volumen, paneo)
EV = dict(whoosh=('whoosh_suave', .42, 0), pop=('cartel', .42, 0), pop_globo=('cartel', .4, .2), tarjeta=('tarjeta', .55, 0), pagina=('pagina', .4, 0), tic=('tic', .20, -.15), boing=('resorte', .26, .1), boing_baja=('resorte', .18, .2), caida=('caida', .62, 0), sello=('sello', .5, -.1), moneda=('moneda', .32, .1), caja=('caja', .38, .1), lapiz=('lapiz', .3, 0), campanita=('campanita', .28, .1),
          martillo=('martillo', .3, .1), roca=('roca', .5, 0), camion=('camion', .25, 0), cohete=('explosion', .5, .15), explosion=('explosion', .6, 0), error=('error', .4, 0), logro=('logro', .32, 0), fanfarria=('fanfarria', .34, 0), aplauso=('aplauso', .3, 0), redoble=('redoble', .3, 0), maquina=('maquina', .35, 0))
def pista(eventos, dur, seed=7, con_musica=True, fondos=()):
    """Igual que audio_reel.pista, con la banda y el banco. fondos: [(segundo, nombre)] para el ambiente. El golpe de cada sonido cae en el cuadro pedido."""
    rng = np.random.default_rng(seed); n = int(np.ceil(dur * SR)); mus = musica(dur, rng) if con_musica else np.zeros((n, 2)); fx = np.zeros((n, 2)); am = np.zeros(n)
    for i, (t, nom) in enumerate(fondos):
        if not ambiente(nom): continue
        x, _ = lee('amb_' + ambiente(nom)); a, b = int(t * SR), int((fondos[i + 1][0] if i + 1 < len(fondos) else dur) * SR); b = min(n, b); m = b - a
        if m < SR // 4: continue
        x = x / (np.sqrt((x ** 2).mean()) + 1e-9) * .035; y = np.resize(x, m).copy(); q = min(m // 2, int(.25 * SR)); y[:q] *= np.linspace(0, 1, q); y[-q:] *= np.linspace(1, 0, q); am[a:b] += y
    for t, tipo in sorted(eventos, key=lambda e: e[0]): w, g, z = EV[tipo]; x, i = lee(w); AR._add(fx, x, round(t * 24) / 24 - i / SR, g * rng.uniform(.9, 1.05), z)
    mix = .50 * mus + fx + am[:, None]; f = int(.3 * SR); mix[-f:] *= np.linspace(1, 0, f)[:, None]; return (mix / max(1., np.abs(mix).max() / .89)).astype(np.float32), mus, fx
if __name__ == '__main__': d = float(sys.argv[2]); AR.guardar_wav(sys.argv[1], pista([(4, 'whoosh'), (6, 'tarjeta'), (8, 'boing'), (8.5, 'caida'), (10, 'moneda')], d, fondos=[(0, 'puna')])[0])
