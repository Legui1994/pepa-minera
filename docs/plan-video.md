# Plan: Pepa en YouTube (voz, video y 3D)

Escrito el 10/12/2026. Precios y cuotas gratis cambian seguido: verificarlos antes de pagar.

## Dónde estamos

- Carruseles (`pipeline/carousel.py`) y el mismo carrusel como reel sin voz (`pipeline/reel.py`).
- Videos 2D con boca sincronizada (`pipeline/render.py` + Rhubarb): funciona, pero Pepa se ve rígida.
- Voz: ElevenLabs plan gratis. **El plan gratis no permite uso comercial**: si el canal se monetiza en YouTube, hace falta el plan Starter (unos US$5–6 por mes, 30.000 créditos y licencia comercial) u otra voz.

## 1. Voz

| Opción | Costo | Calidad | Uso comercial | Notas |
|---|---|---|---|---|
| ElevenLabs Starter | ~US$5–6/mes | La actual | Sí | Lo más simple; mantiene la voz que ya conoce la gente. |
| Qwen3-TTS VoiceDesign | Gratis | Muy buena | Sí (Apache 2.0) | Se diseña la voz describiéndola. Con placa NVIDIA va rápido; sin placa, lento. |
| Piper, voz es_AR "daniela" | Gratis | Correcta, más robótica | Sí, citando el dataset (CC BY-SA 4.0) | Corre en cualquier PC, incluso sin placa. |
| Azure Speech (gratis) | 500.000 caracteres/mes | Buena | Sí | Hay voces argentinas; la cuenta pide tarjeta. |

Evitar XTTS v2 y F5-TTS: sus licencias no permiten uso comercial. No clonar la voz de ElevenLabs en otro modelo sin revisar los términos: es más seguro diseñar una voz nueva.

## 2. Clips con IA gratis (para intros y transiciones, no para todo el video)

- **Google Flow (Veo)**: la mejor calidad gratis; según reseñas, unos 50 créditos por día (2 clips cortos).
- **Dola (ByteDance, modelo Seedance)**: gratis con límite diario. Usar solo la app oficial: hay muchas webs truchas con nombres parecidos.
- **Kling y PixVerse**: créditos diarios, cambian seguido.
- Siempre de imagen a video, con la misma imagen de Pepa, para que no cambie de cara.

## 3. Mejorar el 2D ya (sin gastar)

- Respiración, balanceo de cabeza al hablar y saltitos en las palabras fuertes.
- Parpadeo irregular, cambio de pose según lo que dice, zoom y cortes de cámara.
- Fondo en capas que se mueven a distinta velocidad (efecto 2.5D).

## 4. Pepa en 3D (el salto grande)

1. Modelo 3D a partir de su imagen: TRELLIS.2 (MIT, local con 16 GB de video) o Meshy, Tripo o Hunyuan3D (web, con cuota gratis).
2. Esqueleto: Mixamo (gratis; Pepa tiene brazos y piernas) o Rigify en Blender.
3. Cara: formas de boca (las mismas de Rhubarb), ojos y cejas en Blender.
4. Automatizar: un script de Blender lee el JSON del episodio (audio, bocas, escenas) y renderiza solo. Mismo flujo que hoy, pero en 3D y sin créditos.

Alternativa rápida, tipo VTuber: Pepa en formato VRM con Warudo o VSeeFace y la cámara web. Vos actuás, Pepa copia tu cara y tu boca en tiempo real, y se graba con OBS. Sirve para videos largos.

## 5. Qué subir a YouTube

- **Shorts**: cada carrusel como Short de 30–45 s con voz y subtítulos (sumar voz a `reel.py`).
- **Video largo semanal**: "Resumen minero de la semana", de 5 a 8 minutos.
- YouTube no monetiza el contenido repetitivo hecho en serie: cada video tiene que aportar algo propio (explicación, contexto, datos verificados).

## Orden propuesto

1. Semana 1: elegir la voz, Shorts con voz y subtítulos, y mejoras del 2D.
2. Semanas 2–3: clips gratis para intros; modelo 3D de Pepa y su esqueleto.
3. Mes 2: video 3D automático o modo VTuber.
