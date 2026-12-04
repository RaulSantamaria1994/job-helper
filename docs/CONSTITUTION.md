# Constitución

## Objetivo

Ayuda personal de búsqueda de empleo que recolecta y filtra ofertas de LinkedIn para una persona. La herramienta lista hasta cinco ofertas al día. La puntuación de encaje es determinista, en código, con una rúbrica de pesos que suman 100; las exclusiones duras y el total ponderado viven en dominio. No es un servicio multiusuario.

## Alcance

Entra: una persona en su propio ordenador; ofertas de LinkedIn; perfil local en markdown; criterios locales en YAML; Chrome real enganchado por CDP; filtros duros; shortlist diaria; puntuación en código; memoria semántica (Mem0 + Qdrant local) con embeddings y chat vía OpenCode; notebook de Jupyter; documentación local.

Queda fuera: login automatizado, cualquier acción de escritura en LinkedIn (mensajes, conexiones, candidaturas), decisiones sobre personas, perfilado de personas, servicio remoto, datos de menores, puntuar con un modelo de IA y cualquier API de IA de pago distinta de OpenCode para la memoria.

## Principios

- El dominio no hace entrada ni salida.
- Capas claras: dominio, aplicación, infraestructura y shared; composición única en `job_helper.bootstrap`.
- Playwright solo en `infrastructure/browser/`; Mem0 solo en `infrastructure/ai/`; PyYAML solo en `infrastructure/storage/`.
- La puntuación de encaje corre en código local. OpenCode solo alimenta la memoria semántica (chat y embeddings).
- Privacidad: ficheros reales fuera de git; sin secretos en logs ni errores; puertos locales; solo lectura en LinkedIn.
- Honestidad: no afirmar cumplimiento legal; huecos declarados; no inventar datos de una oferta.

## Datos personales

- **Rol en el tratamiento:** responsable
- **Interesados:** la persona que configura y usa el proyecto y las personas de terceros que aparecen en las ofertas leídas (equipos de contratación). No se tratan datos de menores de 14 años.
- **Base jurídica:** interés legítimo (RGPD 6.1.f) — la búsqueda de empleo de la persona usuaria. El test de tres partes está en docs/dpia.md.
- **Categorías especiales:** no
- **Encargados:** el proveedor de OpenCode, solo para el texto del perfil y el título y la descripción de las ofertas puntuadas, con el fin de generar embeddings y recuerdos. Qdrant corre en `127.0.0.1:6334`.
- **Conservación:** el contacto de contratación no se persiste ni se envía a OpenCode. El estado de ofertas vistas guarda solo el identificador de LinkedIn. Los vectores y el historial de Mem0 viven en `data/`. El perfil y los criterios viven en ficheros locales que no se suben.
- **Estado de la DPIA:** hecha (2026-12-04).
