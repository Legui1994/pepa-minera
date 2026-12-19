"""Cola de publicación y auto-carga a redes de Pepa Minera: Instagram, YouTube Shorts y TikTok.

Cómo anda:
  1. Cada post listo (publish/ID/) entra a la cola con `agregar`: queda en cola/ID.json, SIN aprobar.
     Si va a YouTube o TikTok y no tiene video, arma el carrusel animado (reel_animado.py, 0 créditos).
  2. Legui dice «dale» y se aprueba con `aprobar ID --cuando "AAAA-MM-DD HH:MM"` (hora Argentina).
  3. GitHub Actions (.github/workflows/publicar.yml) corre `publicar` cada 30 minutos: sube lo aprobado
     cuya hora ya llegó y guarda en cola/ID.json el link de cada red. Si algo falla, reintenta 3 veces.
  4. Una vez por semana corre `metricas` y guarda vistas, me gusta y comentarios en metricas/redes.json.

Seguridad:
  - Nada sale sin `aprobado: true`. Si la hora pasó hace más de 3 horas, no se sube: queda «vencido».
  - Freno de mano: el archivo cola/PAUSA frena toda la cola (`pausar-todo` / `reanudar-todo`).
  - Las claves viven solo en los secretos de GitHub; el script nunca las imprime (el repo es público).
  - Antes de publicar guarda el paso en que va, así un reintento no sube dos veces lo mismo.

Uso (desde la raíz del repo):
  python3 pipeline/redes.py agregar ID [--cuando "2026-12-18 12:30"] [--redes instagram,youtube,tiktok]
                                       [--video RUTA.mp4] [--titulo "Título para YouTube"] [--ia]
  python3 pipeline/redes.py aprobar ID [--cuando "2026-12-18 12:30"]
  python3 pipeline/redes.py desaprobar ID | quitar ID | reintentar ID
  python3 pipeline/redes.py pausar-todo | reanudar-todo
  python3 pipeline/redes.py estado
  python3 pipeline/redes.py publicar [--simular] [--ya ID]
  python3 pipeline/redes.py metricas [--simular]
  python3 pipeline/redes.py chequear
  python3 pipeline/redes.py tiktok-canjear CODIGO    (una sola vez, desde GitHub Actions)

Redes: instagram (carrusel), instagram_reel (el video como reel), youtube (Short), tiktok (video).
Solo usa la biblioteca estándar de Python, para que corra igual acá y en GitHub Actions.
"""
import argparse, json, os, re, subprocess, sys, time, urllib.error, urllib.parse, urllib.request, uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COLA = ROOT / 'cola'
PAUSA = COLA / 'PAUSA'
TZ = timezone(timedelta(hours=-3))            # Argentina, sin horario de verano
MAX_ATRASO = timedelta(hours=3)
MAX_INTENTOS = 3
REPO = os.environ.get('GITHUB_REPOSITORY', 'Legui1994/pepa-minera')
GRAPH_VER = os.environ.get('IG_GRAPH_VERSION') or 'v25.0'
GRAPH = f'https://graph.facebook.com/{GRAPH_VER}'
TIKTOK = 'https://open.tiktokapis.com'
EN_ACTIONS = os.environ.get('GITHUB_ACTIONS') == 'true'
SECRETOS = ('IG_TOKEN', 'YT_CLIENT_SECRET', 'YT_REFRESH_TOKEN', 'TIKTOK_CLIENT_SECRET', 'TIKTOK_REFRESH_TOKEN',
            'GH_PAT_SECRETOS', 'UPLOADPOST_API_KEY')
_tapados = set()


# ---------------------------------------------------------------- utilidades

def tapar(valor):
    """Registra un valor secreto para que no salga nunca en el log (y en GitHub Actions, que lo enmascare)."""
    if valor and len(valor) > 6:
        _tapados.add(valor)
        if EN_ACTIONS:
            print(f'::add-mask::{valor}')


def limpio(texto):
    texto = str(texto)
    for v in list(_tapados) + [os.environ.get(k, '') for k in SECRETOS]:
        if v and len(v) > 6:
            texto = texto.replace(v, '***')
    return re.sub(r'(access_token|refresh_token|client_secret|code)=[^&\s"]+', r'\1=***', texto)


def ahora():
    return datetime.now(TZ)


def leer_hora(txt):
    """'2026-12-18 12:30' (hora Argentina) o ISO con zona -> ISO con -03:00."""
    txt = txt.strip().replace('T', ' ')
    for fmt in ('%Y-%m-%d %H:%M', '%Y-%m-%d %H:%M:%S'):
        try:
            return datetime.strptime(txt, fmt).replace(tzinfo=TZ).isoformat()
        except ValueError:
            pass
    d = datetime.fromisoformat(txt)
    return (d if d.tzinfo else d.replace(tzinfo=TZ)).astimezone(TZ).isoformat()


class ErrorAPI(Exception):
    pass


class Respuesta:
    def __init__(self, status, headers, raw):
        self.status, self.headers, self.raw = status, {k.lower(): v for k, v in headers.items()}, raw

    def json(self):
        try:
            return json.loads(self.raw.decode('utf-8') or '{}')
        except ValueError:
            return {}


class HTTP:
    """Cliente HTTP mínimo. Los errores salen sin claves."""

    def request(self, method, url, params=None, form=None, json_body=None, body=None, headers=None, timeout=300):
        if params:
            url += ('&' if '?' in url else '?') + urllib.parse.urlencode(params)
        hdrs, data = dict(headers or {}), None
        if form is not None:
            data = urllib.parse.urlencode(form).encode()
            hdrs.setdefault('Content-Type', 'application/x-www-form-urlencoded')
        elif json_body is not None:
            data = json.dumps(json_body).encode()
            hdrs.setdefault('Content-Type', 'application/json; charset=UTF-8')
        elif body is not None:
            data = body
        req = urllib.request.Request(url, data=data, method=method, headers=hdrs)
        donde = urllib.parse.urlsplit(url)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return Respuesta(r.status, dict(r.headers), r.read())
        except urllib.error.HTTPError as e:
            raise ErrorAPI(limpio(f'{method} {donde.netloc}{donde.path} -> {e.code}: {e.read()[:500]!r}'))
        except urllib.error.URLError as e:
            raise ErrorAPI(limpio(f'{method} {donde.netloc}{donde.path} -> sin conexión: {e.reason}'))


def raw_url(ruta):
    """URL pública de un archivo del repo (es público), fija al commit para que no cambie."""
    base = os.environ.get('IG_MEDIA_BASE')
    rel = Path(ruta).as_posix()
    if base:
        return base.rstrip('/') + '/' + urllib.parse.quote(rel)
    sha = os.environ.get('PEPA_SHA') or subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=ROOT, capture_output=True,
                                                       text=True).stdout.strip()
    return f'https://raw.githubusercontent.com/{REPO}/{sha}/{urllib.parse.quote(rel)}'


def texto(item):
    return (ROOT / item['caption']).read_text(encoding='utf-8').strip()


def hashtags(txt):
    return re.findall(r'#(\w+)', txt)


