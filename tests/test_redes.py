"""Pruebas del publicador (pipeline/redes.py) con las APIs simuladas: no sale nada a internet.

Uso: python3 -m unittest tests/test_redes.py -v
"""
import json, os, sys, tempfile, unittest
from datetime import timedelta
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'pipeline'))
import redes as R  # noqa: E402

CLAVES = {'IG_USER_ID': '178414', 'IG_TOKEN': 'EAAG-token-secreto-largo', 'YT_CLIENT_ID': 'cid',
          'YT_CLIENT_SECRET': 'yt-secreto-largo', 'YT_REFRESH_TOKEN': '1//yt-refresh-largo',
          'TIKTOK_CLIENT_KEY': 'ttkey', 'TIKTOK_CLIENT_SECRET': 'tt-secreto-largo',
          'TIKTOK_REFRESH_TOKEN': 'rft.tiktok-largo', 'PEPA_SHA': 'abc123'}


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        pub = root / 'publish' / 'p1'
        pub.mkdir(parents=True)
        for i in range(1, 4):
            (pub / f'{i:02d}.jpg').write_bytes(b'\xff\xd8jpeg')
        (pub / 'reel_animado.mp4').write_bytes(b'video' * 100)
        (pub / 'caption.txt').write_text('⛏️🇨🇱 Centinela suma cobre\n\nTexto.\n\n#mineria #Chile #cobre\n', encoding='utf-8')
        self.patches = [mock.patch.object(R, 'ROOT', root), mock.patch.object(R, 'COLA', root / 'cola'),
                        mock.patch.object(R, 'PAUSA', root / 'cola' / 'PAUSA'),
                        mock.patch.dict(os.environ, CLAVES)]
        for p in self.patches:
            p.start()
        self.ahora = R.ahora()
        R.main(['agregar', 'p1'])

    def tearDown(self):
        for p in reversed(self.patches):
            p.stop()
        self.tmp.cleanup()

    def item(self):
        return json.loads((R.COLA / 'p1.json').read_text(encoding='utf-8'))

    def aprobar(self, hace_min=5):
        R.main(['aprobar', 'p1', '--cuando', (self.ahora - timedelta(minutes=hace_min)).strftime('%Y-%m-%d %H:%M')])

    def correr(self, http=None):
        http = http or R.HTTPSimulada()
        return http, R.publicar(http, espera=0, reloj=lambda: self.ahora)


