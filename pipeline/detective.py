"""Detective de números: lee metricas/publicaciones.csv y dice qué temas, formatos y horarios rinden en cada red.
  python3 pipeline/detective.py            muestra el informe
  python3 pipeline/detective.py libro.xlsx guarda además la planilla
Cada fila es UNA captura de UNA publicación. Lo que no se ve en la captura queda vacío: vacío no es cero."""
import csv, os, statistics as st, sys
from collections import defaultdict
from datetime import datetime
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'metricas')
NUM = 'vistas me_gusta comentarios guardados compartidos seguidores_nuevos'.split()
MIN = 3   # con menos publicaciones, es solo una pista
def lee(p):
    with open(p, encoding='utf-8') as f: R = list(csv.DictReader(f))
    for i, r in enumerate(R, 2):
        if None in r or None in r.values(): raise SystemExit(f'{os.path.basename(p)}, fila {i}: sobran o faltan columnas')
        for k in NUM:
            if k in r: r[k] = int(r[k]) if r[k].strip() else None
    return R
def ultimas(R):   # la captura más nueva de cada publicación en cada red
    U = {}
    for r in R:
        k = (r['red'], r['id'])
        if k not in U or r['captura'] >= U[k]['captura']: U[k] = r
    return [r for r in U.values() if r['vistas'] is not None and horas(r) >= 24]
def horas(r):
    if not r['publicado']: return float('inf')   # sin fecha: se cuenta igual, la nota lo aclara
    f = lambda s, d: datetime.fromisoformat(s if 'T' in s else s + d)
    return (f(r['captura'], 'T23:59') - f(r['publicado'], 'T00:00')).total_seconds() / 3600
def grupo(R, k):
    G = defaultdict(list)
    for r in R:
        v = k(r)
        if v: G[v].append(r)
    F = []
    for v, L in G.items():
        V = [r['vistas'] for r in L]; f = dict(grupo=v, publicaciones=len(L), mediana=round(st.median(V)), mejor=max(V))
        for c in ('guardados', 'compartidos', 'seguidores_nuevos'):
            X = [r for r in L if r[c] is not None and r['vistas']]; s = sum(r['vistas'] for r in X); f[c + '_por_1000'] = round(1000 * sum(r[c] for r in X) / s, 1) if s else None
        F.append(f)
    return sorted(F, key=lambda f: (-(f['publicaciones'] >= MIN), -f['mediana']))
def franja(r):
    if 'T' not in r['publicado']: return None
    h = datetime.fromisoformat(r['publicado']).hour; return 'mañana (6 a 12)' if 6 <= h < 12 else 'siesta (12 a 17)' if 12 <= h < 17 else 'tarde (17 a 20)' if 17 <= h < 20 else 'noche (20 a 6)'
CORTES = [('Tema', lambda r: r['tema']), ('Formato', lambda r: r['formato']), ('Quién aparece', lambda r: r['protagonista']), ('Horario', franja)]
def cuentas(C):
    G = defaultdict(list); S = []
    for r in C: G[r['red']].append(r)
    for red, L in G.items():
        L.sort(key=lambda r: r['captura']); a, b = L[0], L[-1]; d = (datetime.fromisoformat(b['captura'][:10]) - datetime.fromisoformat(a['captura'][:10])).days
        n = int(b['seguidores']) - int(a['seguidores']); S.append(f"{red}: {b['seguidores']} seguidores al {b['captura'][:10]}" + (f', {n:+d} en {d} días ({n / d:.1f} por día)' if d else ' (una sola captura)'))
    return S
def informe(R, C):
    U = ultimas(R); L = ['# Detective de números', '', *cuentas(C), '']
    for red in sorted({r['red'] for r in U}):
        X = [r for r in U if r['red'] == red]; L += [f'## {red} · {len(X)} publicaciones con un día o más', '']
        for n, k in CORTES:
            F = grupo(X, k)
            if not F: L += [f'**{n}:** falta el dato.', '']; continue
            L += [f'| {n} | Publicaciones | Mediana de vistas | Mejor | Guardados /1000 | Compartidos /1000 | Seguidores /1000 |', '|---|---|---|---|---|---|---|']
            L += ['| ' + ' | '.join([f['grupo'] + ('' if f['publicaciones'] >= MIN else ' (pista)'), *[('sin dato' if f[c] is None else str(f[c])) for c in ('publicaciones', 'mediana', 'mejor', 'guardados_por_1000', 'compartidos_por_1000', 'seguidores_nuevos_por_1000')]]) + ' |' for f in F] + ['']
        L += ['**Las 5 más vistas:** ' + '; '.join(f"{r['titulo']} ({r['vistas']})" for r in sorted(X, key=lambda r: -r['vistas'])[:5]), '']
    return '\n'.join(L), U
def libro(p, R, C, U):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    W = Workbook(); W.remove(W.active)
    def hoja(n, cab, F):
        h = W.create_sheet(n); h.append(cab); [h.append(f) for f in F]; h.freeze_panes = 'A2'; h.auto_filter.ref = h.dimensions
        for c in h[1]: c.font = Font(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor='287468'); c.alignment = Alignment(wrap_text=True, vertical='center')
        for i, c in enumerate(cab, 1): h.column_dimensions[get_column_letter(i)].width = min(48, max(len(str(c)), *[len(str(f[i - 1] if f[i - 1] is not None else '')) for f in F], 8) + 3)
    f = []
    for red in sorted({r['red'] for r in U}):
        for n, k in CORTES: f += [[red, n, *g.values(), 'sí' if g['publicaciones'] >= MIN else 'solo una pista'] for g in grupo([r for r in U if r['red'] == red], k)]
    hoja('Qué rinde', ['Red', 'Se compara por', 'Grupo', 'Publicaciones', 'Mediana de vistas', 'Mejor', 'Guardados cada 1000 vistas', 'Compartidos cada 1000 vistas', 'Seguidores cada 1000 vistas', '¿Alcanza para concluir?'], f)
    hoja('Publicaciones', [k.replace('_', ' ').capitalize() for k in R[0]], [list(r.values()) for r in sorted(R, key=lambda r: r['publicado'], reverse=True)])
    hoja('Cuentas', [k.replace('_', ' ').capitalize() for k in C[0]], [[int(v) if str(v).isdigit() else v for v in r.values()] for r in C]); W.save(p)
if __name__ == '__main__':
    R, C = lee(f'{M}/publicaciones.csv'), lee(f'{M}/cuentas.csv'); t, U = informe(R, C); print(t)
    if len(sys.argv) > 1: libro(sys.argv[1], R, C, U)