def titulo_yt(item):
    if item.get('titulo'):
        return item['titulo'][:100]
    linea = texto(item).splitlines()[0]
    linea = re.sub(r'^[^\wÁÉÍÓÚÑáéíóúñ¿¡"«]+', '', linea).strip()     # saca los emojis del principio
    linea = re.sub(r'\s*#\w+', '', linea).strip()
    return (linea[:97] + '...') if len(linea) > 100 else linea


def esperar(cada, hasta, fn):
    """Llama a fn() cada `cada` segundos hasta que devuelva algo distinto de None, o se agote el tiempo."""
    fin = time.time() + hasta
    while True:
        r = fn()
        if r is not None:
            return r
        if time.time() > fin:
            raise ErrorAPI(f'se agotó la espera ({hasta} s)')
        time.sleep(cada)


# ---------------------------------------------------------------- redes

class Instagram:
    """Instagram con inicio de sesión de Facebook: cuenta profesional unida a una página.
    Secretos: IG_USER_ID (id de la cuenta de Instagram) e IG_TOKEN (token de página, no vence)."""
    nombre = 'Instagram'

    def __init__(self, http, espera=5):
        self.http, self.espera = http, espera
        self.uid, self.token = os.environ.get('IG_USER_ID', ''), os.environ.get('IG_TOKEN', '')
        tapar(self.token)

    def configurado(self):
        return bool(self.uid and self.token)

    def _auth(self):
        return {'Authorization': f'Bearer {self.token}'}

    def _post(self, path, form):
        r = self.http.request('POST', f'{GRAPH}/{path}', form=form, headers=self._auth()).json()
        if 'error' in r:
            raise ErrorAPI(limpio(r['error']))
        return r

    def _get(self, path, **params):
        r = self.http.request('GET', f'{GRAPH}/{path}', params=params, headers=self._auth()).json()
        if 'error' in r:
            raise ErrorAPI(limpio(r['error']))
        return r

    def estado_contenedor(self, cid):
        return self._get(cid, fields='status_code,status').get('status_code', '')

    def esperar_listo(self, cid, hasta=600):
        def listo():
            s = self.estado_contenedor(cid)
            if s in ('ERROR', 'EXPIRED'):
                raise ErrorAPI(f'Instagram no pudo procesar el archivo ({s})')
            return True if s == 'FINISHED' else None
        esperar(self.espera, hasta, listo)

    def publicar(self, item, red, st, guardar):
        cid = st.get('contenedor')
        if cid:   # un intento anterior se cortó: ¿ya salió?
            s = self.estado_contenedor(cid)
            if s == 'PUBLISHED':
                st.update(estado='publicado', nota='ya estaba publicado (intento anterior)')
                return
            if s != 'FINISHED':
                cid = None
        if not cid:
            cid = self._crear(item, red)
            st['contenedor'] = cid
            guardar()
            self.esperar_listo(cid)
        mid = self._post(f'{self.uid}/media_publish', {'creation_id': cid})['id']
        link = self._get(mid, fields='permalink').get('permalink', '')
        st.update(estado='publicado', id=mid, link=link)

    def _crear(self, item, red):
        caption = texto(item)
        extra = {'is_ai_generated': 'true'} if item.get('ia') else {}
        if red == 'instagram' and item.get('imagenes'):
            hijos = []
            for img in item['imagenes'][:10]:
                hijos.append(self._post(f'{self.uid}/media', {'image_url': raw_url(img), 'is_carousel_item': 'true'})['id'])
            for h in hijos:
                self.esperar_listo(h, hasta=180)
            if len(hijos) == 1:
                raise ErrorAPI('un carrusel necesita al menos 2 imágenes')
            return self._post(f'{self.uid}/media', {'media_type': 'CAROUSEL', 'children': ','.join(hijos),
                                                    'caption': caption, **extra})['id']
        # reel: el video sube directo (subida reanudable), sin depender de una URL pública
        video = ROOT / item['video']
        form = {'media_type': 'REELS', 'upload_type': 'resumable', 'caption': caption, 'share_to_feed': 'true', **extra}
        if item.get('portada'):
            form['cover_url'] = raw_url(item['portada'])
        r = self._post(f'{self.uid}/media', form)
        cid, datos = r['id'], video.read_bytes()
        destino = r.get('uri') or f'https://rupload.facebook.com/ig-api-upload/{GRAPH_VER}/{cid}'
        sub = self.http.request('POST', destino, body=datos, headers={
            'Authorization': f'OAuth {self.token}', 'offset': '0', 'file_size': str(len(datos))}).json()
        if sub.get('success') is False or 'error' in sub:
            raise ErrorAPI(limpio(f'la subida del video falló: {sub}'))
        return cid

    def metricas(self, st):
        mid, out = st.get('id'), {}
        if not mid:
            return out
        try:
            r = self._get(f'{mid}/insights', metric='views,reach,likes,comments,shares,saved,total_interactions')
            out = {m['name']: m['values'][0]['value'] for m in r.get('data', []) if m.get('values')}
        except ErrorAPI:
            r = self._get(mid, fields='like_count,comments_count')
            out = {'likes': r.get('like_count'), 'comments': r.get('comments_count')}
        return out

    def cuenta(self):
        r = self._get(self.uid, fields='username,followers_count,media_count')
        return {'usuario': r.get('username'), 'seguidores': r.get('followers_count'), 'posts': r.get('media_count')}


