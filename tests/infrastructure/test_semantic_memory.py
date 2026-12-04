import dataclasses
import os
import subprocess
import sys
import traceback
from pathlib import Path
from typing import Any

import pytest

from job_helper.application.semantic_memory import OfferMemory, SemanticMemory
from job_helper.infrastructure.ai import semantic_memory as module
from job_helper.infrastructure.ai.semantic_memory import (
    EMBEDDING_MODEL,
    OFFERS_USER_ID,
    PROFILE_USER_ID,
    Mem0SemanticMemory,
    MemorySettings,
    MemorySettingsError,
    SemanticMemoryError,
    build_mem0_memory,
)

FAKE_KEY = "clave-local-de-prueba-0007"
FAKE_BASE_URL = "https://api.opencode.test/v1"
FAKE_PROFILE = "PERFIL-PRUEBA: Python y FastAPI en Murcia."
FAKE_CONTACT = "Nuria Coll People Partner"
FAKE_ADD_RESULT: dict[str, Any] = {"results": [{"id": "recuerdo-1", "event": "ADD"}]}
SRC = Path(__file__).resolve().parents[2] / "src"


class FakeMem0:
    def __init__(self, add_result: Any = FAKE_ADD_RESULT) -> None:
        self.calls: list[tuple[str, dict[str, Any]]] = []
        self._add_result = add_result

    def add(
        self,
        messages: list[dict[str, str]],
        *,
        user_id: str,
        metadata: dict[str, Any] | None = None,
        infer: bool = True,
    ) -> Any:
        self.calls.append(
            (
                "add",
                {
                    "messages": messages,
                    "user_id": user_id,
                    "metadata": metadata,
                    "infer": infer,
                },
            )
        )
        return self._add_result

    def delete_all(self, *, user_id: str) -> None:
        self.calls.append(("delete_all", {"user_id": user_id}))


class FailingMem0:
    def add(self, messages: list[dict[str, str]], **_: Any) -> None:
        raise RuntimeError(f"fallo con {FAKE_KEY} y {messages[0]['content']}")

    def delete_all(self, **_: Any) -> None:
        raise RuntimeError(f"fallo con {FAKE_KEY} y {FAKE_PROFILE}")


def _settings(**overrides: str) -> MemorySettings:
    values: dict[str, str] = {"base_url": FAKE_BASE_URL, "api_key": FAKE_KEY}
    values.update(overrides)
    return MemorySettings(**values)


def _offer(**overrides: Any) -> OfferMemory:
    values: dict[str, Any] = {
        "linkedin_id": "4401",
        "title": "Backend Python",
        "company": "Almazara Norte",
        "url": "https://www.linkedin.com/jobs/view/4401",
        "description": "Descripción de prueba del puesto.",
        "total": 71,
    }
    values.update(overrides)
    return OfferMemory(**values)


def test_adapter_satisfies_semantic_memory_port() -> None:
    assert isinstance(Mem0SemanticMemory(FakeMem0()), SemanticMemory)


def test_profile_is_replaced_with_delete_before_add() -> None:
    fake = FakeMem0()
    memory = Mem0SemanticMemory(fake)
    memory.remember_profile(FAKE_PROFILE)
    memory.remember_profile("PERFIL-PRUEBA v2")
    assert [name for name, _ in fake.calls] == ["delete_all", "add", "delete_all", "add"]
    assert fake.calls[0] == ("delete_all", {"user_id": PROFILE_USER_ID})
    assert fake.calls[1][1]["messages"] == [{"role": "user", "content": FAKE_PROFILE}]


def test_offer_record_has_no_hiring_contact_field() -> None:
    names = {field.name for field in dataclasses.fields(OfferMemory)}
    assert "hiring_contact" not in names


def test_offer_text_sent_to_model_has_only_title_and_description() -> None:
    fake = FakeMem0()
    Mem0SemanticMemory(fake).remember_offer(_offer())
    name, kwargs = fake.calls[0]
    assert name == "add"
    assert kwargs["user_id"] == OFFERS_USER_ID
    assert kwargs["infer"] is False
    assert kwargs["metadata"] == {
        "linkedin_id": "4401",
        "company": "Almazara Norte",
        "url": "https://www.linkedin.com/jobs/view/4401",
        "total": 71,
    }
    text = kwargs["messages"][0]["content"]
    assert text == "Título: Backend Python\nDescripción: Descripción de prueba del puesto."
    for forbidden in ("4401", "Almazara Norte", "71", FAKE_CONTACT):
        assert forbidden not in text


def test_offer_without_description_gets_placeholder() -> None:
    fake = FakeMem0()
    Mem0SemanticMemory(fake).remember_offer(_offer(description=None))
    assert "Sin descripción." in fake.calls[0][1]["messages"][0]["content"]


