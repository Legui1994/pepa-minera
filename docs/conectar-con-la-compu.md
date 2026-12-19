# Conectar Instagram a Upload-Post desde la compu

Estas son instrucciones para **Claude en la app de la compu de Legui**, para hacer la conexión con él. Legui está al lado y escribe sus contraseñas.

**Usá tu navegador integrado** (el navegador propio de la app de Claude), **no el control de la computadora**. Así Legui inicia sesión una sola vez en cada sitio (Google, Instagram, Upload-Post, GitHub), las sesiones quedan guardadas, y no tiene que aprobar cada app ni cada clic. Si el navegador pide aprobar un sitio, pedile a Legui que lo apruebe **para todo el sitio**, no para una sola vez. Cuando haga falta que Legui escriba algo en el navegador, decile que lo abra con el ícono del globo (o Ctrl+Shift+B en Windows, Cmd+Shift+B en Mac).

## Para qué es

Pepa Minera publica sola con GitHub Actions (ver `docs/automatizacion.md`). Para Instagram usa **Upload-Post** (upload-post.com), con el **plan gratis**. Solo falta conectar la cuenta y guardar la clave en GitHub.

## Reglas

- **No se paga nada.** Si Upload-Post pide tarjeta o un pago, frená y avisale a Legui.
- **Contraseñas y códigos los escribe Legui**, no Claude.
- **La clave de Upload-Post no se muestra ni se escribe en ningún chat.** Se copia y se pega directo en GitHub. El repositorio es público.
- **No se publica nada** en Instagram en este paso.
- Si una pantalla no coincide con lo que dice acá, describile a Legui lo que ves y preguntale antes de seguir.

## Pasos

1. **Instagram profesional.** La cuenta @pepaminera tiene que ser profesional (tipo **Creador**).
   - Probá en instagram.com: Configuración → *Tipo de cuenta y herramientas*. Si dice «Cambiar a cuenta personal», ya es profesional: seguí al paso 2.
   - Si dice «Cambiar a cuenta profesional», tocalo → **Creador** → categoría «Creador de contenido digital». Si ofrece unir una página de Facebook, tocá **Omitir**: no hace falta.
   - Si en la web no aparece la opción, guiá a Legui para hacerlo en el celular: perfil → ☰ → *Configuración y actividad* → *Tipo de cuenta y herramientas* → *Cambiar a cuenta profesional* → **Creador** → *Omitir* lo de Facebook.
2. **Cuenta en Upload-Post.** Entrá a https://app.upload-post.com y registrate con la cuenta de Google de Legui. Elegí el plan **gratis** (Free).
3. **Perfil.** Creá un perfil (en Upload-Post se llama *profile* o *user*) con el nombre exacto `pepaminera`.
4. **Conectar Instagram.** Dentro de ese perfil, tocá *Connect* en **Instagram** y entrá con la cuenta @pepaminera. Aceptá los permisos que pida.
5. **Clave.** En *API Keys*, generá una clave nueva y copiala al portapapeles.
6. **Guardarla en GitHub.** Abrí https://github.com/Legui1994/pepa-minera/settings/secrets/actions/new (si GitHub pide entrar, Legui pone su usuario y contraseña).
   - *Name*: `UPLOADPOST_API_KEY`
   - *Secret*: pegá la clave
   - Tocá **Add secret**.
7. **Listo.** Decile a Legui que vuelva al chat de Pepa en Claude Code y escriba **«listo»**. Ahí se prueba la conexión y se publica el primer post.
