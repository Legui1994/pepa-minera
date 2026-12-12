# Videos de Pepa en 3D con Google Flow (Veo)

> **Video largo para YouTube (12/12):** el episodio 1, «¿De dónde sale el oro?», está en `flow/ep01_oro.md`. Son clips horizontales de 8 s con una oración de 20 sílabas como mucho. La hoja se arma desde el guion con `python3 pipeline/flow_prompts.py flow/ep01_oro.json`.

Flow da 50 créditos gratis por día, y no se acumulan. Un clip de Veo 3.1 Lite gasta unos 10 créditos, o sea unos 5 clips por día. Un Short de 4 clips usa 40 y deja 10 para repetir uno si sale mal.

## Pasos para cada Short

1. Entrar a labs.google/flow, crear un proyecto nuevo y elegir formato vertical **9:16**.
2. **Duración:** si Flow deja elegir 6 u 8 segundos, fijarse cuántos créditos marca antes de generar. Si cuesta lo mismo que 4 s, usar la más larga: así la frase entra sobrada. Los prompts de abajo están pensados para 4 s.
3. **Clip 1:** usar el modo **Ingredientes a video** ("Ingredients to video"), subir las referencias que indica cada Short y pegar el prompt.
4. **Clips 2 en adelante:**
   - Si Flow ofrece **Extender** ("Extend") el clip anterior, usarlo: arranca del último cuadro, así que Pepa y el lugar quedan iguales.
   - Si no aparece, usar Ingredientes con las mismas referencias y el prompt completo.
5. **Generar de a uno y escuchar cada clip antes de hacer el siguiente.** Si Pepa queda cortada, repetir solo ese clip; no gastar los créditos en los demás hasta tenerlo bien.
6. Descargar los MP4 y mandarlos al chat.
   - Claude revisa si alguno quedó cortado con `python3 pipeline/revisar_clips.py clip1.mp4 clip2.mp4 ...`.
   - Después arma el Short con `python3 pipeline/short3d.py shorts/ID.json`.

Los prompts van en inglés porque Veo los entiende mejor; lo que dice Pepa va en castellano.

## Reglas para que salga bien

1. **Una frase corta por clip: 12 sílabas como mucho.** Veo deja casi 1 segundo de ambiente antes de que Pepa hable, así que en un clip de 4 s quedan unos 3 s de voz. "¡Llegó a seiscientos metros cúbicos por segundo!" (15 sílabas) entró justo. "Y avisan que la semana que viene puede crecer otra vez" (16) quedó cortada.
2. **Pedir los tiempos en el prompt.** Que empiece a hablar enseguida y termine un segundo antes del final (está en el bloque de voz).
3. **Mismo texto para Pepa en todos los clips**, copiado y pegado tal cual. Lo de *cream, not white* va porque en dos clips salió con casco y guantes blancos.
4. **Mismo texto para el lugar en todos los clips.** Hay que decir que es un valle seco y casi sin árboles: en dos clips del río apareció vegetación de selva.
5. **Mismo encuadre:** Pepa de cuerpo entero en los dos tercios de abajo y el cielo arriba. Ahí va el cartel con el dato sin taparle el casco.
6. **Números escritos en palabras** ("seiscientos", no "600") para que los diga bien.

## Bloques para copiar

Cada prompt de abajo ya los trae armados. Están sueltos para escribir clips nuevos.

**Pepa**

```
Pepa, the gold-nugget mascot from the reference images: shiny faceted gold body, big cartoon eyes with eyelashes, a CREAM-colored hard hat (not white), CREAM cartoon gloves (not white), thin dark brown arms and legs, teal rubber boots.
```

**Voz y tiempos** (cambiar FRASE)

```
She starts talking within the first half second and says only this short line, in Spanish with an Argentine (Rioplatense) accent, in her bright, playful young female cartoon voice: "FRASE". She finishes the line a full second before the clip ends, then smiles and holds still.
```

**Encuadre y final**

```
Medium-wide vertical shot at her eye level: her full body, from hat to boots, in the lower two thirds of the frame, with sky and mountains in the top third. No music, no on-screen text, no subtitles. Keep her design and the place exactly like the references.
```

