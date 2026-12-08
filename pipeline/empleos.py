"""Buscador de empleos de San Juan para el carrusel semanal de Pepa Minera.

Uso (desde la raíz del repo):
  python3 pipeline/empleos.py buscar     lee Randstad y CareerMine (San Juan) y suma avisos nuevos al registro
  python3 pipeline/empleos.py estado     muestra cuántos avisos están listos para el próximo carrusel
  python3 pipeline/empleos.py carrusel   arma posts/AAAA-MM-DD-empleos-sanjuan.json con 10 avisos listos y lo dibuja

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
    json.dump(post, open(os.path.join(ROOT, 'posts', pid + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    subprocess.run([sys.executable, os.path.join(ROOT, 'pipeline', 'carousel.py'),
                    os.path.join(ROOT, 'posts', pid + '.json'), os.path.join(ROOT, 'out', pid)], check=True)
    guardar(reg)
    print(f'Carrusel armado: posts/{pid}.json ({len(slides)} láminas)')
    return pid


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'estado'
    if '--dias' in sys.argv:   # p. ej. buscar --dias 21 para traer también avisos abiertos más viejos
        FRESCO = int(sys.argv[sys.argv.index('--dias') + 1])
    {'buscar': buscar, 'estado': estado, 'carrusel': carrusel}[cmd]()
