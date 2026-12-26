# Pepa Minera

> **Conectar Instagram (para Claude en la compu de Legui):** si Legui te pidió conectar Instagram, usá tu navegador integrado (no el control de la computadora) y seguí [docs/conectar-con-la-compu.md](docs/conectar-con-la-compu.md) paso por paso.

Pipeline para producir los videos verticales (1080×1920) y los carruseles de Instagram (1080×1350) de **Pepa Minera**, la pepita de oro que cuenta noticias de minería y empleo.

## Qué hace

1. **Voz**: ElevenLabs v4, voz de Pepa `YLtqUTaEXb7a9MAYuJu4`.
2. **Tiempos de cada palabra**: ElevenLabs Scribe con `include_timestamps` (no gasta créditos).
3. **Labios sincronizados**: [Rhubarb Lip Sync](https://github.com/DanielSWolf/rhubarb-lip-sync) (`-r phonetic`, sirve para español) saca la forma de boca de cada momento.
4. **Animación sin créditos**: `pipeline/build_assets.py` recorta la boca original de cada pose, la borra rellenando con textura de pepita y arma 6 formas de boca, más una versión con ojos cerrados para el parpadeo.
5. **Montaje**: `pipeline/render.py` arma el video con fondos, poses, carteles con datos, subtítulos palabra por palabra y "pops" de sonido.

## Uso

```bash
./setup.sh
python3 pipeline/build_assets.py assets/poses assets/anim     # solo si cambian las poses
ffmpeg -i audio/EPISODIO.mp3 -ac 1 -ar 16000 build/EPISODIO.wav
tools/Rhubarb-Lip-Sync-1.13.0-Linux/rhubarb -r phonetic -f json --extendedShapes GHX -o build/EPISODIO_visemes.json build/EPISODIO.wav
python3 pipeline/render.py episodes/EPISODIO.json out/EPISODIO.mp4
python3 pipeline/render.py episodes/EPISODIO.json out/x.mp4 2,10,20   # vista previa: fotogramas sueltos en build/
```

Cada episodio es un JSON en `episodes/` con el audio, los tiempos de las palabras, las escenas (fondo + pose desde un segundo dado) y los carteles con datos. Ver `episodes/vicuna.json`.

## Shorts con Pepa hablando (sin créditos)

```bash
q/bin/python pipeline/voz_pepa.py audio/ID.txt audio/ID.wav            # voz diseñada, gratis
q/bin/python pipeline/tiempos_voz.py audio/ID.wav audio/ID.txt build/ID_words.json
tools/Rhubarb-Lip-Sync-1.13.0-Linux/rhubarb -r phonetic -f json --extendedShapes GHX -o build/ID_visemes.json build/ID.wav
python3 pipeline/short2d.py episodes/ID.json publish/ID/short.mp4      # ver episodes/2026-12-22-pepa-promo.json
```

Los subtítulos van a la altura de las piernas (`sub_y` 1500): nunca tienen que taparle la boca.

## Carruseles de Instagram (sin créditos)

```bash
python3 pipeline/carousel.py posts/POST.json out/POST/   # una imagen por lámina + sheet.jpg para revisar
python3 pipeline/reel.py posts/POST.json publish/POST/    # el mismo carrusel como reel vertical (reel.mp4)
python3 pipeline/reel_animado.py posts/POST.json        # carrusel animado (publish/POST/reel_animado.mp4 + portada_reel.jpg): texto por renglones, Pepa entra y se mueve, con música y efectos hechos en código (--mudo: sin audio); 0 créditos
python3 pipeline/flow_prompts.py flow/ep01_oro.json   # hoja de prompts de Flow de un video largo (cuenta sílabas)
python3 pipeline/empleos.py oficio POST [clave]          # suma la lámina «Pepa explica · el oficio» (empleos/oficios.json) a un carrusel de empleos
python3 pipeline/short3d.py shorts/SHORT.json             # Short con clips 3D de Google Flow, carteles, subtítulos y cierre con fuentes
python3 pipeline/revisar_clips.py clip1.mp4 clip2.mp4      # avisa si Pepa quedó cortada al final de algún clip de Flow
```

Los reels llegan a gente que no sigue la cuenta; los carruseles, casi solo a seguidores. El reel no trae música: se elige una en Instagram al subirlo.

Cada post es un JSON en `posts/` con las láminas, el texto para Instagram, los textos alternativos y el chequeo de datos (fuentes y lo descartado). Tipos de lámina: `cover` (fondo + título), `stat` (número grande), `compare` (antes → después), `meter` (barra de avance) y `cta` (cierre). Pepa sale de `assets/poses` recortada al vuelo y el globo se arrima solo a su silueta. Ver `posts/2026-12-05-empleo-minero.json`.

**Empleos:** el informe diario también junta avisos de trabajo de San Juan en `empleos/registro.json` y, cuando hay 10, arma el carrusel con `pipeline/empleos.py`. Las reglas están en `empleos/README.md`.

**Fondos temáticos:** con `"inner_bg": "nombre"` en el post, las láminas interiores llevan de fondo una ilustración del tema (río, ruta, mina…): el texto va en un panel crema arriba y Pepa queda parada sobre el fondo. Una lámina puede cambiarlo con `"bg"` (o `"bg": null` para dejarla lisa). Conviene reusar los fondos que ya hay; cada fondo nuevo cuesta unos 73 créditos de ElevenLabs (Seedream 5.5, 3:4, 1K).

**Avisos de empleo (lámina `job`):** usan su propio diseño de banner. Arriba va la imagen del rubro, nítida; debajo, una tarjeta crema con el aviso y Pepa señalando desde arriba; la misma imagen, desenfocada, completa el fondo. El recorte se centra con `FOCO` en `carousel.py`, o con `"bg_fy"` en la lámina. Si la tarjeta queda muy cargada, el render avisa por consola.

**Fondos sin créditos:** `pipeline/escenas.py` arma fondos ilustrados por código, con íconos Fluent Emoji (MIT, en `assets/icons/fluent`) y recortes de nuestras montañas. Hoy hay `salud_107`, `oficina_contable`, `mantenimiento`, `deposito`, `diseno`, `taller`, `cocina`, `telecom`, `laboratorio` y `crecida`. Sirven cuando ElevenLabs llega al tope diario de imágenes del plan gratis.

**Pose `pala`:** la arma `pipeline/pose_pala.py`, que le dibuja una pala a la pose `saludo`. Va en las tapas de empleo.

## Carpetas

- `assets/poses`: poses originales (1280×720) generadas en ElevenLabs.
- `assets/anim`: cuerpos recortados (ojos abiertos y cerrados) y bocas por forma (`_mA` … `_mX`), más `assets.json` con las posiciones.
- `assets/backgrounds`: fondos en estilo retro (Seedream 5.5):
  - `mina_sanjuan`: mina de cobre a cielo abierto en la cordillera (9:16)
  - `estudio_noticias`: estudio de noticias retro (9:16)
  - `agua_cordillera`: río de montaña con planta de agua y mina a lo lejos (3:4)
  - `ruta_camiones_pacifico`: ruta de cordillera con camiones y puerto en el Pacífico (3:4)
  - `mina_oro_sanjuan`: mina de oro con pilas de lixiviación en zona árida (3:4)
- `episodes/`: guion técnico de cada video. `audio/`: voces.
- `posts/`: contenido de cada carrusel de Instagram.
- `review/index.html`: página de revisión que se publica como artifact junto al video.

## Reglas de contenido

- Cada cifra con dos fuentes. Lo que no se confirma, se marca "a confirmar" en la revisión.
- Pepa solo anuncia vacantes con fuente oficial.
- "Versión Pepa" de un tema en tendencia = la idea, nunca el video o el audio de otra persona.

## Publicación automática (Instagram, YouTube y TikTok)

Cada post listo entra a una cola (`cola/`) sin aprobar; cuando Legui dice «dale», se aprueba con su horario y GitHub Actions lo sube solo (cada 30 minutos revisa la cola). Los lunes junta las métricas en `metricas/redes.json`.

```bash
python3 pipeline/redes.py agregar ID --cuando "2026-12-18 12:30"   # a la cola, sin aprobar (arma el video si falta)
python3 pipeline/redes.py aprobar ID                               # sale a la hora fijada
python3 pipeline/redes.py estado                                   # qué salió, con links
```

Guía completa (cómo conectar cada red, seguridad, límites): [docs/automatizacion.md](docs/automatizacion.md). Ideas para el canal: [docs/ideas-canal.md](docs/ideas-canal.md).

## Vocabulario

- En placas, descripciones y textos de Pepa se escribe **trabajo**, no "laburo": queda más profesional.

## Pepa articulada (prueba)

`python3 pipeline/pepa_viva.py salida.mp4`: Pepa camina, saluda, presenta una tarjeta y salta sobre la mina en capas con profundidad. Con `salida.jpg 1,2,3` saca cuadros sueltos. 0 créditos.

## Pepa en movimiento (sistema vigente)

**Regla de Legui: el diseño de Pepa NO se cambia.** Se le da movimiento a la Pepa que ya existe. Antes de cualquier cambio de aspecto, mostrarle una foto y esperar su OK.

- `pipeline/pepa_original.py`: títere armado con recortes del dibujo original (roca, casco, ojos, boca, guantes, botas). Codos, paso, salto, parpadeo, mirada y giro de cabeza. No gasta créditos: 15 segundos se hacen en unos 3 minutos.
- De costado: el cuerpo tiene espesor y la cara lateral se arma con facetas copiadas del mismo dibujo (`giro(..., cuerpo=True)`, `facetas`). Nunca achatar el dibujo de frente.
- `FONDO` regula cuánto cuerpo tiene hacia atrás (0.42; con 1 Legui la vio muy gordita). El casco también gira: `casco_lado` va del perfil (visera hacia adelante) al original de frente.
- `pipeline/perfiles.py CARPETA [1,5]`: 10 ideas de perfil para que Legui elija (láminas en `publish/perfiles-pepa/`). Legui eligió la 3 (perfil puro) y la 5 (tres cuartos con sus puntas), con el ancho de la 5.
- `pipeline/pepa_giro.py`: gira de perfil (u=0, idea 3) a tres cuartos (u=.5, idea 5) y a frente (u=1). `lado_()` en `pepa_original.py` dice cuándo gira. Reemplaza a `giro(..., cuerpo=True)`, que solo usa la idea 1.
- Caminata: `CICLO` (talón, apoyo, empuje, rodilla arriba); el brazo va doblado y alterna con la pierna de su lado.
- Nada de un dedo solo hacia arriba: con el guante se puede leer como un gesto grosero. Usar la palma.

```bash
python3 pipeline/pepa_original.py lamina fotos.jpg 1,3,5            # fotos para aprobar
python3 pipeline/pepa_original.py dibujar CARPETA
python3 pipeline/pepa_original.py armar CARPETA publish/ID/short.mp4
```

La actuación (gestos y tiempos) está en `pose()` de `pipeline/video_pepa3d.py`.

## Pepa en 3D (descartada: cambiaba el diseño)

Pepa se dibuja en 3D y el fondo sigue siendo **2D retro**. No gasta créditos.

- `pipeline/pepa3d.py`: modelo de Pepa en Blender (`bpy`): cuerpo con la silueta original, casco, guantes, botas, párpados, cejas y boca. Las manos se orientan con dos flechas (dedos y palma) y la derecha es el espejo de la izquierda: el pulgar siempre queda del lado correcto. Los brazos tienen codo y largo fijo.
- `pipeline/video_pepa3d.py`: actuación, bocas (Rhubarb), fondo en capas, sombra, textos y sonido.

```bash
uv venv --python 3.13 b3 && uv pip install --python b3/bin/python bpy scikit-image opencv-python-headless pillow scipy
b3/bin/python pipeline/video_pepa3d.py prueba CARPETA lamina.jpg 1,3,5      # poses en baja, para revisar
b3/bin/python pipeline/video_pepa3d.py dibujar CARPETA 0 2                  # y otra vez con 1 2, en paralelo (retoma si se corta)
python3 pipeline/video_pepa3d.py armar CARPETA publish/ID/short.mp4
```

Próximas etapas, según las correcciones de Legui: 2) más gestos y utilería (pico, linterna, papeles); 3) Tito y Pepita con el mismo sistema; 4) escenas con dos personajes.
**Noticias con Pepa sola (formato rápido, sin caminata, pedido de Legui 26/12):** `pipeline/pepa_presenta.py voz|ver|video episodes/ID.json`. Pepa arranca de frente; habla solo con frases guardadas de su voz real y el resto lo explica con gestos y carteles. Ejemplo: `episodes/2026-12-26-feriado-doble.json`.
**Cómo arranca cada video (regla de Legui, 26/12):** nada de presentaciones. Tito, Pepita y Pepa ya son conocidos: no decir quiénes son ni que Pepa salió a buscar información. Un saludo cortito según el momento (hasta Reyes, "¡Hola, felices fiestas!"; después "¡Hola, buenas noches!", "La noticia de hoy", "Lo último") y directo a la noticia. El cartel del primer segundo ya es la noticia.

**Tito y Pepita con el mismo esqueleto (vigente desde el 26/12):** `pipeline/familia.py ficha hoja.jpg` muestra a los tres en todos los ángulos; `familia.usar('tito'|'pepita')` elige quién se dibuja. Noticia contada por los dos, con voz gratis completa:

```bash
HF_HUB_DISABLE_XET=1 q/bin/python pipeline/voz_familia.py dialogo.json tomas/ 1,2      # unos 40 s por frase
python3 pipeline/unir_dialogo.py dialogo.json tomas/ ID 1,1,2,...
python3 pipeline/dialogo.py bocas episodes/ID.json && python3 pipeline/dialogo.py ver episodes/ID.json x.jpg 1,5,9
python3 pipeline/dialogo.py video episodes/ID.json      # 45 s de video: unos 5 minutos
```

Voz original de Pepa: `assets/voces/pepa_hola_san_juan.mp3` y las frases reutilizables de `audio/vicuna.wav`.