**Lugares**

- **Río en Calingasta.** Referencia: `referencia_rio_calingasta.png`, un cuadro del clip que salió bien.
  ```
  She stands on a rocky gravel riverbank in the dry desert valley of Calingasta, San Juan, Argentina: bare brown hills, almost no trees, only small dry shrubs, snowy Andes peaks in the distance, clear blue sky. Behind her, a wide, swollen, muddy brown mountain river rushes past. Sound of rushing water.
  ```
- **Mina a cielo abierto.** Referencia: `pepa3d_referencia.png`.
  ```
  She stands on a dirt viewpoint above a huge terraced open-pit mine in the dry Andes of San Juan, Argentina, with snowy peaks and a clear blue sky. Faint mountain wind.
  ```

## Intro del canal, versión 2

El saludo original ("¡Hola! Soy Pepa Minera, y acá te cuento todo lo que pasa en la minería.") también termina con Pepa hablando. Esta versión entra entera.

Referencias: `pepa3d_referencia.png` y `pepa_referencia_1.png`.

```
3D animated film style, vertical shot. Pepa, the gold-nugget mascot from the reference images: shiny faceted gold body, big cartoon eyes with eyelashes, a CREAM-colored hard hat (not white), CREAM cartoon gloves (not white), thin dark brown arms and legs, teal rubber boots. She stands on a dirt viewpoint above a huge terraced open-pit mine in the dry Andes of San Juan, Argentina, with snowy peaks and a clear blue sky. Faint mountain wind. She bounces a little and waves at the camera. She starts talking within the first half second and says only this short line, in Spanish with an Argentine (Rioplatense) accent, in her bright, playful young female cartoon voice: "¡Hola! ¡Soy Pepa Minera!". She finishes the line a full second before the clip ends, then smiles and holds still. Medium-wide vertical shot at her eye level: her full body, from hat to boots, in the lower two thirds of the frame, with sky and mountains in the top third. No music, no on-screen text, no subtitles. Keep her design and the place exactly like the references.
```

## Short de la crecida del río Los Patos, versión 2 (4 clips)

Referencias en los cuatro: `referencia_rio_calingasta.png` y `pepa_referencia_1.png`. Los datos largos (600 m³/s, rutas cortadas, fuentes) van en los carteles del montaje; Pepa dice solo la idea.

| Clip | Frase | Sílabas |
|---|---|---|
| 1 | "¡Los Patos, como nunca en treinta años!" | 11 |
| 2 | "¡Seiscientos metros cúbicos por segundo!" | 12 |
| 3 | "¡Y puede volver a crecer!" | 8 |
| 4 | "¡Tené lista la mochila! ¡Cuidate!" | 11 |

### 1. Sorpresa

```
3D animated film style, vertical shot. Pepa, the gold-nugget mascot from the reference images: shiny faceted gold body, big cartoon eyes with eyelashes, a CREAM-colored hard hat (not white), CREAM cartoon gloves (not white), thin dark brown arms and legs, teal rubber boots. She stands on a rocky gravel riverbank in the dry desert valley of Calingasta, San Juan, Argentina: bare brown hills, almost no trees, only small dry shrubs, snowy Andes peaks in the distance, clear blue sky. Behind her, a wide, swollen, muddy brown mountain river rushes past. Sound of rushing water. She looks at the camera, amazed, with wide eyes. She starts talking within the first half second and says only this short line, in Spanish with an Argentine (Rioplatense) accent, in her bright, playful young female cartoon voice: "¡Los Patos, como nunca en treinta años!". She finishes the line a full second before the clip ends, then smiles and holds still. Medium-wide vertical shot at her eye level: her full body, from hat to boots, in the lower two thirds of the frame, with sky and mountains in the top third. No music, no on-screen text, no subtitles. Keep her design and the place exactly like the references.
```

### 2. El dato

