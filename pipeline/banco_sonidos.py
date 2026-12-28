"""Banco de sonidos de Pepa: se genera UNA vez con earshot (MIT, github.com/Leonxlnx/earshot) y queda en assets/sfx/.
Los videos solo leen esos archivos: earshot no hace falta para renderizar. Corre local, sin internet, sin claves y sin créditos.
  python3 pipeline/banco_sonidos.py /ruta/a/earshot            genera lo que falte
earshot revisado e instalado desde el commit 613c867: pip install "earshot @ git+https://github.com/Leonxlnx/earshot@613c86743cc912c1dbbbf7a8c54ac472184b5b05" """
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'sfx')
FX = dict(cartel='pop/soft', tarjeta='paper/card', pagina='page/turn', whoosh='whoosh/fast', whoosh_suave='whoosh/soft', resorte='jump/spring', caida='land/dirt', sello='gavel/strike', moneda='coin/drop', caja='cash_register/open', lapiz='pencil/write', campanita='bell/desk',
          martillo='anvil/strike', roca='break/rock', camion='truck/reverse', explosion='explosion/distant', error='error/knock', logro='success/triad', fanfarria='win/fanfare', aplauso='applause/audience', tic='note/wood_block', redoble='drum/roll', maquina='typewriter/key')
AMB = dict(amb_viento='wind/mountain', amb_calle='city/street', amb_interior='room_tone/quiet', amb_plaza='forest/morning', amb_taller='factory/workshop', amb_arroyo='stream/brook')
NOTAS = dict(piano=('note/grand_piano', [48, 51, 54, 57, 60, 63, 66, 69]), banjo=('note/banjo', [55, 58, 61, 64, 67, 70, 73]), xilo=('note/xylophone', [67, 70, 73, 76, 79, 82, 85, 88]), pizz=('note/pizzicato', [48, 51, 54]))
BAT = dict(bat_bombo='kick/soft', bat_escobilla='snare/brush', bat_madera='clave/click', bat_plato='crash/bright')
def pedido():
    L = [(n, s, []) for n, s in {**FX, **BAT}.items()] + [(n, s, ['--dur', '12']) for n, s in AMB.items()]
    for n, (s, M) in NOTAS.items(): L += [(f'{n}_{m}', s, ['--pitch', f'{440 * 2 ** ((m - 69) / 12):.2f}', '--dur', '1.4']) for m in M]
    return L
def hace(x):
    n, s, extra = x; o = os.path.join(D, n + '.ogg')
    if os.path.exists(o): return f'= {n}'
    r = subprocess.run([sys.argv[1], 'make', '--sound', s, '--seed', '7', '-o', o, *extra], capture_output=True, text=True, env={**os.environ, 'EARSHOT_OFFLINE': '1'}); return ((r.stdout or '') + (r.stderr or '')).strip().split('\n')[0][:150] if os.path.exists(o) else f'FALLO {n}: {(r.stderr or r.stdout)[:160]}'
if __name__ == '__main__':
    os.makedirs(D, exist_ok=True)
    with ThreadPoolExecutor(4) as p: print('\n'.join(p.map(hace, pedido())))
