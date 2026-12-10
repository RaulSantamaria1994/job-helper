# Cómo contribuir a job-helper

job-helper se construye con agentes de IA bajo supervisión humana. Estas normas valen igual para personas y agentes. Los agentes, además, siguen [AGENTS.md](AGENTS.md). Por encima de todo está la [constitución](docs/CONSTITUTION.md).

## Ramas de larga duración

| Rama | Papel | Quién fusiona en ella |
|---|---|---|
| `staging` | Rama de trabajo e integración. Todas las ramas de issue salen de aquí y vuelven aquí. | El humano, desde los PR de las tareas. |
| `main` | Versión estable. Solo recibe `staging`. | El humano, cuando decide pasar `staging` a `main`. |

```
staging ──┬──────────────┬──────────► (PR a main solo cuando el humano lo pide)
          └─ 12-feat-x ──┘ PR → staging
```

## Ciclo de una tarea

1. **Issue.** El título va en inglés y la descripción en español. La descripción es la spec y tiene estos apartados:
   - `## Qué hay que hacer`: objetivo y alcance.
   - `## Dónde queda escrito`: módulos o documentos que cambian.
   - `## Fuera de esto`: lo que no se toca.
   - `## Cómo probarlo`: pasos de comprobación, incluida la verificación completa.

   Lleva la etiqueta de su tipo: `feat`, `fix`, `docs` o `chore`.
2. **Rama.** Se crea desde `staging` actualizada (ver la convención más abajo). El primer commit es un commit vacío `chore: open #<número>`.
3. **Commits.** Son pequeños y siguen Conventional Commits.
4. **Verificación completa.** Antes de abrir el PR pasan los cuatro comandos:

   ```bash
   uv run pytest
   uv run ruff check
   uv run ruff format --check
   uv run lint-imports
   ```

5. **PR contra `staging`.** La descripción explica qué cambia y cómo se ha verificado, y termina con `Closes #<número>`.
6. **Revisión y fusión.** Solo el humano fusiona, en `staging`.
7. **Paso a `main`.** Cuando el humano lo decide, se abre un PR de `staging` a `main` y lo fusiona el humano. Ninguna otra rama se fusiona en `main`.

Cada tarea tiene una issue, una rama y un PR, también los cambios no planificados.

## Exclusiones locales de git

El repositorio no incluye `.gitignore`. Cada copia local configura sus exclusiones en `.git/info/exclude`, que git no versiona. Después de clonar, añade al final de ese archivo:

```gitignore
# Secretos
.env

# Configuración local de agentes y memoria
.gitignore
.agents/
.mem0/
.opencode/

# Python y uv
.venv/
__pycache__/
*.py[cod]
.pytest_cache/
.ruff_cache/
.import_linter_cache/

# Datos personales: perfil, criterios, CV y carta reales
profile.md
criteria.yaml
cv.md
cover-letter.md
data/
output/

# Jupyter
.ipynb_checkpoints/

# Dependencias de APM
apm_modules/
```

Comprueba que funciona: `git check-ignore -v .env cv.md data/prueba` debe mostrar las tres rutas, y `git check-ignore .env.example cv.example.md` no debe mostrar nada.

Como estas reglas no viajan con el repositorio, antes de cada commit revisa `git status` y añade los archivos por nombre. Nunca uses `git add -A` ni `git add .`.

## Datos personales

- No subas nunca datos reales: perfil, criterios, CV, cartas, ofertas guardadas ni nombres de equipos de contratación. Solo se versionan las plantillas `*.example.*`.
- En tests y ejemplos usa datos inventados.
- Antes de subir `notebooks/daily.ipynb`, borra las salidas de las celdas.

Las reglas completas están en la [constitución](docs/CONSTITUTION.md) y en la [evaluación de impacto](docs/dpia.md).

## Ramas

Formato: `<número de issue>-<tipo>-<descripción-corta>`, en inglés y en kebab-case.

| Tipo | Uso |
|---|---|
| `feat` | Funcionalidad nueva |
| `fix` | Corrección de un error |
| `docs` | Documentación |
| `refactor` | Cambio de código sin cambio de comportamiento |
| `test` | Tests |
| `chore` | Herramientas, configuración y mantenimiento |

Ejemplos: `14-feat-tailored-cv-and-cover-letter`, `18-fix-use-docker-volume-for-qdrant`, `20-docs-evaluation-readme`.

## Commits

Los commits siguen [Conventional Commits](https://www.conventionalcommits.org/) y van en inglés:

```
<tipo>(<ámbito opcional>): <descripción en imperativo>

<cuerpo opcional: qué y por qué>
```

Ejemplos:

- `feat: tailor a cv and cover letter for each shortlisted offer`
- `fix: use a Docker named volume for Qdrant storage`
- `chore: strip run outputs from the daily notebook`

## Arquitectura

El código respeta las capas de [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md). `uv run lint-imports` comprueba las fronteras entre capas. Un cambio que rompe un contrato no se fusiona: se corrige el código o se documenta la excepción en la arquitectura.

## Límites del navegador

- El código no lanza el Chromium de Playwright ni Chrome. Se engancha por CDP al Chrome que la persona ya ha abierto.
- El código no teclea credenciales. La sesión de LinkedIn la inicia la persona a mano.
- El ritmo de navegación sigue siendo humano: no se quitan esperas ni se aumentan las páginas por ejecución sin una issue que lo justifique.

## Idiomas

- **En inglés:** títulos de issue, ramas, commits e identificadores de código.
- **En español:** la prosa de la documentación, las descripciones de issue y de PR y las respuestas de los agentes.

## Agentes de IA

Los agentes leen [AGENTS.md](AGENTS.md). Si un agente no lo lee de forma nativa, su archivo de instrucciones solo remite a `AGENTS.md`, sin reglas propias, para que no se desincronice.

## Más información

- Qué es, requisitos y arranque local: [README.md](README.md).
- Capas y fronteras: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).
- Modelo de amenazas: [docs/security.md](docs/security.md).
