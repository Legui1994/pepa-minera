# Cola de publicación

Un archivo `ID.json` por post. Lo maneja `pipeline/redes.py` (ver `docs/automatizacion.md`).

- `aprobado`: nada sale sin `true`. Se aprueba con `python3 pipeline/redes.py aprobar ID --cuando "AAAA-MM-DD HH:MM"`.
- `cuando`: hora de salida (Argentina). Si pasaron más de 3 horas, queda `vencido` y no sale.
- `redes`: estado por red: `pendiente`, `publicado` (con `link`), `borrador` (TikTok: en tu bandeja), `error`, `vencido` o `manual` (se sube a mano; se marca con `aprobar ID --cuando ... --solo instagram`).
- `CONEXION.md`: el último chequeo de las claves de cada red (sin claves ni datos personales). Se rehace con cada cambio en esta carpeta y, mientras falte una clave, cada 30 minutos. «OK» quiere decir que esa red está lista para publicar.
- Si existe el archivo `PAUSA` en esta carpeta, no sale nada.

GitHub Actions (`.github/workflows/publicar.yml`) revisa esta carpeta cada 30 minutos y guarda acá el resultado.
