# Automatización de Pepa Minera

Cómo queda armado todo, qué hacen los bots y los pasos para conectar Instagram, YouTube y TikTok (se hacen una sola vez, en más o menos una hora).

## Cómo anda, de punta a punta

```
7:36  Bot del informe diario (Claude)
        ├─ busca noticias y empleos, escribe informes/AAAA-MM-DD.md  → te lo manda a las 8
        └─ arma los 3 carruseles recomendados + el video animado de cada uno
           y los deja en cola/ SIN aprobar  → te manda las 3 vistas previas
Vos   «dale 1 y 3» (o «dale el 2 a las 20:00», o «frená todo»)
        └─ Claude los aprueba en la cola con su horario
Cada 30 min  GitHub Actions (gratis, el repo es público)
        └─ sube lo aprobado cuya hora llegó:
           Instagram → carrusel · YouTube → Short · TikTok → borrador en tu bandeja
        └─ guarda el link de cada red en cola/ID.json
Lunes  GitHub Actions junta vistas, me gusta y comentarios → metricas/redes.json
Al otro día  el informe te cuenta qué salió (con links), qué falló y qué falta
```

Bots semanales del chat del proyecto: competencia (lunes), ideas de diseño (miércoles), programas de video (viernes) y control de créditos de ElevenLabs (todos los días).

## Reglas de seguridad

- **Nada sale sin tu «dale».** Cada post entra a la cola sin aprobar.
- Si la hora de salida pasó hace más de 3 horas (por ejemplo, si GitHub estuvo caído), no se sube: queda «vencido» y se puede volver a aprobar.
- **Freno de mano:** decime «frená todo» y no sale nada hasta que digas «seguí».
- Si una red falla, se reintenta en las 2 vueltas siguientes. Si falla 3 veces, la corrida de GitHub queda en rojo (GitHub suele avisar por mail) y el informe del día siguiente te lo cuenta. Una red que falla no frena a las otras.
- El sistema guarda en qué paso va cada subida, así un reintento no publica dos veces lo mismo.
- El repo es público: las claves van **solo** en los secretos de GitHub, nunca en el chat ni en archivos. El programa no las muestra nunca.

## Camino fácil (recomendado): Upload-Post

Upload-Post (upload-post.com) es un servicio intermediario: conectás Instagram, YouTube y TikTok **una sola vez**, con el login normal de cada red, y el sistema publica a través de él con **una sola clave**. No hace falta página de Facebook, ni app de Meta, ni app de TikTok, ni proyecto de Google.

1. **Instagram, cuenta profesional** (2 minutos, desde el celular): Instagram → tu perfil → ☰ → *Configuración y actividad* → *Tipo de cuenta y herramientas* → *Cambiar a cuenta profesional* → **Creador** → categoría (por ejemplo, «Creador de contenido digital»). Si te ofrece unir una página de Facebook, tocá **Omitir**: no hace falta.
2. **Crear la cuenta en Upload-Post** (en la compu): entrá a app.upload-post.com y registrate con tu Google.
3. **Crear el perfil** llamado `pepaminera` y, dentro de él, tocar *Conectar* en **Instagram**, **YouTube** y **TikTok**. Cada red abre su login normal: entrás con tu usuario y aceptás.
4. **Copiar la clave**: en Upload-Post, sección *API Keys* → generar clave → copiar.
5. **Pegarla en GitHub** (no en el chat): abrí https://github.com/Legui1994/pepa-minera/settings/secrets/actions/new → *Name*: `UPLOADPOST_API_KEY` → *Secret*: pegás la clave → *Add secret*.
6. Avisale a Claude «listo»: corre `chequear` y una prueba.

Si el perfil no se llama `pepaminera`, cargá su nombre en la variable `UPLOADPOST_USER` (Settings → Secrets and variables → Actions → Variables).

**Costo:** el plan gratis sirve para probar (10 subidas por mes) pero no incluye TikTok. Para publicar todos los días en las tres redes hace falta el plan pago más barato (según su web, US$ 24 por mes, o US$ 16 por mes pagando el año).

