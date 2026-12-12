"""Arma la hoja de prompts de Google Flow (Veo) de un episodio largo, a partir de su guion JSON.

Uso: python3 pipeline/flow_prompts.py flow/ep01_oro.json [salida.md]
Sale en flow/ID.md (o donde se indique).

Cada clip es de un tipo:
- "pepa": Pepa habla a cámara, en el lugar. Una sola oración, en castellano, con un tope de sílabas
  (max_silabas del guion) para que entre en el clip sin cortarse.
- "apoyo": imágenes de lo que se explica (máquinas, voladura, planta). Sin voz: solo sonido ambiente,
  así nunca queda nada cortado. El dato va en un cartel del montaje.

El script arma cada prompt pegando los bloques fijos (estilo, Pepa, lugar, voz, encuadre), cuenta las
sílabas de cada frase y avisa si alguna se pasa del tope o si un clip no tiene día asignado.
"""
import json, os, re, sys

FUERTES = set('aeoáéóíú')
DEBILES = set('iuü')
VOCALES = FUERTES | DEBILES


def silabas_palabra(p):
    """Cuenta sílabas de una palabra en castellano (sin sinalefa entre palabras)."""
    p = p.lower()
    p = re.sub(r'[^a-záéíóúüñ]', '', p)
    if not p:
        return 0
    p = p.replace('h', '')
    p = re.sub(r'([qg])u([eiéí])', r'\1\2', p)      # "que", "gui": la u no suena
    if p == 'y':
        return 1
    if p.endswith('y'):
        p = p[:-1] + 'i'                              # "hoy", "muy": la y final es vocal
    n, grupo = 0, ''
    for c in p + '.':
        if c in VOCALES:
            grupo += c
            continue
        if grupo:
            n += 1 + sum(1 for a, b in zip(grupo, grupo[1:]) if a in FUERTES and b in FUERTES)
            grupo = ''
    return n


def silabas(frase):
    return sum(silabas_palabra(w) for w in frase.split())


def voz(plantilla, frase):
    if frase[-1] in '.!?':                            # que no quede «vengo.».
        plantilla = plantilla.replace('"FRASE".', '"FRASE"')
    return plantilla.replace('FRASE', frase)


def prompt(g, c):
    lugar = g['lugares'][c['lugar']]
    partes = [g['estilo']]
    if c['tipo'] == 'pepa':
        partes += [g['pepa'], lugar['texto'], c['accion'],
                   voz(g['voz'], c['frase']), g['encuadre_pepa']]
    else:
        partes += [lugar.get('apoyo', lugar['texto']) if not c.get('escena') else c['escena'],
                   f"Sound: {c['sonido']}.", g['final_apoyo']]
    return ' '.join(p.strip() for p in partes if p)


def main(path, out=None):
    g = json.load(open(path, encoding='utf-8'))
    clips = [c for cap in g['capitulos'] for c in cap['clips']]
    tope = g['max_silabas']
    avisos = []
    for c in clips:
        if c['tipo'] == 'pepa':
            c['_silabas'] = silabas(c['frase'])
            if c['_silabas'] > tope:
                avisos.append(f"{c['id']}: {c['_silabas']} sílabas (tope {tope})")
            if c['frase'].count('.') + c['frase'].count('!') - c['frase'].count('¡') > 1:
                avisos.append(f"{c['id']}: parece tener más de una oración")
        if not c.get('dia'):
            avisos.append(f"{c['id']}: sin día asignado")

    L = [f"# {g['titulo']}", '', g['intro'].strip(), '']
    L += ['## Cómo se genera cada clip', '']
    L += [f"{i}. {paso}" for i, paso in enumerate(g['pasos'], 1)]
    L += ['', '## Orden del video', '']
    for cap in g['capitulos']:
        L.append(f"**{cap['titulo']}**")
        for c in cap['clips']:
            if c['tipo'] == 'pepa':
                L.append(f"- `{c['id']}` Pepa: «{c['frase']}» ({c['_silabas']} sílabas)")
            else:
                L.append(f"- `{c['id']}` Apoyo: {c['resumen']}")
        L.append('')
    dias = sorted({c['dia'] for c in clips if c.get('dia')})
    L += ['## Prompts, por día', '',
          f"Cada día son 4 clips nuevos ({len(clips)} en total, {len(dias)} días). "
          "El quinto crédito del día queda para repetir uno que haya salido mal.", '']
    for d in dias:
        del_dia = [c for c in clips if c.get('dia') == d]
        nota = g.get('notas_dia', {}).get(str(d))
        L.append(f"### Día {d}" + (f" · {nota}" if nota else ''))
        L.append('')
        for c in del_dia:
            lugar = g['lugares'][c['lugar']]
            if c['tipo'] == 'pepa':
                L.append(f"#### `{c['id']}` · Pepa habla · «{c['frase']}»")
            else:
                L.append(f"#### `{c['id']}` · Apoyo, sin voz · {c['resumen']}")
            if c['tipo'] == 'pepa':
                L.append(f"Referencias: {' y '.join('`' + r + '`' for r in g['refs_pepa'])}, "
                         "más el cuadro del lugar cuando ya haya un clip bueno de ahí.")
            if c.get('cartel'):
                L.append(f"Cartel del montaje: {c['cartel']}")
            L += ['', '```', prompt(g, c), '```', '']
    L += ['## Datos a chequear antes del montaje', '',
          '| Dato | Dónde va | Fuentes | Estado |', '|---|---|---|---|']
    for d in g['datos']:
        fuentes = ' · '.join(f"[{n}]({u})" for n, u in d['fuentes'])
        L.append(f"| {d['dato']} | {d['donde']} | {fuentes} | {d['estado']} |")
    L.append('')
    out = out or os.path.join(os.path.dirname(path), g['id'] + '.md')
    open(out, 'w', encoding='utf-8').write('\n'.join(L))
    print(f"{out}: {len(clips)} clips en {len(dias)} días "
          f"({sum(c['tipo'] == 'pepa' for c in clips)} de Pepa hablando)")
    for a in avisos:
        print('AVISO', a)
    return not avisos


if __name__ == '__main__':
    sys.exit(0 if main(*sys.argv[1:]) else 1)