class YouTube:
    """YouTube Shorts con OAuth. Secretos: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN
    (permisos youtube.upload y youtube.readonly). Variable opcional YT_PRIVACIDAD (public por defecto)."""
    nombre = 'YouTube'

    def __init__(self, http):
        self.http, self._token = http, None
        self.cid, self.secret = os.environ.get('YT_CLIENT_ID', ''), os.environ.get('YT_CLIENT_SECRET', '')
        self.refresh = os.environ.get('YT_REFRESH_TOKEN', '')
        tapar(self.secret); tapar(self.refresh)

    def configurado(self):
        return bool(self.cid and self.secret and self.refresh)

    def token(self):
        if not self._token:
            r = self.http.request('POST', 'https://oauth2.googleapis.com/token', form={
                'client_id': self.cid, 'client_secret': self.secret, 'refresh_token': self.refresh,
                'grant_type': 'refresh_token'}).json()
            if 'access_token' not in r:
                raise ErrorAPI(limpio(f'Google no dio acceso: {r.get("error")} {r.get("error_description", "")}'))
            self._token = r['access_token']
            tapar(self._token)
        return self._token

    def _get(self, path, **params):
        return self.http.request('GET', f'https://www.googleapis.com/youtube/v3/{path}', params=params,
                                 headers={'Authorization': f'Bearer {self.token()}'}).json()

    def ya_subido(self, titulo):
        """Busca el título entre los últimos 10 videos del canal (por si un intento anterior se cortó)."""
        ch = self._get('channels', part='contentDetails', mine='true').get('items', [])
        if not ch:
            return None
        pl = ch[0]['contentDetails']['relatedPlaylists']['uploads']
        for it in self._get('playlistItems', part='snippet', playlistId=pl, maxResults=10).get('items', []):
            if it['snippet']['title'] == titulo:
                return it['snippet']['resourceId']['videoId']
        return None

    def publicar(self, item, red, st, guardar):
        titulo = titulo_yt(item)
        if st.get('subiendo'):
            vid = self.ya_subido(titulo)
            if vid:
                st.update(estado='publicado', id=vid, link=f'https://youtube.com/shorts/{vid}',
                          nota='ya estaba subido (intento anterior)')
                return
        cap = texto(item)
        desc = cap + ('' if '#shorts' in cap.lower() else '\n\n#Shorts')
        meta = {'snippet': {'title': titulo, 'description': desc[:5000], 'tags': hashtags(cap)[:15],
                            'categoryId': '25', 'defaultLanguage': 'es', 'defaultAudioLanguage': 'es'},
                'status': {'privacyStatus': os.environ.get('YT_PRIVACIDAD') or 'public',
                           'selfDeclaredMadeForKids': False, 'containsSyntheticMedia': bool(item.get('ia_realista'))}}
        datos = (ROOT / item['video']).read_bytes()
        r = self.http.request(
            'POST', 'https://www.googleapis.com/upload/youtube/v3/videos',
            params={'uploadType': 'resumable', 'part': 'snippet,status'}, json_body=meta,
            headers={'Authorization': f'Bearer {self.token()}', 'X-Upload-Content-Type': 'video/mp4',
                     'X-Upload-Content-Length': str(len(datos))})
        destino = r.headers.get('location')
        if not destino:
            raise ErrorAPI('YouTube no devolvió la dirección de subida')
        st['subiendo'] = ahora().isoformat(timespec='seconds')
        guardar()
        v = self.http.request('PUT', destino, body=datos, headers={'Content-Type': 'video/mp4'}).json()
        if 'id' not in v:
            raise ErrorAPI(limpio(f'YouTube no confirmó la subida: {str(v)[:300]}'))
        st.update(estado='publicado', id=v['id'], link=f'https://youtube.com/shorts/{v["id"]}')

    def metricas(self, st):
        if not st.get('id'):
            return {}
        it = self._get('videos', part='statistics', id=st['id']).get('items', [])
        s = it[0]['statistics'] if it else {}
        return {'vistas': int(s.get('viewCount', 0)), 'likes': int(s.get('likeCount', 0)),
                'comentarios': int(s.get('commentCount', 0))}

    def cuenta(self):
        it = self._get('channels', part='snippet,statistics', mine='true').get('items', [])
        if not it:
            return {}
        return {'canal': it[0]['snippet']['title'], 'suscriptores': it[0]['statistics'].get('subscriberCount'),
                'vistas': it[0]['statistics'].get('viewCount')}


class TikTok:
    """TikTok Content Posting API. Secretos: TIKTOK_CLIENT_KEY, TIKTOK_CLIENT_SECRET, TIKTOK_REFRESH_TOKEN.
    TIKTOK_MODO=borrador (por defecto: el video llega a la bandeja de TikTok y Legui toca Publicar)
    o directo (necesita la app aprobada por TikTok; sin aprobar, sale solo como privado)."""
    nombre = 'TikTok'

    def __init__(self, http, espera=5):
        self.http, self.espera, self._token = http, espera, None
        self.key, self.secret = os.environ.get('TIKTOK_CLIENT_KEY', ''), os.environ.get('TIKTOK_CLIENT_SECRET', '')
        self.refresh = os.environ.get('TIKTOK_REFRESH_TOKEN', '')
        self.modo = os.environ.get('TIKTOK_MODO') or 'borrador'
        tapar(self.secret); tapar(self.refresh)

    def configurado(self):
        return bool(self.key and self.secret and self.refresh)

    def token(self):
        if not self._token:
            r = self.http.request('POST', f'{TIKTOK}/v2/oauth/token/', form={
                'client_key': self.key, 'client_secret': self.secret, 'grant_type': 'refresh_token',
                'refresh_token': self.refresh}).json()
            if 'access_token' not in r:
                raise ErrorAPI(limpio(f'TikTok no dio acceso: {r.get("error")} {r.get("error_description", "")}'))
            self._token = r['access_token']
            tapar(self._token)
            nuevo = r.get('refresh_token')
            if nuevo and nuevo != self.refresh:
                tapar(nuevo)
                guardar_secreto('TIKTOK_REFRESH_TOKEN', nuevo)
        return self._token

    def _post(self, path, body):
        r = self.http.request('POST', f'{TIKTOK}{path}', json_body=body,
                              headers={'Authorization': f'Bearer {self.token()}'}).json()
        err = r.get('error', {})
        if err.get('code', 'ok') != 'ok':
            raise ErrorAPI(limpio(f'TikTok: {err.get("code")} {err.get("message", "")}'))
        return r.get('data', {})

    def estado(self, pid):
        return self._post('/v2/post/publish/status/fetch/', {'publish_id': pid})

    @staticmethod
    def partes(n):
        """Reglas de TikTok: hasta 64 MB va en una sola parte; si no, partes de 10 MB y la última junta el resto."""
        if n <= 64 * 1024 * 1024:
            return n, 1
        chunk = 10 * 1024 * 1024
        return chunk, n // chunk

    def publicar(self, item, red, st, guardar):
        pid = st.get('publish_id')
        if pid:   # un intento anterior se cortó: si terminó, listo; si no, se sube de nuevo
            try:
                return self._terminar(st, self._esperar(pid, hasta=120))
            except ErrorAPI:
                st.pop('publish_id', None)
        datos = (ROOT / item['video']).read_bytes()
        n = len(datos)
        chunk, cuantas = self.partes(n)
        fuente = {'source': 'FILE_UPLOAD', 'video_size': n, 'chunk_size': chunk, 'total_chunk_count': cuantas}
        if self.modo == 'directo':
            info = self._post('/v2/post/publish/creator_info/query/', {})
            opciones = info.get('privacy_level_options', [])
            privacidad = os.environ.get('TIKTOK_PRIVACIDAD') or 'PUBLIC_TO_EVERYONE'
            if privacidad not in opciones:
                privacidad = 'SELF_ONLY'
            d = self._post('/v2/post/publish/video/init/', {'post_info': {
                'title': texto(item)[:2200], 'privacy_level': privacidad, 'disable_comment': False,
                'disable_duet': False, 'disable_stitch': False, 'video_cover_timestamp_ms': 1600,
                'is_aigc': bool(item.get('ia'))}, 'source_info': fuente})
        else:
            d = self._post('/v2/post/publish/inbox/video/init/', {'source_info': fuente})
        st['publish_id'] = d['publish_id']
        guardar()
        for i in range(cuantas):
            ini = i * chunk
            fin = n if i == cuantas - 1 else ini + chunk
            self.http.request('PUT', d['upload_url'], body=datos[ini:fin], headers={
                'Content-Type': 'video/mp4', 'Content-Range': f'bytes {ini}-{fin - 1}/{n}'})
        self._terminar(st, self._esperar(d['publish_id']))

    def _esperar(self, pid, hasta=600):
        def listo():
            d = self.estado(pid)
            if d.get('status') == 'FAILED':
                raise ErrorAPI(f'TikTok no procesó el video: {d.get("fail_reason", "")}')
            return d if d.get('status') in ('SEND_TO_USER_INBOX', 'PUBLISH_COMPLETE') else None
        return esperar(self.espera, hasta, listo)

    def _terminar(self, st, d):
        if d.get('status') == 'SEND_TO_USER_INBOX':
            st.update(estado='borrador', nota='está en tu bandeja de TikTok: abrila y tocá Publicar')
        else:
            ids = d.get('publicaly_available_post_id') or []
            st.update(estado='publicado', id=str(ids[0]) if ids else '',
                      link=f'https://www.tiktok.com/@pepa.minera/video/{ids[0]}' if ids else '')

    def metricas(self, st):
        return {}

    def cuenta(self):
        r = self.http.request('GET', f'{TIKTOK}/v2/user/info/', params={'fields': 'display_name'},
                              headers={'Authorization': f'Bearer {self.token()}'}).json()
        return {'nombre': r.get('data', {}).get('user', {}).get('display_name')}


