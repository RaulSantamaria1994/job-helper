# job-helper

Guía para trabajar en este repositorio: documentos, comandos de verificación e idioma.

Objetivo, alcance y principios: [docs/CONSTITUTION.md](docs/CONSTITUTION.md).

## Documentos

- [README.md](README.md): qué es, requisitos, comandos, uso local y vídeos de demostración.
- [CONTRIBUTING.md](CONTRIBUTING.md): ramas, issues, commits, PR y exclusiones locales de git.
- [docs/CONSTITUTION.md](docs/CONSTITUTION.md): objetivo, alcance, principios y datos personales.
- [docs/INTENDED-PURPOSE.md](docs/INTENDED-PURPOSE.md): finalidad prevista, usos fuera de ella y límites conocidos.
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md): capas, módulos, fronteras, errores y verificación.
- [docs/EVALUATION.md](docs/EVALUATION.md): evaluación automática y manual, y criterio de regresión.
- [docs/ai-act.md](docs/ai-act.md): clasificación orientativa del AI Act.
- [docs/dpia.md](docs/dpia.md): evaluación de impacto en protección de datos.
- [docs/security.md](docs/security.md): modelo de amenazas.
- [docs/system-card.md](docs/system-card.md): ficha del sistema.

## Comandos

- `uv sync`
- `uv run pytest`
- `uv run ruff check`
- `uv run ruff format --check`
- `uv run lint-imports`

## Cómo se trabaja

Commits en inglés, conventional commits. Spec, documentación y respuestas en español. Verificación completa antes de entregar: `uv run pytest`, `uv run ruff check`, `uv run ruff format --check`, `uv run lint-imports`.

No lances el Chromium de Playwright ni Chrome desde el código. No teclees credenciales. No cites repositorios ajenos de ejemplo en el código ni en la documentación del proyecto.

## Idioma

Documentación en español. Commits en inglés. Respuestas en español. Prosa declarativa y concreta.
