"""Fechas para planear contenido y datos para responder, con aviso de lo vencido.
  python3 pipeline/almanaque.py [días] [desde AAAA-MM-DD]
  python3 pipeline/almanaque.py datos [palabra]"""
import json, os, sys, unicodedata
from datetime import date, datetime, timedelta, timezone
K = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.claude', 'skills')
HOY = datetime.now(timezone(timedelta(hours=-3))).date()   # hora de San Juan
F = date.fromisoformat
llano = lambda s: ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if not unicodedata.combining(c))
def fechas(dias=45, desde=HOY):
    for r in sorted(json.load(open(f'{K}/pepa-almanaque/fechas.json')), key=lambda r: r['fecha']):
        a, b = F(r['fecha']), F(r.get('hasta', r['fecha']))
        if b < desde or a > desde + timedelta(days=dias): continue
        n = (a - desde).days; av = '  <<< PREPARAR YA' if n <= r['anticipo'] else ''
        print(f"{a:%d/%m/%Y}{f' al {b:%d/%m}' if b != a else ''} · {r['que']} [{r['estado']}]{av}\n    Idea: {r['idea']}")
def datos(q=''):
    for r in json.load(open(f'{K}/pepa-respuestas/datos.json')):
        if llano(q) not in llano(' '.join(map(str, r.values()))): continue
        v = r.get('vence'); e = 'VENCIDO, no usar' if v and F(v) < HOY else 'CONFIRMAR' if r['estado'] != 'verificado' or (HOY - F(r['revisado'])).days > 14 else 'vigente'
        print(f"[{e}] {r['id']} · {r['dato']}" + (f' Hasta el {F(v):%d/%m/%Y}.' if v else '') + (f" {r['link']}" if 'link' in r else '') + f" (revisado {F(r['revisado']):%d/%m})")
if __name__ == '__main__':
    A = sys.argv[1:]
    if A[:1] == ['datos']: datos(' '.join(A[1:]))
    else: fechas(int(A[0]) if A else 45, F(A[1]) if len(A) > 1 else HOY)
