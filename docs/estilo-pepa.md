# Estilo de Pepa en los carruseles

## Poses: cuándo usar cada una

- **Guiño** (`guino`, `guino_senalando`, `chef_guino`, `chef_senalando`): **una sola lámina por carrusel, como mucho**. Va donde está el súper dato, y en muchos carruseles no va en ninguna. Si guiña en todas las láminas, "parece que está tuerta". `pipeline/carousel.py` frena el render si hay más de un guiño.
- **Ojos abiertos** (el resto de las láminas):
  - `saludo`, `senalando`, `explicando`, `pensando`, `sorprendida`, `preocupada`, `festejando`, `festejando_brillos`, `saltando`, `pala`.
  - Para gastronomía: `chef_saludo`, `chef_explicando`, `chef_senalando_abierta`, `chef_festejando`.
- Variá las poses entre láminas y elegí la que acompañe el tono: `preocupada` para una mala noticia o algo que cierra pronto, `pensando` para "cómo leer el dato", `festejando` para una buena noticia.

## Otras reglas que ya veníamos usando

- Pepa va en todas las láminas.
- Los fondos son pintados, nunca íconos pegados.
- Donde más hay que esforzarse es en el gancho de la portada.
- Máximo 5 hashtags.
- Cada número necesita 2 fuentes, o si no va atribuido ("según...") o marcado "a confirmar".
