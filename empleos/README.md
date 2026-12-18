# Búsqueda automática de empleos en San Juan

Todos los días, junto con el informe de las 7:36, Claude busca avisos de trabajo en San Juan y los va juntando en `registro.json`. Cuando hay 10 listos, arma el carrusel de 12 imágenes: tapa, 10 avisos y cierre con aviso de estafas.

## De dónde salen

- **Randstad y CareerMine**: los lee `python3 pipeline/empleos.py buscar`. Muestran empresa, fecha de publicación y vencimiento en cada aviso.
- **Buscador web**: convocatorias en sitios oficiales de empresas, consultoras y gobierno, y notas de diarios locales que den el link oficial. Estos avisos se cargan a mano en el registro, con el mismo formato.
- **No se usan**: Indeed, Computrabajo, Bumeran y ZonaJobs. Bloquean el acceso automático y no se fuerza la entrada: nada de hacerse pasar por un navegador ni entrar por sus APIs internas. El Portal Empleo del Gobierno nacional no responde desde este entorno.

## Cuándo un aviso pasa a "listo"

1. Tiene **empresa o consultora con nombre**. "Importante empresa" sirve solo si la consultora que publica tiene nombre, como "Randstad, para una empresa minera".
2. Se postula por un **canal oficial**: el sitio de la empresa o de la consultora, o un mail con el dominio de la empresa.
3. Se publicó **hace 5 días o menos** cuando lo encontramos, y **sigue abierto** el día que se arma el carrusel. Si el aviso no dice hasta cuándo está abierto, se da por vencido a los 15 días.
4. Es en la **provincia de San Juan**.

## Se descarta

- Avisos sin empresa que solo dan un Gmail, Hotmail o WhatsApp.
- Pedidos de plata, de códigos o de datos bancarios.
- Promesas de sueldos altos "sin experiencia" en puestos técnicos.

En la "nota" queda anotada la razón de cada descarte.

## Formato de cada aviso (`registro.json`)

| Campo | Qué lleva |
|---|---|
| `url` | link oficial para postularse |
| `fuente` | de dónde salió el aviso |
| `puesto` | nombre del puesto |
| `empresa` | empresa o consultora |
| `lugar` | dónde es el trabajo |
| `jornada_txt` | jornada o modalidad |
| `publicado` | fecha de publicación (AAAA-MM-DD) |
| `vence` | hasta cuándo está abierto (AAAA-MM-DD o vacío) |
| `requisitos` | lista de 3 o 4 requisitos, cortos |
| `postular` | cómo postularse, en una frase |
| `estado` | `revisar`, `listo` o `descartado` |
| `nota` | comentario o razón del descarte |
| `carrusel` | id del post donde salió |
| `dia` | fecha en que salió como «El laburo del día» |

## Comandos

```
python3 pipeline/empleos.py buscar      # trae avisos nuevos (de 5 días o menos)
python3 pipeline/empleos.py estado      # cuántos hay listos
python3 pipeline/empleos.py carrusel    # con 10 listos, arma y dibuja el post (resumen semanal)
python3 pipeline/empleos.py dia         # «El laburo del día» de mañana: 3 láminas + video, a la cola para las 7:30
python3 pipeline/publicar.py ID         # arma la carpeta publish/ID
```

`buscar --dias 21` trae también avisos abiertos más viejos, si se decide aflojar la regla de los 5 días.

## «El laburo del día»

Un aviso por día, en 3 láminas (tapa, qué piden y cómo postularte) y su video animado, para que la cuenta tenga todos los días el tema que más rinde. Lo arma el informe de las 7:36 para la mañana siguiente a las 7:30, y queda en la cola sin aprobar hasta el «dale».

- Elige entre los avisos `listo` que siguen abiertos ese día y que nunca fueron laburo del día: primero los que tienen link oficial, después los que no salieron en ningún carrusel, y entre esos, los más nuevos. No repite empresa en 3 días.
- Si el aviso ya salió en un carrusel, reusa su lámina revisada (tarea, extras y fondo), pero siempre con un fondo pintado.
- Antes de armarlo, si el link se puede abrir (Randstad, CareerMine o el sitio de la empresa), se confirma que siga publicado.
- El carrusel de 10 sigue como resumen semanal.
