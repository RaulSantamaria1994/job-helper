# Constitución

## Objetivo

Ayuda personal de búsqueda de empleo que recolecta y filtra ofertas de LinkedIn para una persona. La herramienta lista hasta cinco ofertas al día y, para cada una, adapta un CV y una cover letter modelo de la persona. La puntuación de encaje es determinista, en código, con una rúbrica de pesos que suman 100; las exclusiones duras y el total ponderado viven en dominio. No es un servicio multiusuario.

## Alcance

Entra: una persona en su propio ordenador; ofertas de LinkedIn; perfil local en markdown; criterios locales en YAML; Chrome real enganchado por CDP; filtros duros; shortlist diaria; puntuación en código; memoria semántica (Mem0 + Qdrant local) con embeddings y chat vía OpenCode; CV y cover letter modelo locales en markdown, adaptados a cada oferta de la shortlist con el chat de OpenCode; notebook de Jupyter; documentación local.

Queda fuera: login automatizado, cualquier acción de escritura en LinkedIn (mensajes, conexiones, candidaturas), enviar candidaturas, decisiones sobre personas, perfilado de personas, servicio remoto, datos de menores, puntuar con un modelo de IA y cualquier API de IA de pago distinta de OpenCode.

## Principios

- El dominio no hace entrada ni salida.
- Capas claras: dominio, aplicación, infraestructura y shared; composición única en `job_helper.bootstrap`.
- Playwright solo en `infrastructure/browser/`; Mem0 solo en `infrastructure/ai/`; PyYAML solo en `infrastructure/storage/`.
- La puntuación de encaje corre en código local. OpenCode alimenta la memoria semántica (chat y embeddings) y adapta el CV y la cover letter; nunca puntúa.
- Privacidad: ficheros reales fuera de git; sin secretos en logs ni errores; puertos locales; solo lectura en LinkedIn.
- Honestidad: no afirmar cumplimiento legal; huecos declarados; no inventar datos de una oferta; los documentos adaptados solo usan hechos del CV modelo y la persona los revisa antes de enviarlos.

## Datos personales

- **Rol en el tratamiento:** responsable
- **Interesados:** la persona que configura y usa el proyecto y las personas de terceros que aparecen en las ofertas leídas (equipos de contratación). No se tratan datos de menores de 14 años.
- **Base jurídica:** interés legítimo (RGPD 6.1.f) — la búsqueda de empleo de la persona usuaria. El test de tres partes está en docs/dpia.md.
- **Categorías especiales:** no
- **Encargados:** el proveedor de OpenCode, para el texto del perfil y el título y la descripción de las ofertas puntuadas, con el fin de generar embeddings y recuerdos; y para el CV modelo, la cover letter modelo y el título, empresa, ubicación y descripción de las ofertas de la shortlist, con el fin de adaptar los documentos. Qdrant corre en `127.0.0.1:6334`.
- **Conservación:** el contacto de contratación no se persiste ni se envía a OpenCode. El estado de ofertas guarda el identificador de LinkedIn, su estado (`new`, `seen` o `rejected`) y el resumen de la oferta sin contacto de contratación. El historial de Mem0 vive en `data/` y los vectores de Qdrant en el volumen Docker local `mem0-qdrant`. Los documentos adaptados viven en `data/applications/`. El perfil, los criterios, el CV y la cover letter modelo viven en ficheros locales que no se suben.
- **Estado de la DPIA:** hecha (2026-12-04).
