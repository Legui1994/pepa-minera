# Pepa Minera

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

## Carruseles de Instagram (sin créditos)

```bash
python3 pipeline/carousel.py posts/POST.json out/POST/   # una imagen por lámina + sheet.jpg para revisar
python3 pipeline/reel.py posts/POST.json publish/POST/    # el mismo carrusel como reel vertical (reel.mp4)
```

Los reels llegan a gente que no sigue la cuenta; los carruseles, casi solo a seguidores. El reel no trae música: se elige una en Instagram al subirlo.

Cada post es un JSON en `posts/` con las láminas, el texto para Instagram, los textos alternativos y el chequeo de datos (fuentes y lo descartado). Tipos de lámina: `cover` (fondo + título), `stat` (número grande), `compare` (antes → después), `meter` (barra de avance) y `cta` (cierre). Pepa sale de `assets/poses` recortada al vuelo y el globo se arrima solo a su silueta. Ver `posts/2026-12-05-empleo-minero.json`.

## Carpetas

- `assets/poses`: poses originales (1280×720) generadas en ElevenLabs.
- `assets/anim`: cuerpos recortados (ojos abiertos y cerrados) y bocas por forma (`_mA` … `_mX`), más `assets.json` con las posiciones.
- `assets/backgrounds`: fondos 9:16 en estilo retro (Seedream 5.5).
- `episodes/`: guion técnico de cada video. `audio/`: voces.
- `posts/`: contenido de cada carrusel de Instagram.
- `review/index.html`: página de revisión que se publica como artifact junto al video.

## Reglas de contenido

- Cada cifra con dos fuentes. Lo que no se confirma, se marca "a confirmar" en la revisión.
- Pepa solo anuncia vacantes con fuente oficial.
- "Versión Pepa" de un tema en tendencia = la idea, nunca el video o el audio de otra persona.
