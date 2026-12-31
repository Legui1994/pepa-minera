"""Convierte un carrusel (posts/ID.json) en un Reel vertical con Remotion, con los mismos textos, fondos y poses.
  python3 pipeline/carrusel_a_reel.py ID salida.mp4 [--laminas 1,3,7,8] [--anim CARPETA] [--fotos 20,60]   (--fotos: solo cuadros sueltos, para revisar)
Una lámina puede traer "reel": {"title": [...], "items": [...], "foco": 40} para acortar el texto. La música es la propia (banda.py)."""
import argparse, glob, json, os, re, shutil, subprocess, sys, tempfile
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.join(AQUI, '..'); REM = os.path.join(RAIZ, 'remotion'); PUB = os.path.join(REM, 'public')
sys.path.insert(0, AQUI)
FPS, PULSO = 24, 12
def parte(t, n=17):   # corta el título en renglones parejos
    L = ['']
    for w in t.split():
        if L[-1] and len(L[-1]) + len(w) + 1 > n: L.append('')
        L[-1] = (L[-1] + ' ' + w).strip()
    return L
def escena(s, anim):
    r = s.get('reel', {}); tipo = {'cover': 'tapa', 'timeline': 'fechas', 'cta': 'cierre'}.get(s['type'], 'puntos'); tapa = tipo == 'tapa'
    tit = r.get('title') or (s['title'] if isinstance(s['title'], list) else parte(s['title'])); tit = [('*' if '*' in t else '') + t.replace('*', '') for t in tit]
    if not any(t.startswith('*') for t in tit): tit[-1] = '*' + tit[-1]
    if 'items' in r: it = [x if isinstance(x, dict) else {'t': x} for x in r['items']]
    elif tipo == 'fechas': it = [{'t': e['title'], 'año': e['year'], 'ojo': bool(e.get('highlight'))} for e in s['events']]
    else: it = [{'t': b['text'], 'ojo': bool(b.get('warn'))} if isinstance(b, dict) else {'t': b} for b in s.get('bullets', [])][:3]
    t = 18
    for x in it: x['en'] = t; t += max(20, 7 * len(x['t'].split()))   # tiempo para leer cada renglón
    n = max(60, t + 18) if it else 72
    e = dict(tipo=tipo, cuadros=-(-n // 24) * 24, fondo=s.get('bg') or s['background'], pose=s['pose'], alto=r.get('alto', 660 if tapa else 640 if len(it) < 3 else 560), dx=r.get('dx', 0), foco=r.get('foco', 40), etiqueta=s['kicker'], titulo=tit, items=it, fuente=r.get('fuente', s.get('source')) if not tapa else None)
    if tapa: e['pildora'] = s['sub']; e['anim'] = len(anim) or None
    return {k: v for k, v in e.items() if v is not None}
def main():
    a = argparse.ArgumentParser(); a.add_argument('id'); a.add_argument('salida'); a.add_argument('--laminas'); a.add_argument('--anim'); a.add_argument('--fotos'); a = a.parse_args()
    P = json.load(open(f'{RAIZ}/posts/{a.id}.json')); S = P['slides']; S = [S[int(i) - 1] for i in a.laminas.split(',')] if a.laminas else S
    A = sorted(glob.glob(f'{a.anim}/est_a??.png')) if a.anim else []; E = [escena(s, A) for s in S]
    shutil.rmtree(PUB, ignore_errors=True)   # carpeta propia, se arma de nuevo cada vez
    for d in ('fondo', 'pose', 'anim'): os.makedirs(f'{PUB}/{d}')
    for e in E:
        shutil.copy(f"{RAIZ}/assets/backgrounds/{e['fondo']}.png", f'{PUB}/fondo/'); shutil.copy(f"{RAIZ}/assets/poses/{e['pose']}.png", f'{PUB}/pose/')
        if e.get('anim'):
            os.makedirs(f"{PUB}/anim/{e['pose']}", exist_ok=True); [shutil.copy(x, f"{PUB}/anim/{e['pose']}/{i:02d}.png") for i, x in enumerate(A)]
    T = tempfile.mkdtemp(); json.dump({'escenas': E}, open(f'{T}/g.json', 'w'), ensure_ascii=False); sal = os.path.abspath(a.salida); dur = sum(e['cuadros'] for e in E) / FPS
    base = ['node_modules/.bin/remotion', 'render', 'src/index.ts', 'Reel']; op = [f'--props={T}/g.json', '--browser-executable=/opt/pw-browsers/chromium', '--log=error', '--concurrency=4']
    if a.fotos: os.makedirs(sal, exist_ok=True); subprocess.run(base + [sal, f'--frames={a.fotos}', '--image-format=png'] + op, cwd=REM, check=True); return print(dur, 's')
    subprocess.run(base + [f'{T}/v.mp4', '--muted', '--codec=h264', '--crf=17'] + op, cwd=REM, check=True)
    import audio_reel as AR, banda
    ev, t = [], 0.
    for i, e in enumerate(E):
        if i: ev.append((t, 'whoosh'))
        ev += [(t + .12, 'tarjeta')] + [(t + x['en'] / FPS, 'pop') for x in e['items']] + ([(t + .6, 'campanita')] if e['tipo'] == 'cierre' else []); t += e['cuadros'] / FPS
    AR.guardar_wav(f'{T}/s.wav', banda.pista(ev, dur, fondos=[(0, E[0]['fondo'])])[0])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{T}/v.mp4', '-i', f'{T}/s.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-vf', 'scale=in_range=pc:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-color_range', 'tv', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', '-movflags', '+faststart', sal], check=True)
    shutil.rmtree(T); print(f'OK {sal} {dur} s')
if __name__ == '__main__': main()