**TikTok:** por Upload-Post sale publicado directo. Si preferís que quede en borradores para revisarlo, cargá la variable `TIKTOK_MODO` = `borrador`.

Si alguna red tiene cargadas sus claves directas (los pasos de abajo), esa red usa la conexión directa y las demás, Upload-Post.

## Camino gratis (combinado)

Sin pagar nada y sin Facebook:

| Red | Cómo sale | Límite |
|---|---|---|
| Instagram | Upload-Post, plan gratis (pasos 1 a 5 de arriba) | 10 publicaciones por mes |
| YouTube | Conexión directa con Google (paso 2 de abajo) | 100 por día |
| TikTok | Lo subís vos desde el celular, con el video y el texto que deja listos Claude | ninguno |

Por defecto, Upload-Post se usa solo para Instagram. Si pasás a un plan pago, cargá la variable `UPLOADPOST_REDES` = `instagram,youtube,tiktok` (Settings → Secrets and variables → Actions → Variables) para que también suba a YouTube y TikTok.

Con 10 por mes en Instagram, conviene aprobar ahí los 2 o 3 mejores de cada semana; el resto puede salir solo en YouTube y TikTok.

## Camino largo (gratis): conexión directa con cada red

Hacelo desde una computadora, con el navegador. Todo es gratis, pero Instagram exige una página de Facebook y una app de Meta.

### 1. Instagram (unos 20 minutos)

Hace falta que la cuenta de Instagram sea **profesional** (creador o empresa) y esté **unida a una página de Facebook**.

