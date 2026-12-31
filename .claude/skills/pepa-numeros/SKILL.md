---
name: pepa-numeros
description: Leer capturas de estadísticas de TikTok, Instagram o YouTube de Pepa Minera, anotarlas y decir qué conviene publicar. Usar cuando Legui manda una captura de números, pregunta cómo viene la cuenta, qué rinde o qué subir.
---

# Detective de números

1. **Leer la captura.** Anotar solo lo que se ve. Lo que no aparece va vacío, nunca 0 ni un número estimado. "1,2 mil" se anota 1200 y en la nota "redondeado".
2. **Anotar.** Una fila por publicación y por red en `metricas/publicaciones.csv`; seguidores en `metricas/cuentas.csv`. No se pisan filas viejas: se agregan.
   - `captura` y `publicado`: `AAAA-MM-DD` o `AAAA-MM-DDTHH:MM` si se sabe la hora.
   - `tema`: trabajo, alerta, trámites, economía, San Juan, minería San Juan, minería Chile, historias, cursos, negocios.
   - `formato`: carrusel, video, reel de carrusel. `protagonista`: Pepa, Tito, Pepita, Tito y Pepita.
3. **Correr** `python3 pipeline/detective.py [planilla.xlsx]`.
4. **Contar en criollo:** qué anda, qué no, y UNA cosa para probar esta semana. Tabla corta.

## Cuidados
- TikTok e Instagram se miran por separado: rinden al revés.
- Menos de 3 publicaciones es una pista, no una conclusión. Decirlo.
- Las capturas tienen distinta antigüedad: una publicación vieja junta más vistas. Avisarlo si cambia la lectura.
- Lo que más importa para crecer son seguidores, guardados y compartidos cada 1.000 vistas. Si faltan, pedir esa captura.
- No prometer resultados ni inventar horarios ideales: salen de los datos o no se dicen.
- El repositorio es público: ni nombres de seguidores ni comentarios.