@pytest.mark.parametrize(
    "add_result",
    [{"results": []}, {}, None, {"results": [{"event": "NONE"}]}],
)
def test_empty_add_result_raises_without_secrets(add_result: Any) -> None:
    memory = Mem0SemanticMemory(FakeMem0(add_result=add_result))
    with pytest.raises(SemanticMemoryError) as excinfo:
        memory.remember_profile(FAKE_PROFILE)
    message = str(excinfo.value)
    assert "el perfil" in message
    assert FAKE_KEY not in message
    assert FAKE_PROFILE not in message


class _CapturingMemoryClass:
    captured: dict[str, Any] = {}

    @staticmethod
    def from_config(config: dict[str, Any]) -> str:
        _CapturingMemoryClass.captured["config"] = config
        _CapturingMemoryClass.captured["telemetry"] = os.environ.get("MEM0_TELEMETRY")
        return "memoria-doble"


@pytest.fixture
def capturing_mem0(monkeypatch: pytest.MonkeyPatch) -> dict[str, Any]:
    _CapturingMemoryClass.captured = {}
    monkeypatch.delenv("MEM0_TELEMETRY", raising=False)
    monkeypatch.setattr(module, "Memory", _CapturingMemoryClass)
    return _CapturingMemoryClass.captured


def test_models_and_qdrant_url_are_passed_to_mem0(
    tmp_path: Path, capturing_mem0: dict[str, Any]
) -> None:
    settings = _settings(
        chat_model="opencode-go/modelo-ficticio",
        qdrant_url="http://127.0.0.1:6399",
    )
    built = build_mem0_memory(settings, history_db_path=tmp_path / "mem0_history.db")
    assert built == "memoria-doble"
    config = capturing_mem0["config"]
    assert config["llm"]["provider"] == "openai"
    assert config["llm"]["config"]["model"] == "opencode-go/modelo-ficticio"
    assert config["embedder"]["config"]["model"] == EMBEDDING_MODEL
    assert config["vector_store"]["provider"] == "qdrant"
    assert config["vector_store"]["config"]["url"] == "http://127.0.0.1:6399"


def test_history_db_stays_in_data_dir(tmp_path: Path, capturing_mem0: dict[str, Any]) -> None:
    data_dir = tmp_path / "data"
    expected = data_dir / "mem0_history.db"
    build_mem0_memory(_settings(), history_db_path=expected)
    history = Path(capturing_mem0["config"]["history_db_path"])
    assert history == expected


def test_telemetry_is_disabled_when_client_is_built(
    tmp_path: Path, capturing_mem0: dict[str, Any]
) -> None:
    build_mem0_memory(_settings(), history_db_path=tmp_path / "h.db")
    assert capturing_mem0["telemetry"] == "False"


def test_telemetry_is_set_before_mem0_is_imported(tmp_path: Path) -> None:
    stub_dir = tmp_path / "stub"
    (stub_dir / "mem0").mkdir(parents=True)
    (stub_dir / "mem0" / "__init__.py").write_text(
        "import os\nIMPORTED_WITH = os.environ.get('MEM0_TELEMETRY')\nclass Memory:\n    pass\n",
        encoding="utf-8",
    )
    env = {key: value for key, value in os.environ.items() if key != "MEM0_TELEMETRY"}
    env["PYTHONPATH"] = os.pathsep.join([str(stub_dir), str(SRC), *sys.path])
    result = subprocess.run(
        [
            sys.executable,
            "-c",
            "import job_helper.infrastructure.ai.semantic_memory as m  # noqa\n"
            "import mem0\n"
            "print(mem0.IMPORTED_WITH)",
        ],
        env=env,
        capture_output=True,
        text=True,
        check=True,
        timeout=120,
    )
    assert result.stdout.strip().splitlines()[-1] == "False"


def test_from_env_reads_chat_model_and_hides_key() -> None:
    settings = MemorySettings.from_env(
        {
            "OPENCODE_BASE_URL": FAKE_BASE_URL,
            "OPENCODE_API_KEY": FAKE_KEY,
            "OPENCODE_CHAT_MODEL": "opencode-go/otro-ficticio",
        }
    )
    assert settings.chat_model == "opencode-go/otro-ficticio"
    assert FAKE_KEY not in repr(settings)


@pytest.mark.parametrize("missing", ["OPENCODE_BASE_URL", "OPENCODE_API_KEY"])
def test_missing_setting_names_the_variable_not_a_value(missing: str) -> None:
    env = {"OPENCODE_BASE_URL": FAKE_BASE_URL, "OPENCODE_API_KEY": FAKE_KEY}
    del env[missing]
    with pytest.raises(MemorySettingsError) as excinfo:
        MemorySettings.from_env(env)
    assert missing in str(excinfo.value)
    assert FAKE_KEY not in str(excinfo.value)


def test_errors_do_not_expose_api_key_or_profile() -> None:
    memory = Mem0SemanticMemory(FailingMem0())
    with pytest.raises(SemanticMemoryError) as excinfo:
        memory.remember_profile(FAKE_PROFILE)
    rendered = "".join(traceback.format_exception(excinfo.value))
    for text in (str(excinfo.value), repr(excinfo.value), rendered):
        assert FAKE_KEY not in text
        assert FAKE_PROFILE not in text