class Cola(Base):
    def test_agregar_queda_sin_aprobar(self):
        it = self.item()
        self.assertFalse(it['aprobado'])
        self.assertEqual(list(it['redes']), ['instagram', 'youtube', 'tiktok'])
        self.assertEqual(len(it['imagenes']), 3)
        self.assertEqual(it['video'], 'publish/p1/reel_animado.mp4')

    def test_sin_aprobar_no_sale_nada(self):
        http, hechos = self.correr()
        self.assertEqual(hechos, [])
        self.assertEqual(http.llamadas, [])

    def test_hora_futura_espera(self):
        R.main(['aprobar', 'p1', '--cuando', (self.ahora + timedelta(hours=1)).strftime('%Y-%m-%d %H:%M')])
        _, hechos = self.correr()
        self.assertEqual(hechos, [])

    def test_publica_las_tres_redes(self):
        self.aprobar()
        http, hechos = self.correr()
        self.assertEqual(sorted(h[1:] for h in hechos),
                         [('instagram', 'publicado'), ('tiktok', 'borrador'), ('youtube', 'publicado')])
        it = self.item()
        self.assertEqual(it['redes']['instagram']['link'], 'https://www.instagram.com/p/SIMULADO/')
        self.assertEqual(it['redes']['youtube']['link'], 'https://youtube.com/shorts/SIMyt123')
        urls = [u for _, u, *_ in http.llamadas]
        # 3 imágenes + el carrusel, y las imágenes van por URL pública fija al commit
        self.assertEqual(sum(u.endswith('/178414/media') for u in urls), 4)
        forms = [f for m, u, p, f, *_ in http.llamadas if u.endswith('/178414/media')]
        self.assertEqual(forms[0]['image_url'], 'https://raw.githubusercontent.com/Legui1994/pepa-minera/abc123/publish/p1/01.jpg')
        self.assertEqual(forms[-1]['media_type'], 'CAROUSEL')
        self.assertIn('Centinela', forms[-1]['caption'])
        self.assertIn('open.tiktokapis.com/v2/post/publish/inbox/video/init/', urls)
        # segunda vuelta: ya está todo, no llama a nada
        http2, hechos2 = self.correr()
        self.assertEqual((hechos2, http2.llamadas), ([], []))

    def test_vence_dice_que_carpetas_bajar(self):
        import io, contextlib
        def vence():
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                R.main(['vence'])
            return out.getvalue().strip()
        self.assertEqual(vence(), '')
        self.aprobar()
        self.assertEqual(vence(), 'publish/p1')
        self.correr()
        self.assertEqual(vence(), '')

    def test_titulo_youtube_sin_emojis(self):
        self.assertEqual(R.titulo_yt(self.item()), 'Centinela suma cobre')

    def test_vencido_y_reaprobar(self):
        self.aprobar(hace_min=5 * 60)
        http, hechos = self.correr()
        self.assertEqual({h[2] for h in hechos}, {'vencido'})
        self.assertEqual(http.llamadas, [])
        self.aprobar()
        _, hechos = self.correr()
        self.assertEqual(len(hechos), 3)

    def test_pausa(self):
        self.aprobar()
        R.main(['pausar-todo'])
        http, hechos = self.correr()
        self.assertEqual((hechos, http.llamadas), ([], []))
        R.main(['reanudar-todo'])
        _, hechos = self.correr()
        self.assertEqual(len(hechos), 3)

    def test_reintenta_y_marca_error(self):
        self.aprobar()
        http = R.HTTPSimulada(fallar={'/upload/youtube/v3/videos': 99})
        for vuelta in range(1, 4):
            self.correr(http)
            yt = self.item()['redes']['youtube']
            self.assertEqual(yt['intentos'], vuelta)
        self.assertEqual(yt['estado'], 'error')
        self.assertEqual(self.item()['redes']['instagram']['estado'], 'publicado')   # una red no frena a las otras
        R.main(['reintentar', 'p1'])
        self.assertEqual(self.item()['redes']['youtube']['estado'], 'pendiente')

    def test_sin_claves_queda_pendiente(self):
        self.aprobar()
        with mock.patch.dict(os.environ, {'TIKTOK_REFRESH_TOKEN': ''}):
            _, hechos = self.correr()
        tt = self.item()['redes']['tiktok']
        self.assertEqual(tt['estado'], 'pendiente')
        self.assertIn('faltan las claves', tt['nota'])
        self.assertEqual(len(hechos), 2)

    def test_instagram_no_publica_dos_veces(self):
        """Si un intento anterior dejó el contenedor y ya salió, no se vuelve a publicar."""
        self.aprobar()
        it = self.item()
        it['redes']['instagram']['contenedor'] = 'c999'
        R.guardar_item(it)

        class YaSalio(R.HTTPSimulada):
            def request(self, method, url, params=None, **kw):
                if method == 'GET' and (params or {}).get('fields', '').startswith('status_code'):
                    self.llamadas.append((method, url, params, None, None, 0))
                    return R.Respuesta(200, {}, b'{"status_code": "PUBLISHED"}')
                return super().request(method, url, params=params, **kw)
        http, _ = self.correr(YaSalio())
        urls = [u for _, u, *_ in http.llamadas]
        self.assertFalse(any(u.endswith('/media') or u.endswith('/media_publish') for u in urls))
        self.assertEqual(self.item()['redes']['instagram']['estado'], 'publicado')

    def test_reel_de_instagram_sube_el_archivo(self):
        R.main(['agregar', 'p1', '--forzar', '--redes', 'instagram_reel'])
        self.aprobar()
        http, hechos = self.correr()
        self.assertEqual(hechos, [('p1', 'instagram_reel', 'publicado')])
        sub = [c for c in http.llamadas if c[1].startswith('rupload.facebook.com')]
        self.assertEqual(sub[0][5], 500)       # mandó los 500 bytes del video

    def test_tiktok_directo_sin_auditar_sale_privado(self):
        self.aprobar()
        with mock.patch.dict(os.environ, {'TIKTOK_MODO': 'directo'}):
            http, _ = self.correr()
        init = [c for c in http.llamadas if c[1].endswith('/publish/video/init/')][0]
        self.assertEqual(init[4]['post_info']['privacy_level'], 'SELF_ONLY')


