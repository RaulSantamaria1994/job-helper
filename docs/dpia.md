# Evaluación de impacto (DPIA)

Documento orientativo. No certifica cumplimiento del RGPD.

## Tratamiento

job-helper lee ofertas públicas de LinkedIn en el navegador de la persona usuaria, filtra y puntúa en local, y muestra una lista corta. La puntuación es determinista y corre en código, en el mismo ordenador. La memoria semántica guarda el perfil y las ofertas puntuadas en Qdrant local; para embeddings y chat envía título, descripción y perfil a OpenCode. Para cada oferta de la shortlist, envía a OpenCode el CV modelo, la cover letter modelo y el título, empresa, ubicación y descripción de la oferta, y guarda en local el CV y la carta adaptados.

## Interesados

- La persona que busca empleo (perfil y criterios locales).
- Personas nombradas en el equipo de contratación de una oferta pública.

## Datos

- Perfil en markdown y criterios en YAML, en el disco local, fuera de git.
- Identificador de LinkedIn de ofertas ya vistas.
- Nombre y cargo del equipo de contratación, solo en memoria durante la ejecución.
- Texto del perfil, título y descripción de ofertas puntuadas, enviado a OpenCode para la memoria semántica. El contacto de contratación no forma parte de ese envío.
- CV y cover letter modelo en markdown, en el disco local, fuera de git. Incluyen datos de contacto, historial laboral y formación de la persona usuaria. Se envían a OpenCode junto con título, empresa, ubicación y descripción de cada oferta de la shortlist.
- CV y cover letter adaptados, en `data/applications/<id>/`, fuera de git.

## Base jurídica

Interés legítimo (art. 6.1.f): la persona usa la herramienta para su propia búsqueda de empleo.

Test de tres partes:

1. Finalidad: seleccionar ofertas que encajan con el perfil.
2. Necesidad: sin leer el detalle público no se puede filtrar. Adaptar el texto del CV a una oferta requiere enviar el CV y la oferta al modelo; solo se envían las ofertas de la shortlist, como mucho cinco al día.
3. Equilibrio: no se contacta a nadie, no se persiste el contacto, el volumen es bajo y el ritmo es humano. La puntuación no sale de la máquina. A OpenCode van perfil, CV, cover letter modelo y los datos de la oferta, sin el contacto de contratación. La persona usuaria decide qué pone en su CV modelo.

## Riesgos y medidas

- Fuga del perfil: los ficheros reales están en `.gitignore`.
- Envío a un proveedor de IA: la puntuación es local. OpenCode recibe perfil, título y descripción para la memoria, y CV, carta modelo y datos de la oferta para adaptar documentos; la clave no se registra. Qdrant queda en `127.0.0.1:6334`.
- Contacto de contratación en disco o en OpenCode: el código no lo escribe ni lo incluye en el recuerdo ni en la petición de adaptación.
- CV con datos de contacto enviado a OpenCode: lo envía la propia persona interesada, con su configuración. Si no quiere enviarlos, quita teléfono o correo de `cv.md` y los añade a mano al documento final.
- Documento adaptado con datos falsos: el prompt prohíbe inventar hechos; la celda señala los nombres de la oferta que no están en el modelo; la persona revisa antes de enviar.
- Bloqueo o CAPTCHA: la ejecución para y deja un fichero de bloqueo local.

## Conservación y derechos

El contacto no se conserva. El estado de vistos guarda el id. Los documentos adaptados se sobrescriben si se vuelve a generar la misma oferta. La persona borra `data/` cuando quiera. Los derechos se ejercen hablando con quien ejecuta la herramienta.
