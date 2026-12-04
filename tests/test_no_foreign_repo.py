from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# El tooling instalado por APM declara su propio origen en manifiestos y ficheros generados.
# Solo se revisa el código y la documentación escritos en este repositorio.
SKIP_DIRS = {
    ".agents",
    ".git",
    ".import_linter_cache",
    ".opencode",
    ".pytest_cache",
    ".ruff_cache",
    ".venv",
    "__pycache__",
    "apm_modules",
}
SKIP_FILES = {"apm.lock.yaml", "apm.yml"}


def test_repo_does_not_cite_the_class_example_repository() -> None:
    hits: list[str] = []
    for path in ROOT.rglob("*"):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if not path.is_file():
            continue
        if path.name in SKIP_FILES:
            continue
        if path.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp", ".sqlite"}:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        lowered = text.lower()
        marker = "ventu" + "rars"
        if marker in lowered:
            hits.append(str(path.relative_to(ROOT)))
    assert hits == []
