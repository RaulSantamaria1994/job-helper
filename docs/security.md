# Modelo de amenazas

Ámbito: una persona en su ordenador, Chrome real por CDP, Qdrant local, OpenCode para la memoria y la adaptación de documentos, ficheros en `data/`.

## Activos

- Perfil y criterios reales.
- CV y cover letter modelo reales, y los documentos adaptados en `data/applications/`.
- Cookie de sesión de LinkedIn en el Chrome de la persona.
- Puerto CDP `127.0.0.1:9222`.
- Puerto Qdrant `127.0.0.1:6334`.
- Clave de OpenCode en `.env`.
- Identificadores de ofertas vistas.
- Historial de Mem0 en `data/` y vectores en el volumen Docker local `mem0-qdrant`.

## Amenazas y respuestas

- Credenciales en el código: no se teclean. El login es manual.
- Playwright lanza un Chromium distinto: prohibido. Solo `connect_over_cdp`.
- CDP expuesto a la red: el README pide bind local. El código se conecta a `127.0.0.1`.
- Logs con secretos: el log de ejecuciones guarda URL sin consulta, límites y resultado. Sin cookies, sin perfil, sin cuerpo de página, sin clave de OpenCode.
- Memoria que arrastra el contacto de contratación: el DTO de recuerdo no tiene ese campo; a OpenCode van título y descripción.
- Puntuación inventada: las seis subnotas salen de reglas de dominio, sin modelo. El salario ausente no penaliza en código.
- Volumen que parece un scraper: topes duros 2/12/2, tecleo letra a letra, pausas, freno ante CAPTCHA.
- Inyección de instrucciones desde una oferta: la descripción va entre `<oferta>` y `</oferta>` y el prompt de sistema dice que ese texto es un dato. Es una mitigación, no una garantía: la persona revisa el documento antes de enviarlo.
- Ruta de escritura manipulada: la carpeta de cada oferta es su identificador de LinkedIn. El dominio y el almacén rechazan cualquier identificador que no sea solo dígitos.
- Errores de OpenCode con secretos o texto: el adaptador devuelve el tipo de error, sin el mensaje del proveedor, sin la clave y sin el CV.
- Cerrar el Chrome de la persona al terminar: `close()` corta Playwright y no manda cerrar el proceso de Chrome.

## Lo que no cubre

Un atacante con acceso a la sesión de usuario del sistema. No hay cifrado de `data/` más allá de los permisos del fichero.
