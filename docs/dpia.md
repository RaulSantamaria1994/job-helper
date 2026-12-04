# Evaluación de impacto (DPIA)

Documento orientativo. No certifica cumplimiento del RGPD.

## Tratamiento

job-helper lee ofertas públicas de LinkedIn en el navegador de la persona usuaria, filtra y puntúa en local, y muestra una lista corta. La puntuación es determinista y corre en código, en el mismo ordenador. La memoria semántica guarda el perfil y las ofertas puntuadas en Qdrant local; para embeddings y chat envía título, descripción y perfil a OpenCode.

## Interesados

- La persona que busca empleo (perfil y criterios locales).
- Personas nombradas en el equipo de contratación de una oferta pública.

## Datos

- Perfil en markdown y criterios en YAML, en el disco local, fuera de git.
- Identificador de LinkedIn de ofertas ya vistas.
- Nombre y cargo del equipo de contratación, solo en memoria durante la ejecución.
- Texto del perfil, título y descripción de ofertas puntuadas, enviado a OpenCode para la memoria semántica. El contacto de contratación no forma parte de ese envío.

## Base jurídica

Interés legítimo (art. 6.1.f): la persona usa la herramienta para su propia búsqueda de empleo.

Test de tres partes:

1. Finalidad: seleccionar ofertas que encajan con el perfil.
2. Necesidad: sin leer el detalle público no se puede filtrar.
3. Equilibrio: no se contacta a nadie, no se persiste el contacto, el volumen es bajo y el ritmo es humano. La puntuación no sale de la máquina. A OpenCode solo van perfil, título y descripción, sin el contacto de contratación.

## Riesgos y medidas

- Fuga del perfil: los ficheros reales están en `.gitignore`.
- Envío a un proveedor de IA: la puntuación es local. OpenCode recibe perfil, título y descripción para la memoria; la clave no se registra. Qdrant queda en `127.0.0.1:6334`.
- Contacto de contratación en disco o en OpenCode: el código no lo escribe ni lo incluye en el recuerdo.
- Bloqueo o CAPTCHA: la ejecución para y deja un fichero de bloqueo local.

## Conservación y derechos

El contacto no se conserva. El estado de vistos guarda el id. La persona borra `data/` cuando quiera. Los derechos se ejercen hablando con quien ejecuta la herramienta.
