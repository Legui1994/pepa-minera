# Prueba con Google Flow (Veo)

Flow da 50 créditos gratis por día (no se acumulan). Según reseñas de diciembre de 2026, un clip de Veo 3.1 Lite cuesta unos 10 créditos (5 por día) y uno Fast unos 20 (2 por día). Elegir el modelo más barato que aparezca.

## Pasos

1. Entrar a labs.google/flow con tu cuenta de Google y crear un proyecto nuevo.
2. Formato vertical **9:16**.
3. Modo **Ingredientes a video** ("Ingredients to video"): subir `pepa_referencia_1.png` (y en el clip A también `pepa_referencia_2.png`) y pegar el prompt.
4. Si ese modo no aparece en el plan gratis, usar **Fotogramas a video** ("Frames to video") con `cuadro_inicial_vertical.png` y el prompt C.
5. Descargar los MP4 y mandarlos al chat para editarlos.

Los prompts van en inglés porque Veo los entiende mejor; lo que dice Pepa va en castellano.

## Clip A: Pepa en 3D se presenta (con voz de Veo)

Referencias: `pepa_referencia_1.png` y `pepa_referencia_2.png`.

```
3D animated film style, vertical shot. Pepa, the mascot from the reference images: a shiny, faceted gold nugget with big expressive cartoon eyes with eyelashes, an open happy smile, a cream-colored hard hat, cream cartoon gloves, thin dark brown arms and legs, and teal rubber boots. She stands on a dirt viewpoint above a huge terraced open-pit mine in the Andes of San Juan, Argentina, with snowy peaks and a clear blue sky behind her. She bounces a little, waves at the camera and says cheerfully, in Spanish with an Argentine accent, in a bright, playful young female cartoon voice: "¡Hola! Soy Pepa Minera, y acá te cuento todo lo que pasa en la minería." Warm afternoon sunlight, soft breeze, faint mountain wind. Keep her design and colors exactly like the reference. No on-screen text, no subtitles, no music.
```

## Clip B: Pepa frente a la crecida (sin voz, para el Short del río Los Patos)

Referencia: `pepa_referencia_1.png`.

```
3D animated film style, vertical shot. Pepa, the gold-nugget mascot from the reference image (cream hard hat, cream cartoon gloves, teal rubber boots), stands on a rocky riverbank in a wide Andean valley. A fast, swollen, muddy brown mountain river rushes past her, splashing over rocks and carrying branches, with snowy peaks behind. She leans forward, looks at the water in surprise, then puts both hands on her cheeks. Loud sound of rushing water and light wind. No dialogue, no on-screen text, no music. Keep her design exactly like the reference.
```

## Clip C (plan B): Pepa en su estilo actual, animada

Fotograma inicial: `cuadro_inicial_vertical.png`.

```
Animate this illustration. The gold-nugget cartoon character waves at the camera with a big smile, bounces gently and blinks; her hard hat wobbles slightly. The camera slowly pushes in. The clouds drift and a little dust rises in the mine behind her. She says cheerfully, in Spanish with an Argentine accent, in a bright, playful young female cartoon voice: "¡Hola! Soy Pepa Minera." Keep the hand-drawn cartoon style and colors exactly. No on-screen text, no subtitles, no music.
```

## Qué mirar en el resultado

- ¿Pepa se parece a Pepa (casco, botas turquesa, guantes, ojos con pestañas)?
- ¿Cómo suena la voz de Veo? Si no convence, el clip B (sin voz) se usa con la voz de Pepa encima.
- ¿Sale con marca de agua visible?

## Resultado de la primera prueba (10/12)

Clip A con Veo 3.1 Lite: 4 segundos, 720×1280, con voz y sin marca de agua visible. Pepa salió igual que en los dibujos, pero en 3D. Quedó guardado en `assets/video/pepa3d_intro_saludo.mp4`, y un cuadro de esa Pepa 3D en `flow/pepa3d_referencia.png` para usar de referencia en los próximos clips.

## Short 3D: la crecida del río Los Patos (4 clips de unos 4 segundos)

Referencias en cada clip: `pepa3d_referencia.png` y `pepa_referencia_1.png`. Mismo lugar en los cuatro para que parezca una sola escena. Las frases son cortas para que entren en 4 segundos.

### 1. Sorpresa

```
3D animated film style, vertical shot. Pepa, the gold-nugget mascot from the reference images (shiny faceted gold body, big cartoon eyes with eyelashes, cream hard hat, cream cartoon gloves, thin dark brown arms and legs, teal rubber boots), stands on a rocky riverbank in a wide Andean valley in San Juan, Argentina. Behind her, a fast, swollen, muddy brown mountain river rushes past, with snowy peaks in the distance. She turns to the camera, amazed, and says quickly in Spanish with an Argentine accent, in her bright, playful young female cartoon voice: "¡El río Los Patos está como nunca en treinta años!" Loud sound of rushing water. No on-screen text, no subtitles, no music. Keep her design exactly like the references.
```

### 2. El dato

```
3D animated film style, vertical shot. Same scene: Pepa, the gold-nugget mascot from the reference images, on the rocky riverbank with the swollen muddy brown river behind her. She points at the river with one gloved hand and says in Spanish with an Argentine accent, in her bright, playful young female cartoon voice: "¡Llegó a seiscientos metros cúbicos por segundo!" Sound of rushing water. No on-screen text, no subtitles, no music. Keep her design exactly like the references.
```

### 3. Lo que viene

```
3D animated film style, vertical shot. Same scene: Pepa, the gold-nugget mascot from the reference images, on the rocky riverbank with the swollen muddy brown river behind her. She looks worried, puts both hands on her cheeks and says in Spanish with an Argentine accent, in her bright, playful young female cartoon voice: "Y avisan que la semana que viene puede crecer otra vez." Sound of rushing water and light wind. No on-screen text, no subtitles, no music. Keep her design exactly like the references.
```

### 4. El consejo

```
3D animated film style, vertical shot. Same scene: Pepa, the gold-nugget mascot from the reference images, on the rocky riverbank with the swollen muddy brown river behind her. She looks straight at the camera, kind and serious, raises one finger and says in Spanish with an Argentine accent, in her bright, playful young female cartoon voice: "Si vivís cerca del río, tené lista la mochila. ¡Cuidate!" Then she gives a small wave. Sound of rushing water. No on-screen text, no subtitles, no music. Keep her design exactly like the references.
```

Con los 4 clips armo el Short: subtítulos, carteles con los datos (600 m³/s, rutas cortadas) y un cierre con las fuentes.