1. Entrá a [developers.facebook.com](https://developers.facebook.com/) → **Mis apps** → **Crear app**. Nombre: «Pepa Publicador». En el caso de uso, elegí el de **Instagram** y, adentro, la **API con inicio de sesión de Facebook**. La app puede quedar en modo desarrollo: así sirve para tus propias cuentas.
2. Abrí el [Explorador de la API Graph](https://developers.facebook.com/tools/explorer/) y elegí tu app. Tocá **Generar token de acceso** y marcá estos permisos: `instagram_basic`, `instagram_content_publish`, `instagram_manage_insights`, `pages_show_list`, `pages_read_engagement` y `business_management`. Aceptá con tu cuenta.
3. Alargá ese token: pegalo en el [Depurador de tokens](https://developers.facebook.com/tools/debug/accesstoken/) y tocá **Ampliar token de acceso**. Copiá el token nuevo.
4. Volvé al Explorador, pegá el token largo y consultá `me/accounts`. Buscá la página de Pepa y copiá su `access_token` y su `id`. Ese es el **token de página**: si salió de un token largo, no vence. Podés confirmarlo en el Depurador: tiene que decir «Caduca: nunca».
5. En el Explorador, consultá `ID_DE_LA_PAGINA?fields=instagram_business_account`. El número que aparece es el **id de la cuenta de Instagram**.

Secretos para GitHub: `IG_USER_ID` (el número del paso 5) e `IG_TOKEN` (el token de página del paso 4).

### 2. YouTube (unos 20 minutos)

1. Entrá a [console.cloud.google.com](https://console.cloud.google.com/) y creá un proyecto: «Pepa Publicador».
2. **APIs y servicios → Biblioteca**: buscá **YouTube Data API v3** y habilitala.
3. **Pantalla de consentimiento de OAuth** (Google Auth Platform):
   - tipo **Externo**;
   - nombre de la app y tu mail;
   - en **Público**, agregá tu mail como usuario de prueba;
   - después tocá **Publicar app** para pasarla a **En producción**.

   No hace falta que Google la verifique para usarla vos. Si queda «En prueba», la clave vence a los 7 días.
4. **Clientes → Crear cliente**, tipo **Aplicación web**. En «URI de redireccionamiento autorizados» poné `https://developers.google.com/oauthplayground`. Copiá el **ID de cliente** y el **secreto**.
5. Entrá al [OAuth Playground](https://developers.google.com/oauthplayground):
   1. Tocá el engranaje → **Use your own OAuth credentials** y pegá el ID y el secreto.
   2. En el cuadro de la izquierda escribí `https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly` y tocá **Authorize APIs**.
   3. Entrá con la cuenta del canal de Pepa (si es una cuenta de marca, elegí el canal). Va a aparecer «Google no verificó esta app»: tocá **Configuración avanzada → Ir a Pepa Publicador → Permitir**. Es tu propia app.
   4. Tocá **Exchange authorization code for tokens** y copiá el **Refresh token**.

Secretos para GitHub: `YT_CLIENT_ID`, `YT_CLIENT_SECRET` y `YT_REFRESH_TOKEN`.

YouTube permite 100 subidas por día. Desde el 2 de noviembre de 2026, los videos de proyectos sin verificar ya no quedan trabados como privados.

### 3. TikTok (el más largo: TikTok revisa la app)

1. Entrá a [developers.tiktok.com](https://developers.tiktok.com/), iniciá sesión y creá una app (**Manage apps → Create app**). Nombre: «Pepa Publicador». Plataforma: **Web**.
2. Cuando pida links, usá estos, que ya están armados en el repo:
   - Sitio: `https://github.com/Legui1994/pepa-minera`
   - Términos: `https://github.com/Legui1994/pepa-minera/blob/claude/pepa-pipeline/docs/terminos.md`
   - Privacidad: `https://github.com/Legui1994/pepa-minera/blob/claude/pepa-pipeline/docs/privacidad.md`
3. Sumá los productos **Login Kit** y **Content Posting API**. Permisos: `user.info.basic` y `video.upload`. Más adelante, para publicar directo, también `video.publish`.
4. En Login Kit, Redirect URI: `https://github.com/Legui1994/pepa-minera`.
5. Mandala a revisión (**Submit for review**). Mientras TikTok la revisa, podés usar el modo **Sandbox**: sumá la cuenta de Pepa como usuario de prueba y usá las claves del sandbox.
6. Antes de autorizar, cargá en GitHub los secretos `TIKTOK_CLIENT_KEY` y `TIKTOK_CLIENT_SECRET`, la variable `TIKTOK_REDIRECT_URI` (con el valor `https://github.com/Legui1994/pepa-minera`) y el secreto `GH_PAT_SECRETOS` (ver el punto 4 de abajo).
7. Autorizá con la cuenta de TikTok de Pepa. Abrí esta dirección, cambiando `TU_CLIENT_KEY` por tu clave:
   `https://www.tiktok.com/v2/auth/authorize/?client_key=TU_CLIENT_KEY&scope=user.info.basic,video.upload&response_type=code&redirect_uri=https%3A%2F%2Fgithub.com%2FLegui1994%2Fpepa-minera&state=pepa`
   Después de autorizar te lleva a la página del repo con `?code=...` en la dirección. Copiá lo que va entre `code=` y el siguiente `&`.
8. Rápido, porque el código vence en unos minutos: en GitHub, **Actions → Publicar Pepa → Run workflow**, acción `tiktok-canjear`, y pegá el código. El sistema lo cambia por la clave larga y la guarda solo en los secretos.

Mientras TikTok no apruebe la app, los videos llegan a tu **bandeja de TikTok como borrador**: abrís TikTok, tocás el aviso, pegás la descripción y **Publicar**. Cuando la aprueben, creá la variable `TIKTOK_MODO` con el valor `directo` y salen solos. Si la app no está aprobada, en modo directo saldrían como privados.

### 4. Cargar las claves en GitHub

1. En [el repo](https://github.com/Legui1994/pepa-minera), entrá a **Settings → Secrets and variables → Actions**.
2. En la pestaña **Secrets**, tocá **New repository secret** una vez por cada clave:

| Secreto | De dónde sale |
|---|---|
| `IG_USER_ID` | Instagram, paso 5 |
| `IG_TOKEN` | Instagram, paso 4 (token de página) |
| `YT_CLIENT_ID` | YouTube, paso 4 |
| `YT_CLIENT_SECRET` | YouTube, paso 4 |
| `YT_REFRESH_TOKEN` | YouTube, paso 5 |
| `TIKTOK_CLIENT_KEY` | TikTok, app |
| `TIKTOK_CLIENT_SECRET` | TikTok, app |
| `GH_PAT_SECRETOS` | GitHub: [Personal access tokens → Fine-grained](https://github.com/settings/personal-access-tokens/new), solo el repo pepa-minera, permiso **Secrets: Read and write**. Sirve para guardar sola la clave de TikTok, que a veces se renueva. |

`TIKTOK_REFRESH_TOKEN` no lo cargás vos: lo guarda solo el paso 8 de TikTok.

3. En la pestaña **Variables** (opcionales):
   - `TIKTOK_MODO`: `borrador` o `directo`;
   - `TIKTOK_REDIRECT_URI`: la de TikTok;
   - `YT_PRIVACIDAD`: `public`, `unlisted` o `private`.

**Nunca pegues una clave en el chat.**

### 5. Probar sin publicar nada

En **Actions → Publicar Pepa → Run workflow**:

- acción `chequear`: muestra el nombre de cada cuenta conectada, o qué clave falta, sin publicar nada. El resultado queda en `cola/CONEXION.md` (también se actualiza solo con cada cambio en la cola), sin claves ni datos personales;
- acción `simular` con un ID aprobado: recorre todo el camino sin subir nada.

Para la primera vez de verdad, conviene aprobar un post con `YT_PRIVACIDAD` en `private` y mirarlo antes de ponerlo público.

## El día a día

- **8:00**: llega el informe y, un rato después, las vistas previas de los 3 carruseles, cada uno con su horario sugerido, más «El laburo del día» para la mañana siguiente a las 7:30.
- **Vos**: «dale 1, 3 y 4», «dale el 2 pero a las 20:00» o «el 3 no». Nada más.
- **A la hora**: sale en Instagram y YouTube. TikTok te llega como borrador hasta que aprueben la app.
- **Videos de Google Flow**: mandámelos por el chat con la idea del texto. Les hago descripción y título, y los pongo en la cola marcados como hechos con IA, para que las redes lo indiquen.
- **Facebook**: sin código. En la app de Instagram, en el **Centro de cuentas**, activá compartir automáticamente en Facebook.
- **Música**: los videos llevan la música y los efectos hechos en código, sin derechos de terceros. La música en tendencia de cada app no se puede poner por API: si querés, la sumás a mano en el borrador de TikTok.

## Comandos (para Claude o para la terminal)

```bash
python3 pipeline/redes.py agregar ID --cuando "2026-12-18 12:30"   # a la cola, sin aprobar; arma el video si falta
python3 pipeline/redes.py agregar ID --video videos/flow.mp4 --ia  # un video suelto (Flow)
python3 pipeline/redes.py aprobar ID --cuando "2026-12-18 12:30"   # sale a esa hora
python3 pipeline/redes.py estado                                   # qué hay, qué salió (con links) y qué falló
python3 pipeline/redes.py desaprobar ID | quitar ID | reintentar ID
python3 pipeline/redes.py pausar-todo | reanudar-todo
python3 pipeline/redes.py publicar --simular                       # recorre todo sin salir a internet
python3 -m unittest tests/test_redes.py                            # pruebas con las APIs simuladas
```

Redes posibles en `--redes`: `instagram` (carrusel), `instagram_reel` (el video como reel), `youtube` y `tiktok`. Por defecto: `instagram,youtube,tiktok`.

## Límites de cada red

| Red | Qué sube | Límite |
|---|---|---|
| Instagram | carrusel (de 2 a 10 JPG) o reel | 100 posts por API cada 24 horas |
| YouTube | Short (vertical, hasta 3 minutos) | 100 subidas por día |
| TikTok | video (borrador o directo) | directo y público solo con la app aprobada |

Las APIs cambian: el bot de los viernes revisa los cambios de Meta, Google y TikTok. La versión de la API de Meta se cambia con la variable `IG_GRAPH_VERSION` (hoy `v25.0`).
