# Movimiento y sonido de Pepa (desde el 28/12/2026)

Personalidad: **juguetona, dibujito de los años 30**. Nunca se toca el dibujo de Pepa, Tito ni Pepita: solo cómo se mueve lo que los rodea.

| Regla | Valor | Dónde |
|---|---|---|
| Música | Ragtime propio a 120 pulsos por minuto (1 pulso = 12 cuadros) | `banda.py` |
| Respiración | Un vaivén cada 2 pulsos; los saltos caen en el pulso | `movimiento.compas`, `dialogo.carga` |
| Entrar | 0,33 s, rápido y con rebote; caja, dato y etiqueta con 2 cuadros de diferencia | `movimiento.pone` |
| Salir | 0,17 s, arranca lento y se va para arriba | `movimiento.pone` |
| Cambio de fondo | Iris que se abre detrás de los personajes (0,46 s) | `movimiento.iris` |
| Cierre | Iris que se cierra sobre la cara de Tito (0,5 s) | `movimiento.cierre` |
| Caídas | Sacudón corto de 3 o 4 cuadros | `movimiento.golpe` |
| Efectos | Salen de los mismos datos que la imagen: caen en el mismo cuadro | `pepa_presenta.eventos` |
| Ambiente | Calle, plaza, taller, arroyo o interior según el fondo; viento solo si se habla de viento | `banda.AMB` |

Efectos extra en un guion: `"efectos": [[0.5, "roca"]]` dentro de una frase (0 a 1). Tipos: ver `banda.EV`. En temas serios (accidentes, duelo) no van rebotes ni efectos cómicos.

## Herramientas revisadas (SkillSpector 28/12/2026, modo local, más lectura a mano)

| Herramienta | Resultado del escaneo | Decisión |
|---|---|---|
| SkillSpector (NVIDIA, Apache-2.0, c41a67a) | es la que revisa | En uso, fuera del repo |
| earshot (MIT, 613c867) | Skill: 0 hallazgos. Código: el escaneo no terminó en el tiempo dado; leído a mano: funciona local, solo baja modelos para "escuchar" (no se usa) y Gemini está apagado | **Skill instalada**; sonidos en `assets/sfx` |
| real-sound (dentro de earshot) | 81/100, "no instalar": 4 avisos altos por archivos que el escáner no pudo leer enteros | No instalada |
| motion-design-skills (iart-ai, MIT, 1af5229) | 0 en las 4 partes escaneadas | **3 instaladas**: animation-principles, motion-art-direction, shot-composition |
| motion-design (LottieFiles, MIT) | 30/100, 2 avisos que parecen falsos | No: repite lo anterior |
| lemo-opuscar (docs CC BY-NC, código MIT) | 31/100, el instalador baja un navegador | No instalada; se tomaron ideas del estilo rubber-hose, sin copiar código ni textos |
| mg-styles-15 (MIT) | 0 en las recetas | No instalada; ideas de ritmo |
| HyperFrames (HeyGen, Apache-2.0) | 100/100, 85 avisos sin revisar uno por uno | No instalada: es para interfaces y apps |
| MCP para Blender (GPL-3.0) | 100/100, 123 avisos (maneja claves de otros servicios y ejecuta código) | No instalada: además necesita Blender en una compu y rehacer a Pepa en 3D |
| Humanizer (blader, MIT, 4440bf2) | 46/100: avisos por ejemplos de instalación en README y AGENTS, que no se copiaron. Skill leída entera | **Instalada**, adaptada al voseo en `pepa-textos` |
| Marketing Skills (coreyhaines31, MIT, 47035bb) | De 53 partes se escaneó lo útil; `social`: 7/100 | **Instalada solo `social`** con 3 guías |
| Social Media Skills (charlie947, MIT, 069809d) | 45/100: avisos en pruebas y perfiles, que no se copiaron. Casi todo es para LinkedIn o pide claves | **Instalado solo `hook-generator`** |
| Remotion 4.0.553 (gratis para personas y equipos de hasta 3) | render: 12/100; markup y mapas: alerta alta, por mapas con claves. `ws` forzado a 8.23.4: npm audit en 0 | **En uso**: `carrusel_a_reel.py`; 5 guías sueltas de markup, sin mapas |

## Pepa con volumen (Blender, 28/12/2026)

Se hace con el módulo `bpy`, sin el conector MCP. Los colores, la cara y las puntas salen del dibujo original; casco, botas y brazos siguen la lámina de Legui (`assets/referencias/pepa_angulos.png`).

- `pepa_3d.py`: el modelo. Codos, rodillas, guantes con dedos (abierta, palma, puño, señala, agarra), cara que se pinta en cada cuadro y accesorios (micrófono, paraguas, anteojos de sol).
- `boca_es.py`: encuentra el momento de cada letra en el audio y le da su forma. Los labios se tocan en m, b y p; los dientes se ven en f y s; la o y la u son redondas.
- `actua_3d.py`: señas, saludos, caminata y armado del video.

Aprobada por Legui el 28/12/2026 para los próximos videos. Viento (vaivén, casco que se mueve, lluvia inclinada y sonido): solo si la noticia o el pronóstico hablan de viento (`VIENTO = 1` y un ambiente con «viento» en el nombre). El resto de los días, quieta y firme.

Reglas: girarla hasta unos 60 grados cuando se le tiene que ver la cara; nunca un solo dedo hacia arriba; en la caminata, brazo y pierna van cruzados y el fondo corre a la velocidad del pie apoyado; elegir fondos con piso donde pararse (`BAJA`). Tarda unos 6 segundos por cuadro en cada núcleo.

Un aviso del escáner no prueba que algo sea malo; ante la duda no se instala.
