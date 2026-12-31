---
name: pepa-almanaque
description: Fechas de San Juan, la minería, trámites y feriados para planear contenido de Pepa Minera. Usar cuando Legui pide ideas, qué subir, o qué se viene.
---

# Almanaque sanjuanino

- `python3 pipeline/almanaque.py` muestra los próximos 45 días. `… almanaque.py 90 2027-04-01` cambia el plazo y el inicio.
- Marca **PREPARAR YA** cuando entró en los días de anticipación.
- **a confirmar:** no se publica la fecha sin buscarla antes. **fija:** no cambia de un año a otro. **confirmada:** tiene fuente, se vuelve a mirar antes de publicar.
- Al encontrar una fecha nueva, sumarla a `fechas.json` con su estado y fuente.
- No programar nada: esto solo avisa cuando se lo consulta.
- En fechas de duelo (terremotos) no van chistes ni música alegre.