```
3D animated film style, vertical shot. Pepa, the gold-nugget mascot from the reference images: shiny faceted gold body, big cartoon eyes with eyelashes, a CREAM-colored hard hat (not white), CREAM cartoon gloves (not white), thin dark brown arms and legs, teal rubber boots. She stands on a rocky gravel riverbank in the dry desert valley of Calingasta, San Juan, Argentina: bare brown hills, almost no trees, only small dry shrubs, snowy Andes peaks in the distance, clear blue sky. Behind her, a wide, swollen, muddy brown mountain river rushes past. Sound of rushing water. She points at the river with one gloved hand. She starts talking within the first half second and says only this short line, in Spanish with an Argentine (Rioplatense) accent, in her bright, playful young female cartoon voice: "¡Seiscientos metros cúbicos por segundo!". She finishes the line a full second before the clip ends, then smiles and holds still. Medium-wide vertical shot at her eye level: her full body, from hat to boots, in the lower two thirds of the frame, with sky and mountains in the top third. No music, no on-screen text, no subtitles. Keep her design and the place exactly like the references.
```

### 3. Lo que viene

```
3D animated film style, vertical shot. Pepa, the gold-nugget mascot from the reference images: shiny faceted gold body, big cartoon eyes with eyelashes, a CREAM-colored hard hat (not white), CREAM cartoon gloves (not white), thin dark brown arms and legs, teal rubber boots. She stands on a rocky gravel riverbank in the dry desert valley of Calingasta, San Juan, Argentina: bare brown hills, almost no trees, only small dry shrubs, snowy Andes peaks in the distance, clear blue sky. Behind her, a wide, swollen, muddy brown mountain river rushes past. Sound of rushing water. She looks worried and puts both hands on her cheeks. She starts talking within the first half second and says only this short line, in Spanish with an Argentine (Rioplatense) accent, in her bright, playful young female cartoon voice: "¡Y puede volver a crecer!". She finishes the line a full second before the clip ends, then holds still with a worried face. Medium-wide vertical shot at her eye level: her full body, from hat to boots, in the lower two thirds of the frame, with sky and mountains in the top third. No music, no on-screen text, no subtitles. Keep her design and the place exactly like the references.
```

### 4. El consejo

```
3D animated film style, vertical shot. Pepa, the gold-nugget mascot from the reference images: shiny faceted gold body, big cartoon eyes with eyelashes, a CREAM-colored hard hat (not white), CREAM cartoon gloves (not white), thin dark brown arms and legs, teal rubber boots. She stands on a rocky gravel riverbank in the dry desert valley of Calingasta, San Juan, Argentina: bare brown hills, almost no trees, only small dry shrubs, snowy Andes peaks in the distance, clear blue sky. Behind her, a wide, swollen, muddy brown mountain river rushes past. Sound of rushing water. She looks straight at the camera, kind and serious, and raises one finger. She starts talking within the first half second and says only this short line, in Spanish with an Argentine (Rioplatense) accent, in her bright, playful young female cartoon voice: "¡Tené lista la mochila! ¡Cuidate!". She finishes the line a full second before the clip ends, then gives a small wave and holds still. Medium-wide vertical shot at her eye level: her full body, from hat to boots, in the lower two thirds of the frame, with sky and mountains in the top third. No music, no on-screen text, no subtitles. Keep her design and the place exactly like the references.
```

## Historial

- **Primera prueba (10/12).** Clip de saludo con Veo 3.1 Lite: 4 s, 720×1280, con voz y sin marca de agua visible. Pepa salió igual que en los dibujos, pero en 3D. Está en `assets/video/flow/intro_saludo.mp4`.
- **Short de la crecida, versión 1 (10/12).**
  - Salieron 3 de 4 clips antes de quedarse sin créditos: `assets/video/flow/crecida_*.mp4`.
  - El 1 y el 3 terminan con Pepa hablando.
  - En el 2 y el 3, Pepa tiene casco y guantes blancos y el río está entre árboles verdes.
  - El montaje de prueba se puede rearmar con `python3 pipeline/short3d.py shorts/2026-12-10-crecida-los-patos.json`; **no se publica**.
  - De estos problemas salieron las reglas de arriba.