class Utilidades(unittest.TestCase):
    def test_partes_tiktok(self):
        self.assertEqual(R.TikTok.partes(3_000_000), (3_000_000, 1))
        self.assertEqual(R.TikTok.partes(40 * 2**20), (40 * 2**20, 1))
        chunk, n = R.TikTok.partes(150 * 2**20)
        self.assertEqual((chunk, n), (10 * 2**20, 15))

    def test_no_filtra_claves(self):
        with mock.patch.dict(os.environ, CLAVES):
            msg = R.limpio('error con EAAG-token-secreto-largo en https://x?access_token=abc&y=1')
        self.assertNotIn('EAAG-token', msg)
        self.assertNotIn('abc', msg)

    def test_hora_argentina(self):
        self.assertEqual(R.leer_hora('2026-12-18 12:30'), '2026-12-18T12:30:00-03:00')
        self.assertEqual(R.leer_hora('2026-12-18T15:30:00+00:00'), '2026-12-18T12:30:00-03:00')


class UploadPostPruebas(Base):
    """Con solo UPLOADPOST_API_KEY (sin claves directas) las tres redes salen por Upload-Post."""
    SIN = {k: '' for k in CLAVES if k != 'PEPA_SHA'}

    def test_publica_por_upload_post(self):
        self.aprobar()
        with mock.patch.dict(os.environ, dict(self.SIN, UPLOADPOST_API_KEY='up-clave-secreta-larga',
                                                 UPLOADPOST_REDES='instagram,youtube,tiktok')):
            http, hechos = self.correr()
        it = self.item()
        self.assertEqual({r: st['estado'] for r, st in it['redes'].items()},
                         {'instagram': 'publicado', 'youtube': 'publicado', 'tiktok': 'publicado'})
        self.assertEqual(it['redes']['instagram']['link'], 'https://www.instagram.com/p/UPSIM/')
        caminos = [c[1] for c in http.llamadas]
        self.assertEqual(caminos.count('api.upload-post.com/api/upload_photos'), 1)
        self.assertEqual(caminos.count('api.upload-post.com/api/upload'), 2)
        self.assertNotIn('up-clave-secreta-larga', json.dumps(it))

    def test_sin_ninguna_clave_queda_pendiente(self):
        self.aprobar()
        with mock.patch.dict(os.environ, self.SIN):
            self.correr()
        self.assertTrue(all('faltan las claves' in st['nota'] for st in self.item()['redes'].values()))

    def test_error_de_upload_post_se_anota(self):
        self.aprobar()

        class Falla(R.HTTPSimulada):
            def request(s, method, url, **kw):
                r = super().request(method, url, **kw)
                return R.Respuesta(200, {}, json.dumps({'success': False, 'error': 'cuenta desconectada'}).encode())
        with mock.patch.dict(os.environ, dict(self.SIN, UPLOADPOST_API_KEY='up-clave-secreta-larga')):
            self.correr(Falla())
        ig = self.item()['redes']['instagram']
        self.assertEqual(ig['estado'], 'pendiente')
        self.assertIn('cuenta desconectada', ig['error'])

    def test_solo_instagram_por_upload_post(self):
        self.aprobar()
        env = dict(self.SIN, UPLOADPOST_API_KEY='up-clave-secreta-larga')   # por defecto, solo Instagram
        with mock.patch.dict(os.environ, env):
            self.correr()
        it = self.item()['redes']
        self.assertEqual(it['instagram']['estado'], 'publicado')
        self.assertIn('faltan las claves', it['tiktok']['nota'])

    def test_chequear_deja_el_resultado_sin_la_clave(self):
        import argparse
        with mock.patch.dict(os.environ, dict(self.SIN, UPLOADPOST_API_KEY='up-clave-secreta-larga')):
            R.cmd_chequear(argparse.Namespace(guardar='cola/CONEXION.md'), http=R.HTTPSimulada())
        txt = (R.ROOT / 'cola' / 'CONEXION.md').read_text(encoding='utf-8')
        self.assertIn('| Instagram | Upload-Post | OK: perfil pepaminera, Instagram conectado |', txt)
        self.assertIn('| TikTok | directo | faltan las claves |', txt)
        self.assertNotIn('up-clave-secreta-larga', txt)
        self.assertNotIn('"pepaminera"', txt)          # la forma va sin valores

    def test_chequear_si_cambia_no_reescribe(self):
        import argparse
        dest = R.ROOT / 'cola' / 'CONEXION.md'
        with mock.patch.dict(os.environ, self.SIN):
            R.cmd_chequear(argparse.Namespace(guardar='cola/CONEXION.md', si_cambia=False))
            dest.write_text(dest.read_text(encoding='utf-8').replace('Revisado el', 'Revisado ayer el'), encoding='utf-8')
            R.cmd_chequear(argparse.Namespace(guardar='cola/CONEXION.md', si_cambia=True))
            self.assertIn('Revisado ayer el', dest.read_text(encoding='utf-8'))     # igual: no lo tocó
            with mock.patch.dict(os.environ, {'UPLOADPOST_API_KEY': 'up-clave-secreta-larga'}), \
                    mock.patch.object(R, 'HTTP', R.HTTPSimulada):
                R.cmd_chequear(argparse.Namespace(guardar='cola/CONEXION.md', si_cambia=True))
        txt = dest.read_text(encoding='utf-8')
        self.assertNotIn('Revisado ayer el', txt)                                     # cambió: lo reescribió
        self.assertIn('Instagram | Upload-Post | OK', txt)

    def test_chequear_perfil_con_otro_nombre(self):
        import argparse
        env = dict(self.SIN, UPLOADPOST_API_KEY='up-clave-secreta-larga', UPLOADPOST_USER='otro')
        with mock.patch.dict(os.environ, env):
            R.cmd_chequear(argparse.Namespace(guardar='cola/CONEXION.md'), http=R.HTTPSimulada())
        txt = (R.ROOT / 'cola' / 'CONEXION.md').read_text(encoding='utf-8')
        self.assertIn('no encontré el perfil «otro»', txt)
        self.assertIn('perfiles: pepaminera', txt)

    def test_aprobar_solo_instagram(self):
        R.main(['aprobar', 'p1', '--cuando', (self.ahora - timedelta(minutes=5)).strftime('%Y-%m-%d %H:%M'),
                '--solo', 'instagram'])
        redes = self.item()['redes']
        self.assertEqual(redes['instagram']['estado'], 'pendiente')
        self.assertEqual(redes['tiktok']['estado'], 'manual')
        with mock.patch.dict(os.environ, dict(self.SIN, UPLOADPOST_API_KEY='up-clave-secreta-larga')):
            http, hechos = self.correr()
        self.assertEqual(hechos, [('p1', 'instagram', 'publicado')])
        self.assertEqual(self.item()['redes']['youtube']['estado'], 'manual')

    def test_multipart(self):
        cuerpo, tipo = R.multipart([('user', 'pepaminera'), ('platform[]', 'tiktok')],
                                   [('video', R.ROOT / 'publish/p1/reel_animado.mp4')])
        self.assertIn(b'name="platform[]"\r\n\r\ntiktok', cuerpo)
        self.assertIn(b'filename="reel_animado.mp4"', cuerpo)
        self.assertTrue(tipo.startswith('multipart/form-data; boundary='))


if __name__ == '__main__':
    unittest.main()
