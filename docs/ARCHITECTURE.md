# Mapa de capas

Estas rutas son la única referencia válida para ubicar archivos. Objetivo, alcance y principios: [docs/CONSTITUTION.md](CONSTITUTION.md).

job-helper es un paquete Python (`src/job_helper/`) gestionado con uv. La interfaz es un notebook de Jupyter.

## Mapa de capas

| Rol | Ruta o glob | Notas |
| --- | --- | --- |
| Presentación | `notebooks/` | `notebooks/daily.ipynb`. Celdas delgadas: validan, invocan un caso de uso vía `job_helper.bootstrap` y muestran. No importa dominio ni infraestructura. |
| Aplicación | `src/job_helper/application/` | Casos de uso y puertos. Un caso de uso por archivo; un puerto por archivo. |
| Dominio | `src/job_helper/domain/` | Conceptos y reglas. Sin entrada ni salida. |
| Infraestructura | `src/job_helper/infrastructure/` | `browser/`, `ai/`, `storage/`. Independientes entre sí. |
| Shared | `src/job_helper/shared/` | Catálogo y fábrica de errores. |
| Platform | Sin carpeta | Se crea `src/job_helper/platform/` si hace falta. |
| Raíz de composición | `src/job_helper/bootstrap/` | Único sitio donde se crean las dependencias concretas. |
| Pruebas | `tests/` | Árbol paralelo a las capas. Fixtures HTML ficticios en `tests/fixtures/`. |
| Plantillas locales | `profile.example.md`, `criteria.example.yaml`, `cv.example.md`, `cover-letter.example.md` | Raíz del repositorio. `profile.md`, `criteria.yaml`, `cv.md` y `cover-letter.md` no se versionan. |

## Módulos

- Cómo se reconoce un módulo: el proyecto tiene un solo módulo, `job_helper`.
- API pública: los tipos y funciones de cada archivo de `src/job_helper/domain/` y de `src/job_helper/shared/`.

Los modelos del dominio heredan `DomainModel` (`frozen=True`, `extra="forbid"`). El dominio no hace entrada ni salida.

## Framework

| Ruta impuesta | Rol | Restricción |
| --- | --- | --- |
| `notebooks/*.ipynb` | Presentación | Celdas delgadas. |
| `src/job_helper/infrastructure/ai/` | Infraestructura | Mem0 y el SDK de OpenAI solo se importan aquí. |
| `src/job_helper/infrastructure/browser/` | Infraestructura | Playwright solo se importa aquí, y solo para `connect_over_cdp`. |
| `src/job_helper/infrastructure/storage/` | Infraestructura | PyYAML solo se importa aquí. |

## Intensidad y organización

- Intensidad:
  - `job_helper`: completa.
- Organización: solo por capa, dentro de `src/job_helper/`.
- Nombres de archivo: `snake_case.py`.
- Unidades por archivo: un caso de uso por archivo; los puertos de la aplicación, un archivo por puerto.

## Estilo de los casos de uso

Funciones fábrica. Cada caso de uso recibe los puertos y devuelve la función que ejecuta el comando.

## Vocabulario de operaciones

- Verbo de lectura: `load`

