"""Buscador de empleos de San Juan para el carrusel semanal de Pepa Minera.

Uso (desde la raíz del repo):
  python3 pipeline/empleos.py buscar     lee Randstad y CareerMine (San Juan) y suma avisos nuevos al registro
  python3 pipeline/empleos.py estado     muestra cuántos avisos están listos para el próximo carrusel
  python3 pipeline/empleos.py carrusel   arma posts/AAAA-MM-DD-empleos-sanjuan.json con 10 avisos listos y lo dibuja
  python3 pipeline/empleos.py oficio ID [clave]   suma a un carrusel ya armado la lámina «Pepa explica · el oficio»
  python3 pipeline/empleos.py dia [--fecha AAAA-MM-DD] [--url URL] [--sin-cola]
                                         «El laburo del día»: un aviso en 3 láminas + video para mañana 7:30,
                                         a la cola sin aprobar

El carrusel suma solo una lámina «Pepa explica · el oficio» (empleos/oficios.json) antes del cierre,
si alguno de los puestos coincide con un oficio: es la puerta de entrada de los empleos a la minería.

El registro es empleos/registro.json. Los avisos que trae "buscar" entran como "revisar":
alguien (Claude, en el informe diario) los lee y los pasa a "listo" o "descartado" según
empleos/README.md. Solo los "listo" van al carrusel.

Lee páginas públicas, sin hacerse pasar por un navegador y respetando robots.txt: pocas
páginas por día, una por vez. Nada de entrar por APIs internas ni saltear bloqueos.
"""
import html, json, os, re, subprocess, sys, time
from datetime import date, datetime, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REG = os.path.join(ROOT, 'empleos', 'registro.json')
UA = 'PepaMineraBot/1.0 (busqueda de empleos de San Juan; uso personal)'
FRESCO = 5          # días: un aviso entra solo si se publicó hace 5 días o menos cuando lo encontramos
SIN_VENCE = 15      # días: si no dice hasta cuándo está abierto, lo damos por vencido a los 15 días
POR_CARRUSEL = 10

FUENTES = [
    # (nombre, página de listado, patrón de los links a cada aviso)
    ('Randstad', 'https://www.randstad.com.ar/trabajos/san-juan/san-juan/', r'href="(/trabajos/[a-z0-9-]+_san-juan_\d+/)"'),
    ('Randstad', 'https://www.randstad.com.ar/trabajos/san-juan/villa-krause/', r'href="(/trabajos/[a-z0-9-]+_[a-z-]+_\d+/)"'),
    ('CareerMine', 'https://www.careermine.com/jobs/san-juan-province', r'href="(/job/[a-z0-9-]+-\d+)"'),
    ('CareerMine', 'https://www.careermine.com/jobs/san-juan-province?page=2', r'href="(/job/[a-z0-9-]+-\d+)"'),
]


def bajar(url):
    r = subprocess.run(['curl', '-sS', '-L', '--max-time', '30', '-A', UA, url], capture_output=True)
    time.sleep(1.5)
    return r.stdout.decode('utf-8', 'ignore') if r.returncode == 0 else ''


def jobposting(page):
    for b in re.findall(r'<script[^>]*ld\+json[^>]*>(.*?)</script>', page, flags=re.S):
        try:
            o = json.loads(b)
        except ValueError:
            continue
        for x in (o if isinstance(o, list) else o.get('@graph', [o])):
            if isinstance(x, dict) and x.get('@type') == 'JobPosting':
                return x
    return None


def texto(h):
    t = html.unescape(re.sub(r'<br\s*/?>|</p>|</li>|</h\d>', '\n', h or ''))
    t = re.sub(r'<[^>]+>', ' ', t)
    return re.sub(r'\n\s*\n+', '\n', re.sub(r'[ \t]+', ' ', t)).strip()


def fecha(s):
    return s[:10] if s else None


MESES = {m: i for i, m in enumerate(['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto',
                                    'septiembre', 'octubre', 'noviembre', 'diciembre'], 1)}


