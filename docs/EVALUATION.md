# Plan de evaluación

Este documento define cómo se comprueba que job-helper funciona y cuándo un cambio lo empeora. Hay dos niveles: los tests automáticos, que corren en cada PR, y la revisión manual de la persona sobre sus propias ejecuciones.

## 1. Qué se evalúa

| Ámbito | Qué se comprueba | Dónde |
|---|---|---|
| Extracción | Que las tarjetas y el detalle de una oferta se leen por encabezados y texto visible, no por clases CSS, también con la búsqueda semántica de LinkedIn | `tests/domain/test_job_card.py`, `tests/domain/test_offer_detail.py`, `tests/domain/test_infer_fields.py`, fixtures HTML en `tests/fixtures/` |
| Exclusiones duras | Que una oferta que choca con un filtro duro se descarta antes de puntuar | `tests/domain/test_exclusion.py` |
| Puntuación | Que las seis subpuntuaciones y el total ponderado salen como dicen las reglas: pesos que suman 100, redondeo hacia arriba en los medios, salario y tamaño ausentes neutros | `tests/domain/test_scoring.py` |
| Lista corta | Que lista como mucho cinco ofertas, solo por encima del umbral, ordenadas por total, y que puede listar menos | `tests/domain/test_scoring.py`, `tests/application/test_build_daily_shortlist.py` |
| Ritmo y freno | Que los topes de búsquedas, ofertas y páginas de empresa no se pueden subir desde el YAML, que las esperas tienen límite y que un CAPTCHA o una sesión cerrada paran la ejecución | `tests/domain/test_volume_and_pace.py`, `tests/domain/test_session_and_risk.py`, `tests/application/test_run_brake.py` |
| Estados | Que las ofertas pasan de nuevas a vistas, que las rechazadas se mantienen y que una oferta solo se marca vista después de guardarse en la memoria | `tests/application/test_build_daily_shortlist.py`, `tests/application/test_offer_catalog.py`, `tests/infrastructure/test_offer_state.py` |
| Adaptación de documentos | Que solo se adaptan las ofertas elegidas, que el CV y la oferta se envían como datos, que un fallo en una oferta no para las demás y que los errores no llevan secretos ni texto | `tests/application/test_tailor_documents.py`, `tests/infrastructure/test_document_tailor.py` |
| Aviso de términos | Que se señalan los nombres de la oferta que el documento añade y el modelo no tenía, sin falsas alarmas por mayúsculas de inicio de frase, la empresa o el puesto en la carta | `tests/domain/test_application_documents.py` |
| Fronteras | Que cada capa solo importa lo que le corresponde | `uv run lint-imports`, `tests/test_import_linter.py` |

## 2. Evaluación automática

Los tests usan datos inventados y HTML guardado en `tests/fixtures/`. No abren Chrome, no llaman a LinkedIn ni a OpenCode y no necesitan Qdrant. Los adaptadores externos se sustituyen por dobles.

La verificación completa son cuatro comandos:

```bash
uv run pytest
uv run ruff check
uv run ruff format --check
uv run lint-imports
```

La CI de GitHub ([.github/workflows/ci.yml](../.github/workflows/ci.yml)) los ejecuta en cada PR contra `staging` o `main`.

### Criterio de regresión

- Un PR no se fusiona si falla alguno de los cuatro comandos.
- Un cambio en los pesos, el umbral o las reglas de puntuación actualiza a la vez `criteria.example.yaml`, [system-card.md](system-card.md) y los tests que los fijan.
- Un error de extracción encontrado en una ejecución real se reproduce primero con un fixture HTML inventado y un test que falla. Después se corrige.

## 3. Evaluación manual

La calidad de la lista corta y de los documentos depende del perfil y del mercado de cada persona, así que no hay un dataset de ofertas reales en el repositorio: serían datos de terceros. La persona evalúa sus propias ejecuciones con lo que job-helper ya guarda en `data/`.

### Lista corta

Después de cada ejecución, la persona marca cada oferta como vista o rechazada en el notebook. Con esos estados se calcula:

| Medida | Cómo se obtiene | Qué indica |
|---|---|---|
| Ofertas por ejecución | Número de ofertas de la lista corta | Si el umbral es demasiado alto (casi siempre cero) o demasiado bajo (siempre cinco) |
| Tasa de rechazo | Rechazadas entre listadas | Si la puntuación deja pasar ofertas que no encajan |
| Ejecuciones bloqueadas | Entradas de `data/runs.jsonl` con `signal` distinto de `null` | Si el ritmo es demasiado agresivo para LinkedIn |

Si la tasa de rechazo sube, se revisan antes los criterios (`criteria.yaml`) que el código.

### Documentos adaptados

Antes de enviar un documento, la persona comprueba:

1. Que no aparece ninguna experiencia, cifra, fecha ni tecnología que no esté en su CV modelo.
2. Que los términos que señala el aviso están justificados o se quitan.
3. Que la carta nombra bien la empresa y el puesto.

Si un documento inventa un hecho, se abre una issue `fix` con el caso reproducido con datos inventados.

## 4. Lo que no se evalúa

- La calidad de redacción del modelo de chat. No hay juez automático ni métricas de texto.
- La recuperación de la memoria semántica. En este incremento job-helper guarda recuerdos en Mem0, pero no los consulta.
- El comportamiento contra LinkedIn en vivo. Solo se prueba con HTML guardado.