| Módulo | Operación | Qué significa |
| --- | --- | --- |
| `job_helper` | excluir (`exclude`) | Descartar una oferta que incumple un filtro duro |
| `job_helper` | deduplicar (`deduplicate`) | Conservar la primera oferta de cada ID no visto |
| `job_helper` | presupuestar volumen | Contar búsquedas, ofertas abiertas y páginas de empresa |
| `job_helper` | pausar (`pace`) | Calcular pausas de ritmo humano |
| `job_helper` | teclear (`keystroke`) | Calcular la espera entre caracteres |
| `job_helper` | decidir sesión | Veredicto de la sesión de LinkedIn |
| `job_helper` | detectar riesgo | Clasificar CAPTCHA, actividad inusual o sesión cerrada |
| `job_helper` | extraer tarjetas | Sacar del HTML las tarjetas mínimas |
| `job_helper` | extraer detalle | Descripción, contacto, señales y tamaño |
| `job_helper` | inferir campos | Modalidad, seniority, salario y contrato a partir del texto visible |
| `job_helper` | mirar empresa | Visitar la página de empresa si faltan señales |
| `job_helper` | puntuar | Seis subnotas deterministas y un total ponderado |
| `job_helper` | recordar | Guardar el perfil y las ofertas puntuadas en la memoria semántica |
| `job_helper` | preseleccionar | Lista diaria de hasta cinco ofertas |
| `job_helper` | listar ofertas | Agrupar las ofertas guardadas en nuevas, vistas y rechazadas |
| `job_helper` | marcar estado | Pasar ofertas elegidas a vistas, rechazadas o nuevas |
| `job_helper` | adaptar CV | Adaptar el CV modelo para los IDs de oferta elegidos |
| `job_helper` | adaptar cover letter | Adaptar la cover letter modelo para los IDs de oferta elegidos |
| `job_helper` | señalar términos | Nombres de la oferta que el documento adaptado añade y el modelo no tiene |
| `job_helper` | frenar ejecución | Parar ante una señal de riesgo |

## Errores de dominio

- Cómo se entregan: excepciones.
- Dónde vive el catálogo: `src/job_helper/shared/errors.py`.
- `kind` además de VALIDATION, NOT_FOUND y CONFLICT: ninguno.
- Qué se hace fuera del dominio: el notebook muestra el mensaje; un error técnico se muestra sin secretos.

`REASONS` contiene `weights_sum` y `not_digits`. Errores técnicos (`CriteriaLoadError`, `ProfileLoadError`, `TemplateLoadError`, `BrowserSessionError`, `MemorySettingsError`, `SemanticMemoryError`, `DocumentTailoringError`, `ApplicationStoreError`) viven junto al adaptador o al puerto y no entran en el catálogo.

`DocumentTailoringError` y `ApplicationStoreError` se declaran en el puerto de aplicación: el caso de uso los recoge por oferta y sigue con la siguiente.

`RunBlockedError` y `RiskDetectedError` son de aplicación.

## Verificación de fronteras

- Herramienta: import-linter, en `[tool.importlinter]` de `pyproject.toml`.
- Comando: `uv run lint-imports`.

Cinco contratos: capas; independencia de `browser`, `ai` y `storage`; sin Playwright fuera de `browser`; sin PyYAML fuera de `storage`; sin Mem0 ni OpenAI fuera de `ai`.

`job_helper.bootstrap` no figura como origen en ningún contrato.

Linter: Ruff. Tests: pytest. Sin integración continua: las fronteras se comprueban en local.

## Excepciones y decisiones

| Fecha | Regla | Decisión | Motivo |
| --- | --- | --- | --- |
| 2026-12-04 | R-AGT-07 | La puntuación vive en dominio; Mem0 solo en `infrastructure/ai/`. | El encaje no depende de un modelo. |
| 2026-12-04 | R-EST-06 | Sin CI: `uv run lint-imports` en local. | Proyecto personal. |
| 2026-12-04 | R-DOM-01 | El dominio importa pydantic para modelos, sin E/S. | Pydantic es la biblioteca de modelos. |
| 2026-12-04 | R-SHR-02 | El catálogo vive en shared. | Lo importan dominio y aplicación. |
| 2026-12-04 | R-PAR-01 | `human_pacer` y `keystroke` aceptan un `Random` inyectable; por defecto el del módulo. | Los tests fijan la semilla. |
| 2026-12-04 | R-PRE-04 | El notebook no importa infraestructura: `bootstrap.run_daily_shortlist` abre y cierra Chrome. | Presentación delgada. |
| 2026-12-04 | R-AGT-08 | Mem0 y el SDK de OpenAI solo en `infrastructure/ai/`. | El dominio no depende del proveedor de memoria. |
| 2026-12-09 | R-AGT-07 | El chat de OpenCode adapta CV y cover letter en `infrastructure/ai/document_tailor.py`; la puntuación sigue en dominio. | Reescribir texto necesita un modelo; decidir el encaje, no. |