UPLOADPOST = 'https://api.upload-post.com/api'


def multipart(campos, archivos):
    """Arma un cuerpo multipart/form-data. campos: [(nombre, valor)]; archivos: [(nombre, ruta)]."""
    borde = 'pepa' + uuid.uuid4().hex
    partes = []
    for k, v in campos:
        partes.append(f'--{borde}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
    for k, p in archivos:
        p = Path(p)
        tipo = 'video/mp4' if p.suffix == '.mp4' else 'image/jpeg'
        partes.append(f'--{borde}\r\nContent-Disposition: form-data; name="{k}"; filename="{p.name}"\r\n'
                      f'Content-Type: {tipo}\r\n\r\n'.encode() + p.read_bytes() + b'\r\n')
    partes.append(f'--{borde}--\r\n'.encode())
    return b''.join(partes), f'multipart/form-data; boundary={borde}'


def buscar_link(d, red):
    """Busca el link del post en la respuesta de Upload-Post (la forma exacta varía según la red)."""
    if isinstance(d, dict):
        for k in ('post_url', 'url', 'permalink', 'link'):
            v = d.get(k)
            if isinstance(v, str) and v.startswith('http') and 'upload-post.com' not in v:
                return v
        orden = sorted(d.items(), key=lambda kv: kv[0] != red)        # primero lo que dice la red
        for _, v in orden:
            r = buscar_link(v, red)
            if r:
                return r
    elif isinstance(d, list):
        for v in d:
            r = buscar_link(v, red)
            if r:
                return r
    return ''


def fallo_en(d, red):
    """Devuelve el error si la respuesta dice que esa red falló."""
    if not isinstance(d, dict):
        return ''
    if d.get('success') is False:
        return str(d.get('error') or d.get('message') or d)[:300]
    res = d.get('results') or d.get('result') or {}
    sub = res.get(red) if isinstance(res, dict) else None
    if isinstance(sub, dict) and (sub.get('success') is False or sub.get('error')):
        return str(sub.get('error') or sub.get('message') or sub)[:300]
    return ''


class UploadPost:
    """Publica en Instagram, YouTube y TikTok a través de Upload-Post (upload-post.com).
    Las cuentas se conectan una vez en la web de Upload-Post, con el login normal de cada red:
    no hace falta app de Meta, ni página de Facebook, ni app de TikTok.
    Secreto: UPLOADPOST_API_KEY. Variable opcional: UPLOADPOST_USER (el perfil; por defecto pepaminera)."""
    nombre = 'Upload-Post'
    RED = {'instagram': 'instagram', 'instagram_reel': 'instagram', 'youtube': 'youtube', 'tiktok': 'tiktok'}

    def __init__(self, http, espera=5):
        self.http, self.espera = http, espera
        self.key = os.environ.get('UPLOADPOST_API_KEY', '')
        self.user = os.environ.get('UPLOADPOST_USER') or 'pepaminera'
        tapar(self.key)

    def configurado(self):
        return bool(self.key)

    def _h(self, extra=None):
        return {'Authorization': f'Apikey {self.key}', **(extra or {})}

    def publicar(self, item, red, st, guardar):
        plat = self.RED[red]
        cap = texto(item)
        campos = [('user', self.user), ('platform[]', plat), ('async_upload', 'false')]
        archivos = []
        if red == 'instagram' and item.get('imagenes'):
            camino = '/upload_photos'
            campos += [('title', cap)]
            alt = ROOT / Path(item['caption']).with_name('alt_text.txt')
            if alt.exists():
                campos.append(('alt_text', alt.read_text(encoding='utf-8').strip().splitlines()[0][:1000]))
            archivos = [('photos[]', ROOT / i) for i in item['imagenes'][:10]]
        else:
            camino = '/upload'
            archivos = [('video', ROOT / item['video'])]
            if plat == 'youtube':
                campos += [('title', titulo_yt(item)), ('description', cap), ('categoryId', '25'),
                           ('privacyStatus', os.environ.get('YT_PRIVACIDAD') or 'public')]
                campos += [('tags[]', t) for t in hashtags(cap)[:5]]
            else:
                campos += [('title', cap)]
            if plat == 'instagram':
                campos.append(('media_type', 'REELS'))
                if item.get('portada'):
                    campos.append(('cover_url', raw_url(item['portada'])))
            if plat == 'tiktok':
                if (os.environ.get('TIKTOK_MODO') or 'directo') == 'borrador':
                    campos.append(('upload_to_draft', 'true'))
                else:
                    campos.append(('privacy_level', os.environ.get('TIKTOK_PRIVACIDAD') or 'PUBLIC_TO_EVERYONE'))
                if item.get('ia'):
                    campos.append(('is_aigc', 'true'))
        if item.get('ia') and plat == 'instagram':
            campos.append(('is_ai_generated', 'true'))
        cuerpo, tipo = multipart(campos, archivos)
        # la misma clave en un reintento evita que salga dos veces
        h = self._h({'Content-Type': tipo, 'Idempotency-Key': f'{item["id"]}-{red}'})
        d = self.http.request('POST', UPLOADPOST + camino, body=cuerpo, headers=h, timeout=900).json()
        st['respuesta'] = limpio(json.dumps(d, ensure_ascii=False))[:600]
        if d.get('request_id'):
            st['request_id'] = d['request_id']
        error = fallo_en(d, plat)
        if error:
            raise ErrorAPI(f'Upload-Post: {error}')
        if d.get('pending_approval'):
            st.update(estado='borrador', nota='quedó esperando aprobación en Upload-Post')
            return
        link = buscar_link(d.get('results', d), plat)
        if not link and st.get('request_id'):        # todavía procesando: se espera el resultado
            try:
                s = esperar(self.espera, 600, lambda: self._estado(st['request_id'], plat))
                link = buscar_link(s, plat)
            except ErrorAPI as e:
                st['nota'] = f'Upload-Post lo recibió; el link llega después ({e})'
        if plat == 'tiktok' and (os.environ.get('TIKTOK_MODO') or 'directo') == 'borrador':
            st.update(estado='borrador', nota='está en tus borradores de TikTok: abrilo y tocá Publicar')
            return
        st.update(estado='publicado', link=link)

    def _estado(self, rid, plat):
        d = self.http.request('GET', UPLOADPOST + '/uploadposts/status', params={'request_id': rid},
                              headers=self._h()).json()
        error = fallo_en(d, plat)
        if error:
            raise ErrorAPI(f'Upload-Post: {error}')
        txt = json.dumps(d).lower()
        if any(s in txt for s in ('"pending"', '"processing"', '"in_progress"', '"queued"')):
            return None
        return d

    def metricas(self, st):
        rid = st.get('request_id')
        if not rid:
            return {}
        try:
            d = self.http.request('GET', f'{UPLOADPOST}/uploadposts/post-analytics/{rid}',
                                  headers=self._h()).json()
        except ErrorAPI:
            return {}
        out = {}
        for k in ('views', 'likes', 'comments', 'shares', 'saves', 'reach', 'impressions'):
            v = re.search(rf'"{k}"\s*:\s*(\d+)', json.dumps(d))
            if v:
                out[k] = int(v.group(1))
        return out

    def cuenta(self):
        d = self.http.request('GET', UPLOADPOST + '/uploadposts/users', headers=self._h()).json()
        self.forma = forma(d)
        perfiles = []

        def juntar(x):          # todos los dicts con "username", de afuera hacia adentro
            if isinstance(x, dict):
                if isinstance(x.get('username'), str):
                    perfiles.append(x)
                for v in x.values():
                    juntar(v)
            elif isinstance(x, list):
                for v in x:
                    juntar(v)
        juntar(d)
        p = next((p for p in perfiles if p['username'] == self.user), None)
        if not p:
            return {'perfil': self.user, 'aviso': f'no encontré el perfil «{self.user}» en Upload-Post',
                    'perfiles': sorted({q['username'] for q in perfiles})[:10]}
        return {'perfil': self.user, 'redes_conectadas': conectadas(p)}


PLATAFORMAS = ('instagram', 'youtube', 'tiktok', 'facebook', 'threads', 'x', 'linkedin', 'pinterest')


def conectadas(perfil):
    """Qué redes figuran conectadas en un perfil de Upload-Post."""
    hay = set()

    def ver(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if k in PLATAFORMAS and v:
                    apagada = isinstance(v, dict) and (v.get('connected') is False or v.get('is_connected') is False)
                    if not apagada:
                        hay.add(k)
                ver(v)
        elif isinstance(x, list):
            for v in x:
                ver(v)
    ver(perfil)
    return sorted(hay)


def forma(x, prof=0):
    """La forma de una respuesta (claves y tipos), sin ningún valor: sirve para ajustar el código sin exponer datos."""
    if isinstance(x, dict):
        if prof >= 4:
            return 'dict'
        return {('…' if '@' in str(k) else str(k)): forma(v, prof + 1) for k, v in list(x.items())[:20]}
    if isinstance(x, list):
        return [forma(x[0], prof + 1)] if x else []
    return type(x).__name__


def guardar_secreto(nombre, valor):
    """TikTok a veces renueva su clave: la guarda en los secretos del repo (necesita GH_PAT_SECRETOS)."""
    pat = os.environ.get('GH_PAT_SECRETOS')
    if not (EN_ACTIONS and pat):
        print(f'  aviso: {nombre} cambió y no lo pude guardar (falta GH_PAT_SECRETOS). Ver docs/automatizacion.md')
        return False
    env = dict(os.environ, GH_TOKEN=pat)
    r = subprocess.run(['gh', 'secret', 'set', nombre, '--repo', REPO], input=valor, text=True, env=env,
                       capture_output=True)
    print(f'  {nombre}: ' + ('guardado' if r.returncode == 0 else 'no se pudo guardar: ' + limpio(r.stderr)[:200]))
    return r.returncode == 0


def clientes(http, espera=5):
    """Cada red usa su conexión directa si tiene las claves; si no, Upload-Post (si está su clave)."""
    ig, yt, tt = Instagram(http, espera), YouTube(http), TikTok(http, espera)
    up = UploadPost(http, espera)
    directos = {'instagram': ig, 'instagram_reel': ig, 'youtube': yt, 'tiktok': tt}
    # UPLOADPOST_REDES limita qué redes van por Upload-Post (el plan gratis no incluye TikTok)
    por_up = {r.strip() for r in (os.environ.get('UPLOADPOST_REDES') or 'instagram').split(',')}
    return {r: up if (up.configurado() and not c.configurado() and UploadPost.RED[r] in por_up) else c
            for r, c in directos.items()}


# ---------------------------------------------------------------- cola

def ruta(pid):
    return COLA / f'{pid}.json'


def cargar(pid):
    p = ruta(pid)
    if not p.exists():
        sys.exit(f'No está en la cola: {pid}')
    return json.loads(p.read_text(encoding='utf-8'))


def guardar_item(item):
    COLA.mkdir(exist_ok=True)
    ruta(item['id']).write_text(json.dumps(item, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def todos():
    return [json.loads(p.read_text(encoding='utf-8')) for p in sorted(COLA.glob('*.json'))]


def validar(item):
    """Avisos antes de que una red lo rechace."""
    avisos = []
    cap = texto(item)
    if len(cap) > 2200:
        avisos.append(f'la descripción tiene {len(cap)} caracteres (Instagram acepta 2200)')
    if len(hashtags(cap)) > 5:
        avisos.append(f'tiene {len(hashtags(cap))} hashtags (la regla de Pepa es 5 como máximo)')
    imgs = item.get('imagenes', [])
    if 'instagram' in item['redes']:
        if not 2 <= len(imgs) <= 10:
            avisos.append(f'un carrusel de Instagram lleva de 2 a 10 imágenes (hay {len(imgs)})')
        for i in imgs:
            if (ROOT / i).stat().st_size > 8 * 1024 * 1024:
                avisos.append(f'{i} pesa más de 8 MB')
    if item.get('video'):
        v = ROOT / item['video']
        dur = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(v)],
                             capture_output=True, text=True).stdout.strip()
        if dur:
            d = float(dur)
            if d < 3:
                avisos.append('el video dura menos de 3 s')
            if d > 180 and 'youtube' in item['redes']:
                avisos.append(f'el video dura {d:.0f} s: en YouTube no va a ser Short (máximo 3 min)')
    return avisos


def cmd_agregar(a):
    pid = a.id
    pub = ROOT / 'publish' / pid
    if ruta(pid).exists() and not a.forzar:
        sys.exit(f'{pid} ya está en la cola (usá --forzar para rehacerlo)')
    imgs = sorted(p.relative_to(ROOT).as_posix() for p in pub.glob('[0-9][0-9].jpg'))
    redes = [r.strip() for r in a.redes.split(',') if r.strip()]
    for r in redes:
        if r not in ('instagram', 'instagram_reel', 'youtube', 'tiktok'):
            sys.exit(f'Red desconocida: {r}')
    video = a.video
    if video:       # siempre relativo al repo: GitHub Actions lo baja de ahí
        v = Path(video).resolve()
        if not v.exists() or ROOT.resolve() not in v.parents:
            sys.exit(f'El video tiene que estar dentro del repo: {video}')
        video = v.relative_to(ROOT.resolve()).as_posix()
    if not imgs and 'instagram' in redes:          # un video suelto va a Instagram como reel
        redes = ['instagram_reel' if r == 'instagram' else r for r in redes]
    necesita_video = any(r in redes for r in ('instagram_reel', 'youtube', 'tiktok'))
    if necesita_video and not video:
        cand = pub / 'reel_animado.mp4'
        if not cand.exists() and (ROOT / 'posts' / f'{pid}.json').exists():
            print('Armando el carrusel animado (reel_animado.py, sin créditos)...')
            subprocess.run([sys.executable, str(ROOT / 'pipeline' / 'reel_animado.py'), f'posts/{pid}.json',
                            str(cand)], cwd=ROOT, check=True)
        if cand.exists():
            video = cand.relative_to(ROOT).as_posix()
        else:
            print('Aviso: no hay video; quedan afuera YouTube, TikTok y el reel.')
            redes = [r for r in redes if r == 'instagram']
    cap = pub / 'caption.txt'
    if not cap.exists():
        sys.exit(f'Falta {cap.relative_to(ROOT)} (corré pipeline/publicar.py {pid})')
    item = {
        'id': pid, 'tipo': 'carrusel' if imgs else 'video', 'cuando': leer_hora(a.cuando) if a.cuando else None,
        'aprobado': False, 'aprobado_en': None,
        'imagenes': imgs if 'instagram' in redes else [],
        'video': video, 'caption': cap.relative_to(ROOT).as_posix(),
        'redes': {r: {'estado': 'pendiente', 'intentos': 0} for r in redes},
        'agregado_en': ahora().isoformat(timespec='seconds'),
    }
    portada = pub / 'portada_reel.jpg'
    if video and portada.exists():
        item['portada'] = portada.relative_to(ROOT).as_posix()
    if a.titulo:
        item['titulo'] = a.titulo
    if a.ia:
        item['ia'] = True
    for av in validar(item):
        print('Aviso:', av)
    guardar_item(item)
    print(f'En la cola: {pid} -> {", ".join(redes)}; sin aprobar' +
          (f', para el {item["cuando"][:16].replace("T", " ")}' if item['cuando'] else ', sin horario'))


def cmd_aprobar(a):
    item = cargar(a.id)
    if a.cuando:
        item['cuando'] = leer_hora(a.cuando)
    if not item.get('cuando'):
        sys.exit('Falta el horario: aprobar ID --cuando "AAAA-MM-DD HH:MM"')
    solo = {r.strip() for r in (a.solo or '').split(',') if r.strip()}
    for r, st in item['redes'].items():
        if solo and r not in solo and st['estado'] in ('pendiente', 'vencido'):
            st.update(estado='manual', nota='se sube a mano (video y texto en publish/)')
        elif st['estado'] in ('vencido', 'manual') and (not solo or r in solo):
            st.update(estado='pendiente', intentos=0)
            st.pop('nota', None)
    item.update(aprobado=True, aprobado_en=ahora().isoformat(timespec='seconds'))
    guardar_item(item)
    print(f'Aprobado: {a.id}, sale el {item["cuando"][:16].replace("T", " ")} (hora Argentina)')


def cmd_simple(a):
    if a.cmd == 'pausar-todo':
        COLA.mkdir(exist_ok=True)
        PAUSA.write_text(f'Pausado el {ahora():%Y-%m-%d %H:%M}\n', encoding='utf-8')
        return print('Cola pausada: no sale nada hasta `reanudar-todo`.')
    if a.cmd == 'reanudar-todo':
        PAUSA.unlink(missing_ok=True)
        return print('Cola en marcha.')
    item = cargar(a.id)
    if a.cmd == 'quitar':
        ruta(a.id).unlink()
        return print(f'Quitado de la cola: {a.id}')
    if a.cmd == 'desaprobar':
        item['aprobado'] = False
    if a.cmd == 'reintentar':
        for st in item['redes'].values():
            if st['estado'] in ('error', 'vencido'):
                st.update(estado='pendiente', intentos=0, error='')
    guardar_item(item)
    print(f'{a.cmd}: {a.id}')


MARCAS = {'pendiente': '·', 'publicado': '✔', 'borrador': '✎', 'error': '✘', 'vencido': '⌛', 'manual': '✋'}


def cmd_estado(a):
    items = todos()
    if PAUSA.exists():
        print('⏸  COLA PAUSADA (cola/PAUSA)')
    if not items:
        return print('La cola está vacía.')
    for it in items:
        cuando = (it.get('cuando') or 'sin horario')[:16].replace('T', ' ')
        ok = 'aprobado' if it.get('aprobado') else 'SIN APROBAR'
        redes = '  '.join(f'{MARCAS.get(st["estado"], "?")} {r}' for r, st in it['redes'].items())
        print(f'{it["id"]:<40} {cuando:<17} {ok:<12} {redes}')
        for r, st in it['redes'].items():
            if st.get('link'):
                print(f'{"":<42}{r}: {st["link"]}')
            if st.get('error'):
                print(f'{"":<42}{r}: error ({st.get("intentos", 0)}): {st["error"][:140]}')
            if st.get('nota') and st['estado'] != 'publicado':
                print(f'{"":<42}{r}: {st["nota"]}')


def publicar(http, simular=False, ya=None, espera=5, reloj=ahora):
    """Sube lo aprobado cuya hora llegó. Devuelve la lista de (id, red, estado) que tocó."""
    if PAUSA.exists() and not ya:
        print('Cola pausada (cola/PAUSA): no se publica nada.')
        return []
    cs, hechos, now = clientes(http, espera), [], reloj()
    for item in todos():
        if ya and item['id'] != ya:
            continue
        if not item.get('aprobado') or not item.get('cuando'):
            if ya:
                print(f'{item["id"]}: no está aprobado, no se publica.')
            continue
        cuando = datetime.fromisoformat(item['cuando'])
        if not ya and now < cuando:
            continue
        pendientes = {r: st for r, st in item['redes'].items() if st['estado'] == 'pendiente'}
        if not pendientes:
            continue
        if not ya and now - cuando > MAX_ATRASO:
            for r, st in pendientes.items():
                st.update(estado='vencido', nota=f'no salió a tiempo (más de 3 h tarde); se puede reaprobar')
                hechos.append((item['id'], r, 'vencido'))
            if not simular:
                guardar_item(item)
            print(f'{item["id"]}: vencido, no se sube (la hora era {item["cuando"][:16]})')
            continue

        def guardar(it=item):
            if not simular:
                guardar_item(it)
        for r, st in pendientes.items():
            c = cs[r]
            if not c.configurado():
                st['nota'] = f'faltan las claves de {c.nombre} en GitHub'
                print(f'{item["id"]} -> {r}: faltan las claves, queda pendiente')
                continue
            print(f'{item["id"]} -> {r}: subiendo...')
            try:
                c.publicar(item, r, st, guardar)
                st.pop('error', None)
                st['publicado_en'] = reloj().isoformat(timespec='seconds')
                print(f'  {st["estado"]}: {st.get("link") or st.get("nota", "")}')
            except Exception as e:      # cualquier falla: se anota y se reintenta en la próxima vuelta
                st['intentos'] = st.get('intentos', 0) + 1
                st['error'] = limpio(e)[:400]
                if st['intentos'] >= MAX_INTENTOS:
                    st['estado'] = 'error'
                print(f'  falló ({st["intentos"]}/{MAX_INTENTOS}): {st["error"]}')
            hechos.append((item['id'], r, st['estado']))
            guardar()
        guardar()
    return hechos


class HTTPSimulada:
    """Responde como las APIs, sin salir a internet: sirve para --simular y para las pruebas."""

    def __init__(self, fallar=None):
        self.llamadas, self.n, self.fallar = [], 0, fallar or {}

    def request(self, method, url, params=None, form=None, json_body=None, body=None, headers=None, timeout=0):
        self.n += 1
        p = urllib.parse.urlsplit(url)
        self.llamadas.append((method, p.netloc + p.path, params, form, json_body, len(body) if body else 0))
        for clave, veces in list(self.fallar.items()):
            if clave in p.netloc + p.path and veces > 0:
                self.fallar[clave] = veces - 1
                raise ErrorAPI(f'{method} {p.netloc}{p.path} -> 500 (simulado)')
        j, h = {}, {}
        if 'oauth2.googleapis.com' in p.netloc or p.path.endswith('/oauth/token/'):
            j = {'access_token': f'tok{self.n}', 'expires_in': 3600}
        elif 'graph.facebook.com' in p.netloc:
            if p.path.endswith('/media_publish'):
                j = {'id': f'1790{self.n}'}
            elif p.path.endswith('/media'):
                j = {'id': f'c{self.n}', 'uri': f'https://rupload.facebook.com/ig-api-upload/{GRAPH_VER}/c{self.n}'}
            elif method == 'GET' and (params or {}).get('fields') == 'permalink':
                j = {'permalink': 'https://www.instagram.com/p/SIMULADO/'}
            elif method == 'GET' and (params or {}).get('fields', '').startswith('status_code'):
                j = {'status_code': 'FINISHED'}
            elif '/insights' in p.path:
                j = {'data': [{'name': 'views', 'values': [{'value': 120}]}, {'name': 'likes', 'values': [{'value': 9}]}]}
            elif method == 'GET':
                j = {'username': 'pepaminera', 'followers_count': 1000, 'media_count': 50}
        elif 'rupload.facebook.com' in p.netloc:
            j = {'success': True}
        elif p.path.endswith('/upload/youtube/v3/videos') and method == 'POST':
            h = {'Location': 'https://www.googleapis.com/upload/youtube/v3/videos?upload_id=SIM'}
        elif 'googleapis.com' in p.netloc and method == 'PUT':
            j = {'id': 'SIMyt123'}
        elif p.path.endswith('/youtube/v3/channels'):
            j = {'items': [{'contentDetails': {'relatedPlaylists': {'uploads': 'UUsim'}},
                            'snippet': {'title': 'Pepa Minera'}, 'statistics': {'subscriberCount': '50'}}]}
        elif p.path.endswith('/youtube/v3/playlistItems'):
            j = {'items': []}
        elif p.path.endswith('/youtube/v3/videos'):
            j = {'items': [{'statistics': {'viewCount': '300', 'likeCount': '12', 'commentCount': '2'}}]}
        elif 'upload-post.com' in p.netloc:
            plat = re.search(rb'name="platform\[\]"\r\n\r\n(\w+)', body or b'')
            plat = plat.group(1).decode() if plat else 'instagram'
            if p.path.endswith('/uploadposts/users'):
                j = {'profiles': [{'username': 'pepaminera', 'social_accounts': {'instagram': 'pepaminera'}}]}
            elif '/post-analytics/' in p.path:
                j = {'instagram': {'views': 80, 'likes': 7}}
            else:
                links = {'instagram': 'https://www.instagram.com/p/UPSIM/', 'youtube': 'https://youtube.com/shorts/UPSIM',
                         'tiktok': 'https://www.tiktok.com/@pepa.minera/video/1'}
                j = {'success': True, 'request_id': f'req{self.n}',
                     'results': {plat: {'success': True, 'url': links[plat]}}}
        elif 'tiktokapis.com' in p.netloc:
            if p.path.endswith('/init/'):
                j = {'data': {'publish_id': f'v_inbox_{self.n}', 'upload_url': 'https://open-upload.tiktokapis.com/up?x=1'},
                     'error': {'code': 'ok'}}
            elif p.path.endswith('/status/fetch/'):
                j = {'data': {'status': 'SEND_TO_USER_INBOX'}, 'error': {'code': 'ok'}}
            elif p.path.endswith('/creator_info/query/'):
                j = {'data': {'privacy_level_options': ['SELF_ONLY']}, 'error': {'code': 'ok'}}
            elif p.path.endswith('/user/info/'):
                j = {'data': {'user': {'display_name': 'pepa.minera', 'follower_count': 800}}, 'error': {'code': 'ok'}}
            else:
                j = {'error': {'code': 'ok'}}
        return Respuesta(200, h, json.dumps(j).encode())


def cmd_vence(a):
    """Para GitHub Actions: las carpetas que hacen falta para lo que toca publicar ahora (vacío si no hay nada)."""
    if PAUSA.exists() and not a.ya:
        return
    now, carpetas = ahora(), set()
    for it in todos():
        if a.ya and it['id'] != a.ya:
            continue
        if not it.get('aprobado') or not it.get('cuando'):
            continue
        if not a.ya and now < datetime.fromisoformat(it['cuando']):
            continue
        if not any(st['estado'] == 'pendiente' for st in it['redes'].values()):
            continue
        for f in it.get('imagenes', []) + [it.get('video'), it.get('portada'), it.get('caption')]:
            if f:
                carpetas.add(Path(f).parent.as_posix())
    print(' '.join(sorted(carpetas)))


def cmd_publicar(a):
    if a.simular:
        os.environ.setdefault('PEPA_SHA', 'SIMULADO')
        for k in ('IG_USER_ID', 'IG_TOKEN', 'YT_CLIENT_ID', 'YT_CLIENT_SECRET', 'YT_REFRESH_TOKEN',
                  'TIKTOK_CLIENT_KEY', 'TIKTOK_CLIENT_SECRET', 'TIKTOK_REFRESH_TOKEN'):
            os.environ.setdefault(k, f'simulado-{k.lower()}')
        http = HTTPSimulada()
        hechos = publicar(http, simular=True, ya=a.ya, espera=0)
        print(f'\nSimulación: {len(hechos)} subidas, {len(http.llamadas)} llamadas a las APIs; no se guardó nada.')
        for m, u, *_ in http.llamadas:
            print(f'  {m:<4} {u}')
        return
    hechos = publicar(HTTP(), ya=a.ya)
    if not hechos:
        print('Nada para publicar ahora.')
    fallas = [f'{pid} en {red}' for pid, red, est in hechos if est == 'error']
    if fallas:      # el workflow sale en rojo y GitHub le manda un mail a Legui
        sys.exit('No se pudo publicar después de 3 intentos: ' + ', '.join(fallas))


def cmd_metricas(a):
    http = HTTPSimulada() if a.simular else HTTP()
    if a.simular:
        for k in ('IG_USER_ID', 'IG_TOKEN', 'YT_CLIENT_ID', 'YT_CLIENT_SECRET', 'YT_REFRESH_TOKEN'):
            os.environ.setdefault(k, 'simulado')
    cs = clientes(http)
    dest = ROOT / 'metricas' / 'redes.json'
    datos = json.loads(dest.read_text(encoding='utf-8')) if dest.exists() else {'posts': {}}
    datos['actualizado'] = ahora().isoformat(timespec='seconds')
    datos['cuenta'] = {}
    for red in ('instagram', 'youtube', 'tiktok'):
        c = cs[red]
        if c.configurado():
            try:
                datos['cuenta'][red] = c.cuenta()
            except Exception as e:
                print(f'{red}: no pude leer la cuenta: {limpio(e)[:200]}')
    filas = []
    for it in todos():
        for red, st in it['redes'].items():
            c = cs[red]
            if st.get('estado') != 'publicado' or not c.configurado():
                continue
            try:
                m = c.metricas(st)
            except Exception as e:
                print(f'{it["id"]} {red}: {limpio(e)[:200]}')
                continue
            if m:
                datos['posts'].setdefault(it['id'], {})[red] = m
                filas += [(it['id'], red, k, v) for k, v in m.items()]
    if a.simular:
        print(json.dumps(datos, ensure_ascii=False, indent=1)[:1500])
        return
    dest.parent.mkdir(exist_ok=True)
    dest.write_text(json.dumps(datos, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    hist = ROOT / 'metricas' / 'redes_historial.csv'
    nuevo = not hist.exists()
    with hist.open('a', encoding='utf-8') as f:
        if nuevo:
            f.write('fecha,post_id,red,metrica,valor\n')
        hoy = ahora().strftime('%Y-%m-%d')
        f.writelines(f'{hoy},{pid},{red},{k},{v}\n' for pid, red, k, v in filas)
    print(f'Métricas: {len(filas)} valores de {len(datos["posts"])} posts -> metricas/redes.json')


def cmd_chequear(a, http=None):
    """Prueba las claves de cada red sin publicar nada. Con --guardar deja el resultado en un archivo
    (sin claves ni datos personales), para verlo sin entrar a los registros de GitHub Actions."""
    cs = clientes(http or HTTP())
    filas, formas = [], {}
    for red, nombre in (('instagram', 'Instagram'), ('youtube', 'YouTube'), ('tiktok', 'TikTok')):
        c = cs[red]
        via = 'Upload-Post' if isinstance(c, UploadPost) else 'directo'
        if not c.configurado():
            est = 'faltan las claves'
        else:
            try:
                info = c.cuenta()
                if isinstance(c, UploadPost):
                    formas['GET /uploadposts/users'] = c.forma
                    if 'aviso' in info:
                        est = f'la clave anda, pero {info["aviso"]} (perfiles: {", ".join(info["perfiles"]) or "ninguno"})'
                    elif UploadPost.RED[red] in info['redes_conectadas']:
                        est = f'OK: perfil {info["perfil"]}, {nombre} conectado'
                    else:
                        est = (f'la clave anda, pero {nombre} no figura conectado en el perfil {info["perfil"]} '
                               f'(conectadas: {", ".join(info["redes_conectadas"]) or "ninguna"})')
                else:
                    est = 'OK: ' + ', '.join(f'{k}: {v}' for k, v in info.items())
            except Exception as e:
                est = 'las claves no andan: ' + limpio(e)[:300]
        filas.append((nombre, via, est))
        print(f'{nombre} ({via}): {est}')
    modo = os.environ.get('TIKTOK_MODO') or ('directo' if isinstance(cs['tiktok'], UploadPost) else 'borrador')
    print('Modo TikTok:', modo)
    if getattr(a, 'guardar', None):
        out = [f'# Conexión con las redes', '',
               f'Revisado el {ahora():%Y-%m-%d %H:%M} (hora Argentina) por `redes.py chequear`. No se publicó nada.', '',
               '| Red | Por dónde | Estado |', '|---|---|---|']
        out += [f'| {n} | {v} | {limpio(e).replace("|", "/")} |' for n, v, e in filas]
        if formas:
            out += ['', '<details><summary>Forma de las respuestas (solo claves y tipos, sin datos)</summary>', '']
            for k, v in formas.items():
                out += [f'`{k}`', '', '```json', json.dumps(v, ensure_ascii=False, indent=1), '```', '']
            out += ['</details>']
        destino = ROOT / a.guardar
        if getattr(a, 'si_cambia', False) and destino.exists():
            antes = destino.read_text(encoding='utf-8').splitlines()
            if antes[3:] == out[3:]:           # mismo resultado: no se reescribe (evita un commit por vuelta)
                return print('Sin cambios en la conexión.')
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text('\n'.join(out) + '\n', encoding='utf-8')
        print(f'Guardado en {a.guardar}')


def cmd_tiktok_canjear(a):
    """Cambia el código que da TikTok al autorizar la app por la clave larga, y la guarda en los secretos."""
    key, secret = os.environ.get('TIKTOK_CLIENT_KEY', ''), os.environ.get('TIKTOK_CLIENT_SECRET', '')
    redirect = os.environ.get('TIKTOK_REDIRECT_URI', '')
    tapar(secret)
    if not (key and secret and redirect):
        sys.exit('Faltan TIKTOK_CLIENT_KEY, TIKTOK_CLIENT_SECRET o TIKTOK_REDIRECT_URI')
    codigo = urllib.parse.unquote(a.codigo.strip())
    tapar(codigo)
    r = HTTP().request('POST', f'{TIKTOK}/v2/oauth/token/', form={
        'client_key': key, 'client_secret': secret, 'code': codigo, 'grant_type': 'authorization_code',
        'redirect_uri': redirect}).json()
    if 'refresh_token' not in r:
        sys.exit(limpio(f'TikTok no aceptó el código: {r.get("error")} {r.get("error_description", "")}'))
    tapar(r['refresh_token']); tapar(r.get('access_token', ''))
    print('Permisos que dio TikTok:', r.get('scope'))
    if not guardar_secreto('TIKTOK_REFRESH_TOKEN', r['refresh_token']):
        sys.exit('No se pudo guardar TIKTOK_REFRESH_TOKEN: falta GH_PAT_SECRETOS')


def main(argv=None):
    ap = argparse.ArgumentParser(description='Cola de publicación de Pepa Minera')
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('agregar')
    p.add_argument('id'); p.add_argument('--cuando'); p.add_argument('--video'); p.add_argument('--titulo')
    p.add_argument('--redes', default='instagram,youtube,tiktok')
    p.add_argument('--ia', action='store_true', help='video hecho con IA (Flow): lo marca en Instagram y TikTok')
    p.add_argument('--forzar', action='store_true')
    p = sub.add_parser('aprobar'); p.add_argument('id'); p.add_argument('--cuando')
    p.add_argument('--solo', help='redes que salen solas (ej. instagram); las demás quedan para subir a mano')
    for c in ('desaprobar', 'quitar', 'reintentar'):
        sub.add_parser(c).add_argument('id')
    for c in ('pausar-todo', 'reanudar-todo', 'estado'):
        sub.add_parser(c)
    p = sub.add_parser('chequear')
    p.add_argument('--guardar', help='archivo donde dejar el resultado (ej. cola/CONEXION.md)')
    p.add_argument('--si-cambia', action='store_true', help='con --guardar: reescribe solo si cambió el resultado')
    p = sub.add_parser('publicar'); p.add_argument('--simular', action='store_true'); p.add_argument('--ya')
    sub.add_parser('vence').add_argument('--ya')
    p = sub.add_parser('metricas'); p.add_argument('--simular', action='store_true')
    sub.add_parser('tiktok-canjear').add_argument('codigo')
    a = ap.parse_args(argv)
    {'agregar': cmd_agregar, 'aprobar': cmd_aprobar, 'estado': cmd_estado, 'publicar': cmd_publicar, 'vence': cmd_vence,
     'metricas': cmd_metricas, 'chequear': cmd_chequear, 'tiktok-canjear': cmd_tiktok_canjear}.get(
        a.cmd, cmd_simple)(a)


if __name__ == '__main__':
    main()
