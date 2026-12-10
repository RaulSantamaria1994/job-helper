# job-helper

Ayuda personal y local para la búsqueda de empleo. Cada día produce una lista corta (como mucho cinco) de ofertas de LinkedIn que encajan con el perfil de quien la ejecuta. La puntuación es determinista, en código. Para cada oferta de la lista adapta tu CV y tu cover letter modelo. La memoria semántica y la adaptación de documentos usan OpenCode.

No hay aplicación web ni servicio en la nube. El producto es el paquete Python `job_helper`: lógica encapsulada que viaja con el repositorio a otro ordenador o a otro agente. El notebook de Jupyter solo valida la entrada, llama al caso de uso y muestra el resultado.

## Qué hace

1. Se engancha al Chrome que ya tienes abierto, por CDP. No lanza el Chromium de Playwright ni Chrome como subproceso, y no teclea usuario ni contraseña.
2. Busca en LinkedIn a ritmo humano: escribe letra a letra, espera y abre pocas páginas.
3. Descarta por exclusiones duras (título, descripción, tecnologías, idioma exigido, seniority, empresas, sectores, contrato) **antes** de puntuar.
4. Si el detalle de la oferta no trae señales de empresa ni tamaño, visita la página de empresa (como máximo dos al día) y solo usa lo visible allí.
5. El código puntúa seis criterios cuyos pesos suman 100. Si no hay cinco por encima del umbral, lista menos.
6. Recuerda el perfil y las ofertas puntuadas en Mem0 (vectores en Qdrant local; embeddings y chat en OpenCode). El contacto de contratación no se guarda.
7. En el notebook puedes listar las ofertas guardadas por estado (nuevas, ya vistas y rechazadas), marcar cuáles ya has visto o rechazas, y elegir en dos celdas separadas para qué ofertas quieres adaptar `cv.md` y para cuáles quieres adaptar `cover-letter.md` con el chat de OpenCode. El modelo solo reordena y reformula lo que ya está en tu CV: no inventa experiencia, cifras ni tecnologías. Los documentos quedan en `data/applications/<id de LinkedIn>/`. Cada celda avisa de los nombres de la oferta que aparecen en el documento y no en tu modelo. Revisa siempre antes de enviar.

## Arranque local

Copia las plantillas y rellénalas con tus datos. Los ficheros reales no se suben.

```bash
cp profile.example.md profile.md
cp criteria.example.yaml criteria.yaml
cp cv.example.md cv.md
cp cover-letter.example.md cover-letter.md
```

Instala dependencias con uv (Python 3.13):

```bash
uv sync
```

Levanta Qdrant para la memoria, solo en `127.0.0.1:6334`:

```bash
docker compose up -d
```

Copia `.env.example` a `.env` y rellena `OPENCODE_BASE_URL` y `OPENCODE_API_KEY`.

Abre Chrome con depuración local y tu sesión de LinkedIn. En Windows, cierra Chrome del todo y arráncalo así:

```text
"C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 --user-data-dir="%LOCALAPPDATA%\job-helper-chrome"
```

Inicia sesión en LinkedIn a mano en esa ventana. Luego abre el notebook:

```bash
uv run --env-file .env jupyter notebook notebooks/daily.ipynb
```

## Uso diario

En `notebooks/daily.ipynb`, ejecuta las celdas en orden:

1. Lanza la búsqueda del día. La celda muestra la lista corta con las seis subpuntuaciones y la frase de por qué.
2. Lista las ofertas guardadas por estado y marca cuáles ya has visto o rechazas.
3. Elige las ofertas para las que quieres un CV adaptado y, en la celda siguiente, las que quieres con cover letter.
4. Lee los documentos en `data/applications/<id de LinkedIn>/` y revisa los términos que señala la celda antes de enviar nada.

Si LinkedIn muestra un CAPTCHA o cierra la sesión, la ejecución se para y crea `data/run-block`. Resuelve el problema en Chrome y borra ese fichero para volver a ejecutar.

## Vídeos de demostración

| Vídeo | Qué enseña | Enlace |
|---|---|---|
| Arranque local | Plantillas, `uv sync`, Qdrant y Chrome con depuración local | Pendiente |
| Lista corta diaria | Búsqueda, exclusiones, puntuación y lista corta en el notebook | Pendiente |
| Estados de ofertas | Listar por estado y marcar vistas o rechazadas | Pendiente |
| CV y cover letter adaptados | Elegir ofertas, generar documentos y revisar el aviso de términos | Pendiente |

Para añadir un vídeo, súbelo arrastrándolo a un comentario de una issue o PR de GitHub y pega aquí el enlace que genera. Graba con datos inventados: no deben verse tu perfil real, tu CV ni nombres de equipos de contratación.

## Comandos

```bash
uv sync
uv run pytest
uv run ruff check
uv run ruff format --check
uv run lint-imports
```

## Documentación

- [CONTRIBUTING.md](CONTRIBUTING.md): flujo de ramas, issues, PR y exclusiones locales de git.
- [docs/CONSTITUTION.md](docs/CONSTITUTION.md): objetivo, alcance y principios.
- [docs/INTENDED-PURPOSE.md](docs/INTENDED-PURPOSE.md): para qué sirve y qué queda fuera.
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md): capas y fronteras.
- [docs/EVALUATION.md](docs/EVALUATION.md): cómo se comprueba que funciona.
- [docs/system-card.md](docs/system-card.md): ficha del sistema.
- [docs/ai-act.md](docs/ai-act.md), [docs/dpia.md](docs/dpia.md) y [docs/security.md](docs/security.md): AI Act, protección de datos y amenazas.

## Datos locales

`data/` queda fuera de git. Ahí viven el estado y resumen de las ofertas (`offer-state.sqlite`: nuevas, vistas y rechazadas, sin contacto de contratación), el log de ejecuciones (`runs.jsonl`), el historial de Mem0, los documentos adaptados (`applications/`) y el fichero de bloqueo (`run-block`) si LinkedIn muestra un CAPTCHA, actividad inusual o una sesión cerrada. Los vectores de Qdrant viven en el volumen Docker local `mem0-qdrant`. El desbloqueo es manual: borra `data/run-block`.

El contacto de contratación que LinkedIn muestra en el detalle de una oferta solo vive en memoria durante la ejecución. No se escribe en disco.

## Aviso a equipos de contratación

El detalle de una oferta de LinkedIn puede nombrar a las personas de su equipo de contratación. job-helper lee esos nombres y cargos al extraer el detalle. Aviso conforme al artículo 14 del RGPD, publicado aquí por ser la información individual desproporcionada (art. 14.5.b RGPD):

- **Responsable:** la persona que configura y ejecuta job-helper en su propio ordenador. No hay organización detrás.
- **Finalidad:** saber quién contrata antes de decidir si la persona busca o contacta ese perfil, en su propia búsqueda de empleo.
- **Datos tratados:** nombre y cargo tal como aparecen en la sección pública del equipo de contratación de la oferta.
- **Base jurídica:** interés legítimo de la persona usuaria (art. 6.1.f RGPD). El test de tres partes está en `docs/dpia.md`.
- **Conservación:** el contacto solo vive en RAM durante la ejecución. No se escribe en disco ni se envía a OpenCode. La puntuación corre en local, en código.
- **Derechos:** acceso, rectificación, supresión, limitación, portabilidad y oposición, hablando con la persona responsable.

## Requisitos

- uv y Python 3.13
- Docker, para Qdrant
- Cuenta de OpenCode, para la memoria semántica y la adaptación de documentos
- Google Chrome, abierto por la persona con `--remote-debugging-port`