def fecha_en_listado(page, rel):
    """Fecha que el listado muestra al lado del link ('publicado el 4 diciembre 2026' o '11/18/2026')."""
    i = page.find(rel)
    if i < 0:
        return None
    seg = re.sub(r'<[^>]+>', ' ', page[i:i + 6000])
    m = re.search(r'publicado el (\d{1,2}) ([a-z]+) (20\d\d)', seg)
    if m and m.group(2) in MESES:
        return f'{m.group(3)}-{MESES[m.group(2)]:02d}-{int(m.group(1)):02d}'
    m = re.search(r'Published\s*:?\s*(\d\d)/(\d\d)/(20\d\d)', seg)
    if m:
        return f'{m.group(3)}-{m.group(1)}-{m.group(2)}'
    return None


def cargar():
    return json.load(open(REG, encoding='utf-8')) if os.path.exists(REG) else []


def guardar(reg):
    os.makedirs(os.path.dirname(REG), exist_ok=True)
    json.dump(reg, open(REG, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)


def vigente(a, hoy):
    if a.get('vence'):
        return a['vence'] >= hoy.isoformat()
    return a.get('publicado', '') >= (hoy - timedelta(days=SIN_VENCE)).isoformat()


def buscar():
    hoy = date.today(); reg = cargar(); vistos = {a['url'] for a in reg}; nuevos = 0
    limite = (hoy - timedelta(days=FRESCO)).isoformat()
    for nombre, lista, patron in FUENTES:
        page = bajar(lista)
        base = re.match(r'https://[^/]+', lista).group(0)
        links = list(dict.fromkeys(re.findall(patron, page)))
        print(f'{nombre}: {len(links)} avisos en {lista}')
        for rel in links:
            url = base + rel
            if url in vistos:
                continue
            f_lista = fecha_en_listado(page, rel)
            if f_lista and f_lista < limite:      # viejo según el listado: no hace falta abrirlo
                continue
            vistos.add(url)
            jp = jobposting(bajar(url))
            if not jp:
                continue
            pub = fecha(jp.get('datePosted'))
            loc = json.dumps(jp.get('jobLocation', ''), ensure_ascii=False)
            if not pub or pub < limite or 'San Juan' not in loc + jp.get('title', ''):
                continue
            org = (jp.get('hiringOrganization') or {}).get('name', nombre)
            reg.append({
                'url': url, 'fuente': nombre, 'puesto': jp.get('title', '').strip(),
                'empresa': org, 'lugar': 'San Juan', 'jornada': jp.get('employmentType', ''),
                'publicado': pub, 'vence': fecha(jp.get('validThrough')), 'visto': hoy.isoformat(),
                'descripcion': texto(jp.get('description'))[:4000],
                'requisitos': [], 'postular': '', 'estado': 'revisar', 'nota': ''})
            nuevos += 1
            print(f'  + {pub} {jp.get("title", "")[:60]} ({org})')
    guardar(reg)
    print(f'{nuevos} avisos nuevos para revisar.')
    estado()


def estado():
    hoy = date.today(); reg = cargar()
    listos = [a for a in reg if a['estado'] == 'listo' and not a.get('carrusel') and vigente(a, hoy)]
    revisar = [a for a in reg if a['estado'] == 'revisar']
    print(f'Listos para el carrusel: {len(listos)}/{POR_CARRUSEL} · por revisar: {len(revisar)}')
    return listos


OFICIOS = os.path.join(ROOT, 'empleos', 'oficios.json')

def elegir_oficio(puestos):
    """Clave del oficio de empleos/oficios.json que mejor va con estos puestos (o None).
    Entre los que coinciden, prefiere el que se usó menos veces."""
    of = json.load(open(OFICIOS, encoding='utf-8'))
    txt = ' '.join(puestos).lower()
    hits = [k for k, o in of.items() if any(b in txt for b in o['busca'])]
    return min(hits, key=lambda k: len(of[k]['usado_en'])) if hits else None

def sumar_oficio(post, clave):
    """Mete la lámina «Pepa explica · el oficio» justo antes del cierre del carrusel,
    con su texto alternativo, su verificación y una línea en la descripción."""
    of = json.load(open(OFICIOS, encoding='utf-8')); o = of[clave]
    if any(s.get('kicker', '').startswith('PEPA EXPLICA') for s in post['slides']):
        print('Este carrusel ya tiene lámina de oficio: no sumo otra.'); return post
    post['slides'].insert(len(post['slides']) - 1, dict(o['slide']))
    post['alt_text'].insert(len(post['alt_text']) - 1, o['alt'])
    post['fact_check'].append(dict(o['fact_check']))
    cap = post['caption']; marca = '\n📌' if '\n📌' in cap else '\n⚠️'
    post['caption'] = cap.replace(marca, f"\n{o['caption']}\n{marca}", 1) if marca in cap else cap + '\n\n' + o['caption']
    if post['id'] not in o['usado_en']: o['usado_en'].append(post['id'])
    json.dump(of, open(OFICIOS, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return post

def oficio(pid, clave=None):
    """Suma la lámina de oficio a un carrusel ya armado: empleos.py oficio ID [clave]."""
    path = os.path.join(ROOT, 'posts', pid + '.json')
    post = json.load(open(path, encoding='utf-8'))
    clave = clave or elegir_oficio([s.get('puesto', '') + ' ' + ' '.join(b['text'] if isinstance(b, dict) else b
                                     for b in s.get('bullets', [])) for s in post['slides']])
    if not clave:
        print('Ningún oficio de empleos/oficios.json coincide con estos puestos.'); return
    json.dump(sumar_oficio(post, clave), open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    print(f'Lámina de oficio «{clave}» sumada a posts/{pid}.json')


def carrusel(minimo=POR_CARRUSEL):
    hoy = date.today(); reg = cargar()
    listos = sorted(estado(), key=lambda a: a['publicado'], reverse=True)[:POR_CARRUSEL]
    if len(listos) < minimo:
        print(f'Todavía no hay {minimo} avisos listos: no armo el carrusel.'); return None
    n = len(listos); pid = f'{hoy.isoformat()}-empleos-sanjuan'
    dm = lambda iso: f'{int(iso[8:10])}/{int(iso[5:7])}'
    slides = [{
        'type': 'cover', 'background': 'mina_sanjuan', 'pose': 'senalando',
        'kicker': 'SAN JUAN · EMPLEO', 'title': [f'*{n} trabajo{"s" if n > 1 else ""}*', 'en San Juan', 'esta semana'],
        'title_size': 112, 'sub': 'Con el link oficial para postularte',
        'sticker': [['SOLO', 30], ['LINKS', 60], ['oficiales', 34]], 'sticker_at': [235, 1045], 'sticker_r': 200}]
    caption = [f'💼 {n} trabajos en San Juan esta semana\n',
               'Todos con empresa o consultora con nombre y link oficial para postularte. Guardalo y compartilo con quien esté buscando 👇\n']
    alt = [f'Pepa Minera, una pepita de oro con casco, señalando. Texto: {n} trabajos en San Juan esta semana, con el link oficial para postularte.']
    checks = []
    for k, a in enumerate(listos, 1):
        slides.append({
            'type': 'job', 'pose': 'senalando', 'kicker': f'EMPLEO {k} DE {n}', 'puesto': a['puesto'],
            'empresa': a['empresa'], 'lugar': a.get('lugar', 'San Juan'), 'jornada': a.get('jornada_txt', ''),
            'requisitos': a['requisitos'][:4], 'postular': a['postular'],
            'source': f'Publicado el {dm(a["publicado"])} · Fuente: {a["fuente"]}'})
        caption.append(f'{k}. {a["puesto"]} · {a["empresa"]}\n📍 {a.get("lugar", "San Juan")} · publicado el {dm(a["publicado"])}\n👉 {a["url"]}\n')
        alt.append(f'Empleo {k} de {n}: {a["puesto"]}. {a["empresa"]}. {a.get("lugar", "San Juan")}. '
                   f'Qué piden: {"; ".join(a["requisitos"][:4])}. Cómo postularte: {a["postular"]}')
        checks.append({'claim': f'{a["puesto"]} ({a["empresa"]}), publicado el {a["publicado"]}',
                       'status': 'ok', 'sources': [a['url']], 'note': a.get('nota', '')})
        a['carrusel'] = pid
    slides.append({
        'type': 'cta', 'pose': 'saludo', 'kicker': 'OJO CON LAS ESTAFAS', 'title': '¿Te sirvió? Pasáselo a quien busca trabajo',
        'bullets': ['Postulate solo por el link oficial', 'Nunca pagues ni pases códigos por un trabajo',
                    'Seguí a Pepa: cada semana, más empleos'],
        'wrap': 860, 'pose_height': 470, 'bubble': '¡Suerte!', 'bubble_dy': 60})
    caption.append('⚠️ Ojo con las estafas: ninguna empresa seria te pide plata ni códigos para darte trabajo. '
                   'Desconfiá de los avisos sin nombre de empresa que solo dan un Gmail o un WhatsApp.\n')
    caption.append('#empleo #trabajo #SanJuan #Argentina #busquedalaboral #mineria #PepaMinera')
    alt.append('¿Te sirvió? Pasáselo a quien busca trabajo. Postulate solo por el link oficial, nunca pagues ni pases códigos por un trabajo y seguí a Pepa Minera.')
    post = {'id': pid, 'format': 'instagram_carousel', 'size': [1080, 1350], 'inner_bg': 'mina_sanjuan', 'slides': slides,
            'caption': '\n'.join(caption), 'alt_text': alt, 'fact_check': checks, 'dropped': []}
    clave = elegir_oficio([a['puesto'] for a in listos])
    if clave: post = sumar_oficio(post, clave)   # la lámina «Pepa explica · el oficio», antes del cierre
    json.dump(post, open(os.path.join(ROOT, 'posts', pid + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    subprocess.run([sys.executable, os.path.join(ROOT, 'pipeline', 'carousel.py'),
                    os.path.join(ROOT, 'posts', pid + '.json'), os.path.join(ROOT, 'out', pid)], check=True)
    guardar(reg)
    print(f'Carrusel armado: posts/{pid}.json ({len(slides)} láminas)')
    return pid


PINTADOS = {'mina_sanjuan', 'agua_negra_nevado', 'mina_oro_sanjuan', 'agua_cordillera', 'ruta_camiones_pacifico', 'vinedo_sanjuan',
            'bodega_tanques', 'puna_ruta', 'salar_jujuy', 'calle_sanjuan', 'obra_ciudad', 'deposito_racks',
            'atacama_concentradora', 'veladero_nevado'}
DIAS = ['LUN', 'MAR', 'MIÉ', 'JUE', 'VIE', 'SÁB', 'DOM']
HORA_DIA = '07:30'
RUBROS = [   # (palabras del puesto o la empresa, fondo pintado, rubro para el título de la lámina)
    (('miner', 'mina', 'yacimiento', 'geólog', 'geolog', 'perfora', 'topograf', 'campamento', 'zlato'), 'mina_sanjuan', 'MINERÍA'),
    (('pedidos', 'depósito', 'deposito', 'logístic', 'logistic', 'chofer', 'repart', 'armador'), 'deposito_racks', 'LOGÍSTICA'),
    (('bodega', 'viñedo', 'vinedo', 'cosecha', 'enólog', 'agro', 'finca'), 'vinedo_sanjuan', 'AGRO'),
    (('obra', 'construc', 'eléctric', 'electric', 'mecánic', 'mecanic', 'técnic', 'tecnic', 'generación', 'soldad',
      'mantenimiento', 'higiene y seguridad', 'calidad'), 'obra_ciudad', 'OFICIOS Y TÉCNICOS'),
]


def rubro(a):
    txt = (a['puesto'] + ' ' + a['empresa']).lower()
    for claves, fondo, nombre in RUBROS:
        if any(c in txt for c in claves):
            return fondo, nombre
    return 'calle_sanjuan', 'COMERCIO Y SERVICIOS'


def lamina_curada(a):
    """Si el aviso ya salió en un carrusel, reusa su lámina (tiene tarea, extras y fondo ya revisados)."""
    pid = a.get('carrusel')
    path = os.path.join(ROOT, 'posts', f'{pid}.json') if pid else ''
    if not pid or not os.path.exists(path):
        return {}
    for sl in json.load(open(path, encoding='utf-8'))['slides']:
        if sl.get('type') == 'job' and sl.get('puesto') == a['puesto'] and sl.get('empresa') == a['empresa']:
            return dict(sl)
    return {}


def titulo_tapa(puesto):
    """Reparte «Buscan» + el puesto en renglones que entren en la tapa, achicando la letra si hace falta."""
    sys.path.insert(0, os.path.join(ROOT, 'pipeline'))
    import carousel as C
    from PIL import Image, ImageDraw
    d = ImageDraw.Draw(Image.new('RGB', (10, 10)))
    limpio = re.sub(r'\s*\(.*?\)', '', puesto).strip()
    for size in (104, 96, 88, 80):
        f = C.font('black', size)
        lineas, cur = [], ''
        for w in limpio.split():
            prueba = (cur + ' ' + w).strip()
            if d.textlength(prueba, font=f) <= C.W - 2 * C.M - 20:
                cur = prueba
            else:
                lineas.append(cur); cur = w
        lineas.append(cur)
        if len(lineas) <= 3 and all(lineas):
            return ['Buscan'] + [f'*{l}*' for l in lineas], size
    return ['Buscan', '*personal*', 'en San Juan'], 104


def dia(fecha=None, url=None, cola=True):
    """El laburo del día: un aviso por día, en 3 láminas + video, para la mañana siguiente a las 7:30.
    Elige un aviso listo y abierto que todavía no haya sido «laburo del día» (primero los que no salieron
    en ningún carrusel, después los más nuevos) y lo deja en la cola SIN aprobar."""
    f = date.fromisoformat(fecha) if fecha else date.today() + timedelta(days=1)
    if os.path.exists(os.path.join(ROOT, 'posts', f'{f.isoformat()}-laburo-del-dia.json')):
        print(f'El laburo del día del {f.isoformat()} ya está armado: no lo piso.'); return None
    reg = cargar()
    usados = {a.get('empresa') for a in reg if a.get('dia') and a['dia'] >= (f - timedelta(days=3)).isoformat()}
    cand = [a for a in reg if a['estado'] == 'listo' and not a.get('dia') and vigente(a, f)
            and a.get('requisitos') and (url is None or a['url'] == url)]
    if url is None:
        cand = [a for a in cand if a.get('empresa') not in usados] or cand
    if not cand:
        print('No hay avisos listos y abiertos para el laburo del día.'); return None
    cand.sort(key=lambda a: a['publicado'], reverse=True)          # primero los más nuevos; antes, los que tienen
    a = sorted(cand, key=lambda a: (not a['url'].startswith('http'), bool(a.get('carrusel'))))[0]   # link y no salieron
    pid = f'{f.isoformat()}-laburo-del-dia'
    fondo, nombre_rubro = rubro(a)
    job = lamina_curada(a)
    if job.get('bg') in PINTADOS:      # solo fondos pintados: nunca las escenas viejas con íconos pegados
        fondo = job['bg']
    dm = lambda iso: f'{int(iso[8:10])}/{int(iso[5:7])}'
    con_link = a['url'].startswith('http')
    fuente = re.sub(r'\s*\(.*?\)', '', a['fuente']).replace(' + WebSearch', '').strip()
    postular = job.get('postular') or a['postular']
    titulo, tsize = titulo_tapa(a['puesto'])
    empresa_corta = a['empresa'].split(',')[0]
    lugar = job.get('lugar') or a.get('lugar', 'San Juan')
    jornada = job.get('jornada') or a.get('jornada_txt', '')
    slides = [
        {'type': 'cover', 'background': fondo, 'grade': 'amanecer', 'pose': 'senalando', 'pose_height': 560,
         'pose_dx': 250, 'kicker': f'EL LABURO DEL DÍA · {DIAS[f.weekday()]} {dm(f.isoformat())}',
         'title': titulo, 'title_size': tsize, 'sub': f'{empresa_corta} · {lugar}',
         'sticker': [['LINK', 44], ['OFICIAL', 30]], 'sticker_at': [185, 1080], 'sticker_r': 140},
        {**{k: v for k, v in job.items() if k not in ('progress', 'kicker')},
         'type': 'job', 'pose': 'senalando', 'bg': fondo,
         'kicker': (job.get('kicker', '').split(' · ')[0] or nombre_rubro) + ' · QUÉ PIDEN',
         'puesto': a['puesto'], 'empresa': a['empresa'], 'lugar': lugar, 'jornada': jornada,
         'requisitos': job.get('requisitos') or a['requisitos'][:4],
         'postular': postular,
         'postular_nota': 'Fijate que siga abierto antes de postularte',
         'source': job.get('source') or f'Publicado el {dm(a["publicado"])} · Fuente: {fuente}'},
        {'type': 'cta', 'bg': fondo, 'pose': 'saludo', 'kicker': 'CÓMO POSTULARTE',
         'title': 'Postulate solo por el canal oficial',
         'bullets': ['El link está en la descripción del post' if con_link else 'Cómo encontrarlo: en la lámina anterior y en la descripción',
                     'Nunca pagues ni pases códigos por un trabajo',
                     f'Mañana a las {HORA_DIA.lstrip("0")}, otro laburo'],
         'wrap': 860, 'pose_height': 470, 'bubble': '¡Suerte!', 'bubble_dy': 60},
    ]
    minero = nombre_rubro == 'MINERÍA'
    req = job.get('requisitos') or a['requisitos'][:4]
    caption = '\n'.join([
        f'💼 El laburo del día: {a["puesto"]} en {empresa_corta}',
        f'📍 {lugar}' + (f' · {jornada}' if jornada else ''), '',
        'Qué piden:', *[f'• {r}' for r in req], '',
        f'👉 Postulate solo por el canal oficial: {a["url"] if con_link else postular}',
        f'(Publicado el {dm(a["publicado"])} · fuente: {fuente}. Fijate que siga abierto.)', '',
        '⚠️ Ninguna empresa seria te pide plata ni códigos para darte trabajo.', '',
        f'Mañana a las {HORA_DIA.lstrip("0")}, otro laburo. Guardalo y pasáselo a quien esté buscando 👇', '',
        '#empleo #trabajo #SanJuan #busquedalaboral ' + ('#mineria' if minero else '#Argentina')])
    alt = [f'Pepa Minera, una pepita de oro con casco, señalando. Texto: El laburo del día, {DIAS[f.weekday()]} '
           f'{dm(f.isoformat())}. Buscan {a["puesto"]}. {empresa_corta}, {lugar}. Un sello dice: link oficial.',
           f'Qué piden: {a["puesto"]} en {a["empresa"]}. {lugar}. {jornada}. Requisitos: {"; ".join(req)}. '
           f'Cómo postularte: {postular}',
           'Cómo postularte: postulate solo por el canal oficial, que está en la descripción. Nunca pagues ni pases '
           f'códigos por un trabajo. Mañana a las {HORA_DIA.lstrip("0")}, otro laburo. Pepa saluda y dice: ¡Suerte!']
    post = {'id': pid, 'format': 'instagram_carousel', 'size': [1080, 1350], 'serie': 'laburo-del-dia',
            'slides': slides, 'caption': caption, 'alt_text': alt,
            'fact_check': [{'claim': f'{a["puesto"]} ({a["empresa"]}), publicado el {a["publicado"]}, '
                                     f'abierto el {f.isoformat()} según vence/15 días',
                            'status': 'ok', 'sources': [a['url']], 'note': a.get('nota', '')}],
            'dropped': []}
    path = os.path.join(ROOT, 'posts', pid + '.json')
    json.dump(post, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    subprocess.run([sys.executable, os.path.join(ROOT, 'pipeline', 'carousel.py'), path,
                    os.path.join(ROOT, 'out', pid)], check=True)
    subprocess.run([sys.executable, os.path.join(ROOT, 'pipeline', 'publicar.py'), pid], cwd=ROOT, check=True)
    a['dia'] = f.isoformat()
    guardar(reg)
    print(f'Laburo del día: {a["puesto"]} · {a["empresa"]} -> posts/{pid}.json')
    if cola:
        subprocess.run([sys.executable, os.path.join(ROOT, 'pipeline', 'redes.py'), 'agregar', pid, '--forzar',
                        '--cuando', f'{f.isoformat()} {HORA_DIA}'], cwd=ROOT, check=True)
    return pid


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'estado'
    if '--dias' in sys.argv:   # p. ej. buscar --dias 21 para traer también avisos abiertos más viejos
        FRESCO = int(sys.argv[sys.argv.index('--dias') + 1])
    if cmd == 'oficio':
        oficio(*sys.argv[2:4])
    elif cmd == 'dia':    # dia [--fecha AAAA-MM-DD] [--url URL] [--sin-cola]
        opt = lambda k: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else None
        dia(opt('--fecha'), opt('--url'), '--sin-cola' not in sys.argv)
    else:
        {'buscar': buscar, 'estado': estado, 'carrusel': carrusel}[cmd]()
