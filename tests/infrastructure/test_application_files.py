from pathlib import Path

import pytest

from job_helper.application.application_store import ApplicationStore, ApplicationStoreError
from job_helper.application.template_source import TemplateSource
from job_helper.infrastructure.storage.application_documents import (
    COVER_LETTER_FILE,
    CV_FILE,
    FileApplicationStore,
)
from job_helper.infrastructure.storage.template import FileTemplateSource, TemplateLoadError


def test_store_writes_both_documents_in_the_offer_folder(tmp_path: Path) -> None:
    store = FileApplicationStore(tmp_path / "applications")
    assert isinstance(store, ApplicationStore)
    location = store.save("4401", cv="# CV\n", cover_letter="Hola.")
    folder = tmp_path / "applications" / "4401"
    assert location == str(folder)
    assert (folder / CV_FILE).read_text(encoding="utf-8") == "# CV\n"
    assert (folder / COVER_LETTER_FILE).read_text(encoding="utf-8") == "Hola.\n"


def test_store_overwrites_a_previous_run(tmp_path: Path) -> None:
    store = FileApplicationStore(tmp_path)
    store.save("4401", cv="viejo", cover_letter="viejo")
    store.save("4401", cv="nuevo", cover_letter="nuevo")
    assert (tmp_path / "4401" / CV_FILE).read_text(encoding="utf-8") == "nuevo\n"


@pytest.mark.parametrize("unsafe", ["../4401", "..", "44/01", ""])
def test_store_refuses_paths_outside_its_folder(tmp_path: Path, unsafe: str) -> None:
    with pytest.raises(ApplicationStoreError):
        FileApplicationStore(tmp_path / "applications").save(unsafe, cv="x", cover_letter="x")
    assert not (tmp_path / "applications").exists()


def test_template_loads_trimmed_text(tmp_path: Path) -> None:
    path = tmp_path / "cv.md"
    path.write_text("\n# Clara\n\n", encoding="utf-8")
    source = FileTemplateSource(path, label="el CV modelo")
    assert isinstance(source, TemplateSource)
    assert source.load() == "# Clara"


def test_missing_or_empty_template_names_what_failed(tmp_path: Path) -> None:
    with pytest.raises(TemplateLoadError, match="No se pudo leer el CV modelo."):
        FileTemplateSource(tmp_path / "cv.md", label="el CV modelo").load()
    empty = tmp_path / "cover-letter.md"
    empty.write_text("  \n", encoding="utf-8")
    with pytest.raises(TemplateLoadError, match="la cover letter modelo"):
        FileTemplateSource(empty, label="la cover letter modelo").load()
